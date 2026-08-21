from django.core.validators import RegexValidator

validate_kg_phone = RegexValidator(
    regex=r'^\+?996\d{9}$',
    message='Phone number should be in format 996XXXXXXXXX '
            '(Code Kyrgyzstan 996 and another 9 digits).',
)
