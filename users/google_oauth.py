
from urllib.parse import urlencode

import requests
from django.conf import settings

GOOGLE_AUTH_URL = 'https://accounts.google.com/o/oauth2/v2/auth'
GOOGLE_TOKEN_URL = 'https://oauth2.googleapis.com/token'
GOOGLE_USERINFO_URL = 'https://www.googleapis.com/oauth2/v3/userinfo'

SCOPES = ['openid', 'email', 'profile']

REQUEST_TIMEOUT = 10


def build_google_auth_url(state: str = '') -> str:
    params = {
        'client_id': settings.GOOGLE_CLIENT_ID,
        'redirect_uri': settings.GOOGLE_REDIRECT_URI,
        'response_type': 'code',
        'scope': ' '.join(SCOPES),
        'access_type': 'offline',
        'prompt': 'consent',
    }
    if state:
        params['state'] = state
    return f'{GOOGLE_AUTH_URL}?{urlencode(params)}'


def exchange_code_for_token(code: str) -> dict:
    data = {
        'code': code,
        'client_id': settings.GOOGLE_CLIENT_ID,
        'client_secret': settings.GOOGLE_CLIENT_SECRET,
        'redirect_uri': settings.GOOGLE_REDIRECT_URI,
        'grant_type': 'authorization_code',
    }
    response = requests.post(GOOGLE_TOKEN_URL, data=data, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    return response.json()


def get_google_user_info(access_token: str) -> dict:

    headers = {'Authorization': f'Bearer {access_token}'}
    response = requests.get(GOOGLE_USERINFO_URL, headers=headers, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    return response.json()