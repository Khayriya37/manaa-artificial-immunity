# MANA'A fictional adaptive immunity model — engine 1.0

## Scope and non-operation

MANA'A models a synthetic software ecosystem, not a real cyber immune system.
Every virtual application, database, support unit, dependency, telemetry
observation, failure event, recommendation and recovery is invented. No real
hosts, credentials, operational data, network, commands, file restoration,
exploit or autonomous external action exists. Neither the numeric simulation
nor its multi-role functions is a local language model or actual independent
agent. Human decisions affect only virtual state. The separate research module
evaluates numerical anomaly detectors; it must not be represented as the
operational controller or as evidence of real-world security performance.

## Synthetic ecosystem, telemetry and time

Seeded Random streams derived using SHA-256 semantic keys generate 2–12
fictional application units and 1–6 fictional database units. Each application
has exactly one seeded abstract database dependency. These random relations
are not actual service architecture or infrastructure topology. Baseline
support units are integers from 12–30, scaled by resource_scale (.25–3).
Protected reserve is rounded 35% of the initial scaled support units, at least
one. Baseline capacity = 4 × unscaled support units; current nominal capacity =
4 × current support units. Baseline workload is rounded 60–84% of unscaled
capacity, preserving matched demand when resource availability changes.
Priorities are fictional 2–5 initially and editable 1–5.

The model advances through 1–120 discrete intervals (24 by default, five
simulated minutes each). A seed-derived failure schedule is independent of
coordination/recovery policy, with 2–15 nominal waves spread through about
72% of the horizon, to leave a recovery tail. Short horizons may have fewer
unique wave ticks. Waves impact about 18% of units, or 34% in combined mode
(minimum one, bounded by unit count). Uncertainty 0–2 (default 1) scales
bounded ±30% synthetic failure variation and ±8% workload variation.
Resource scale changes available support but not the exogenous event schedule.

Familiar generic benign failure categories:
- service_degradation: additional fictional recovery workload
- resource_pressure: temporary support accessibility constraint
- workload_spike: temporary workload surge
- dependency_delay: a fictional dependency temporarily unavailable
- backup_unavailable: fictional database backup quality temporarily reduced
- agent_unavailability: a simulated support role unavailable temporarily
- unseen_combination: a generic unseen combination of benign symptoms
  (resource access, workload and dependency constraints). "Unseen" is a
  model category, not a new cyberattack or proof of anomaly detection.

Scenario IDs are mixed, familiar, unseen, combined and individual category
IDs above. Events add abstract recovery work; no technical exploit or real
service manipulation. Work added = rounded baseline capacity ×
(.23+.19×severity) × category factor × bounded variation, minimum one;
severity 1–5. Factors: service 1.0, resource .9, workload .8,
dependency .75, backup .75, agent .55, unseen 1.35. Resource accessibility,
backup quality and dependency/role availability constraints are temporary
fictional state values. Resource access increases 10 percentage points/step,
backup quality 12 points/step; surge decays by one third rounded up.

Each telemetry row records simulated tick/time, component ID/type,
health, availability, error rate (percent), latency (milliseconds),
workload, capacity, support units/access, resource utilisation (percent),
backlog, queue pressure (percent), dependency health and priority.
Telemetry contains no hidden failure-category or truth labels; exogenous
failure schedule is separately recorded. These invented values are
illustrative outcomes, not observed operational statistics.

## Actual model and health formulas

Database metrics are derived first. Dependency health D for an application is
the mean upstream availability (degraded dependency capped at 45), or 100
if no upstream link. Effective capacity E is:

    E = current_support_units × 4 × resource_access/100
        × (.40+.60×D/100) × restart_factor

restart_factor=.55 while virtual restart/restore is in progress; otherwise 1.
Admitted workload A = original workload × temporary throttle/100. Recovery
throughput R = min(E, (max(0,E−A)×.65+E×.12)×(.85+.05×priority)),
nonnegative. Actual local processing clears min(backlog,floor(R)) work.
Delivered service = min(A,max(0,E−min(backlog,R)×.25)); admitted workload
reduction cannot artificially count deferred demand as served.
Let backlog ratio B = backlog / (2.2 × baseline capacity). Availability =

    clamp(100 × delivered_service / original_workload × (1−min(.50,B×.40)))

