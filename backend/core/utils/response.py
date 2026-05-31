"""
JSON response helper utilities.

Provides consistent JSON response format for all API endpoints.
"""

from django.http import JsonResponse
from django.core.paginator import Paginator


class APIResponse:
    """
    Helper class for creating standardized API responses.
    """

    @staticmethod
    def success(data=None, message='Success', status=200):
        """
        Return a success response.

        Args:
            data: Response data (dict or list)
            message: Success message
            status: HTTP status code

        Returns:
            JsonResponse
        """
        response = {
            'success': True,
            'message': message,
        }
        if data is not None:
            response['data'] = data

        return JsonResponse(response, status=status)

    @staticmethod
    def error(message='An error occurred', code='ERROR', details=None, status=400):
        """
        Return an error response.

        Args:
            message: Error message
            code: Error code for programmatic handling
            details: Additional error details
            status: HTTP status code

        Returns:
            JsonResponse
        """
        response = {
            'success': False,
            'error': {
                'code': code,
                'message': message,
            }
        }
        if details:
            response['error']['details'] = details

        return JsonResponse(response, status=status)

    @staticmethod
    def paginated(items, page, page_size, total_items):
        """
        Return a paginated response.

        Args:
            items: List of items for current page
            page: Current page number
            page_size: Number of items per page
            total_items: Total number of items

        Returns:
            JsonResponse
        """
        total_pages = (total_items + page_size - 1) // page_size

        return JsonResponse({
            'success': True,
            'data': items,
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total_pages': total_pages,
                'total_items': total_items,
                'has_next': page < total_pages,
                'has_prev': page > 1,
            }
        })

    @staticmethod
    def created(data=None, message='Created successfully', status=201):
        """
        Return a created response.

        Args:
            data: Created resource data
            message: Success message
            status: HTTP status code

        Returns:
            JsonResponse
        """
        return APIResponse.success(data, message, status)

    @staticmethod
    def no_content(status=204):
        """
        Return a no content response.

        Args:
            status: HTTP status code

        Returns:
            JsonResponse
        """
        return JsonResponse({'success': True}, status=status)

    @staticmethod
    def unauthorized(message='Authentication required'):
        """
        Return an unauthorized response.

        Args:
            message: Error message

        Returns:
            JsonResponse
        """
        return APIResponse.error(message, 'UNAUTHORIZED', status=401)

    @staticmethod
    def forbidden(message='Access denied'):
        """
        Return a forbidden response.

        Args:
            message: Error message

        Returns:
            JsonResponse
        """
        return APIResponse.error(message, 'FORBIDDEN', status=403)

    @staticmethod
    def not_found(message='Resource not found'):
        """
        Return a not found response.

        Args:
            message: Error message

        Returns:
            JsonResponse
        """
        return APIResponse.error(message, 'NOT_FOUND', status=404)


# Convenience functions
success = APIResponse.success
error = APIResponse.error
paginated = APIResponse.paginated
created = APIResponse.created
no_content = APIResponse.no_content
unauthorized = APIResponse.unauthorized
forbidden = APIResponse.forbidden
not_found = APIResponse.not_found