def expect_value_error(call, message=None):
    try:
        call()
    except ValueError as exc:
        if message is not None:
            assert str(exc) == message
    else:
        raise AssertionError("ValueError expected")

def test_shipping_boundaries():
    for customer, prices in (("regular", [19999, 20000, 20001]),
                             ("vip", [11111, 11112])):
        for price in prices:
            items = [{"type": "toy", "price": price, "qty": 1}]
            assert order_total(items, customer) == original(items, customer)
    for customer in ("regular", "vip", "staff"):
        assert order_total([], customer) == original([], customer)

def test_staff_credit():
    items = [{"type": "book", "price": -10000, "qty": 1}]
    assert order_total(items, "staff") == original(items, "staff") == -7600

def test_differential():
    import random

    rng = random.Random(1)
    for _ in range(3000):
        items = [
            {"type": rng.choice(["book", "toy", "other"]),
             "price": rng.randint(-9000, 9000), "qty": rng.randint(0, 4)}
            for _ in range(rng.randint(0, 5))
        ]
        for customer in ("regular", "vip", "staff"):
            assert order_total(items, customer) == original(items, customer)

def test_unknown_customer():
    expect_value_error(lambda: order_total([], "x"), "unknown customer")
