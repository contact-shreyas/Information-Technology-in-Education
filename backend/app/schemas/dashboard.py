"""Aggregated Dashboard Models and Response Schemas

These models show what's displayed to students, instructors, and admins.
Key principle: NO individual records, only aggregates and percentages.
"""

from typing import Optional
from pydantic import BaseModel, Field


# ============================================================================
# INSTRUCTOR DASHBOARD - Course-Level Aggregates
# ============================================================================

class AssessmentAggregate(BaseModel):
    """Aggregated stats for a single assessment (assignment, exam, etc.)."""
    
    assessment_id: str
    assessment_name: str
    assessment_type: str
    total_submissions: int
    ai_used_count: int
    ai_used_percentage: str  # e.g., "35%" or "< 5%"
    
    # Disclosure stats (only for assignments that allow AI)
    disclosure_count: Optional[int] = None
    disclosure_percentage: Optional[str] = None
    
    # AI tool breakdown (aggregated)
    ai_tools_breakdown: dict[str, int] = Field(default_factory=dict)
    # e.g., {"llm": 20, "code_gen": 12, "search": 3}
    
    policy_decision: str  # "ALLOW", "DENY", "REQUIRE_JUSTIFICATION"
    conflicts_detected: int = 0
    compliance_status: str  # "✅ Compliant", "⚠️ Review", "❌ Non-compliant"
    
    # Privacy note
    aggregation_threshold: int = 5
    note: str = "All student IDs are hashed. No individual records displayed."


class CourseAggregateResponse(BaseModel):
    """Instructor dashboard: entire course summary."""
    
    course_id: str
    semester: str  # e.g., "Spring 2026"
    assessments: list[AssessmentAggregate]
    
    # Course-level stats
    total_submissions: int
    average_ai_usage: str  # e.g., "34.5%"
    average_disclosure: str  # e.g., "91.8%"
    
    compliance_summary: dict = Field(
        default_factory=lambda: {
            "compliant": 0,
            "needs_review": 0,
            "non_compliant": 0
        }
    )
    
    privacy_audit: dict = Field(
        default_factory=lambda: {
            "pii_incidents": 0,
            "threshold_violations": 0,
            "aggregation_enforced": True
        }
    )


# ============================================================================
# STUDENT DASHBOARD - Personal Summary (Still Aggregated)
# ============================================================================

class StudentAssessmentView(BaseModel):
    """What a student sees about their own submission."""
    
    assessment_id: str
    assessment_name: str
    assessment_type: str
    
    # Student's own status
    student_ai_used: bool
    student_disclosed: Optional[bool] = None
    policy_status: str  # "✅ Within policy", "❌ Not allowed", "⚠️ Needs disclosure"
    
    # Aggregated class stats (NO individual names)
    class_total_submissions: int
    class_ai_used_count: int  # Or "< 5" if below threshold
    class_ai_used_percentage: str  # e.g., "35%"
    class_disclosure_rate: str  # e.g., "91%"
    
    # Policy info
    policy_allows_ai: bool
    policy_requires_disclosure: bool
    policy_notes: str


class StudentDashboardResponse(BaseModel):
    """Student dashboard: personal submission history."""
    
    student_id_hash_truncated: str  # e.g., "abc123..." for student's own verification
    course_id: str
    semester: str
    
    assessments: list[StudentAssessmentView]
    
    # Personal compliance
    personal_compliance_rate: str  # e.g., "100%"
    personal_disclosure_rate: str  # e.g., "95%"
    
    warnings: list[str] = Field(default_factory=list)
    # e.g., ["Assignment #3 missing disclosure"]


# ============================================================================
# ADMIN DASHBOARD - System-Wide Audit
# ============================================================================

class AggregateAIUsageReport(BaseModel):
    """System-wide AI usage statistics."""
    
    course_id: str
    assessment_type: str  # "assignment", "exam", "quiz"
    
    total_assessments: int
    total_submissions: int
    
    ai_usage_count: int
    ai_usage_percentage: str
    
    disclosure_count: int
    disclosure_percentage: str
    
    # Breakdown by tool
    ai_tools: dict[str, int] = Field(
        default_factory=dict,
        description="Count by tool, hidden if < threshold"
    )


class ComplianceReport(BaseModel):
    """Course-level policy compliance."""
    
    course_id: str
    semester: str
    
    total_decisions: int
    # "ALLOW", "DENY", "REQUIRE_JUSTIFICATION"
    decision_breakdown: dict = Field(
        default_factory=lambda: {
            "ALLOW": 0,
            "DENY": 0,
            "REQUIRE_JUSTIFICATION": 0
        }
    )
    
    conflicts_detected: int
    threshold_violations: int
    
    policy_breaches: int


class PrivacyAuditReport(BaseModel):
    """Privacy/security audit."""
    
    audit_date: str
    
    # Privacy metrics
    raw_pii_incidents: int  # Should be 0
    aggregation_threshold_enforced: bool  # Should be True
    k_anonymity_maintained: bool  # Should be True (n >= 5)
    
    # Timestamp binning
    precise_timestamps_logged: int  # Should be 0 (all hour-binned)
    plaintext_disclosures_stored: int  # Should be 0 (all hashed)
    
    # Compliance
    ferpa_compliant: bool = True
    gdpr_compliant: bool = True
    
    incidents: list[str] = Field(
        default_factory=list,
        description="Any privacy incidents (should be empty)"
    )


