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
                "casual shoes", "sports shoes",
                "जुत्ता", "खेलकुद जुत्ता", "आरामदायी जुत्ता"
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
                "sun glasses", "eyewear",
                "चस्मा", "घाम चस्मा", "सनग्लास"
            ]
        }
    ]

    # US-18: Store restock notification requests
    restock_notifications = []
    # US-18: Store notifications for shoppers
    shopper_notifications = []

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

    # US-18: Get notifications for a shopper
    @classmethod
    def get_shopper_notifications(cls, shopper_id):

        notifications = [
            notification
            for notification in cls.shopper_notifications
            if notification["shopper_id"] == shopper_id
        ]

        # Remove notifications after retrieving them
        cls.shopper_notifications = [
            notification
            for notification in cls.shopper_notifications
            if notification["shopper_id"] != shopper_id
        ]

        return notifications
    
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
        text = message.lower().strip()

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

            previous_stock = product["stock"]

            product.update(updated_data)

            # US-18: Check whether the product is back in stock
            if previous_stock == 0 and product["stock"] > 0:

                for notification in cls.restock_notifications[:]:

                    if notification["product_id"] == product_id:

                        # Store notification for the shopper
                        cls.shopper_notifications.append({
                            "shopper_id": notification["shopper_id"],
                            "product_id": product_id,
                            "message": (
                                f"Good news! {product['name']} is back in stock."
                            )
                        })

                        cls.restock_notifications.remove(notification)

            return product

        return None


    @classmethod
    def delete_product(cls, product_id):
        product = cls.get_product_by_id(product_id)

        if product:
            cls.products.remove(product)

            # Remove pending restock subscriptions
            cls.restock_notifications = [
                notification
                for notification in cls.restock_notifications
                if notification["product_id"] != product_id
            ]

            return True

        return False