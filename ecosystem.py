"""MANA'A fictional artificial immunity ecosystem: deterministic model only.

All components, resource units, observations and recovery actions are virtual.
No command execution, files, real hosts, network, or generated attack behaviour.
"""
from __future__ import annotations
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from math import ceil,isfinite
from random import Random
from statistics import mean
import re
VERSION="1.0.0"
MAX_STEPS=120;MAX_MEMORY=256
STRATEGIES=("static","single","cooperative","evolutionary")
COORDINATIONS=("centralised","decentralised","hybrid")
FAMILIAR=("service_degradation","resource_pressure","workload_spike","dependency_delay","backup_unavailable","agent_unavailability")
FAILURES=FAMILIAR+("unseen_combination",)
SCENARIOS=("mixed","familiar","unseen","combined")+FAILURES
ACTIONS=("redistribute_resource","restart_service","restore_backup","adjust_workload","reprioritize")
ACTION_LABELS={
 "redistribute_resource":("Redistribute virtual support units","إعادة توزيع موارد الدعم الافتراضية"),
 "restart_service":("Simulate service restart","محاكاة إعادة تشغيل الخدمة"),
 "restore_backup":("Use fictional backup recovery","استخدام استعادة نسخة احتياطية افتراضية"),
 "adjust_workload":("Temporarily adjust admitted workload","تعديل عبء العمل المقبول مؤقتا"),
 "reprioritize":("Adjust fictional recovery priority","تعديل أولوية الاستعادة الافتراضية")}
FAILURE_LABELS={
 "service_degradation":("Generic service degradation","تراجع الخدمة الافتراضية"),
 "resource_pressure":("Generic resource pressure","ضغط الموارد الافتراضية"),
 "workload_spike":("Generic workload surge","ارتفاع عبء العمل الافتراضي"),
 "dependency_delay":("Fictional dependency delay","تأخر الاعتمادية الافتراضية"),
 "backup_unavailable":("Fictional backup temporarily unavailable","عدم توفر النسخة الاحتياطية الافتراضية مؤقتا"),
 "agent_unavailability":("Simulated support agent unavailable","عدم توفر وكيل الدعم الافتراضي"),
 "unseen_combination":("Unseen combination of benign failure symptoms","مجموعة جديدة من أعراض الأعطال غير الضارة")}
AGENT_SPECS=(
 ("sentinel","Sentinel monitoring","المراقبة","Observe synthetic component telemetry"),
 ("diagnostic","Diagnostic coordination","التشخيص","Interpret synthetic state and symptoms"),
 ("recovery","Recovery planning","تخطيط الاستعادة","Recommend finite predefined virtual actions"),
 ("memory","Immune memory","الذاكرة المناعية","Retrieve synthetic historical outcomes"),
 ("coordinator","Coordination","التنسيق","Prioritise hypothetical recommendations"),
 ("supervisor","Supervisory review","المراجعة الإشرافية","Check advisory workflow; no real authority"))
SIGNATURE_KEYS=("backlog_pressure","resource_pressure","workload_ratio","error_rate","latency_ratio","dependency_loss")
ASSUMPTIONS=[
 "All applications, databases, dependencies, telemetry and generic benign failures are fictional. No real infrastructure or exploit details.",
 "Resource units are durable abstract support units; simulated transfers conserve inventory and never modify real hosts or systems.",
 "Health, availability, failure telemetry and recovery rates are illustrative model outcomes, not measured service security or real operational performance.",
 "Strategies are deterministic hypothetical coordination/recovery policies. No local language model or autonomous operational agent is implied.",
 "Each action is one finite predefined simulation option; backup and restart are purely numeric state transitions, not file restoration or commands.",
 "Evolutionary selection scores bounded predefined candidate actions against cloned virtual state; no code generation, training or host execution.",
 "Immune memory records observed synthetic after-action changes. Similarity and confidence are uncalibrated indices, not probabilities or causal proof.",
 "Human approvals are exercise decisions only; automatic policy mode also changes only isolated fictional state.",
]

def default_config():
    return dict(seed=42,name="Fictional adaptive immunity exercise",steps=24,interval_minutes=5,apps=6,dbs=3,
      coordination="hybrid",strategy="cooperative",scenario="mixed",severity=3,require_approval=False,
      agent_availability=95,resource_scale=1.0,uncertainty=1.0)

def _num(v,label,lo,hi,integer=False):
    if isinstance(v,bool):raise ValueError(f"{label} must be numeric.")
    try:n=float(v)
    except (TypeError,ValueError,OverflowError):raise ValueError(f"{label} must be numeric.") from None
    if not isfinite(n) or not lo<=n<=hi or (integer and not n.is_integer()):raise ValueError(f"{label} must be {'an integer' if integer else 'a number'} between {lo} and {hi}.")
    return int(n) if integer else n

def _bool(v,label):
    if isinstance(v,bool):return v
    if isinstance(v,(str,int)):
        if str(v).lower() in ("1","true","yes","on"):return True
        if str(v).lower() in ("0","false","no","off"):return False
    raise ValueError(f"{label} must be boolean.")

def _rng(seed,*parts):return Random(int.from_bytes(sha256(repr((seed,*parts)).encode()).digest()[:16],"big"))
def _sid(prefix,*parts):return prefix+"-"+sha256(repr(parts).encode()).hexdigest()[:16]
def _clip(x,lo=0,hi=100):return max(lo,min(hi,x))

def validate(config=None):
    if config is None:config={}
    if not isinstance(config,dict):raise ValueError("Configuration must be an object.")
    d=default_config();d.update({k:deepcopy(v) for k,v in config.items() if k in d})
    if not isinstance(d["name"],str) or not 1<=len(d["name"].strip())<=160:raise ValueError("Enter a fictional exercise name of 1–160 characters.")
    d["name"]=d["name"].strip()
    for k,allowed in (("coordination",COORDINATIONS),("strategy",STRATEGIES),("scenario",SCENARIOS)):
        if not isinstance(d[k],str) or d[k] not in allowed:raise ValueError(f"Unknown {k}.")
    for k,lo,hi in (("seed",0,2**32-1),("steps",1,MAX_STEPS),("interval_minutes",1,120),
      ("apps",2,12),("dbs",1,6),("severity",1,5),("agent_availability",0,100)):
        d[k]=_num(d[k],k,lo,hi,True)
    d["resource_scale"]=_num(d["resource_scale"],"Resource scale",.25,3)
    d["uncertainty"]=_num(d["uncertainty"],"Uncertainty",0,2)
    d["require_approval"]=_bool(d["require_approval"],"Require approval")
    return d

