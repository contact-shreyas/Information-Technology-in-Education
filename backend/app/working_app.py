"""Working FastAPI backend application."""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title='EVGG API',
    description='Executable & Verifiable Generative AI Governance API',
    version='1.0.0',
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


@app.get('/health')
async def health():
    """Health check endpoint."""
    return JSONResponse({'status': 'ok', 'message': 'Backend is running'})


@app.get('/')
async def root():
    """Root endpoint."""
    return JSONResponse({
        'message': 'EVGG API v1.0.0',
        'docs': 'http://localhost:8000/docs',
        'health': 'http://localhost:8000/health'
    })


@app.post('/api/v1/policy/evaluate')
async def evaluate_policy(data: dict):
    """Evaluate a policy (skeleton)."""
    return {
        'decision': 'ALLOW',
        'confidence': 1.0,
        'obligations': [],
        'trace': {'matched_rules': []}
    }


@app.post('/api/v1/audit/log')
async def log_ai_use(data: dict):
    """Log AI use (skeleton)."""
    return {
        'logged': True,
        'timestamp': '2026-01-26T00:00:00Z'
    }


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=8000)
