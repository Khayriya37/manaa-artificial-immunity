"""MANA'A fictional software ecosystem laboratory. No host operations."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from pathlib import Path
import argparse,json,os,threading,webbrowser
from ecosystem import Ecosystem,default_config,validate,validate_memory
from research import anomaly_benchmark,run_experiment,compare_coordination,export_csv,report

ROOT=Path(__file__).resolve().parent
VERSION="0.1.0"
MIME={"/":("index.html","text/html; charset=utf-8"),"/app.js":("app.js","application/javascript; charset=utf-8"),"/style.css":("style.css","text/css; charset=utf-8")}
CSP="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; font-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"
MAX=100_000
class Lab:
    def __init__(self,path=None,test=False):
        self.test=test;self.path=Path(path) if path else None;self.lock=threading.RLock();self.sim=Ecosystem(default_config())
        self.archive=[]
        if self.path and self.path.exists():
            try:
                doc=json.loads(self.path.read_text(encoding="utf-8"))
                if doc.get("app")=="MANAA" and isinstance(doc.get("state"),dict):
                    self.sim=Ecosystem.from_state(doc["state"]);self.archive=doc.get("archive",[]);self.archive=validate_memory(self.archive[-250:]) if isinstance(self.archive,list) else []
            except (ValueError,KeyError,TypeError,OSError):
                # Preserve the existing file, do not overwrite bad data.
                self.path=None;self.sim=Ecosystem(default_config());self.archive=[]
    def remember(self):
        current=self.sim.snapshot().get("immune_memory",[])
        for item in current:
            if isinstance(item,dict) and not any(x.get("id")==item.get("id") for x in self.archive if isinstance(x,dict)):self.archive.append(item)
        self.archive=self.archive[-250:]
    def persist(self):
        if self.path:
            self.path.parent.mkdir(parents=True,exist_ok=True)
            tmp=self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps({"app":"MANAA","state":self.sim.snapshot(),"archive":self.archive},ensure_ascii=False,allow_nan=False),encoding="utf-8")
            os.replace(tmp,self.path)
    def state(self):return {"state":self.sim.snapshot(),"archive":self.archive,"persistent":bool(self.path),"test":self.test}
    def act(self,route,p):
        if route=="/api/anomalies":
            output=anomaly_benchmark(seed=int(p.get("seed",42)),train_size=int(p.get("train_size",160)),test_size=int(p.get("test_size",160)))
            return {"result":output,"csv":export_csv(output),"report":report(anomaly_result=output)}
        if route in ("/api/experiment","/api/coordination"):
            config=validate(p.get("config",{}));config["require_approval"]=False
            if route=="/api/coordination":
                output=compare_coordination(config,runs=int(p.get("runs",12)),seed=config["seed"],strategy=config["strategy"])
                return {"result":output,"csv":export_csv(output),"report":report(coordination=output)}
            output=run_experiment(config,runs=int(p.get("runs",12)),seed=config["seed"])
            return {"result":output,"csv":export_csv(output),"report":report(experiment=output)}
        with self.lock:
            if route=="/api/new":
                self.remember();self.sim=Ecosystem(validate(p.get("config",{})),memory=self.archive)
            elif route=="/api/step":self.sim.step()
            elif route=="/api/pause":self.sim.pause()
            elif route=="/api/replay":return {"state":self.sim.replay(int(p["tick"])),"archive":self.archive,"persistent":bool(self.path),"test":self.test}
            elif route=="/api/decision":self.sim.decide(str(p["recommendation_id"]),str(p["decision"]),p.get("action"),p.get("amount"),p.get("donor_id"),p.get("priority"))
            elif route=="/api/agent":self.sim.set_agent_availability(str(p["agent_id"]),p["availability"])
            elif route=="/api/priority":self.sim.set_priority(str(p["component_id"]),p["priority"])
            else:raise ValueError("Unknown operation")
            self.remember();self.persist();return self.state()
class Handler(BaseHTTPRequestHandler):
    server_version="MANAA/0.1"
    def setup(self):super().setup();self.connection.settimeout(10)
    def log_message(self,*args):pass
    def allowed(self):
        h=f"127.0.0.1:{self.server.server_port}"
        return self.headers.get("Host")==h and self.headers.get("Origin",f"http://{h}")==f"http://{h}"
    def send(self,code,kind,raw):
        self.send_response(code);self.send_header("Content-Type",kind);self.send_header("Content-Length",str(len(raw)));self.send_header("Cache-Control","no-store");self.send_header("Content-Security-Policy",CSP);self.send_header("X-Content-Type-Options","nosniff");self.send_header("Referrer-Policy","no-referrer");self.end_headers();self.wfile.write(raw)
    def out(self,obj,code=200):self.send(code,"application/json; charset=utf-8",json.dumps(obj,ensure_ascii=False,allow_nan=False).encode("utf-8"))
    def do_GET(self):
        if not self.allowed():return self.out({"error":"Local origin required"},403)
        route=urlsplit(self.path).path
        if route in MIME:
            f,kind=MIME[route];self.send(200,kind,(ROOT/"web"/f).read_bytes())
        elif route=="/api/health":self.out({"app":"MANAA","version":VERSION,"offline":True,"synthetic_only":True,"test":self.server.lab.test})
        elif route=="/api/bootstrap":self.out({"config":default_config(),"test":self.server.lab.test})
        elif route=="/api/state":
            with self.server.lab.lock:self.out(self.server.lab.state())
        else:self.out({"error":"Not found"},404)
    def do_POST(self):
        if not self.allowed() or self.headers.get("X-Manaa-Request")!="local":return self.out({"error":"Local application required"},403)
        if self.headers.get("Content-Type","").split(";")[0]!="application/json":return self.out({"error":"JSON required"},415)
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=MAX:raise ValueError("Invalid body length")
            p=json.loads(self.rfile.read(n))
            if not isinstance(p,dict):raise ValueError("Object required")
            self.out(self.server.lab.act(urlsplit(self.path).path,p))
        except (ValueError,TypeError,KeyError,OverflowError) as e:self.out({"error":str(e)[:240]},400)
        except Exception:self.out({"error":"Local simulation failed; no host actions performed."},500)
def make_server(port=8786,path=None,test=False):
    s=ThreadingHTTPServer(("127.0.0.1",port),Handler);s.lab=Lab(path,test);return s
def main():
    p=argparse.ArgumentParser();p.add_argument("--port",type=int,default=8786);p.add_argument("--no-open",action="store_true");p.add_argument("--test-server",action="store_true");p.add_argument("--data-dir",type=Path);a=p.parse_args()
    data=a.data_dir or Path(os.environ.get("LOCALAPPDATA",Path.home()))/"ManaaResearch"
    try:s=make_server(a.port,None if a.test_server else data/"memory.json",a.test_server)
    except OSError:
        if not a.test_server and not a.no_open:
            from urllib.request import urlopen
            try:
                with urlopen(f"http://127.0.0.1:{a.port}/api/health",timeout=3) as r:h=json.load(r)
                if h.get("app")=="MANAA" and not h.get("test"):webbrowser.open(f"http://127.0.0.1:{a.port}/");return
            except Exception:pass
        raise SystemExit("MANA'A local port unavailable")
    url=f"http://127.0.0.1:{s.server_port}/";print("MANA'A isolated simulation:",url,flush=True)
    if not a.no_open:threading.Timer(.5,lambda:webbrowser.open(url)).start()
    try:s.serve_forever()
    except KeyboardInterrupt:pass
    finally:s.server_close()
if __name__=="__main__":main()
