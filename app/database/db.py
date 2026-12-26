
import sqlite3
import math

from pathlib import Path
from datetime import datetime
from contextlib import contextmanager


# =====================================================
# 1. DATABASE CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DB_PATH = BASE_DIR / "outputs" / "supportiq.db"

ALLOWED_STATUSES = [
    "Pending",
    "Under Review",
    "Resolved",
    "Rejected"
]

ALLOWED_URGENCIES = [
    "High",
    "Medium",
    "Low"
]


# =====================================================
# 2. DATABASE CONNECTION MANAGEMENT
# =====================================================

@contextmanager
def get_connection():

    DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    conn = None

    try:

        conn = sqlite3.connect(
            DB_PATH,
            timeout=30
        )

        # Wait up to 30 seconds if database is busy
        conn.execute(
            "PRAGMA busy_timeout = 30000"
        )

        # Enable foreign key enforcement
        conn.execute(
            "PRAGMA foreign_keys = ON"
        )

        yield conn

        # Commit successful transaction
        conn.commit()

    except Exception:

        # Rollback failed transaction
        if conn is not None:
            conn.rollback()

        raise

    finally:

        # Always close database connection
        if conn is not None:
            conn.close()


# =====================================================
# 3. DATABASE INITIALIZATION
# =====================================================

def initialize_database():

    try:

        with get_connection() as conn:

            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS complaints (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    complaint TEXT NOT NULL,

                    predicted_category TEXT,

                    confidence REAL
                        CHECK (
                            confidence IS NULL
                            OR (
                                confidence >= 0
                                AND confidence <= 100
                            )
                        ),

                    urgency TEXT,

                    escalation_decision TEXT,

                    status TEXT DEFAULT 'Pending'
                        CHECK (
                            status IN (
                                'Pending',
                                'Under Review',
                                'Resolved',
                                'Rejected'
                            )
                        ),

                    created_at TEXT,

                    confidence_level TEXT,

                    confidence_explanation TEXT,

                    review_priority TEXT,

                    review_reason TEXT

                )
            """)

            # -----------------------------------------
            # Existing Database Migration
            # -----------------------------------------

            cursor.execute(
                "PRAGMA table_info(complaints)"
            )

            existing_columns = {
                column[1]
                for column in cursor.fetchall()
            }

            new_columns = {

                "confidence_level": "TEXT",

                "confidence_explanation": "TEXT",

                "review_priority": "TEXT",

                "review_reason": "TEXT"

            }

            for column_name, column_type in new_columns.items():

                if column_name not in existing_columns:

                    cursor.execute(
                        f"""
                        ALTER TABLE complaints
                        ADD COLUMN {column_name} {column_type}
                        """
                    )

    except sqlite3.Error as error:

        raise RuntimeError(
            f"Database initialization failed: {error}"
        ) from error


# =====================================================
# 4. VALIDATE COMPLAINT DATA
# =====================================================

def validate_complaint_data(result):

    if not isinstance(result, dict):

        raise TypeError(
            "Complaint result must be a dictionary."
        )

    required_fields = [
        "Complaint",
        "Predicted Category",
        "Confidence",
        "Urgency",
        "Escalation Decision"
    ]

    for field in required_fields:

        if field not in result:

            raise ValueError(
                f"Missing required field: {field}"
            )

        if result[field] is None:

            raise ValueError(
                f"Required field cannot be empty: {field}"
            )

    # Validate complaint text

    if not isinstance(result["Complaint"], str):

        raise TypeError(
            "Complaint must be a string."
        )

    if not result["Complaint"].strip():

        raise ValueError(
            "Complaint text cannot be empty."
        )

    # Validate confidence

    try:

        confidence = float(result["Confidence"])

    except (TypeError, ValueError):

        raise ValueError(
            "Confidence must be a valid number."
        )

    if not math.isfinite(confidence):

        raise ValueError(
            "Confidence must be a finite number."
        )

    if not 0 <= confidence <= 100:

        raise ValueError(
            "Confidence must be between 0 and 100."
        )

    # Validate urgency

    if result["Urgency"] not in ALLOWED_URGENCIES:

        raise ValueError(
            "Invalid urgency value."
        )

    # Validate required text fields

    text_fields = [
        "Predicted Category",
        "Escalation Decision"
    ]

    for field in text_fields:

        if not isinstance(result[field], str):

            raise TypeError(
                f"{field} must be a string."
            )

        if not result[field].strip():

            raise ValueError(
                f"{field} cannot be empty."
            )

    return confidence


# =====================================================
# 5. SAVE COMPLAINT
# =====================================================

def save_complaint(result):

    # Validate before database insertion

    confidence = validate_complaint_data(result)

    initialize_database()

    try:

        with get_connection() as conn:

            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO complaints (

                    complaint,

                    predicted_category,

                    confidence,

                    urgency,

                    escalation_decision,

                    created_at,

                    confidence_level,

                    confidence_explanation,

                    review_priority,

                    review_reason

                )

                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

            """, (

                result["Complaint"],

                result["Predicted Category"],

                confidence,

                result["Urgency"],

                result["Escalation Decision"],

                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),

                result.get("Confidence Level"),

                result.get("Confidence Explanation"),

                result.get("Review Priority"),

                result.get("Review Reason")

            ))

            return cursor.lastrowid

    except sqlite3.Error as error:

        raise RuntimeError(
            f"Unable to save complaint: {error}"
        ) from error


