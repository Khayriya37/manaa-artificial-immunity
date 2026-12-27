# MANA'A | مناعة — Research benchmark report

> Independent fictional laboratory. No affiliation, official endorsement, operational protection or real recovery is claimed.

## Synthetic anomaly detection

Seed: 42
Normal training / normal calibration / held-out tests: 160 / 80 / 160
Feature set: ["error_rate", "latency_ms", "workload_ratio", "health_loss", "availability_loss"]
Local library versions: {"numpy": "1.26.3", "scikit_learn": "1.4.0"}

Median/MAD, Isolation Forest and novelty LOF were fitted/scored without test labels. Labels only evaluate predictions; detection threshold derives from separate normal calibration.

| Method | Measure | Unit | Observed value |
| --- | --- | --- | --- |
| Median/MAD robust score | Precision | fraction | 0.92754 |
| Median/MAD robust score | Recall | fraction | 1 |
| Median/MAD robust score | F1 score | fraction | 0.96241 |
| Median/MAD robust score | False alarm count | count | 5 |
| Median/MAD robust score | False alarm rate | fraction | 0.05208 |
| Median/MAD robust score | Predefined failure recall | fraction | 1 |
| Median/MAD robust score | Alternate failure recall | fraction | 1 |
| Median/MAD robust score | Observed mean detection delay | min | 0 |
| Median/MAD robust score | Detected episodes | count | 2 |
| Median/MAD robust score | Missed episodes | count | 0 |
| Median/MAD robust score | Estimator fit/score runtime | ms | 2.4777 |
| Median/MAD robust score | Peak traced Python allocations | bytes | 37,997 |
| Median/MAD robust score | Normal-only score threshold | score | 2.99671 |
| Median/MAD robust score | True positives | count | 64 |
| Median/MAD robust score | False positives | count | 5 |
| Median/MAD robust score | True negatives | count | 91 |
| Median/MAD robust score | False negatives | count | 0 |
| Isolation Forest | Precision | fraction | 0.9697 |
| Isolation Forest | Recall | fraction | 1 |
| Isolation Forest | F1 score | fraction | 0.98462 |
| Isolation Forest | False alarm count | count | 2 |
| Isolation Forest | False alarm rate | fraction | 0.02083 |
| Isolation Forest | Predefined failure recall | fraction | 1 |
| Isolation Forest | Alternate failure recall | fraction | 1 |
| Isolation Forest | Observed mean detection delay | min | 0 |
| Isolation Forest | Detected episodes | count | 2 |
| Isolation Forest | Missed episodes | count | 0 |
| Isolation Forest | Estimator fit/score runtime | ms | 970.8509 |
| Isolation Forest | Peak traced Python allocations | bytes | 399,293 |
| Isolation Forest | Normal-only score threshold | score | 0.54838 |
| Isolation Forest | True positives | count | 64 |
| Isolation Forest | False positives | count | 2 |
| Isolation Forest | True negatives | count | 94 |
| Isolation Forest | False negatives | count | 0 |
| Local Outlier Factor (novelty) | Precision | fraction | 0.92754 |
| Local Outlier Factor (novelty) | Recall | fraction | 1 |
| Local Outlier Factor (novelty) | F1 score | fraction | 0.96241 |
| Local Outlier Factor (novelty) | False alarm count | count | 5 |
| Local Outlier Factor (novelty) | False alarm rate | fraction | 0.05208 |
| Local Outlier Factor (novelty) | Predefined failure recall | fraction | 1 |
| Local Outlier Factor (novelty) | Alternate failure recall | fraction | 1 |
| Local Outlier Factor (novelty) | Observed mean detection delay | min | 0 |
| Local Outlier Factor (novelty) | Detected episodes | count | 2 |
| Local Outlier Factor (novelty) | Missed episodes | count | 0 |
| Local Outlier Factor (novelty) | Estimator fit/score runtime | ms | 10.1177 |
| Local Outlier Factor (novelty) | Peak traced Python allocations | bytes | 214,956 |
| Local Outlier Factor (novelty) | Normal-only score threshold | score | 1.3435 |
| Local Outlier Factor (novelty) | True positives | count | 64 |
| Local Outlier Factor (novelty) | False positives | count | 5 |
| Local Outlier Factor (novelty) | True negatives | count | 91 |
| Local Outlier Factor (novelty) | False negatives | count | 0 |

### Episode-level delay observations

