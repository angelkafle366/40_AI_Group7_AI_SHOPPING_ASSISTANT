from app.models.productmodel import ProductModel


class ProductController:

    @staticmethod
    def get_all_products():
        return ProductModel.get_all_products()

    @staticmethod
    def get_product(product_id):
        return ProductModel.get_product_by_id(product_id)

    @staticmethod
    def add_product(data):
        # Validate required fields
        required_fields = ["name", "category", "description", "price", "stock"]

        for field in required_fields:
            if field not in data or data[field] in (None, ""):
                return None

        try:
            price = float(data["price"])
            stock = int(data["stock"])

            if price < 0 or stock < 0:
                return None

        except (ValueError, TypeError):
            return None

        product = {
            "name": data["name"].strip(),
            "category": data["category"].strip(),
            "description": data["description"].strip(),
            "price": price,
            "stock": stock,
            "features": data.get("features", [])
        }

        return ProductModel.add_product(product)

    @staticmethod
    def update_product(product_id, data):
        product = ProductModel.get_product_by_id(product_id)

        if not product:
            return None

        allowed_fields = ["name", "category", "description", "price", "stock", "features"]
        updated_data = {}

        for field in allowed_fields:
            if field in data:
                updated_data[field] = data[field]

        if "price" in updated_data:
            try:
                updated_data["price"] = float(updated_data["price"])
                if updated_data["price"] < 0:
                    return None
            except (ValueError, TypeError):
                return None

        if "stock" in updated_data:
            try:
                updated_data["stock"] = int(updated_data["stock"])
                if updated_data["stock"] < 0:
                    return None
            except (ValueError, TypeError):
                return None

        if "name" in updated_data:
            updated_data["name"] = updated_data["name"].strip()

        if "category" in updated_data:
            updated_data["category"] = updated_data["category"].strip()

        if "description" in updated_data:
            updated_data["description"] = updated_data["description"].strip()

        return ProductModel.update_product(product_id, updated_data)

    @staticmethod
    def delete_product(product_id):
        return ProductModel.delete_product(product_id)
    # US-04: GET PRODUCT FEATURES
    @staticmethod
    def get_product_features(product_id):
        product = ProductModel.get_product_by_id(product_id)

        if not product:
            return None

        return {
            "id": product["id"],
            "name": product["name"],
            "features": product.get("features", [])
        }
# US-16: CHECK PRODUCT AVAILABILITY
    @staticmethod
    def get_product_availability(product_id):

        product = ProductModel.get_product_by_id(product_id)

        if not product:
            return None

        return {
            "id": product["id"],
            "name": product["name"],
            "price": product["price"],
            "stock": product["stock"],
            "available": product["stock"] > 0,
            "status": "In Stock" if product["stock"] > 0 else "Out of Stock"
        }
    # US-18: SUBSCRIBE TO RESTOCK NOTIFICATIONS
    @staticmethod
    def subscribe_to_restock(product_id, shopper_id):

        if not shopper_id:
            return None

        product = ProductModel.get_product_by_id(product_id)

        if not product or product["stock"] > 0:
            return None

        return ProductModel.subscribe_to_restock(
            product_id,
            shopper_id
        )

    # US-18: GET SHOPPER RESTOCK NOTIFICATIONS
    @staticmethod
    def get_shopper_notifications(shopper_id):

        if not shopper_id:
            return []

        return ProductModel.get_shopper_notifications(shopper_id)