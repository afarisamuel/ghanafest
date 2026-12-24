from django.core.cache import cache


def get_client_ip(request) -> str:
    """Return client IP address from X-Forwarded-For or REMOTE_ADDR."""
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR', '')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', 'unknown')


def is_honeypot_triggered(request) -> bool:
    """Return True if a bot filled the hidden 'website' honeypot field."""
    return bool(request.POST.get('website', '').strip())


def is_rate_limited(request, scope: str, limit: int = 10, window_seconds: int = 60) -> bool:
    """Increment and check a simple cache-backed rate limit per IP and scope."""
    ip = get_client_ip(request)
    key = f'rl:{scope}:{ip}'
    count = cache.get(key, 0)
    if count >= limit:
        return True
    cache.set(key, count + 1, timeout=window_seconds)
    return False
