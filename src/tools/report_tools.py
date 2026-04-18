"""Tools for report generation agent."""

import json
from datetime import datetime
from typing import Optional

from src.config import settings
from src.tools.meal_tools import get_raw_meal_data, get_meal_summary
from src.tools.lifestyle_tools import get_raw_lifestyle_data, get_lifestyle_summary
from src.tools.training_tools import get_raw_training_data, get_training_summary


def _get_today_key() -> str:
    """Get today's date as string key."""
    return datetime.now().strftime("%Y-%m-%d")


def save_daily_report(
    user_id: str,
    summary: str,
    date: Optional[str] = None,
) -> str:
    """
    Save a daily report for a user to MinIO storage.

    Args:
        user_id: The unique identifier for the user
        summary: AI-generated summary of the day's activities
        date: Date in YYYY-MM-DD format (defaults to today)

    Returns:
        Path to the saved report
    """
    target_date = date or _get_today_key()

    # Gather all data
    meals = get_raw_meal_data(user_id, target_date)
    lifestyle = get_raw_lifestyle_data(user_id, target_date)
    training = get_raw_training_data(user_id, target_date)

    # Build report
    report = {
        "user_id": user_id,
        "date": target_date,
        "generated_at": datetime.now().isoformat(),
        "summary": summary,
        "data": {
            "meals": meals,
            "lifestyle": lifestyle,
            "training": training,
        },
        "summaries": {
            "meals": get_meal_summary(user_id, target_date),
            "lifestyle": get_lifestyle_summary(user_id, target_date),
            "training": get_training_summary(user_id, target_date),
        },
    }

    txt_report = _generate_text_report(report)
    
    # Try to save to MinIO first
    try:
        from src.services.minio_storage import save_report_to_minio
        minio_path = save_report_to_minio(user_id, txt_report, report, target_date)
        return f"📄 Report saved to MinIO: {minio_path}"
    except Exception as e:
        # Fallback to local storage
        print(f"MinIO save failed, falling back to local: {e}")
        return _save_local_report(user_id, txt_report, report, target_date)


def _save_local_report(user_id: str, txt_report: str, report: dict, target_date: str) -> str:
    """Save report locally as fallback."""
    user_reports_path = settings.ensure_reports_dir(user_id)
    
    # JSON report
    json_filename = f"{user_id}_{target_date}.json"
    json_path = user_reports_path / json_filename
    with open(json_path, "w") as f:
        json.dump(report, f, indent=2)

    # Text report
    txt_filename = f"{user_id}_{target_date}.txt"
    txt_path = user_reports_path / txt_filename
    with open(txt_path, "w") as f:
        f.write(txt_report)

    return f"📄 Report saved locally to {txt_path}"


def _generate_text_report(report: dict) -> str:
    """Generate a text version of the report."""
    lines = [
        "=" * 60,
        f"DAILY FITNESS REPORT - {report['date']}",
        "=" * 60,
        "",
        f"User: {report['user_id']}",
        f"Generated: {report['generated_at']}",
        "",
        "-" * 60,
        "SUMMARY",
        "-" * 60,
        "",
        report["summary"],
        "",
        "-" * 60,
        "MEALS",
        "-" * 60,
        "",
        report["summaries"]["meals"],
        "",
        "-" * 60,
        "LIFESTYLE",
        "-" * 60,
        "",
        report["summaries"]["lifestyle"],
        "",
        "-" * 60,
        "TRAINING",
        "-" * 60,
        "",
        report["summaries"]["training"],
        "",
        "=" * 60,
    ]
    return "\n".join(lines)


def get_report(user_id: str, date: Optional[str] = None) -> str:
    """
    Retrieve a daily report for a user.

    Args:
        user_id: The unique identifier for the user
        date: Date in YYYY-MM-DD format (defaults to today)

    Returns:
        The report content or message if not found
    """
    target_date = date or _get_today_key()
    
    # Try MinIO first
    try:
        from src.services.minio_storage import get_report_from_minio
        content = get_report_from_minio(user_id, target_date)
        if content:
            return content
    except Exception:
        pass
    
    # Fallback to local
    user_reports_path = settings.REPORTS_PATH / user_id
    
    txt_path = user_reports_path / f"{user_id}_{target_date}.txt"
    if txt_path.exists():
        with open(txt_path) as f:
            return f.read()
    
    json_path = user_reports_path / f"{user_id}_{target_date}.json"
    if json_path.exists():
        with open(json_path) as f:
            report = json.load(f)
        return json.dumps(report, indent=2)

    return f"No report found for {user_id} on {target_date}"


def get_all_daily_data(user_id: str, date: Optional[str] = None) -> str:
    """
    Get all data for a user on a specific date for report generation.

    Args:
        user_id: The unique identifier for the user
        date: Date in YYYY-MM-DD format (defaults to today)

    Returns:
        Formatted string with all daily data
    """
    target_date = date or _get_today_key()

    sections = [
        f"📅 Daily Data for {user_id} - {target_date}",
        "",
        get_meal_summary(user_id, target_date),
        "",
        get_lifestyle_summary(user_id, target_date),
        "",
        get_training_summary(user_id, target_date),
    ]

    return "\n".join(sections)
