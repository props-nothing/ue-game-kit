"""Run inside Blender in background mode. Reads evaluated meshes at the current frame."""
import json
import sys
from pathlib import Path
import bpy


def inspect_mesh(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        mesh.calc_loop_triangles()
        warnings = []
        if not mesh.uv_layers:
            warnings.append("No UV layers")
        if evaluated.matrix_world.to_3x3().determinant() < 0:
            warnings.append("Mirrored transform")
        if any(abs(s-1)>1e-5 for s in obj.scale):
            warnings.append("Non-unit local scale")
        if not mesh.polygons:
            warnings.append("No faces")
        zero = sum(p.area < 1e-12 for p in mesh.polygons)
        if zero:
            warnings.append("Near-zero area faces")
        return dict(name=obj.name, dimensions_scene_units=list(evaluated.dimensions),
                    origin_world=list(evaluated.matrix_world.translation),
                    triangles=len(mesh.loop_triangles), vertices=len(mesh.vertices),
                    uv_layers=[layer.name for layer in mesh.uv_layers],
                    materials=[slot.material.name if slot.material else None for slot in evaluated.material_slots],
                    degenerate_faces=zero, warnings=warnings)
    finally:
        evaluated.to_mesh_clear()


args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
if len(args)!=1 or Path(args[0]).suffix.lower()!=".json":
    raise ValueError("Provide -- path/to/new-report.json")
graph = bpy.context.evaluated_depsgraph_get()
scene = bpy.context.scene
objects = sorted(bpy.context.view_layer.objects,key=lambda o:o.name)
report = dict(blender=bpy.app.version_string, scene=scene.name, frame=scene.frame_current,
              units=scene.unit_settings.system, scale_length=scene.unit_settings.scale_length,
              meshes=[inspect_mesh(o,graph) for o in objects if o.type=="MESH"])
with Path(args[0]).open("x", encoding="utf-8") as output:
    json.dump(report,output,indent=2)
print("Mesh records:",len(report["meshes"]))
