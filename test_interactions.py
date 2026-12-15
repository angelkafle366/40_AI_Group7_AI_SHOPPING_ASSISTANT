import requests

BASE_URL = "http://127.0.0.1:5000/api/interactions"

# Shopper A
shopper_a = requests.Session()

# Shopper B
shopper_b = requests.Session()

# Both shoppers interact with product 2
shopper_a.post(BASE_URL + "/", json={
    "product_id": 2,
    "interaction_type": "view"
})

shopper_b.post(BASE_URL + "/", json={
    "product_id": 2,
    "interaction_type": "view"
})

# Shopper B also likes product 1
shopper_b.post(BASE_URL + "/", json={
    "product_id": 1,
    "interaction_type": "like"
})

# Get recommendations for Shopper A
response = shopper_a.get(
    BASE_URL + "/recommendations/similar"
)

print("Status:", response.status_code)
print("Recommendations:", response.json())