| Method | Episode | Truth label | Start minute | First alert | Delay minutes |
| --- | --- | --- | --- | --- | --- |
| Median/MAD robust score | F1 | familiar_failure | 32 | 32 | 0 |
| Median/MAD robust score | U1 | unseen_failure | 96 | 96 | 0 |
| Isolation Forest | F1 | familiar_failure | 32 | 32 | 0 |
| Isolation Forest | U1 | unseen_failure | 96 | 96 | 0 |
| Local Outlier Factor (novelty) | F1 | familiar_failure | 32 | 32 | 0 |
| Local Outlier Factor (novelty) | U1 | unseen_failure | 96 | 96 | 0 |

### Anomaly research limits

- All baseline, calibration, test samples, failure labels and episodes are generated in memory. No host or real-system telemetry is collected.
- Estimators train on normal-only baseline. Normal-only calibration sets the 95th percentile threshold; test labels are never supplied to training or scoring. Both failure types are excluded from training; familiar means predefined and unseen means a distinct alternate synthetic signature.
- Detection delay is minutes from first labelled episode sample to first alert within that episode (one simulated minute per sample). Missed episodes are counted separately and excluded from the observed-delay mean.
- Precision/recall and false alarm rates are sample-level, not measured real-world performance. A lack of predicted positives makes precision unavailable, not zero.
- The single generated dataset is one controlled exercise, not evidence of generalisation. Repeat with other seeds and failure distributions.
- Runtime measures model fit, calibration/test scoring and threshold generation on the current process. Peak tracemalloc bytes are traced Python allocations, not total RSS/native memory. These two measurements legitimately vary across runs.
- No automated action or recovery is executed; anomaly scores are research indicators requiring human review.

## Recovery strategy comparison

Master seed: 42
Replications per policy: 12
Derived seeds: [2746317213, 478163327, 107420369, 3184935163, 1181241943, 1051802512, 958682846, 599310825, 3163119785, 440213415, 2906402157, 3181143731]
Configuration: {"agent_availability": 95, "apps": 6, "coordination": "hybrid", "dbs": 3, "interval_minutes": 5, "name": "Fictional adaptive immunity exercise", "require_approval": false, "resource_scale": 1.0, "scenario": "combined", "seed": 42, "severity": 3, "steps": 24, "strategy": "evolutionary", "uncertainty": 1.0}

Hypothetical automatic model decisions only, fresh initial memory per run. Two-sided approximate Student-t 95% mean intervals; unavailable values not zero.

