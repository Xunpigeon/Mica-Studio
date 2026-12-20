"""Mica local stdio MCP bridge. Use a dedicated local directory."""
import json, os, sys, time, uuid
from pathlib import Path

folder = Path(sys.argv[1]).expanduser().resolve()
folder.mkdir(parents=True, exist_ok=True)
schema = {"type":"object", "properties":{
    "action":{"enum":["info","layer","color","line"],"type":"string"},
    "name":{"type":"string","maxLength":35},
    "color":{"type":"string","pattern":"^#[0-9a-fA-F]{6}$"},
    **{k:{"type":"number"} for k in ["x","y","x2","y2","width"]}
}, "required":["action"], "additionalProperties":False}
tool = {"name":"mica_draw","description":"Mica personal canvas. info returns dimensions; layer creates a new layer named name; color uses #RRGGBB; line draws x,y to x2,y2 with width in pixels. Changes are undoable.","inputSchema":schema}

def execute(args):
    key = uuid.uuid4().hex
    tmp = folder / (key + ".tmp")
    tmp.write_text(json.dumps(dict(id=key,time=int(1000*time.time()),args=args),allow_nan=False),encoding="utf8")
    os.replace(tmp,folder/"request.json")
    for _ in range(45):
        time.sleep(.2)
        try:
            response=json.loads((folder/"response.json").read_text(encoding="utf8"))
        except (OSError,ValueError):
            continue
        if response.get("id")==key:
            return {"content":[{"type":"text","text":json.dumps(response.get("error",response.get("result")),ensure_ascii=False)}],"isError":"error" in response}
    raise TimeoutError("Open a personal canvas and connect the same folder in Mica Plugin Store.")

def dispatch(m):
    method=m["method"]
    if method=="initialize":
        v=m.get("params",{}).get("protocolVersion")
        return {"protocolVersion":v if v in ("2024-11-05","2025-03-26","2025-06-18","2025-11-25") else "2025-06-18","capabilities":{"tools":{}},"serverInfo":{"name":"mica","version":"0.4.2"}}
    if method=="ping":return {}
    if method=="tools/list":return {"tools":[tool]}
    if method=="tools/call" and m["params"]["name"]==tool["name"]:return execute(m["params"]["arguments"])
    raise LookupError(method)

for line in sys.stdin.buffer:
    reply={"jsonrpc":"2.0","id":None}
    try:
        m=json.loads(line)
        if "id" not in m:continue
        reply["id"]=m["id"]
        reply["result"]=dispatch(m)
    except Exception as e:
        reply["error"]={"code":-32601 if isinstance(e,LookupError) else -32603,"message":str(e)}
    sys.stdout.buffer.write((json.dumps(reply)+"\n").encode())
    sys.stdout.buffer.flush()
