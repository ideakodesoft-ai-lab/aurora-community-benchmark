def expect_value_error(call, message=None):
    try:
        call()
    except ValueError as exc:
        if message is not None:
            assert str(exc) == message
    else:
        raise AssertionError("ValueError expected")

def test_add_score():
    first = add_score("a", 1)
    assert first == {"a": [1]}
    assert add_score("b", 2) == {"b": [2]}
    assert add_score("a", 3, first) is first
    assert first == {"a": [1, 3]}
    assert add_score("a", 4, None) == {"a": [4]}

def test_average():
    assert average([1, 2]) == 1.5
    assert average([]) == 0.0
    assert type(average([])) is float

def test_best_student():
    assert best_student({"a": [4, 5], "b": [5, 5]}) == "b"
    assert best_student({"a": [0]}) == "a"
    assert best_student({"a": [], "b": [-1]}) == "b"

def test_tie_and_empty():
    assert best_student({"b": [2], "a": [1, 3]}) == "b"
    assert best_student({"a": []}) is None
    assert best_student({}) is None
