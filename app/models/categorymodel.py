from app.models.productmodel import ProductModel


class CategoryModel:

    @staticmethod
    def get_products_by_category(category_name):

        matching_products = []