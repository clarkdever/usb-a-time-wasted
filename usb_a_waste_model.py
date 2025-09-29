
import math, random, statistics
from dataclasses import dataclass

START_YEAR = 1996
END_YEAR = 2025
years = list(range(START_YEAR, END_YEAR + 1))

@dataclass
class SegmentParams:
    name: str
    B_max: float
    u: float
    adopt_mid: float
    adopt_k: float
    decline_start: int
    half_life: float
    sessions_per_port_per_year: float
    blind_share: float
    typeA_share_2016: float

def logistic(x, x0, k):
    return 1.0 / (1.0 + math.exp(-k*(x - x0)))

def adoption_curve(year, mid, k):
    return logistic(year, mid, k)

def decline_multiplier(year, decline_start, half_life):
    if year <= decline_start:
        return 1.0
    dt = year - decline_start
    return 0.5 ** (dt / half_life)

def typeA_share_curve(year, decline_start, half_life, anchor_2016):
    if year <= decline_start:
        return anchor_2016
    return anchor_2016 * decline_multiplier(year, decline_start, half_life)

def clamp(x, lo, hi):
    return max(lo, min(hi, x))

base_segments = [
    SegmentParams("PCs/Laptops", B_max=1.6, u=2.6, adopt_mid=2005.0, adopt_k=0.5,
                  decline_start=2016, half_life=10.0,
                  sessions_per_port_per_year=55.0, blind_share=0.35, typeA_share_2016=0.95),
    SegmentParams("Chargers/Bricks", B_max=5.0, u=1.3, adopt_mid=2010.0, adopt_k=0.7,
                  decline_start=2018, half_life=6.0,
                  sessions_per_port_per_year=30.0, blind_share=0.25, typeA_share_2016=0.98),
    SegmentParams("Cars/Transport", B_max=0.9, u=1.2, adopt_mid=2015.0, adopt_k=0.6,
                  decline_start=2020, half_life=5.0,
                  sessions_per_port_per_year=25.0, blind_share=0.50, typeA_share_2016=0.98),
    SegmentParams("TVs/Consoles", B_max=1.8, u=1.1, adopt_mid=2012.0, adopt_k=0.6,
                  decline_start=2018, half_life=8.0,
                  sessions_per_port_per_year=10.0, blind_share=0.45, typeA_share_2016=0.99),
]

def sample_attempt_probs():
    p1 = clamp(random.normalvariate(0.35, 0.07), 0.10, 0.60)
    p2_base = clamp(random.normalvariate(0.50, 0.08), 0.20, 0.75)
    phi = clamp(random.normalvariate(0.10, 0.05), 0.02, 0.25)
    tail = clamp(random.normalvariate(0.05, 0.03), 0.0, 0.15)
    p3 = phi
    remain_tail = max(0.0, tail)
    p4 = 0.55 * remain_tail
    p5 = 0.30 * remain_tail
    p6 = 0.15 * remain_tail
    p2 = clamp(1.0 - (p1 + p3 + p4 + p5 + p6), 0.0, 1.0)
    if p2 < 0.0:
        probs = [p1, p3, p4, p5, p6]
        total = sum(probs)
        if total > 0:
            scale = (1.0 - 1e-6) / total
            p1, p3, p4, p5, p6 = [x * scale for x in probs]
            p2 = 1.0 - (p1 + p3 + p4 + p5 + p6)
        else:
            p1=p2=p3=p4=p5=p6=1/6
    return [p1, p2, p3, p4, p5, p6]

def expected_failed_flips(p):
    return sum(p[k-1]*(k-1) for k in range(1,7))

def sample_tau_fail():
    import random
    x = random.normalvariate(1.0, 0.3)
    return clamp(x, 0.3, 2.5)

def jitter_segment(seg: SegmentParams):
    import random
    return SegmentParams(
        name=seg.name,
        B_max=seg.B_max * random.uniform(0.8, 1.2),
        u=seg.u * random.uniform(0.85, 1.15),
        adopt_mid=seg.adopt_mid + random.normalvariate(0, 1.0),
        adopt_k=seg.adopt_k * random.uniform(0.8, 1.2),
        decline_start=seg.decline_start,
        half_life=seg.half_life * random.uniform(0.8, 1.25),
        sessions_per_port_per_year=seg.sessions_per_port_per_year * random.uniform(0.6, 1.4),
        blind_share=clamp(seg.blind_share * random.uniform(0.7, 1.3), 0.05, 0.95),
        typeA_share_2016=clamp(seg.typeA_share_2016 * random.uniform(0.95, 1.05), 0.6, 1.0)
    )

def simulate_once_fixed():
    import random
    segs = [jitter_segment(s) for s in base_segments]
    p = sample_attempt_probs()
    E_failed = expected_failed_flips(p)
    tau_fail = sample_tau_fail()
    total_failed_events = 0.0
    total_wasted_seconds = 0.0
    for y in years:
        for s in segs:
            adopt = adoption_curve(y, s.adopt_mid, s.adopt_k)
            B = s.B_max * adopt
            typeA_share = typeA_share_curve(y, s.decline_start, s.half_life, s.typeA_share_2016)
            sessions_blind_typeA_bil = B * s.u * s.sessions_per_port_per_year * s.blind_share * typeA_share
            failed_events_bil = sessions_blind_typeA_bil * E_failed
            failed_events_abs = failed_events_bil * 1e9
            total_failed_events += failed_events_abs
            total_wasted_seconds += failed_events_abs * tau_fail
    return {
        "failed_events": total_failed_events,
        "wasted_seconds": total_wasted_seconds,
        "wasted_hours": total_wasted_seconds / 3600.0,
        "attempt_probs": p,
        "tau_fail_s": tau_fail
    }

def run_monte_carlo(N=20000, seed=42):
    random.seed(seed)
    results = [simulate_once_fixed() for _ in range(N)]
    hours = [r["wasted_hours"] for r in results]
    failed = [r["failed_events"] for r in results]
    tau_s = [r["tau_fail_s"] for r in results]
    def pct(vs, p):
        vs_sorted = sorted(vs)
        idx = int(p*(len(vs_sorted)-1))
        return vs_sorted[idx]
    summary = {
        "median_hours": statistics.median(hours),
        "p05_hours": pct(hours, 0.05),
        "p95_hours": pct(hours, 0.95),
        "median_failed_events": statistics.median(failed),
        "p05_failed_events": pct(failed, 0.05),
        "p95_failed_events": pct(failed, 0.95),
        "median_tau_s": statistics.median(tau_s),
    }
    return summary

if __name__ == "__main__":
    s = run_monte_carlo(20000, seed=42)
    print(s)