| Policy | Metric | Unit | Mean | 95% interval | P50 | P95 | n |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Static rule | Mean health | % | 98.46317 | 97.73149 – 99.19484 | 98.938 | 99.01115 | 12 |
| Static rule | Mean availability | % | 99.49017 | 98.73317 – 100.24716 | 100 | 100 | 12 |
| Static rule | Model resilience | % | 98.52208 | 97.87232 – 99.17185 | 98.941 | 99.01025 | 12 |
| Static rule | Recovery completion | % | 100 | 100 – 100 | 100 | 100 | 12 |
| Static rule | Mean service loss | % | 5.29708 | 4.56769 – 6.02648 | 5.1235 | 7.04815 | 12 |
| Static rule | Remaining recovery work | units | 0 | 0 – 0 | 0 | 0 | 12 |
| Static rule | Mean observed recovery duration | min | 26.87008 | 24.09282 – 29.64735 | 27.143 | 32.9375 | 12 |
| Static rule | Observed completions | count | 7.08333 | 6.57951 – 7.58716 | 7 | 8.45 | 12 |
| Static rule | Censored recoveries | count | 0.08333 | -0.10008 – 0.26675 | 0 | 0.45 | 12 |
| Static rule | Observation fraction among affected | fraction | 0.98958 | 0.96666 – 1.01251 | 1 | 1 | 12 |
| Static rule | Resource units | units | 198.16667 | 184.73791 – 211.59543 | 202.5 | 223.6 | 12 |
| Static rule | Resource utilisation | % | 73.19833 | 70.65678 – 75.73989 | 73.4895 | 79.05345 | 12 |
| Static rule | Event count | count | 123.91667 | 114.63594 – 133.19739 | 124 | 147.9 | 12 |
| Static rule | Failure count | count | 12 | 12 – 12 | 12 | 12 | 12 |
| Static rule | Affected components | count | 7.16667 | 6.63623 – 7.69711 | 7 | 8.45 | 12 |
| Static rule | Recovered components | count | 6.75 | 6.0795 – 7.4205 | 7 | 8.45 | 12 |
| Static rule | Simulated actions | count | 24.16667 | 22.10633 – 26.227 | 24.5 | 28.9 | 12 |
| Static rule | Recommendations | count | 24.41667 | 22.39908 – 26.43425 | 24.5 | 29.45 | 12 |
| Static rule | Approved in model | count | 24.16667 | 22.10633 – 26.227 | 24.5 | 28.9 | 12 |
| Static rule | Rejected in model | count | 0.25 | -0.14494 – 0.64494 | 0 | 1.45 | 12 |
| Static rule | Pending in model | count | 0 | 0 – 0 | 0 | 0 | 12 |
| Static rule | Immune memory entries | count | 24 | 21.91899 – 26.08101 | 24 | 28.9 | 12 |
| Static rule | Novel failures | count | 1.91667 | 1.34462 – 2.48872 | 2 | 3 | 12 |
| Static rule | Familiar failures | count | 10.08333 | 9.51128 – 10.65538 | 10 | 11.45 | 12 |
| Single-agent | Mean health | % | 98.74275 | 98.52712 – 98.95838 | 98.932 | 99.0023 | 12 |
| Single-agent | Mean availability | % | 99.7855 | 99.56195 – 100.00905 | 100 | 100 | 12 |
| Single-agent | Model resilience | % | 98.68617 | 98.40976 – 98.96258 | 98.918 | 98.9884 | 12 |
| Single-agent | Recovery completion | % | 99.92092 | 99.74685 – 100.09498 | 100 | 100 | 12 |
| Single-agent | Mean service loss | % | 3.31067 | 2.71559 – 3.90575 | 2.989 | 4.69365 | 12 |
| Single-agent | Remaining recovery work | units | 0.58333 | -0.70058 – 1.86725 | 0 | 3.15 | 12 |
| Single-agent | Mean observed recovery duration | min | 25.65567 | 22.39909 – 28.91224 | 24.5835 | 33.8797 | 12 |
| Single-agent | Observed completions | count | 7.08333 | 6.51128 – 7.65538 | 7 | 8.45 | 12 |
| Single-agent | Censored recoveries | count | 0.08333 | -0.10008 – 0.26675 | 0 | 0.45 | 12 |
| Single-agent | Observation fraction among affected | fraction | 0.9881 | 0.96189 – 1.0143 | 1 | 1 | 12 |
| Single-agent | Resource units | units | 198.16667 | 184.73791 – 211.59543 | 202.5 | 223.6 | 12 |
| Single-agent | Resource utilisation | % | 73.36408 | 71.34607 – 75.3821 | 73.569 | 77.3673 | 12 |
| Single-agent | Event count | count | 108.58333 | 93.57584 – 123.59083 | 108 | 146.8 | 12 |
| Single-agent | Failure count | count | 12 | 12 – 12 | 12 | 12 | 12 |
| Single-agent | Affected components | count | 7.16667 | 6.63623 – 7.69711 | 7 | 8.45 | 12 |
| Single-agent | Recovered components | count | 6.66667 | 6.04099 – 7.29234 | 6.5 | 8 | 12 |
| Single-agent | Simulated actions | count | 20 | 16.46758 – 23.53242 | 20 | 28.35 | 12 |
| Single-agent | Recommendations | count | 20.83333 | 17.17001 – 24.49666 | 20.5 | 29.45 | 12 |
| Single-agent | Approved in model | count | 20 | 16.46758 – 23.53242 | 20 | 28.35 | 12 |
| Single-agent | Rejected in model | count | 0.83333 | 0.17899 – 1.48768 | 0.5 | 2.45 | 12 |
| Single-agent | Pending in model | count | 0 | 0 – 0 | 0 | 0 | 12 |
| Single-agent | Immune memory entries | count | 20 | 16.46758 – 23.53242 | 20 | 28.35 | 12 |
| Single-agent | Novel failures | count | 1.91667 | 1.34462 – 2.48872 | 2 | 3 | 12 |
| Single-agent | Familiar failures | count | 10.08333 | 9.51128 – 10.65538 | 10 | 11.45 | 12 |
| Cooperative | Mean health | % | 98.90733 | 98.81512 – 98.99954 | 98.9375 | 99.0134 | 12 |
| Cooperative | Mean availability | % | 99.95592 | 99.85889 – 100.05294 | 100 | 100 | 12 |
| Cooperative | Model resilience | % | 98.87967 | 98.76187 – 98.99746 | 98.917 | 99.00645 | 12 |
| Cooperative | Recovery completion | % | 100 | 100 – 100 | 100 | 100 | 12 |
| Cooperative | Mean service loss | % | 2.05425 | 1.64519 – 2.46331 | 2.1455 | 2.99135 | 12 |
| Cooperative | Remaining recovery work | units | 0 | 0 – 0 | 0 | 0 | 12 |
| Cooperative | Mean observed recovery duration | min | 21.59708 | 19.51275 – 23.68141 | 22.3215 | 24.9375 | 12 |
| Cooperative | Observed completions | count | 7.16667 | 6.63623 – 7.69711 | 7 | 8.45 | 12 |
| Cooperative | Censored recoveries | count | 0 | 0 – 0 | 0 | 0 | 12 |
| Cooperative | Observation fraction among affected | fraction | 1 | 1 – 1 | 1 | 1 | 12 |
| Cooperative | Resource units | units | 198.16667 | 184.73791 – 211.59543 | 202.5 | 223.6 | 12 |
| Cooperative | Resource utilisation | % | 72.77233 | 70.73099 – 74.81368 | 73.348 | 76.55545 | 12 |
| Cooperative | Event count | count | 64.16667 | 57.02005 – 71.31329 | 62.5 | 80.6 | 12 |
| Cooperative | Failure count | count | 12 | 12 – 12 | 12 | 12 | 12 |
| Cooperative | Affected components | count | 7.16667 | 6.63623 – 7.69711 | 7 | 8.45 | 12 |
| Cooperative | Recovered components | count | 6.91667 | 6.34462 – 7.48872 | 7 | 8.45 | 12 |
| Cooperative | Simulated actions | count | 9.16667 | 7.66228 – 10.67105 | 9 | 12.45 | 12 |
| Cooperative | Recommendations | count | 9.41667 | 7.71483 – 11.1185 | 9 | 13 | 12 |
| Cooperative | Approved in model | count | 9.16667 | 7.66228 – 10.67105 | 9 | 12.45 | 12 |
| Cooperative | Rejected in model | count | 0.25 | -0.14494 – 0.64494 | 0 | 1.45 | 12 |
| Cooperative | Pending in model | count | 0 | 0 – 0 | 0 | 0 | 12 |
| Cooperative | Immune memory entries | count | 9.16667 | 7.66228 – 10.67105 | 9 | 12.45 | 12 |
| Cooperative | Novel failures | count | 1.91667 | 1.34462 – 2.48872 | 2 | 3 | 12 |
| Cooperative | Familiar failures | count | 10.08333 | 9.51128 – 10.65538 | 10 | 11.45 | 12 |
| Evolutionary predefined policy | Mean health | % | 98.70742 | 98.45483 – 98.96001 | 98.924 | 99.0085 | 12 |
| Evolutionary predefined policy | Mean availability | % | 99.74642 | 99.49119 – 100.00164 | 100 | 100 | 12 |
| Evolutionary predefined policy | Model resilience | % | 98.63975 | 98.33455 – 98.94495 | 98.906 | 98.99825 | 12 |
| Evolutionary predefined policy | Recovery completion | % | 100 | 100 – 100 | 100 | 100 | 12 |
| Evolutionary predefined policy | Mean service loss | % | 1.8565 | 1.3843 – 2.3287 | 1.937 | 2.8328 | 12 |
| Evolutionary predefined policy | Remaining recovery work | units | 0 | 0 – 0 | 0 | 0 | 12 |
| Evolutionary predefined policy | Mean observed recovery duration | min | 21.63858 | 19.41361 – 23.86356 | 22.361 | 25.28125 | 12 |
| Evolutionary predefined policy | Observed completions | count | 7.16667 | 6.63623 – 7.69711 | 7 | 8.45 | 12 |
| Evolutionary predefined policy | Censored recoveries | count | 0 | 0 – 0 | 0 | 0 | 12 |
| Evolutionary predefined policy | Observation fraction among affected | fraction | 1 | 1 – 1 | 1 | 1 | 12 |
| Evolutionary predefined policy | Resource units | units | 198.16667 | 184.73791 – 211.59543 | 202.5 | 223.6 | 12 |
| Evolutionary predefined policy | Resource utilisation | % | 73.14075 | 71.06526 – 75.21624 | 73.6815 | 77.5343 | 12 |
| Evolutionary predefined policy | Event count | count | 63.83333 | 55.13066 – 72.53601 | 62 | 86.4 | 12 |
| Evolutionary predefined policy | Failure count | count | 12 | 12 – 12 | 12 | 12 | 12 |
| Evolutionary predefined policy | Affected components | count | 7.16667 | 6.63623 – 7.69711 | 7 | 8.45 | 12 |
| Evolutionary predefined policy | Recovered components | count | 6.66667 | 6.10269 – 7.23064 | 7 | 8 | 12 |
| Evolutionary predefined policy | Simulated actions | count | 9 | 7.02764 – 10.97236 | 9 | 13.35 | 12 |
| Evolutionary predefined policy | Recommendations | count | 9.41667 | 7.39908 – 11.43425 | 9 | 14.45 | 12 |
| Evolutionary predefined policy | Approved in model | count | 9 | 7.02764 – 10.97236 | 9 | 13.35 | 12 |
| Evolutionary predefined policy | Rejected in model | count | 0.41667 | -0.00812 – 0.84145 | 0 | 1.45 | 12 |
| Evolutionary predefined policy | Pending in model | count | 0 | 0 – 0 | 0 | 0 | 12 |
| Evolutionary predefined policy | Immune memory entries | count | 9 | 7.02764 – 10.97236 | 9 | 13.35 | 12 |
| Evolutionary predefined policy | Novel failures | count | 1.91667 | 1.34462 – 2.48872 | 2 | 3 | 12 |
| Evolutionary predefined policy | Familiar failures | count | 10.08333 | 9.51128 – 10.65538 | 10 | 11.45 | 12 |

