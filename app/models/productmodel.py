class ProductModel:

    # Temporary product catalogue
    # We will connect this to MySQL later.

    products = [
        {
            "id": 1,
            "name": "Casual Sneakers",
            "category": "Fashion",
            "description": "Comfortable everyday sneakers.",
            "price": 2799,
            "stock": 15,
            "features": ["Comfortable", "Lightweight"]
        },
        {
            "id": 2,
            "name": "Classic Sunglasses",
            "category": "Fashion",
            "description": "Classic sunglasses for everyday use.",
            "price": 1499,
            "stock": 0,
            "features": ["UV Protection", "Lightweight"]
        }
    ]

    @classmethod
    def get_all_products(cls):
        return cls.products

    @classmethod
    def get_product_by_id(cls, product_id):
        for product in cls.products:
            if product["id"] == product_id:
                return product
        return None

    @classmethod
    def add_product(cls, product):
        new_id = max(
            [item["id"] for item in cls.products],
            default=0
        ) + 1

        product["id"] = new_id
        cls.products.append(product)

        return product

    @classmethod
    def update_product(cls, product_id, updated_data):
        product = cls.get_product_by_id(product_id)

        if product:
            product.update(updated_data)
            return product

        return None

    @classmethod
    def delete_product(cls, product_id):
        product = cls.get_product_by_id(product_id)

        if product:
            cls.products.remove(product)
            return True

        return False