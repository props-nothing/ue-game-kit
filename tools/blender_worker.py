"""MCP tools for one isolated Blender session, running on Blender's main thread."""
import json
import math
from pathlib import Path
import re
import sys
import uuid
import bpy

VECTOR={"type":"array","items":{"type":"number"},"minItems":3,"maxItems":3}
NAME={"type":"string","pattern":"^[A-Za-z][A-Za-z0-9_]{0,47}$"}
TOOLS={}


def tool(name,description,**props):
    TOOLS[name]=dict(name=name,description=description,
                     inputSchema=dict(type="object",properties=props,required=list(props),additionalProperties=False))


tool("inspect_scene","List meshes, locations, materials and Blender version in this isolated session.")
tool("create_primitive","Create a mesh in this scratch scene at the origin.",name_id=NAME,
     shape={"type":"string","enum":["cube","sphere","cylinder","plane"]})
tool("transform_mesh","Set location in scene units, XYZ angles in degrees and positive scale.",
     name_id=NAME,location=VECTOR,rotation=VECTOR,scale=VECTOR)
tool("surface","Set the object's Principled BSDF base color (linear RGB), metallic and roughness.",
     name_id=NAME,color=VECTOR,metallic={"type":"number"},roughness={"type":"number"})
tool("remove_mesh","Remove a mesh created in this scratch session.",name_id=NAME)
tool("save_copy","Write a new .blend snapshot below Art/GameKitExports in the game. Returns its path.",
     name_id=NAME)


def inspect():
    bpy.context.view_layer.update()
    return dict(blender=bpy.app.version_string,scene=bpy.context.scene.name,
                objects=[dict(name=obj.name,location=list(obj.location),dimensions=list(obj.dimensions),
                              vertices=len(obj.data.vertices),materials=[m.name for m in obj.data.materials if m])
                         for obj in bpy.context.scene.objects if obj.type=="MESH"])


def number(n):
    return type(n) in (float,int) and math.isfinite(n) and abs(n)<=1e6


def execute(name,params):
    props=TOOLS[name]["inputSchema"]["properties"]
    if not isinstance(params,dict) or set(params)!=set(props):
        raise ValueError("Check required tool arguments")
    if name=="inspect_scene":
        return inspect()
    key=params["name_id"]
    if not isinstance(key,str) or not re.fullmatch(NAME["pattern"],key):
        raise ValueError("Use a short identifier starting with a letter")
    for k,schema in props.items():
        v=params[k]
        if schema==VECTOR and not (isinstance(v,list) and len(v)==3 and all(map(number,v))):
            raise ValueError("Expected three finite numbers for "+k)
    if name=="save_copy":
        root=Path(__file__).resolve().parents[2]
        if not any(root.glob("*.uproject")):
            raise ValueError("Run from an installed game")
        dest=root/"Art"/"GameKitExports"
        if dest.resolve()!=dest:
            raise ValueError("Export path must stay in the game")
        dest.mkdir(parents=True,exist_ok=True)
        path=dest/(key+"_"+uuid.uuid4().hex+".blend")
        if "FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(path),copy=True):
            raise RuntimeError("Blender save failed")
        return {"path":str(path)}
    obj=bpy.data.objects.get(key)
    if name=="create_primitive":
        if obj:
            raise ValueError("Name in use")
        shapes={"cube":bpy.ops.mesh.primitive_cube_add,"sphere":bpy.ops.mesh.primitive_uv_sphere_add,
                "plane":bpy.ops.mesh.primitive_plane_add,"cylinder":bpy.ops.mesh.primitive_cylinder_add}
        shapes[params["shape"]](location=(0,0,0))
        bpy.context.object.name=key
    elif not obj or obj.type!="MESH":
        raise ValueError("Unknown mesh")
    elif name=="transform_mesh":
        if min(params["scale"])<=0:
            raise ValueError("Scale must be positive")
        obj.location=params["location"]
        obj.rotation_euler=tuple(map(math.radians,params["rotation"]))
        obj.scale=params["scale"]
    elif name=="surface":
        if not all(number(v) and 0<=v<=1 for v in [*params["color"],params["metallic"],params["roughness"]]):
            raise ValueError("Use values from 0 to 1")
        mat=obj.active_material or bpy.data.materials.new(name=key+"_Surface")
        if bpy.app.version < (5,0,0):
            mat.use_nodes=True
        shader=mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value=(*params["color"],1)
        shader.inputs["Metallic"].default_value=params["metallic"]
        shader.inputs["Roughness"].default_value=params["roughness"]
        obj.active_material=mat
    elif name=="remove_mesh":
        mesh=obj.data
        bpy.data.objects.remove(obj,do_unlink=True)
        if mesh.users==0:
            bpy.data.meshes.remove(mesh)
    return inspect()


def handle(req):
    method=req["method"]
    params=req.get("params",{})
    if method=="initialize":
        versions=("2025-11-25","2025-06-18","2025-03-26","2024-11-05")
        version=params.get("protocolVersion")
        return dict(protocolVersion=version if version in versions else versions[0],
                    capabilities={"tools":{"listChanged":False}},
                    serverInfo={"name":"game-kit-blender","version":"1.1.0"})
    if method=="ping":
        return {}
    if method=="tools/list":
        return {"tools":list(TOOLS.values())}
    if method=="tools/call" and params.get("name") in TOOLS:
        try:
            value=execute(params["name"],params.get("arguments",{}))
            return {"content":[{"type":"text","text":json.dumps(value)}]}
        except Exception as exc:
            return {"isError":True,"content":[{"type":"text","text":str(exc)}]}
    raise ValueError("Unknown MCP method or tool")


bpy.ops.wm.read_factory_settings(use_empty=True)
for line in sys.stdin.buffer:
    reply={"jsonrpc":"2.0","id":None}
    try:
        request=json.loads(line)
        if "id" not in request:
            continue
        reply["id"]=request["id"]
        reply["result"]=handle(request)
    except Exception as exc:
        reply["error"]={"code":-32601,"message":str(exc)}
    print("KIT_MCP:"+json.dumps(reply),flush=True)
