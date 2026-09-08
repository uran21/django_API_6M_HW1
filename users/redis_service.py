import random
import string

import redis
from django.conf import settings

KEY_PREFIX = 'confirmation_code'

_redis_client = None


def get_redis_client() -> redis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            password=settings.REDIS_PASSWORD,
            decode_responses=True,
        )
    return _redis_client


def _build_key(user_id) -> str:
    return f'{KEY_PREFIX}:{user_id}'


def generate_confirmation_code(length: int = 6) -> str:
    return ''.join(random.choices(string.digits, k=length))


def save_confirmation_code(user_id, code: str) -> str:
    client = get_redis_client()
    client.set(_build_key(user_id), code, ex=settings.CONFIRMATION_CODE_TTL)
    return code


def get_confirmation_code(user_id):
    return get_redis_client().get(_build_key(user_id))


def delete_confirmation_code(user_id) -> bool:
    return bool(get_redis_client().delete(_build_key(user_id)))


def get_code_ttl(user_id) -> int:
    return get_redis_client().ttl(_build_key(user_id))