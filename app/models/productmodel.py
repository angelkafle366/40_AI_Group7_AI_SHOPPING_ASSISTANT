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
            "features": ["Comfortable", "Lightweight"],
            "keywords": [
                "sneakers", "shoes", "footwear",
                "casual shoes", "sports shoes"
            ]
        },
        {
            "id": 2,
            "name": "Classic Sunglasses",
            "category": "Fashion",
            "description": "Classic sunglasses for everyday use.",
            "price": 1499,
            "stock": 5,
            "features": ["UV Protection", "Lightweight"],
            "keywords": [
                "sunglasses", "glasses", "shades",
                "sun glasses", "eyewear"
            ]
        }
    ]

    # US-18: Store restock notification requests
    restock_notifications = []

    @classmethod
    def subscribe_to_restock(cls, product_id, shopper_id):

        product = cls.get_product_by_id(product_id)

        if not product or product["stock"] > 0:
            return None

        notification = {
            "product_id": product_id,
            "shopper_id": shopper_id
        }

        # Prevent duplicate subscriptions
        if notification not in cls.restock_notifications:
            cls.restock_notifications.append(notification)

        return notification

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
    def search_products(cls, message):
        text = message.lower()

        matched_products = []

        for product in cls.products:
            searchable_words = [
                product["name"].lower()
            ] + [
                keyword.lower()
                for keyword in product.get("keywords", [])
            ]

            if any(word in text for word in searchable_words):
                matched_products.append(product)

        return matched_products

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