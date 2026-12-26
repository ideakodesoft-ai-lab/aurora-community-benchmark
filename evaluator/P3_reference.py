# P3
BOOK_FACTOR = 0.95
SHIPPING = 1500
# customer: (price factor, free shipping threshold)
RULES = {"regular": (None, 20000), "vip": (0.9, 10000), "staff": (0.8, None)}

def order_total(items, customer):
    if customer not in RULES:
        raise ValueError("unknown customer")
    factor, free_from = RULES[customer]
    total = 0
    for item in items:
        line = item["price"] * item["qty"]
        if item["type"] == "book":
            line = line * BOOK_FACTOR
        if factor is not None:
            line *= factor
        total += line
    if free_from is not None and total < free_from:
        total += SHIPPING
    return round(total)
