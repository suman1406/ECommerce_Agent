"""Product catalog module for E-commerce Agent"""

PRODUCTS = [
    # Coffee Mugs
    {
        "id": "mug-001",
        "name": "Classic White Coffee Mug",
        "description": "Elegant stoneware coffee mug in pristine white",
        "price": 599,
        "currency": "INR",
        "category": "mug",
        "color": "white",
    },
    {
        "id": "mug-002",
        "name": "Midnight Black Coffee Mug",
        "description": "Sleek black ceramic mug for coffee enthusiasts",
        "price": 649,
        "currency": "INR",
        "category": "mug",
        "color": "black",
    },
    {
        "id": "mug-003",
        "name": "Ocean Blue Coffee Mug",
        "description": "Beautiful ocean blue ceramic mug",
        "price": 699,
        "currency": "INR",
        "category": "mug",
        "color": "blue",
    },
    # T-Shirts
    {
        "id": "tshirt-001",
        "name": "Classic White T-Shirt",
        "description": "Premium cotton white t-shirt, comfortable fit",
        "price": 799,
        "currency": "INR",
        "category": "tshirt",
        "color": "white",
        "size": "M",
    },
    {
        "id": "tshirt-002",
        "name": "Classic White T-Shirt Large",
        "description": "Premium cotton white t-shirt, comfortable fit",
        "price": 799,
        "currency": "INR",
        "category": "tshirt",
        "color": "white",
        "size": "L",
    },
    {
        "id": "tshirt-003",
        "name": "Black Graphic T-Shirt",
        "description": "Stylish black t-shirt with modern design",
        "price": 899,
        "currency": "INR",
        "category": "tshirt",
        "color": "black",
        "size": "M",
    },
    {
        "id": "tshirt-004",
        "name": "Navy Blue T-Shirt",
        "description": "Classic navy blue cotton t-shirt",
        "price": 749,
        "currency": "INR",
        "category": "tshirt",
        "color": "blue",
        "size": "L",
    },
    # Hoodies
    {
        "id": "hoodie-001",
        "name": "Black Premium Hoodie",
        "description": "Cozy black hoodie with front pocket",
        "price": 1899,
        "currency": "INR",
        "category": "hoodie",
        "color": "black",
        "size": "M",
    },
    {
        "id": "hoodie-002",
        "name": "Black Premium Hoodie Large",
        "description": "Cozy black hoodie with front pocket",
        "price": 1899,
        "currency": "INR",
        "category": "hoodie",
        "color": "black",
        "size": "L",
    },
    {
        "id": "hoodie-003",
        "name": "Gray Comfort Hoodie",
        "description": "Soft gray hoodie perfect for casual wear",
        "price": 1799,
        "currency": "INR",
        "category": "hoodie",
        "color": "gray",
        "size": "M",
    },
    {
        "id": "hoodie-004",
        "name": "Navy Blue Hoodie",
        "description": "Stylish navy blue hoodie with drawstrings",
        "price": 1999,
        "currency": "INR",
        "category": "hoodie",
        "color": "blue",
        "size": "L",
    },
]


def list_products(filters: dict | None = None) -> list[dict]:
    """
    List products with optional filters.
    
    Args:
        filters: Dictionary with optional keys:
            - category: str (mug, tshirt, hoodie)
            - max_price: int
            - color: str
            - size: str
    
    Returns:
        List of product dictionaries matching the filters
    """
    if filters is None:
        return PRODUCTS.copy()
    
    filtered = PRODUCTS.copy()
    
    # Filter by category
    if "category" in filters and filters["category"]:
        category = filters["category"].lower()
        filtered = [p for p in filtered if p["category"] == category]
    
    # Filter by max price
    if "max_price" in filters and filters["max_price"]:
        max_price = filters["max_price"]
        filtered = [p for p in filtered if p["price"] <= max_price]
    
    # Filter by color
    if "color" in filters and filters["color"]:
        color = filters["color"].lower()
        filtered = [p for p in filtered if p.get("color", "").lower() == color]
    
    # Filter by size
    if "size" in filters and filters["size"]:
        size = filters["size"].upper()
        filtered = [p for p in filtered if p.get("size", "").upper() == size]
    
    return filtered


def get_product_by_id(product_id: str) -> dict | None:
    """
    Get a product by its ID.
    
    Args:
        product_id: The product ID to look up
    
    Returns:
        Product dictionary if found, None otherwise
    """
    for product in PRODUCTS:
        if product["id"] == product_id:
            return product.copy()
    return None
