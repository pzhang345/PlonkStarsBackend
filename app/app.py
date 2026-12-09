import eventlet
# time=True so library sleeps (e.g. python-socketio's Redis reconnect
# backoff) yield to the eventlet hub instead of freezing the worker.
eventlet.monkey_patch(socket=True, time=True)

from factory import create_app
from fsocket import socketio
from my_celery.db_sync import start_sync_db

app = create_app()

if __name__ == "__main__":
    start_sync_db(app)
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
