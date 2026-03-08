import { z } from 'zod';

// ============================================================================
// Scope & Conditions
// ============================================================================

export const ScopeSchema = z.object({
  assessment_type: z.union([z.array(z.string()), z.literal('*')]).nullable(),
  role: z.enum(['student', 'instructor', 'admin', '*']).nullable(),
  submission_time: z.enum(['before_deadline', 'after_deadline']).nullable(),
  course_context: z.enum(['in_class', 'take_home']).nullable(),
  accessibility_accommodation: z.boolean().nullable(),
});

export const ConditionsSchema = z.object({
  ai_use_requested: z.boolean().nullable(),
  submission_method: z.enum(['text', 'code', 'mixed']).nullable(),
  prior_warnings: z.number().int().min(0).nullable(),
});

// ============================================================================
// Obligations
// ============================================================================

export const DisclosureObligationSchema = z.object({
  prompt: z.string(),
  field_name: z.string(),
  visible_to_instructor: z.boolean(),
});

export const LoggingObligationSchema = z.object({
  level: z.enum(['standard', 'high']),
  metadata_fields: z.array(z.string()),
});

export const NotificationObligationSchema = z.object({
  recipient: z.enum(['student', 'instructor', 'admin']),
  message: z.string(),
  delay_seconds: z.number().int().min(0),
});

export const ReviewObligationSchema = z.object({
  escalate_to: z.string(),
  urgency: z.enum(['low', 'medium', 'high']),
});

export const ObligationSchema = z.object({
  type: z.enum(['disclosure', 'logging', 'notification', 'review']),
  description: z.string(),
  required: z.boolean(),
  details: z.union([
    DisclosureObligationSchema,
    LoggingObligationSchema,
    NotificationObligationSchema,
    ReviewObligationSchema,
  ]),
});

// ============================================================================
// Rule
// ============================================================================

export const RuleSchema = z.object({
  rule_id: z.string(),
  name: z.string(),
  description: z.string(),
  scope: ScopeSchema,
  conditions: ConditionsSchema,
  decision: z.enum(['ALLOW', 'DENY', 'REQUIRE_JUSTIFICATION', 'ALLOW_OVERRIDE']),
  obligations: z.array(ObligationSchema),
  priority: z.number().int(),
  effective_from: z.string().datetime().nullable(),
  effective_until: z.string().datetime().nullable(),
});

// ============================================================================
// Policy Metadata & FAQ
// ============================================================================

export const FAQItemSchema = z.object({
  question: z.string(),
  answer: z.string(),
  source_rule_ids: z.array(z.string()),
});

export const PolicyNarrativeSchema = z.object({
  overview: z.string(),
  faq: z.array(FAQItemSchema),
  exceptions: z.string(),
  appeals_process: z.string(),
});

export const PolicyMetadataSchema = z.object({
  policy_id: z.string(),
  institution: z.string(),
  course_id: z.string(),
  term: z.string(),
  version: z.string(),
  author: z.string().email(),
  created_at: z.string().datetime(),
  updated_at: z.string().datetime(),
  description: z.string(),
  conflict_strategy: z.enum(['deny_wins', 'allow_wins', 'escalate_to_human']),
});

// ============================================================================
// Full Policy
// ============================================================================

export const PolicySchema = z.object({
  metadata: PolicyMetadataSchema,
  rules: z.array(RuleSchema).min(1, 'At least one rule is required'),
  policy_narrative: PolicyNarrativeSchema,
});

export type Policy = z.infer<typeof PolicySchema>;
export type Rule = z.infer<typeof RuleSchema>;
export type Scope = z.infer<typeof ScopeSchema>;
export type Conditions = z.infer<typeof ConditionsSchema>;
export type Obligation = z.infer<typeof ObligationSchema>;
export type PolicyMetadata = z.infer<typeof PolicyMetadataSchema>;

// ============================================================================
// Policy Evaluation (Runtime)
// ============================================================================

export const PolicyEvaluationContextSchema = z.object({
  student_id_hash: z.string(),
  course_id: z.string(),
  assessment_id: z.string(),
  assessment_type: z.enum(['assignment', 'exam', 'project', 'quiz', 'other']),
  submission_time: z.string().datetime(),
  ai_use_requested: z.boolean(),
  ai_model: z.string().optional(),
  role: z.enum(['student', 'instructor', 'admin']),
  prior_violations: z.number().int().min(0).optional(),
  accessibility_accommodation: z.boolean().optional(),
});

