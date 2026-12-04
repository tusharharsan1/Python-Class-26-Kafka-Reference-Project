from redis.asyncio import from_url

WEEK = 7 * 24 * 60 * 60               # seconds
redis = from_url(settings.redis_url)
