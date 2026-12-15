"""Small editor-only MCP tools. Never save the map or accept executable code."""
import os
import json
import unreal
import toolset_registry


def tool(mode):
    # UE 5.9 adds mandatory access modes to the 5.8 decorator.
    if hasattr(unreal, "ToolAccessMode"):
        return toolset_registry.tool_call(mode=getattr(unreal.ToolAccessMode, mode))
    return toolset_registry.tool_call


def identity():
    root = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    return dict(project=os.path.realpath(root), game=unreal.SystemLibrary.get_game_name(),
                engine=unreal.SystemLibrary.get_engine_version(),
                world=world.get_path_name() if world else "")


@unreal.uclass()
class GameKitProbe(unreal.ToolsetDefinition):
    """Check editor identity and perform a temporary scratch scene test."""

    @tool("READ")
    @staticmethod
    def inspect_game() -> str:
        """Read the current project, engine version and editor world."""
        return json.dumps(identity())

    @tool("WRITE")
    @staticmethod
    def probe_scene(expected_root: str, expected_game: str) -> str:
        """Move and remove a transient target point in an untitled or GameKitSmoke level."""
        info = identity()
        if (os.path.normcase(os.path.realpath(expected_root)) != os.path.normcase(info["project"])
                or info["game"] != expected_game):
            raise ValueError("Wrong project")
        level = info["world"].split(".")[0]
        if not (level.startswith("/Temp/Untitled") or level == "/Game/GameKitSmoke"
                or level == "/Engine/Maps/Entry"):
            raise ValueError("Open an empty untitled level or /Game/GameKitSmoke first")
        if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
            raise ValueError("Stop Play in Editor before the scene test")
        actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        selected = list(actors.get_selected_level_actors())
        actor = actors.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(0, 0, 0),
                                               unreal.Rotator(), transient=True)
        if not actor:
            raise RuntimeError("Could not create transient target point")
        try:
            path = actor.get_path_name()
            actor.set_actor_location(unreal.Vector(42, 0, 0), False, True)
            info["moved_x"] = actor.get_actor_location().x
        finally:
            destroyed = actors.destroy_actor(actor)
            actors.set_selected_level_actors(selected)
        info["removed"] = bool(destroyed and not actors.get_actor_reference(path))
        return json.dumps(info)
