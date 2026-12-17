"""Zero-dependency Unitree B2/B2-W/Go2-W payload weight, CoG & power budget calculator."""

from .budget import (
    DEFAULT_DEMO_STACK,
    PayloadBudgetReport,
    PayloadFinding,
    evaluate_payload_budget,
)

__all__ = [
    "DEFAULT_DEMO_STACK",
    "PayloadBudgetReport",
    "PayloadFinding",
    "evaluate_payload_budget",
]
__version__ = "1.0.0"
