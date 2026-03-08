"""Audit logging API endpoints: /api/v1/audit/*"""

import logging
from datetime import datetime

from fastapi import APIRouter, HTTPException, status

from app.schemas.policy import AIUseAggregate, LogAIUseRequest, LogAIUseResponse
from app.services.privacy_ledger import PrivacyLedgerService

logger = logging.getLogger(__name__)

router = APIRouter()
privacy_service = PrivacyLedgerService()


@router.post(
    '/log',
    response_model=LogAIUseResponse,
    status_code=status.HTTP_201_CREATED,
    summary='Log AI use (privacy-safe)',
    description=(
        'Record a student AI-use event without storing PII. '
        'Use a hashed student ID and the course/assessment context. '
        'The system stores only aggregates and privacy-safe metadata.'
    ),
    response_description='Logging result and timestamp',
)
async def log_ai_use(request: LogAIUseRequest) -> LogAIUseResponse:
    """
    Log AI use with privacy protection.

    Use this when a student submits work and you need a privacy-safe audit trail.
    You must send a hashed student ID (no plaintext IDs).
    """
    try:
        response = privacy_service.log_ai_use(request)
        return response
    except Exception as e:
        logger.exception('Error logging AI use')
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 'LOGGING_ERROR', 'message': str(e)},
        )


@router.get(
    '/student-dashboard/{student_id_hash}/{course_id}',
    summary='Student AI-use summary (aggregated)',
    description=(
        'Returns privacy-safe aggregates for a student’s course. '
        'If the count is below the threshold (default 5), the value is hidden.'
    ),
    response_description='List of AI-use aggregates per assessment',
)
async def get_student_dashboard(
    student_id_hash: str, course_id: str
) -> list[AIUseAggregate]:
    """
    Get aggregated AI-use data for one student’s course.

    Returns only privacy-safe counts (no PII, no raw identifiers).
    """
    try:
        aggregates = privacy_service.get_student_dashboard(student_id_hash, course_id)
        return aggregates
    except Exception as e:
        logger.exception('Error fetching student dashboard')
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 'INTERNAL_ERROR', 'message': str(e)},
        )


@router.post(
    '/hash-student-id',
    summary='Hash a student ID (utility)',
    description=(
        'Utility endpoint for integrations/tests. '
        'Returns a SHA256 hash of (student_id + course_id).'
    ),
    response_description='Hashed student ID',
)
async def hash_student_id(student_id: str, course_id: str) -> dict:
    """
    Utility endpoint to hash a student ID (for testing/integration).
    """
    hashed = PrivacyLedgerService.hash_student_id(student_id, course_id)
    return {'student_id_hash': hashed}
