from app.models.productmodel import ProductModel


class CategoryModel:

    @staticmethod
    def get_products_by_category(category_name):

        matching_products = []

        for product in ProductModel.get_all_products():

            if product["category"].lower() == category_name.lower():
                matching_products.append(product)

        return matching_products