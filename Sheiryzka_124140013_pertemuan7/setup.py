from setuptools import find_packages, setup


setup(
    name="products-api",
    version="0.1.0",
    description="Products API built with Pyramid and SQLAlchemy",
    packages=find_packages(),
    include_package_data=True,
    package_data={
        "products_api": ["alembic/*.py", "alembic/*.mako", "alembic/versions/*.py"]
    },
    install_requires=[
        "alembic>=1.13,<2",
        "marshmallow>=3.19,<4",
        "psycopg2-binary>=2.9.10,<3",
        "pyramid>=2.0.2,<3",
        "pyramid-retry>=2.1,<3",
        "pyramid-tm>=2.6,<3",
        "python-dotenv>=1.0,<2",
        "SQLAlchemy>=2.0.31,<3",
        "waitress>=3.0,<4",
        "zope.sqlalchemy>=3.1,<4",
    ],
    extras_require={"testing": ["pytest>=7.4,<9", "WebTest>=3.0,<4"]},
    entry_points={"paste.app_factory": ["main = products_api:main"]},
)
