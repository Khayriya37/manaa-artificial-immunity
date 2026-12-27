"""MANA'A synthetic ecosystem tests, no host or real operations."""
import unittest,json,math
from copy import deepcopy
import ecosystem as e

class EcosystemTests(unittest.TestCase):
    def test_configuration_and_components(self):
        initial=e.Ecosystem().snapshot()
        self.assertEqual(initial["tick"],0)
        self.assertEqual(len(initial["components"]),9)
        self.assertEqual(len(initial["dependencies"]),6)
        self.assertEqual(len(initial["agents"]),6)
        self.assertTrue(initial["metrics"]["resource_conserved"])
        self.assertEqual(initial["metrics"]["resource_total"],initial["initial_total_resources"])
        self.assertIsNone(initial["metrics"]["mean_recovery_minutes"])
        self.assertTrue(all(c["name"].startswith("Fictional") for c in initial["components"]))

    def test_reproducibility_fast_metrics(self):
        cfg={"seed":42,"scenario":"combined","strategy":"evolutionary","steps":12}
        a=e.simulate(cfg);b=e.simulate(cfg)
        self.assertEqual(a,b)
        self.assertEqual(a["metrics"],e.simulate_metrics(cfg))
        self.assertNotEqual(a["failure_schedule"],e.simulate(dict(cfg,seed=43))["failure_schedule"])
        json.dumps(a,allow_nan=False)

    def test_matched_competition_and_evolution(self):
        cfg={"seed":42,"scenario":"combined","steps":16,"agent_availability":100}
        results={strategy:e.simulate(dict(cfg,strategy=strategy)) for strategy in e.STRATEGIES}
        base=results["static"]
        for strategy,r in results.items():
            self.assertEqual(r["failure_schedule"],base["failure_schedule"])
            self.assertEqual(r["initial_total_resources"],base["initial_total_resources"])
            self.assertEqual(r["metrics"]["generated_work"],base["metrics"]["generated_work"])
            self.assertEqual(r["status"],"completed")
            self.assertTrue(r["metrics"]["resource_conserved"])
            self.assertTrue(all(a["action"] in e.ACTIONS for a in r["recoveries"]))
        self.assertGreater(len(results["cooperative"]["recoveries"]),0)
        self.assertTrue(any(len(r["candidate_scores"])>1 for r in results["evolutionary"]["recommendations"]))
        for rec in results["evolutionary"]["recommendations"]:
            self.assertLessEqual(len(rec["candidate_scores"]),24)
            self.assertTrue(all(c["action"] in e.ACTIONS and math.isfinite(c["score"]) for c in rec["candidate_scores"]))
            self.assertTrue(rec["alternatives"] and rec["evidence"] and rec["uncertainty"])
        self.assertTrue(all(a["action"]=="restart_service" for a in base["recoveries"]))

    def test_conservation_workload_every_step(self):
        c=e.Ecosystem({"seed":42,"scenario":"combined","strategy":"evolutionary","severity":5,"steps":20})
        initial=c.snapshot()["initial_total_resources"]
        for _ in range(20):
            s=c.step()
            self.assertEqual(s["metrics"]["resource_total"],initial)
            for x in s["components"]:
                self.assertGreaterEqual(x["resource_units"],x["reserve"])
                self.assertEqual(x["generated_work"],x["recovered_work"]+x["backlog"])
                self.assertTrue(0<=x["health"]<=100);self.assertTrue(0<=x["availability"]<=100)
            self.assertEqual(s["metrics"]["generated_work"],s["metrics"]["recovered_work"]+s["metrics"]["total_backlog"])
        self.assertEqual(s["status"],"completed");self.assertEqual(s,c.step())

    def test_manual_review_reject_modify_and_approval(self):
        c=e.Ecosystem({"scenario":"combined","require_approval":True,"agent_availability":100})
        s=c.run()
        self.assertEqual(s["status"],"paused")
        self.assertGreater(s["metrics"]["pending"],0);self.assertEqual(s["metrics"]["actions"],0)
        self.assertEqual(c.run(),s)
        rec=next(r for r in s["recommendations"] if r["status"]=="pending")
        with self.assertRaises(ValueError):c.decide(rec["id"],"modify","execute_command")
        after=c.decide(rec["id"],"modify","adjust_workload",20)
        self.assertEqual(after["recoveries"][-1]["action"],"adjust_workload")
        self.assertEqual(after["recoveries"][-1]["source"],"human")
        self.assertEqual(after["metrics"]["resource_total"],s["metrics"]["resource_total"])
        with self.assertRaises(ValueError):c.decide(rec["id"],"approve")
        next_rec=next((r for r in after["recommendations"] if r["status"]=="pending"),None)
        if next_rec:
            after=c.decide(next_rec["id"],"reject")
            self.assertEqual(after["metrics"]["rejected"],1)
            self.assertEqual(after["metrics"]["actions"],1)
        pending=next((r for r in after["recommendations"] if r["status"]=="pending"),None)
        if pending:
            after=c.decide(pending["id"],"approve")
            self.assertEqual(after["metrics"]["approved"],2)
        self.assertTrue(all(r["source"]=="human" for r in after["recoveries"]))

    def test_agent_coordination_and_priority(self):
        cfg={"scenario":"combined","agent_availability":100,"steps":8}
        central=e.Ecosystem(dict(cfg,coordination="centralised"))
        central.set_agent_availability("coordinator",0);a=central.run()
        self.assertEqual(a["metrics"]["recommendations"],0)
        decentral=e.Ecosystem(dict(cfg,coordination="decentralised"))
        decentral.set_agent_availability("coordinator",0);b=decentral.run()
        self.assertGreater(b["metrics"]["recommendations"],0)
        c=e.Ecosystem(cfg);priority=c.set_priority("APP-01",5)
        self.assertEqual(next(x["priority"] for x in priority["components"] if x["id"]=="APP-01"),5)
        self.assertEqual(priority["decisions"][-1]["decision"],"set_priority")

    def test_immune_memory_cross_run_and_validation(self):
        s=e.simulate({"scenario":"combined","strategy":"cooperative","steps":16,"agent_availability":100})
        memory=s["immune_memory"];self.assertTrue(memory)
        normalized=e.validate_memory(memory)
        self.assertTrue(all(m["synthetic"] and m["source"]=="prior_exercise" for m in normalized))
        c=e.Ecosystem({"scenario":"combined","strategy":"cooperative","steps":16},memory=memory)
        self.assertEqual(c.snapshot()["metrics"]["immune_memory_entries"],len(memory))
        oid=next(x["id"] for x in c.snapshot()["components"] if x["type"]==memory[0]["component_type"])
        matches=c.memory_lookup(oid);self.assertTrue(matches);self.assertTrue(all(0<=m["similarity"]<=100 for m in matches))
        tampered=deepcopy(memory);tampered[0]["lesson"]="do not trust raw text"
        self.assertNotIn("do not trust raw text",json.dumps(e.validate_memory(tampered)))
        tampered[0]["synthetic"]=False
        with self.assertRaises(ValueError):e.validate_memory(tampered)
        bad=deepcopy(memory);bad[0]["action"]="host_restart"
        with self.assertRaises(ValueError):e.validate_memory(bad)
        with self.assertRaises(ValueError):e.validate_memory([memory[0]]*257)
        for a in s["recoveries"]:
            if a["memory_recorded"]:
                self.assertTrue(a["outcome"])
                self.assertIn(a["outcome"]["memory_id"],{m["id"] for m in s["memory_journal"]})

    def test_replay_resume_and_telemetry(self):
        c=e.Ecosystem({"scenario":"unseen","steps":12})
        s=c.run(4);r=e.Ecosystem.from_state(json.loads(json.dumps(s)))
        self.assertEqual(c.snapshot(),r.snapshot())
        self.assertEqual(c.step(),r.step())
        final=c.run();past=c.replay(3)
        self.assertEqual(past["components"],final["history"][3]["components"])
        self.assertEqual(past["metrics"],final["history"][3]["metrics"])
        self.assertEqual(c.snapshot(),final)
        self.assertTrue(all(t["tick"]<=3 for t in past["telemetry"]))
        self.assertTrue(all("label" not in t and "failure_category" not in t for t in final["telemetry"]))
        self.assertEqual(len(final["telemetry"]),(final["tick"]+1)*len(final["components"]))
        self.assertEqual(final["metrics"]["novel_failures"],final["metrics"]["failures"])

    def test_all_scenarios_and_bounds(self):
        for scenario in e.SCENARIOS:
            with self.subTest(scenario=scenario):
                r=e.simulate({"scenario":scenario,"steps":5,"apps":2,"dbs":1,"agent_availability":100})
                self.assertEqual(r["tick"],5);self.assertGreater(r["metrics"]["failures"],0)
                if scenario=="backup_unavailable":self.assertTrue(all(f["component_id"].startswith("DB") for f in r["failure_schedule"]))
                self.assertTrue(r["metrics"]["resource_conserved"])
                for v in r["metrics"].values():
                    if v is not None:self.assertTrue(math.isfinite(float(v)))
                json.dumps(r,allow_nan=False)
        for bad in ({"steps":121},{"apps":1},{"dbs":0},{"agent_availability":101},{"strategy":"exploit"},{"scenario":"real"},{"coordination":"unknown"},{"resource_scale":float("nan")},{"severity":0}):
            with self.subTest(bad=bad),self.assertRaises(ValueError):e.Ecosystem(bad)

    def test_resource_and_uncertainty_effective(self):
        cfg={"scenario":"combined","steps":10}
        a=e.simulate(dict(cfg,resource_scale=.75));b=e.simulate(dict(cfg,resource_scale=1.25))
        self.assertLess(a["initial_total_resources"],b["initial_total_resources"])
        self.assertEqual(a["failure_schedule"],b["failure_schedule"])
        self.assertNotEqual(a["metrics"],b["metrics"])
        low=e.simulate(dict(cfg,uncertainty=0));high=e.simulate(dict(cfg,uncertainty=2))
        self.assertNotEqual(low["metrics"]["generated_work"],high["metrics"]["generated_work"])
        self.assertEqual([(x["tick"],x["category"],x["component_id"]) for x in low["failure_schedule"]],
                         [(x["tick"],x["category"],x["component_id"]) for x in high["failure_schedule"]])

if __name__=="__main__":unittest.main()
