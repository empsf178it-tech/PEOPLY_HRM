from rest_framework.views import exception_handler


def peoply_exception_handler(exc, context):
    """Standardize DRF error responses with a consistent structure."""
    response = exception_handler(exc, context)
    if response is not None:
        detail = response.data
        if isinstance(detail, dict) and 'detail' in detail:
            message = str(detail['detail'])
        elif isinstance(detail, list) and detail:
            message = str(detail[0])
        else:
            message = 'Validation or request error.'
        response.data = {
            'success': False,
            'message': message,
            'errors': detail,
        }
    return response

