"""
Kitchen preparation quantity recommendation logic (separate from demand forecasting).

Recommended Preparation Quantity = Predicted Demand + Safety Buffer

The safety buffer (default 8%, configurable) is an operational planning margin—NOT
a learned model parameter—and the resulting quantity is a planning recommendation,
not a guaranteed requirement.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Dict


@dataclass
class PreparationRecommendation:
    predicted_demand_servings: int
    safety_buffer_rate: float
    safety_buffer_servings: int
    recommended_prep_servings: int
    estimated_waste_reduction_servings: int
    planning_disclaimer: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def recommend_preparation_quantity(
    predicted_demand: float | int,
    safety_buffer_rate: float = 0.08,
) -> PreparationRecommendation:
    """
    Compute recommended whole-number kitchen preparation servings from predicted demand.

    Args:
        predicted_demand: Non-negative demand estimate from the forecasting model.
        safety_buffer_rate: Configurable fractional safety margin (default 0.08 = 8%).
    """
    if safety_buffer_rate < 0 or safety_buffer_rate > 1.0:
        raise ValueError(f"safety_buffer_rate must be between 0.0 and 1.0, got {safety_buffer_rate}")

    predicted_servings = max(0, int(round(float(predicted_demand))))
    buffer_servings = int(round(predicted_servings * safety_buffer_rate)) if predicted_servings > 0 else 0
    recommended_prep = predicted_servings + buffer_servings

    # Planning estimate of avoided over-prep waste relative to unbuffered static 15% over-prep
    est_waste_reduction = int(round(buffer_servings * 0.6))

    disclaimer = (
        f"Planning recommendation (not a guaranteed requirement): prepare {recommended_prep} servings "
        f"({predicted_servings} predicted demand + {buffer_servings} servings from a configurable "
        f"{int(round(safety_buffer_rate * 100))}% operational safety buffer)."
    )

    return PreparationRecommendation(
        predicted_demand_servings=predicted_servings,
        safety_buffer_rate=float(safety_buffer_rate),
        safety_buffer_servings=buffer_servings,
        recommended_prep_servings=recommended_prep,
        estimated_waste_reduction_servings=est_waste_reduction,
        planning_disclaimer=disclaimer,
    )