# =====================================================
# 6. GET ALL COMPLAINTS
# =====================================================

def get_all_complaints():

    initialize_database()

    try:

        with get_connection() as conn:

            cursor = conn.cursor()

            cursor.execute("""
                SELECT *
                FROM complaints
                ORDER BY id DESC
            """)

            return cursor.fetchall()

    except sqlite3.Error as error:

        raise RuntimeError(
            f"Unable to retrieve complaints: {error}"
        ) from error


# =====================================================
# 7. GET COMPLAINT BY ID
# =====================================================

def get_complaint_by_id(complaint_id):

    if (
        isinstance(complaint_id, bool)
        or not isinstance(complaint_id, int)
        or complaint_id <= 0
    ):

        raise ValueError(
            "Complaint ID must be a positive integer."
        )

    initialize_database()

    try:

        with get_connection() as conn:

            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT *
                FROM complaints
                WHERE id = ?
                """,
                (complaint_id,)
            )

            return cursor.fetchone()

    except sqlite3.Error as error:

        raise RuntimeError(
            f"Unable to retrieve complaint: {error}"
        ) from error


# =====================================================
# 8. UPDATE COMPLAINT STATUS
# =====================================================

def update_complaint_status(
    complaint_id,
    new_status
):

    if (
        isinstance(complaint_id, bool)
        or not isinstance(complaint_id, int)
        or complaint_id <= 0
    ):

        raise ValueError(
            "Complaint ID must be a positive integer."
        )

    if new_status not in ALLOWED_STATUSES:

        raise ValueError(
            "Invalid complaint status."
        )

    initialize_database()

    try:

        with get_connection() as conn:

            cursor = conn.cursor()

            cursor.execute(
                """
                UPDATE complaints

                SET status = ?

                WHERE id = ?
                """,

                (
                    new_status,
                    complaint_id
                )

            )

            return cursor.rowcount > 0

    except sqlite3.Error as error:

        raise RuntimeError(
            f"Unable to update complaint status: {error}"
        ) from error


# =====================================================
# 9. GET DATABASE STATISTICS
# =====================================================

def get_database_statistics():

    initialize_database()

    try:

        with get_connection() as conn:

            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    COUNT(*),
                    COUNT(DISTINCT predicted_category),
                    COUNT(DISTINCT status)
                FROM complaints
            """)

            result = cursor.fetchone()

            return {
                "Total Complaints": result[0],
                "Total Categories": result[1],
                "Total Status Types": result[2]
            }

    except sqlite3.Error as error:

        raise RuntimeError(
            f"Unable to retrieve database statistics: {error}"
        ) from error


# =====================================================
# 10. DELETE COMPLAINT
# =====================================================

def delete_complaint(complaint_id):

    if (
        isinstance(complaint_id, bool)
        or not isinstance(complaint_id, int)
        or complaint_id <= 0
    ):

        raise ValueError(
            "Complaint ID must be a positive integer."
        )

    initialize_database()

    try:

        with get_connection() as conn:

            cursor = conn.cursor()

            cursor.execute(
                """
                DELETE FROM complaints
                WHERE id = ?
                """,
                (complaint_id,)
            )

            return cursor.rowcount > 0

    except sqlite3.Error as error:

        raise RuntimeError(
            f"Unable to delete complaint: {error}"
        ) from error
