# Working on this Unreal game

Read GameKit/brief.md for the intended player experience, hardware budgets and agreed art direction. Use GameKit/docs/first-run.md for workflow and test commands. Resolve unknowns from the actual game before treating assumptions as requirements.

- Use the engine version associated with this game. Check available editor toolsets and the open project before editing.
- Keep one writer per Unreal or Blender binary package. Use editor tools for asset edits, retain source art and isolate generated output.
- Verify changes in the relevant surface. Record the build, inputs, outcome, and any checks still unrun. Use Saved/GameKit for local evidence.
- Keep project content local unless sharing is authorized. Treat source control publication and external actions as separate from local development.
- The kit installs generated skill copies in .agents/skills and Skills. Add custom skills in new folders. Change bundled skills in the kit source, then refresh.
