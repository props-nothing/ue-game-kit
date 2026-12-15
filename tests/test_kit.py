from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import kit
import integrations
from tools import mcp_check
from tools.compare_runs import compare


class GameKitTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base=Path(temp.name).resolve()
        self.game=self.base/"Game Folder"/"Demo"

    def run_kit(self,action,*flags,success=True):
        result=subprocess.run([sys.executable,str(kit.ROOT/"kit.py"),action,str(self.game),*flags],
                              capture_output=True,text=True)
        self.assertEqual(result.returncode==0,success,result.stdout+result.stderr)
        return result.stdout+result.stderr

    def test_create_and_refresh(self):
        self.run_kit("new","--lfs","--mcp","both")
        self.assertEqual(json.loads((self.game/"Demo.uproject").read_text())["EngineAssociation"],"5.9")
        self.assertIn("*.uasset",(self.game/".gitattributes").read_text())
        self.assertIn("127.0.0.1:8000/mcp",(self.game/".codex/config.toml").read_text())
        self.assertTrue((self.game/".cursor/mcp.json").is_file())
        self.assertEqual(len(list((self.game/"Skills").glob("*/SKILL.md"))),20)
        for skill in (self.game/"Skills").glob("*/SKILL.md"):
            self.assertEqual(skill.read_bytes(),(self.game/".agents/skills"/skill.parent.name/"SKILL.md").read_bytes())
        self.assertIn("Writing 0 files",self.run_kit("install"))
        self.run_kit("new",success=False)

    def test_full_install(self):
        self.run_kit("new","--pstack")
        self.assertEqual(len(list((self.game/".cursor/skills").glob("*/SKILL.md"))),60)
        self.assertEqual(len(list((self.game/".cursor/skills/poteto-mode/playbooks").glob("*.md"))),22)
        self.assertTrue((self.game/".cursor/agents/poteto-agent.md").is_file())
        self.assertIn("Writing 0 files",self.run_kit("install"))

    def test_existing(self):
        self.game.mkdir(parents=True)
        files={"Old.uproject":'{"EngineAssociation":"5.8"}',"AGENTS.md":"team instructions",
               "GameKit/brief.md":"my game",".codex/config.toml":"# custom"}
        for k,v in files.items():
            dest=self.game/k
            dest.parent.mkdir(exist_ok=True,parents=True)
            dest.write_text(v)
        self.run_kit("install")
        for k,v in files.items():
            self.assertEqual((self.game/k).read_text(),v)

    def test_upgrade_v1(self):
        self.game.mkdir(parents=True)
        desc=self.game/"Demo.uproject"
        data={"EngineAssociation":"5.9","Custom":"keep"}
        desc.write_text(json.dumps(data))
        config=self.game/".codex/config.toml"
        config.parent.mkdir()
        original='[mcp_servers.unreal]\nurl = "http://127.0.0.1:8123/mcp"\n'
        config.write_text(original)
        self.run_kit("install","--mcp","both","--dry-run")
        self.assertEqual(config.read_text(),original)
        self.run_kit("install","--mcp","both")
        upgraded=json.loads(desc.read_bytes())
        self.assertEqual(upgraded["Custom"],"keep")
        names={p["Name"] for p in upgraded["Plugins"]}
        self.assertTrue({"GameKitProbe","EditorToolset","ModelContextProtocol"}<=names)
        self.assertNotIn("AllToolsets",names)
        self.assertTrue(config.read_text().startswith(original))
        self.assertIn("[mcp_servers.blender]",config.read_text())
        self.assertIn("blender",json.loads((self.game/".cursor/mcp.json").read_bytes())["mcpServers"])
        saved=next((self.game/"Saved/GameKit/Backups").glob("*/Demo.uproject"))
        self.assertEqual(json.loads(saved.read_bytes()),data)
        self.assertIn("Writing 0 files",self.run_kit("install","--mcp","both"))

    def test_all_toolsets(self):
        self.run_kit("new","--mcp","both","--all-toolsets")
        self.assertIn("AllToolsets",(self.game/"Demo.uproject").read_text())
        self.assertTrue((self.game/"Plugins/GameKitProbe/Content/Python/init_unreal.py").is_file())

    def test_disabled_plugin_is_preserved(self):
        self.game.mkdir(parents=True)
        game=self.game/"Demo.uproject"
        game.write_text(json.dumps(dict(EngineAssociation="5.9",Plugins=[dict(Name="EditorToolset",Enabled=False)])))
        self.run_kit("install","--mcp","codex",success=False)
        self.assertFalse((self.game/"GameKit").exists())

    def test_58_requires_plugins(self):
        with self.assertRaises(ValueError):
            integrations.engine_plugins("5.8",{},False)
        found={"Unreal 5.8.4":self.base}
        for name,path in integrations.PLUGIN_PATHS.items():
            dest=self.base/"Engine/Plugins"/path/(name+".uplugin")
            dest.parent.mkdir(parents=True)
            dest.touch()
        self.assertIn("EditorToolset",integrations.engine_plugins("5.8",found,False))

    def test_dependency_plan(self):
        with patch("integrations.shutil.which",return_value="/bin/pkg"):
            for platform,manager in (("darwin","brew"),("win32","winget"),("linux","apt-get")):
                with patch("integrations.sys.platform",platform):
                    self.assertEqual(integrations.dependency_commands(["blender"])[0][0],manager)
        with patch("integrations.dependency_commands",return_value=[["brew","install","git"]]),patch("integrations.subprocess.run") as run:
            integrations.install_deps(True)
            run.assert_not_called()
            integrations.install_deps(False)
            run.assert_called_once_with(["brew","install","git"],check=True)

    def test_wrong_game_blocks_scene_call(self):
        with patch.object(mcp_check,"Unreal") as client:
            client.return_value.probe.return_value={"project":str(self.base),"game":"Wrong"}
            with self.assertRaisesRegex(ValueError,"Wrong project"):
                mcp_check.check_unreal(self.game/"Demo.uproject",8000,True)
            client.return_value.probe.assert_called_once_with("inspect_game")
            client.return_value.close.assert_called_once()

    def test_invalid_mcp_result(self):
        with self.assertRaises(ValueError):
            mcp_check.result({"id":4,"result":{"isError":True}},4)

    def test_conflict_preflight(self):
        self.run_kit("new")
        file=self.game/"Skills/ue-verify/SKILL.md"
        file.write_text("custom")
        self.run_kit("install","--pstack",success=False)
        self.assertFalse((self.game/".cursor").exists())
        self.assertEqual(file.read_text(),"custom")

    def test_dry_run(self):
        self.run_kit("new","--dry-run","--pstack")
        self.assertFalse(self.game.exists())
        self.run_kit("install",success=False)

    def test_symlink(self):
        self.game.mkdir(parents=True)
        (self.game/"Demo.uproject").write_text("{}")
        try:
            (self.game/"Skills").symlink_to(self.base,target_is_directory=True)
        except OSError:
            self.skipTest("symlink creation unavailable")
        self.run_kit("install",success=False)
        self.assertFalse((self.base/"ue-verify").exists())

    def test_corrupt_archive(self):
        with patch.object(kit,"SHA256","invalid"),self.assertRaises(ValueError):
            kit.verify_archive()

    def test_refresh_unedited(self):
        self.run_kit("new")
        path="GameKit/tools/compare_runs.py"
        state=self.game/kit.STATE
        previous=json.loads(state.read_bytes())
        (self.game/path).write_bytes(b"old")
        previous["files"][path]=kit.digest(b"old")
        state.write_bytes(kit.encode(previous))
        self.run_kit("install")
        self.assertEqual((self.game/path).read_bytes(),(kit.ROOT/"tools/compare_runs.py").read_bytes())

    def test_timings(self):
        self.assertEqual(compare([20]*5,[15]*5),(-5,-25,False))
        for values in ([0]*5,[float("nan")]*5,[1]*4):
            with self.assertRaises(ValueError):
                compare(values,values)


if __name__=="__main__":
    unittest.main()