### Paired differences

Reference: Static rule.
Each difference is policy minus reference on the same seed; positive is not necessarily better.

| Policy | Metric | Mean difference | 95% interval | n |
| --- | --- | --- | --- | --- |
| Single-agent | Mean availability | 0.29533 | -0.51482 – 1.10549 | 12 |
| Single-agent | Mean health | 0.27958 | -0.48645 – 1.04562 | 12 |
| Single-agent | Recovery completion | -0.07908 | -0.25315 – 0.09498 | 12 |
| Single-agent | Mean observed recovery duration | -1.21442 | -2.51402 – 0.08519 | 12 |
| Single-agent | Observed completions | 0 | -0.27092 – 0.27092 | 12 |
| Single-agent | Censored recoveries | 0 | -0.27092 – 0.27092 | 12 |
| Single-agent | Observation fraction among affected | -0.00149 | -0.03784 – 0.03486 | 12 |
| Single-agent | Remaining recovery work | 0.58333 | -0.70058 – 1.86725 | 12 |
| Single-agent | Resource utilisation | 0.16575 | -1.41115 – 1.74265 | 12 |
| Single-agent | Simulated actions | -4.16667 | -6.67668 – -1.65665 | 12 |
| Cooperative | Mean availability | 0.46575 | -0.3103 – 1.2418 | 12 |
| Cooperative | Mean health | 0.44417 | -0.2972 – 1.18553 | 12 |
| Cooperative | Recovery completion | 0 | 0 – 0 | 12 |
| Cooperative | Mean observed recovery duration | -5.273 | -7.09205 – -3.45395 | 12 |
| Cooperative | Observed completions | 0.08333 | -0.10008 – 0.26675 | 12 |
| Cooperative | Censored recoveries | -0.08333 | -0.26675 – 0.10008 | 12 |
| Cooperative | Observation fraction among affected | 0.01042 | -0.01251 – 0.03334 | 12 |
| Cooperative | Remaining recovery work | 0 | 0 – 0 | 12 |
| Cooperative | Resource utilisation | -0.426 | -1.70795 – 0.85595 | 12 |
| Cooperative | Simulated actions | -15 | -16.85736 – -13.14264 | 12 |
| Evolutionary predefined policy | Mean availability | 0.25625 | -0.61096 – 1.12346 | 12 |
| Evolutionary predefined policy | Mean health | 0.24425 | -0.58904 – 1.07754 | 12 |
| Evolutionary predefined policy | Recovery completion | 0 | 0 – 0 | 12 |
| Evolutionary predefined policy | Mean observed recovery duration | -5.2315 | -7.37564 – -3.08736 | 12 |
| Evolutionary predefined policy | Observed completions | 0.08333 | -0.10008 – 0.26675 | 12 |
| Evolutionary predefined policy | Censored recoveries | -0.08333 | -0.26675 – 0.10008 | 12 |
| Evolutionary predefined policy | Observation fraction among affected | 0.01042 | -0.01251 – 0.03334 | 12 |
| Evolutionary predefined policy | Remaining recovery work | 0 | 0 – 0 | 12 |
| Evolutionary predefined policy | Resource utilisation | -0.05758 | -1.74058 – 1.62541 | 12 |
| Evolutionary predefined policy | Simulated actions | -15.16667 | -17.24473 – -13.0886 | 12 |

