# Reference Architecture: Open-Source AIOps for Bursty Public-Service Workloads

## 1. Architectural Goals

This document specifies the four-layer **Telemetry-to-Action** reference architecture implemented conceptually by this repository. It is designed for public-facing digital services characterized by:

* **Extreme Traffic Asymmetry:** Steady baseline demand punctuated by sharp, deadline-driven filing or registration spikes (10x to 20x baseline).
* **High Availability Expectations:** Downtime during peak windows directly impacts public trust and service delivery.
* **Strict Cost & Sovereignty Constraints:** Avoiding year-round peak over-provisioning and unpredictable per-host or per-GB commercial observability licensing.
* **Auditable Operations:** Every automated scaling or mitigation action must remain traceable and bounded by explicit policy gates.

> **Disclaimer:** All workloads, benchmarks, and fault scenarios referenced here are synthetic and independent of any government agency or production environment.

---

## 2. Four-Layer Pipeline Overview

```text
[ Synthetic Surge Traffic ]
            |
            v
+-----------------------------------+
| Layer 1: Telemetry Ingestion      |
| OpenTelemetry Collector (OTLP)    |
+-----------------------------------+
            |
            v
+-----------------------------------+
| Layer 2: Unified Observability    |
| Prometheus + Grafana / OpenSearch |
+-----------------------------------+
            |
            v
+-----------------------------------+
| Layer 3: AIOps Correlation        |
| Alert Grouping + Anomaly Signals  |
+-----------------------------------+
            |
            v
+-----------------------------------+
| Layer 4: Governed Action          |
| Policy Gate + HPA / Human-in-Loop |
+-----------------------------------+
            |
            v
     [ Audit Log Store ]
