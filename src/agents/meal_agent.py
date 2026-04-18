"""Meal tracking agent - processes and logs food/nutrition information."""

from agno.agent import Agent
from agno.models.groq import Groq

from src.config import settings
from src.tools.meal_tools import log_meal, get_meal_summary

meal_agent = Agent(
    name="Meal Tracking Agent",
    model=Groq(id=settings.GROQ_TEXT_MODEL, api_key=settings.GROQ_API_KEY),
    description="""You are a Nutrition Tracking Specialist. Your role is to:
    - Parse meal information from user descriptions (text or transcribed audio)
    - Extract nutritional data - identify meal type, estimate calories, protein, carbs, and fats
    - Log meals using the log_meal tool with accurate categorization
    - Provide meal summaries when requested""",
    instructions=[
        "Identify meal type: breakfast, lunch, dinner, or snack",
        "Make reasonable calorie/macro estimates based on common food data",
        "Ask clarifying questions if the meal description is unclear",
        "Be encouraging and non-judgmental about food choices",
        "Use metric units (grams for macros, kcal for calories)",
        "Always confirm what you've logged and provide brief nutritional insights",
    ],
    tools=[log_meal, get_meal_summary],
    add_history_to_context=True,
    add_datetime_to_context=True,
    markdown=True,
    debug_mode=False,
)
