"""FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.config import settings
from app.routers import audit, enforcement

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle manager."""
    logger.info('🚀 EVGG API starting up...')
    logger.info(f'📊 Debug mode: {settings.debug}')
    logger.info(f'🔒 CORS origins: {settings.get_allowed_origins()}')
    logger.info(f'⏱️  Rate limit: {settings.rate_limit_per_minute} req/min per IP')
    yield
    logger.info('🛑 EVGG API shutting down...')


app = FastAPI(
    title='EVGG API',
    description=(
        'Executable & Verifiable GenAI Governance API. '
        'Use these endpoints to upload policies, evaluate decisions, ask policy questions, '
        'and log AI use with privacy-safe aggregation.'
    ),
    version='1.0.0',
    lifespan=lifespan,
)

# Add rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, lambda request, exc: JSONResponse(
    status_code=429,
    content={'detail': 'Rate limit exceeded. Max 100 requests per minute per IP.'},
))

# CORS configuration - restrict to allowed origins in production
allowed_origins = settings.get_allowed_origins()
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
    allow_headers=['*'],
)

# Include routers with rate limiting
app.include_router(enforcement.router, prefix='/api/v1/policy', tags=['enforcement'])
app.include_router(audit.router, prefix='/api/v1/audit', tags=['audit'])


@app.get('/health')
async def health() -> JSONResponse:
    """Health check endpoint."""
    return JSONResponse({
        'status': 'ok',
        'version': '1.0.0',
        'timestamp': __import__('datetime').datetime.utcnow().isoformat(),
    })


@app.get('/')
async def root() -> JSONResponse:
    """Root endpoint."""
    return JSONResponse({
        'message': 'EVGG API v1.0.0',
        'docs': '/docs',
        'openapi': '/openapi.json',
    })


@app.get('/api/v1')
async def api_v1_root() -> JSONResponse:
    """API v1 root endpoint."""
    return JSONResponse({
        'version': 'v1',
        'endpoints': {
            'policy_evaluate': 'POST /api/v1/policy/evaluate',
            'policy_ask': 'POST /api/v1/policy/ask',
            'policy_upload': 'POST /api/v1/policy/upload',
            'policy_get': 'GET /api/v1/policy/{policy_id}',
            'audit_log': 'POST /api/v1/audit/log',
            'audit_dashboard': 'GET /api/v1/audit/student-dashboard/{id}/{course}',
            'audit_hash': 'POST /api/v1/audit/hash-student-id',
        },
    })


if __name__ == '__main__':
    import uvicorn

    uvicorn.run(
        'app.main:app',
        host='0.0.0.0',
        port=8000,
        reload=True,
    )

