"""Database initialization and migration script."""

import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_db():
    """Initialize database with Prisma migrations."""
    logger.info('🗄️  Initializing database...')
    
    try:
        logger.info('✅ Database ready (Prisma migrations managed externally)')
        return True
        
    except Exception as e:
        logger.error(f'❌ Error initializing database: {e}')
        return False


if __name__ == '__main__':
    success = init_db()
    exit(0 if success else 1)

