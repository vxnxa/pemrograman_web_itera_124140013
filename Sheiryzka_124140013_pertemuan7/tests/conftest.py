import pytest
from sqlalchemy import create_engine, delete
from sqlalchemy.pool import StaticPool
from webtest import TestApp

from products_api import main
from products_api.models import Base
from products_api.models.category import Category
from products_api.models.product import Product


@pytest.fixture
def app():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    application = main(
        {"__file__": "testing.ini"},
        **{"sqlalchemy.url": "sqlite:///:memory:", "dbengine": engine},
    )
    test_app = TestApp(application)
    yield test_app
    with engine.begin() as connection:
        connection.execute(delete(Product))
        connection.execute(delete(Category))
    Base.metadata.drop_all(engine)
    engine.dispose()
