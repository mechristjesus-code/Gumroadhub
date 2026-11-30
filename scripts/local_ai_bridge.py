#!/usr/bin/env python3
import argparse,json,sys,urllib.error,urllib.parse,urllib.request
ALLOWED={"127.0.0.1","::1","localhost"}
def validate(url):
 p=urllib.parse.urlsplit(url)
 if p.scheme!="http" or p.hostname not in ALLOWED or p.username or p.password or p.query or p.fragment or p.path not in ("","/"): raise ValueError("Only plain HTTP loopback Ollama base URLs are allowed")
 return url.rstrip("/")
def inventory(url,timeout=3):
 base=validate(url);req=urllib.request.Request(base+"/api/tags",headers={"Accept":"application/json"},method="GET");op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
 try:
  with op.open(req,timeout=timeout) as r:
   if r.status!=200: raise RuntimeError("Local Ollama returned HTTP "+str(r.status))
   data=json.loads(r.read(2000001).decode())
 except urllib.error.URLError as e: raise RuntimeError("Local Ollama unavailable: "+str(e.reason)) from e
 if not isinstance(data,dict) or not isinstance(data.get("models"),list): raise RuntimeError("Unexpected model inventory response")
 models=[{"name":m["name"],"size_bytes":m.get("size"),"modified_at":m.get("modified_at")} for m in data["models"] if isinstance(m,dict) and isinstance(m.get("name"),str)]
 return {"endpoint":base,"mode":"LOCAL_READ_ONLY_INVENTORY","model_count":len(models),"models":models,"notice":"GET /api/tags only; no model loaded and no prompt sent."}
def build_prompt(title,task,constraints=""):
 if not title.strip() or not task.strip(): raise ValueError("Title and task are required")
 return "ROLE: Local ebook editorial assistant\nPROJECT: "+title+"\nTASK: "+task+"\nOWNER CONSTRAINTS: "+(constraints or "Use only owner-supplied facts.")+"\nSAFETY: Mark unknowns. Do not invent contents, quotations, testimonials, statistics, credentials, rights, or sales. Do not overwrite manuscripts. Return suggestions only. Do not publish, upload, email, or call external services.\n"
def main(argv=None):
 p=argparse.ArgumentParser();s=p.add_subparsers(dest="cmd",required=True);i=s.add_parser("inventory");i.add_argument("--url",default="http://127.0.0.1:11434");i.add_argument("--timeout",type=float,default=3);q=s.add_parser("prompt");q.add_argument("--title",required=True);q.add_argument("--task",required=True);q.add_argument("--constraints",default="");a=p.parse_args(argv)
 try:
  if a.cmd=="inventory":
   if not 0<a.timeout<=15:p.error("timeout must be >0 and <=15")
   print(json.dumps(inventory(a.url,a.timeout),indent=2))
  else:print(build_prompt(a.title,a.task,a.constraints),end="")
 except (ValueError,RuntimeError) as e:print("ERROR:",e,file=sys.stderr);return 2
 return 0
if __name__=="__main__":raise SystemExit(main())
