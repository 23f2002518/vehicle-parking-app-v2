from flask_caching import Cache
from flask_mail import Mail
from redis import Redis

cache = Cache()
mail = Mail()

# Direct Redis client for fine-grained cache control with expiry
redis_client = Redis(host='localhost', port=6379, db=0, decode_responses=True)
