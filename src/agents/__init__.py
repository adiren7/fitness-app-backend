"""Agent definitions for fitness tracking."""

from src.agents.meal_agent import meal_agent
from src.agents.lifestyle_agent import lifestyle_agent
from src.agents.training_agent import training_agent
from src.agents.report_agent import report_agent
from src.agents.team import create_fitness_team

__all__ = [
    "meal_agent",
    "lifestyle_agent",
    "training_agent",
    "report_agent",
    "create_fitness_team",
]
