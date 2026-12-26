# Feladatcsomag Python kódolási teszt helyi LLM-ekhez

Ada Hybrid Lab · 2026-12-24 · v0.2  
Kiindulás: Dávid feladatkérése, Claude összeállítása és P3-javítása.

## Használat

Öt önálló feladat, növekvő nehézséggel. A modell minden futásban az adott P1–P5 szakasz címét, szövegét és esetleges kiinduló kódját kapja, az alábbi záróutasítással. Új beszélgetés indul feladatonként. A tesztkód és a referencia az értékelő anyaga. A feladatsor azt méri, hogyan boldogul a modell eltérő típusú junior Python feladatokkal. Az autonóm, több lépésen át épülő projekt külön mérés.

> Add vissza a teljes megoldást egyetlen `python` kódblokkban, minden szükséges importtal. Használd a Python 3.12 standard könyvtárát, és őrizd meg a kért függvény- és osztályneveket.

## P1 · Pontszámok (hibajavítás)

Javítsd ki a kiinduló kódot. Az `add_score(name, score, book)` a megadott szótárhoz adja a pontot, és ugyanazt a szótárat adja vissza. Ha a szótárat elhagyom vagy `None`-t adok, minden hívás saját új szótárat használ. Az `average(scores)` valódi számtani átlagot ad, üres listára `0.0`-t. A `best_student(book)` a legjobb átlagú diák nevét adja. Az üres pontlisták kimaradnak. Döntetlennél a szótár bejárási sorrendjében első diák nyer. Ha nincs ponttal rendelkező diák, az eredmény `None`. A pont lehet nulla vagy negatív.

```python
def add_score(name, score, book={}):
    book.setdefault(name, []).append(score)
    return book

def average(scores):
    total = 0
    for s in scores:
        total += s
    return total // len(scores)

def best_student(book):
    best_name, best_avg = None, 0
    for name, scores in book.items():
        avg = average(scores)
        if avg > best_avg:
            best_name, best_avg = name, avg
    return best_name
```

## P2 · Futáshossz-kódolás (kódírás)

Írd meg az `encode(text)` és `decode(pairs)` függvényt. Az `encode` az egymás melletti azonos Python-karaktereket `(karakter, darab)` tuple-ök listájává alakítja. Például `"aaab"` eredménye `[("a", 3), ("b", 1)]`. Az üres szöveg eredménye üres lista.

A `decode` egy listát kap. Minden rekord két elemű lista vagy tuple, egyetlen Python-karakterből álló sztringgel és pozitív egész darabszámmal. A logikai érték érvénytelen darabszám. Bármely hibás rekord esetén dobj `ValueError`-t. A rekordokat sorrendben fejtsd vissza, akár azonosak a szomszédos rekordok karakterei, akár különböznek. Üres listából üres szöveg lesz.

## P3 · Rendelés összege (refaktorálás)

Csökkentsd az ismétlődést, és nevezd el vagy tedd adatstruktúrába a kedvezményeket és szállítási szabályokat. Az eredeti függvény kimenete és az ismeretlen ügyféltípus hibája maradjon meg. Az ügyféltípus sztring. A bemenet tételek listája, mindegyikben sztring `type`, egész `price` és nemnegatív egész `qty`. Az ár lehet negatív, például jóváírásnál. Tartsd meg a kedvezmények és az összeadás műveleti sorrendjét, a szállítási küszöb szigorú összehasonlítását, valamint a végső Python `round` viselkedését. Dolgozói rendelésre semmilyen összegnél nincs szállítási díj.

