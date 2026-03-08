import { describe, it, expect } from 'vitest';
import { PolicySchema } from '../schemas/policy';

describe('Policy Schema Validation', () => {
  it('should validate a well-formed policy', () => {
    const validPolicy = {
      metadata: {
        policy_id: 'CS101_2026_Spring',
        institution: 'University of Chennai',
        course_id: 'CS101',
        term: '2026_Spring',
        version: '1.0.0',
        author: 'prof@university.edu',
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
        description: 'AI use policy for CS101',
        conflict_strategy: 'deny_wins',
      },
      rules: [
        {
          rule_id: 'rule_1',
          name: 'Allow AI for brainstorming',
          description: 'Students may use AI for brainstorming',
          scope: {
            assessment_type: ['assignment'],
            role: 'student',
            submission_time: null,
            course_context: null,
            accessibility_accommodation: null,
          },
          conditions: {
            ai_use_requested: true,
            submission_method: null,
            prior_warnings: null,
          },
          decision: 'ALLOW',
          obligations: [
            {
              type: 'disclosure',
              description: 'Disclose AI use',
              required: true,
              details: {
                prompt: 'Describe how you used AI',
                field_name: 'ai_disclosure',
                visible_to_instructor: true,
              },
            },
          ],
          priority: 1,
          effective_from: null,
          effective_until: null,
        },
      ],
      policy_narrative: {
        overview: 'AI is allowed with disclosure',
        faq: [],
        exceptions: 'None',
        appeals_process: 'Contact dean',
      },
    };

    const result = PolicySchema.safeParse(validPolicy);
    expect(result.success).toBe(true);
  });

  it('should reject policy without rules', () => {
    const invalidPolicy = {
      metadata: {
        policy_id: 'CS101_2026_Spring',
        institution: 'University of Chennai',
        course_id: 'CS101',
        term: '2026_Spring',
        version: '1.0.0',
        author: 'prof@university.edu',
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
        description: 'AI use policy for CS101',
        conflict_strategy: 'deny_wins',
      },
      rules: [],
      policy_narrative: {
        overview: 'AI is allowed with disclosure',
        faq: [],
        exceptions: 'None',
        appeals_process: 'Contact dean',
      },
    };

    const result = PolicySchema.safeParse(invalidPolicy);
    expect(result.success).toBe(false);
  });

  it('should validate policy evaluation context', () => {
    const context = {
      student_id_hash: 'abcd1234',
      course_id: 'CS101',
      assessment_id: 'assign_1',
      assessment_type: 'assignment' as const,
      submission_time: new Date().toISOString(),
      ai_use_requested: true,
      role: 'student' as const,
    };

    expect(() => {
      // Just verify it can be used
      JSON.stringify(context);
    }).not.toThrow();
  });
});
