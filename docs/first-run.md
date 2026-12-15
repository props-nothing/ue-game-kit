# First session

Open the game folder as your workspace. With a trusted project, Codex and Cursor can discover skills under `.agents/skills/`. Unreal 5.9 looks under `Skills/` through the Toolset Registry. Restart the client or editor after adding skills. If a folder is hidden, enable hidden files in the file browser.

## One playable experiment

Fill in `GameKit/brief.md` at the game root. Give the agent this first task.

> Use game-slice to plan a courtyard with a climbable stone ledge. Start with one greybox route, one failed climb and one successful climb. Give me the two shortest playtests that would reveal whether the controls and camera feel right. Keep changes in a scratch map and report which editor tools you can actually access.

For a first art pass, use `blender-game-prop`, `ue-asset-import` and `ue-materials` on a single prop. Reimport twice, inspect the silhouette and material response in motion and compare a packaged build with the same camera and settings. Record results under `Saved/GameKit/`. Keep approved visual baselines separately in version control.

## Live checks

Install with `--mcp both` or select one client. From the **game** folder after the editor loads, run these checks as needed.

```sh
python3 GameKit/tools/mcp_check.py
python3 GameKit/tools/mcp_check.py --only blender --smoke
python3 GameKit/tools/mcp_check.py --only unreal --smoke
```

To test both scenes, use `--smoke` alone. Any failed target produces a nonzero exit code. From the **kit** folder, `python3 kit.py check ../MyGame --smoke` is equivalent for matching versions. Use the installed script for archived games.

### Unreal

The check negotiates an MCP session, discovers editor tools and calls the GameKitProbe project plugin. It compares the open project folder, game name and engine version with the selected descriptor before any test edit. The write test requires an empty untitled level, `/Game/GameKitSmoke` or the engine Entry map, with Play in Editor stopped. It spawns a transient target point, moves it 42 cm, verifies the position and removes it. No map save is requested. Use a disposable level, since editor transactions may affect undo history or mark a map dirty.

- [Unreal MCP](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor) is experimental. Keep the default `http://127.0.0.1:8000/mcp` on loopback. The server provides powerful editor access without authentication. Start only trusted projects and clients. Disable auto-start or disable the plugins if the editor should remain disconnected.
- If the connection fails, inspect Editor Preferences > Agentic Workflows > Model Context Protocol and confirm the server is running. UE 5.8.4 defaults to off, so the installer seeds the project auto-start setting when there is no existing section. Preferences may override it. Use the editor console command `ModelContextProtocol.StartServer` if necessary. For a custom port, update both clients and pass `--port NUMBER` to the check.
- The editor-only plugin uses [Epic’s Python toolset registration](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-python-with-ai-agents-in-unreal-engine). Restart after installation. Missing tools usually mean a different editor is on the port or a plugin failed to load. Check the Output Log for GameKitProbe and EditorToolset.
- The default core profile avoids enabling unrelated plugins. `--all-toolsets` activates Epic’s aggregator. In UE 5.8.4 this can load Game Features and produce a GameFeatureData asset manager error in blank projects. Use the core profile unless your game is configured for those dependencies. Omitting the flag later does not remove previously enabled plugins.

### Blender

The project’s stdio bridge launches Blender in the background with factory settings and auto-execution disabled. Set `BLENDER_BIN` to the executable if detection fails. Each client session starts empty. Work disappears on exit unless saved. This is a separate process from your interactive Blender window. No Blender add-on, pip install, or listening socket is needed.

Try this in a configured client.

> Call the blender MCP tools. Create a cube called Stone, scale it to a low slab, apply a rough grey material, inspect it and save a new copy. Return the path.

The tools are `inspect_scene`, `create_primitive`, `transform_mesh`, `surface`, `remove_mesh` and `save_copy`. Exports use unique names in `Art/GameKitExports/`. Open the file in Blender for further work. The smoke check runs in a separate disposable session, applies a material and verifies cleanup without writing a .blend file.

### Client discovery

Launch the selected client from the game root. The kit uses `.codex/config.toml` and `.cursor/mcp.json`. Trust the project only after reviewing the settings. The Blender entry expects `python3` on macOS/Linux or `python` on Windows and a game-root working directory. If the client uses another working directory, enter the absolute launcher path in its args. Existing entries are preserved. Compare custom settings with the endpoint and launcher tested here. A direct MCP pass verifies the servers independently of whether a client has loaded its configuration.

Ask the client to list Blender tools and call `game_kit_probe.GameKitProbe.inspect_game` in Unreal. Check that the returned game is the intended one before requesting scene changes.

## Helpers

Run from the game root. Substitute your executable and file paths. Use `py -3` on Windows if needed.

```sh
blender --background --factory-startup --disable-autoexec Prop.blend --python-exit-code 1 --python GameKit/tools/blender_audit.py -- prop-audit.json
python3 GameKit/tools/validate_assets.py "/path/to/UnrealEditor-Cmd" MyGame.uproject
python3 GameKit/tools/compare_runs.py --before 17 18 17 19 18 --after 15 16 15 16 15
```

- On macOS, Blender is usually `/Applications/Blender.app/Contents/MacOS/Blender`. The output JSON must be a new file. The report covers evaluated meshes in the current view layer at the current frame. It does not expand all instances or assess artistic quality.
- The validation runner accepts `--dry-run` and returns the commandlet exit code. Check the log for actual validation counts. Project C++ validators run by default. Compile any required game modules first. [Epic Data Validation](https://dev.epicgames.com/documentation/unreal-engine/data-validation-in-unreal-engine).
- The timing numbers are illustrative. Supply at least five independent per-run summaries per side in milliseconds, using the same statistic. Alternate the builds on identical hardware. Ranges and medians are descriptive. Inspect tail latency and visual quality separately.
- The searchable [pstack review](pstack-ue59.html) opens locally. Upstream workflows may request cloud workers, writes or extra tools. Review the scope before using one.
