"""Tests for conflict detection engine."""

from datetime import datetime

from app.schemas.policy import (
    Policy,
    PolicyMetadata,
    PolicyNarrative,
    Rule,
    Scope,
    Conditions,
    Obligation,
    DisclosureObligation,
)
from app.services.conflict_detection import ConflictDetectionEngine


def test_no_conflicts_in_valid_policy():
    """Test that valid policies report no conflicts."""
    metadata = PolicyMetadata(
        policy_id='CS101_2026_Spring',
        institution='University of Chennai',
        course_id='CS101',
        term='2026_Spring',
        version='1.0.0',
        author='prof@university.edu',
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        description='AI use policy',
        conflict_strategy='deny_wins',
    )

    scope = Scope(
        assessment_type=['assignment'],
        role='student',
        submission_time=None,
        course_context=None,
        accessibility_accommodation=None,
    )

    disclosure = Obligation(
        type='disclosure',
        description='Disclose',
        required=True,
        details=DisclosureObligation(
            prompt='Describe',
            field_name='disclosure',
            visible_to_instructor=True,
        ),
    )

    rule = Rule(
        rule_id='rule_1',
        name='Allow AI',
        description='Allow AI with disclosure',
        scope=scope,
        conditions=Conditions(ai_use_requested=True, submission_method=None, prior_warnings=None),
        decision='ALLOW',
        obligations=[disclosure],
        priority=1,
        effective_from=None,
        effective_until=None,
    )

    narrative = PolicyNarrative(
        overview='Test',
        faq=[],
        exceptions='None',
        appeals_process='Contact dean',
    )

    policy = Policy(
        metadata=metadata,
        rules=[rule],
        policy_narrative=narrative,
    )

    engine = ConflictDetectionEngine()
    conflicts = engine.detect_conflicts(policy)

    assert len(conflicts) == 0


def test_detects_overlapping_contradictory_rules():
    """Test detection of overlapping scopes with contradictory decisions."""
    metadata = PolicyMetadata(
        policy_id='CS101_2026_Spring',
        institution='University of Chennai',
        course_id='CS101',
        term='2026_Spring',
        version='1.0.0',
        author='prof@university.edu',
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        description='AI use policy',
        conflict_strategy='deny_wins',
    )

    scope = Scope(
        assessment_type=['assignment'],
        role='student',
        submission_time=None,
        course_context=None,
        accessibility_accommodation=None,
    )

    disclosure = Obligation(
        type='disclosure',
        description='Disclose',
        required=True,
        details=DisclosureObligation(
            prompt='Describe',
            field_name='disclosure',
            visible_to_instructor=True,
        ),
    )

    allow_rule = Rule(
        rule_id='allow_rule',
        name='Allow AI',
        description='Allow AI',
        scope=scope,
        conditions=Conditions(ai_use_requested=True, submission_method=None, prior_warnings=None),
        decision='ALLOW',
        obligations=[disclosure],
        priority=1,
        effective_from=None,
        effective_until=None,
    )

    deny_rule = Rule(
        rule_id='deny_rule',
        name='Deny AI',
        description='Deny AI',
        scope=scope,
        conditions=Conditions(ai_use_requested=True, submission_method=None, prior_warnings=None),
        decision='DENY',
        obligations=[],
        priority=2,
        effective_from=None,
        effective_until=None,
    )

    narrative = PolicyNarrative(
        overview='Test',
        faq=[],
        exceptions='None',
        appeals_process='Contact dean',
    )

    policy = Policy(
        metadata=metadata,
        rules=[allow_rule, deny_rule],
        policy_narrative=narrative,
    )

    engine = ConflictDetectionEngine()
    conflicts = engine.detect_conflicts(policy)

    # Should detect contradiction
    assert len(conflicts) > 0
    assert any(c['type'] == 'contradictory_decisions' for c in conflicts)