Error rate = clamp(.5+.45×(100−availability)+min(10,8×B)).
Latency = 30 + min(2000, 80×A/max(1,E)+180×B+2×(100−D)).
Health = clamp(.72×availability + .18×(100−min(100,2×error_rate))
              + .10×(100−min(100,max(0,latency−30)×.15))).
These formulas are declared assumptions, not fit, observed SLAs,
calibrated probabilities or validated cyber-security indicators.

## Finite recovery actions and actual simulated effects

The engine accepts exactly five predefined action identifiers:
- redistribute_resource: move 1–12 integer virtual units from a distinct donor,
  whose safe surplus is inventory minus max(protected reserve,
  ceil(baseline workload/4×.8)); recipient inventory increases equally.
- restart_service: clear up to rounded 28% baseline capacity of fictional
  recovery work, with two-interval restart modifier (no actual restart).
- restore_backup: fictional database only, backup quality ≥65, no virtual
  restart in progress; clear up to rounded .48×baseline capacity×quality/100
  work, with same two-interval recovery modifier. No file is read/restored.
- adjust_workload: admit 5–50% less fictional demand temporarily (three
  intervals); deferred demand still counts as unserved.
- reprioritize: set hypothetical recovery priority 1–5, affecting the
  throughput multiplier. Changes no actual permissions, host or service.

Work cleared through a simulated restart/restore is tracked as modelled work
recovered; all processing respects backlog and cannot create negative work.
Each step/decision verifies durable support conservation and generated work =
cleared work + backlog. No other action identifiers, commands, generated code,
external access or real remediation are permitted.

## Restricted roles, availability and coordination

Six deterministic advisory roles: sentinel, diagnostic, recovery, memory,
coordinator, supervisor. Each has configured availability probability 0–100
and a deterministic per-tick seeded availability draw. Generic agent
unavailability can temporarily constrain one role. They observe only the
fictional state, provide bounded structured outputs and have no network,
actual authority or operational system access. Availability parameters may
be explicitly edited for the simulation.

Sentinel is required for recommendations. Non-static strategies require
diagnostic and recovery roles. Centralised policy additionally requires
coordinator and introduces a one-step base decision delay (cap three
recommendations/approvals per step). Decentralised policy can operate without
coordinator, with immediate hypothetical decision and cap six. Hybrid uses
coordinator where available, local fallback with one-step delay otherwise,
cap five. Memory role unavailable means no matching is used; outcomes are
still recorded by the exercise engine. Supervisor role does not grant real
authority. Human-review flag controls when the hypothetical state transition
can be performed: run pauses when a request is pending if approval is required;
step is an explicit advance even while waiting. Approval, reject and modify
are recorded as exercise user decisions. Modified actions remain restricted
to the same finite enum. Automatic mode is a declared research policy, not
an automated operational decision.

## Strategy comparison and evolutionary candidate selection

- Static: fixed virtual restart rule when eligible backlog exists; no
  historical memory preference, no multi-candidate search.
- Single: one deterministic symptom heuristic (resource/workload pressure,
  backup eligibility or ordinary backlog) chooses an eligible action.
- Cooperative: evaluate eligible bounded candidates with actual model
  two-step projection and optionally a small positive historical-similarity
  tie preference. If best candidate projects worse than no-additional-action
  baseline (tolerance .05 objective points), do not propose one.
- Evolutionary: same model forecast, score up to 24 unique predefined action
  parameter candidates. Starting candidates are finite donor/amount,
  restart/backup, workload and priority options. Two fixed generations
  retain the three highest scores and mutate only valid resource amount,
  workload percentage or priority. Invalid candidates are discarded. It
  evolves numeric candidate parameters, not code, exploits, ML parameters,
  real recovery commands or infrastructure. The model state is cloned;
  candidate evaluation does not mutate the real exercise.