### Resource checks

| Policy | Passed | Failed | Unknown |
| --- | --- | --- | --- |
| Static rule | 12 | 0 | 0 |
| Single-agent | 12 | 0 | 0 |
| Cooperative | 12 | 0 | 0 |
| Evolutionary predefined policy | 12 | 0 | 0 |

### Recovery research limits

- Fictional ecosystem and simulated decisions only. Benchmark disables the human pause to permit complete repeatable runs; no actual action, real system or permission is affected.
- All selected policies use the same derived seed set and a fresh model memory. Policy pathways may differ; paired seed controls do not imply identical internal draws.
- Evolutionary strategy compares predefined model policies only; it is neither biological evolution, retraining a host protection model nor autonomous production optimisation.
- Student-t 95% intervals describe simulated means under selected assumptions, not real-world uncertainty. Intervals can extend beyond natural metric bounds.
- Observed recovery duration excludes censored recoveries. Zero observations gives null, not zero. Interpret duration against observation and censoring counts.
- Health, resilience, allocations and resource utilisation are model-specific proxies, not validated national or production metrics. No real superiority or causal effect is claimed.
- Any real proposed policy would require authorised human review and separate validation.

## Coordination policy comparison

Master seed: 42
Replications per policy: 8
Derived seeds: [2746317213, 478163327, 107420369, 3184935163, 1181241943, 1051802512, 958682846, 599310825]
Configuration: {"agent_availability": 95, "apps": 6, "coordination": "hybrid", "dbs": 3, "interval_minutes": 5, "name": "Fictional adaptive immunity exercise", "require_approval": false, "resource_scale": 1.0, "scenario": "combined", "seed": 42, "severity": 3, "steps": 24, "strategy": "cooperative", "uncertainty": 1.0}