class AdminDashboardResponse(BaseModel):
    """Admin dashboard: system-wide view."""
    
    # System overview
    total_courses: int
    total_submissions: int
    date_range: str  # e.g., "Jan 1 - Mar 15, 2026"
    
    # Aggregate reports
    ai_usage_reports: list[AggregateAIUsageReport]
    compliance_reports: list[ComplianceReport]
    privacy_audit: PrivacyAuditReport
    
    # System health
    health_checks: dict = Field(
        default_factory=lambda: {
            "database": "✅",
            "policy_engine": "✅",
            "privacy_ledger": "✅",
            "dashboard_cache": "✅"
        }
    )


# ============================================================================
# PUBLIC API RESPONSE (No PII, Only Aggregates)
# ============================================================================

class PublicPolicyComplianceView(BaseModel):
    """Public (anonymized) policy compliance view."""
    
    course_id: str
    assessment_id: str
    assessment_type: str
    
    total_submissions: int
    ai_usage_percentage: str  # e.g., "35%" or "< 5%"
    disclosure_percentage: str  # Only if AI allowed
    policy_decision: str
    compliance_status: str
    
    note: str = "Aggregated data only. No individual student identifiers included."


# ============================================================================
# EXAMPLES
# ============================================================================

if __name__ == "__main__":
    # Example 1: Instructor sees course aggregate
    instructor_view = CourseAggregateResponse(
        course_id="CS101",
        semester="Spring 2026",
        assessments=[
            AssessmentAggregate(
                assessment_id="assign_01",
                assessment_name="Assignment #1",
                assessment_type="assignment",
                total_submissions=100,
                ai_used_count=35,
                ai_used_percentage="35%",
                disclosure_count=32,
                disclosure_percentage="32%",
                ai_tools_breakdown={"llm": 20, "code_gen": 12, "search": 3},
                policy_decision="ALLOW",
                compliance_status="✅ Compliant"
            ),
            AssessmentAggregate(
                assessment_id="exam_01",
                assessment_name="Midterm Exam",
                assessment_type="exam",
                total_submissions=100,
                ai_used_count=0,
                ai_used_percentage="0%",
                policy_decision="DENY",
                compliance_status="✅ Compliant"
            )
        ],
        total_submissions=200,
        average_ai_usage="17.5%",
        average_disclosure="91%",
        compliance_summary={
            "compliant": 2,
            "needs_review": 0,
            "non_compliant": 0
        },
        privacy_audit={
            "pii_incidents": 0,
            "threshold_violations": 0,
            "aggregation_enforced": True
        }
    )
    
    print("📊 Instructor Dashboard")
    print(f"Course: {instructor_view.course_id}")
    print(f"Total Submissions: {instructor_view.total_submissions}")
    print(f"Average AI Usage: {instructor_view.average_ai_usage}")
    print("\nAssessments:")
    for a in instructor_view.assessments:
        print(f"  {a.assessment_name}: {a.ai_used_percentage} AI, {a.compliance_status}")
    
    # Example 2: Student sees personal + aggregated view
    student_view = StudentDashboardResponse(
        student_id_hash_truncated="abc123...",
        course_id="CS101",
        semester="Spring 2026",
        assessments=[
            StudentAssessmentView(
                assessment_id="assign_01",
                assessment_name="Assignment #1",
                assessment_type="assignment",
                student_ai_used=True,
                student_disclosed=True,
                policy_status="✅ Within policy",
                class_total_submissions=100,
                class_ai_used_count=35,
                class_ai_used_percentage="35%",
                class_disclosure_rate="91%",
                policy_allows_ai=True,
                policy_requires_disclosure=True,
                policy_notes="Brainstorming allowed with disclosure"
            )
        ],
        personal_compliance_rate="100%",
        personal_disclosure_rate="100%"
    )
    
    print("\n👤 Student Dashboard")
    print(f"Course: {student_view.course_id}")
    print(f"Personal Compliance: {student_view.personal_compliance_rate}")
    for a in student_view.assessments:
        print(f"\n  {a.assessment_name}")
        print(f"    You used AI: {a.student_ai_used}")
        print(f"    You disclosed: {a.student_disclosed}")
        print(f"    Class aggregate: {a.class_ai_used_percentage} used AI")
        print(f"    Status: {a.policy_status}")
    
    # Example 3: Admin sees system-wide audit
    admin_view = AdminDashboardResponse(
        total_courses=5,
        total_submissions=2500,
        date_range="Jan 1 - Mar 15, 2026",
        ai_usage_reports=[
            AggregateAIUsageReport(
                course_id="CS101",
                assessment_type="assignment",
                total_assessments=6,
                total_submissions=600,
                ai_usage_count=210,
                ai_usage_percentage="35%",
                disclosure_count=193,
                disclosure_percentage="32%",
                ai_tools={"llm": 120, "code_gen": 70, "search": 20}
            )
        ],
        compliance_reports=[
            ComplianceReport(
                course_id="CS101",
                semester="Spring 2026",
                total_decisions=152,
                decision_breakdown={"ALLOW": 120, "DENY": 32, "REQUIRE_JUSTIFICATION": 0},
                conflicts_detected=0,
                threshold_violations=0,
                policy_breaches=0
            )
        ],
        privacy_audit=PrivacyAuditReport(
            audit_date="2026-03-15",
            raw_pii_incidents=0,
            aggregation_threshold_enforced=True,
            k_anonymity_maintained=True,
            precise_timestamps_logged=0,
            plaintext_disclosures_stored=0
        )
    )
    
    print("\n🔐 Admin Audit Dashboard")
    print(f"Courses: {admin_view.total_courses}")
    print(f"Total Submissions: {admin_view.total_submissions}")
    print(f"PII Incidents: {admin_view.privacy_audit.raw_pii_incidents} (should be 0)")
    print(f"FERPA Compliant: {admin_view.privacy_audit.ferpa_compliant}")
