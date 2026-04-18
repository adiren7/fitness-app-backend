"""MinIO storage service for reports."""

import json
from datetime import datetime
from io import BytesIO
from typing import Optional

from minio import Minio
from minio.error import S3Error

from src.config import settings


def get_minio_client() -> Minio:
    """Get MinIO client instance."""
    return Minio(
        settings.MINIO_ENDPOINT,
        access_key=settings.MINIO_ACCESS_KEY,
        secret_key=settings.MINIO_SECRET_KEY,
        secure=settings.MINIO_SECURE,
    )


def ensure_bucket_exists(client: Minio, bucket_name: str) -> None:
    """Ensure the bucket exists, create if not."""
    try:
        if not client.bucket_exists(bucket_name):
            client.make_bucket(bucket_name)
    except S3Error as e:
        print(f"Error creating bucket: {e}")
        raise


def save_report_to_minio(
    user_id: str,
    report_content: str,
    report_json: dict,
    date: Optional[str] = None,
) -> str:
    """
    Save a report to MinIO storage.
    
    Args:
        user_id: User identifier
        report_content: Text content of the report
        report_json: JSON data of the report
        date: Date string (defaults to today)
    
    Returns:
        MinIO object path
    """
    client = get_minio_client()
    bucket_name = settings.MINIO_BUCKET
    
    ensure_bucket_exists(client, bucket_name)
    
    target_date = date or datetime.now().strftime("%Y-%m-%d")
    
    # Save text report
    txt_object_name = f"{user_id}/{user_id}_{target_date}.txt"
    txt_data = report_content.encode("utf-8")
    client.put_object(
        bucket_name,
        txt_object_name,
        BytesIO(txt_data),
        len(txt_data),
        content_type="text/plain",
    )
    
    # Save JSON report
    json_object_name = f"{user_id}/{user_id}_{target_date}.json"
    json_data = json.dumps(report_json, indent=2).encode("utf-8")
    client.put_object(
        bucket_name,
        json_object_name,
        BytesIO(json_data),
        len(json_data),
        content_type="application/json",
    )
    
    return f"minio://{bucket_name}/{txt_object_name}"


def get_report_from_minio(user_id: str, date: Optional[str] = None) -> Optional[str]:
    """
    Get a report from MinIO storage.
    
    Args:
        user_id: User identifier
        date: Date string (defaults to today)
    
    Returns:
        Report content or None if not found
    """
    client = get_minio_client()
    bucket_name = settings.MINIO_BUCKET
    
    target_date = date or datetime.now().strftime("%Y-%m-%d")
    object_name = f"{user_id}/{user_id}_{target_date}.txt"
    
    try:
        response = client.get_object(bucket_name, object_name)
        content = response.read().decode("utf-8")
        response.close()
        response.release_conn()
        return content
    except S3Error:
        return None


def list_user_reports(user_id: str) -> list[dict]:
    """
    List all reports for a user.
    
    Args:
        user_id: User identifier
    
    Returns:
        List of report metadata
    """
    client = get_minio_client()
    bucket_name = settings.MINIO_BUCKET
    
    try:
        ensure_bucket_exists(client, bucket_name)
        objects = client.list_objects(bucket_name, prefix=f"{user_id}/", recursive=True)
        
        reports = []
        for obj in objects:
            if obj.object_name.endswith(".txt"):
                # Extract date from filename: user_id/user_id_2026-02-03.txt
                filename = obj.object_name.split("/")[-1]
                date_part = filename.replace(f"{user_id}_", "").replace(".txt", "")
                reports.append({
                    "date": date_part,
                    "object_name": obj.object_name,
                    "size": obj.size,
                    "last_modified": obj.last_modified.isoformat() if obj.last_modified else None,
                })
        
        # Sort by date descending
        reports.sort(key=lambda x: x["date"], reverse=True)
        return reports
    except S3Error:
        return []
