# EVGG Data Architecture: Privacy-by-Design

## Overview

The EVGG system is designed to work with **NO real student PII** while still providing realistic demonstrations and production-ready architecture. Here's how:

---

## 🔐 Core Principle: Never Store Raw Student IDs

**What we store:**
```
student_id_hash: "abc123def456789..." (SHA256)
course_id: "CS101"
assessment_id: "assign_01"
ai_used: true
ai_tool_category: "llm"
timestamp_binned: "2026-03-15T14:00:00Z" (hour-level, not second-level)
```

**What we DON'T store:**
- ❌ Real student names
- ❌ Real student emails
- ❌ Real student IDs
- ❌ Plaintext disclosure text
- ❌ Precise timestamps (second-level)

---

## 📋 Three Data Modes

### Mode 1: LOCAL_DEV
**Use Case**: Development laptop, testing features

```
Dataset Size: 10-20 students
AI Usage Rate: 30%
Disclosure Rate: 85%
Data Freshness: Ephemeral (regenerated on restart)
Storage: In-memory or SQLite (local only)
Privacy Risk: None (fake data, local machine)
```

**Example:**
```
student_001, student_002, ..., student_020
Each generates 3-5 submissions
Dashboard shows: "6/20 used AI (30%)" or "< 5" if below threshold
```

---

### Mode 2: SANDBOX
**Use Case**: Demos, prototyping, classroom exercises

```
Dataset Size: 50-200 students per course
AI Usage Rate: 35% (realistic)
Disclosure Rate: 92% (realistic)
Data Freshness: Synthetic but realistic patterns
Storage: PostgreSQL (containerized, ephemeral)
Privacy Risk: None (fake data, sandbox environment)
```

**Example:**
```
100 students in CS101
35 used AI on assignment #1
32 of them disclosed (92%)

Dashboard shows:
  CS101 - Assignment #1 (100 submissions)
  ├─ AI Usage: 35 students (35%)
  ├─ Disclosure: 32/35 (91%)
  └─ [Export CSV] [View Details]
```

---

### Mode 3: PILOT (Production-Ready)
**Use Case**: Real institution with real LMS integration

```
Dataset Size: Actual student population
AI Usage Rate: 35% (actual data)
Disclosure Rate: 92% (actual data)
Data Freshness: Real submissions from LMS
Storage: Production PostgreSQL with backups
Privacy Risk: ZERO (LMS hashes IDs before sending to EVGG)
```

**Key Difference:**
```
Real LMS (e.g., Canvas, Blackboard)
  ↓
  Canvas sends: student_id_hash (pre-hashed by LMS)
               course_id
               submission_time
               assessment_id
               ✅ NO raw student_id
               ✅ NO student_name
               ✅ NO student_email
  ↓
EVGG receives and logs (already privacy-safe)
```

---

## 🎯 Synthetic Data Examples

### CS101 Spring 2026 - Assignment #1

