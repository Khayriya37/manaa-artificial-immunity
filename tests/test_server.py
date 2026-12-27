import unittest,threading,socket,json,tempfile
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from server import make_server,Lab
from ecosystem import default_config
class Integration(unittest.TestCase):
    def setUp(self):
        self.s=make_server(0,None,True);self.t=threading.Thread(target=self.s.serve_forever,daemon=True);self.t.start();self.url=f"http://127.0.0.1:{self.s.server_port}"
    def tearDown(self):self.s.shutdown();self.s.server_close();self.t.join(timeout=2)
    def req(self,op,p=None,h=None):
        headers=dict(h or {})
        if p is not None:headers.update({"Content-Type":"application/json","X-Manaa-Request":"local"})
        r=Request(self.url+"/api/"+op,data=None if p is None else json.dumps(p).encode(),headers=headers)
        with urlopen(r,timeout=40) as q:return json.load(q)
    def test_loopback_and_idle(self):
        with socket.create_connection(("127.0.0.1",self.s.server_port)):self.assertTrue(self.req("health")["test"])
        with self.assertRaises(HTTPError):self.req("health",h={"Host":"example.invalid"})
        with self.assertRaises(HTTPError):self.req("step",{},{"Origin":"https://example.invalid"})
    def test_workflow(self):
        cfg=default_config();cfg.update(steps=12,strategy="evolutionary",require_approval=True)
        initial=self.req("new",{"config":cfg})["state"]
        state=self.req("step",{})["state"];self.assertEqual(state["tick"],1)
        r=next(x for x in state["recommendations"] if x["status"]=="pending");self.assertTrue(r["candidate_scores"])
        with self.assertRaises(HTTPError):self.req("decision",{"recommendation_id":r["id"],"decision":"modify","action":"arbitrary_command"})
        self.req("decision",{"recommendation_id":r["id"],"decision":"approve"});state=self.req("step",{})["state"]
        self.assertTrue(state["metrics"]["resource_conserved"])
        self.assertEqual(state["metrics"]["resource_total"],initial["metrics"]["resource_total"])
        self.assertEqual(self.req("replay",{"tick":0})["state"]["tick"],0)
        self.assertEqual(self.req("state")["state"]["tick"],2)
        self.assertTrue(self.req("state")["archive"])
        self.assertTrue(self.req("new",{"config":cfg})["state"]["immune_memory"])
        a=self.req("anomalies",{"seed":42,"train_size":80,"test_size":80});self.assertIn("median_mad",a["result"]["summary"]);self.assertTrue(a["report"]["ar"])
        e=self.req("experiment",{"config":cfg,"runs":2});self.assertEqual(len(e["result"]["summary"]),4);self.assertTrue(e["csv"])
        c=self.req("coordination",{"config":cfg,"runs":2});self.assertEqual(len(c["result"]["summary"]),3)
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"memory.json";l=Lab(p);c=default_config();c.update(steps=12,strategy="evolutionary",require_approval=False);l.act("/api/new",{"config":c})
            for _ in range(4):l.act("/api/step",{})
            self.assertTrue(p.exists());self.assertTrue(l.archive)
            again=Lab(p);self.assertEqual(again.state()["state"]["tick"],4);self.assertEqual(len(again.archive),len(l.archive))
            self.assertTrue(again.act("/api/new",{"config":c})["state"]["immune_memory"])
if __name__=="__main__":unittest.main()
