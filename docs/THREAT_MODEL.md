# Threat model and non-operational safety boundary

MANA'A is an artificial immune **analogy**, not security software acting against a computer. The threat-model objective is preserving simulation integrity, research reproducibility and the user's local privacy. It does not claim to detect actual malware, repair actual failures or enforce institutional policy.

## Assets and trust boundaries

- Synthetic component IDs, dependency edges, health readings, incident labels, simulated resource counters and agent availability.
- Simulation state, seed/configuration, immutable-in-context telemetry before a decision; recovery proposal history, memory observations, outcomes and experiment exports.
- The local Python process and browser UI; the human researcher controls simulated actions.
- Host operating system, applications, files, wireless interfaces, networks and institutional systems are **outside** the model. No real credentials, IPs, logs, patient/passport details, production identifiers or government information are permitted.

## Design controls and residual risks

| Threat | Required design boundary | Residual limitation |
|---|---|---|
| Simulated recommendation inadvertently becomes a host action | Only a closed, typed set of in-memory recovery transitions. No arbitrary command text, subprocess execution, shell evaluation, filesystem targets, network addresses or actual service APIs in recovery. | An altered source tree or compromised local process can violate the boundary; this prototype is not an OS sandbox. |
| Unsafe or malformed parameter | Validate scenario, seed, bounded steps/action parameters and valid fictional component IDs; reject unknown action IDs. Apply only defined transitions within simulation. | Review input handling and test invariants; negative tests are not proof of exhaustive validation. |
| Resource starvation | Bound experiment runs, population/generations, finite horizon, action scope and data exports. | CPU load still occurs; no dedicated GPU required, no hard real-time guarantees. |
| Unsupported or ambiguous recovery advice | Show supporting observations, confidence/uncertainty, alternatives, actual model outcome; human approval or explicit automatic *simulation* research mode. | Model scores are heuristic, not calibrated real incident probabilities. |
| Detector learns evaluation labels or future events | Keep normal training/calibration and evaluation independent; labels available only to evaluator. Never let anomaly ground truth directly dictate a detector score. | Leakage, class balance and synthetic assumptions require review. |
| Memory poisoning/contamination | Store observed model cases and outcomes; mark uncertainty. Freeze/reset memory for independent experiments and compare sham/no-memory controls if testing memory's contribution. | Similarity can be misleading; memory is not a trusted incident repository. |
| Local data exposure or manipulation | Loopback operation, no external inference, CDN, remote telemetry or real infrastructure integration. Keep generated exports on authorized local paths. | Local files/process/browser can be edited or accessed by an authorized OS user; no cryptographic audit/non-repudiation or production access control claim. |
| Misleading visual status | Node states and animation derive from actual simulator values, not a prerecorded synthetic narrative; compare exports to state. | A visualisation abstracts and can omit dependencies; it is not a real network map. |
| Research result overgeneralization | Show seed, scenario, policy, uncertainty, sample size, capped horizon and metric definitions on results. | No population representativeness, clinical analogy validation, or governmental readiness evidence. |

## Verification checklist

1. Inspect recovery API/action whitelist: no dynamic execution or host resource targets; unknown IDs are rejected.
2. Test every allowlisted action only alters virtual state; enforce finite bounds and resources within stated units.
3. Exercise acceptance/rejection/modification in human supervision and verify rejected actions do not execute.
4. Run paired fixed-seed experiments twice, with identical settings and isolated memory. Compare deterministic outputs other than wall-clock runtime.
5. Test zero failures/zero detections, censored recovery, unavailable agents, low resource/hard horizon and unseen synthetic failure categories. Undefined metrics should be labelled rather than invented.
6. Review local endpoint exposure and dependency usage, offline runtime and export boundaries before sharing the source; no personal data in fixtures.

Simulation controls are not a substitute for organizational IT/network security. An institutional trial would require written approval, formal application risk review and data governance; it is outside this project's scope.
