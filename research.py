"""MANA'A independent synthetic anomaly and recovery research.
No host telemetry, network, actual application control, or external AI.
Statistical and sklearn estimators consume features only; labels are used
only after predictions have been produced. Durations and measures synthetic.
"""
from __future__ import annotations
import copy
import csv
import io
import math
import random
import statistics
import threading
import time
import tracemalloc

FEATURES=("error_rate","latency_ms","workload_ratio","health_loss","availability_loss")
METHODS=("median_mad","isolation_forest","lof")
METHOD_LABELS={"median_mad":("Median/MAD robust score","درجة الوسيط والانحراف المطلق"),
               "isolation_forest":("Isolation Forest","غابة العزل"),
               "lof":("Local Outlier Factor (novelty)","عامل القيم الشاذة المحلي")}
BENCHMARK_LOCK=threading.RLock()
ANOMALY_LIMITATIONS=[
    "All baseline, calibration, test samples, failure labels and episodes are generated in memory. No host or real-system telemetry is collected.",
    "Estimators train on normal-only baseline. Normal-only calibration sets the 95th percentile threshold; test labels are never supplied to training or scoring. Both failure types are excluded from training; familiar means predefined and unseen means a distinct alternate synthetic signature.",
    "Detection delay is minutes from first labelled episode sample to first alert within that episode (one simulated minute per sample). Missed episodes are counted separately and excluded from the observed-delay mean.",
    "Precision/recall and false alarm rates are sample-level, not measured real-world performance. A lack of predicted positives makes precision unavailable, not zero.",
    "The single generated dataset is one controlled exercise, not evidence of generalisation. Repeat with other seeds and failure distributions.",
    "Runtime measures model fit, calibration/test scoring and threshold generation on the current process. Peak tracemalloc bytes are traced Python allocations, not total RSS/native memory. These two measurements legitimately vary across runs.",
    "No automated action or recovery is executed; anomaly scores are research indicators requiring human review.",
]
ANOMALY_LIMITATIONS_AR=[
    "جميع عينات الأساس والمعايرة والاختبار وتسميات الإخفاقات والحلقات مولدة في الذاكرة، دون جمع قياسات فعلية للأجهزة أو الأنظمة.",
    "دُربت النماذج على عينات طبيعية فقط. حددت المعايرة الطبيعية عتبة المئين 95؛ لا تستخدم تسميات الاختبار في التدريب أو احتساب الدرجات. نمطا الفشل مستبعدان من التدريب؛ المألوف نمط افتراضي محدد وغير المألوف توقيع افتراضي بديل.",
    "تأخير الكشف هو الدقائق من أول عينة موسومة للحلقة إلى أول تنبيه داخلها (دقيقة افتراضية لكل عينة). تعد الحلقات غير المكتشفة منفصلة وتستبعد من متوسط التأخير المرصود.",
    "الدقة والاستدعاء والإنذارات الكاذبة على مستوى العينة ولا تمثل أداءً حقيقياً. غياب التنبؤات الإيجابية يجعل الدقة غير متاحة وليس صفراً.",
    "مجموعة بيانات مولدة واحدة هي تجربة مضبوطة وليست دليلاً على التعميم. أعد التجربة ببذور وتوزيعات فشل مختلفة.",
    "يقيس وقت التشغيل ملاءمة النموذج واحتساب درجات المعايرة والاختبار والعتبة. ذروة tracemalloc هي تخصيصات بايثون المتتبعة لا ذاكرة العملية أو الذاكرة الأصلية الكلية؛ وتتغير القياسات بين التشغيلات.",
    "لا ينفذ التطبيق أي إجراء أو تعاف تلقائي فعلي؛ درجات الشذوذ مؤشرات بحثية تتطلب المراجعة البشرية.",
]

def _int(v,label,lo,hi):
    if type(v) is not int or not lo<=v<=hi:raise ValueError(f"{label} must be an integer in [{lo}, {hi}].")
    return v

def _numeric(v):
    return float(v) if isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) else None

