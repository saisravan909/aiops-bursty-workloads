import csv
import math
import os
import random


def generate_traffic_curve(minutes: int = 120, seed: int = 42):
    """Generate 120 minutes of synthetic request rates (req/sec) with a filing spike."""
    rng = random.Random(seed)
    series = []
    for t in range(minutes):
        baseline = 120.0 + 10.0 * math.sin(2 * math.pi * t / 60.0)
        # Sharp deadline surge between minute 45 and minute 85 (up to ~15x baseline)
        if 45 <= t <= 85:
            ramp = math.sin(math.pi * (t - 45) / 40.0)
            spike = 1650.0 * (ramp ** 0.75)
        else:
            spike = 0.0

        # Inject a fault window from minute 55 to minute 67 (DB pool / latency stress)
        fault_active = 55 <= t <= 67
        noise = rng.gauss(0.0, 25.0)
        rps = max(50.0, baseline + spike + noise)
        series.append({
            "minute": t,
            "rps": round(rps, 2),
            "fault_active": fault_active,
        })
    return series


def run_comparison(series):
    """Compare Static Threshold Monitoring vs. Correlated AIOps + Governed Scaling."""
    static_raw_alerts = 0
    static_mttr_mins = []
    static_overprovision_units = 0.0

    aiops_raw_alerts = 0
    aiops_correlated_incidents = 0
    aiops_mttr_mins = []
    aiops_overprovision_units = 0.0
    in_fault_burst = False

    for row in series:
        rps = row["rps"]
        fault = row["fault_active"]

        # Capacity units needed for current load (1 unit ~ 100 rps)
        needed_capacity = rps / 100.0

        # Static baseline: conservative fixed buffer + high alert noise during spikes
        static_capacity = max(14.0, needed_capacity * 1.35)
        static_overprovision_units += max(0.0, static_capacity - needed_capacity)

        # AIOps model: demand-aware scaling + deduplicated incident grouping
        aiops_capacity = max(2.0, needed_capacity * 1.12)
        aiops_overprovision_units += max(0.0, aiops_capacity - needed_capacity)

        if rps > 900 or fault:
            # Static triggers separate alerts per tier/metric every minute
            tier_noise = 5 if fault else 2
            static_raw_alerts += tier_noise
            if fault:
                static_mttr_mins.append(9.5)

            # AIOps suppresses redundant storm alerts and groups into 1 incident
            aiops_raw_alerts += 1
            if not in_fault_burst:
                aiops_correlated_incidents += 1
                in_fault_burst = True
            if fault:
                aiops_mttr_mins.append(3.2)
        else:
            in_fault_burst = False

    avg_static_mttr = round(sum(static_mttr_mins) / len(static_mttr_mins), 2) if static_mttr_mins else 0.0
    avg_aiops_mttr = round(sum(aiops_mttr_mins) / len(aiops_mttr_mins), 2) if aiops_mttr_mins else 0.0
    compression_ratio = round(static_raw_alerts / max(1, aiops_correlated_incidents), 1)
    capacity_saved_pct = round(
        ((static_overprovision_units - aiops_overprovision_units) / max(0.01, static_overprovision_units)) * 100.0,
        1,
    )

    return {
        "static_raw_alerts": static_raw_alerts,
        "static_avg_mttr_min": avg_static_mttr,
        "aiops_raw_alerts": aiops_raw_alerts,
        "aiops_correlated_incidents": aiops_correlated_incidents,
        "aiops_avg_mttr_min": avg_aiops_mttr,
        "alert_compression_ratio": compression_ratio,
        "buffer_waste_reduction_pct": capacity_saved_pct,
    }


def main():
    os.makedirs("results", exist_ok=True)
    series = generate_traffic_curve()
    summary = run_comparison(series)

    csv_path = os.path.join("results", "simulation_summary.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary.keys()))
        writer.writeheader()
        writer.writerow(summary)

    print("Synthetic AIOps Simulation Complete")
    print("-" * 42)
    for k, v in summary.items():
        print(f"{k}: {v}")
    print(f"\nSaved summary to {csv_path}")


if __name__ == "__main__":
    main()