Hypothetical automatic model decisions only, fresh initial memory per run. Two-sided approximate Student-t 95% mean intervals; unavailable values not zero.

| Policy | Metric | Unit | Mean | 95% interval | P50 | P95 | n |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Centralised | Mean health | % | 98.33987 | 97.37113 – 99.30862 | 98.9235 | 98.99645 | 8 |
| Centralised | Mean availability | % | 99.33163 | 98.26723 – 100.39602 | 100 | 100 | 8 |
| Centralised | Model resilience | % | 98.18337 | 96.99379 – 99.37296 | 98.9105 | 98.9881 | 8 |
| Centralised | Recovery completion | % | 100 | 100 – 100 | 100 | 100 | 8 |
| Centralised | Mean service loss | % | 2.65025 | 1.70943 – 3.59107 | 2.552 | 4.16465 | 8 |
| Centralised | Remaining recovery work | units | 0 | 0 – 0 | 0 | 0 | 8 |
| Centralised | Mean observed recovery duration | min | 23.6135 | 20.39898 – 26.82802 | 24.365 | 27.29455 | 8 |
| Centralised | Observed completions | count | 7.375 | 6.60898 – 8.14102 | 7 | 8.65 | 8 |
| Centralised | Censored recoveries | count | 0 | 0 – 0 | 0 | 0 | 8 |
| Centralised | Observation fraction among affected | fraction | 1 | 1 – 1 | 1 | 1 | 8 |
| Centralised | Resource units | units | 201.75 | 187.54769 – 215.95231 | 206 | 219.65 | 8 |
| Centralised | Resource utilisation | % | 72.9025 | 70.5714 – 75.2336 | 73.3165 | 76.03475 | 8 |
| Centralised | Event count | count | 61.125 | 48.59913 – 73.65087 | 60 | 79.85 | 8 |
| Centralised | Failure count | count | 12 | 12 – 12 | 12 | 12 | 8 |
| Centralised | Affected components | count | 7.375 | 6.60898 – 8.14102 | 7 | 8.65 | 8 |
| Centralised | Recovered components | count | 6.875 | 6.33913 – 7.41087 | 7 | 7.65 | 8 |
| Centralised | Simulated actions | count | 8 | 5.55199 – 10.44801 | 8.5 | 11.3 | 8 |
| Centralised | Recommendations | count | 9 | 5.74621 – 12.25379 | 9 | 13 | 8 |
| Centralised | Approved in model | count | 8 | 5.55199 – 10.44801 | 8.5 | 11.3 | 8 |
| Centralised | Rejected in model | count | 0.75 | 0.00883 – 1.49117 | 0.5 | 2 | 8 |
| Centralised | Pending in model | count | 0.25 | -0.13706 – 0.63706 | 0 | 1 | 8 |
| Centralised | Immune memory entries | count | 8 | 5.55199 – 10.44801 | 8.5 | 11.3 | 8 |
| Centralised | Novel failures | count | 1.875 | 1.04635 – 2.70365 | 2 | 3 | 8 |
| Centralised | Familiar failures | count | 10.125 | 9.29635 – 10.95365 | 10 | 11.65 | 8 |
| Decentralised | Mean health | % | 98.86487 | 98.71857 – 99.01118 | 98.9185 | 98.9968 | 8 |
| Decentralised | Mean availability | % | 99.91675 | 99.76091 – 100.07259 | 100 | 100 | 8 |
| Decentralised | Model resilience | % | 98.82887 | 98.64191 – 99.01584 | 98.8965 | 98.98985 | 8 |
| Decentralised | Recovery completion | % | 100 | 100 – 100 | 100 | 100 | 8 |
| Decentralised | Mean service loss | % | 2.02663 | 1.37592 – 2.67733 | 2.032 | 3.15995 | 8 |
| Decentralised | Remaining recovery work | units | 0 | 0 – 0 | 0 | 0 | 8 |
| Decentralised | Mean observed recovery duration | min | 22.51475 | 19.38352 – 25.64598 | 23.452 | 25.1875 | 8 |
| Decentralised | Observed completions | count | 7.375 | 6.60898 – 8.14102 | 7 | 8.65 | 8 |
| Decentralised | Censored recoveries | count | 0 | 0 – 0 | 0 | 0 | 8 |
| Decentralised | Observation fraction among affected | fraction | 1 | 1 – 1 | 1 | 1 | 8 |
| Decentralised | Resource units | units | 201.75 | 187.54769 – 215.95231 | 206 | 219.65 | 8 |
| Decentralised | Resource utilisation | % | 73.3985 | 70.77433 – 76.02267 | 73.816 | 76.69165 | 8 |
| Decentralised | Event count | count | 66.625 | 55.65952 – 77.59048 | 65 | 82.2 | 8 |
| Decentralised | Failure count | count | 12 | 12 – 12 | 12 | 12 | 8 |
| Decentralised | Affected components | count | 7.375 | 6.60898 – 8.14102 | 7 | 8.65 | 8 |
| Decentralised | Recovered components | count | 7 | 6.00061 – 7.99939 | 7 | 8.65 | 8 |
| Decentralised | Simulated actions | count | 9.625 | 7.26264 – 11.98736 | 10 | 12.65 | 8 |
| Decentralised | Recommendations | count | 10 | 7.35585 – 12.64415 | 10 | 13 | 8 |
| Decentralised | Approved in model | count | 9.625 | 7.26264 – 11.98736 | 10 | 12.65 | 8 |
| Decentralised | Rejected in model | count | 0.375 | -0.24712 – 0.99712 | 0 | 1.65 | 8 |
| Decentralised | Pending in model | count | 0 | 0 – 0 | 0 | 0 | 8 |
| Decentralised | Immune memory entries | count | 9.625 | 7.26264 – 11.98736 | 10 | 12.65 | 8 |
| Decentralised | Novel failures | count | 1.875 | 1.04635 – 2.70365 | 2 | 3 | 8 |
| Decentralised | Familiar failures | count | 10.125 | 9.29635 – 10.95365 | 10 | 11.65 | 8 |
| Hybrid | Mean health | % | 98.88175 | 98.737 – 99.0265 | 98.928 | 98.9968 | 8 |
| Hybrid | Mean availability | % | 99.93388 | 99.77749 – 100.09026 | 100 | 100 | 8 |
| Hybrid | Model resilience | % | 98.84888 | 98.6625 – 99.03525 | 98.907 | 98.98985 | 8 |
| Hybrid | Recovery completion | % | 100 | 100 – 100 | 100 | 100 | 8 |
| Hybrid | Mean service loss | % | 2.05238 | 1.40176 – 2.70299 | 2.1015 | 3.15995 | 8 |
| Hybrid | Remaining recovery work | units | 0 | 0 – 0 | 0 | 0 | 8 |
| Hybrid | Mean observed recovery duration | min | 22.24687 | 19.07521 – 25.41854 | 23.452 | 25.1875 | 8 |
| Hybrid | Observed completions | count | 7.375 | 6.60898 – 8.14102 | 7 | 8.65 | 8 |
| Hybrid | Censored recoveries | count | 0 | 0 – 0 | 0 | 0 | 8 |
| Hybrid | Observation fraction among affected | fraction | 1 | 1 – 1 | 1 | 1 | 8 |
| Hybrid | Resource units | units | 201.75 | 187.54769 – 215.95231 | 206 | 219.65 | 8 |
| Hybrid | Resource utilisation | % | 73.26525 | 70.71821 – 75.81229 | 73.816 | 76.69165 | 8 |
| Hybrid | Event count | count | 66.125 | 54.92966 – 77.32034 | 65 | 82.2 | 8 |
| Hybrid | Failure count | count | 12 | 12 – 12 | 12 | 12 | 8 |
| Hybrid | Affected components | count | 7.375 | 6.60898 – 8.14102 | 7 | 8.65 | 8 |
| Hybrid | Recovered components | count | 7.125 | 6.29635 – 7.95365 | 7 | 8.65 | 8 |
| Hybrid | Simulated actions | count | 9.5 | 7.09314 – 11.90686 | 10 | 12.65 | 8 |
| Hybrid | Recommendations | count | 9.875 | 7.1771 – 12.5729 | 10 | 13 | 8 |
| Hybrid | Approved in model | count | 9.5 | 7.09314 – 11.90686 | 10 | 12.65 | 8 |
| Hybrid | Rejected in model | count | 0.375 | -0.24712 – 0.99712 | 0 | 1.65 | 8 |
| Hybrid | Pending in model | count | 0 | 0 – 0 | 0 | 0 | 8 |
| Hybrid | Immune memory entries | count | 9.5 | 7.09314 – 11.90686 | 10 | 12.65 | 8 |
| Hybrid | Novel failures | count | 1.875 | 1.04635 – 2.70365 | 2 | 3 | 8 |
| Hybrid | Familiar failures | count | 10.125 | 9.29635 – 10.95365 | 10 | 11.65 | 8 |