Forecast holds future exogenous disruptions out, current fictional
dependencies fixed, and runs the same numeric transitions and local
processing rules over two steps, with baseline+decaying surge workload
after first step. Objective = .40 × projected mean virtual availability
+ .40 × target health + .20 × bounded percentage target backlog cleared,
minus small declared action cost (.08 per resource unit; .25 restart;
.35 backup; .025 per workload adjustment percentage; .10 priority).
A prior successful simulated memory match ≥70% can add up to .6 objective
tie-break points only when raw model forecast is no worse than baseline.
These are illustrative objectives, not observed effectiveness. Recommendations
show actual telemetry evidence and failure-event IDs, an uncalibrated
0–100 index, alternatives including no-action forecast, and expected
hypothetical effects/uncertainty.

Matched automatic experiments use identical baseline seed, failure schedule
and empty prior memory. Strategy results are conditional to the model, not
claims that evolution or cooperation is universally best. Compare mean
service loss and censoring as well as final health.

## Immune memory and provenance

At the tick after a virtual action, compare target health and backlog against
the recorded pre-action values. Store a bounded synthetic entry with
component type, six normalized signature fields (backlog pressure, resource
pressure, workload ratio, error rate, latency ratio, dependency loss), action
and parameters, origin seed, creation/outcome tick, observed deltas, and
lesson. Success means health no worse than −0.5 points with backlog improvement,
or health >1 point better with non-worsening backlog. This is a *measured
modelled association*, not a causal estimate; concurrent simulated changes
may explain it. No outcome is invented for actions without next-tick
observation.

Similarity = 100 × (1 − mean absolute difference across six normalized
signature fields), only within same fictional component type. Top three
matches appear in recommendation reasoning. This is not a learned or
calibrated probability. validate_memory imports ≤256 records only if
synthetic flag true, generated hash identifier valid, enum action/component
type valid, fields numerically bounded, outcome tick after action;
duplicates removed. Arbitrary imported text is discarded and a canonical
lesson is regenerated from measured deltas. Local server may persist this
project memory; no external provider or real operational data. Current
working memory bounded to newest 256 entries; a bounded run journal
preserves recorded entries for replay.

## Metrics and replay

Health and availability are mean current component percentages; resilience
is baseline-capacity-weighted health. Recovery rate is cumulative work cleared
/ cumulative work generated (100 before any failures). Mean service loss is
mean end-of-step 100−availability. Total backlog, generated/recovered work
are abstract work units. Resource total/conserved measure durable virtual
units. Counts include events, failures, affected/currently recovered components,
approved/rejected/pending recommendations, actions, familiar/novel categories,
working memory entries, online agents. Resource utilisation is mean current
admitted workload/effective capacity capped 100; separate recovery utilisation
is cumulative local recovery throughput used / potential recovery throughput.
It excludes extra work cleared by restart/backup and is not human productivity.

Mean observed recovery duration is first affected interval start to first
end-of-step restoration with zero backlog, full local support access, zero
surge, no restart and availability ≥99%. Later events do not revise first
observations. Censored first episodes remain outside the observed mean,
accompanied by observed/censored counts; null if none. A smaller observed
mean with higher censoring does not prove better overall recovery.

Replay records bounded per-tick component, dependency, agent, metrics, event,
telemetry and memory membership state. Same-tick human choices replace that
tick's latest snapshot. replay(tick) reconstructs a read-only historical
state without rewinding live simulation. Resume from saved state validates
shape and conservation; prior memory can initialise new runs explicitly.
No branch/undo or actual host restore is implemented.

## API and tests

default_config(), validate(config), validate_memory(memory);
Ecosystem(config=None,state=None,memory=None), Ecosystem.from_state;
snapshot(), step(), run(steps=None), pause(), replay(tick),
decide(recommendation_id,decision,action=None,amount=None,donor_id=None,priority=None),
set_agent_availability(agent_id,availability), set_priority(component_id,priority),
memory_lookup(component_id,limit=3).
simulate(config), simulate_metrics(config) (identical metrics without history),
compare(config,strategies=None), initial_state(config,memory), step(state).

Run from repository root:
python -B -m unittest discover -s tests -p test_ecosystem.py -v

Ten automated tests cover same-seed reproducibility, matched four-strategy
comparisons and bounded actual-model forecasts, every-step resource/work
conservation, genuine human decision restrictions, agent availability and
coordination, cross-run synthetic memory with canonical lesson validation,
replay/resume, telemetry without labels, all scenarios and input bounds,
resource/uncertainty sensitivity. No real data, infrastructure or network.
