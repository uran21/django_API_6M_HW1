from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from users.models import ConfirmationCode, CustomUser
from users.validators import validate_kg_phone


class UserBaseSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
    )


class AuthValidateSerializer(UserBaseSerializer):
    pass


class RegisterValidateSerializer(UserBaseSerializer):
    phone_number = serializers.CharField(
        required=False,
        allow_blank=True,
        validators=[validate_kg_phone],
        help_text='Необязательно. Формат: 996XXXXXXXXX',
    )
    birthdate = serializers.DateField(
        required=False,
        allow_null=True,
        help_text='Необязательно. Формат: YYYY-MM-DD',
    )

    def validate_email(self, email):
        if CustomUser.objects.filter(email=email).exists():
            raise ValidationError('User уже существует!')
        return email


class ConfirmationSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    code = serializers.CharField(max_length=6)

    def validate(self, attrs):
        user_id = attrs.get('user_id')
        code = attrs.get('code')

        try:
            user = CustomUser.objects.get(id=user_id)
        except CustomUser.DoesNotExist:
            raise ValidationError('User не существует!')

        try:
            confirmation_code = ConfirmationCode.objects.get(user=user)
        except ConfirmationCode.DoesNotExist:
            raise ValidationError('Код подтверждения не найден!')

        if confirmation_code.code != code:
            raise ValidationError('Неверный код подтверждения!')

        return attrs
