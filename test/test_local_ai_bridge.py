import importlib.util,json,unittest
from pathlib import Path
from unittest.mock import patch
spec=importlib.util.spec_from_file_location("bridge",Path(__file__).parents[1]/"scripts"/"local_ai_bridge.py")
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
class Resp:
 status=200
 def __init__(self,x):self.x=x
 def __enter__(self):return self
 def __exit__(self,*a):return False
 def read(self,n):return json.dumps(self.x).encode()
class Tests(unittest.TestCase):
 def test_loopback_allowlist(self):
  for u in ("https://127.0.0.1","http://example.com","http://192.168.1.2","http://127.0.0.1/path","http://u:p@127.0.0.1"):
   with self.subTest(u=u),self.assertRaises(ValueError):mod.validate(u)
  self.assertEqual(mod.validate("http://127.0.0.1:11434"),"http://127.0.0.1:11434")
 def test_inventory_only_get_tags(self):
  with patch.object(mod.urllib.request,"build_opener") as b:
   o=b.return_value;o.open.return_value=Resp({"models":[{"name":"qwen:3b","size":42}]});r=mod.inventory("http://127.0.0.1:11434")
  self.assertEqual(r["model_count"],1);self.assertEqual(o.open.call_args.args[0].method,"GET");self.assertTrue(o.open.call_args.args[0].full_url.endswith("/api/tags"))
 def test_timeout_and_proxy_bypass(self):
  with patch.object(mod.urllib.request,"build_opener") as b:
   o=b.return_value;o.open.return_value=Resp({"models":[]});mod.inventory("http://localhost:11434",2);self.assertEqual(o.open.call_args.kwargs["timeout"],2);b.assert_called_once()
 def test_prompt_guards_and_required_inputs(self):
  x=mod.build_prompt("Book","Review outline","Do not edit original")
  self.assertIn("Mark unknowns",x);self.assertIn("Do not publish",x);self.assertIn("Do not overwrite manuscripts",x)
  with self.assertRaises(ValueError):mod.build_prompt("","Review")
if __name__=="__main__":unittest.main()
