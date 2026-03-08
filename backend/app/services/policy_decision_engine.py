"""Core policy decision function and rule evaluation logic."""

from datetime import datetime
from typing import Optional

from app.schemas.policy import (
    Conditions,
    ConflictDetails,
    MatchedRule,
    Obligation,
    Policy,
    PolicyDecisionTrace,
    PolicyEvaluationContext,
    PolicyEvaluationResponse,
    Rule,
    Scope,
)


class PolicyDecisionEngine:
    """Engine for evaluating policies against requests."""

    def evaluate(
        self,
        policy: Policy,
        context: PolicyEvaluationContext,
        action: str,
    ) -> PolicyEvaluationResponse:
        """
        Evaluate a policy against a request context and action.

        Args:
            policy: The policy to evaluate
            context: The evaluation context (student, course, assessment, etc.)
            action: The action being requested (e.g., 'submit_assignment')

        Returns:
            PolicyEvaluationResponse with decision, obligations, and trace
        """
        matched_rules: list[tuple[Rule, bool]] = []
        current_time = datetime.utcnow()

        # Filter and evaluate all rules
        for rule in sorted(policy.rules, key=lambda r: r.priority):
            # Check if rule is in effect (handle both naive and timezone-aware datetimes)
            if rule.effective_from:
                rule_from = rule.effective_from.replace(tzinfo=None) if rule.effective_from.tzinfo else rule.effective_from
                if rule_from > current_time:
                    continue
            if rule.effective_until:
                rule_until = rule.effective_until.replace(tzinfo=None) if rule.effective_until.tzinfo else rule.effective_until
                if rule_until < current_time:
                    continue

            # Check if rule matches context
            matches = self._rule_matches(rule, context, action)
            matched_rules.append((rule, matches))

        # Collect all matching rules
        allowing_rules = [r for r, m in matched_rules if m and r.decision == 'ALLOW']
        denying_rules = [r for r, m in matched_rules if m and r.decision == 'DENY']
        requiring_justification_rules = [
            r for r, m in matched_rules if m and r.decision == 'REQUIRE_JUSTIFICATION'
        ]

        # Detect conflicts
        conflict_details: Optional[ConflictDetails] = None
        if allowing_rules and denying_rules:
            conflict_details = ConflictDetails(
                conflicting_rules=[r.rule_id for r in allowing_rules + denying_rules],
                resolution_applied=f"Applied {policy.metadata.conflict_strategy} strategy",
            )

        # Determine final decision based on conflict_strategy
        if allowing_rules and denying_rules:
            if policy.metadata.conflict_strategy == 'deny_wins':
                decision = 'DENY'
            elif policy.metadata.conflict_strategy == 'allow_wins':
                decision = 'ALLOW'
            else:  # escalate_to_human
                decision = 'REQUIRE_JUSTIFICATION'
        elif denying_rules:
            decision = 'DENY'
        elif allowing_rules:
            decision = 'ALLOW'
        elif requiring_justification_rules:
            decision = 'REQUIRE_JUSTIFICATION'
        else:
            # No rules matched; default to DENY
            decision = 'DENY'

        # Collect obligations from matching ALLOW rules
        obligations: list[Obligation] = []
        if decision == 'ALLOW':
            for rule in allowing_rules:
                obligations.extend(rule.obligations)

        # Build trace
        trace = PolicyDecisionTrace(
            evaluated_at=current_time,
            policy_version=policy.metadata.version,
            matched_rules=[
                MatchedRule(rule_id=r.rule_id, matched=m) for r, m in matched_rules
            ],
            conflict_detected=bool(conflict_details),
            conflict_details=conflict_details,
        )

        # Compute confidence
        confidence = 1.0 if not conflict_details else 0.8

        return PolicyEvaluationResponse(
            decision=decision,
            confidence=confidence,
            obligations=obligations,
            trace=trace,
        )

    def _rule_matches(
        self,
        rule: Rule,
        context: PolicyEvaluationContext,
        action: str,
    ) -> bool:
        """Check if a rule's scope and conditions match the given context."""
        # Check scope
        if not self._scope_matches(rule.scope, context):
            return False

        # Check conditions
        if not self._conditions_match(rule.conditions, context):
            return False

        return True

    def _scope_matches(self, scope: Scope, context: PolicyEvaluationContext) -> bool:
        """Check if scope conditions match context."""
        # Assessment type
        if scope.assessment_type is not None and scope.assessment_type != '*':
            if isinstance(scope.assessment_type, str):
                if context.assessment_type != scope.assessment_type:
                    return False
            elif isinstance(scope.assessment_type, list):
                if context.assessment_type not in scope.assessment_type:
                    return False

        # Role
        if scope.role is not None and scope.role != '*':
            if context.role != scope.role:
                return False

        # Submission time (before/after deadline)
        # Note: simplified - in real implementation, compare with actual deadline
        if scope.submission_time is not None:
            # This would require assessment deadline info in context
            # For now, always match
            pass

        # Course context (in-class vs take-home)
        # Would require additional context info
        # For now, always match
        if scope.course_context is not None:
            pass

        # Accessibility accommodation
        if scope.accessibility_accommodation is not None:
            if context.accessibility_accommodation != scope.accessibility_accommodation:
                return False

        return True

    def _conditions_match(self, conditions: Conditions, context: PolicyEvaluationContext) -> bool:
        """Check if condition requirements match context."""
        # AI use requested
        if conditions.ai_use_requested is not None:
            if context.ai_use_requested != conditions.ai_use_requested:
                return False

        # Submission method
        # Would require submission content analysis
        # For now, always match
        if conditions.submission_method is not None:
            pass

        # Prior warnings
        if conditions.prior_warnings is not None:
            prior = context.prior_violations or 0
            if prior <= conditions.prior_warnings:
                return False

        return True
