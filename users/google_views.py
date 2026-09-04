"""Вьюхи для входа через Google OAuth 2.0 (реализовано вручную)."""

import requests
from django.conf import settings
from django.shortcuts import redirect
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from users.google_oauth import (
    build_google_auth_url,
    exchange_code_for_token,
    get_google_user_info,
)
from users.jwt_serializers import CustomTokenObtainPairSerializer
from users.models import CustomUser


class GoogleLoginAPIView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        if not settings.GOOGLE_CLIENT_ID:
            return Response(
                {'error': 'GOOGLE_CLIENT_ID не настроен. Заполните .env'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        auth_url = build_google_auth_url()

        if request.query_params.get('json'):
            return Response({'auth_url': auth_url})
        return redirect(auth_url)


class GoogleCallbackAPIView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        error = request.query_params.get('error')
        if error:
            return Response({'error': error}, status=status.HTTP_400_BAD_REQUEST)

        code = request.query_params.get('code')
        if not code:
            return Response(
                {'error': 'Параметр code отсутствует в запросе.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            token_data = exchange_code_for_token(code)
        except requests.RequestException:
            return Response(
                {'error': 'Не удалось обменять code на токен Google.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        access_token = token_data.get('access_token')
        if not access_token:
            return Response(
                {'error': 'Google не вернул access_token.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            user_info = get_google_user_info(access_token)
        except requests.RequestException:
            return Response(
                {'error': 'Не удалось получить данные пользователя от Google.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        email = user_info.get('email')
        if not email:
            return Response(
                {'error': 'Google не вернул email пользователя.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user, created = self._get_or_create_user(user_info)

        refresh = CustomTokenObtainPairSerializer.get_token(user)
        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'created': created,
            'user': {
                'id': user.id,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'registration_source': user.registration_source,
                'last_login': user.last_login,
            },
        })

    @staticmethod
    def _get_or_create_user(user_info: dict):
        email = user_info['email']
        first_name = user_info.get('given_name', '') or ''
        last_name = user_info.get('family_name', '') or ''
        avatar = user_info.get('picture', '') or ''

        user = CustomUser.objects.filter(email=email).first()
        created = False

        if user is None:
            created = True
            user = CustomUser.objects.create_user(
                email=email,
                password=None,
                first_name=first_name,
                last_name=last_name,
                avatar=avatar,
                is_active=True,
                registration_source=CustomUser.RegistrationSource.GOOGLE,
            )
            user.set_unusable_password()
        else:
            if first_name:
                user.first_name = first_name
            if last_name:
                user.last_name = last_name
            if avatar and not user.avatar:
                user.avatar = avatar

        user.is_active = True
        user.last_login = timezone.now()
        user.save()

        return user, created