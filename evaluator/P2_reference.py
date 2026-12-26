# P2
def encode(text):
    result = []
    for ch in text:
        if result and result[-1][0] == ch:
            result[-1] = (ch, result[-1][1] + 1)
        else:
            result.append((ch, 1))
    return result

def decode(pairs):
    parts = []
    for pair in pairs:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError("invalid pair")
        ch, count = pair
        if not isinstance(ch, str) or len(ch) != 1:
            raise ValueError("invalid character")
        if isinstance(count, bool) or not isinstance(count, int) or count < 1:
            raise ValueError("invalid count")
        parts.append(ch * count)
    return "".join(parts)