def _components(cfg):
    out=[]
    for kind,n,prefix in (("application",cfg["apps"],"APP"),("database",cfg["dbs"],"DB")):
        for i in range(n):
            cid=f"{prefix}-{i+1:02d}";r=_rng(cfg["seed"],"component",cid)
            resource=max(3,round(r.randint(12,30)*cfg["resource_scale"]))
            # Keep service demand tied to unscaled baseline resources so
            # resource sensitivity changes actual headroom. Separate draw.
            base_units=_rng(cfg["seed"],"component",cid).randint(12,30)
            demand=round(base_units*4*r.uniform(.60,.84));priority=r.randint(2,5)
            out.append(dict(id=cid,type=kind,name=f"Fictional {kind} {i+1:02d}",
              name_ar=f"{'تطبيق افتراضي' if kind=='application' else 'قاعدة بيانات افتراضية'} {i+1:02d}",
              priority=priority,resource_units=resource,resource_initial=resource,reserve=max(1,round(resource*.35)),
              capacity=resource*4,capacity_initial=base_units*4,base_workload=demand,workload=demand,admitted_workload=demand,
              health=100.0,availability=100.0,resource_access=100.0,error_rate=.5,latency_ms=30.0,
              backlog=0,generated_work=0,recovered_work=0,resource_utilisation=0.0,queue_pressure=0.0,dependency_health=100.0,
              service_delivered=demand,backup_quality=100.0,surge=0,restart_remaining=0,throttle=100,throttle_ticks=0,
              affected=False,failures=0,failure_category=None,first_affected_tick=None,first_recovered_tick=None,
              recovery_duration_minutes=None,last_recovery=0,recovery_capacity=0.0))
    return out

def _dependencies(cfg,components):
    out=[];dbs=[c["id"] for c in components if c["type"]=="database"]
    for app in (c for c in components if c["type"]=="application"):
        r=_rng(cfg["seed"],"fictional dependency",app["id"]);db=r.choice(dbs)
        out.append(dict(id=f"DEP-{len(out)+1:04d}",from_id=db,to_id=app["id"],type="fictional_service_dependency",status="available",unavailable_until=None))
    return out

def _failure_schedule(cfg,components):
    steps=cfg["steps"];scenario=cfg["scenario"];last=max(1,round(steps*.72))
    waves=min(15,max(2,ceil(steps/6)));ticks=sorted({min(steps,max(1,1+round(i*(last-1)/max(1,waves-1)))) for i in range(waves)})
    out=[]
    for tick in ticks:
        r=_rng(cfg["seed"],"wave",scenario,tick)
        count=min(len(components),max(1,round(len(components)*(.34 if scenario=="combined" else .18))))
        for cid in r.sample(sorted(c["id"] for c in components),count):
            sr=_rng(cfg["seed"],"failure",scenario,tick,cid)
            category=sr.choice(FAILURES) if scenario in ("mixed","combined") else sr.choice(FAMILIAR) if scenario=="familiar" else "unseen_combination" if scenario=="unseen" else scenario
            variation=max(.4,1+sr.uniform(-.30,.30)*cfg["uncertainty"])
            if category=="backup_unavailable":
                cid=sr.choice(sorted(c["id"] for c in components if c["type"]=="database"))
            out.append(dict(id=f"FAIL-{len(out)+1:04d}",tick=tick,component_id=cid,category=category,
               familiar=category in FAMILIAR,severity=cfg["severity"],variation=round(variation,6)))
    return out

def _derive(components,deps):
    by={c["id"]:c for c in components}
    # Databases have no upstream application dependencies in this abstract model.
    # Process databases first so application observation reflects upstream availability.
    for c in sorted(components,key=lambda c:c["type"]!="database"):
        upstream=[by[d["from_id"]]["availability"] if d["status"]=="available" else min(45,by[d["from_id"]]["availability"])
                  for d in deps if d["to_id"]==c["id"]]
        dh=mean(upstream) if upstream else 100
        c["dependency_health"]=round(dh,3)
        c["capacity"]=c["resource_units"]*4
        eff=c["capacity"]*c["resource_access"]/100*(.40+.60*dh/100)*(.55 if c["restart_remaining"]>0 else 1)
        admitted=c["workload"]*c["throttle"]/100
        c["admitted_workload"]=round(admitted,3)
        recovery=max(0,min(eff,(max(0,eff-admitted)*.65+eff*.12)*(.85+.05*c["priority"])))
        c["recovery_capacity"]=round(recovery,6)
        served=min(admitted,max(0,eff-min(c["backlog"],recovery)*.25))
        c["service_delivered"]=round(served,3)
        service_ratio=served/max(1,c["workload"])
        backlog_ratio=c["backlog"]/max(1,c["capacity_initial"]*2.2)
        availability=_clip(100*service_ratio*(1-min(.50,backlog_ratio*.40)))
        c["availability"]=round(availability,3)
        c["resource_utilisation"]=round(_clip(100*admitted/max(1,eff)),3)
        c["queue_pressure"]=round(_clip(100*c["backlog"]/max(1,c["capacity_initial"]),0,300),3)
        error=_clip(.5+(100-availability)*.45+min(10,backlog_ratio*8))
        latency=30+min(2000,80*admitted/max(1,eff)+180*backlog_ratio+2*(100-dh))
        c["error_rate"]=round(error,3);c["latency_ms"]=round(latency,3)
        c["health"]=round(_clip(.72*availability+.18*(100-min(100,error*2))+.10*(100-min(100,max(0,latency-30)*.15))),3)

def _signature(c):
    return dict(backlog_pressure=_clip(c["backlog"]/max(1,c["capacity_initial"]*2),0,1),
      resource_pressure=_clip(max(0,1-c["resource_access"]/100),0,1),
      workload_ratio=_clip(c["workload"]/max(1,c["capacity"]*1.5),0,1),error_rate=_clip(c["error_rate"]/100,0,1),
      latency_ratio=_clip(c["latency_ms"]/500,0,1),dependency_loss=_clip((100-c["dependency_health"])/100,0,1))

def _lesson(success):
    return ("A measured modelled improvement followed this virtual action; other simultaneous changes may explain it.",
            "لوحظ تحسن افتراضي بعد هذا الإجراء؛ قد تفسره تغييرات متزامنة أخرى.") if success else (
            "No clear measured improvement under the selected exercise check; re-evaluate alternatives.",
            "لم يظهر تحسن واضح في التحقق الافتراضي المحدد؛ راجع البدائل.")

def _success(dh,db):return bool((dh>=-.5 and db>0) or (dh>1 and db>=0))

