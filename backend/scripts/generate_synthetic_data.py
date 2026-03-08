"""Synthetic data generation for EVGG testing and demonstration.

This module generates realistic-looking but completely fake student/course data
for testing policy evaluation, aggregation, and dashboards without using any
real student information.

Data Modes:
- LOCAL_DEV: Random small dataset for development
- SANDBOX: Realistic synthetic dataset for demos
- PILOT: Production-ready config (no PII even with real institution LMS)
"""

import hashlib
import random
from datetime import datetime, timedelta
from typing import Literal

from pydantic import BaseModel


class SyntheticStudent(BaseModel):
    """Fake student for testing."""
    student_id: str  # e.g., "student_001"
    name: str  # e.g., "Alice Student"
    email: str  # e.g., "alice.student@example.edu"


class SyntheticSubmission(BaseModel):
    """Fake assignment submission for testing."""
    student_id_hash: str  # SHA256 hash - never raw ID
    course_id: str
    assessment_id: str
    assessment_type: Literal["assignment", "quiz", "exam", "project"]
    ai_used: bool
    ai_tool_category: str | None  # "llm", "code_gen", "search", etc.
    disclosure_text_hash: str | None
    timestamp_binned: str  # Hour-granularity for privacy


class SyntheticDataGenerator:
    """Generate synthetic data for testing without real PII."""

    def __init__(self, mode: Literal["LOCAL_DEV", "SANDBOX", "PILOT"] = "SANDBOX"):
        """Initialize generator with a data mode."""
        self.mode = mode
        self.ai_usage_rate = {
            "LOCAL_DEV": 0.3,     # 30% use AI in dev
            "SANDBOX": 0.35,       # 35% use AI in sandbox (realistic)
            "PILOT": 0.35          # 35% use AI in production
        }[mode]
        self.disclosure_rate = {
            "LOCAL_DEV": 0.85,     # 85% disclose if AI used
            "SANDBOX": 0.92,       # 92% disclose (realistic)
            "PILOT": 0.92          # 92% disclose
        }[mode]

    @staticmethod
    def hash_student_id(fake_student_id: str, course_id: str) -> str:
        """Hash fake student ID (even fake data gets hashed for privacy practice)."""
        combined = f"{fake_student_id}:{course_id}:salt"
        return hashlib.sha256(combined.encode()).hexdigest()

    @staticmethod
    def bin_timestamp_to_hour(dt: datetime) -> str:
        """Bin timestamp to hour granularity."""
        binned = dt.replace(minute=0, second=0, microsecond=0)
        return binned.isoformat() + "Z"

    @staticmethod
    def hash_disclosure(text: str) -> str:
        """Hash disclosure text (never store plaintext)."""
        return hashlib.sha256(text.encode()).hexdigest()

    def generate_students(self, count: int, course_id: str) -> list[SyntheticStudent]:
        """Generate fake students."""
        students = []
        for i in range(1, count + 1):
            students.append(SyntheticStudent(
                student_id=f"student_{i:03d}",
                name=f"Student {i}",
                email=f"student{i}@example.edu"
            ))
        return students

    def generate_submissions(
        self,
        students: list[SyntheticStudent],
        course_id: str,
        assessment_id: str,
        assessment_type: str = "assignment",
        num_days_ago: int = 0
    ) -> list[SyntheticSubmission]:
        """Generate fake submissions with realistic AI usage."""
        submissions = []
        base_time = datetime.utcnow() - timedelta(days=num_days_ago)

        ai_tools = ["llm", "code_gen", "search", "paraphrase"]
        disclosure_prompts = [
            "I used ChatGPT to brainstorm ideas.",
            "Used Claude for debugging.",
            "GitHub Copilot helped with implementation.",
            "Used AI to improve my writing."
        ]

        for student in students:
            # Random submission time within the day
            submission_time = base_time + timedelta(
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59)
            )

            # Determine if this student used AI (based on configured rate)
            ai_used = random.random() < self.ai_usage_rate

            # If AI used, determine if they disclosed
            disclosed = False
            disclosure_hash = None
            if ai_used:
                disclosed = random.random() < self.disclosure_rate
                if disclosed:
                    disclosure_hash = self.hash_disclosure(
                        random.choice(disclosure_prompts)
                    )

            # Generate submission record
            student_hash = self.hash_student_id(student.student_id, course_id)
            submissions.append(SyntheticSubmission(
                student_id_hash=student_hash,
                course_id=course_id,
                assessment_id=assessment_id,
                assessment_type=assessment_type,
                ai_used=ai_used,
                ai_tool_category=random.choice(ai_tools) if ai_used else None,
                disclosure_text_hash=disclosure_hash,
                timestamp_binned=self.bin_timestamp_to_hour(submission_time)
            ))

        return submissions


class AggregatedDashboardView:
    """Privacy-safe aggregated view (what dashboards show, never individual records)."""

    AGGREGATION_THRESHOLD = 5  # Hide counts if < 5

    @staticmethod
    def aggregate_submissions(submissions: list[SyntheticSubmission]) -> dict:
        """Aggregate submissions for dashboard display."""
        total = len(submissions)
        ai_used_count = sum(1 for s in submissions if s.ai_used)
        disclosed_count = sum(1 for s in submissions if s.disclosure_text_hash)

        # Hide counts if below threshold
        if ai_used_count < AggregatedDashboardView.AGGREGATION_THRESHOLD:
            ai_used_count = 0
            ai_pct = "< 5"
        else:
            ai_pct = f"{(ai_used_count / total * 100):.1f}%"

        if disclosed_count < AggregatedDashboardView.AGGREGATION_THRESHOLD:
            disclosed_count = 0
            disclosed_pct = "< 5"
        else:
            disclosed_pct = f"{(disclosed_count / total * 100):.1f}%"

        return {
            "total_submissions": total,
            "ai_used_count": ai_used_count,
            "ai_used_percentage": ai_pct,
            "disclosed_count": disclosed_count,
            "disclosed_percentage": disclosed_pct,
            "disclosure_rate_among_ai_users": (
                f"{(disclosed_count / ai_used_count * 100):.1f}%"
                if ai_used_count > 0 else "N/A"
            ),
            "threshold_applied": ai_used_count < AggregatedDashboardView.AGGREGATION_THRESHOLD,
            "note": "All student IDs are hashed. No individual records displayed."
        }


if __name__ == "__main__":
    # Example: Generate synthetic data for CS101
    generator = SyntheticDataGenerator(mode="SANDBOX")

    # Create 100 fake students
    students = generator.generate_students(count=100, course_id="CS101")
    print(f"Generated {len(students)} fake students")

    # Generate submissions for an assignment
    submissions = generator.generate_submissions(
        students=students,
        course_id="CS101",
        assessment_id="assign_01",
        assessment_type="assignment",
        num_days_ago=5
    )

    # Show aggregated view (what students/instructors see)
    agg = AggregatedDashboardView.aggregate_submissions(submissions)
    print("\n📊 Dashboard View (Aggregated - Privacy Safe):")
    for key, value in agg.items():
        print(f"  {key}: {value}")

    # Individual record example (never shown, only for logging)
    print("\n🔐 Individual Record (Stored Hashed, Never Displayed):")
    sample = submissions[0]
    print(f"  student_id_hash: {sample.student_id_hash[:16]}... (truncated)")
    print(f"  course_id: {sample.course_id}")
    print(f"  assessment_id: {sample.assessment_id}")
    print(f"  ai_used: {sample.ai_used}")
    print(f"  timestamp_binned: {sample.timestamp_binned} (hour-granular)")
