"""Offline install planning for MCP. Optional package manager operations are explicit."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from tools.blender_mcp import find_blender

URL = "http://127.0.0.1:8000/mcp"
SCRIPT = "GameKit/tools/blender_mcp.py"
PLUGIN_PATHS = {
    "ModelContextProtocol":"Experimental/ModelContextProtocol",
    "EditorToolset":"Experimental/Toolsets/EditorToolset",
    "AllToolsets":"Experimental/Toolsets/AllToolsets",
    "ToolsetRegistry":"Experimental/ToolsetRegistry",
    "PythonScriptPlugin":"Experimental/PythonScriptPlugin",
}


def engine_plugins(engine, found, all_tools):
    if engine not in ("5.8","5.9"):
        raise ValueError("MCP setup supports 5.8 and 5.9 project associations.")
    directory=next((Path(path)/"Engine/Plugins" for k,path in found.items()
                    if k.startswith("Unreal "+engine+".")),None)
    names=["PythonScriptPlugin","ModelContextProtocol","ToolsetRegistry",
           "AllToolsets" if all_tools else "EditorToolset"]
    if directory is None:
        if engine!="5.9":
            raise ValueError("MCP requires a verified 5.8 install or a 5.9 project. Set UE_ROOT.")
        print("UE 5.9 plugin availability must be checked on the target machine.")
    else:
        for name in names:
            expected=directory/PLUGIN_PATHS[name]/(name+".uplugin")
            if not expected.is_file() and not any(directory.rglob(name+".uplugin")):
                raise ValueError("Required Unreal plugin is missing: "+name)
    return names+["GameKitProbe"]


def enable_plugins(descriptor, names):
    plugins=descriptor.setdefault("Plugins",[])
    for name in names:
        existing=[x for x in plugins if x["Name"].lower()==name.lower()]
        if existing:
            ref=existing[0]
            if (len(existing)!=1 or not ref.get("Enabled") or "Editor" in ref.get("TargetDenyList",[])
                    or "Editor" not in ref.get("TargetAllowList",["Editor"])):
                raise ValueError("Resolve disabled, restricted or duplicate plugin entry first: "+name)
        else:
            plugins.append(dict(Name=name,Enabled=True,TargetAllowList=["Editor"]))


def client_config(key, original):
    # Keep custom entries and URLs. Paths are relative to the game workspace.
    command="python" if os.name=="nt" else "python3"
    entries={"unreal":{"url":URL},"blender":{"command":command,"args":[SCRIPT]}}
    if key.endswith(".json"):
        doc=json.loads(original) if original else {}
        servers=doc.setdefault("mcpServers",{})
        if not isinstance(servers,dict):
            raise ValueError("Invalid Cursor mcpServers object")
        missing=entries.keys()-servers.keys()
        if not missing:
            return original
        for name in sorted(missing):
            servers[name]=entries[name]
        return (json.dumps(doc,ensure_ascii=False,indent=2)+"\n").encode()
    text=original.decode("utf-8-sig")
    if sys.version_info>=(3,11):
        import tomllib
        servers=tomllib.loads(text).get("mcp_servers",{})
    else:
        # Only extend unambiguous tables on older Python. Never rewrite custom TOML.
        lines=[l.strip() for l in text.splitlines() if "mcp_servers" in l and not l.lstrip().startswith("#")]
        if any(not re.match(r"^\[mcp_servers\.[A-Za-z0-9_-]+(?:\.[\w-]+)*\]\s*(?:#.*)?$",l) for l in lines):
            raise ValueError("Complex Codex settings. Use Python 3.11+ to merge this file.")
        servers={line.split(".")[1].split("]")[0] for line in lines}
    extra=""
    for name,fields in entries.items():
        if name in servers:
            continue
        extra+="\n[mcp_servers."+name+"]\n"
        extra+="".join(k+" = "+json.dumps(v)+"\n" for k,v in fields.items())
    if not extra:
        return original
    if sys.version_info>=(3,11):
        tomllib.loads(text+extra)
    return original+extra.encode()


def dependency_commands(missing):
    if not missing:
        return []
    if sys.platform=="darwin" and shutil.which("brew"):
        return [["brew","install"]+(["--cask"] if n=="blender" else [])+[n] for n in missing]
    if sys.platform=="win32" and shutil.which("winget"):
        ids={"blender":"BlenderFoundation.Blender","git":"Git.Git","git-lfs":"GitHub.GitLFS"}
        return [["winget","install","--exact","--id",ids[n]] for n in missing]
    if sys.platform.startswith("linux") and shutil.which("apt-get"):
        return [["apt-get","install","-y",*missing]]
    raise ValueError("Install manually or use Homebrew, WinGet or apt-get for "+", ".join(missing))


def install_deps(dry_run):
    missing=[n for n in ("git","git-lfs","blender") if not (find_blender() if n=="blender" else shutil.which(n))]
    commands=dependency_commands(missing)
    if not commands:
        print("Git, Git LFS and Blender detected. No packages to install.")
    for command in commands:
        print("Package manager:",*command,flush=True)
        if not dry_run:
            subprocess.run(command,check=True)
    if commands and not dry_run:
        print("Restart your terminal if PATH changed, then run doctor.")
