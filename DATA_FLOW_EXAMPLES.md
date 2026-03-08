# 📊 EVGG Data Flow & Examples

## System Overview Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           EVGG DATA FLOW                                    │
└─────────────────────────────────────────────────────────────────────────────┘

SCENARIO 1: STUDENT SUBMITS ASSIGNMENT WITH AI
═════════════════════════════════════════════════════════════════════════════

1. Student Submission
   ┌─────────────────────────────────┐
   │ Arjun (real student)            │
   │ CS101 - Assignment #1           │
   │ "Used ChatGPT for brainstorming"│
   │ [Submit]                        │
   └─────────────────────────────────┘
           ↓
2. Canvas/Blackboard LMS (First Defense: Hashing)
   ┌────────────────────────────────────────────────────────────┐
   │ Canvas has: Arjun, ARN0012345, arjun@edu.com             │
   │ Canvas sends to EVGG:                                    │
   │   student_id_hash: "abc123def456" ← HASHED BY CANVAS    │
   │   course_id: "CS101"                                     │
   │   assessment_id: "assign_01"                             │
   │   ai_used: true                                          │
   │   submission_time: 2026-03-15T14:23:45Z                 │
   │ ✅ Arjun's name/email NOT sent                           │
   └────────────────────────────────────────────────────────────┘
           ↓
3. EVGG Backend: Policy Evaluation
   ┌────────────────────────────────────────────────────────────┐
   │ Policy Engine: "Can student use AI on assignments?"      │
   │ Rule: allow_brainstorm_assignments                       │
   │ Result:                                                   │
   │   Decision: ALLOW ✅                                     │
   │   Obligations: [disclosure, logging]                    │
   └────────────────────────────────────────────────────────────┘
           ↓
4. Privacy Ledger: Hashing + Binning (Second Defense)
   ┌────────────────────────────────────────────────────────────┐
   │ Logged Record:                                            │
   │   student_id_hash: "abc123def456..."  (already hashed)   │
   │   course_id: "CS101"                                     │
   │   assessment_id: "assign_01"                             │
   │   ai_used: true                                          │
   │   ai_tool_category: "llm"                                │
   │   disclosure_text_hash: "9e2d4f1a8c7b..." ← HASHED      │
   │   timestamp_binned: "2026-03-15T14:00Z" ← HOUR ONLY     │
   │ ✅ No raw student ID, no plaintext disclosure           │
   └────────────────────────────────────────────────────────────┘
           ↓
5. Aggregation (Third Defense: K-Anonymity)
   ┌────────────────────────────────────────────────────────────┐
   │ 100 students submitted CS101 Assignment #1               │
   │ AI usage: [true, false, true, true, false, ...]         │
   │ Aggregate: 35/100 used AI                                │
   │ If count < 5: HIDE the count                            │
   │                                                           │
   │ Stored Aggregate:                                        │
   │   assessment_id: "assign_01"                             │
   │   total_submissions: 100                                 │
   │   ai_used_count: 35                                      │
   │   ai_used_percentage: "35%"                              │
   │   disclosed_count: 32                                    │
   │ ✅ No individual records accessible                      │
   └────────────────────────────────────────────────────────────┘
           ↓
6. Dashboard Responses (Fourth Defense: Aggregates Only)
   ┌────────────────────────────────────────────────────────────┐
   │ Instructor sees:                                         │
   │   "35% of CS101 students used AI on Assignment #1"      │
   │                                                          │
   │ Arjun sees:                                             │
   │   "You used AI ✅"                                       │
   │   "32/35 of classmates disclosed (91%)"                │
   │   ✅ No name of who used what, just aggregates          │
   │                                                          │
   │ Admin sees:                                             │
   │   "CS101: 152 decisions, 0 PII incidents"               │
   │   ✅ System audit, not individual records               │
   └────────────────────────────────────────────────────────────┘


SCENARIO 2: STUDENT TRIES EXAM WITH AI (DENIED)
═════════════════════════════════════════════════════════════════════════════

1. Student Submission
   ┌─────────────────────────────────┐
   │ Priya (real student)            │
   │ CS101 - Midterm Exam            │
   │ Tries to use ChatGPT            │
   │ [Submit]                        │
   └─────────────────────────────────┘
           ↓
2. LMS Hashing + EVGG Receives
   ┌────────────────────────────────────────────────────────────┐
   │ LMS sends:                                                │
   │   student_id_hash: "def789abc..." ← HASHED BY LMS       │
   │   course_id: "CS101"                                     │
   │   assessment_id: "exam_01"                               │
   │   assessment_type: "exam"                                │
   │   ai_used: true                                          │
   └────────────────────────────────────────────────────────────┘
           ↓
3. Policy Evaluation
   ┌────────────────────────────────────────────────────────────┐
   │ Policy Engine: "Can student use AI on exams?"            │
   │ Rule: deny_ai_on_exams                                   │
   │ Result:                                                   │
   │   Decision: DENY ❌                                      │
   │   Submission blocked                                     │
   └────────────────────────────────────────────────────────────┘
           ↓
