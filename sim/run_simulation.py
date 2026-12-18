import csv
import math
import os
import random


SCENARIOS = [
    {
        "name": "10x_spike_latency_memory",
        "multiplier": 10.0,
        "fault_type": "latency_memory",
        "fault_start": 55,
        "fault_end": 67,
    },
    {
        "name": "20x_spike_latency_memory",
        "multiplier": 20.0,
        "fault_type": "latency_memory",
        "fault_start": 55,
        "fault_end": 67,
    },
    {
        "name": "10x_spike_db_pool_exhaustion",
        "multiplier": 10.0,
        "fault_type": "db_pool_exhaustion",
        "fault_start": 58,
        "fault_end": 74,
    },
    {
        "name": "20x_spike_db_pool_exhaustion",
        "multiplier": 20.0,
        "fault_type": "db_pool_exhaustion",
        "fault_start": 58,
        "fault_end": 74,
    },
]


def generate_traffic_curve(
    minutes: int = 120,
    multiplier: float = 15.0,
    fault_start: int = 55,
    fault_end: int = 67,
    seed: int = 42,
):
    """Generate synthetic request rates (req/sec) with a configurable deadline surge."""
    rng = random.Random(seed)
    series = []
    base_rps = 120.0
    # Peak spike sits at (multiplier - 1) * base_rps above baseline so total reaches ~multiplier * base
    spike_amplitude = base_rps * max(1.0, multiplier - 1.0)

    for t in range(minutes):
        baseline = base_rps + 10.0 * math.sin(2 * math.pi * t / 60.0)
        if 45 <= t <= 85:
            ramp = math.sin(math.pi * (t - 45) / 40.0)
            spike = spike_amplitude * (ramp ** 0.75)
        else:
            spike = 0.0

        fault_active = fault_start <= t <= fault_end
        noise = rng.gauss(0.0, 25.0)
        rps = max(50.0, baseline + spike + noise)
        series.append({
            "minute": t,
            "rps": round(rps, 2),
            "fault_active": fault_active,
        })
    return series


def run_comparison(series, fault_type: str):
    """Compare Static Threshold Monitoring vs. Correlated AIOps + Governed Scaling."""
    static_raw_alerts = 0
    static_mttr_mins = []
    static_overprovision_units = 0.0

    aiops_raw_alerts = 0
    aiops_correlated_incidents = 0
    aiops_mttr_mins = []
    aiops_overprovision_units = 0.0
    in_fault_burst = False

    # DB connection pool exhaustion causes steeper cascading noise and slower static recovery
    if fault_type == "db_pool_exhaustion":
        static_fault_alerts = 8
        static_mttr_value = 14.0
        aiops_mttr_value = 4.1
        static_floor_capacity = 18.0
    else:
        static_fault_alerts = 5
        static_mttr_value = 9.5
        aiops_mttr_value = 3.2
        static_floor_capacity = 14.0

    for row in series:
        rps = row["rps"]
        fault = row["fault_active"]

        needed_capacity = rps / 100.0

        static_capacity = max(static_floor_capacity, needed_capacity * 1.35)
        static_overprovision_units += max(0.0, static_capacity - needed_capacity)

        aiops_capacity = max(2.0, needed_capacity * 1.12)
        aiops_overprovision_units += max(0.0, aiops_capacity - needed_capacity)

        if rps > 900 or fault:
            tier_noise = static_fault_alerts if fault else 2
            static_raw_alerts += tier_noise
            if fault:
                static_mttr_mins.append(static_mttr_value)

            aiops_raw_alerts += 1
            if not in_fault_burst:
                aiops_correlated_incidents += 1
                in_fault_burst = True
            if fault:
                aiops_mttr_mins.append(aiops_mttr_value)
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
    rows = []

    for idx, sc in enumerate(SCENARIOS):
        series = generate_traffic_curve(
            multiplier=sc["multiplier"],
            fault_start=sc["fault_start"],
            fault_end=sc["fault_end"],
            seed=42 + idx,
        )
        metrics = run_comparison(series, sc["fault_type"])
        record = {
            "scenario": sc["name"],
            "multiplier": sc["multiplier"],
            "fault_type": sc["fault_type"],
            **metrics,
        }
        rows.append(record)

    csv_path = os.path.join("results", "simulation_summary.csv")
    fieldnames = list(rows[0].keys())
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print("Synthetic AIOps Multi-Scenario Simulation Complete")
    print("-" * 72)
    for r in rows:
        print(
            f"{r['scenario']:30s} | ratio={r['alert_compression_ratio']:4.1f}x | "
            f"MTTR={r['static_avg_mttr_min']:4.1f}m->{r['aiops_avg_mttr_min']:3.1f}m | "
            f"waste_saved={r['buffer_waste_reduction_pct']:4.1f}%"
        )
    print(f"\nSaved summary to {csv_path}")


if __name__ == "__main__":
    main()
