# MANA’A | مناعة — Research benchmark methodology

## Scope

Independent synthetic artificial-immunity research, not a conventional antivirus, endpoint agent or live cyber-response tool. The anomaly evaluator, ecosystem simulations and exports do not inspect actual host telemetry, running services, security logs, applications, credentials, connections or external infrastructure. Test results are model outputs only. There is no NCSC endorsement or compliance claim.

## Anomaly detection experiment

The standard-library seeded pseudorandom generator creates five features: error_rate, latency_ms, workload_ratio, health_loss and availability_loss. Sampling distributions are deliberately illustrative. Error, health loss and availability loss represent percentage-like synthetic quantities; workload_ratio is dimensionless. A fixed seed yields the same cohorts.

1. Generate normal-only training samples (40–2,000) and separate normal-only calibration samples (40–200, dependent on training size).
2. Generate held-out test samples (50–2,000), with normal periods and two labelled contiguous failure episodes: predefined/familiar signature (larger error and latency increases), alternate/unseen signature (greater health and availability loss without requiring the same latency pattern).
3. Fit feature centering/scaling with training median and median absolute deviation (1.4826 scaling, small positive scale floor). Feed **features only**, not labels, episode IDs or timestamps, into model training and prediction.
4. Compare three real scores: maximum absolute median/MAD feature score, scikit-learn Isolation Forest (80 trees, deterministic random state, one worker), and scikit-learn Local Outlier Factor (novelty=True, up to 20 neighbours, one worker). The local tested versions are sklearn 1.4.0 and NumPy 1.26.3.
5. Derive each threshold independently from the 95th percentile (higher quantile) of normal-only calibration scores. Flag strictly higher scores. Both failure types are held out of training and calibration; familiar means predefined signature, not supervised anomaly training. The alternate signature is a different synthetic test distribution, not a claim to detect unknown real threats.
6. Only after scores and thresholds are generated, score predictions against held-out truth. Report confusion counts, precision, recall, F1, false alarm count/rate, recall separately by failure signature, and first-alert delay per episode. One sample equals one simulated minute. Delay is measured only among detected episodes, with missed episodes separately counted. Missing precision or delay stays null, not zero.
7. Actual elapsed algorithm fitting, calibration/test scoring and threshold time uses perf_counter. Peak tracemalloc is traced Python allocations, not native memory/total RSS. Allocations/runtime vary across runs. Module imports are before measurements. Temporary one-worker process-only configuration avoids joblib physical-core discovery subprocesses and is restored after each benchmark.

Rates are fractions 0–1. Raw CSV has all sample scores, thresholds, truth and predictions; those labels are research evaluations of generated truth only, not actual incidents. Deterministic scores, not execution time or allocations, are reproducible under matching library versions. No repeated Monte Carlo confidence interval is claimed for this single anomaly dataset; vary the seed and failure distributions for robustness.

## Ecosystem recovery benchmark

Four predefined synthetic recovery strategies: static, single, cooperative and evolutionary. The evolutionary strategy is a model policy selection mechanism, not actual biological evolution, external AI or retraining real defenses. Coordination comparison separately varies centralised, decentralised and hybrid with a fixed selected recovery strategy.

For each policy, run each of the same derived trial seeds. The ecosystem starts fresh, with no previous memory. Human review pause is disabled **only inside automatic hypothetical benchmark runs** so complete repeatable simulations can be compared; interactive mode remains separate and no real system, action or permission is affected.

Metrics include health, availability, model resilience, recovery rate, service loss, backlog, resource totals/utilisation, model actions/recommendations/request decisions, immune-memory counts and observed versus censored recovery duration. A zero observed-completion count means duration null. Recovery duration averages exclude censored cases; always interpret duration alongside counts/observation fraction. Resource conservation is checked against model-provided actual booleans.

Report actual mean, sample-based two-sided approximate Student-t 95% intervals (table through 30 degrees of freedom, Cornish-Fisher approximation thereafter), linearly interpolated p50/p95, available sample count, and matched-seed differences relative to static strategy or centralised coordination (otherwise first selected). n=1 has no confidence interval; all-null values stay null. Intervals may exceed natural bounded outcome ranges, reflecting this simple statistical approximation. Matched seeds control random starting assumptions; do not imply identical draws along all different policy branches. No official threshold, calibrated probability or externally validated maturity score.

## Local research API

- generate_telemetry(seed,train_size,test_size): generated train/calibration feature vectors and labelled test samples, no host telemetry.
- anomaly_benchmark(seed=42,train_size=160,test_size=160): actual tested models and label-blind scores; summary, raw sample rows, seed, local library versions and limitations.
- run_experiment(config=None,runs=20,seed=42,strategies=None): recovery policy summaries, trial rows, paired differences, decision mode, exact derived seeds/config.
- compare_coordination(config=None,runs=15,seed=42,policies=None,strategy=None): same structure with coordination axis.
- export_csv(result): raw sample/trial CSV text with string-cell formula protection.
- report(anomaly_result=None,experiment=None,coordination=None): bilingual Markdown output from computed data. No invented values.
- interval(values): numerical helper returning mean, low/high interval, p50/p95 and n.

## Verification and limitations

Run python -B -m unittest discover -s tests -p test_research.py -v. Uses generated data and actual local estimators plus the fictional ecosystem engine. Tests check label-free feature inputs, deterministic scores, confusion counts, measured timing/allocations, CSV and reports, seed pairing, policy comparison, actual engine summaries and coordination. Engineering results do not establish that a method detects attacks, improves real resilience or is superior outside the simulated distribution. Any policy proposal still requires authorised human review and separate lawful validation.