4. Privacy Ledger (Still Logged for Audit)
   ┌────────────────────────────────────────────────────────────┐
   │ Logged Record:                                            │
   │   student_id_hash: "def789abc..."  (hashed)             │
   │   course_id: "CS101"                                     │
   │   assessment_id: "exam_01"                               │
   │   assessment_type: "exam"                                │
   │   ai_used: true                                          │
   │   policy_decision: "DENY"                                │
   │   timestamp_binned: "2026-03-15T14:00Z" ← HOUR ONLY     │
   │ ✅ Logged for compliance audit (no PII)                 │
   └────────────────────────────────────────────────────────────┘
           ↓
5. Student Sees
   ┌────────────────────────────────────────────────────────────┐
   │ Dashboard:                                                │
   │   "Midterm Exam: AI not allowed ❌"                      │
   │   "Submission blocked"                                   │
   │   "All 40 students: 0 AI usage (100% policy compliant)"  │
   │ ✅ Individual rejection logged, but only aggregates shown│
   └────────────────────────────────────────────────────────────┘


SCENARIO 3: PRIVACY AUDIT (ADMIN VIEW)
═════════════════════════════════════════════════════════════════════════════

1. Admin Queries System
   ┌─────────────────────────────────┐
   │ Dean wants compliance report    │
   │ "Show me all CS101 submissions" │
   └─────────────────────────────────┘
           ↓
2. Database Contains (Hashed + Aggregated)
   ┌────────────────────────────────────────────────────────────┐
   │ CS101 Raw Logs (NEVER QUERIED INDIVIDUALLY):             │
   │   {student_id_hash: "abc123...", ai_used: true, ...}    │
   │   {student_id_hash: "def456...", ai_used: false, ...}   │
   │   {student_id_hash: "ghi789...", ai_used: true, ...}    │
   │   ... 152 more records                                   │
   │                                                           │
   │ CS101 Aggregates (WHAT ADMIN SEES):                      │
   │   total_submissions: 152                                 │
   │   ai_used_count: 50 (if >= 5, else hide)               │
   │   policy_decisions: {ALLOW: 120, DENY: 32}             │
   │   conflicts_detected: 0                                 │
   │   pii_incidents: 0                                      │
   └────────────────────────────────────────────────────────────┘
           ↓
3. Admin Report (Aggregates Only)
   ┌────────────────────────────────────────────────────────────┐
   │ CS101 Compliance Report - Spring 2026                    │
   │                                                           │
   │ Total Submissions: 152                                   │
   │ AI Usage: 33% (aggregate only - "50/152")              │
   │ Disclosure Rate: 91% (aggregate only)                   │
   │ Policy Compliance: 100% ✅                              │
   │                                                          │
   │ Privacy Audit:                                          │
   │   ✅ No raw student IDs in logs                         │
   │   ✅ All IDs hashed (SHA256)                            │
   │   ✅ No plaintext data stored                           │
   │   ✅ K-anonymity enforced (n >= 5)                      │
   │   ✅ FERPA/GDPR compliant                               │
   │                                                          │
   │ Note: Individual student names/IDs intentionally hidden  │
   └────────────────────────────────────────────────────────────┘


DATA TRANSFORMATION EXAMPLE
═════════════════════════════════════════════════════════════════════════════

Input: Real Student
  Name: Arjun Patel
  ID: ARN0012345
  Email: arjun.patel@college.edu
  Course: CS101
  Disclosure: "I used ChatGPT to brainstorm ideas for the algorithm"

        ↓ LMS Hashing (First Layer)

Intermediate: Hashed by LMS
  student_id_hash: "abc123def456789abc123def456789" (SHA256)
  Name: NOT sent ✅
  Email: NOT sent ✅
  Course: "CS101"
  Disclosure: Sent as plaintext (will be hashed by EVGG)

        ↓ EVGG Privacy Ledger (Second Layer)

Stored: Hashed + Binned
  student_id_hash: "abc123def456789abc123def456789" (already hashed)
  course_id: "CS101"
  assessment_id: "assign_01"
  ai_used: true
  ai_tool_category: "llm"
  disclosure_text_hash: "9e2d4f1a8c7b3a2d5c1f6e9a7b4c" (SHA256)
  timestamp_binned: "2026-03-15T14:00:00Z" (hour-level)

        ↓ Aggregation (Third Layer)

Aggregated: Never Individual
  assessment_id: "assign_01"
  total_submissions: 100
  ai_used_count: 35
  ai_used_percentage: "35%"
  disclosed_count: 32
  disclosed_percentage: "32%"
  
        ↓ Dashboard (Final Output)

Displayed: ONLY Aggregates
  "35 out of 100 students used AI (35%)"
  "32 out of 35 disclosed (91%)"
  "Arjun's name: NOT shown"
  "Arjun's hash: NOT shown"
  "Class aggregates: SHOWN ✅"


POLICY EVALUATION EXAMPLES
═════════════════════════════════════════════════════════════════════════════

