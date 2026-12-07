"""shared ttl cache for API responses"""

import json
import logging
import fakeredis

logger = logging.getLogger(__name__)

default_TTL_seconds = 600

class EmissionsCache:
    """cache api responses by endpoint and request parameters"""

    def __init__(self):
        self.client = fakeredis.FakeRedis(decode_responses=True)

    def make_key(self, endpoint, params=None):
        """build a key from enpoint and every paramet that affects result
        
        they are sorted by name"""

        params = params or {}
        parts = [f"{name}={params[name]}" for name in sorted(params)]
        return f"{endpoint}:" + "&".join(parts)

    def get(self, endpoint, params=None):
        """returns cached response, or None on a miss or after expiry"""

        key = self.make_key(endpoint, params)
        cached = self.client.get(key)
        if cached is None:
            logger.debug("Cache MISS: %s", key)
            return None
        logger.debug("Cache HIT: %s", key)
        return json.loads(cached)

    def set(self, endpoint, params, response, ttl=default_TTL_seconds):
        """cache response, redis deletes after ttl (600 - 10 mins)"""

        key = self.make_key(endpoint, params)
        self.client.set(key, json.dumps(response), ex=ttl)
        logger.debug("Cache SET: %s (expires in %ss)", key, ttl)

    def invalidate(self):
        """removes every cached response"""

        self.client.flushdb()
        logger.debug("invalidated emissions cache")

cache = EmissionsCache()
