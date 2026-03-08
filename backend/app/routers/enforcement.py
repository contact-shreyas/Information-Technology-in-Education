"""Enforcement API endpoints: /api/v1/policy/*"""

import json
import logging
from datetime import datetime

from fastapi import APIRouter, HTTPException, status

from app.config import settings
from app.schemas.policy import (
    Policy,
    PolicyEvaluationRequest,
    PolicyEvaluationResponse,
    PolicyQARequest,
    PolicyQAResponse,
)
from app.services.policy_decision_engine import PolicyDecisionEngine

logger = logging.getLogger(__name__)

router = APIRouter()

# Temporary in-memory store for demonstration
_policies_store: dict[str, Policy] = {}


@router.post(
    '/evaluate',
    response_model=PolicyEvaluationResponse,
    status_code=status.HTTP_200_OK,
    summary='Evaluate a policy decision',
    description=(
        'Use this to decide whether an action is allowed under a policy. '
        'Provide a policy_id, the action, and context (course, role, assessment, etc.).'
    ),
    response_description='Decision, obligations, and trace',
)
async def evaluate_policy(request: PolicyEvaluationRequest) -> PolicyEvaluationResponse:
    """
    Evaluate a policy against a request.

    Returns ALLOW, DENY, or REQUIRE_JUSTIFICATION plus required obligations.
    """
    try:
        # Look up policy
        if request.policy_id not in _policies_store:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={'code': 'POLICY_NOT_FOUND', 'message': f'Policy {request.policy_id} not found'},
            )

        policy = _policies_store[request.policy_id]

        # Evaluate policy
        engine = PolicyDecisionEngine()
        response = engine.evaluate(policy, request.context, request.action)

        # Handle escalate_to_human strategy if conflicts detected
        if response.trace.conflict_detected and policy.metadata.conflict_strategy == 'escalate_to_human':
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    'code': 'CONFLICT_UNRESOLVED',
                    'message': 'Policy conflict detected and escalation strategy is escalate_to_human',
                },
            )

        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.exception('Error evaluating policy')
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 'INTERNAL_ERROR', 'message': str(e)},
        )


@router.post(
    '/ask',
    response_model=PolicyQAResponse,
    status_code=status.HTTP_200_OK,
    summary='Ask a policy question (RAG)',
    description=(
        'Ask a natural-language policy question. '
        'The response includes citations and verification scores.'
    ),
    response_description='Answer with citations and verification scores',
)
async def ask_policy_qa(request: PolicyQARequest) -> PolicyQAResponse:
    """
    Answer a question about a policy using RAG with verification.
    """
    try:
        # Validate policy exists
        if request.policy_id not in _policies_store:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    'code': 'POLICY_NOT_FOUND',
                    'message': f'Policy {request.policy_id} not found',
                },
            )

        # TODO: Implement Verified RAG pipeline
        # For MVP, return placeholder response
        response = PolicyQAResponse(
            answer='Policy Q&A feature is not yet implemented.',
            citations=[],
            verification_scores={
                'citation_correctness': 0.0,
                'entailment_consistency': 0.0,
                'overall_confidence': 0.0,
            },
            uncertainty_label='Feature not implemented',
            followup_action='contact_admin',
            generated_at=datetime.utcnow(),
            model_used='placeholder',
        )
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.exception('Error in policy Q&A')
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={'code': 'INTERNAL_ERROR', 'message': str(e)},
        )


@router.post(
    '/upload',
    summary='Upload a policy',
    description='Validate and store a policy document (JSON/YAML).',
    response_description='Upload confirmation and policy ID',
)
async def upload_policy(policy: Policy) -> dict:
    """
    Upload and compile a new policy.
    """
    try:
        # Validate policy size
        policy_json = json.dumps(policy.model_dump(mode='json'))
        policy_size = len(policy_json.encode('utf-8'))
        
        if policy_size > settings.max_policy_size_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail={
                    'code': 'POLICY_TOO_LARGE',
                    'message': f'Policy size {policy_size} exceeds limit {settings.max_policy_size_bytes}',
                },
            )

        # Store policy (in production, would save to database)
        _policies_store[policy.metadata.policy_id] = policy

        logger.info(f'✅ Policy uploaded: {policy.metadata.policy_id} ({policy_size} bytes)')

        return {
            'status': 'success',
            'policy_id': policy.metadata.policy_id,
            'message': f'Policy {policy.metadata.policy_id} uploaded successfully',
            'size_bytes': policy_size,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.exception('Error uploading policy')
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={'code': 'INVALID_POLICY', 'message': str(e)},
        )


@router.get(
    '/{policy_id}',
    summary='Get a policy by ID',
    description='Fetch the full policy document for a given policy_id.',
    response_description='Policy document',
)
async def get_policy(policy_id: str) -> Policy:
    """
    Retrieve a policy by ID.
    """
    if policy_id not in _policies_store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={'code': 'POLICY_NOT_FOUND', 'message': f'Policy {policy_id} not found'},
        )

    return _policies_store[policy_id]
