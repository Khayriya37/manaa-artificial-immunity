# Academic research proposal
## Evaluating Adaptive Cyber Resilience Using Artificial Immune Agents in Isolated Software Ecosystems

**Proposed researcher:** Khayriya Alqaood
**Status:** Independent research proposal; methodology and software framework, not a completed empirical study.

### Abstract

Modern services experience interruptions whose symptoms may resemble earlier incidents or represent novel failure patterns. This study proposes a bounded, offline software ecosystem to evaluate whether artificial immune-inspired observation, historical memory, multi-agent cooperation and evolutionary recovery selection can improve resilience under synthetic disruptions. Simulated applications, databases, dependencies and limited abstract resources are observed by virtual agents. Detection compares robust statistics with unsupervised novelty detection; recovery compares static rules, a single agent, cooperative agents and evolutionary selection over predefined actions. A human review mode examines evidence, alternatives and uncertainty while decisions affect only virtual state. Matched-seed experiments measure detection quality, service loss, recovery timing, resources and stability. Rather than presuppose superiority of adaptive methods, the study will identify conditions in which adaptive methods offer measurable benefits, trade-offs or failures. Results are confined to the model and cannot establish actual infrastructure protection.

### Background and research gap

Incident response requires both observation of abnormal conditions and informed restoration. Historical knowledge can offer candidate responses, but novel symptoms, stale observations, resource limits and partial information can make those responses unreliable. The artificial immune analogy here refers to observation, normal baselines, response selection and accumulated memory; it does not claim biological validity or a model of threat actors. Offline, CPU-accessible experiments provide a testbed for comparative research without sensitive telemetry or operational changes. A formal literature review should examine artificial immune systems, unsupervised anomaly detection, constrained resource allocation, decentralised coordination, evolutionary optimisation and reproducible simulation. Use peer-reviewed primary studies and authoritative standards; specific novelty claims await that review.

### Research questions and hypotheses

1. How do robust statistical and unsupervised detectors differ when evaluating familiar and deliberately held-out synthetic failure categories?
   - H1: detectors have different precision/recall and false-alarm trade-offs; unseen failure recall and delay are primary outcomes.
2. Does cooperation reduce service loss or time to restoration compared with static and single-agent recovery when resources/agents are limited?
   - H2: cooperation may reduce cumulative service loss when dependencies require coordinated recovery, but may increase resource burden or delays under impaired communication.
3. Can bounded evolutionary selection provide a better availability/stability trade-off than predefined or cooperative policy alone?
   - H3: any benefit may be context-dependent and accompanied by greater compute cost.
4. Under equivalent conditions, does memory of prior observed failures aid familiar event recommendations without harming unfamiliar event handling?
   - H4: similarity-based memory may improve response ordering in recurring scenarios; unreliable matches can be harmful.
5. How do centralised, decentralised and hybrid coordination respond to virtual agent unavailability?
   - H5: decentralised/hybrid policies may distribute work differently, with resilience and overhead trade-offs.

Every alternative is testable and neutral results or reversals are legitimate. No outcome has been established by this proposal.

### Model and experimental factors

The ecosystem represents only fictional applications, databases, resource counters, dependency edges, load and service health. Exogenous synthetic episodes include service degradation, resource pressure, workload spikes, dependency delay, backup unavailability and agent unavailability. An unseen combination is a separate experimental pattern; it is not a real zero-day exploit. Recovery actions are allowlisted virtual transitions only: resource redistribution, virtual restart, fictional backup restore, workload adjustment and priority ordering. The evolutionary search is bounded selection of action plans through the same simulated transitions; no executable code generation.

Independent variables: detector, recovery policy (static/single/cooperative/evolutionary), coordination (centralised/decentralised/hybrid), scenario, severity, agent availability, resource scale and uncertainty. Use the same ecosystem size, failure schedule or common exogenous random stream, service priority, horizon and action budget for each paired policy. If internal execution alters the random stream, pre-generate exogenous conditions or verify identical event schedules before interpreting paired results. Record seed, duration, threshold, population/generation cap, fitness weights and memory starting state. For manual approval evaluation, script the same explicit decisions or analyse manual sessions separately; do not confound policy comparison with researcher behaviour.

### Detector study: independent train, calibration and test

- Create normal-only synthetic training and separate normal-only calibration samples. Fix thresholds/hyperparameters without looking at evaluation labels; train/calibration/test observation streams and random seeds are disjoint.
- Use held-out test streams with normal observations, previously characterised synthetic failures and a distinct novel category. Matching an anomaly is not the same as classifying its root cause.
- Compare robust median/MAD baseline, Isolation Forest and Local Outlier Factor (novelty mode, where eligible and actually installed). Record exact feature schema, scaling, random state, threshold/fallback logic, and any unsupported case.
- Report confusion matrices, precision TP/(TP+FP), recall TP/(TP+FN), F1, false positive counts and FPR FP/(FP+TN), by category and pooled. Undefined denominators remain undefined. Time to first detection in an injected event is a delay, not a wall-clock classifier latency. Record missed events and censoring; separate true processing runtime and Python-traced peak allocations from full process/RSS memory.
- Report training/calibration data sizes, held-out sample sizes, episode counts and normal/failure imbalance. Compare fixed threshold and sensitivity of threshold selection. Don't tune on test data or treat synthetic labels as reality.

