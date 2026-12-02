import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


def get_connection():
    """Create a PostgreSQL connection."""

    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )


def initialize_database():
    """Create the historical metrics table."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS metrics_history (
                    id BIGSERIAL PRIMARY KEY,
                    recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    cpu_percent DOUBLE PRECISION NOT NULL,
                    memory_percent DOUBLE PRECISION NOT NULL,
                    disk_percent DOUBLE PRECISION NOT NULL
                );
            """)

        connection.commit()


def save_metrics(metrics):
    """Save a metrics snapshot to PostgreSQL."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO metrics_history (
                    cpu_percent,
                    memory_percent,
                    disk_percent
                )
                VALUES (%s, %s, %s);
                """,
                (
                    metrics["cpu_percent"],
                    metrics["memory"]["percent"],
                    metrics["disk"]["percent"],
                ),
            )

        connection.commit()


def get_metric_history(limit=60):
    """Return recent historical metric snapshots."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    recorded_at,
                    cpu_percent,
                    memory_percent,
                    disk_percent
                FROM metrics_history
                ORDER BY recorded_at DESC
                LIMIT %s;
                """,
                (limit,),
            )

            rows = cursor.fetchall()

    return [
        {
            "recorded_at": row[0].isoformat(),
            "cpu_percent": row[1],
            "memory_percent": row[2],
            "disk_percent": row[3],
        }
        for row in reversed(rows)
    ]