export const PolicyEvaluationRequestSchema = z.object({
  policy_id: z.string(),
  context: PolicyEvaluationContextSchema,
  action: z.string(),
});

export const MatchedRuleSchema = z.object({
  rule_id: z.string(),
  matched: z.boolean(),
  reason: z.string().optional(),
});

export const ConflictDetailsSchema = z.object({
  conflicting_rules: z.array(z.string()),
  resolution_applied: z.string(),
});

export const PolicyDecisionTraceSchema = z.object({
  evaluated_at: z.string().datetime(),
  policy_version: z.string(),
  matched_rules: z.array(MatchedRuleSchema),
  conflict_detected: z.boolean(),
  conflict_details: ConflictDetailsSchema.optional(),
});

export const PolicyEvaluationResponseSchema = z.object({
  decision: z.enum(['ALLOW', 'DENY', 'REQUIRE_JUSTIFICATION']),
  confidence: z.number().min(0).max(1),
  obligations: z.array(ObligationSchema),
  trace: PolicyDecisionTraceSchema,
  error: z
    .object({
      code: z.string(),
      message: z.string(),
    })
    .optional(),
});

export type PolicyEvaluationContext = z.infer<typeof PolicyEvaluationContextSchema>;
export type PolicyEvaluationRequest = z.infer<typeof PolicyEvaluationRequestSchema>;
export type PolicyEvaluationResponse = z.infer<typeof PolicyEvaluationResponseSchema>;

// ============================================================================
// RAG Q&A
// ============================================================================

export const CitationSchema = z.object({
  clause_id: z.string(),
  quoted_text: z.string(),
  verified: z.boolean(),
  source_rule_id: z.string(),
});

export const VerificationScoresSchema = z.object({
  citation_correctness: z.number().min(0).max(1),
  entailment_consistency: z.number().min(0).max(1),
  overall_confidence: z.number().min(0).max(1),
});

export const PolicyQARequestSchema = z.object({
  question: z.string(),
  policy_id: z.string(),
  context: z
    .object({
      assessment_type: z.string().optional(),
      role: z.string().optional(),
    })
    .optional(),
});

export const PolicyQAResponseSchema = z.object({
  answer: z.string(),
  citations: z.array(CitationSchema),
  verification_scores: VerificationScoresSchema,
  uncertainty_label: z.string().nullable(),
  followup_action: z.enum(['none', 'escalate_to_human', 'contact_admin']).nullable(),
  generated_at: z.string().datetime(),
  model_used: z.string(),
});

export type PolicyQARequest = z.infer<typeof PolicyQARequestSchema>;
export type PolicyQAResponse = z.infer<typeof PolicyQAResponseSchema>;
export type Citation = z.infer<typeof CitationSchema>;

// ============================================================================
// AI Use Logging
// ============================================================================

export const LogAIUseRequestSchema = z.object({
  student_id_hash: z.string(),
  course_id: z.string(),
  assessment_id: z.string(),
  assessment_type: z.string(),
  ai_used: z.boolean(),
  ai_tool_category: z.enum(['llm', 'code_gen', 'search', 'other']).optional(),
  disclosure_text_hash: z.string().optional(),
  logging_level: z.enum(['standard', 'high']),
});

export const LogAIUseResponseSchema = z.object({
  logged: z.boolean(),
  logged_at: z.string().datetime(),
  aggregate_updated: z.boolean(),
});

export type LogAIUseRequest = z.infer<typeof LogAIUseRequestSchema>;
export type LogAIUseResponse = z.infer<typeof LogAIUseResponseSchema>;

// ============================================================================
// Aggregate AI Use Data (for student dashboard)
// ============================================================================

export const AIUseAggregateSchema = z.object({
  assessment_id: z.string(),
  assessment_type: z.string(),
  ai_used_count: z.number().int(),
  ai_not_used_count: z.number().int(),
  disclosed_count: z.number().int(),
  hidden_due_to_threshold: z.boolean(),
  ai_use_summary: z.string(),
});

export type AIUseAggregate = z.infer<typeof AIUseAggregateSchema>;