### Recovery and coordination studies

Use matched-seed comparisons between static, single-agent, cooperative and evolutionary recovery and separately between centralised, decentralised and hybrid modes. Start with a predeclared baseline scenario and generalize to mixed, familiar, unseen and combined disruption conditions. Report service availability/resilience, time-integrated service loss, recovery rate, backlog, conserved abstract resources, action count, recovery duration and number of recovered or right-censored episodes. Consult implemented algorithm documentation for exact metric formula and units. Report unweighted and priority-weighted availability if supported; avoid claiming one is direct business impact.

Separate virtual resources used/reallocated from total resource conservation; a conserved pool does not imply efficient use. For stability, predeclare an operationalization, such as temporal variability in availability or repeated degradation after restoration, and report it only if computed from exported state. Evaluate actual policy runtime separately from virtual simulated time. Where no recovery occurs during horizon, mark right-censored rather than count as immediate/zero; report observed durations alongside number recovered and censored. Use survival-analysis extension before population-level median/mean recovery claims.

Memory is case similarity over synthetic symptoms and recorded recovery outcomes. Compare fixed empty memory against a frozen, pre-generated training memory, then evaluate on independent future runs. Keep between-policy memory budgets matched. A similarity score is not an empirical probability of correct diagnosis. For a strict causal claim, implement an explicit policy-matched memory ablation; if unavailable, report memory demonstrations only.

Evolutionary optimisation must have a fixed evaluation budget, objective weights and candidate action grammar. Compare identical action eligibility and accounting across alternatives, report fitness trade-offs and evaluate selected decisions through actual simulation—not only fitness forecasts. Sensitivity of population/generation limits, relative weights and seeds should test fragility. The optimizer cannot act on the host.

### Statistical analysis plan

1. Pre-register primary outcomes (unseen category recall/FPR, integrated service loss, observed recovery time with censoring) and contrasts before running evaluation seeds.
2. Pilot with seeds reserved for debugging/calibration, then final experiments with a fixed non-overlapping list of at least 30 seeds if resources permit. Preserve all run rows including failures.
3. Treat a seed-level run as independent experimental unit; individual telemetry ticks and component observations are correlated. Summarize within seed, then across seeds.
4. Report means and standard deviations as appropriate, medians/IQR for skewed outcomes, and paired policy differences. The supplied experiment framework uses Student-t approximate intervals for means and paired differences where supported. For skewed, bounded, censored or very small samples, use robust paired bootstrap/permutation or survival methods in a separately documented extension. Show sample count and precision limitations; intervals quantify simulation sample uncertainty under assumptions, not external validity.
5. Report effect sizes in original units, not just p-values. Control multiplicity for inferential families if formal tests are added (e.g. Holm procedure), and distinguish confirmatory from exploratory sensitivity. Do not infer superiority from overlap or non-overlap of separate intervals alone.
6. Sensitivity grid: mild/strong disruptions, small/high resource pool, partial agent availability, uncertain telemetry, varied dependency density or ecosystem size where implemented. Hold other settings fixed before interactions. Report instability, negative results and any dropped run.
7. Preserve raw CSV/JSON, environment/versions, exact config, generator/implementation revision, seeds, detector thresholds and decision outcomes. Generate tables programmatically; no hand-entered result values.

### Ethics, governance and external validity

No actual infrastructure, production logs, credentials, government documents, malware, exploit execution, host commands, or real service orchestration. Simulation data are fictional. Human approval means approval of abstract virtual actions; it confers no real authority. No field deployment, CNI protection claim, production security certification or NCSC affiliation is implied. Independent institutional review would be necessary for any later project involving humans, confidential data or operational systems.

Major limitations: synthetic generator bias, simplification of dependencies and agent communication, heuristic reward functions, potentially circular simulated forecasts, uncalibrated confidence, finite horizon, rare-event uncertainty and single-laptop resource measurement. Offline operation does not establish secure deployment. Compare measured results honestly and limit conclusions to the tested model.

### Expected deliverables and publication structure

Working local simulator; synthetic datasets; tests/invariants; telemetry and action history; anomaly and policy experiment outputs; Arabic/English demonstration/reporting where implemented; algorithm, threat-model and environment notes; source/seed/version metadata; strategic alignment note (see ALIGNMENT.md).

Suggested manuscript sections: abstract, motivation and related work, model assumptions, safety boundaries, detector and coordination/recovery methods, memory and evolutionary design, reproducibility protocol, results (populate only from executed final runs), sensitivity and limitations, discussion, conclusions and artifacts. No results are attached to this proposal.

### Primary public context

- Bahrain NCSC, [National Cyber Security Strategy 2025–2028](https://ncsc.gov.bh/en/national-strategy/bahrain-national-cyber-security-strategy-2025-2028.html), especially [research, development and innovation](https://www.ncsc.gov.bh/assets/images/National_Cyber_Security_Strategy_Summary_2025_2028_1517a02fac.pdf#page=19).
- NIST, [Cybersecurity Framework 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final), 26 February 2024.
- NIST, [SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final), 3 April 2025.

These public sources motivate the resilience and research framing. They do not validate MANA'A's algorithms or empirical results.
