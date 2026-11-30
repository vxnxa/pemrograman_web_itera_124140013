import os

from pyramid.config import Configurator
from pyramid.events import NewResponse

from .models import get_database_url


def add_cors_headers_response_callback(event):
    event.response.headers.update(
        {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
            "Access-Control-Allow-Headers": "Origin, Content-Type, Accept, Authorization",
            "Access-Control-Max-Age": "1728000",
        }
    )


def _is_testing_env(global_config, settings):
    ini_file = os.path.basename(str((global_config or {}).get("__file__", "")))
    current_url = str(settings.get("sqlalchemy.url", ""))
    return (
        "dbengine" in settings
        or ini_file == "testing.ini"
        or "testing.sqlite" in current_url
        or ":memory:" in current_url
        or current_url.startswith("sqlite:")
    )


def main(global_config, **settings):
    """Return the ProductsAPI Pyramid WSGI application."""
    if not _is_testing_env(global_config, settings):
        settings["sqlalchemy.url"] = get_database_url()

    with Configurator(settings=settings) as config:
        config.include("pyramid_tm")
        config.include("pyramid_retry")
        config.include("products_api.models")
        config.include("products_api.routes")
        config.add_subscriber(add_cors_headers_response_callback, NewResponse)
        config.scan("products_api.views")
    return config.make_wsgi_app()
