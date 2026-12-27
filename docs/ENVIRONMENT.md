# Environment and CPU-first execution

The selected development environment was inspected read-only during development on 27 December 2026. Only hardware and runtime capability checks were performed, with no examination of account credentials or unrelated files.

| Capability | Observed |
|---|---|
| CPU | Intel Core i7-9750H @ 2.60 GHz, 12 logical threads (earlier verified on the same connected laptop during ATHAR); current CIM read unavailable to the restricted client. |
| Memory | 15.9 GiB RAM (same prior verified environment); current CIM query restricted. |
| Python | 3.12.1, verified through the current interpreter. |
| NumPy / scikit-learn | 1.26.3 / 1.4.0, actual imports succeeded. |
| SciPy | Module discovery succeeded; exact runtime version not independently queried here. |
| FastAPI / Uvicorn / SimPy / NetworkX | Not found by module discovery in the selected interpreter. No network install undertaken. |
| Node / npm | v24.14.1 / 11.12.1, verified. |

The intended offline prototype uses deterministic synthetic workloads and CPU-supported statistics/unsupervised models. GPU and paid inference services are not required. It is not a generative AI model or autonomous system administrator. When preferred libraries are unavailable, the implementation can use local standard-library HTTP and a bounded step-based simulator rather than downloading packages. The final technical README and tests identify the **actual implemented stack**, not assumed availability.

For reproducible publication work, record the project revision, Python and package versions, OS architecture, seed list, model configuration, dataset generator version, timing method and output hashes. Runtime measurements are machine-specific; do not compare hardware figures from untracked configurations. No laptop inspection results establish production suitability.

Offline deployment means local runtime and locally installed dependencies; installation or transfer into a disconnected agency environment would require the organization's approved software-distribution process. No such deployment or authorization is claimed.
