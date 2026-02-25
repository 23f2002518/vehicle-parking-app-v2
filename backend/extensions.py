from flask_caching import Cache
from flask_mail import Mail
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from redis import Redis
import os

cache = Cache()
mail = Mail()

# Rate limiter — backed by Redis so limits survive restarts
limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=os.environ.get("REDIS_URL", "redis://localhost:6379/0"),
    default_limits=["200 per minute"],       # global default
)

# Direct Redis client for fine-grained cache control with expiry
redis_client = Redis(
    host=os.environ.get("REDIS_HOST", "localhost"),
    port=int(os.environ.get("REDIS_PORT", 6379)),
    db=0,
    decode_responses=True,
)
