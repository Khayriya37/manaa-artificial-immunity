"""MANA'A offline tests with generated telemetry and synthetic ecosystem only."""
import csv,io,math,os,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from research import (FEATURES,METHODS,STRATEGIES,generate_telemetry,anomaly_benchmark,_fit_score,interval,
                      run_experiment,compare_coordination,export_csv,report)
class AnomalyTests(unittest.TestCase):
    def test_separate_data_and_label_blind_scoring(self):
        d=generate_telemetry(17,40,50)
        self.assertEqual(d,generate_telemetry(17,40,50))
        self.assertNotEqual(d,generate_telemetry(18,40,50))
        self.assertEqual(len(d["train"]),40)
        self.assertEqual(len(d["calibration"]),40)
        self.assertTrue(all(len(v)==len(FEATURES) for v in d["train"]+d["calibration"]))
        test=[[x[k] for k in FEATURES] for x in d["test"]]
        self.assertEqual({r["label"] for r in d["test"]},{"normal","familiar_failure","unseen_failure"})
        for r in d["test"]:r["label"]="changed truth, same features"
        self.assertEqual(test,[[r[k] for k in FEATURES] for r in d["test"]])
        thresh,scores=_fit_score("median_mad",d["train"],d["calibration"],test,17)
        self.assertEqual((thresh,scores),_fit_score("median_mad",d["train"],d["calibration"],test,17))
    def test_real_estimators_metrics_and_reproducibility(self):
        env=os.environ.get("LOKY_MAX_CPU_COUNT")
        a=anomaly_benchmark(42,60,60);b=anomaly_benchmark(42,60,60)
        self.assertEqual(os.environ.get("LOKY_MAX_CPU_COUNT"),env)
        self.assertEqual(a["methods"],list(METHODS));self.assertEqual(a["rows"],b["rows"])
        self.assertEqual(len(a["rows"]),3*60)
        for method,m in a["summary"].items():
            rr=[r for r in a["rows"] if r["method"]==method]
            self.assertEqual(m["tp"]+m["fp"]+m["tn"]+m["fn"],60)
            self.assertEqual(m["false_alarms"],m["fp"])
            self.assertTrue(all(math.isfinite(r["score"]) for r in rr))
            self.assertEqual(m["tp"],sum(r["expected_anomaly"] and r["predicted_anomaly"] for r in rr))
            self.assertEqual(m["recall"],m["tp"]/(m["tp"]+m["fn"]))
            self.assertGreater(m["runtime_ms"],0)
            self.assertGreater(m["peak_traced_bytes"],0)
            self.assertEqual(m["detected_episodes"]+m["missed_episodes"],2)
        self.assertEqual(len(list(csv.DictReader(io.StringIO(export_csv(a))))),180)
        text=report(a);self.assertIn("Isolation Forest",text["en"]);self.assertIn("كشف الشذوذ",text["ar"])
        self.assertIn("not total RSS",text["en"])
    def test_input_validation_and_statistics(self):
        for seed,tr,te in [(-1,40,50),(1,39,50),(1,40,49),(1,2001,50)]:
            with self.assertRaises(ValueError):generate_telemetry(seed,tr,te)
        s=interval([1,2,3]);self.assertEqual(s["mean"],2)
        self.assertAlmostEqual(s["low"],2-4.303/(3**.5))
        self.assertEqual(interval([None,4])["n"],1)
        self.assertIsNone(interval([None,4])["high"])
class RecoveryIntegrationTests(unittest.TestCase):
    def setUp(self):
        from ecosystem import default_config
        self.c=default_config();self.c.update(steps=6,apps=2,dbs=1,require_approval=True)
    def test_policy_comparison_real_metrics_and_matched_seeds(self):
        a=run_experiment(self.c,3,42)
        self.assertEqual(a,run_experiment(self.c,3,42))
        self.assertEqual(a["strategies"],list(STRATEGIES))
        self.assertEqual(len(a["rows"]),12)
        self.assertFalse(a["config"]["require_approval"])
        self.assertEqual(a["decision_mode"],"automatic_simulation_only")
        for choice in STRATEGIES:
            records=[r for r in a["rows"] if r["strategy"]==choice]
            self.assertEqual([r["seed"] for r in records],a["seeds"])
            self.assertTrue(all(r["resource_conserved"] is True for r in records))
            self.assertAlmostEqual(a["summary"][choice]["availability"]["mean"],sum(r["availability"] for r in records)/3)
            for r in records:
                if r["recovery_duration_count"]==0:self.assertIsNone(r["mean_recovery_minutes"])
        self.assertEqual(len(list(csv.DictReader(io.StringIO(export_csv(a))))),12)
        self.assertIn("Paired differences",report(experiment=a)["en"])
    def test_coordination(self):
        x=compare_coordination(self.c,2,19,strategy="cooperative")
        self.assertEqual(x["axis"],"coordination")
        self.assertEqual(set(x["coordination_policies"]),{"centralised","decentralised","hybrid"})
        self.assertEqual(len(x["rows"]),6)
        self.assertTrue(all(r["strategy"]=="cooperative" for r in x["rows"]))
        for p in x["coordination_policies"]:
            self.assertEqual([r["seed"] for r in x["rows"] if r["coordination"]==p],x["seeds"])
        self.assertIn("Coordination policy comparison",report(coordination=x)["en"])
if __name__=="__main__":unittest.main()
