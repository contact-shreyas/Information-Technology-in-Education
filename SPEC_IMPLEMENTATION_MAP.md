# EVGG Spec ↔ Implementation Map

**Purpose**: Map specification requirements to implementation status. Used to track completeness during Phase 2.

## A. POLICY SCHEMA & VALIDATION

### Spec Requirements
- JSON/YAML policy format with metadata, rules, obligations, narrative
- Validation via Zod (TS) / Pydantic (Python)
- Fields: policy_id, institution, course_id, term, version, author, created_at, updated_at, description, conflict_strategy
- Rules: rule_id, name, description, scope (assessment_type, role, submission_time, course_context, accessibility_accommodation)
- Conditions: ai_use_requested, submission_method, prior_warnings
- Decision: ALLOW | DENY | REQUIRE_JUSTIFICATION | ALLOW_OVERRIDE
- Obligations: type (disclosure | logging | notification | review) with detailed config

### Current Implementation Status
- ❌ Missing: Zod schema for policies
- ❌ Missing: Pydantic schema for policies
- ❌ Missing: Policy JSON/YAML parser
- ❌ Missing: Validation rules (policy_id uniqueness, rule_id uniqueness, obligation requirements)

**Priority**: HIGH - Foundation for all other features

---

## B. POLICY DECISION FUNCTION

### Spec Requirements
```
f(policy: Policy, context: Context, action: string) → (decision, obligations, trace)
```
- Input: policy object, context (student_id_hash, course_id, assessment_id, assessment_type, submission_time, ai_use_requested, role, prior_violations, accessibility_accommodation), action
- Output: decision (ALLOW | DENY | REQUIRE_JUSTIFICATION), obligations[], trace (evaluated_at, policy_version, matched_rules, conflict_detected, conflict_details)
- Behavior: Evaluate all rules in priority order; detect conflicts; apply conflict_strategy (deny_wins | allow_wins | escalate_to_human)
- Latency SLA: p50 <50ms, p99 <200ms

### Current Implementation Status
- ❌ Missing: Core decision function logic
- ❌ Missing: Rule evaluation engine
- ❌ Missing: Conflict detection (scope overlap, contradiction detection)
- ❌ Missing: Obligation derivation
- ❌ Missing: Trace generation

**Priority**: CRITICAL - Core business logic

---

## C. ENFORCEMENT MIDDLEWARE API

### Spec Requirements
- **Endpoint**: `POST /api/v1/policy/evaluate`
  - Request: policy_id, context, action
  - Response: decision, confidence (0-1), obligations, trace, error
  - Error codes: POLICY_NOT_FOUND (404), INVALID_CONTEXT (400), CONFLICT_UNRESOLVED (409), INTERNAL_ERROR (500)
  - Latency SLA: p50 <50ms, p99 <200ms

- **Endpoint**: `POST /api/v1/policy/ask`
  - Request: question, policy_id, context (optional)
  - Response: answer, citations[], verification_scores (citation_correctness, entailment_consistency, overall_confidence), uncertainty_label, followup_action, generated_at, model_used
  - Latency SLA: p50 <1s, p99 <2s

- **Endpoint**: `POST /api/v1/audit/log`
  - Request: student_id_hash, course_id, assessment_id, assessment_type, ai_used, ai_tool_category, disclosure_text_hash, logging_level
  - Response: logged, logged_at, aggregate_updated
  - Privacy: Zero PII, timestamps binned to 1-hour granularity, per-course salt for hashing

### Current Implementation Status
- ❌ Missing: `/api/v1/policy/evaluate` endpoint
- ❌ Missing: `/api/v1/policy/ask` endpoint (RAG service)
- ❌ Missing: `/api/v1/audit/log` endpoint
- ❌ Missing: Request/response validation schemas
- ❌ Missing: Error handling and status codes
- ❌ Missing: Latency monitoring/instrumentation

**Priority**: HIGH - User-facing API surface

---

## D. POLICY COMPILER

### Spec Requirements
- Input: YAML policy document
- Output: JSON schema (D1), Rego rules (D2), conflict report (D3)
- Process: Parse YAML → Validate schema → Detect conflicts → Generate Rego → Generate JSON schema
- Conflict detection: Scope overlap, contradictory decisions, rule priority ordering
- Output format: CompilationResult { policy_json, rego_rules, conflicts, status }

### Current Implementation Status
- ❌ Missing: PolicyCompiler class
- ❌ Missing: YAML parsing
- ❌ Missing: Conflict detection algorithm (_detect_conflicts, _scope_overlap)
- ❌ Missing: Rego generation (_generate_rego, _rule_to_rego)
- ❌ Missing: CLI/API for compilation

