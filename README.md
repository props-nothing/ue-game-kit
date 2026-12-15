# Unreal Game Kit 1.1

Create a blank Unreal game or install a reusable AI development toolkit alongside an existing game. One Git checkout can serve many independent projects. The installer uses Python 3.9+ and the standard library. Core installation works offline. Optional dependency installation uses the system package manager.

## Start a game

Run these commands from this repository. On Windows, substitute `py -3` for `python3`.

```sh
python3 kit.py doctor
python3 kit.py new ../MyGame --mcp both --pstack --lfs --install-deps
```

For a compatible UE 5.8 installation, append `--engine 5.8` to the creation command. The default is UE 5.9. Omit `--install-deps` to avoid package manager changes.

Open `../MyGame/MyGame.uproject` in its associated engine and open the MyGame folder in your agent client. Start with [the first session guide](docs/first-run.md). The new game is a blank, content-only project, with editor Python enabled. Supply your own engine, editor client, art, gameplay code and levels. No paid software, models, API credentials or Unreal binaries are included.

After the editor finishes loading, open an empty untitled level. From the kit checkout, run the live test.

```sh
python3 kit.py check ../MyGame --smoke
```

This checks local Unreal MCP and runs the bundled Blender MCP bridge in its own empty background process. It verifies scene changes and cleanup. Omit `--smoke` for inspection only. The test speaks MCP directly, independently of any AI subscription or chat session. See [connection details](docs/first-run.md#live-checks).

| Goal | Command |
| --- | --- |
| New UE 5.9 project, no client configuration | `python3 kit.py new ../MyGame` |
| New UE 5.9 project with both clients, upstream pstack and Git LFS rules | `python3 kit.py new ../MyGame --mcp both --pstack --lfs` |
| New UE 5.8 project with installed MCP plugins | `python3 kit.py new ../MyGame --engine 5.8 --mcp both` |
| Upgrade an existing 1.0 game to both integrations | `python3 kit.py install ../MyGame --mcp both` |
| Opt into every Epic toolset | `python3 kit.py install ../MyGame --mcp both --all-toolsets` |
| Preview missing system dependencies | `python3 kit.py deps --dry-run` |
| Check only Blender | `python3 kit.py check ../MyGame --only blender --smoke` |
| Preview changes to an existing project | `python3 kit.py install ../MyGame --dry-run` |
| Install or refresh an existing game | `python3 kit.py install ../MyGame` |
| Add the upstream workflows and Cursor client config | `python3 kit.py install ../MyGame --pstack --mcp cursor` |

Choose one creation command per game. Use a new or empty destination, with a folder name up to 20 characters starting with a letter. Keep games outside this repository. An existing game can also be selected by its .uproject file. The installer keeps the engine association. With `--mcp`, it adds missing editor plugins to the descriptor and merges missing client entries. Before updates, close the editor and use `--dry-run` with the same flags. Changed descriptors and configs are backed up under `Saved/GameKit/Backups/`. Keep that directory private and out of Git. Paths containing spaces should be quoted.

## What gets installed

- **20 original game skills** in both `.agents/skills/` for project agents and `Skills/` for Unreal 5.9. The two sets are identical. These apply the engineering ideas from [the review](docs/pstack-ue59.html) to game development.
- **GameKit** contains the project brief, first-run guide, review, Python helpers and a file manifest. The installer creates AGENTS.md only when absent. If you already have one, see [the template](templates/AGENTS.md) for useful additions.
- **Optional upstream pstack** installs 60 original Cursor skill directories with their support files, 22 included playbooks, two agent definitions and guide files under `.cursor/`. License and README go under `GameKit/pstack/`. The full unmodified plugin is also archived in [vendor](vendor). Avoid installing a second copy of the same plugin globally.
- **Unreal MCP** comes from Epic. The `--mcp` flag activates Python, ModelContextProtocol, ToolsetRegistry, EditorToolset and the bundled GameKitProbe plugin for editor targets. AllToolsets is opt-in. The installer checks local plugin descriptors when an engine is found. It allows generating UE 5.9 files on machines without UE installed. Version 5.8 requires locally verified plugins. Set `UE_ROOT` to the folder containing `Engine/` for a nonstandard installation.
- **Blender MCP** is a bundled, limited stdio server. It starts an isolated Blender session on demand and offers six tools for inspection, mesh primitives, transforms, materials, removal and saving a new .blend. It cannot change an open desktop session or run agent-supplied Python.
- **Client configuration** supports `--mcp codex`, `--mcp cursor` or `--mcp both`. Existing entries named unreal or blender are preserved, including custom endpoints. Resolve conflicting or disabled plugin entries explicitly. See [first run](docs/first-run.md) for limitations.
- **Optional system dependencies** use `python3 kit.py deps` or `--install-deps`. Only missing Git, Git LFS and Blender packages are requested. Supported managers are Homebrew on macOS, WinGet on Windows and apt-get on Debian-like Linux. Use a configured manager with the required permissions. The kit never invokes sudo. It does not install Python, Unreal, game SDKs or AI clients. After installing, restart the terminal if needed and run `python3 kit.py doctor`.
- **Optional Git LFS rules** apply only to new games. Use `deps` if Git LFS is missing. Initialize a separate repository in the game and run `git lfs install --local` there before adding assets. Verify LFS hosting limits and include any required prebuilt plugin binaries intentionally.

### Skill directory

| Work | Skills |
| --- | --- |
| Direction and ownership | game-slice, game-architecture, game-agent-coordination |
| Gameplay systems | ue-cpp, ue-blueprints, ue-replication, ue-save-migration |
| Asset pipeline | blender-game-prop, blender-procedural, ue-asset-import |
| Rendering and worlds | ue-materials, ue-shaders, ue-lighting, ue-worldbuilding, ue-niagara |
| Character motion | ue-animation |
| Testing and performance | ue-impact-review, ue-verify, ue-visual-review, ue-performance |

The skills provide instructions. Running them requires the appropriate agent, project access and tools. The helper scripts actually inspect Blender geometry, launch Unreal Data Validation and compare per-run timings. Upstream pstack can use additional models, cloud agents, other plugins and runtimes such as Bun or formal verification tools. Those dependencies require separate setup for the workflows you choose. No upstream scripts run during installation.

## Keep the kit current

Run from the kit checkout after reviewing incoming changes.

```sh
git pull --ff-only
python3 kit.py install ../MyGame --dry-run
python3 kit.py install ../MyGame
```

Retain `GameKit/installed.json` in the game. The installer checks hashes and refuses to replace conflicting files before starting the write phase. It updates unmodified managed files and remembers an opted-in pstack installation. It never prunes retired files. Writes are atomic per file, not transactional across the whole game. Close editors during updates and keep the game under version control. The brief and AGENTS.md belong to the game. Repeat `--mcp` to add missing configuration, including when upgrading from 1.0. Put custom skills in new folders or edit this kit’s skill sources and refresh each game.

## Publish and reuse

This kit is a standalone repository. Create an empty private GitHub repository named `ue-game-kit` under your chosen account or organization. From the local Git checkout, replace OWNER with that account.

```sh
git remote add origin https://github.com/OWNER/ue-game-kit.git
git push -u origin main
```

On another machine, clone once and run the installer as needed.

```sh
git clone https://github.com/OWNER/ue-game-kit.git
cd ue-game-kit
python3 kit.py new ../MyGame --mcp codex
```

If you only have the source ZIP, extract it, then use `git init -b main`, `git add .` and `git commit -m "Initial game kit"` before adding the remote. The source ZIP excludes Git metadata.

## Checks and provenance

Run `python3 -m unittest discover -s tests -v` from the kit. Tests use disposable game directories. Run `python3 kit.py doctor` to check the bundled archive and common tool locations. Missing optional software is informational.

The vendor archive contains the full [pstack 0.15.51 tree](https://github.com/cursor/plugins/tree/f99500fad55ea7f3fd1e54fc392364c0762321bc/pstack) by Lauren Tan, redistributed under its [MIT license](vendor/pstack.LICENSE). The installer verifies its SHA-256 before extraction. No upstream endorsement is implied. The upstream license applies to pstack. No separate public license is granted here for the original kit files.

See [Codex project skills](https://developers.openai.com/codex/skills/), [Cursor skills](https://cursor.com/docs/context/skills), [Unreal editor scripting](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-python-with-ai-agents-in-unreal-engine) and [Unreal Automation](https://dev.epicgames.com/documentation/unreal-engine/automation-test-framework-in-unreal-engine).
