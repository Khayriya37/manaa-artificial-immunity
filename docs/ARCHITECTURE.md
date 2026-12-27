# Local architecture and API

MANA'A models a fictional ecosystem using discrete steps. The browser renders real snapshots and synthetic dependency links, status and agent recommendations. Human choices are restricted to IDs and bounded predefined choices in the simulation engine. A local-only JSON interface validates host/origin and media type. The process persists bounded validated synthetic exercise memory and current state to an atomic JSON replacement in a dedicated local application-data directory (not the Git repository).

~~~mermaid
flowchart LR
 UI[Scientific observatory] -->|Loopback JSON| S[Local service]
 S --> E[Fictional ecosystem]
 E --> A[Restricted simulated immune agents]
 A --> C[Approval and candidate evaluation]
 C --> E
 E --> M[Learned synthetic memory]
 M --> A
 S --> R[Paired synthetic research engine]
 R --> E
 R --> D[Normal-only anomaly detector study]
 R --> O[CSV + bilingual reports]
~~~

GET /api/health, /api/bootstrap, /api/state. POST /api/new (config), /api/step, /api/pause, /api/replay (tick), /api/decision (recommendation_id, decision, predefined action/amount/donor/priority), /api/agent (agent_id, availability), /api/priority (component_id, priority). /api/anomalies normal-only detector benchmark, /api/experiment recovery comparison and /api/coordination coordination comparison. All POST requests require application/json and a local application request header. No raw commands, scripts, host paths, environment access from simulated agents, or network connections. No production authentication, audit assurance or actual infrastructure integration.