Example 1: Assignment with AI Allowed & Disclosure Required

Request:
  {
    "policy_id": "CS101_2026_Spring",
    "context": {
      "student_id_hash": "abc123...",
      "course_id": "CS101",
      "assessment_id": "assign_01",
      "assessment_type": "assignment",
      "ai_use_requested": true
    }
  }

Response:
  {
    "decision": "ALLOW",
    "confidence": 1.0,
    "obligations": [
      {
        "type": "disclosure",
        "required": true,
        "prompt": "Describe your AI tool use"
      },
      {
        "type": "logging",
        "required": true,
        "level": "standard"
      }
    ]
  }


Example 2: Exam with No AI Allowed

Request:
  {
    "policy_id": "CS101_2026_Spring",
    "context": {
      "student_id_hash": "def456...",
      "course_id": "CS101",
      "assessment_id": "exam_01",
      "assessment_type": "exam",
      "ai_use_requested": true
    }
  }

Response:
  {
    "decision": "DENY",
    "confidence": 1.0,
    "reason": "Policy prohibits AI on exams"
  }


Example 3: Quiz with Conditional AI (Accessibility Exception)

Request:
  {
    "policy_id": "CS101_2026_Spring",
    "context": {
      "student_id_hash": "ghi789...",
      "course_id": "CS101",
      "assessment_id": "quiz_02",
      "assessment_type": "quiz",
      "ai_use_requested": true,
      "accessibility_accommodation": true
    }
  }

Response:
  {
    "decision": "ALLOW",
    "confidence": 1.0,
    "reason": "Accessibility accommodation granted",
    "obligations": [
      {
        "type": "notification",
        "recipient": "instructor",
        "message": "Student used AI with accommodation approval"
      }
    ]
  }


DASHBOARD OUTPUT EXAMPLES
═════════════════════════════════════════════════════════════════════════════

Instructor Dashboard - Raw Data in UI

CS101 AI Usage Summary (Spring 2026)

┌─────────────────────────────────────────────────────────────┐
│ Assignment #1 (40 submissions)                             │
│   Total: 40                                                 │
│   AI Used: 14 students (35%)                               │
│   Disclosed: 13/14 (93%)                                   │
│   Status: ✅ Policy Compliant                              │
│                                                            │
│ Quiz #2 (39 submissions)                                  │
│   Total: 39                                                │
│   AI Used: [hidden due to k-anonymity: n=2 < 5]           │
│   Disclosed: [hidden]                                      │
│   Status: ⚠️ Below threshold                              │
│                                                            │
│ Midterm Exam (40 submissions)                             │
│   Total: 40                                                │
│   AI Used: 0 students (0%)                                │
│   Status: ✅ Policy Compliant                              │
└─────────────────────────────────────────────────────────────┘


Student Dashboard - What Arjun Sees

Your AI Usage Summary - CS101

┌─────────────────────────────────────────────────────────────┐
│ Assignment #1:                                              │
│   ✅ You used AI and disclosed                              │
│   📊 Class: 14/40 used AI (35%)                            │
│                                                            │
│ Quiz #2:                                                   │
│   ✅ You didn't use AI                                      │
│   📊 Class: [Data hidden - low participation]              │
│                                                            │
│ Midterm Exam:                                              │
│   ✅ You didn't use AI                                      │
│   📊 Class: 0/40 used AI (0% - policy enforced)           │
│                                                            │
│ Your Compliance: 100% ✅                                   │
└─────────────────────────────────────────────────────────────┘


Admin Dashboard - Audit View

EVGG System Audit - Spring 2026

┌─────────────────────────────────────────────────────────────┐
│ CS101:                                                      │
│   Total Decisions: 152                                      │
│   ALLOW: 120 (79%)                                          │
│   DENY: 32 (21%)                                            │
│   Conflicts: 0                                              │
│                                                            │
│ Privacy Status: 🟢 COMPLIANT                               │
│   ✅ Raw PII: 0 incidents                                  │
│   ✅ Hashing: 152/152 records hashed                       │
│   ✅ K-anonymity: Enforced (threshold: 5)                  │
│   ✅ FERPA: Compliant                                      │
│   ✅ GDPR: Compliant                                       │
│                                                            │
│ Incident Log: 0 incidents                                  │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔑 Key Points

1. **Three Layers of Privacy Protection**
   - Layer 1: LMS hashing before sending
   - Layer 2: EVGG hashing + binning (storage)
   - Layer 3: Aggregation + k-anonymity (display)

2. **Never Store Raw Data**
   - Student names: ❌
   - Student emails: ❌
   - Student IDs: ❌
   - Plaintext disclosure: ❌

3. **Always Aggregate Before Display**
   - "35 students used AI" ✅
   - "Student X used AI" ❌

4. **Same Architecture Works For**
   - Development (fake data locally)
   - Sandbox (fake data, realistic patterns)
   - Production (real data, pre-hashed by LMS)

---

**Privacy Status**: 🟢 **FERPA/GDPR READY - NO PII EVER STORED**
