"""Tools for training/exercise tracking agent."""

from datetime import datetime
from typing import Optional

# In-memory storage for daily data
_training_data: dict[str, dict[str, list]] = {}


def _get_today_key() -> str:
    """Get today's date as string key."""
    return datetime.now().strftime("%Y-%m-%d")


def log_training_session(
    user_id: str,
    exercise_type: str,
    description: str,
    duration_minutes: Optional[int] = None,
    intensity: Optional[str] = None,
    calories_burned: Optional[int] = None,
    notes: Optional[str] = None,
) -> str:
    """
    Log a training/exercise session for a user.

    Args:
        user_id: The unique identifier for the user
        exercise_type: Type of exercise (cardio, strength, flexibility, sports, other)
        description: Description of the workout
        duration_minutes: Duration in minutes (optional)
        intensity: Intensity level - low, medium, high (optional)
        calories_burned: Estimated calories burned (optional)
        notes: Additional notes (optional)

    Returns:
        Confirmation message
    """
    today = _get_today_key()

    if user_id not in _training_data:
        _training_data[user_id] = {}
    if today not in _training_data[user_id]:
        _training_data[user_id][today] = []

    training_entry = {
        "timestamp": datetime.now().isoformat(),
        "exercise_type": exercise_type,
        "description": description,
        "duration_minutes": duration_minutes,
        "intensity": intensity,
        "calories_burned": calories_burned,
        "notes": notes,
    }

    _training_data[user_id][today].append(training_entry)

    duration_str = f" for {duration_minutes} min" if duration_minutes else ""
    return f"💪 Logged {exercise_type}{duration_str}: {description}"


def get_training_summary(user_id: str, date: Optional[str] = None) -> str:
    """
    Get a summary of training sessions for a user on a specific date.

    Args:
        user_id: The unique identifier for the user
        date: Date in YYYY-MM-DD format (defaults to today)

    Returns:
        Summary of training sessions for the day
    """
    target_date = date or _get_today_key()

    if user_id not in _training_data or target_date not in _training_data[user_id]:
        return f"No training sessions logged for {target_date}"

    sessions = _training_data[user_id][target_date]
    total_duration = sum(s.get("duration_minutes") or 0 for s in sessions)
    total_calories = sum(s.get("calories_burned") or 0 for s in sessions)

    summary_lines = [f"🏋️ Training Summary for {target_date}:", ""]

    for session in sessions:
        line = f"• {session['exercise_type'].capitalize()}: {session['description']}"
        extras = []
        if session.get("duration_minutes"):
            extras.append(f"{session['duration_minutes']} min")
        if session.get("intensity"):
            extras.append(f"{session['intensity']} intensity")
        if extras:
            line += f" ({', '.join(extras)})"
        summary_lines.append(line)
        if session.get("notes"):
            summary_lines.append(f"  Note: {session['notes']}")

    summary_lines.extend([
        "",
        "Totals:",
        f"  Total Duration: {total_duration} minutes",
        f"  Calories Burned: {total_calories} kcal",
    ])

    return "\n".join(summary_lines)


def get_raw_training_data(user_id: str, date: Optional[str] = None) -> list[dict]:
    """Get raw training data for report generation."""
    target_date = date or _get_today_key()
    if user_id not in _training_data or target_date not in _training_data[user_id]:
        return []
    return _training_data[user_id][target_date]
