def expect_value_error(call, message=None):
    try:
        call()
    except ValueError as exc:
        if message is not None:
            assert str(exc) == message
    else:
        raise AssertionError("ValueError expected")

def test_expiration_without_refresh():
    now = [0]
    cache = TTLCache(2, 10, clock=lambda: now[0])
    cache.put("x", None)
    now[0] = 9
    assert cache.get("x", "missing") is None
    assert len(cache) == 1
    now[0] = 10
    assert len(cache) == 0
    assert cache.get("x", "missing") == "missing"
    assert len(cache) == 0

def test_lru():
    cache = TTLCache(2, 10, clock=lambda: 0)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("a") == 1
    cache.put("c", 3)
    assert cache.get("b") is None
    assert cache.get("a") == 1
    assert cache.get("c") == 3

def test_overwrite_and_purge_before_eviction():
    now = [0]
    cache = TTLCache(2, 10, clock=lambda: now[0])
    cache.put("old", 1)
    now[0] = 5
    cache.put("live", 2)
    now[0] = 7
    cache.put("live", 20)
    cache.get("old")
    now[0] = 10
    cache.put("new", 3)
    assert len(cache) == 2
    assert cache.get("live") == 20
    now[0] = 15
    assert cache.get("live") == 20
    now[0] = 17
    assert cache.get("live") is None
    assert cache.get("new") == 3

def test_invalid_configuration():
    for args in ((0, 1), (1, 0), (1, -1)):
        expect_value_error(lambda: TTLCache(*args))
