from ..models.category import Category
from ..models.product import Product


class CategoryService:
    @staticmethod
    def get_all_categories(dbsession):
        return (
            dbsession.query(Category)
            .filter(Category.is_active.is_(True))
            .order_by(Category.name.asc())
            .all()
        )

    @staticmethod
    def get_category_by_id(dbsession, category_id):
        return dbsession.get(Category, category_id)

    @staticmethod
    def get_category_by_name(dbsession, name):
        return dbsession.query(Category).filter(Category.name == name).first()

    @staticmethod
    def create_category(dbsession, category_data):
        category = Category(**category_data)
        dbsession.add(category)
        dbsession.flush()
        return category

    @staticmethod
    def update_category(dbsession, category, update_data):
        for field, value in update_data.items():
            setattr(category, field, value)
        dbsession.flush()
        return category

    @staticmethod
    def delete_category(dbsession, category):
        has_active_products = (
            dbsession.query(Product.id)
            .filter(Product.category_id == category.id, Product.is_active.is_(True))
            .first()
            is not None
        )
        if has_active_products:
            raise ValueError("Kategori masih memiliki produk aktif.")
        category.is_active = False
        dbsession.flush()
