import pytest

from app import create_app
from app.services import ShiftService
from app.store import DemoStore


@pytest.fixture()
def store():
    return DemoStore()


@pytest.fixture()
def service(store):
    return ShiftService(store)


@pytest.fixture()
def app():
    return create_app(testing=True)


@pytest.fixture()
def client(app):
    return app.test_client()

