import socketio as python_socketio
from flask_socketio import SocketIO
from config import Config

# Seconds to wait before the pubsub listener retries after an error.
PUBSUB_RETRY_DELAY = 2


class ThrottledRedisManager(python_socketio.RedisManager):
    """RedisManager that pauses between pubsub listener retries.

    python-socketio only backs off on redis ConnectionError. Any other error
    (e.g. a bad ssl_cert_reqs value in the URL) makes its listener thread retry
    in a tight loop, flooding the logs and starving the single eventlet worker.
    """

    def _listen(self):
        try:
            yield from super()._listen()
        except Exception:
            # server.sleep is async-mode aware (cooperative under eventlet).
            self.server.sleep(PUBSUB_RETRY_DELAY)
            raise


redis_ssl_url = Config.REDIS_URL + "/0?ssl_cert_reqs=none" if Config.REDIS_URL and Config.REDIS_URL.startswith("rediss://") else Config.REDIS_URL
socketio = SocketIO(
    cors_allowed_origins="*",
    # Flask 3.1.3+ makes RequestContext.session read-only, which breaks
    # Flask-SocketIO's managed sessions. Socket handlers never use flask.session.
    manage_session=False,
    message_queue=redis_ssl_url
)
