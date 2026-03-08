"""Tests for policy decision engine."""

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
    PolicyEvaluationContext,
)
from app.services.policy_decision_engine import PolicyDecisionEngine


def create_test_policy():
    """Create a test policy with one ALLOW rule."""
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

    disclosure = Obligation(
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
        obligations=[disclosure],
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

    return Policy(
        metadata=metadata,
        rules=[rule],
        policy_narrative=narrative,
    )


def test_policy_evaluation_allow():
    """Test evaluation where rule matches and allows."""
    policy = create_test_policy()
    engine = PolicyDecisionEngine()

    context = PolicyEvaluationContext(
        student_id_hash='student_123',
        course_id='CS101',
        assessment_id='assign_1',
        assessment_type='assignment',
        submission_time=datetime.utcnow(),
        ai_use_requested=True,
        role='student',
    )

    response = engine.evaluate(policy, context, 'submit_assignment')

    assert response.decision == 'ALLOW'
    assert response.confidence > 0
    assert len(response.obligations) > 0


def test_policy_evaluation_deny():
    """Test evaluation where rule doesn't match."""
    policy = create_test_policy()
    engine = PolicyDecisionEngine()

    context = PolicyEvaluationContext(
        student_id_hash='student_123',
        course_id='CS101',
        assessment_id='assign_1',
        assessment_type='exam',  # Rule is for 'assignment', not 'exam'
        submission_time=datetime.utcnow(),
        ai_use_requested=True,
        role='student',
    )

    response = engine.evaluate(policy, context, 'submit_assignment')

    # Should DENY because no rule matched
    assert response.decision == 'DENY'


def test_scope_matching():
    """Test that scope matching works correctly."""
    policy = create_test_policy()
    engine = PolicyDecisionEngine()

    # Test with matching assessment_type
    scope_with_assignment = Scope(
        assessment_type=['assignment'],
        role='student',
        submission_time=None,
        course_context=None,
        accessibility_accommodation=None,
    )

    context = PolicyEvaluationContext(
        student_id_hash='student_123',
        course_id='CS101',
        assessment_id='assign_1',
        assessment_type='assignment',
        submission_time=datetime.utcnow(),
        ai_use_requested=True,
        role='student',
    )

    # Should match
    assert engine._scope_matches(scope_with_assignment, context)

    # Test with non-matching assessment_type
    context_quiz = PolicyEvaluationContext(
        student_id_hash='student_123',
        course_id='CS101',
        assessment_id='quiz_1',
        assessment_type='quiz',
        submission_time=datetime.utcnow(),
        ai_use_requested=True,
        role='student',
    )

    # Should not match
    assert not engine._scope_matches(scope_with_assignment, context_quiz)


def test_rule_priority_ordering():
    """Test that rules are evaluated in priority order."""
    # Create policy with multiple rules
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

    # High priority rule (deny)
    deny_scope = Scope(
        assessment_type=['exam'],
        role='student',
        submission_time=None,
        course_context=None,
        accessibility_accommodation=None,
    )

    deny_rule = Rule(
        rule_id='deny_exams',
        name='No AI on exams',
        description='AI prohibited for exams',
        scope=deny_scope,
        conditions=Conditions(ai_use_requested=True, submission_method=None, prior_warnings=None),
        decision='DENY',
        obligations=[],
        priority=1,  # High priority
        effective_from=None,
        effective_until=None,
    )

    # Low priority rule (allow)
    allow_scope = Scope(
        assessment_type=['exam'],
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
        rule_id='allow_exams',
        name='Allow AI with disclosure',
        description='AI allowed for exams with disclosure',
        scope=allow_scope,
        conditions=Conditions(ai_use_requested=True, submission_method=None, prior_warnings=None),
        decision='ALLOW',
        obligations=[disclosure],
        priority=10,  # Low priority
        effective_from=None,
        effective_until=None,
    )

    narrative = PolicyNarrative(
        overview='Test policy',
        faq=[],
        exceptions='None',
        appeals_process='Contact dean',
    )

    policy = Policy(
        metadata=metadata,
        rules=[allow_rule, deny_rule],  # Order doesn't matter; engine sorts
        policy_narrative=narrative,
    )

    engine = PolicyDecisionEngine()
    context = PolicyEvaluationContext(
        student_id_hash='student_123',
        course_id='CS101',
        assessment_id='exam_1',
        assessment_type='exam',
        submission_time=datetime.utcnow(),
        ai_use_requested=True,
        role='student',
    )

    response = engine.evaluate(policy, context, 'submit_assignment')

    # With deny_wins strategy and conflict, should DENY
    assert response.trace.conflict_detected
    assert response.decision == 'DENY'
