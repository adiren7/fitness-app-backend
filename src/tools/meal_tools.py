"""Tools for meal tracking agent."""

from datetime import datetime
from typing import Optional

# In-memory storage for daily data (can be replaced with database)
_meal_data: dict[str, dict[str, list]] = {}


def _get_today_key() -> str:
    """Get today's date as string key."""
    return datetime.now().strftime("%Y-%m-%d")


def log_meal(
    user_id: str,
    meal_type: str,
    description: str,
    calories: Optional[int] = None,
    protein: Optional[float] = None,
    carbs: Optional[float] = None,
    fat: Optional[float] = None,
) -> str:
    """
    Log a meal for a user.

    Args:
        user_id: The unique identifier for the user
        meal_type: Type of meal (breakfast, lunch, dinner, snack)
        description: Description of the meal
        calories: Estimated calories (optional)
        protein: Protein in grams (optional)
        carbs: Carbohydrates in grams (optional)
        fat: Fat in grams (optional)

    Returns:
        Confirmation message
    """
    today = _get_today_key()

    if user_id not in _meal_data:
        _meal_data[user_id] = {}
    if today not in _meal_data[user_id]:
        _meal_data[user_id][today] = []

    meal_entry = {
        "timestamp": datetime.now().isoformat(),
        "meal_type": meal_type,
        "description": description,
        "calories": calories,
        "protein": protein,
        "carbs": carbs,
        "fat": fat,
    }

    _meal_data[user_id][today].append(meal_entry)

    return f"✅ Logged {meal_type}: {description}"


def get_meal_summary(user_id: str, date: Optional[str] = None) -> str:
    """
    Get a summary of meals for a user on a specific date.

    Args:
        user_id: The unique identifier for the user
        date: Date in YYYY-MM-DD format (defaults to today)

    Returns:
        Summary of meals for the day
    """
    target_date = date or _get_today_key()

    if user_id not in _meal_data or target_date not in _meal_data[user_id]:
        return f"No meals logged for {target_date}"

    meals = _meal_data[user_id][target_date]
    total_calories = sum(m.get("calories") or 0 for m in meals)
    total_protein = sum(m.get("protein") or 0 for m in meals)
    total_carbs = sum(m.get("carbs") or 0 for m in meals)
    total_fat = sum(m.get("fat") or 0 for m in meals)

    summary_lines = [f"📊 Meal Summary for {target_date}:", ""]

    for meal in meals:
        line = f"• {meal['meal_type'].capitalize()}: {meal['description']}"
        if meal.get("calories"):
            line += f" ({meal['calories']} cal)"
        summary_lines.append(line)

    summary_lines.extend([
        "",
        "Totals:",
        f"  Calories: {total_calories} kcal",
        f"  Protein: {total_protein}g",
        f"  Carbs: {total_carbs}g",
        f"  Fat: {total_fat}g",
    ])

    return "\n".join(summary_lines)


def get_raw_meal_data(user_id: str, date: Optional[str] = None) -> list[dict]:
    """Get raw meal data for report generation."""
    target_date = date or _get_today_key()
    if user_id not in _meal_data or target_date not in _meal_data[user_id]:
        return []
    return _meal_data[user_id][target_date]
