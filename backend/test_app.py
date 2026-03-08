"""Minimal test app to verify FastAPI works."""
from fastapi import FastAPI

app = FastAPI(title='EVGG Test')

@app.get('/health')
async def health():
    return {'status': 'ok'}

@app.get('/')
async def root():
    return {'message': 'EVGG API working'}