**Priority**: HIGH - Required for policy deployment pipeline

---

## E. VERIFIED RAG PIPELINE

### Spec Requirements
- **Stage 1: Retrieve** - Fetch relevant policy clauses via semantic search
- **Stage 2: Generate** - LLM generates answer based on retrieved clauses
- **Stage 3: Citation Verification** - Check if cited clauses exist in sources; verify quotes are verbatim (within edit distance)
- **Stage 4: Entailment Checking** - Use NLI model (e.g., DeBERTa-large-MNLI) to verify answer is entailed by retrieved clauses
- **Stage 5: Uncertainty Labeling** - Compute avg citation score & avg entailment score; flag if either <0.8 (citations) or <0.7 (entailment)
- Return: answer, citations[], verification_scores (citation_correctness, entailment_consistency, overall_confidence), uncertainty_label, followup_action

### Current Implementation Status
- ❌ Missing: VerifiedRAGService class
- ❌ Missing: Clause retrieval logic
- ❌ Missing: Answer generation (LLM integration)
- ❌ Missing: Citation verification logic
- ❌ Missing: Entailment checking (NLI model integration)
- ❌ Missing: Uncertainty labeling logic

**Priority**: MEDIUM - For policy Q&A feature (not core enforcement)

---

## F. PRIVACY LEDGER AGGREGATION

### Spec Requirements
- **Raw Logging**: student_id_hash (SHA256), course_id, assessment_id, assessment_type, ai_used (bool), ai_tool_category, disclosure_text_hash, logging_level
- **Aggregation**: Group by (course_id, assessment_id); compute ai_yes_count, ai_no_count, disclosed_count
- **Thresholding**: Hide counts if n < k (default k=5)
- **Timestamps**: Bin to 1-hour granularity; per-course salt for student_id_hash
- **No PII**: Never store plaintext disclosure text, student ID, names, or other identifiers
- **Student Dashboard**: Query returns pseudonymized aggregates + summary string (e.g., "5+ students used AI")

### Current Implementation Status
- ❌ Missing: AIUseLog schema (Prisma/SQLAlchemy)
- ❌ Missing: AIUseAggregate schema
- ❌ Missing: Privacy Ledger Service (update_aggregates, get_student_dashboard)
- ❌ Missing: Student ID hashing utility (SHA256 + per-course salt)
- ❌ Missing: Timestamp binning logic
- ❌ Missing: Aggregation threshold enforcement

**Priority**: HIGH - Core privacy/transparency feature

---

## G. DATABASE SCHEMA (Prisma)

### Spec Requirements
- Policy table: policy_id, institution, course_id, term, version, author, created_at, updated_at, description, conflict_strategy, rules_json, rego_rules, compiled_at
- Rule table (or embedded in Policy.rules_json): rule_id, policy_id, name, description, scope_json, conditions_json, decision, obligations_json, priority, effective_from, effective_until
- AIUseLog table: student_id_hash, course_id, assessment_id, assessment_type, ai_used, ai_tool_category, disclosure_text_hash, logging_level, logged_at, binned_hour
- AIUseAggregate table: course_id, assessment_id, ai_used_count, ai_not_used_count, disclosed_count, hidden_due_to_threshold, updated_at, aggregation_version
- PolicyDecisionTrace table: trace_id, policy_id, context_json, decision, confidence, matched_rules_json, conflict_details_json, evaluated_at

### Current Implementation Status
- ❌ Missing: Prisma schema file
- ❌ Missing: Migration scripts
- ❌ Missing: Database initialization script

**Priority**: CRITICAL - Prerequisite for all features

---

## H. TESTS

### Spec Requirements
- **TypeScript/Vitest**:
  - Policy compiler: valid/invalid YAML, conflict detection, Rego generation
  - Decision function: rule matching, conflict resolution, obligation derivation
  - Request validation: Zod schemas for all API requests
  - Privacy hashing: student_id_hash generation, uniqueness
  - API integration: E2E flow from policy load → evaluation → logging

- **Python/Pytest**:
  - Policy validation: Pydantic schema validation
  - Verified RAG: citation matching, entailment scoring, uncertainty labeling
  - Privacy ledger: hashing, binning, aggregation thresholds
  - Evaluation scripts: scenario runner, metric computation

### Current Implementation Status
- ❌ Missing: Vitest configuration and test files
- ❌ Missing: Pytest configuration and test files
- ❌ Missing: Scenario database (50+ synthetic cases with gold-standard decisions)
- ❌ Missing: Integration test harness

**Priority**: HIGH - Required for validation and regression testing

---

