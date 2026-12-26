# Aurora Community Benchmark — Phase 0

**v0.1 — Feltáró reprodukciós tesztcsomag.** Nem külső környezetben minősített kiadás. [English](README.md) · [Miért „kabát”?](docs/coat.hu.md).

A cél az eredeti, magyar nyelvű Phase 0 gyakorlati feladatsor átadása más futtatókörnyezetre. A feladatok, a kabátok, a szintetikus adatok, a naptárpontozás és a Python-tesztek a hitelesített v0.12 csomagból változatlanul kerültek át. A hardverhez kötött folyamatfelügyeletet, GPU-telemetriát és az egyedi modelladaptereket ez a jelölt nem reprodukálja. A mellékelt helyi HTTP-adapter kompatibilitása korlátozott; tényleges külső modellfuttatás még nem történt.

## Indítás

A kliens Linuxon vagy macOS-en futtatható, Python 3.12 javasolt. Hozz létre virtuális környezetet, telepítsd a `requirements.txt` függőségeit, majd futtasd az önellenőrzéseket az angol README szerint. Másold a `metadata.example.json` fájlt `metadata.local.json` néven, és add meg a modell, a kvantálás, a futtatómotor, a chat-sablon, a hardver és a tényleges beállítások adatait. Ismeretlen adatot jelölj ismeretlennek, ne találgass.

A saját helyi inference szerveredet külön indítsd, egy modellt és egy slotot használva, 16 384 token kontextussal, spekulatív generálás/MTP nélkül. A `MANIFEST` változó értéke a külön átadott, elvárt manifest SHA-256 lenyomata legyen. Futtasd először a Bare, majd a Coated-HU profilt külön kimeneti könyvtárba:

```sh
python -B run.py --manifest-sha256 "$MANIFEST" --model YOUR_API_MODEL_ID --port 8080 --profile bare --metadata metadata.local.json --output runs/bare
python -B run.py --manifest-sha256 "$MANIFEST" --model YOUR_API_MODEL_ID --port 8080 --profile coated-hu --metadata metadata.local.json --output runs/coated-hu
```

A DGX Spark és az MLX futtatóadapterét nem mellékeljük; a tesztkészlet saját környezethez is átültethető. Az integrációval megbízott ember vagy AI-asszisztens kiindulópontja az [AGENTS.md](AGENTS.md). Az adapter 127.0.0.1-en ér el OpenAI-kompatibilis alakú, nem streamelt végpontot. Nem minden kompatibilisnek nevezett backend használ azonos protokollt. A `--check-input-tokens` kapcsoló a llama.cpp saját ellenőrző végpontját igényli; nélküle a tényleges kontextuskeret nincs függetlenül ellenőrizve. Az adapter szerződését és eltérési határait az [integrációs leírás](docs/integration.md) tartalmazza.

## Mit kapunk?

A 17 pontozott feladat maximális összpontja 170: szándékértés 60, eszközhasználat 60, Python 50. A C7 diagramkészítés külön, pontozatlan demonstráció. Az [eredményátadási útmutató](docs/result-format.md) és az `examples/result-envelope.json` üres minta segíti a külső eredmények összevetését. A `summary.json` és `events.jsonl` a nyers bizonyítékokat és az előzetes naptárpontozást rögzíti. A teljes pontszámhoz külön vak értékelés és izolált Python-tesztelés szükséges. A technikai kiesés nem automatikusan nulla pont. A részletes értékelési szempontrendszert az [értékelési útmutató](docs/evaluation.md) és az eredeti magyar feladatspecifikációk tartalmazzák.

A generált Python-kódot soha ne futtasd a gazdagépen. A külön értékelő nem root x86-64 Ubuntu, Python 3.12 és Bubblewrap környezetet igényel, sikeres referencia-előellenőrzéssel; ellenséges kód elleni teljes körű védelemre nem minősített. A modell nem kap valós naptárat, shellt, fájlrendszer-hozzáférést vagy referenciaanyagokat. Megosztás előtt a naplókból távolítsd el a privát adatokat, beleértve a nyers reasoning tartalmat is. A nyilvános hozzáférés nem jelent automatikusan nyílt forráskódú licencet. Általános újrafelhasználási licenc még nincs kiválasztva; a megállapodott kutatási együttműködésen túli adaptációról és továbbterjesztésről egyeztess a projekt gazdájával. A csomag nem külső futtatókörnyezetre vagy biztonságra minősített termék.

Kutatási előzetes: https://github.com/ideakodesoft-ai-lab/aurora-research-preview-hu
