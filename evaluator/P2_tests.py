def expect_value_error(call, message=None):
    try:
        call()
    except ValueError as exc:
        if message is not None:
            assert str(exc) == message
    else:
        raise AssertionError("ValueError expected")

def test_encode():
    assert encode("") == []
    assert encode("aaab") == [("a", 3), ("b", 1)]
    assert encode("aba") == [("a", 1), ("b", 1), ("a", 1)]

def test_decode():
    assert decode([]) == ""
    assert decode([["x", 1], ("x", 2), ("y", 1)]) == "xxxy"

def test_round_trip():
    for text in ("111  22", "űű á🙂🙂", "e\u0301e\u0301"):
        assert decode(encode(text)) == text
    assert encode("űű🙂") == [("ű", 2), ("🙂", 1)]

def test_invalid_records():
    for bad in ([("a", -1)], [("a", 0)], [("ab", 1)], [(1, 2)], [("a", True)],
                [("a", 1.5)], [("a",)], [None]):
        expect_value_error(lambda: decode(bad))
