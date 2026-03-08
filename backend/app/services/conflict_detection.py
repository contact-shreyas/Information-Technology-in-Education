"""Conflict detection for policies."""

from typing import Optional

from app.schemas.policy import Policy, Rule, Scope


class ConflictDetectionEngine:
    """Engine for detecting conflicts in policies."""

    def detect_conflicts(self, policy: Policy) -> list[dict]:
        """
        Detect conflicts in a policy.

        Returns list of conflict dictionaries with keys:
        - type: 'scope_overlap' | 'contradiction' | 'ambiguity'
        - rule_ids: list of conflicting rule_ids
        - description: human-readable description
        - severity: 'warning' | 'error'
        """
        conflicts: list[dict] = []

        # Check for rule_id uniqueness
        rule_ids = [r.rule_id for r in policy.rules]
        if len(rule_ids) != len(set(rule_ids)):
            conflicts.append({
                'type': 'duplicate_rule_id',
                'rule_ids': [rid for rid in rule_ids if rule_ids.count(rid) > 1],
                'description': 'Duplicate rule_id detected',
                'severity': 'error',
            })

        # Check for scope overlaps with contradictory decisions
        rules = policy.rules
        for i, rule_a in enumerate(rules):
            for rule_b in rules[i + 1 :]:
                if self._scopes_overlap(rule_a.scope, rule_b.scope):
                    if rule_a.decision != rule_b.decision:
                        # Rules have overlapping scopes but different decisions
                        conflicts.append({
                            'type': 'contradictory_decisions',
                            'rule_ids': [rule_a.rule_id, rule_b.rule_id],
                            'description': (
                                f'Rules {rule_a.rule_id} and {rule_b.rule_id} have '
                                f'overlapping scopes but contradictory decisions '
                                f'({rule_a.decision} vs {rule_b.decision})'
                            ),
                            'severity': 'warning',
                        })

        return conflicts

    def _scopes_overlap(self, scope_a: Scope, scope_b: Scope) -> bool:
        """Check if two scopes have overlapping coverage."""
        # Assessment type
        if not self._field_overlaps(scope_a.assessment_type, scope_b.assessment_type):
            return False

        # Role
        if not self._field_overlaps(scope_a.role, scope_b.role):
            return False

        # Other fields would follow similar logic
        # For simplicity, if core fields (assessment_type, role) overlap, scopes overlap

        return True

    def _field_overlaps(self, field_a, field_b) -> bool:
        """Check if two scope field values overlap."""
        # Wildcard always overlaps
        if field_a == '*' or field_b == '*':
            return True

        # Both None means they both apply to everything for that dimension
        if field_a is None and field_b is None:
            return True

        # Only one is None means one is universal for that dimension
        if field_a is None or field_b is None:
            return True

        # Both are specific values
        if isinstance(field_a, str) and isinstance(field_b, str):
            return field_a == field_b

        if isinstance(field_a, list) and isinstance(field_b, list):
            # Check if lists have any overlap
            return bool(set(field_a) & set(field_b))

        if isinstance(field_a, list) and isinstance(field_b, str):
            return field_b in field_a

        if isinstance(field_a, str) and isinstance(field_b, list):
            return field_a in field_b

        return False
