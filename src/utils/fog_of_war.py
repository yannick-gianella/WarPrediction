"""
Fog of War (Nebbia di Guerra) utility for WarAgent.
Provides noisy intelligence estimates of opponent resources and military strength
instead of exact ground-truth values.
"""

import random
from typing import Dict, Any, Optional


def estimate_resources(
    true_stats: Dict[str, float],
    error_margin: float = 0.20,
    seed: Optional[int] = None,
) -> Dict[str, Dict[str, Any]]:
    """
    Generate intelligence estimates with a configurable margin of error.

    Args:
        true_stats: Mapping of metric name -> exact numeric value.
        error_margin: Maximum relative error (e.g., 0.20 for +/- 20%).
        seed: Optional random seed for reproducible turn estimates.

    Returns:
        Dict mapping each metric to {estimate, min_bound, max_bound, confidence}.
    """
    rng = random.Random(seed)
    estimates: Dict[str, Dict[str, Any]] = {}

    for key, exact_val in true_stats.items():
        noise = rng.uniform(-error_margin, error_margin)
        est = max(0.0, round(exact_val * (1.0 + noise), 1))
        spread = round(abs(est * error_margin), 1)
        confidence = "HIGH" if error_margin <= 0.10 else ("MEDIUM" if error_margin <= 0.25 else "LOW")
        estimates[key] = {
            "estimate": est,
            "min_bound": max(0.0, round(est - spread, 1)),
            "max_bound": round(est + spread, 1),
            "confidence": confidence,
        }
    return estimates


def format_intelligence_report(
    target_country: str,
    true_stats: Dict[str, float],
    error_margin: float = 0.20,
    seed: Optional[int] = None,
) -> str:
    """Format a human/agent-readable Fog of War intelligence brief."""
    est = estimate_resources(true_stats, error_margin=error_margin, seed=seed)
    lines = [f"[INTELLIGENCE ESTIMATE - {target_country} | Fog of War ±{int(error_margin * 100)}%]"]
    for metric, data in est.items():
        lines.append(
            f"- {metric}: ~{data['estimate']} (range {data['min_bound']}–{data['max_bound']}, confidence: {data['confidence']})"
        )
    return "\n".join(lines)
