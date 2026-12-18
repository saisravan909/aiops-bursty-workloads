# Open-Source AIOps Reference Architecture for Bursty Public-Service Workloads

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Simulation](https://github.com/saisravan909/aiops-bursty-workloads/actions/workflows/simulate.yml/badge.svg)](https://github.com/saisravan909/aiops-bursty-workloads/actions/workflows/simulate.yml)

An open-source, vendor-neutral **AIOps reference architecture** and **reproducible synthetic workload model** designed for high-assurance, bursty digital public services, such as deadline-driven tax filing, benefits portals, and public registration systems.

> **Independence & Synthetic Data Notice:** This repository represents independent open-source research and engineering work. All traffic curves, incident metrics, and system scenarios use **100% synthetic data** and open-source tooling, with no agency endorsement or internal operational data.

---

## Why This Matters for Public Services and Taxpayers

Public-facing digital services face a recurring operational paradox: **long periods of steady baseline traffic interrupted by sharp, deadline-driven surges** (often 10x to 20x normal volume). Traditional approaches force painful trade-offs:

* **Year-Round Over-Provisioning:** Keeping peak compute capacity running all year wastes public funds and increases energy consumption.
* **Proprietary Observability Lock-In:** Per-host, per-GB, or per-event commercial licensing can escalate sharply during high-volume filing windows.
* **Alert Storms During Incidents:** Cascading timeouts and database connection pressure during peaks can flood operators with redundant alerts, slowing recovery.

An open-source AIOps pipeline addresses these challenges by pairing **standardized open telemetry**, **alert correlation**, and **policy-governed automation**—improving peak availability, reducing Mean Time to Recovery (MTTR), and maintaining auditability without vendor lock-in.

---

## Reference Architecture

The reference architecture follows a four-stage **Telemetry-to-Action** pipeline built around open standards and explicit safety controls. For a full component walkthrough and governance boundaries, see [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

```text
+-----------------------------------------------------------------------+
| 1. Workload & Telemetry Ingestion                                     |
|    Synthetic Surge Generator (k6 / Locust) -> OpenTelemetry Collector |
+-----------------------------------------------------------------------+
                                    |
                                    v
+-----------------------------------------------------------------------+
| 2. Unified Observability Storage                                      |
|    Prometheus (Metrics & SLIs) + Grafana / OpenSearch (Logs & Traces) |
+-----------------------------------------------------------------------+
                                    |
                                    v
+-----------------------------------------------------------------------+
| 3. AIOps Correlation & Anomaly Detection                              |
|    Alert Deduplication & Grouping (e.g., Keep) + Time-Series Signals  |
+-----------------------------------------------------------------------+
                                    |
                                    v
+-----------------------------------------------------------------------+
| 4. Governed Action & Audit Trail                                      |
|    Policy Gates / Autoscaling / Human-in-the-Loop Runbooks & Logs     |
+-----------------------------------------------------------------------+

