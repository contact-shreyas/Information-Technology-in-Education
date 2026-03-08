"""Tests for policy schema validation."""

import pytest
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


def test_valid_policy():
    """Test validation of a well-formed policy."""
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

    conditions = Conditions(
        ai_use_requested=True,
        submission_method=None,
        prior_warnings=None,
    )

    disclosure_obligation = Obligation(
        type='disclosure',
        description='Disclose AI use',
        required=True,
        details=DisclosureObligation(
            prompt='Describe your AI use',
            field_name='ai_disclosure',
            visible_to_instructor=True,
        ),
    )

    rule = Rule(
        rule_id='rule_1',
        name='Allow AI with disclosure',
        description='Students may use AI if they disclose',
        scope=scope,
        conditions=conditions,
        decision='ALLOW',
        obligations=[disclosure_obligation],
        priority=1,
        effective_from=None,
        effective_until=None,
    )

    narrative = PolicyNarrative(
        overview='AI allowed with disclosure',
        faq=[],
        exceptions='None',
        appeals_process='Contact dean',
    )

    policy = Policy(
        metadata=metadata,
        rules=[rule],
        policy_narrative=narrative,
    )

    assert policy.metadata.policy_id == 'CS101_2026_Spring'
    assert len(policy.rules) == 1


def test_policy_without_rules_fails():
    """Test that policy without rules is invalid."""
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

    narrative = PolicyNarrative(
        overview='AI allowed with disclosure',
        faq=[],
        exceptions='None',
        appeals_process='Contact dean',
    )

    with pytest.raises(ValueError):
        Policy(
            metadata=metadata,
            rules=[],
            policy_narrative=narrative,
        )


def test_allow_rule_requires_obligations():
    """Test that ALLOW rules must have obligations."""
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

    conditions = Conditions(
        ai_use_requested=True,
        submission_method=None,
        prior_warnings=None,
    )

    # ALLOW rule without obligations - should fail
    rule = Rule(
        rule_id='rule_1',
        name='Bad rule',
        description='ALLOW without obligations',
        scope=scope,
        conditions=conditions,
        decision='ALLOW',
        obligations=[],  # This should cause validation to fail
        priority=1,
        effective_from=None,
        effective_until=None,
    )

    narrative = PolicyNarrative(
        overview='AI allowed',
        faq=[],
        exceptions='None',
        appeals_process='Contact dean',
    )

    with pytest.raises(ValueError):
        Policy(
            metadata=metadata,
            rules=[rule],
            policy_narrative=narrative,
        )
