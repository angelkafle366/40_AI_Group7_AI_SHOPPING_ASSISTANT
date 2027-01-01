from app.models.categorymodel import CategoryModel


class CategoryController:

    @staticmethod
    def get_products_by_category(category_name):

        if not category_name or not category_name.strip():
            return None

        return CategoryModel.get_products_by_category(
            category_name.strip()
        )
    
