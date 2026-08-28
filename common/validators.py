from datetime import date, datetime

from rest_framework.exceptions import ValidationError

AGE_REQUIRED_MESSAGE = "Вам должно быть 18 лет, чтобы создать продукт."
NO_BIRTHDATE_MESSAGE = "Укажите дату рождения, чтобы создать продукт."

MIN_AGE = 18


def _extract_birthdate_from_token(request):
    token = getattr(request, 'auth', None)
    if token is None:
        return None
    payload = getattr(token, 'payload', None)
    if isinstance(payload, dict):
        return payload.get('birthdate')
    try:
        return token.get('birthdate')
    except (AttributeError, TypeError):
        return None


def _calculate_age(birthdate):
    today = date.today()
    return today.year - birthdate.year - (
        (today.month, today.day) < (birthdate.month, birthdate.day)
    )


def validate_age_from_token(request):
    birthdate = _extract_birthdate_from_token(request)

    if not birthdate:
        raise ValidationError(NO_BIRTHDATE_MESSAGE)

    if isinstance(birthdate, str):
        try:
            birthdate = datetime.strptime(birthdate, '%Y-%m-%d').date()
        except ValueError:
            raise ValidationError(NO_BIRTHDATE_MESSAGE)

    if _calculate_age(birthdate) < MIN_AGE:
        raise ValidationError(AGE_REQUIRED_MESSAGE)
