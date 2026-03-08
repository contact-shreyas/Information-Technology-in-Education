"""Tests for privacy ledger service."""

from app.services.privacy_ledger import PrivacyLedgerService
from app.schemas.policy import LogAIUseRequest


def test_student_id_hashing():
    """Test that student IDs are correctly hashed."""
    student_id = 's12345'
    course_salt = 'CS101_2026_Spring'

    hash1 = PrivacyLedgerService.hash_student_id(student_id, course_salt)
    hash2 = PrivacyLedgerService.hash_student_id(student_id, course_salt)

    # Same inputs should produce same hash
    assert hash1 == hash2

    # Should be SHA256 (64 hex characters)
    assert len(hash1) == 64
    assert all(c in '0123456789abcdef' for c in hash1)


def test_student_id_hash_uniqueness():
    """Test that different students produce different hashes."""
    course_salt = 'CS101_2026_Spring'

    hash1 = PrivacyLedgerService.hash_student_id('s12345', course_salt)
    hash2 = PrivacyLedgerService.hash_student_id('s12346', course_salt)

    assert hash1 != hash2


def test_disclosure_text_hashing():
    """Test disclosure text hashing."""
    text1 = 'I used ChatGPT for brainstorming'
    text2 = 'I used Claude for code review'

    hash1 = PrivacyLedgerService.hash_disclosure_text(text1)
    hash2 = PrivacyLedgerService.hash_disclosure_text(text2)

    assert hash1 != hash2
    assert len(hash1) == 64


def test_timestamp_binning():
    """Test timestamp binning to hour granularity."""
    from datetime import datetime

    timestamp = datetime(2026, 1, 26, 14, 35, 42, 123456)
    binned = PrivacyLedgerService.bin_timestamp_to_hour(timestamp)

    # Should round down to the hour
    assert binned.year == 2026
    assert binned.month == 1
    assert binned.day == 26
    assert binned.hour == 14
    assert binned.minute == 0
    assert binned.second == 0
    assert binned.microsecond == 0


def test_logging_ai_use():
    """Test AI use logging."""
    service = PrivacyLedgerService()

    request = LogAIUseRequest(
        student_id_hash='hash_of_student',
        course_id='CS101',
        assessment_id='assign_1',
        assessment_type='assignment',
        ai_used=True,
        ai_tool_category='llm',
        logging_level='standard',
    )

    response = service.log_ai_use(request)

    assert response.logged is True
    assert response.logged_at is not None


def test_aggregate_computation():
    """Test aggregate computation with thresholding."""
    service = PrivacyLedgerService()

    # Below threshold (< 5)
    agg_below = service.compute_aggregate(
        course_id='CS101',
        assessment_id='assign_1',
        ai_used_count=2,
        ai_not_used_count=1,
        disclosed_count=2,
        threshold=5,
    )

    assert agg_below.hidden_due_to_threshold is True
    assert 'hidden for privacy' in agg_below.ai_use_summary

    # Above threshold
    agg_above = service.compute_aggregate(
        course_id='CS101',
        assessment_id='assign_2',
        ai_used_count=5,
        ai_not_used_count=10,
        disclosed_count=5,
        threshold=5,
    )

    assert agg_above.hidden_due_to_threshold is False
    assert '5+' in agg_above.ai_use_summary
