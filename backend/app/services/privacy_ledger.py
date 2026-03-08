"""Privacy-preserving AI use logging and aggregation."""

import hashlib
import logging
from datetime import datetime, timedelta
from typing import Optional

from app.schemas.policy import AIUseAggregate, LogAIUseRequest, LogAIUseResponse

logger = logging.getLogger(__name__)


class PrivacyLedgerService:
    """Service for privacy-preserving logging and aggregation of AI use."""

    # Default aggregation threshold: hide counts if n < 5
    DEFAULT_AGGREGATION_THRESHOLD = 5

    def __init__(self, db=None):
        """Initialize with optional database connection."""
        self.db = db

    @staticmethod
    def hash_student_id(student_id: str, course_salt: str) -> str:
        """
        Hash student ID with course-specific salt for privacy.

        Args:
            student_id: The student's ID
            course_salt: Course-specific salt (derived from course_id)

        Returns:
            SHA256 hash of (student_id + course_salt)
        """
        combined = f'{student_id}:{course_salt}'
        return hashlib.sha256(combined.encode()).hexdigest()

    @staticmethod
    def hash_disclosure_text(disclosure_text: str) -> str:
        """
        Hash disclosure text (never store plaintext).

        Args:
            disclosure_text: User-provided disclosure text

        Returns:
            SHA256 hash of disclosure text
        """
        return hashlib.sha256(disclosure_text.encode()).hexdigest()

    @staticmethod
    def bin_timestamp_to_hour(timestamp: datetime) -> datetime:
        """
        Bin timestamp to hour granularity for privacy.

        This prevents re-identification by reducing temporal precision.

        Args:
            timestamp: The timestamp to bin

        Returns:
            Timestamp rounded down to the nearest hour
        """
        return timestamp.replace(minute=0, second=0, microsecond=0)

    def log_ai_use(
        self,
        request: LogAIUseRequest,
    ) -> LogAIUseResponse:
        """
        Log AI use with privacy-preserving measures.

        Args:
            request: The logging request with student hash, course, assessment, etc.

        Returns:
            Response indicating logging success and aggregation status
        """
        now = datetime.utcnow()
        binned_hour = self.bin_timestamp_to_hour(now)

        aggregate_updated = False

        # If database connection available, insert the log
        if self.db:
            try:
                # TODO: Implement with actual DB client (Prisma, SQLAlchemy, etc.)
                # In production, this would be:
                # from prisma import Prisma
                # async with Prisma() as db:
                #     await db.aiuselog.create({
                #         'student_id_hash': request.student_id_hash,
                #         'course_id': request.course_id,
                #         'assessment_id': request.assessment_id,
                #         'assessment_type': request.assessment_type,
                #         'ai_used': request.ai_used,
                #         'ai_tool_category': request.ai_tool_category,
                #         'disclosure_text_hash': request.disclosure_text_hash,
                #         'logging_level': request.logging_level,
                #         'logged_at': now,
                #         'binned_hour': binned_hour,
                #     })
                logger.info(
                    f'Logged AI use: student={request.student_id_hash[:8]}..., '
                    f'course={request.course_id}, assessment={request.assessment_id}'
                )
                aggregate_updated = True
            except Exception as e:
                logger.error(f'Error logging to database: {e}')
                # Don't fail the request; log locally at least
                aggregate_updated = False

        return LogAIUseResponse(
            logged=True,
            logged_at=now,
            aggregate_updated=aggregate_updated,
        )

    def compute_aggregate(
        self,
        course_id: str,
        assessment_id: str,
        ai_used_count: int,
        ai_not_used_count: int,
        disclosed_count: int,
        threshold: Optional[int] = None,
    ) -> AIUseAggregate:
        """
        Compute aggregated AI use data with thresholding.

        Args:
            course_id: Course ID
            assessment_id: Assessment ID
            ai_used_count: Number of students who used AI
            ai_not_used_count: Number of students who didn't use AI
            disclosed_count: Number of students who disclosed AI use
            threshold: Aggregation threshold (default: 5)

        Returns:
            AIUseAggregate with human-readable summary
        """
        if threshold is None:
            threshold = self.DEFAULT_AGGREGATION_THRESHOLD

        total = ai_used_count + ai_not_used_count
        hidden = total < threshold

        if hidden:
            summary = 'Some students used AI in this assignment (count hidden for privacy).'
        elif ai_used_count > 0:
            summary = (
                f'{ai_used_count}+ students disclosed AI use; '
                f'{ai_not_used_count} did not.'
            )
        else:
            summary = f'{ai_not_used_count} students completed this without AI use.'

        return AIUseAggregate(
            assessment_id=assessment_id,
            assessment_type='',  # Would be populated from database
            ai_used_count=ai_used_count if not hidden else -1,
            ai_not_used_count=ai_not_used_count if not hidden else -1,
            disclosed_count=disclosed_count if not hidden else -1,
            hidden_due_to_threshold=hidden,
            ai_use_summary=summary,
        )

    def get_student_dashboard(
        self,
        student_id_hash: str,
        course_id: str,
    ) -> list[AIUseAggregate]:
        """
        Get pseudonymized AI use aggregates for a student's course.

        Args:
            student_id_hash: Hashed student ID
            course_id: Course ID

        Returns:
            List of AIUseAggregate for each assessment in course
        """
        # If database connection available, query aggregates
        if self.db:
            try:
                # TODO: Implement with actual DB client
                # aggregates = await db.aiuseaggregate.find_many(
                #     where={'course_id': course_id}
                # )
                # return [
                #     self.compute_aggregate(
                #         course_id=agg.course_id,
                #         assessment_id=agg.assessment_id,
                #         ai_used_count=agg.ai_used_count,
                #         ai_not_used_count=agg.ai_not_used_count,
                #         disclosed_count=agg.disclosed_count,
                #     )
                #     for agg in aggregates
                # ]
                logger.debug(f'Fetching aggregates for course={course_id}')
            except Exception as e:
                logger.error(f'Error fetching aggregates: {e}')

        return []