def validate_memory(memory):
    if memory is None:return []
    if not isinstance(memory,list) or len(memory)>MAX_MEMORY:raise ValueError(f"Memory must contain at most {MAX_MEMORY} synthetic entries.")
    out=[];seen=set()
    for m in memory:
        if not isinstance(m,dict) or m.get("synthetic") is not True:raise ValueError("Only synthetic immune-memory records may be imported.")
        ident=m.get("id")
        if not isinstance(ident,str) or not re.fullmatch(r"MEM-[0-9a-f]{16}",ident):raise ValueError("Invalid synthetic memory identifier.")
        if ident in seen:continue
        seen.add(ident);action=m.get("action");kind=m.get("component_type")
        if action not in ACTIONS or kind not in ("application","database"):raise ValueError("Invalid virtual memory action or component type.")
        sig=m.get("signature")
        if not isinstance(sig,dict) or set(sig)!=set(SIGNATURE_KEYS):raise ValueError("Invalid synthetic memory signature.")
        normalized={k:round(_num(sig[k],k,0,1),6) for k in SIGNATURE_KEYS}
        start=_num(m.get("created_tick"),"Memory creation tick",0,MAX_STEPS,True)
        end=_num(m.get("outcome_tick"),"Memory outcome tick",start+1,MAX_STEPS,True)
        dh=_num(m.get("observed_delta_health"),"Memory health delta",-100,100)
        db=_num(m.get("observed_delta_backlog"),"Memory backlog delta",-1000000,1000000)
        success=_success(dh,db);lesson,lesson_ar=_lesson(success)
        priority=m.get("priority")
        out.append(dict(id=ident,synthetic=True,origin_seed=_num(m.get("origin_seed"),"Memory seed",0,2**32-1,True),
          component_type=kind,signature=normalized,action=action,amount=_num(m.get("amount",0),"Memory amount",0,100,True),
          priority=_num(priority,"Memory priority",1,5,True) if priority is not None else None,
          observed_delta_health=round(dh,3),observed_delta_backlog=round(db,3),success=success,lesson=lesson,lesson_ar=lesson_ar,
          created_tick=start,outcome_tick=end,source="prior_exercise"))
    return out

def _memory_matches(memory,c,limit=3):
    sig=_signature(c);out=[]
    for m in memory:
        if m["component_type"]!=c["type"]:continue
        similarity=100*(1-mean(abs(sig[k]-m["signature"][k]) for k in SIGNATURE_KEYS))
        out.append(dict(id=m["id"],similarity=round(similarity,2),action=m["action"],success=m["success"],lesson=m["lesson"],lesson_ar=m["lesson_ar"]))
    return sorted(out,key=lambda m:(-m["similarity"],m["id"]))[:limit]


def _safe_spare(c):
    return max(0,c["resource_units"]-max(c["reserve"],ceil(c["base_workload"]/4*.8)))

def _clear(c,amount):
    n=min(c["backlog"],max(0,int(amount)))
    c["backlog"]-=n;c["recovered_work"]+=n
    return n

def _apply_action(components,deps,cid,option):
    """Only predefined numeric transitions. No I/O, commands or actual backup."""
    by={c["id"]:c for c in components}
    if cid not in by:raise ValueError("Unknown fictional component.")
    c=by[cid];action=option["action"];amount=option.get("amount",0);priority=option.get("priority");donor_id=option.get("donor_id")
    if action not in ACTIONS:raise ValueError("Unknown virtual recovery action.")
    cleared=0
    if action=="redistribute_resource":
        amount=_num(amount,"Virtual support amount",1,12,True)
        if not isinstance(donor_id,str) or donor_id not in by or donor_id==cid:raise ValueError("A distinct fictional donor is needed.")
        donor=by[donor_id]
        if amount>_safe_spare(donor):raise ValueError("Insufficient safe donor surplus.")
        donor["resource_units"]-=amount;c["resource_units"]+=amount
    elif action=="restart_service":
        if c["restart_remaining"]>0:raise ValueError("Component already in simulated restart.")
        cleared=_clear(c,round(c["capacity_initial"]*.28));c["restart_remaining"]=2;amount=0
    elif action=="restore_backup":
        if c["type"]!="database" or c["backup_quality"]<65:raise ValueError("Fictional backup unavailable for this component.")
        if c["restart_remaining"]>0:raise ValueError("Component already in simulated recovery.")
        cleared=_clear(c,round(c["capacity_initial"]*.48*c["backup_quality"]/100));c["restart_remaining"]=2;amount=0
    elif action=="adjust_workload":
        amount=_num(amount,"Virtual workload adjustment (%)",5,50,True)
        c["throttle"]=100-amount;c["throttle_ticks"]=3
    else:
        priority=_num(priority if priority is not None else amount,"Priority",1,5,True)
        if priority==c["priority"]:raise ValueError("Select a different fictional priority.")
        c["priority"]=priority;amount=0
    _derive(components,deps)
    return dict(action=action,component_id=cid,amount=amount,donor_id=donor_id if action=="redistribute_resource" else None,
       priority=priority if action=="reprioritize" else None,cleared_work=cleared)

def _process(components,deps):
    """One identical model step used by the real simulation and candidate forecast."""
    _derive(components,deps);possible=0.0;completed=0
    for c in components:
        throughput=c["recovery_capacity"];possible+=throughput
        work=min(c["backlog"],int(throughput));c["last_recovery"]=_clear(c,work);completed+=work
        c["resource_access"]=min(100.0,c["resource_access"]+10)
        c["backup_quality"]=min(100.0,c["backup_quality"]+12)
        c["surge"]=max(0,c["surge"]-max(1,ceil(c["surge"]/3))) if c["surge"] else 0
        c["restart_remaining"]=max(0,c["restart_remaining"]-1)
        c["throttle_ticks"]=max(0,c["throttle_ticks"]-1)
        if c["throttle_ticks"]==0:c["throttle"]=100
    _derive(components,deps)
    return possible,completed

