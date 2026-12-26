def expect_value_error(call, message=None):
    try:
        call()
    except ValueError as exc:
        if message is not None:
            assert str(exc) == message
    else:
        raise AssertionError("ValueError expected")

def test_merge():
    assert merge_intervals([[5, 7], [1, 10], [10, 12]]) == [[1, 12]]
    assert merge_intervals([[8, 9], [1, 2]]) == [[1, 2], [8, 9]]
    assert merge_intervals([]) == []

def test_no_mutation_or_aliasing():
    data = [[6, 9], [8, 12], [15, 16]]
    merged = merge_intervals(data)
    assert free_slots(data, 7, 17) == [(12, 15), (16, 17)]
    merged[0][0] = 99
    merged[-1][0] = 99
    assert data == [[6, 9], [8, 12], [15, 16]]

def test_day_clipping():
    assert free_slots([[1, 5], [6, 9], [18, 19]], 8, 17) == [(9, 17)]
    assert free_slots([[8, 9], [16, 17]], 8, 17) == [(9, 16)]
    assert free_slots([[7, 20]], 8, 17) == []

def test_empty_windows():
    assert free_slots([], 8, 17) == [(8, 17)]
    assert free_slots([[6, 10]], 8, 8) == []
    assert free_slots([], 8, 7) == []
