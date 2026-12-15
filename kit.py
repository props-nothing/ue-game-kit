#!/usr/bin/env python3
"""Offline, project-local Unreal game kit. Python 3.9+."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from integrations import client_config, enable_plugins, engine_plugins, install_deps, find_blender
from tools.mcp_check import check
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
VERSION = "1.1.0"
ARCHIVE = ROOT / "vendor/pstack-0.15.51.zip"
SHA256 = "a39a393537e2dc8a29a374b89a6b55e2749d8fa4f21487b523c84e98ed8ce886"
STATE = "GameKit/installed.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, indent=2, sort_keys=True) + "\n").encode()


def desktop_tools():
    ue = Path(os.environ.get("UE_ROOT", "/Users/Shared/Epic Games" if sys.platform == "darwin"
                             else "C:/Program Files/Epic Games" if os.name == "nt" else "/opt"))
    for d in [ue, *sorted(ue.glob("UE_*"))]:
        ver = d / "Engine/Build/Build.version"
        if ver.is_file():
            info = json.loads(ver.read_text(encoding="utf-8-sig"))
            yield "Unreal " + ".".join(str(info[k+"Version"]) for k in ("Major","Minor","Patch")), d
    for name in ("blender", "git", "git-lfs", "codex", "cursor"):
        path = shutil.which(name)
        if name == "blender":
            path=find_blender()
        yield name, path or "not detected"


def verify_archive():
    if digest(ARCHIVE.read_bytes()) != SHA256:
        raise ValueError("pstack checksum mismatch. Restore the archive from a trusted checkout.")


def add_pstack(files, executable):
    verify_archive()
    with zipfile.ZipFile(ARCHIVE) as archive:
        for entry in archive.infolist():
            if entry.is_dir():
                continue
            rel = entry.filename.removeprefix("pstack/")
            if rel.startswith(("skills/", "agents/", "docs/")):
                name = ".cursor/" + rel
            elif rel in ("LICENSE", "README.md"):
                name = "GameKit/pstack/" + rel
            else:
                continue
            files[name] = archive.read(entry)
            if (entry.external_attr >> 16) & 0o111:
                executable.add(name)


def checked(root, key):
    parts = key.split("/")
    if any(p in (".", "..", "") or "\\" in p or ":" in p for p in parts):
        raise ValueError("Invalid destination " + key)
    path = root
    for part in parts:
        path = path / part
        if path.is_symlink() or path.resolve() != path:
            raise ValueError("Refusing link or redirected path " + str(path))
        if path.exists() and path != root/key and not path.is_dir():
            raise ValueError("Expected directory " + str(path))
    if path.exists() and not path.is_file():
        raise ValueError("Expected file " + str(path))
    return path


def project_dir(path, new):
    path = Path(path).expanduser()
    if path.is_symlink():
        raise ValueError("Select the real project path.")
    path = path.resolve()
    if new:
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,19}", path.name):
            raise ValueError("Use a game folder name of 1–20 letters, digits or underscores starting with a letter.")
        if path.exists() and (not path.is_dir() or any(path.iterdir())):
            raise ValueError("New project needs an empty destination. For a game that already exists use install.")
        return path, None
    if path.is_file() and path.suffix == ".uproject":
        project = path
    else:
        matches = list(path.glob("*.uproject"))
        if len(matches) != 1:
            raise ValueError("Specify a .uproject file or its folder containing exactly one .uproject.")
        project = matches[0]
    if project.is_symlink() or not project.is_file():
        raise ValueError("Invalid game descriptor.")
    return project.parent, project


def payload(args, root, new, previous):
    files, executable = {}, set()
    for path in sorted((ROOT/"skills").glob("*/SKILL.md")):
        for prefix in (".agents/skills", "Skills"):
            files[f"{prefix}/{path.parent.name}/SKILL.md"] = path.read_bytes()
    for tool in (ROOT/"tools").glob("*.py"):
        files["GameKit/tools/"+tool.name] = tool.read_bytes()
    for key in ("docs/first-run.md", "docs/pstack-ue59.html", "vendor/pstack.LICENSE"):
        files["GameKit/"+key] = (ROOT/key).read_bytes()
    if args.pstack or previous.get("pstack"):
        add_pstack(files, executable)
    # Seed files belong to the game after creation and are never refreshed.
    seeds = {"GameKit/brief.md": (ROOT/"templates/brief.md").read_bytes(),
             "AGENTS.md": (ROOT/"templates/AGENTS.md").read_bytes()}
    if new:
        seeds.update({".gitignore": (ROOT/"templates/game.gitignore").read_bytes(),
                      "Content/.gitkeep": b"",
                      "Config/DefaultGame.ini": ("[/Script/EngineSettings.GeneralProjectSettings]\nProjectName="+root.name+"\n").encode(),
                      root.name+".uproject": encode({"FileVersion":3, "EngineAssociation":args.engine,
                           "Category":"Games", "Description":root.name,
                           "Plugins":[{"Name":"PythonScriptPlugin","Enabled":True,"TargetAllowList":["Editor"]}]})})
        if args.lfs:
            seeds[".gitattributes"] = (ROOT/"templates/game.gitattributes").read_bytes()
    if args.mcp or previous.get("mcp"):
        for path in (ROOT/"templates/GameKitProbe").rglob("*"):
            if path.suffix in (".py",".uplugin"):
                files["Plugins/"+path.relative_to(ROOT/"templates").as_posix()]=path.read_bytes()
    for key in list(seeds):
        if checked(root, key).exists():
            print("Keeping existing", key, "(merge manually if needed)")
            del seeds[key]
    return files, executable, seeds


def write_one(path, data, executable):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        f.write(data)
    try:
        private=path.name in ("config.toml","mcp.json")
        tmp.chmod(0o600 if private else 0o755 if executable else 0o644)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def apply(args):
    new = args.command == "new"
    root, project = project_dir(args.path, new)
    engine = args.engine if new else json.loads(project.read_text(encoding="utf-8-sig")).get("EngineAssociation","custom")
    print("Project", root, "| engine", engine)
    if not any(n.startswith("Unreal "+engine+".") for n,_ in desktop_tools()):
        print("Engine association not detected locally. Set UE_ROOT to your engine installation.")
    if args.all_toolsets and not args.mcp:
        raise ValueError("Select --mcp codex, cursor or both with --all-toolsets.")
    state = checked(root, STATE)
    previous = json.loads(state.read_bytes()) if state.exists() else {}
    if state.exists() and (previous.get("kit") != "ue-game-kit" or not isinstance(previous.get("files"),dict)):
        raise ValueError("Unrecognized GameKit manifest.")
    files, executable, seeds = payload(args, root, new, previous)
    edits={}
    if args.mcp:
        key=root.name+".uproject" if new else project.name
        before=seeds[key] if new else project.read_bytes()
        doc=json.loads(before)
        names=engine_plugins(engine,dict(desktop_tools()),args.all_toolsets)
        enable_plugins(doc,names)
        if new:
            seeds[key]=encode(doc)
        elif doc!=json.loads(before):
            edits[key]=encode(doc)
        for client,key in (("codex",".codex/config.toml"),("cursor",".cursor/mcp.json")):
            if args.mcp in ("both",client):
                target=checked(root,key)
                original=target.read_bytes() if target.exists() else b""
                merged=client_config(key,original)
                if merged!=original:
                    edits[key]=merged
        if engine=="5.8":
            key="Config/DefaultEditorPerProjectUserSettings.ini"
            target=checked(root,key)
            original=target.read_bytes() if target.exists() else b""
            section=b"[/Script/ModelContextProtocolEngine.ModelContextProtocolSettings]"
            if section.lower() not in original.lower():
                edits[key]=original+b"\n"+section+b"\nbAutoStartServer=True\n"
        for key in list(edits):
            path=checked(root,key)
            if path.exists():
                old=path.read_bytes()
                backup="Saved/GameKit/Backups/"+digest(old)[:16]+"/"+key
                checked(root,backup)
                seeds[backup]=old
                print("Backing up",key,"to",backup)
    hashes = {k:digest(v) for k,v in files.items()}
    managed = {**previous.get("files",{}), **hashes}
    files[STATE] = encode(dict(kit="ue-game-kit", version=VERSION, files=managed,
                               mcp=bool(args.mcp or previous.get("mcp")),
                               pstack=bool(args.pstack or previous.get("pstack"))))
    pending, conflicts = {}, []
    for key, data in {**files, **seeds, **edits}.items():
        target = checked(root,key)
        if target.exists():
            old = digest(target.read_bytes())
            if old == digest(data):
                continue
            if key not in edits and key != STATE and previous.get("files",{}).get(key) != old:
                conflicts.append(key)
                continue
        pending[key] = data
    if conflicts:
        raise ValueError("Local edits or conflicting files. No changes written. Review " + ", ".join(conflicts))
    if args.install_deps:
        install_deps(args.dry_run)
    print("Would write" if args.dry_run else "Writing",len(pending),"files")
    if args.dry_run:
        for key in sorted(pending):
            print(key)
        return
    # Publish the manifest last. An interrupted update can be resumed.
    for key in sorted(pending, key=lambda k:(k==STATE,k in edits)):
        write_one(checked(root,key), pending[key], key in executable)
    if args.mcp:
        print("Restart the editor and client from the game root. Run python3 GameKit/tools/mcp_check.py after loading.")
    print("Ready. Start with",root/"GameKit/docs/first-run.md")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="command", required=True)
    actions.add_parser("doctor",help="Report local tools and verify offline dependencies")
    deps=actions.add_parser("deps",help="Install missing Blender, Git and Git LFS via the system package manager")
    deps.add_argument("--dry-run",action="store_true")
    live=actions.add_parser("check",help="Test the installed MCP tools and running editor")
    live.add_argument("path",type=Path)
    live.add_argument("--smoke",action="store_true",help="Move and remove temporary test objects")
    live.add_argument("--port",default=8000,type=int)
    live.add_argument("--only",choices=["both","unreal","blender"],default="both")
    for action in ("new","install"):
        p=actions.add_parser(action, help="Create a blank game" if action=="new" else "Install or refresh an existing game")
        p.add_argument("path",type=Path)
        p.add_argument("--dry-run", action="store_true")
        p.add_argument("--pstack", action="store_true",help="Include upstream Cursor workflows and agent definitions")
        p.add_argument("--mcp", choices=["codex","cursor","both"],help="Enable Unreal tools and configure Blender and Unreal MCP")
        p.add_argument("--all-toolsets",action="store_true",help="Enable Epic AllToolsets instead of only the core editor tools")
        p.add_argument("--install-deps",action="store_true",help="Install missing Blender, Git and Git LFS")
        if action=="new":
            p.add_argument("--engine",choices=["5.8","5.9"],default="5.9")
            p.add_argument("--lfs",action="store_true",help="Add Git LFS attributes for large game assets")
    args=parser.parse_args()
    if args.command=="check":
        _,project=project_dir(args.path,False)
        sys.exit(check(project,args.port,args.smoke,args.only))
    elif args.command=="deps":
        install_deps(args.dry_run)
    elif args.command=="doctor":
        verify_archive()
        print("Kit",VERSION,"| Python",sys.version.split()[0],"| pstack archive OK")
        found = dict(desktop_tools())
        for key,path in found.items():
            print(key, "—",path)
        for name in found:
            if name.startswith("Unreal "):
                version=".".join(name.split()[1].split(".")[:2])
                try:
                    print("Core MCP plugins:",", ".join(engine_plugins(version,found,False)[:-1]))
                except ValueError as exc:
                    print("Plugin check:",exc)
        if not any(n.startswith("Unreal 5.9.") for n in found):
            print("UE 5.9 not detected. Set UE_ROOT if installed elsewhere.")
    else:
        apply(args)


if __name__=="__main__":
    try:
        main()
    except (ValueError,OSError,subprocess.CalledProcessError,zipfile.BadZipFile) as exc:
        sys.exit(str(exc))