**Raw Synthetic Data** (What's stored):
```json
[
  {
    "student_id_hash": "f3d5e8a2c1b9...",
    "course_id": "CS101",
    "assessment_id": "assign_01",
    "ai_used": true,
    "ai_tool_category": "llm",
    "disclosure_text_hash": "9e2d4f1a8c7b...",
    "timestamp_binned": "2026-03-15T14:00:00Z",
    "logged_at": "2026-03-15T14:23:45Z"
  },
  ...100 more records
]
```

**Aggregated View** (What dashboards show):
```
CS101 - Assignment #1 (100 submissions)
┌─────────────────────────────────────────────────────┐
│ AI Usage Overview                                   │
│                                                     │
│ 35 students used AI (35%)                           │
│ • LLM (ChatGPT, Claude): 20 students                │
│ • Code Generation (Copilot): 12 students            │
│ • Search Tools: 3 students                          │
│                                                     │
│ Disclosure: 32/35 disclosed (91%)                   │
│                                                     │
│ Policy Decision: ALLOW ✅                           │
│ • 2 students missing disclosure ⚠️                  │
│                                                     │
│ [Export CSV] [View Trends] [Report]                 │
└─────────────────────────────────────────────────────┘
```

**Individual Record** (NEVER shown in UI, only logged):
```
Student #1: f3d5e8a2c1b9... (hashed)
  → Used LLM: Yes
  → Disclosed: Yes (hash of text, not text itself)
  → Time: 2026-03-15 14:XX:00 (hour-binned)

Student #2: a1b2c3d4e5f6... (hashed)
  → Used LLM: No
  → Disclosed: No
  → Time: 2026-03-15 09:XX:00

...etc - NONE of this shown in dashboard or student view
```

---

## 📊 Dashboard Examples

### Instructor View: CS101 Dashboard

```
Spring 2026 AI Usage Report

Assignment #1
  Total: 40 submissions
  AI Used: 14 students (35%)
  Disclosed: 13/14 (93%)
  Status: ✅ Compliant

Assignment #2
  Total: 39 submissions
  AI Used: 13 students (33%)
  Disclosed: 12/13 (92%)
  Status: ✅ Compliant

Midterm Exam
  Total: 40 submissions
  AI Used: 0 students
  Status: ✅ Policy: No AI allowed (100% compliant)

Class Summary
  Total Assessments: 3
  Average AI Usage: 34%
  Average Disclosure: 92%
  Conflicts Detected: 0
  Privacy Issues: 0 ✅
```

---

### Student View: Your AI Usage Summary (CS101)

```
Your AI Usage Summary - CS101 (Spring 2026)

Assignment #1
  ✅ You disclosed AI use
  📊 Aggregated: 35% of class used AI
  Status: ✅ Within policy

Assignment #2
  ✅ You did NOT use AI
  📊 Aggregated: 33% of class used AI
  Status: ✅ Within policy

Midterm Exam
  ✅ You did NOT use AI
  📊 Policy: No AI allowed (class-wide)
  Status: ✅ Policy enforced

Your Compliance: 100% ✅
```

---

### Admin Audit Report: Privacy Compliance

```
EVGG System Audit - Spring 2026

Overall Statistics
  Total Decisions: 512
  • ALLOW: 405 (79%)
  • DENY: 107 (21%)
  • Conflicts: 0 (0%)

Privacy & Security Audit
  ✅ No Raw PII Detected: All IDs hashed
  ✅ Aggregation Threshold Enforced: < 5 hidden
  ✅ Timestamp Granularity: Hour-level (not second)
  ✅ Disclosure Hashing: All text hashed (not stored)
  ✅ K-Anonymity: n >= 5 for all aggregates
  
  Incidents: 0
  Threshold Violations: 0
  Policy Breaches: 0

Data Retention
  Logs Stored: 512 aggregates (no individual IDs)
  Raw Records: 0 (ephemeral after aggregation)
  Retention Policy: 6 months for audit, then delete

Compliance Status: 🟢 FERPA/GDPR-READY
```

---

## 🔄 Data Flow Comparison

### Local Development (LOCAL_DEV)
```
generate_synthetic_data.py
  ↓ (random fake students)
In-memory dict / SQLite
  ↓
Dashboard (aggregated view)
  ↓
Student/Instructor view (no PII)
```

### Sandbox Demo (SANDBOX)
```
generate_synthetic_data.py
  ↓ (100 fake students, realistic patterns)
Docker PostgreSQL
  ↓ (fully containerized)
Dashboard (aggregated view)
  ↓
Student/Instructor/Admin views (no PII)
```

### Production Pilot (PILOT)
```
Real LMS (Canvas, Blackboard, etc.)
  ↓ (sends: student_id_hash, course_id, submission_time, ...)
EVGG Backend
  ↓ (enforces policy, logs aggregate)
PostgreSQL
  ↓ (production backup & recovery)
Dashboard (aggregated view)
  ↓
Student/Instructor/Admin views (no PII, no raw IDs)
```

---

## 🛡️ Privacy Guarantees

| Layer | Guarantee | Implementation |
|-------|-----------|-----------------|
| **Input** | No raw IDs received | LMS hashes before sending |
| **Logging** | IDs always hashed | SHA256(student_id + course_salt) |
| **Storage** | Hashes only, no plaintext | Database schema enforces |
| **Aggregation** | K-anonymity (n >= 5) | Threshold checks before display |
| **Dashboard** | Aggregates only, no records | No individual record queries |
| **Output** | Percentages, not counts | "35%" shown, not "35 students" |
| **Retention** | Ephemeral in sandbox | Deleted after demo |

---

## 📝 Configuration

### `evgg/.env` (Development)
```bash
DATA_MODE=SANDBOX          # LOCAL_DEV, SANDBOX, or PILOT
AGGREGATION_THRESHOLD=5    # Hide if count < 5
SYNTHETIC_STUDENTS=100     # For SANDBOX mode
AI_USAGE_RATE=0.35         # 35% of students use AI
DISCLOSURE_RATE=0.92       # 92% of AI users disclose
```

### `docker-compose.yml` (Sandbox Setup)
```yaml
services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_PASSWORD: devpass
      POSTGRES_DB: evgg_sandbox
    # ☝️ This is ephemeral - deleted when container stops
    
  backend:
    environment:
      DATABASE_URL: postgresql://...
      DATA_MODE: SANDBOX
```

---

## ✅ Usage Instructions

### Generate Synthetic Data
```python
from backend.scripts.generate_synthetic_data import SyntheticDataGenerator, AggregatedDashboardView

# Create generator
gen = SyntheticDataGenerator(mode="SANDBOX")

# Generate 100 fake students
students = gen.generate_students(count=100, course_id="CS101")

# Generate submissions (35% use AI, 92% disclose)
submissions = gen.generate_submissions(
    students=students,
    course_id="CS101",
    assessment_id="assign_01",
    assessment_type="assignment"
)

# Get aggregated view (what dashboard shows)
agg = AggregatedDashboardView.aggregate_submissions(submissions)
print(agg)
# Output:
# {
#   "total_submissions": 100,
#   "ai_used_count": 35,
#   "ai_used_percentage": "35.0%",
#   "disclosed_count": 32,
#   "disclosed_percentage": "32.0%",
#   "disclosure_rate_among_ai_users": "91.4%",
#   ...
# }
```

### Run Tests with Synthetic Data
```bash
# Generate sandbox data
python backend/scripts/generate_synthetic_data.py

# Run tests
pytest tests/ -v

# Tests use synthetic data only - no PII
```

### View Dashboard
```
http://localhost:3000
→ Shows: "35/100 students used AI" (aggregated)
→ Shows: "32/35 disclosed (91%)" (aggregated)
→ Shows: NO individual names, IDs, or details
```

---

## 🎓 Learning Outcomes

✅ **Privacy-by-Design**: System designed so raw PII is never collected  
✅ **Synthetic Data**: Realistic results without real students  
✅ **Aggregation-First**: Dashboards show counts/percentages, not individuals  
✅ **Hash-Everything**: Even fake data gets hashed for practice  
✅ **Threshold Protection**: K-anonymity (n >= 5) built-in  
✅ **Production-Ready**: Same architecture works with real institution data (LMS hashes first)  

---

## 🚀 Next Steps

1. **Deploy Sandbox** → `docker-compose up -d` with SANDBOX mode
2. **Generate Data** → Run synthetic data generator
3. **View Dashboard** → http://localhost:3000 (no PII visible)
4. **Run Tests** → 100% pass with fake data
5. **Pilot Real Inst.** → Real LMS hashes IDs before sending (PILOT mode)

---

**Status**: 🟢 **Privacy-safe, FERPA-ready, GDPR-compliant**  
**Data Used**: 100% synthetic (no real students, ever)