def generate_telemetry(seed=42,train_size=160,test_size=160):
    """Independent reproducible generated-feature arrays and labels.
    Normal training/calibration cohorts are disjoint draws. Test contains two
    labelled contiguous anomaly episodes of different signatures, normal periods.
    """
    seed=_int(seed,"Seed",0,2**32-1)
    train_size=_int(train_size,"Training samples",40,2000)
    test_size=_int(test_size,"Test samples",50,2000)
    r=random.Random(seed)
    cal_size=max(40,min(200,train_size//2))
    def normal():
        load=max(.25,min(1.05,r.gauss(.63,.11)))
        latency=max(12,r.gauss(42+32*load,7))
        err=max(0,r.gauss(.6+.4*load,.30))
        health=max(0,min(100,r.gauss(2,.9)))
        avail=max(0,min(100,r.gauss(.7,.35)))
        return [err,latency,load,health,avail]
    train=[normal() for _ in range(train_size)]
    calibration=[normal() for _ in range(cal_size)]
    boundaries=[round(test_size*i/5) for i in range(6)]
    test=[]
    for i in range(test_size):
        f=normal()
        if boundaries[1]<=i<boundaries[2]:
            # Predefined signature: severe latency and error-rate increase.
            f[0]+=r.uniform(2.2,5);f[1]+=r.uniform(55,110)
            f[2]+=r.uniform(.12,.4);f[3]+=r.uniform(3,9);f[4]+=r.uniform(2,5)
            kind="familiar_failure";episode="F1"
        elif boundaries[3]<=i<boundaries[4]:
            # Alternate signature: health and availability loss without
            # necessarily the same large latency spike.
            f[0]+=r.uniform(.1,.8);f[1]+=r.uniform(0,12)
            f[2]+=r.uniform(-.16,.05);f[3]+=r.uniform(9,24);f[4]+=r.uniform(4,12)
            kind="unseen_failure";episode="U1"
        else:kind="normal";episode=None
        test.append({"sample":i+1,"minute":i,"label":kind,"episode":episode,
                     **{k:round(v,6) for k,v in zip(FEATURES,f)}})
    return {"seed":seed,"features":list(FEATURES),"train":train,"calibration":calibration,"test":test}

def _fit_score(method,train,calibration,test,seed):
    """Consume matrices only: no truth labels, episode IDs or timestamps."""
    import numpy as np
    train=np.asarray(train,dtype=float);cal=np.asarray(calibration,dtype=float);test=np.asarray(test,dtype=float)
    center=np.median(train,axis=0)
    mad=np.median(np.abs(train-center),axis=0)
    scale=np.maximum(1e-9,1.4826*mad)
    train=(train-center)/scale;cal=(cal-center)/scale;test=(test-center)/scale
    if method=="median_mad":
        score=lambda x:np.max(np.abs(x),axis=1)
    elif method=="isolation_forest":
        from sklearn.ensemble import IsolationForest
        model=IsolationForest(n_estimators=80,max_samples=min(256,len(train)),random_state=seed,n_jobs=1,contamination="auto")
        model.fit(train)
        score=lambda x:-model.score_samples(x)
    elif method=="lof":
        from sklearn.neighbors import LocalOutlierFactor
        model=LocalOutlierFactor(n_neighbors=min(20,len(train)-1),novelty=True,contamination="auto",n_jobs=1)
        model.fit(train)
        score=lambda x:-model.score_samples(x)
    else:raise ValueError("Unknown anomaly method.")
    cal_scores=score(cal)
    threshold=float(np.quantile(cal_scores,.95,method="higher"))
    test_scores=[float(x) for x in score(test)]
    if not math.isfinite(threshold) or not all(math.isfinite(x) for x in test_scores):
        raise ValueError("Model yielded a non-finite synthetic score.")
    return threshold,test_scores

def _evaluation(rows):
    """Evaluate precomputed label-blind decisions against held-out labels."""
    tp=sum(r["expected_anomaly"] and r["predicted_anomaly"] for r in rows)
    fp=sum(not r["expected_anomaly"] and r["predicted_anomaly"] for r in rows)
    tn=sum(not r["expected_anomaly"] and not r["predicted_anomaly"] for r in rows)
    fn=sum(r["expected_anomaly"] and not r["predicted_anomaly"] for r in rows)
    precision=tp/(tp+fp) if tp+fp else None
    recall=tp/(tp+fn) if tp+fn else None
    f1=None if precision is None or recall is None else (2*precision*recall/(precision+recall) if precision+recall else 0)
    groups={}
    for label in ("familiar_failure","unseen_failure"):
        selected=[r for r in rows if r["label"]==label]
        groups[label]=sum(r["predicted_anomaly"] for r in selected)/len(selected) if selected else None
    episodes=[]
    for episode in sorted({r["episode"] for r in rows if r["episode"]}):
        matched=[r for r in rows if r["episode"]==episode]
        detected=[r for r in matched if r["predicted_anomaly"]]
        episodes.append({"episode":episode,"label":matched[0]["label"],"start_minute":matched[0]["minute"],
                         "first_alert_minute":detected[0]["minute"] if detected else None,
                         "delay_minutes":detected[0]["minute"]-matched[0]["minute"] if detected else None})
    delays=[e["delay_minutes"] for e in episodes if e["delay_minutes"] is not None]
    return {"tp":tp,"fp":fp,"tn":tn,"fn":fn,"precision":precision,"recall":recall,"f1":f1,
            "false_alarms":fp,"false_alarm_rate":fp/(tn+fp) if tn+fp else None,
            "familiar_recall":groups["familiar_failure"],"unseen_recall":groups["unseen_failure"],
            "mean_detection_delay":statistics.mean(delays) if delays else None,
            "detected_episodes":len(delays),"missed_episodes":len(episodes)-len(delays),"episodes":episodes}

def _anomaly_benchmark(seed=42,train_size=160,test_size=160):
    """Score test data without labels, then evaluate. No host telemetry."""
    import numpy
    import sklearn
    # Import concrete estimator modules before timed/traced work; measured
    # runtime is algorithm fitting/scoring, not first Python module import.
    from sklearn.ensemble import IsolationForest
    from sklearn.neighbors import LocalOutlierFactor
    data=generate_telemetry(seed,train_size,test_size)
    matrix=[[r[k] for k in FEATURES] for r in data["test"]]
    rows=[];summary={}
    with BENCHMARK_LOCK:
        for method in METHODS:
            # Do not hijack an existing trace in this process.
            owned_trace=not tracemalloc.is_tracing()
            if owned_trace:tracemalloc.start()
            started=time.perf_counter()
            try:
                threshold,scores=_fit_score(method,data["train"],data["calibration"],matrix,seed)
                runtime=(time.perf_counter()-started)*1000
                peak=tracemalloc.get_traced_memory()[1] if owned_trace else None
            finally:
                if owned_trace:tracemalloc.stop()
            evaluated=[]
            for sample,score in zip(data["test"],scores):
                # Labels become available to evaluator here only.
                evaluated.append({**sample,"method":method,"seed":seed,"score":score,"threshold":threshold,
                                  "expected_anomaly":sample["label"]!="normal","predicted_anomaly":score>threshold})
            summary[method]={**_evaluation(evaluated),"threshold":threshold,"calibration_percentile":95,
                             "runtime_ms":runtime,"peak_traced_bytes":peak,"method_label":METHOD_LABELS[method][0]}
            rows.extend(evaluated)
    return {"type":"anomaly","seed":seed,"train_size":train_size,"calibration_size":len(data["calibration"]),
            "test_size":test_size,"features":list(FEATURES),"methods":list(METHODS),"summary":summary,
            "rows":rows,"versions":{"numpy":numpy.__version__,"scikit_learn":sklearn.__version__},
            "threshold_basis":"95th percentile (higher quantile) of separate normal-only calibration scores",
            "limitations":list(ANOMALY_LIMITATIONS),"limitations_ar":list(ANOMALY_LIMITATIONS_AR)}

def anomaly_benchmark(seed=42,train_size=160,test_size=160):
    """Run with a temporary one-worker process setting; no OS setting changes.
    This avoids joblib physical-core discovery subprocesses on the host.
    """
    import os
    with BENCHMARK_LOCK:
        old=os.environ.get("LOKY_MAX_CPU_COUNT")
        os.environ["LOKY_MAX_CPU_COUNT"]="1"
        try:return _anomaly_benchmark(seed,train_size,test_size)
        finally:
            if old is None:os.environ.pop("LOKY_MAX_CPU_COUNT",None)
            else:os.environ["LOKY_MAX_CPU_COUNT"]=old


STRATEGIES=("static","single","cooperative","evolutionary")
STRATEGY_LABELS={
    "static":("Static rule","قاعدة ثابتة"),"single":("Single-agent","وكيل منفرد"),
    "cooperative":("Cooperative","تعاونية"),"evolutionary":("Evolutionary predefined policy","سياسة تطورية محددة مسبقاً"),
    "centralised":("Centralised","مركزية"),"decentralised":("Decentralised","لامركزية"),"hybrid":("Hybrid","هجينة"),
    "independent":("Independent","مستقلة")
}
RECOVERY_METRICS={
    "health":("Mean health","متوسط السلامة","%"),
    "availability":("Mean availability","متوسط التوفر","%"),
    "resilience":("Model resilience","مرونة النموذج","%"),
    "recovery_rate":("Recovery completion","اكتمال التعافي","%"),
    "mean_service_loss":("Mean service loss","متوسط فقد الخدمة","%"),
    "total_backlog":("Remaining recovery work","عمل التعافي المتبقي","units"),
    "mean_recovery_minutes":("Mean observed recovery duration","متوسط مدة التعافي المرصودة","min"),
    "recovery_duration_count":("Observed completions","حالات التعافي المرصودة","count"),
    "recovery_duration_censored":("Censored recoveries","حالات التعافي غير المكتملة","count"),
    "recovery_observation_fraction":("Observation fraction among affected","نسبة الرصد بين المتأثرة","fraction"),
    "resource_total":("Resource units","وحدات الموارد","units"),
    "resource_utilisation":("Resource utilisation","استخدام الموارد","%"),
    "events":("Event count","عدد الأحداث","count"),
    "failures":("Failure count","عدد الإخفاقات","count"),
    "affected_components":("Affected components","المكونات المتأثرة","count"),
    "recovered_components":("Recovered components","المكونات المتعافية","count"),
    "actions":("Simulated actions","إجراءات المحاكاة","count"),
    "recommendations":("Recommendations","التوصيات","count"),
    "approved":("Approved in model","الموافقة في النموذج","count"),
    "rejected":("Rejected in model","الرفض في النموذج","count"),
    "pending":("Pending in model","المعلق في النموذج","count"),
    "immune_memory_entries":("Immune memory entries","مدخلات ذاكرة المناعة","count"),
    "novel_failures":("Novel failures","إخفاقات جديدة","count"),
    "familiar_failures":("Familiar failures","إخفاقات مألوفة","count"),
}
RECOVERY_PRIMARY=("availability","health","recovery_rate","mean_recovery_minutes","recovery_duration_count",
                  "recovery_duration_censored","recovery_observation_fraction","total_backlog","resource_utilisation","actions")
RECOVERY_LIMITATIONS=[
    "Fictional ecosystem and simulated decisions only. Benchmark disables the human pause to permit complete repeatable runs; no actual action, real system or permission is affected.",
    "All selected policies use the same derived seed set and a fresh model memory. Policy pathways may differ; paired seed controls do not imply identical internal draws.",
    "Evolutionary strategy compares predefined model policies only; it is neither biological evolution, retraining a host protection model nor autonomous production optimisation.",
    "Student-t 95% intervals describe simulated means under selected assumptions, not real-world uncertainty. Intervals can extend beyond natural metric bounds.",
    "Observed recovery duration excludes censored recoveries. Zero observations gives null, not zero. Interpret duration against observation and censoring counts.",
    "Health, resilience, allocations and resource utilisation are model-specific proxies, not validated national or production metrics. No real superiority or causal effect is claimed.",
    "Any real proposed policy would require authorised human review and separate validation.",
]
RECOVERY_LIMITATIONS_AR=[
    "المنظومة والقرارات افتراضية فقط. يعطل المعيار توقف الموافقة البشرية لإكمال تجارب قابلة للتكرار؛ ولا يتأثر أي نظام أو إذن أو إجراء فعلي.",
    "تستخدم السياسات نفس مجموعة البذور المشتقة وذاكرة نموذج جديدة. قد تختلف مسارات السياسات؛ البذور المقترنة لا تستلزم سحوبات داخلية متطابقة.",
    "تقارن الاستراتيجية التطورية سياسات نموذج محددة مسبقاً وليست تطوراً بيولوجياً أو إعادة تدريب حماية فعلية أو تحسيناً إنتاجياً ذاتياً.",
    "فترات ثقة ستودنت 95% تصف المتوسطات تحت الافتراضات المختارة، لا عدم اليقين الحقيقي، وقد تتجاوز الحدود الطبيعية للمؤشر.",
    "تستبعد مدد التعافي المرصودة الحالات غير المكتملة. غياب الرصد يُعطى قيمة غير متاحة لا صفراً. ينبغي تفسير المدة مع أعداد الرصد وعدم الاكتمال.",
    "الصحة والمرونة والتخصيص واستخدام الموارد مؤشرات نموذجية لا مقاييس وطنية أو إنتاجية معتمدة. لا يدعى تفوق أو أثر سببي حقيقي.",
    "تتطلب أي سياسة فعلية مقترحة مراجعة بشرية مخولة وتحققاً منفصلاً.",
]
_T95=(0,12.706,4.303,3.182,2.776,2.571,2.447,2.365,2.306,2.262,2.228,2.201,
      2.179,2.160,2.145,2.131,2.120,2.110,2.101,2.093,2.086,2.080,2.074,2.069,
      2.064,2.060,2.056,2.052,2.048,2.045,2.042)

def _quantile(x,p):
    pos=(len(x)-1)*p;lo=math.floor(pos);hi=math.ceil(pos)
    return x[lo]+(x[hi]-x[lo])*(pos-lo)

def interval(values):
    x=sorted(n for v in values if (n:=_numeric(v)) is not None)
    if not x:return {"mean":None,"low":None,"high":None,"p50":None,"p95":None,"n":0}
    n=len(x);mean=statistics.mean(x);low=high=None
    if n>1:
        df=n-1;z=1.959963984540054
        critical=_T95[df] if df<=30 else z+(z**3+z)/(4*df)+(5*z**5+16*z**3+3*z)/(96*df*df)
        margin=critical*statistics.stdev(x)/math.sqrt(n);low=mean-margin;high=mean+margin
    return {"mean":mean,"low":low,"high":high,"p50":_quantile(x,.5),"p95":_quantile(x,.95),"n":n}

def _seeds(seed,runs):
    r=random.Random(seed);out=[];used=set()
    while len(out)<runs:
        x=r.getrandbits(32)
        if x not in used:out.append(x);used.add(x)
    return out

def _validated_config(config):
    from ecosystem import default_config,validate
    if config is not None and not isinstance(config,dict):raise ValueError("Configuration must be an object.")
    c=default_config()
    if config:c.update(copy.deepcopy(config))
    c=validate(c);c["require_approval"]=False
    # Each comparison starts with a fresh engine, not persisted lifetime memory.
    if "memory" in c:c["memory"]=[]
    return c

def _policy_list(chosen,allowed):
    if chosen is None:return list(allowed)
    if not isinstance(chosen,(tuple,list)) or not chosen or any(not isinstance(s,str) or s not in allowed for s in chosen):
        raise ValueError("Choose known policies.")
    if len(set(chosen))!=len(chosen):raise ValueError("Duplicate policy.")
    return list(chosen)

def _recovery_row(m,strategy,coordination,seed,trial):
    row={"strategy":strategy,"coordination":coordination,"seed":seed,"trial":trial}
    for k in RECOVERY_METRICS:
        if k=="recovery_observation_fraction":
            obs=_numeric(m.get("recovery_duration_count"));cens=_numeric(m.get("recovery_duration_censored"))
            row[k]=obs/(obs+cens) if obs is not None and cens is not None and obs+cens>0 else None
        else:row[k]=_numeric(m.get(k))
    if row["recovery_duration_count"]==0:row["mean_recovery_minutes"]=None
    row["resource_conserved"]=m.get("resource_conserved") if isinstance(m.get("resource_conserved"),bool) else None
    return row

def _compare(config,runs,seed,choices,axis):
    from ecosystem import simulate_metrics
    runs=_int(runs,"Runs",1,100);seed=_int(seed,"Seed",0,2**32-1)
    base=_validated_config(config);seeds=_seeds(seed,runs);rows=[]
    for choice in choices:
        for trial,s in enumerate(seeds,1):
            c=copy.deepcopy(base);c[axis]=choice;c["seed"]=s
            m=simulate_metrics(c)
            if not isinstance(m,dict):raise ValueError("Ecosystem did not return metric values.")
            rows.append(_recovery_row(m,c["strategy"],c["coordination"],s,trial))
    by={c:[r for r in rows if r[axis]==c] for c in choices}
    summary={c:{k:interval(r.get(k) for r in by[c]) for k in RECOVERY_METRICS} for c in choices}
    reference=("static" if "static" in choices else choices[0]) if axis=="strategy" else ("centralised" if "centralised" in choices else choices[0])
    paired={}
    for c in choices:
        if c==reference:continue
        paired[c]={k:interval(a[k]-b[k] if a[k] is not None and b[k] is not None else None for a,b in zip(by[c],by[reference])) for k in RECOVERY_METRICS}
    conservation={c:{"passed":sum(x["resource_conserved"] is True for x in by[c]),
                     "failed":sum(x["resource_conserved"] is False for x in by[c]),
                     "unknown":sum(x["resource_conserved"] is None for x in by[c])} for c in choices}
    return {"type":"recovery" if axis=="strategy" else "coordination","axis":axis,"seed":seed,"runs":runs,
            "seeds":seeds,"config":base,"choices":choices,"strategies":choices if axis=="strategy" else [base["strategy"]],
            "coordination_policies":choices if axis=="coordination" else [base["coordination"]],
            "summary":summary,"rows":rows,"reference":reference,"paired_differences":paired,
            "resource_integrity":conservation,"primary_metrics":list(RECOVERY_PRIMARY),
            "decision_mode":"automatic_simulation_only","initial_memory":"fresh per replication",
            "limitations":list(RECOVERY_LIMITATIONS),"limitations_ar":list(RECOVERY_LIMITATIONS_AR)}

def run_experiment(config=None,runs=20,seed=42,strategies=None):
    return _compare(config,runs,seed,_policy_list(strategies,STRATEGIES),"strategy")

def compare_coordination(config=None,runs=15,seed=42,policies=None,strategy=None):
    from ecosystem import validate
    c=_validated_config(config)
    if strategy is not None:c["strategy"]=_policy_list([strategy],STRATEGIES)[0]
    # Use the engine's validation to discover which explicit choices it supports.
    candidates=("centralised","decentralised","hybrid","independent","cooperative")
    allowed=[]
    for p in candidates:
        try:
            normalized=validate(dict(c,coordination=p))
            if normalized.get("coordination")==p:allowed.append(p)
        except ValueError:pass
    if not allowed:raise ValueError("Engine does not expose supported coordination policies.")
    return _compare(c,runs,seed,_policy_list(policies,allowed),"coordination")

def export_csv(result):
    """Return raw trial or sample-level data. Protect text cells from formulas."""
    if not isinstance(result,dict) or not isinstance(result.get("rows"),list):raise ValueError("Supply benchmark results.")
    if result.get("type")=="anomaly":
        fields=["method","seed","sample","minute","label","episode",*FEATURES,"score","threshold","expected_anomaly","predicted_anomaly"]
    elif result.get("type") in ("recovery","coordination"):
        fields=["strategy","coordination","seed","trial",*RECOVERY_METRICS,"resource_conserved"]
    else:raise ValueError("Unknown benchmark export type.")
    buffer=io.StringIO(newline="");writer=csv.DictWriter(buffer,fields,extrasaction="ignore");writer.writeheader()
    for row in result["rows"]:
        clean={}
        for k in fields:
            v=row.get(k)
            if isinstance(v,str) and (v.lstrip().startswith(("=","+","-","@")) or v.startswith(("\t","\r","\n"))):v="'"+v
            if v is not None and not isinstance(v,(str,int,float,bool)):raise ValueError("Invalid benchmark field.")
            clean[k]=v
        writer.writerow(clean)
    return buffer.getvalue()

experiment=run_experiment
csv_export=export_csv

ANOMALY_METRICS={
    "precision":("Precision","الدقة","fraction"),"recall":("Recall","الاستدعاء","fraction"),
    "f1":("F1 score","درجة F1","fraction"),
    "false_alarms":("False alarm count","عدد الإنذارات الكاذبة","count"),
    "false_alarm_rate":("False alarm rate","نسبة الإنذارات الكاذبة","fraction"),
    "familiar_recall":("Predefined failure recall","استدعاء الفشل المألوف","fraction"),
    "unseen_recall":("Alternate failure recall","استدعاء الفشل غير المألوف","fraction"),
    "mean_detection_delay":("Observed mean detection delay","متوسط تأخير الكشف المرصود","min"),
    "detected_episodes":("Detected episodes","الحلقات المكتشفة","count"),
    "missed_episodes":("Missed episodes","الحلقات غير المكتشفة","count"),
    "runtime_ms":("Estimator fit/score runtime","زمن تدريب واحتساب الدرجات","ms"),
    "peak_traced_bytes":("Peak traced Python allocations","ذروة تخصيصات بايثون المتتبعة","bytes"),
    "threshold":("Normal-only score threshold","عتبة درجات المعايرة الطبيعية","score"),
    "tp":("True positives","إيجابي صحيح","count"),"fp":("False positives","إيجابي كاذب","count"),
    "tn":("True negatives","سلبي صحيح","count"),"fn":("False negatives","سلبي كاذب","count"),
}
def _clean(v):
    import json
    if isinstance(v,(dict,list,tuple)):v=json.dumps(v,ensure_ascii=False,sort_keys=True)
    return str(v if v is not None else "").replace("\\","\\\\").replace("|","\\|").replace("\r"," ").replace("\n"," ").replace("<","&lt;").replace(">","&gt;")
def _fmt(v,ar=False):
    n=_numeric(v)
    return ("غير متاح" if ar else "unavailable") if n is None else f"{n:,.5f}".rstrip("0").rstrip(".")
def _table(headers,rows):
    return ["| "+" | ".join(_clean(x) for x in headers)+" |","| "+" | ".join("---" for _ in headers)+" |",
            *("| "+" | ".join(_clean(x) for x in row)+" |" for row in rows)]
def _ci(stats,ar):
    return _fmt(stats.get("low"),ar)+" – "+_fmt(stats.get("high"),ar)

def report(anomaly_result=None,experiment=None,coordination=None):
    """Bilingual research reports from actual benchmark outputs, not predictions."""
    if isinstance(anomaly_result,dict) and anomaly_result.get("type")=="recovery" and experiment is None:
        experiment=anomaly_result;anomaly_result=None
    if isinstance(anomaly_result,dict) and anomaly_result.get("type")=="coordination" and coordination is None:
        coordination=anomaly_result;anomaly_result=None
    if not any(isinstance(r,dict) and isinstance(r.get("summary"),dict) for r in (anomaly_result,experiment,coordination)):
        raise ValueError("Run at least one benchmark before reporting.")
    out={}
    for ar in (False,True):
        t=lambda en,ara:ara if ar else en
        lines=[t("# MANA'A | مناعة — Research benchmark report","# مناعة | MANA'A — تقرير المعيار البحثي"),"",
            "> "+t("Independent fictional laboratory. No affiliation, official endorsement, operational protection or real recovery is claimed.",
                  "مختبر افتراضي مستقل. لا يدعى ارتباط أو اعتماد رسمي أو حماية تشغيلية أو تعاف حقيقي."),""]
        if anomaly_result:
            a=anomaly_result
            lines += [t("## Synthetic anomaly detection","## كشف الشذوذ الافتراضي"),"",
                f"{t('Seed','البذرة')}: {_clean(a.get('seed'))}  ",
                f"{t('Normal training / normal calibration / held-out tests','التدريب الطبيعي / المعايرة الطبيعية / عينات الاختبار')}: {_clean(a.get('train_size'))} / {_clean(a.get('calibration_size'))} / {_clean(a.get('test_size'))}  ",
                f"{t('Feature set','مجموعة السمات')}: {_clean(a.get('features'))}  ",
                f"{t('Local library versions','إصدارات المكتبات المحلية')}: {_clean(a.get('versions'))}","",
                t("Median/MAD, Isolation Forest and novelty LOF were fitted/scored without test labels. Labels only evaluate predictions; detection threshold derives from separate normal calibration.",
                  "دُربت وقُيّمت درجات الوسيط والانحراف المطلق وغابة العزل وعامل القيم الشاذة المحلي دون تسميات الاختبار. تُستخدم التسميات لتقييم التنبؤات فقط والعتبة من معايرة طبيعية منفصلة."),""]
            rows=[]
            for method,metrics in a.get("summary",{}).items():
                for k,labels in ANOMALY_METRICS.items():
                    rows.append([METHOD_LABELS.get(method,(method,method))[int(ar)],labels[int(ar)],labels[2],_fmt(metrics.get(k),ar)])
            lines += _table([t("Method","الطريقة"),t("Measure","المؤشر"),t("Unit","الوحدة"),t("Observed value","القيمة المرصودة")],rows)
            lines += ["",t("### Episode-level delay observations","### رصد تأخير الكشف على مستوى الحلقة"),""]
            eps=[]
            for method,metrics in a.get("summary",{}).items():
                for e in metrics.get("episodes",[]):
                    eps.append([METHOD_LABELS.get(method,(method,method))[int(ar)],e.get("episode"),e.get("label"),e.get("start_minute"),
                                _fmt(e.get("first_alert_minute"),ar),_fmt(e.get("delay_minutes"),ar)])
            lines+=_table([t("Method","الطريقة"),t("Episode","الحلقة"),t("Truth label","التسمية الحقيقية الافتراضية"),t("Start minute","دقيقة البداية"),t("First alert","أول تنبيه"),t("Delay minutes","دقائق التأخير")],eps)
            lines+=["",t("### Anomaly research limits","### حدود بحث الشذوذ"),""]
            lines+=["- "+x for x in (ANOMALY_LIMITATIONS_AR if ar else ANOMALY_LIMITATIONS)]
        for r,title_en,title_ar in ((experiment,"## Recovery strategy comparison","## مقارنة استراتيجيات التعافي"),(coordination,"## Coordination policy comparison","## مقارنة سياسات التنسيق")):
            if not r:continue
            lines += ["",t(title_en,title_ar),"",
                f"{t('Master seed','البذرة الرئيسة')}: {_clean(r.get('seed'))}  ",
                f"{t('Replications per policy','التكرارات لكل سياسة')}: {_clean(r.get('runs'))}  ",
                f"{t('Derived seeds','البذور المشتقة')}: {_clean(r.get('seeds'))}  ",
                f"{t('Configuration','الإعداد')}: {_clean(r.get('config'))}","",
                t("Hypothetical automatic model decisions only, fresh initial memory per run. Two-sided approximate Student-t 95% mean intervals; unavailable values not zero.",
                  "قرارات تلقائية افتراضية داخل النموذج فقط مع ذاكرة جديدة لكل تشغيل. فترات ثقة تقريبية 95% ثنائية الطرف؛ القيم غير المتاحة ليست صفراً."),""]
            rows=[]
            for choice,stats in r.get("summary",{}).items():
                for k,labels in RECOVERY_METRICS.items():
                    if k not in stats:continue
                    v=stats[k]
                    rows.append([STRATEGY_LABELS.get(choice,(choice,choice))[int(ar)],labels[int(ar)],labels[2],
                                 _fmt(v.get("mean"),ar),_ci(v,ar),_fmt(v.get("p50"),ar),_fmt(v.get("p95"),ar),v.get("n")])
            lines+=_table([t("Policy","السياسة"),t("Metric","المؤشر"),t("Unit","الوحدة"),t("Mean","المتوسط"),t("95% interval","فترة 95%"),"P50","P95","n"],rows)
            ref=r.get("reference","unknown")
            lines += ["",t("### Paired differences","### الفروق المقترنة"),"",
                      f"{t('Reference','المرجع')}: {_clean(STRATEGY_LABELS.get(ref,(ref,ref))[int(ar)])}. ",
                      t("Each difference is policy minus reference on the same seed; positive is not necessarily better.",
                        "كل فرق هو السياسة ناقص المرجع للبذرة نفسها؛ الفرق الموجب لا يعني بالضرورة نتيجة أفضل."),""]
            delta=[]
            for choice,stats in r.get("paired_differences",{}).items():
                for k in RECOVERY_PRIMARY:
                    v=stats.get(k) or {}
                    delta.append([STRATEGY_LABELS.get(choice,(choice,choice))[int(ar)],RECOVERY_METRICS[k][int(ar)],_fmt(v.get("mean"),ar),_ci(v,ar),v.get("n")])
            if delta:lines+=_table([t("Policy","السياسة"),t("Metric","المؤشر"),t("Mean difference","متوسط الفرق"),t("95% interval","فترة 95%"),"n"],delta)
            else:lines += [t("No paired comparator selected.","لم تحدد مقارنة مقترنة.")]
            lines+=["",t("### Resource checks","### اختبارات الموارد"),""]
            lines+=_table([t("Policy","السياسة"),t("Passed","ناجح"),t("Failed","فاشل"),t("Unknown","غير معروف")],
                      [(STRATEGY_LABELS.get(c,(c,c))[int(ar)],m.get("passed"),m.get("failed"),m.get("unknown")) for c,m in r.get("resource_integrity",{}).items()])
            lines+=["",t("### Recovery research limits","### حدود بحث التعافي"),""]
            lines+=["- "+x for x in (RECOVERY_LIMITATIONS_AR if ar else RECOVERY_LIMITATIONS)]
        lines += ["",t("## Interpretation and reproducibility","## التفسير وقابلية التكرار"),"",
                  t("Compare the actual trade-offs in this experiment; no universally superior method or real-world protection is claimed. Retain raw CSV, seeds and configuration. Repeat with varied failure signatures and assumptions before any authorised human review.",
                    "قارن المفاضلات الفعلية في هذه التجربة؛ لا يُدعى وجود طريقة متفوقة عالمياً أو حماية حقيقية. احتفظ بالصفوف الخام والبذور والإعداد وكرر بتوقيعات فشل وافتراضات مختلفة قبل أي مراجعة بشرية مخولة."),""]
        out["ar" if ar else "en"]="\n".join(lines)
    return out

generate_report=report
