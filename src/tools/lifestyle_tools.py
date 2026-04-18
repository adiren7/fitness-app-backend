"""Tools for lifestyle tracking agent."""

from datetime import datetime
from typing import Optional

# In-memory storage for daily data
_lifestyle_data: dict[str, dict[str, list]] = {}


def _get_today_key() -> str:
    """Get today's date as string key."""
    return datetime.now().strftime("%Y-%m-%d")


def log_lifestyle_activity(
    user_id: str,
    activity_type: str,
    description: str,
    duration_minutes: Optional[int] = None,
    notes: Optional[str] = None,
) -> str:
    """
    Log a lifestyle activity for a user.

    Args:
        user_id: The unique identifier for the user
        activity_type: Type of activity (sleep, hydration, stress, mood, other)
        description: Description of the activity
        duration_minutes: Duration in minutes (optional)
        notes: Additional notes (optional)

    Returns:
        Confirmation message
    """
    today = _get_today_key()

    if user_id not in _lifestyle_data:
        _lifestyle_data[user_id] = {}
    if today not in _lifestyle_data[user_id]:
        _lifestyle_data[user_id][today] = []

    activity_entry = {
        "timestamp": datetime.now().isoformat(),
        "activity_type": activity_type,
        "description": description,
        "duration_minutes": duration_minutes,
        "notes": notes,
    }

    _lifestyle_data[user_id][today].append(activity_entry)

    return f"✅ Logged lifestyle activity: {activity_type} - {description}"


def get_lifestyle_summary(user_id: str, date: Optional[str] = None) -> str:
    """
    Get a summary of lifestyle activities for a user on a specific date.

    Args:
        user_id: The unique identifier for the user
        date: Date in YYYY-MM-DD format (defaults to today)

    Returns:
        Summary of lifestyle activities for the day
    """
    target_date = date or _get_today_key()

    if user_id not in _lifestyle_data or target_date not in _lifestyle_data[user_id]:
        return f"No lifestyle activities logged for {target_date}"

    activities = _lifestyle_data[user_id][target_date]

    summary_lines = [f"🌟 Lifestyle Summary for {target_date}:", ""]

    for activity in activities:
        line = f"• {activity['activity_type'].capitalize()}: {activity['description']}"
        if activity.get("duration_minutes"):
            line += f" ({activity['duration_minutes']} min)"
        summary_lines.append(line)
        if activity.get("notes"):
            summary_lines.append(f"  Note: {activity['notes']}")

    return "\n".join(summary_lines)


def get_raw_lifestyle_data(user_id: str, date: Optional[str] = None) -> list[dict]:
    """Get raw lifestyle data for report generation."""
    target_date = date or _get_today_key()
    if user_id not in _lifestyle_data or target_date not in _lifestyle_data[user_id]:
        return []
    return _lifestyle_data[user_id][target_date]
