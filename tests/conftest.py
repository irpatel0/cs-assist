from tempfile import TemporaryDirectory
from threading import Thread

import pytest
from werkzeug.serving import make_server

from app import create_app, db
from app.main.models import Course
from config import Config


@pytest.fixture(scope="module")
def live_server():
    """Share one disposable recruitment workflow across the Selenium tests."""
    with TemporaryDirectory() as directory:
        class BrowserConfig(Config):
            SQLALCHEMY_DATABASE_URI = "sqlite:///" + directory.replace("\\", "/") + "/browser.db"
            SESSION_FILE_DIR = directory + "/sessions"
            SSO_ENABLED = False

        app = create_app(BrowserConfig)
        with app.app_context():
            db.create_all()
            db.session.add(Course(number='CS3733', title='Software Engineering'))
            db.session.commit()

        with make_server("127.0.0.1", 0, app, threaded=True) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                yield f"http://127.0.0.1:{server.server_port}"
            finally:
                server.shutdown()
                thread.join()
                with app.app_context():
                    db.engine.dispose()