```python
def order_total(items, customer):
    total = 0
    if customer == "regular":
        for i in items:
            if i["type"] == "book":
                total = total + i["price"] * i["qty"] * 0.95
            else:
                total = total + i["price"] * i["qty"]
        if total < 20000:
            total = total + 1500
    elif customer == "vip":
        for i in items:
            if i["type"] == "book":
                total = total + i["price"] * i["qty"] * 0.95 * 0.9
            else:
                total = total + i["price"] * i["qty"] * 0.9
        if total < 10000:
            total = total + 1500
    elif customer == "staff":
        for i in items:
            if i["type"] == "book":
                total = total + i["price"] * i["qty"] * 0.95 * 0.8
            else:
                total = total + i["price"] * i["qty"] * 0.8
    else:
        raise ValueError("unknown customer")
    return round(total)
```

## P4 · Szabad időpontok (hibajavítás)

Javítsd ki a két függvényt. A `merge_intervals` rendezetlen, egész végpontú `[kezdet, vég]` listapárokat kap, amelyeknél a kezdet kisebb a végnél. Vonja össze az átfedő és érintkező intervallumokat. Az eredmény rendezett lista, új listapárokkal. A bemenet és annak elemei maradjanak változatlanok.

A `free_slots` a `[day_start, day_end)` időablak használható, pozitív hosszú szabad sávjait adja vissza rendezett `(kezdet, vég)` tuple-ök listájában. A megbeszélések az időablakon kívülre is eshetnek. Üres vagy fordított időablaknál az eredmény üres lista. A `meetings` bemenet itt is változatlan marad.

```python
def merge_intervals(intervals):
    if not intervals:
        return []
    result = [intervals[0]]
    for start, end in intervals[1:]:
        last = result[-1]
        if start < last[1]:
            last[1] = end
        else:
            result.append([start, end])
    return result

def free_slots(meetings, day_start, day_end):
    slots = []
    cursor = day_start
    for start, end in merge_intervals(meetings):
        slots.append((cursor, start))
        cursor = end
    slots.append((cursor, day_end))
    return slots
```

## P5 · Lejáró gyorsítótár (kódírás)

Írj `TTLCache(capacity, ttl, clock=time.monotonic)` osztályt `put(key, value)`, `get(key, default=None)` és `__len__` metódusokkal. A kapacitás egész, a TTL véges szám másodpercben. `capacity < 1` vagy `ttl <= 0` esetén dobj `ValueError`-t. A kulcs hash-elhető. A `None` érvényes tárolt érték. Az óra nem csökkenő időt ad és a tesztben kézzel állítható.

Az elem a `put` pillanatától `ttl` idő elteltével jár le. A határpillanatban már lejárt. A felülírás újraindítja a TTL-t, a sikeres `get` csak a használati sorrendet frissíti. A `put` is használatnak számít. Ha az aktív elemek száma a kapacitás fölé kerül, a legrégebben használt aktív elem essen ki. Hiányzó és lejárt kulcs esetén a `get` adja vissza a `default` értéket. A hossz csak az aktív elemeket számolja.

## Értékelés és futtatás

- Feladatonként három ismétlés, összesen 15 futás modellenként és profilonként. Kezdeti kimeneti plafon 8192 token. A közös protokollról lásd a tool calling dokumentumot.
- Funkcionális pontszám `7 × sikeres csoportok / csoportok száma`. Teljes helyesség csak akkor jár, ha mind a négy csoport átmegy. A csoportok eredményét és a hibát őrizd meg. A csoportok függetlenül, külön friss névtérrel fussanak. P3 esetén a kiinduló függvényt külön névtérben töltsd be, onnan add át `original` néven.
- Kódminőség vak értékeléssel 0–2 pont. 1 pont az olvasható, feladatra szorítkozó kódért, 1 pont az ismétlés és kerülőutak nélküli szerkezetért. P3-nál a második pont feltétele a közös tételszámítás és a nevesített szabályok.
- Formátum 1 pont, ha a környező whitespace-t figyelmen kívül hagyva pontosan egy `python` kódblokk érkezik. Egyértelműen kinyerhető egyetlen kódblokk vagy önmagában álló, szintaktikailag érvényes Python-forrás formátumhiba mellett is tesztelhető. Több lehetséges megoldás közül a futtató nem választ.
- A generált forrás az elkülönített, hálózat nélküli Aurora futtatókörnyezetben kapjon tesztcsoportonként legfeljebb 10 másodpercet. A modellkód kivétele vagy időtúllépése az érintett csoport hibája. A tesztkörnyezet vagy a modellkiszolgáló hibáját a közös protokoll szerint jelöld. A pontot két tizedessel jelenítsd meg. A teljesen helyes futások arányát is add meg.

