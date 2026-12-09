from rest_framework.views import exception_handler


def peoply_exception_handler(exc, context):
    """Standardize DRF error responses with a consistent structure."""
    response = exception_handler(exc, context)
    if response is not None:
        detail = response.data
        if isinstance(detail, dict) and 'detail' in detail:
            message = str(detail['detail'])
        elif isinstance(detail, dict) and 'non_field_errors' in detail and detail['non_field_errors']:
            err = detail['non_field_errors']
            message = str(err[0] if isinstance(err, list) else err)
        elif isinstance(detail, dict) and detail:
            first_key, first_val = next(iter(detail.items()))
            if isinstance(first_val, list) and first_val:
                message = str(first_val[0])
            else:
                message = str(first_val)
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