def _candidates(components,cid):
    by={c["id"]:c for c in components};c=by[cid];choices=[]
    donors=sorted((d for d in components if d["id"]!=cid and _safe_spare(d)>0 and d["backlog"]<=c["backlog"]),
      key=lambda d:(-_safe_spare(d),d["backlog"],d["priority"],d["id"]))[:2]
    if c["backlog"]>0 or c["availability"]<85:
        for donor in donors:
            n=min(12,_safe_spare(donor),max(1,ceil(max(0,c["workload"]-c["capacity"]*c["resource_access"]/100)/4)+2))
            for amount in sorted({max(1,n//2),n}):
                choices.append(dict(action="redistribute_resource",amount=amount,donor_id=donor["id"],priority=None))
    if c["backlog"]>0 and c["restart_remaining"]==0:
        choices.append(dict(action="restart_service",amount=0,donor_id=None,priority=None))
        if c["type"]=="database" and c["backup_quality"]>=65:
            choices.append(dict(action="restore_backup",amount=0,donor_id=None,priority=None))
    if c["workload"]>c["capacity"]*.7 or c["backlog"]>0:
        for n in (15,30):choices.append(dict(action="adjust_workload",amount=n,donor_id=None,priority=None))
    if c["priority"]<5 and c["backlog"]>0:
        choices.append(dict(action="reprioritize",amount=0,donor_id=None,priority=5))
    return choices

def _forecast(components,deps,cid,option=None,horizon=2):
    """Conditional cloned virtual model; future exogenous disruptions held out."""
    virtual=deepcopy(components);links=deepcopy(deps);by={c["id"]:c for c in virtual}
    target=by[cid];initial_backlog=target["backlog"]
    result=None
    if option:
        try:result=_apply_action(virtual,links,cid,option)
        except ValueError:return None
    for i in range(horizon):
        if i:
            for c in virtual:c["workload"]=c["base_workload"]+c["surge"]
        _process(virtual,links)
    global_avail=mean(c["availability"] for c in virtual)
    cleared_ratio=100*(initial_backlog-target["backlog"])/max(1,initial_backlog) if initial_backlog else 100
    objective=.40*global_avail+.40*target["health"]+.20*_clip(cleared_ratio)
    if option:
        objective-=({"redistribute_resource":.08*option.get("amount",0),"restart_service":.25,
          "restore_backup":.35,"adjust_workload":.025*option.get("amount",0),"reprioritize":.10}[option["action"]])
    return dict(score=round(objective,6),projected_health=target["health"],projected_availability=round(global_avail,3),
                projected_backlog=target["backlog"],forecast_horizon=horizon,cleared_work=result["cleared_work"] if result else 0)

def _candidate_key(c):
    return (c["action"],c.get("donor_id") or "",c.get("amount",0),c.get("priority") or 0)

def _evolve(components,deps,cid,choices,seed,tick):
    # Two bounded generations mutate only predefined numeric action parameters.
    # The actual virtual model scores each candidate. Never creates new action
    # types, executes code, or generates operational instructions.
    evaluated={}
    def score(option):
        key=_candidate_key(option)
        if key in evaluated or len(evaluated)>=24:return
        forecast=_forecast(components,deps,cid,option,2)
        if forecast:evaluated[key]=dict(option,**forecast)
    for c in choices:score(c)
    for generation in range(2):
        best=sorted(evaluated.values(),key=lambda x:(-x["score"],_candidate_key(x)))[:3]
        for b in best:
            r=_rng(seed,"candidate mutation",tick,cid,generation,_candidate_key(b))
            candidate={k:b.get(k) for k in ("action","amount","donor_id","priority")}
            if b["action"]=="redistribute_resource":
                candidate["amount"]=max(1,min(12,b["amount"]+r.choice((-2,-1,1,2))))
            elif b["action"]=="adjust_workload":
                candidate["amount"]=max(5,min(50,b["amount"]+r.choice((-10,-5,5,10))))
            elif b["action"]=="reprioritize":
                candidate["priority"]=max(1,min(5,b["priority"]+r.choice((-1,1))))
            else:continue
            score(candidate)
    return sorted(evaluated.values(),key=lambda x:(-x["score"],_candidate_key(x)))

def _telemetry(c,tick,time):
    return dict(tick=tick,time_minutes=time,component_id=c["id"],component_type=c["type"],
       **{k:c[k] for k in ("health","availability","error_rate","latency_ms","workload","capacity","resource_units","resource_access",
                             "resource_utilisation","backlog","queue_pressure","dependency_health","priority")})

def _metrics(s):
    comps=s["components"];cap=sum(c["capacity_initial"] for c in comps);health=mean(c["health"] for c in comps);availability=mean(c["availability"] for c in comps)
    resilience=sum(c["health"]*c["capacity_initial"] for c in comps)/cap
    generated=sum(c["generated_work"] for c in comps);recovered=sum(c["recovered_work"] for c in comps)
    resources=sum(c["resource_units"] for c in comps);backlog=sum(c["backlog"] for c in comps)
    affected=sum(c["affected"] for c in comps)
    fully=sum(c["affected"] and c["backlog"]==0 and c["resource_access"]>=99.99 and c["surge"]==0 and c["restart_remaining"]==0 and c["availability"]>=99 for c in comps)
    durations=[c["recovery_duration_minutes"] for c in comps if c["recovery_duration_minutes"] is not None]
    recs=s["recommendations"];failures=[e for e in s["events"] if e["type"]=="failure"]
    return dict(health=round(health,3),availability=round(availability,3),resilience=round(resilience,3),
      recovery_rate=round(100*recovered/generated,3) if generated else 100.0,
      mean_service_loss=round(s["cumulative_service_loss"]/s["tick"],3) if s["tick"] else 0.0,
      total_backlog=backlog,resource_total=resources,resource_conserved=resources==s["initial_total_resources"],
      events=len(s["events"]),failures=len(failures),affected_components=affected,recovered_components=fully,
      mean_recovery_minutes=round(mean(durations),3) if durations else None,recovery_duration_count=len(durations),
      recovery_duration_censored=affected-len(durations),recovery_duration_observed=bool(durations),
      actions=len(s["recoveries"]),recommendations=len(recs),approved=sum(r["status"]=="approved" for r in recs),
      rejected=sum(r["status"]=="rejected" for r in recs),pending=sum(r["status"]=="pending" for r in recs),
      resource_utilisation=round(mean(c["resource_utilisation"] for c in comps),3),
      recovery_utilisation=round(min(100,100*s["cumulative_recovery_processed"]/s["cumulative_recovery_capacity"]),3) if s["cumulative_recovery_capacity"] else 0.0,
      immune_memory_entries=len(s["immune_memory"]),novel_failures=sum(not e["familiar"] for e in failures),
      familiar_failures=sum(e["familiar"] for e in failures),generated_work=generated,recovered_work=recovered,
      online_agents=sum(a["online"] for a in s["agents"]),total_agents=len(s["agents"]))


class Ecosystem:
    """Bounded JSON state with deterministic steps and advisory virtual actions."""
    def __init__(self,config=None,state=None,memory=None,record_history=True):
        self.record_history=bool(record_history)
        if state is not None:
            if not isinstance(state,dict):raise ValueError("State must be an object.")
            self.state=deepcopy(state);self.state["config"]=validate(self.state.get("config"))
            self._validate_saved();return
        cfg=validate(config);components=_components(cfg);deps=_dependencies(cfg,components);_derive(components,deps)
        agents=[dict(id=aid,name=name,name_ar=ar,role=role,availability=cfg["agent_availability"],online=True,status="available",
            forced_until=0,outputs=[],permissions=["Read fictional state","Advisory outputs only"],prohibited=["Commands","Real host access","External communication","Actual authority"])
            for aid,name,ar,role in AGENT_SPECS]
        prior=validate_memory(memory)
        self.state=dict(engine_version=VERSION,config=cfg,status="ready",tick=0,time_minutes=0,components=components,
            dependencies=deps,agents=agents,events=[],recommendations=[],decisions=[],recoveries=[],immune_memory=prior,
            memory_journal=deepcopy(prior),failure_schedule=_failure_schedule(cfg,components),telemetry=[],history=[],metrics={},
            initial_total_resources=sum(c["resource_units"] for c in components),cumulative_service_loss=0.0,
            cumulative_recovery_processed=0,cumulative_recovery_capacity=0.0,assumptions=list(ASSUMPTIONS))
        self._update_agents();self._refresh()

    @classmethod
    def from_state(cls,state):return cls(state=state)

    def _validate_saved(self):
        s=self.state
        if s.get("engine_version")!=VERSION:raise ValueError("Unsupported engine version.")
        required=("components","dependencies","agents","events","recommendations","decisions","recoveries","immune_memory","memory_journal",
                  "failure_schedule","telemetry","history","metrics","initial_total_resources","cumulative_service_loss","cumulative_recovery_processed","cumulative_recovery_capacity")
        if any(k not in s for k in required):raise ValueError("Incomplete saved ecosystem state.")
        tick=_num(s.get("tick"),"Saved tick",0,s["config"]["steps"],True)
        if s.get("time_minutes")!=tick*s["config"]["interval_minutes"]:raise ValueError("Saved simulated time inconsistent.")
        if s.get("status") not in ("ready","paused","running","completed"):raise ValueError("Invalid saved status.")
        if len(s["components"])!=s["config"]["apps"]+s["config"]["dbs"]:raise ValueError("Saved component count inconsistent.")
        if len(s["history"])>MAX_STEPS+1 or len(s["immune_memory"])>MAX_MEMORY:raise ValueError("Saved memory/history bounds exceeded.")
        expected={c["id"] for c in _components(s["config"])}
        if {c["id"] for c in s["components"]}!=expected:raise ValueError("Saved fictional components inconsistent.")
        if {a["id"] for a in s["agents"]}!={a[0] for a in AGENT_SPECS}:raise ValueError("Invalid saved agent set.")
        if any(r.get("action") not in ACTIONS for r in s["recommendations"]):raise ValueError("Invalid stored recovery option.")
        # Check synthetic memory schema without overwriting current provenance.
        validate_memory(s["immune_memory"]);self._invariants()

    def _invariants(self):
        s=self.state;total=sum(c["resource_units"] for c in s["components"])
        if total!=s["initial_total_resources"]:raise ValueError("Virtual resource conservation failed.")
        for c in s["components"]:
            if type(c["resource_units"]) is not int or c["resource_units"]<c["reserve"] or c["backlog"]<0:raise ValueError("Invalid virtual inventory or work.")
            if c["generated_work"]!=c["recovered_work"]+c["backlog"]:raise ValueError("Virtual workload conservation failed.")
            if not 0<=c["availability"]<=100 or not 0<=c["health"]<=100:raise ValueError("Invalid virtual health.")

    def _component(self,cid):
        c=next((c for c in self.state["components"] if c["id"]==cid),None)
        if c is None:raise ValueError("Unknown fictional component.")
        return c

    def _agent(self,aid):
        a=next((a for a in self.state["agents"] if a["id"]==aid),None)
        if a is None:raise ValueError("Unknown simulated agent.")
        return a

    def _emit(self,type,c,message,message_ar,severity="info",**extra):
        s=self.state;e=dict(id=f"EVT-{len(s['events'])+1:06d}",tick=s["tick"],time_minutes=s["time_minutes"],type=type,
            component_id=c["id"] if c else None,component_type=c["type"] if c else None,message=message,message_ar=message_ar,severity=severity,**extra)
        s["events"].append(e);return e

    def _update_agents(self):
        s=self.state
        for a in s["agents"]:
            a["online"]=bool(a["forced_until"]<=s["tick"] and _rng(s["config"]["seed"],"agent availability",a["id"],s["tick"]).random()*100<a["availability"])
            a["status"]="available" if a["online"] else "unavailable"
            a["outputs"]=["Synthetic role available for advisory exercise."] if a["online"] else ["Role unavailable in fictional exercise; no external access or substitute authority."]

    def _failure(self,f):
        s=self.state;c=self._component(f["component_id"]);kind=f["category"];severity=f["severity"];variation=f["variation"]
        factor={"service_degradation":1.0,"resource_pressure":.9,"workload_spike":.8,"dependency_delay":.75,"backup_unavailable":.75,
                "agent_unavailability":.55,"unseen_combination":1.35}[kind]
        workload=max(1,round(c["capacity_initial"]*(.23+.19*severity)*factor*variation))
        c["backlog"]+=workload;c["generated_work"]+=workload;c["affected"]=True;c["failures"]+=1;c["failure_category"]=kind
        if c["first_affected_tick"] is None:c["first_affected_tick"]=s["tick"]
        if kind in ("resource_pressure","unseen_combination"):c["resource_access"]=max(30,min(c["resource_access"],100-(12+7*severity)*variation))
        if kind in ("workload_spike","unseen_combination"):c["surge"]+=max(1,round(c["base_workload"]*(.15+.10*severity)*variation))
        if kind=="backup_unavailable":
            # Generic availability constraint, no real file or backup read.
            c["backup_quality"]=max(10,min(c["backup_quality"],100-(20+11*severity)*variation))
        if kind in ("dependency_delay","unseen_combination"):
            links=[d for d in s["dependencies"] if d["from_id"]==c["id"] or d["to_id"]==c["id"]]
            if links:
                link=links[0];link["status"]="unavailable";link["unavailable_until"]=max(link["unavailable_until"] or 0,s["tick"]+max(1,ceil(severity*variation/2)))
                self._emit("dependency_unavailable",c,"A seeded fictional dependency is temporarily degraded.",
                  "اعتمادية افتراضية متدهورة مؤقتا.","warning",dependency_id=link["id"],unavailable_until=link["unavailable_until"])
        if kind=="agent_unavailability":
            aid=_rng(s["config"]["seed"],"agent constraint",f["id"]).choice([x[0] for x in AGENT_SPECS])
            a=self._agent(aid);a["forced_until"]=max(a["forced_until"],s["tick"]+max(1,ceil(severity*variation/2)));a["online"]=False
            self._emit("agent_unavailable",c,f"Simulated agent {aid} temporarily unavailable.",
              f"وكيل افتراضي غير متاح مؤقتا: {aid}","warning",agent_id=aid)
        en,ar=FAILURE_LABELS[kind]
        self._emit("failure",c,f"{en}: {workload} fictional recovery work units added.",
          f"{ar}: إضافة {workload} وحدة عمل استعادة افتراضية.","warning" if severity<4 else "high",
          failure_id=f["id"],category=kind,familiar=f["familiar"],work_units=workload)

    def _agent_gate(self,strategy=None):
        s=self.state;strategy=strategy or s["config"]["strategy"];coord=s["config"]["coordination"]
        online={a["id"] for a in s["agents"] if a["online"]}
        if "sentinel" not in online:return False,[]
        if strategy!="static" and ("diagnostic" not in online or "recovery" not in online):return False,[]
        if coord=="centralised" and "coordinator" not in online:return False,[]
        if coord=="decentralised":
            agents=["sentinel"]+(["diagnostic","recovery"] if strategy!="static" else [])
        else:
            agents=["sentinel"]+(["diagnostic","recovery"] if strategy!="static" else [])
            if "coordinator" in online:agents.append("coordinator")
        if strategy in ("cooperative","evolutionary") and "memory" in online:agents.append("memory")
        if "supervisor" in online:agents.append("supervisor")
        return True,agents

    def _choose(self,c,strategy):
        s=self.state;comps=s["components"];deps=s["dependencies"]
        choices=_candidates(comps,c["id"])
        if not choices:return None,[],[],None
        matches=_memory_matches(s["immune_memory"],c) if self._agent("memory")["online"] else []
        baseline=_forecast(comps,deps,c["id"],None,2)
        if strategy=="static":
            # Fixed conventional restart rule; no historical memory.
            choice=next((o for o in choices if o["action"]=="restart_service"),None)
            if choice is None:return None,[],[],baseline
            projection=_forecast(comps,deps,c["id"],choice)
            return choice,[dict(choice,**projection)] if projection else [],[],baseline
        if strategy=="single":
            # Single explicit symptom heuristic (no optimisation or memory).
            if c["workload"]>c["capacity"]*.85 or c["resource_access"]<85:
                order=("redistribute_resource","adjust_workload","restart_service","restore_backup","reprioritize")
            elif c["type"]=="database" and c["backup_quality"]>=65:
                order=("restore_backup","restart_service","reprioritize","redistribute_resource","adjust_workload")
            else:order=("restart_service","reprioritize","redistribute_resource","adjust_workload","restore_backup")
            choice=min(choices,key=lambda x:(order.index(x["action"]),-x["amount"],_candidate_key(x)))
            projection=_forecast(comps,deps,c["id"],choice)
            return choice,[dict(choice,**projection)] if projection else [],[],baseline
        if strategy=="evolutionary":
            scored=_evolve(comps,deps,c["id"],choices,s["config"]["seed"],s["tick"])
        else:
            scored=[]
            for option in choices:
                forecast=_forecast(comps,deps,c["id"],option)
                if forecast:scored.append(dict(option,**forecast))
        for option in scored:
            # Positive observed historical similarity can inform tie-breaking
            # only when the model forecasts a no-worse option.
            support=max((m["similarity"] for m in matches if m["action"]==option["action"] and m["success"] and m["similarity"]>=70),default=0)
            option["memory_bonus"]=round(support/100*.6,4) if option["score"]>=baseline["score"] else 0
            option["adjusted_score"]=round(option["score"]+option["memory_bonus"],6)
        scored.sort(key=lambda x:(-x["adjusted_score"],_candidate_key(x)))
        if not scored:return None,[],matches,baseline
        best=scored[0]
        if best["score"]<baseline["score"]-.05:return None,scored,matches,baseline
        return {k:best[k] for k in ("action","amount","donor_id","priority")},scored,matches,baseline

    def _recommend(self):
        s=self.state;cfg=s["config"];allowed,agent_ids=self._agent_gate()
        if not allowed:return
        pending={r["component_id"] for r in s["recommendations"] if r["status"]=="pending"}
        # Avoid repeated recovery recommendations while an action's measured
        # next-tick outcome is still awaiting observation.
        busy={r["component_id"] for r in s["recoveries"] if not r["memory_recorded"]}
        comps=sorted(s["components"],key=lambda c:(-c["priority"],c["health"],-c["backlog"],c["id"]))
        limit={"centralised":3,"decentralised":6,"hybrid":5}[cfg["coordination"]];created=0
        for c in comps:
            if created>=limit:break
            if c["id"] in pending or c["id"] in busy or (c["backlog"]==0 and c["availability"]>=85):continue
            option,scores,matches,baseline=self._choose(c,cfg["strategy"])
            if option is None:continue
            evidence=[dict(metric=k,value=c[k],event_ids=[e["id"] for e in s["events"] if e["component_id"]==c["id"] and e["type"]=="failure"][-4:]) for k in
                      ("health","availability","backlog","workload","capacity","resource_access","dependency_health")]
            confidence=round(_clip(45+min(35,c["queue_pressure"]*.30)+min(15,(100-c["health"])*.3)),2)
            reason=f"{cfg['strategy']} simulated strategy: observed backlog {c['backlog']}, health {c['health']:.1f}%, availability {c['availability']:.1f}%. {ACTION_LABELS[option['action']][0]}; evidence index is uncalibrated."
            ar=f"استراتيجية {cfg['strategy']} الافتراضية: عبء متبق {c['backlog']}، صحة {c['health']:.1f}%، توافر {c['availability']:.1f}%. {ACTION_LABELS[option['action']][1]}."
            due=s["tick"]+(1 if cfg["coordination"]=="centralised" or (cfg["coordination"]=="hybrid" and not self._agent("coordinator")["online"]) else 0)
            rec=dict(id=f"REC-{len(s['recommendations'])+1:06d}",component_id=c["id"],component_name=c["name"],component_type=c["type"],
                **option,reason=reason,reason_ar=ar,evidence=evidence,confidence=confidence,
                confidence_label="Illustrative uncalibrated evidence index (0–100)",status="pending",created_tick=s["tick"],due_tick=due,resolved_tick=None,
                agent_ids=agent_ids,requires_human_approval=cfg["require_approval"],human_approval_required=cfg["require_approval"],
                candidate_scores=scores[:24],baseline_forecast=baseline,memory_matches=matches,
                alternatives=[f"{ACTION_LABELS[o['action']][0]} (forecast {o['score']:.1f})" for o in scores if _candidate_key(o)!=_candidate_key(option)][:4]+[f"Continue fictional recovery without additional action (forecast {baseline['score']:.1f})."],
                uncertainty="Uncalibrated evidence index and conditional virtual forecast. Future fictional disruptions and concurrent changes may alter outcomes.",
                expected_consequences="The selected numeric transition may change virtual service health, backlog and inventory; temporary service effects or donor pressure can occur. No actual operation.",
                expected_consequences_ar="قد يغير الإجراء الرقمي صحة الخدمة الافتراضية وعبء العمل والمخزون؛ لا يتم تنفيذ أي إجراء فعلي.",
                limitation="Hypothetical option; no real operational action, calibrated confidence, or causal finding.")
            s["recommendations"].append(rec);created+=1
            self._emit("recommendation",c,reason,ar,"info",recommendation_id=rec["id"],action=rec["action"],confidence=confidence)
        if created:
            for aid in agent_ids:self._agent(aid)["outputs"]=[f"Advisory role contributed to {created} virtual recommendations this tick."]


    def _recovery(self,rec,option,source):
        s=self.state;c=self._component(rec["component_id"]);signature=_signature(c)
        before_health=c["health"];before_backlog=c["backlog"]
        applied=_apply_action(s["components"],s["dependencies"],c["id"],option)
        row=dict(id=f"ACT-{len(s['recoveries'])+1:06d}",recommendation_id=rec["id"],tick=s["tick"],time_minutes=s["time_minutes"],
            **applied,source=source,before_health=before_health,before_backlog=before_backlog,signature=signature,
            memory_recorded=False,outcome_tick=None,outcome=None,
            explanation="Predefined numeric transition in isolated fictional ecosystem only.")
        s["recoveries"].append(row)
        self._emit("recovery_action",c,ACTION_LABELS[applied["action"]][0]+" applied inside fictional model.",
          ACTION_LABELS[applied["action"]][1]+" داخل النموذج الافتراضي.","info",
          recovery_id=row["id"],recommendation_id=rec["id"],action=applied["action"],amount=applied["amount"])
        return row

    def _resolve(self,rec,decision,source,option=None,reason=""):
        s=self.state
        if rec["status"]!="pending":raise ValueError("Recommendation is already resolved.")
        if decision=="reject":
            rec.update(status="rejected",decision="reject",resolved_tick=s["tick"],decision_source=source,decision_reason=reason)
            recovery=None
        else:
            if option is None:option={k:rec[k] for k in ("action","amount","donor_id","priority")}
            recovery=self._recovery(rec,option,source)
            rec.update(status="approved",decision=decision,resolved_tick=s["tick"],decision_source=source,decision_reason=reason,
              applied_action=recovery["action"],applied_amount=recovery["amount"],recovery_id=recovery["id"])
        s["decisions"].append(dict(id=f"DEC-{len(s['decisions'])+1:06d}",tick=s["tick"],time_minutes=s["time_minutes"],
           type="recommendation_decision",recommendation_id=rec["id"],decision=decision,source=source,
           action=recovery["action"] if recovery else None,amount=recovery["amount"] if recovery else None,reason=reason))
        self._emit("decision",self._component(rec["component_id"]),f"Virtual recommendation {rec['id']} resolved: {decision} ({source}).",
          f"حسم التوصية الافتراضية {rec['id']}: {('رفض' if decision=='reject' else 'موافقة افتراضية')}.","info",
          recommendation_id=rec["id"],decision=decision,source=source)

    def _auto_resolve(self):
        s=self.state;cfg=s["config"]
        if cfg["require_approval"]:return
        allowed,_=self._agent_gate()
        if not allowed:return
        pending=sorted((r for r in s["recommendations"] if r["status"]=="pending" and r["due_tick"]<=s["tick"]),
             key=lambda r:(-self._component(r["component_id"])["priority"],r["created_tick"],r["id"]))
        limit={"centralised":3,"decentralised":6,"hybrid":5}[cfg["coordination"]]
        for rec in pending[:limit]:
            c=self._component(rec["component_id"])
            if c["backlog"]==0 and c["availability"]>=90:
                self._resolve(rec,"reject","simulation_policy",reason="Fictional problem recovered before hypothetical action.");continue
            try:self._resolve(rec,"approve","simulation_policy",reason="Automatic hypothetical policy only; no real approval or action.")
            except ValueError as exc:self._resolve(rec,"reject","simulation_policy",reason=str(exc))

    def _settle_memory(self):
        s=self.state;seed=s["config"]["seed"]
        for a in s["recoveries"]:
            if a["memory_recorded"] or a["tick"]>=s["tick"]:continue
            c=self._component(a["component_id"]);dh=round(c["health"]-a["before_health"],3);db=a["before_backlog"]-c["backlog"]
            success=_success(dh,db);lesson,lesson_ar=_lesson(success)
            signature={k:round(v,6) for k,v in a["signature"].items()}
            entry=dict(id=_sid("MEM",seed,a["component_id"],a["tick"],a["action"],a["amount"],a["priority"],signature,dh,db),
              synthetic=True,origin_seed=seed,component_type=c["type"],signature=signature,
              action=a["action"],amount=a["amount"],priority=a["priority"],observed_delta_health=dh,observed_delta_backlog=db,
              success=success,lesson=lesson,lesson_ar=lesson_ar,created_tick=a["tick"],outcome_tick=s["tick"],source="current_exercise")
            if not any(m["id"]==entry["id"] for m in s["immune_memory"]):
                s["immune_memory"].append(entry);s["immune_memory"]=s["immune_memory"][-MAX_MEMORY:]
            if not any(m["id"]==entry["id"] for m in s["memory_journal"]):s["memory_journal"].append(entry)
            a.update(memory_recorded=True,outcome_tick=s["tick"],outcome=dict(delta_health=dh,delta_backlog=db,success=success,memory_id=entry["id"]))
            self._emit("immune_memory",c,lesson,lesson_ar,"info",memory_id=entry["id"],success=success,recovery_id=a["id"])

    def _refresh(self):
        s=self.state;self._invariants();s["metrics"]=_metrics(s)
        if not self.record_history:return
        current=[_telemetry(c,s["tick"],s["time_minutes"]) for c in s["components"]]
        # Replace same-tick telemetry after an explicit human change.
        if s["telemetry"] and s["telemetry"][-1]["tick"]==s["tick"]:
            s["telemetry"]=[t for t in s["telemetry"] if t["tick"]!=s["tick"]]
        s["telemetry"].extend(current)
        rec=dict(tick=s["tick"],time_minutes=s["time_minutes"],status=s["status"],components=deepcopy(s["components"]),
           dependencies=deepcopy(s["dependencies"]),agents=deepcopy(s["agents"]),metrics=deepcopy(s["metrics"]),
           events=[deepcopy(e) for e in s["events"] if e["tick"]==s["tick"]],
           memory_ids=[m["id"] for m in s["immune_memory"]],pending=s["metrics"]["pending"],
           cumulative_service_loss=s["cumulative_service_loss"],cumulative_recovery_processed=s["cumulative_recovery_processed"],
           cumulative_recovery_capacity=s["cumulative_recovery_capacity"])
        if s["history"] and s["history"][-1]["tick"]==s["tick"]:s["history"][-1]=rec
        else:s["history"].append(rec)

    def snapshot(self):return deepcopy(self.state)

    def _advance(self):
        s=self.state;cfg=s["config"]
        if s["tick"]>=cfg["steps"]:s["status"]="completed";self._refresh();return
        s["tick"]+=1;s["time_minutes"]=s["tick"]*cfg["interval_minutes"];s["status"]="running"
        for d in s["dependencies"]:
            if d["status"]=="unavailable" and d["unavailable_until"]<=s["tick"]:
                d["status"]="available";d["unavailable_until"]=None
                self._emit("dependency_restored",self._component(d["to_id"]),"Fictional dependency restored.","استعادة اعتمادية افتراضية.",dependency_id=d["id"])
        for f in s["failure_schedule"]:
            if f["tick"]==s["tick"]:self._failure(f)
        self._update_agents()
        for c in s["components"]:
            variation=1+_rng(cfg["seed"],"workload",c["id"],s["tick"]).uniform(-.08,.08)*cfg["uncertainty"]
            c["workload"]=max(1,round(c["base_workload"]*variation+c["surge"]))
        _derive(s["components"],s["dependencies"])
        self._recommend();self._auto_resolve()
        possible,work=_process(s["components"],s["dependencies"])
        s["cumulative_recovery_capacity"]+=possible;s["cumulative_recovery_processed"]+=work
        for c in s["components"]:
            if c["first_affected_tick"] is not None and c["first_recovered_tick"] is None and c["backlog"]==0 and c["resource_access"]>=99.99 and c["surge"]==0 and c["restart_remaining"]==0 and c["availability"]>=99:
                c["first_recovered_tick"]=s["tick"];c["recovery_duration_minutes"]=(s["tick"]-c["first_affected_tick"]+1)*cfg["interval_minutes"]
                self._emit("restored",c,"First observed full fictional restoration.","أول استعادة افتراضية كاملة ملحوظة.",duration_minutes=c["recovery_duration_minutes"])
        self._settle_memory();s["cumulative_service_loss"]+=100-mean(c["availability"] for c in s["components"])
        s["status"]="completed" if s["tick"]>=cfg["steps"] else "paused";self._refresh()

    def step(self):self._advance();return self.snapshot()

    def run(self,steps=None):
        s=self.state;limit=s["config"]["steps"]-s["tick"]
        if steps is not None:limit=min(limit,_num(steps,"Steps",1,MAX_STEPS,True))
        for _ in range(limit):
            if s["config"]["require_approval"] and any(r["status"]=="pending" for r in s["recommendations"]):
                s["status"]="paused";self._refresh();break
            self._advance()
        return self.snapshot()

    def pause(self):
        if self.state["status"]!="completed":self.state["status"]="paused"
        self._refresh();return self.snapshot()

    def decide(self,recommendation_id,decision,action=None,amount=None,donor_id=None,priority=None):
        s=self.state;rec=next((r for r in s["recommendations"] if r["id"]==recommendation_id),None)
        if rec is None:raise ValueError("Unknown fictional recommendation.")
        if not isinstance(decision,str) or decision not in ("approve","reject","modify"):raise ValueError("Choose approve, reject or modify.")
        if decision=="modify":
            action=action or rec["action"]
            if action not in ACTIONS:raise ValueError("Only predefined virtual recovery actions are permitted.")
            option=dict(action=action,amount=amount if amount is not None else rec["amount"] if action==rec["action"] else 0,
                        donor_id=donor_id or rec["donor_id"] if action=="redistribute_resource" else None,
                        priority=priority if priority is not None else rec["priority"] if action==rec["action"] else None)
            if action=="redistribute_resource":
                if not option["donor_id"]:
                    donors=sorted((d for d in s["components"] if d["id"]!=rec["component_id"] and _safe_spare(d)>0),key=lambda d:(-_safe_spare(d),d["id"]))
                    if not donors:raise ValueError("No fictional donor with safe surplus.")
                    option["donor_id"]=donors[0]["id"]
                if not option["amount"]:option["amount"]=1
            elif action=="adjust_workload" and not option["amount"]:option["amount"]=15
            elif action=="reprioritize" and option["priority"] is None:
                option["priority"]=option["amount"] or 5;option["amount"]=0
        else:option=None
        self._resolve(rec,decision,"human",option,"Explicit exercise user decision; no real authority or operational change.")
        self._refresh();return self.snapshot()

    def set_agent_availability(self,agent_id,availability):
        s=self.state;a=self._agent(agent_id);old=a["availability"];a["availability"]=_num(availability,"Agent availability",0,100,True)
        self._update_agents()
        s["decisions"].append(dict(id=f"DEC-{len(s['decisions'])+1:06d}",tick=s["tick"],time_minutes=s["time_minutes"],
          type="agent_availability",agent_id=agent_id,old=old,availability=a["availability"],source="human",decision="set_availability"))
        self._emit("agent_availability",None,f"Simulated agent {agent_id} availability parameter set to {a['availability']}%.",
          f"تم تعديل توافر الوكيل الافتراضي {agent_id} إلى {a['availability']}%.",agent_id=agent_id)
        self._refresh();return self.snapshot()

    def set_priority(self,component_id,priority):
        s=self.state;c=self._component(component_id);old=c["priority"];c["priority"]=_num(priority,"Priority",1,5,True)
        _derive(s["components"],s["dependencies"])
        s["decisions"].append(dict(id=f"DEC-{len(s['decisions'])+1:06d}",tick=s["tick"],time_minutes=s["time_minutes"],
          type="priority",component_id=component_id,old=old,priority=c["priority"],source="human",decision="set_priority"))
        self._emit("priority",c,f"Fictional priority {old} → {c['priority']}.",f"تعديل الأولوية الافتراضية إلى {c['priority']}.")
        self._refresh();return self.snapshot()

    def memory_lookup(self,component_id,limit=3):
        return _memory_matches(self.state["immune_memory"],self._component(component_id),_num(limit,"Memory matches",1,20,True))

    def replay(self,tick):
        s=self.state;tick=_num(tick,"Replay tick",0,s["tick"],True)
        h=next((h for h in s["history"] if h["tick"]==tick),None)
        if h is None:raise ValueError("Tick not recorded.")
        recs=[]
        for rec in s["recommendations"]:
            if rec["created_tick"]>tick:continue
            r=deepcopy(rec)
            if r.get("resolved_tick") is not None and r["resolved_tick"]>tick:
                r.update(status="pending",resolved_tick=None)
                for k in ("decision","decision_source","decision_reason","applied_action","applied_amount","recovery_id"):r.pop(k,None)
            recs.append(r)
        recoveries=[]
        for a in s["recoveries"]:
            if a["tick"]>tick:continue
            a=deepcopy(a)
            if a["outcome_tick"] is not None and a["outcome_tick"]>tick:a.update(memory_recorded=False,outcome_tick=None,outcome=None)
            recoveries.append(a)
        journal={m["id"]:m for m in s["memory_journal"]}
        return deepcopy(dict(engine_version=VERSION,config=s["config"],status="replay",tick=tick,time_minutes=h["time_minutes"],
          components=h["components"],dependencies=h["dependencies"],agents=h["agents"],metrics=h["metrics"],
          events=[e for e in s["events"] if e["tick"]<=tick],recommendations=recs,decisions=[d for d in s["decisions"] if d["tick"]<=tick],
          recoveries=recoveries,immune_memory=[journal[k] for k in h["memory_ids"] if k in journal],memory_journal=[m for m in s["memory_journal"] if m["source"]=="prior_exercise" or m["outcome_tick"]<=tick],
          failure_schedule=s["failure_schedule"],telemetry=[t for t in s["telemetry"] if t["tick"]<=tick],
          history=[h for h in s["history"] if h["tick"]<=tick],initial_total_resources=s["initial_total_resources"],
          cumulative_service_loss=h["cumulative_service_loss"],cumulative_recovery_processed=h["cumulative_recovery_processed"],
          cumulative_recovery_capacity=h["cumulative_recovery_capacity"],assumptions=s["assumptions"]))

def simulate(config=None):return Ecosystem(config).run()
def simulate_metrics(config=None):return Ecosystem(config,record_history=False).run()["metrics"]
def initial_state(config=None,memory=None):return Ecosystem(config,memory=memory).snapshot()
def step(state):return Ecosystem.from_state(state).step()

def compare(config=None,strategies=None):
    cfg=validate(config);strategies=list(STRATEGIES) if strategies is None else strategies
    if not isinstance(strategies,list) or not strategies or any(x not in STRATEGIES for x in strategies) or len(set(strategies))!=len(strategies):
        raise ValueError("Choose distinct supported recovery strategies.")
    rows=[]
    for strategy in strategies:
        r=Ecosystem(dict(cfg,strategy=strategy),record_history=False).run()
        rows.append(dict(strategy=strategy,tick=r["tick"],status=r["status"],metrics=r["metrics"]))
    return dict(seed=cfg["seed"],config=cfg,strategies=rows,results=rows,
       methodology="Same synthetic component baseline and exogenous failure schedule. Empty prior memory; no real action. Human-review mode may pause before horizon.")