## I. DOCKER & INFRASTRUCTURE

### Spec Requirements
- **docker-compose.yml**: postgres:15-alpine, elasticsearch:8.10.0 (optional), redis:7-alpine, backend service, frontend service
- **Backend Dockerfile**: Python 3.11, pip dependencies from requirements.txt
- **Frontend Dockerfile**: Node 20, pnpm, build to Next.js
- **.env.example**: DATABASE_URL, OPENAI_API_KEY, ELASTICSEARCH_URL, JWT_SECRET, NEXT_PUBLIC_API_URL, NEXT_PUBLIC_LMS_API_URL
- **Startup**: `docker-compose up` initializes database, runs migrations, starts all services

### Current Implementation Status
- ❌ Missing: docker-compose.yml
- ❌ Missing: Dockerfile.backend
- ❌ Missing: Dockerfile.frontend
- ❌ Missing: .env.example
- ❌ Missing: db init script

**Priority**: HIGH - Required for "one command" startup

---

## J. BUILD & DEVELOPMENT TOOLING

### Spec Requirements
- **Node Stack**: pnpm, TypeScript (strict), Next.js 14, React, Prisma, ESLint (strict), Prettier, Vitest, React Testing Library
- **Python Stack**: Python 3.11, pytest, Pydantic, FastAPI (implied by /api/v1/* structure)
- **Config**: tsconfig.json (strict mode), .eslintrc, .prettierrc, pyproject.toml / requirements.txt
- **Scripts**: pnpm install, pnpm lint, pnpm test, pnpm dev, python -m pytest

### Current Implementation Status
- ❌ Missing: package.json (frontend + backend)
- ❌ Missing: tsconfig.json, .eslintrc, .prettierrc
- ❌ Missing: pyproject.toml / requirements.txt
- ❌ Missing: pnpm-lock.yaml
- ❌ Missing: Build scripts

**Priority**: CRITICAL - Prerequisite for all dev work

---

## K. DOCUMENTATION

### Spec Requirements
- README_START_HERE.md: Quick-start, run instructions, key files
- Quickstart section: 8-step process (environment setup, infrastructure, load policies, start servers, test API, test RAG, run tests, deploy)
- Key files reference: policies/cs101_spring_2026.yaml, backend/app/services/enforcement_engine.py, etc.
- Common workflows: Add policy, query programmatically, monitor logs
- Troubleshooting table

### Current Implementation Status
- ❌ Missing: README_START_HERE.md
- ❌ Missing: QUICKSTART.md
- ❌ Missing: API documentation
- ❌ Missing: Deployment guide

**Priority**: MEDIUM - Important for usability but can be added after core code works

---

## L. EXAMPLE POLICIES & SCENARIOS

### Spec Requirements
- Example policy: cs101_spring_2026.yaml (JSON schema)
- 50+ policy Q&A pairs (benchmark for RAG evaluation)
- 100+ synthetic student/instructor actions with gold-standard decisions (scenario database)
- Baseline comparisons: PDF-only, keyword search, naive RAG, policy-as-code

### Current Implementation Status
- ❌ Missing: Example policies
- ❌ Missing: Scenario database
- ❌ Missing: Evaluation benchmark

**Priority**: MEDIUM - For evaluation but not MVP functionality

---

## IMPLEMENTATION PRIORITY ORDER

**PHASE 2A (Critical Foundation)**:
1. Database schema (Prisma) + migrations
2. TypeScript configuration (tsconfig, ESLint, Prettier)
3. Python configuration (pyproject.toml, pytest)
4. Package.json + environment setup
5. Policy schema (Zod + Pydantic)

**PHASE 2B (Core Enforcement)**:
6. Policy decision function + rule evaluation
7. Conflict detection engine
8. Policy compiler
9. `/api/v1/policy/evaluate` endpoint
10. `/api/v1/audit/log` endpoint + Privacy Ledger

**PHASE 2C (RAG & Additional Features)**:
11. Verified RAG pipeline skeleton
12. `/api/v1/policy/ask` endpoint
13. Student-facing transparency view

**PHASE 2D (Testing & Polish)**:
14. Unit tests (policy compiler, decision, conflict, validation)
15. Integration tests (API end-to-end)
16. Docker & one-command startup
17. Documentation (README, quickstart, examples)

---

## CURRENT STATUS SUMMARY

- **Total Items**: 60+ (schema, endpoints, features, configs, tests, docs)
- **Completed**: 0
- **In Progress**: 0
- **Not Started**: 60+

**Estimated Implementation Time**: 12-16 developer-hours for MVP (enforcement API + privacy ledger + basic RAG skeleton)

