"""Loopback UE and isolated Blender checks for the installed project."""
import argparse
import http.client
import json
import os
from pathlib import Path
import subprocess
import sys

INIT = dict(protocolVersion="2025-11-25", capabilities={},
            clientInfo={"name":"ue-game-kit","version":"1.1.0"})
PROBE = "game_kit_probe.GameKitProbe"


def packet(method, params, number=None):
    msg = dict(jsonrpc="2.0",method=method,params=params)
    if number is not None:
        msg["id"]=number
    return msg


def result(message, number):
    if message.get("id") != number or "result" not in message:
        raise ValueError(str(message.get("error","Unexpected MCP reply"))[:450])
    data=message["result"]
    if data.get("isError"):
        raise ValueError(str(data.get("content"))[:650])
    return data


class Unreal:
    def __init__(self, port):
        self.port=port
        self.headers={"Content-Type":"application/json","Accept":"application/json, text/event-stream"}
        self.number=0

    def request(self, method, params, notify=False):
        self.number+=1
        conn=http.client.HTTPConnection("127.0.0.1",self.port,timeout=12)
        try:
            msg=packet(method,params,None if notify else self.number)
            conn.request("POST","/mcp",json.dumps(msg),self.headers)
            response=conn.getresponse()
            if response.status not in (200,202,204):
                raise ValueError(f"Unreal MCP HTTP {response.status}")
            session=response.getheader("Mcp-Session-Id")
            if session:
                self.headers["Mcp-Session-Id"]=session
            if notify:
                return
            if "text/event-stream" in response.getheader("Content-Type",""):
                for line in response:
                    if line.startswith(b"data:"):
                        reply=json.loads(line[5:])
                        if reply.get("id")==self.number:
                            return result(reply,self.number)
                raise ValueError("MCP event stream ended without a reply")
            return result(json.loads(response.read(8*1024*1024)),self.number)
        finally:
            conn.close()

    def close(self):
        if "Mcp-Session-Id" in self.headers:
            conn=http.client.HTTPConnection("127.0.0.1",self.port,timeout=2)
            try:
                conn.request("DELETE","/mcp",headers=self.headers)
                conn.getresponse().close()
            except (OSError,http.client.HTTPException):
                pass
            finally:
                conn.close()

    def call(self,name,args):
        output=self.request("tools/call",dict(name=name,arguments=args))
        return "\n".join(chunk["text"] for chunk in output["content"] if chunk["type"]=="text")

    def connect(self):
        init=self.request("initialize",INIT)
        self.headers["Mcp-Protocol-Version"]=init["protocolVersion"]
        self.request("notifications/initialized",{},True)
        tools={t["name"]:t for t in self.request("tools/list",{})["tools"]}
        self.dispatch="call_tool" in tools and "list_toolsets" in tools
        catalog=self.call("list_toolsets",{}) if self.dispatch else "\n".join(tools)
        if PROBE not in catalog:
            raise ValueError("GameKitProbe missing. Restart the configured editor and check the port.")
        if "EditorToolset" not in catalog and "editor_toolset" not in catalog:
            raise ValueError("Editor toolsets missing. Enable EditorToolset or AllToolsets and restart.")
        if self.dispatch:
            self.props=tools["call_tool"]["inputSchema"]["properties"]

    def probe(self,method,**args):
        if self.dispatch:
            params={"tool_name":method,"toolset_name":PROBE,"arguments":args}
            if "toolset_name" not in self.props:
                params={("tool_name" if "tool_name" in self.props else "name"):PROBE+"."+method,
                        "arguments":args}
            data=self.call("call_tool",params)
        else:
            data=self.call(PROBE+"."+method,args)
        value=json.loads(data)
        if isinstance(value,dict):
            value=value.get("returnValue",value.get("return_value",value))
        return json.loads(value) if isinstance(value,str) else value


def check_unreal(project,port,smoke):
    client=Unreal(port)
    try:
        client.connect()
        info=client.probe("inspect_game")
        if Path(info["project"]).resolve()!=project.parent or info["game"]!=project.stem:
            raise ValueError(f"Wrong project on port {port}. No scene change requested.")
        engine=json.loads(project.read_text(encoding="utf-8-sig")).get("EngineAssociation")
        if engine in ("5.8","5.9") and not info["engine"].startswith(engine+"."):
            raise ValueError("Engine version mismatch")
        if not info["world"]:
            raise ValueError("No editor world loaded")
        if smoke:
            info=client.probe("probe_scene",expected_root=str(project.parent),expected_game=project.stem)
            if info.get("moved_x")!=42 or info.get("removed") is not True:
                raise ValueError("Transient actor move or cleanup failed")
        return info
    finally:
        client.close()


def check_blender(root,smoke):
    calls=[("inspect_scene",{})]
    if smoke:
        calls += [("create_primitive",dict(name_id="ProbeCube",shape="cube")),
                  ("transform_mesh",dict(name_id="ProbeCube",location=[4,2,1],rotation=[0,0,0],scale=[1,1,1])),
                  ("surface",dict(name_id="ProbeCube",color=[0.1,0.2,0.3],roughness=0.4,metallic=0)),
                  ("remove_mesh",dict(name_id="ProbeCube"))]
    messages=[packet("initialize",INIT,1),packet("notifications/initialized",{}),packet("tools/list",{},2)]
    messages.extend(packet("tools/call",dict(name=name,arguments=args),i)
                    for i,(name,args) in enumerate(calls,3))
    proc=subprocess.run([sys.executable,"GameKit/tools/blender_mcp.py"],cwd=root,
                        input="".join(json.dumps(m)+"\n" for m in messages),
                        capture_output=True,text=True,timeout=60)
    if proc.returncode:
        raise ValueError("Blender startup failed: "+proc.stderr[-500:])
    replies=[result(json.loads(line),i) for i,line in enumerate(proc.stdout.splitlines(),1)]
    if len(replies)!=2+len(calls) or replies[0]["serverInfo"]["name"]!="game-kit-blender":
        raise ValueError("Incomplete Blender MCP response")
    if not {n for n,_ in calls} <= {t["name"] for t in replies[1]["tools"]}:
        raise ValueError("Missing Blender tools")
    scenes=[json.loads(r["content"][0]["text"]) for r in replies[2:]]
    if smoke and (scenes[2]["objects"][0]["location"]!=[4,2,1]
                  or not scenes[3]["objects"][0]["materials"] or scenes[-1]["objects"]):
        raise ValueError("Blender move, material or cleanup failed")
    return dict(version=scenes[0]["blender"],tools=len(replies[1]["tools"]),scene_test=smoke)


def check(project,port=8000,smoke=False,only="both"):
    failures=0
    for target,fn in [("unreal",lambda:check_unreal(project,port,smoke)),
                      ("blender",lambda:check_blender(project.parent,smoke))]:
        if only not in ("both",target):
            continue
        try:
            print(target,"PASS",fn())
        except (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError,
                http.client.HTTPException,subprocess.TimeoutExpired) as exc:
            print(target,"FAIL",exc,file=sys.stderr)
            failures+=1
    return int(bool(failures))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--port",type=int,default=8000)
    p.add_argument("--smoke",action="store_true")
    p.add_argument("--only",choices=["both","unreal","blender"],default="both")
    args=p.parse_args()
    projects=list(Path(__file__).resolve().parents[2].glob("*.uproject"))
    if len(projects)!=1:
        sys.exit("Run the installed copy from a game with one .uproject")
    sys.exit(check(projects[0],args.port,args.smoke,args.only))
