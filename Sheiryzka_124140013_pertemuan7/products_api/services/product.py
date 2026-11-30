from ..models.category import Category
from ..models.product import Product


class ProductService:
    @staticmethod
    def get_all_products(dbsession):
        return (
            dbsession.query(Product)
            .filter(Product.is_active.is_(True))
            .order_by(Product.id.asc())
            .all()
        )

    @staticmethod
    def get_product_by_id(dbsession, product_id):
        return dbsession.get(Product, product_id)

    @staticmethod
    def get_product_by_sku(dbsession, sku):
        return dbsession.query(Product).filter(Product.sku == sku).first()

    @staticmethod
    def create_product(dbsession, product_data):
        category = dbsession.get(Category, product_data["category_id"])
        if category is None or not category.is_active:
            raise ValueError("Kategori tidak ditemukan atau tidak aktif.")
        product = Product(**product_data)
        dbsession.add(product)
        dbsession.flush()
        return product

    @staticmethod
    def update_product(dbsession, product, update_data):
        if "category_id" in update_data:
            category = dbsession.get(Category, update_data["category_id"])
            if category is None or not category.is_active:
                raise ValueError("Kategori tidak ditemukan atau tidak aktif.")
        for field, value in update_data.items():
            setattr(product, field, value)
        dbsession.flush()
        return product

    @staticmethod
    def delete_product(dbsession, product):
        product.is_active = False
        dbsession.flush()