### Paired differences

Reference: Centralised.
Each difference is policy minus reference on the same seed; positive is not necessarily better.

| Policy | Metric | Mean difference | 95% interval | n |
| --- | --- | --- | --- | --- |
| Decentralised | Mean availability | 0.58512 | -0.42608 – 1.59633 | 8 |
| Decentralised | Mean health | 0.525 | -0.39444 – 1.44444 | 8 |
| Decentralised | Recovery completion | 0 | 0 – 0 | 8 |
| Decentralised | Mean observed recovery duration | -1.09875 | -2.00223 – -0.19527 | 8 |
| Decentralised | Observed completions | 0 | 0 – 0 | 8 |
| Decentralised | Censored recoveries | 0 | 0 – 0 | 8 |
| Decentralised | Observation fraction among affected | 0 | 0 – 0 | 8 |
| Decentralised | Remaining recovery work | 0 | 0 – 0 | 8 |
| Decentralised | Resource utilisation | 0.496 | -0.0462 – 1.0382 | 8 |
| Decentralised | Simulated actions | 1.625 | 0.53593 – 2.71407 | 8 |
| Hybrid | Mean availability | 0.60225 | -0.39995 – 1.60445 | 8 |
| Hybrid | Mean health | 0.54188 | -0.36865 – 1.4524 | 8 |
| Hybrid | Recovery completion | 0 | 0 – 0 | 8 |
| Hybrid | Mean observed recovery duration | -1.36663 | -2.39275 – -0.3405 | 8 |
| Hybrid | Observed completions | 0 | 0 – 0 | 8 |
| Hybrid | Censored recoveries | 0 | 0 – 0 | 8 |
| Hybrid | Observation fraction among affected | 0 | 0 – 0 | 8 |
| Hybrid | Remaining recovery work | 0 | 0 – 0 | 8 |
| Hybrid | Resource utilisation | 0.36275 | -0.09078 – 0.81628 | 8 |
| Hybrid | Simulated actions | 1.5 | 0.60611 – 2.39389 | 8 |

