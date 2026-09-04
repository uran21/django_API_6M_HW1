from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from users.managers import CustomUserManager
from users.validators import validate_kg_phone


class CustomUser(AbstractBaseUser, PermissionsMixin):
    class RegistrationSource(models.TextChoices):
        LOCAL = 'local', 'Обычная регистрация'
        GOOGLE = 'google', 'Google'
        FACEBOOK = 'facebook', 'Facebook'

    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)
    avatar = models.URLField(blank=True)

 
    first_name = models.CharField(max_length=150, blank=True, verbose_name='Имя')
    last_name = models.CharField(max_length=150, blank=True, verbose_name='Фамилия')

 
    registration_source = models.CharField(
        max_length=20,
        choices=RegistrationSource.choices,
        default=RegistrationSource.LOCAL,
        verbose_name='Источник регистрации',
    )
 
    birthdate = models.DateField(null=True, blank=True, verbose_name='Дата рождения')

 
    phone_number = models.CharField(
        max_length=13,
        validators=[validate_kg_phone],
        null=True,
        blank=True,
        unique=True,
        verbose_name='Номер телефона',
    )

    objects = CustomUserManager()

    REQUIRED_FIELDS = ["avatar", "phone_number"]
    USERNAME_FIELD = 'email'

    def __str__(self):
        return self.email or ""


class ConfirmationCode(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='confirmation_code')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Код подтверждения для {self.user.email}"