"""Pydantic models for policy schema."""

from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, field_validator


class Scope(BaseModel):
    """Rule scope definition."""

    assessment_type: Optional[list[str] | str] = Field(None)
    role: Optional[Literal['student', 'instructor', 'admin', '*']] = Field(None)
    submission_time: Optional[Literal['before_deadline', 'after_deadline']] = Field(None)
    course_context: Optional[Literal['in_class', 'take_home']] = Field(None)
    accessibility_accommodation: Optional[bool] = Field(None)


class Conditions(BaseModel):
    """Rule conditions."""

    ai_use_requested: Optional[bool] = Field(None)
    submission_method: Optional[Literal['text', 'code', 'mixed']] = Field(None)
    prior_warnings: Optional[int] = Field(None)

    @field_validator('prior_warnings')
    @classmethod
    def validate_prior_warnings(cls, v: Optional[int]) -> Optional[int]:
        """Ensure prior_warnings is non-negative."""
        if v is not None and v < 0:
            raise ValueError('prior_warnings must be non-negative')
        return v


class DisclosureObligation(BaseModel):
    """Disclosure obligation details."""

    prompt: str
    field_name: str
    visible_to_instructor: bool


class LoggingObligation(BaseModel):
    """Logging obligation details."""

    level: Literal['standard', 'high']
    metadata_fields: list[str]


class NotificationObligation(BaseModel):
    """Notification obligation details."""

    recipient: Literal['student', 'instructor', 'admin']
    message: str
    delay_seconds: int = Field(ge=0)


class ReviewObligation(BaseModel):
    """Review obligation details."""

    escalate_to: str
    urgency: Literal['low', 'medium', 'high']


class Obligation(BaseModel):
    """Obligation applied when a rule allows an action."""

    type: Literal['disclosure', 'logging', 'notification', 'review']
    description: str
    required: bool
    details: DisclosureObligation | LoggingObligation | NotificationObligation | ReviewObligation


class Rule(BaseModel):
    """Policy rule."""

    rule_id: str
    name: str
    description: str
    scope: Scope
    conditions: Conditions
    decision: Literal['ALLOW', 'DENY', 'REQUIRE_JUSTIFICATION', 'ALLOW_OVERRIDE']
    obligations: list[Obligation]
    priority: int
    effective_from: Optional[datetime] = Field(None)
    effective_until: Optional[datetime] = Field(None)


class FAQItem(BaseModel):
    """FAQ item in policy narrative."""

    question: str
    answer: str
    source_rule_ids: list[str]


class PolicyNarrative(BaseModel):
    """Narrative section of policy."""

    overview: str
    faq: list[FAQItem]
    exceptions: str
    appeals_process: str


class PolicyMetadata(BaseModel):
    """Policy metadata."""

    policy_id: str
    institution: str
    course_id: str
    term: str
    version: str
    author: str
    created_at: datetime
    updated_at: datetime
    description: str
    conflict_strategy: Literal['deny_wins', 'allow_wins', 'escalate_to_human']


class Policy(BaseModel):
    """Full policy document."""

    metadata: PolicyMetadata
    rules: list[Rule] = Field(min_length=1)
    policy_narrative: PolicyNarrative

    @field_validator('rules')
    @classmethod
    def validate_rule_ids_unique(cls, rules: list[Rule]) -> list[Rule]:
        """Ensure rule_ids are unique within policy."""
        rule_ids = [r.rule_id for r in rules]
        if len(rule_ids) != len(set(rule_ids)):
            raise ValueError('rule_id must be unique within policy')
        return rules

    @field_validator('rules')
    @classmethod
    def validate_allow_rules_have_obligations(cls, rules: list[Rule]) -> list[Rule]:
        """If decision == ALLOW, at least one obligation required."""
        for rule in rules:
            if rule.decision == 'ALLOW' and len(rule.obligations) == 0:
                raise ValueError(
                    f'Rule {rule.rule_id} with decision=ALLOW must have at least one obligation'
                )
        return rules


class PolicyEvaluationContext(BaseModel):
    """Context for policy evaluation."""

    student_id_hash: str
    course_id: str
    assessment_id: str
    assessment_type: Literal['assignment', 'exam', 'project', 'quiz', 'other']
    submission_time: datetime
    ai_use_requested: bool
    ai_model: Optional[str] = Field(None)
    role: Literal['student', 'instructor', 'admin']
    prior_violations: Optional[int] = Field(None, ge=0)
    accessibility_accommodation: Optional[bool] = Field(None)


class PolicyEvaluationRequest(BaseModel):
    """Request for policy evaluation."""

    policy_id: str
    context: PolicyEvaluationContext
    action: str


class MatchedRule(BaseModel):
    """Information about a matched rule in trace."""

    rule_id: str
    matched: bool
    reason: Optional[str] = Field(None)


class ConflictDetails(BaseModel):
    """Details about conflicts in policy evaluation."""

    conflicting_rules: list[str]
    resolution_applied: str


class PolicyDecisionTrace(BaseModel):
    """Trace of policy evaluation."""

    evaluated_at: datetime
    policy_version: str
    matched_rules: list[MatchedRule]
    conflict_detected: bool
    conflict_details: Optional[ConflictDetails] = Field(None)


class PolicyEvaluationResponse(BaseModel):
    """Response from policy evaluation."""

    decision: Literal['ALLOW', 'DENY', 'REQUIRE_JUSTIFICATION']
    confidence: float = Field(ge=0, le=1)
    obligations: list[Obligation]
    trace: PolicyDecisionTrace
    error: Optional[dict[str, str]] = Field(None)


class Citation(BaseModel):
    """Citation in RAG response."""

    clause_id: str
    quoted_text: str
    verified: bool
    source_rule_id: str


class VerificationScores(BaseModel):
    """Verification scores for RAG response."""

    citation_correctness: float = Field(ge=0, le=1)
    entailment_consistency: float = Field(ge=0, le=1)
    overall_confidence: float = Field(ge=0, le=1)


class PolicyQARequest(BaseModel):
    """Request for policy Q&A."""

    question: str
    policy_id: str
    context: Optional[dict[str, str]] = Field(None)


class PolicyQAResponse(BaseModel):
    """Response from policy Q&A."""

    answer: str
    citations: list[Citation]
    verification_scores: VerificationScores
    uncertainty_label: Optional[str] = Field(None)
    followup_action: Optional[Literal['none', 'escalate_to_human', 'contact_admin']] = Field(None)
    generated_at: datetime
    model_used: str


class LogAIUseRequest(BaseModel):
    """Request to log AI use."""

    student_id_hash: str
    course_id: str
    assessment_id: str
    assessment_type: str
    ai_used: bool
    ai_tool_category: Optional[Literal['llm', 'code_gen', 'search', 'other']] = Field(None)
    disclosure_text_hash: Optional[str] = Field(None)
    logging_level: Literal['standard', 'high']


class LogAIUseResponse(BaseModel):
    """Response from logging AI use."""

    logged: bool
    logged_at: datetime
    aggregate_updated: bool


class AIUseAggregate(BaseModel):
    """Aggregated AI use data."""

    assessment_id: str
    assessment_type: str
    ai_used_count: int
    ai_not_used_count: int
    disclosed_count: int
    hidden_due_to_threshold: bool
    ai_use_summary: str