### Resource checks

| Policy | Passed | Failed | Unknown |
| --- | --- | --- | --- |
| Centralised | 8 | 0 | 0 |
| Decentralised | 8 | 0 | 0 |
| Hybrid | 8 | 0 | 0 |

### Recovery research limits

- Fictional ecosystem and simulated decisions only. Benchmark disables the human pause to permit complete repeatable runs; no actual action, real system or permission is affected.
- All selected policies use the same derived seed set and a fresh model memory. Policy pathways may differ; paired seed controls do not imply identical internal draws.
- Evolutionary strategy compares predefined model policies only; it is neither biological evolution, retraining a host protection model nor autonomous production optimisation.
- Student-t 95% intervals describe simulated means under selected assumptions, not real-world uncertainty. Intervals can extend beyond natural metric bounds.
- Observed recovery duration excludes censored recoveries. Zero observations gives null, not zero. Interpret duration against observation and censoring counts.
- Health, resilience, allocations and resource utilisation are model-specific proxies, not validated national or production metrics. No real superiority or causal effect is claimed.
- Any real proposed policy would require authorised human review and separate validation.

## Interpretation and reproducibility

Compare the actual trade-offs in this experiment; no universally superior method or real-world protection is claimed. Retain raw CSV, seeds and configuration. Repeat with varied failure signatures and assumptions before any authorised human review.
