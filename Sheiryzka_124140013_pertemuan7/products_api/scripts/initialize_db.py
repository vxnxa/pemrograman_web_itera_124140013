from pyramid.paster import bootstrap, setup_logging

from ..models.category import Category
from ..models.product import Product


SEED_CATEGORIES = (
    {"name": "Electronics", "description": "Electronic devices"},
    {"name": "Books", "description": "Books and learning materials"},
)

SEED_PRODUCTS = (
    {
        "name": "Laptop Premium",
        "description": "High performance laptop",
        "harga_idr": 20799840,
        "sku": "LP1001",
        "category": "Electronics",
    },
    {
        "name": "Python Handbook",
        "description": "A practical programming book",
        "harga_idr": 799840,
        "sku": "BK2002",
        "category": "Books",
    },
)


def main():
    config_uri = "development.ini"
    setup_logging(config_uri)
    env = bootstrap(config_uri)
    try:
        with env["request"].tm:
            dbsession = env["request"].dbsession
            categories = {}
            for data in SEED_CATEGORIES:
                category = (
                    dbsession.query(Category)
                    .filter_by(name=data["name"])
                    .first()
                )
                if category is None:
                    category = Category(**data)
                    dbsession.add(category)
                    dbsession.flush()
                categories[category.name] = category

            for data in SEED_PRODUCTS:
                existing = dbsession.query(Product).filter_by(sku=data["sku"]).first()
                if existing is None:
                    product_data = {
                        key: value for key, value in data.items() if key != "category"
                    }
                    product_data["category_id"] = categories[data["category"]].id
                    dbsession.add(Product(**product_data))
        print("Seed complete: categories and products are ready.")
    finally:
        env["closer"]()


if __name__ == "__main__":
    main()
