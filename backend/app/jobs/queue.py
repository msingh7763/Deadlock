"""Redis Job Queue & PubSub Event Broker."""

import asyncio
import json
import logging
from typing import Any, AsyncGenerator, Optional
import redis.asyncio as aioredis
from app.config import settings

logger = logging.getLogger(__name__)

# Redis Queue & Channel naming conventions
QUEUE_KEY = "deadlock:job_queue"
CHANNEL_PREFIX = "deadlock:jobs:"

# In-memory fallback queue for offline / testing environments
_inmemory_queue: list[str] = []
_inmemory_subscribers: dict[str, list[asyncio.Queue]] = {}


class JobQueueManager:
    """Manages Redis job queueing and real-time event broadcasting."""

    def __init__(self, redis_url: Optional[str] = None):
        self.redis_url = redis_url or settings.REDIS_URL
        self._redis: Optional[aioredis.Redis] = None

    async def get_redis(self) -> Optional[aioredis.Redis]:
        """Lazy initialization of Redis connection."""
        if self._redis is None:
            try:
                client = aioredis.from_url(self.redis_url, socket_timeout=2.0)
                await client.ping()
                self._redis = client
            except Exception as err:
                logger.warning(f"Redis unavailable ({err}). Falling back to in-memory broker.")
                self._redis = None
        return self._redis

    async def enqueue_job(self, job_id: str) -> bool:
        """Push a job_id onto the Redis queue."""
        r = await self.get_redis()
        if r:
            try:
                await r.rpush(QUEUE_KEY, job_id)
                logger.info(f"Enqueued job {job_id} into Redis list '{QUEUE_KEY}'")
                return True
            except Exception as err:
                logger.error(f"Failed to enqueue job {job_id} to Redis: {err}")
        
        # Fallback
        _inmemory_queue.append(job_id)
        logger.info(f"Enqueued job {job_id} into in-memory fallback queue.")
        return True

    async def publish_event(self, job_id: str, event_data: dict[str, Any]) -> None:
        """Publish a live progress event for a job."""
        channel = f"{CHANNEL_PREFIX}{job_id}"
        payload = json.dumps(event_data, default=str)

        r = await self.get_redis()
        if r:
            try:
                await r.publish(channel, payload)
            except Exception as err:
                logger.error(f"Failed to publish event to Redis channel {channel}: {err}")

        # Always trigger in-memory subscribers if any exist
        if job_id in _inmemory_subscribers:
            for q in _inmemory_subscribers[job_id]:
                await q.put(payload)

    async def subscribe_events(self, job_id: str) -> AsyncGenerator[str, None]:
        """Yield live SSE JSON payloads for a given job_id."""
        r = await self.get_redis()
        channel_name = f"{CHANNEL_PREFIX}{job_id}"

        if r:
            pubsub = r.pubsub()
            await pubsub.subscribe(channel_name)
            try:
                async for message in pubsub.listen():
                    if message["type"] == "message":
                        data = message["data"]
                        if isinstance(data, bytes):
                            data = data.decode("utf-8")
                        yield data
            finally:
                await pubsub.unsubscribe(channel_name)
                await pubsub.close()
        else:
            # In-memory subscription generator
            q: asyncio.Queue = asyncio.Queue()
            if job_id not in _inmemory_subscribers:
                _inmemory_subscribers[job_id] = []
            _inmemory_subscribers[job_id].append(q)

            try:
                while True:
                    payload = await q.get()
                    yield payload
            finally:
                if job_id in _inmemory_subscribers and q in _inmemory_subscribers[job_id]:
                    _inmemory_subscribers[job_id].remove(q)


job_queue = JobQueueManager()
