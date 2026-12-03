def positive_int(value, field='quantity'):
    if isinstance(value, bool):
        raise ValueError(f'{field} must be a positive integer')
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValueError(f'{field} must be a positive integer')
    if number <= 0:
        raise ValueError(f'{field} must be a positive integer')
    return number


def required_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{field} is required')
    return value.strip()
