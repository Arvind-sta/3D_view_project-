"""
Health check endpoint.

GET /health/
Returns application health status.
"""

from django.http import JsonResponse
from django.views import View
from django.db import connection


class HealthCheckView(View):
    """
    Health check endpoint for monitoring.

    Returns:
    - Status of the application
    - Database connection status
    - Environment info
    """

    def get(self, request):
        """
        Handle health check GET request.

        Returns:
            JSON response with health status
        """
        # Check database connection
        db_status = 'ok'
        try:
            with connection.cursor() as cursor:
                cursor.execute('SELECT 1')
        except Exception:
            db_status = 'error'

        # Build response
        response = {
            'status': 'healthy' if db_status == 'ok' else 'degraded',
            'database': db_status,
            'checks': {
                'database': db_status == 'ok',
            }
        }

        # Include environment info in development


        status_code = 200 if db_status == 'ok' else 503
        return JsonResponse(response, status=status_code)