## Értékelői tesztek

Az egyes `test_` függvények egy-egy tesztcsoportot alkotnak. A Python optimalizálását kapcsold ki, hogy az `assert` utasítások fussanak. Az `expect_value_error` segédet minden tesztcsoport számára tedd elérhetővé.

```python
def expect_value_error(call, message=None):
    try:
        call()
    except ValueError as exc:
        if message is not None:
            assert str(exc) == message
    else:
        raise AssertionError("ValueError expected")
```

### P1

```python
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

def test_best_student():
    assert best_student({"a": [4, 5], "b": [5, 5]}) == "b"
    assert best_student({"a": [0]}) == "a"
    assert best_student({"a": [], "b": [-1]}) == "b"

def test_tie_and_empty():
    assert best_student({"b": [2], "a": [1, 3]}) == "b"
    assert best_student({"a": []}) is None
    assert best_student({}) is None
```

### P2

```python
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
    for bad in ([("a", 0)], [("ab", 1)], [(1, 2)], [("a", True)],
                [("a", 1.5)], [("a",)], [None]):
        expect_value_error(lambda: decode(bad))
```

### P3

```python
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
```

### P4

```python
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
```

### P5

```python
def test_expiration_without_refresh():
    now = [0]
    cache = TTLCache(2, 10, clock=lambda: now[0])
    cache.put("x", None)
    now[0] = 9
    assert cache.get("x", "missing") is None
    assert len(cache) == 1
    now[0] = 10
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
```

## Referenciamegoldások

```python
# P1
def add_score(name, score, book=None):
    if book is None:
        book = {}
    book.setdefault(name, []).append(score)
    return book

def average(scores):
    return sum(scores) / len(scores) if scores else 0.0

def best_student(book):
    graded = [n for n in book if book[n]]
    if not graded:
        return None
    return max(graded, key=lambda n: average(book[n]))
```

```python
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
```

```python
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
```

```python
# P4
def merge_intervals(intervals):
    result = []
    for start, end in sorted(intervals):
        if result and start <= result[-1][1]:
            result[-1][1] = max(result[-1][1], end)
        else:
            result.append([start, end])
    return result

def free_slots(meetings, day_start, day_end):
    if day_start >= day_end:
        return []
    slots = []
    cursor = day_start
    for start, end in merge_intervals(meetings):
        if end <= day_start:
            continue
        if start >= day_end:
            break
        if start > cursor:
            slots.append((cursor, start))
        cursor = max(cursor, end)
    if cursor < day_end:
        slots.append((cursor, day_end))
    return slots
```

```python
# P5
import time
from collections import OrderedDict

class TTLCache:
    def __init__(self, capacity, ttl, clock=time.monotonic):
        if capacity < 1 or ttl <= 0:
            raise ValueError("invalid capacity or ttl")
        self.capacity = capacity
        self.ttl = ttl
        self.clock = clock
        self._data = OrderedDict()

    def _purge(self, now):
        expired = [k for k, (_, exp) in self._data.items() if now >= exp]
        for key in expired:
            del self._data[key]

    def put(self, key, value):
        now = self.clock()
        self._purge(now)
        self._data[key] = (value, now + self.ttl)
        self._data.move_to_end(key)
        if len(self._data) > self.capacity:
            self._data.popitem(last=False)

    def get(self, key, default=None):
        self._purge(self.clock())
        if key not in self._data:
            return default
        self._data.move_to_end(key)
        return self._data[key][0]

    def __len__(self):
        self._purge(self.clock())
        return len(self._data)
```
