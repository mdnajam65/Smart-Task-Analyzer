#!/usr/bin/env python
"""
Simple backend server starter that keeps running
"""
import os
import sys
import time

# Set up Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "task_analyzer.settings")

import django
django.setup()

from django.core.wsgi import get_wsgi_application
from django.core.management.commands.runserver import Command

# Run the server
if __name__ == "__main__":
    import logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 70)
    logger.info("Task Analyzer Backend Server")
    logger.info("=" * 70)
    logger.info("Server starting on http://127.0.0.1:8000/")
    logger.info("API endpoint: http://127.0.0.1:8000/api/tasks/analyze/")
    logger.info("=" * 70)
    
    from django.core.management import call_command
    try:
        call_command('runserver', '8000', '--noreload', '--nothreading')
    except KeyboardInterrupt:
        logger.info("Server stopped.")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        sys.exit(1)
