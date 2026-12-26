# Aurora Community Benchmark — Phase 0

[Magyar](#magyar) · [English](#english) · [Külön magyar útmutató](README.hu.md)

## Magyar

**v0.1 — Feltáró reprodukciós tesztcsomag (külső környezetben még nem minősített kiadás).** iDea.Kode.Soft / Ada Hybrid Lab. [Miért „kabát”?](docs/coat.hu.md)

**Mire való?** Az Aurora azt vizsgálja, hogy egy magánszemély számára ténylegesen hozzáférhető hardveren melyik lokális nyelvi modell milyen feladatra alkalmas egy hibrid ember–AI fejlesztőrendszerben. A használható eredmény megbízhatósága, előállítási ideje és erőforrásigénye fontosabb, mint önmagában a generálási sebesség. Ez nem általános modellranglista.

**A közösségi csomag célja:** nem minden rendszerre kész futtató, hanem kiindulópont ahhoz, hogy saját AI-asszisztensed segítségével elkészíthesd a saját hardveredhez, futtatómotorodhoz és modelljeidhez illeszkedő adaptert. Az asszisztens az [AGENTS.md](AGENTS.md) fájlból induljon. Az eredeti Phase 0 során kilenc modellt vizsgáltunk; nyolc teljes Bare/Coated-HU futáspár készült, a kilencedik elérte a futási időkorlátot. A közzétett hordozható kiadás külső modellfuttatása ettől külön kérdés.

A Phase 0 az első feltáró mérési szakasz: 17 magyar nyelvű, modellfüggetlen feladat három területen — szándékértelmezés (T), szintetikus naptári eszközhasználat (C) és Python-programozás (P) —, valamint egy külön, pontozatlan diagramkészítési próba (C7). A modelleket kiegészítő rendszerkontextus nélkül (Bare) és azonos, rögzített magyar kontextuscsomaggal (Coated-HU, azaz „kabátban”) vizsgáljuk. A kabát hatása az egyik vizsgált tényező, nem a kutatás kizárólagos célja.

**Miért érdemes kipróbálnod?** A saját modelledről és futtatókörnyezetedről feladatonként láthatod, hol teljesít jól, hol hibázik, és érdemes-e kiegészítő kontextust adnod neki. A futtatás a válaszokat és az eszközeseményeket rögzíti; a teljes pontozáshoz külön vak értékelés és izolált Python-tesztelés kell. Az eredményeket óvatosan összevetheted [az első feltáró mérésünkkel](https://github.com/ideakodesoft-ai-lab/aurora-research-preview-hu). Az önkéntesen megosztott, megtisztított eredmények segíthetnek azonosítani a futtatókörnyezetek közötti eltéréseket, a módszer korlátait és a további vizsgálatok irányát. Egyetlen seed, feltételenként egy futás, eltérő adapterek és egy vak AI-bíráló alapján nem igazolható oksági összefüggés vagy statisztikai szignifikancia. Kis pontkülönbségeket ne tekints döntőnek.

A kutatás egyben az ember–AI együttműködés gyakorlati kísérlete is: a feladatötletek emberi kezdeményezésből, a módszertan és implementáció AI-segítséggel született. A projekt történetét és az emberi felügyelet szerepét a fenti kutatási előzetes ismerteti.

**Mit tartalmaz ez a kiadás?** Az eredeti magyar nyelvű Phase 0 feladatsor hordozható kiadása. A hitelesített v0.12 archívumból változatlanul átvettük a feladatjegyzéket, a kabátok szövegét, a szintetikus tesztadatokat, a naptárfeladatok pontozását és a Python-teszteket, illetve referenciaimplementációkat. Ez a kiadás **nem** reprodukálja az eredeti hardverspecifikus folyamatfelügyeletet, GPU-telemetriát és az összes modellspecifikus adaptert. A mellékelt helyi HTTP-adapter kompatibilitása szándékosan korlátozott. A hordozható kiadással tényleges modellfuttatás és külső futtatókörnyezet-minősítés még nem történt. DGX Spark- és MLX-adaptert nem mellékelünk; a feladatok és az értékelési anyagok a mellékelt klienstől függetlenül is átültethetők más rendszerbe.

Az integrációval megbízott ember vagy AI-asszisztens kiindulópontja az [AGENTS.md](AGENTS.md). Az eredmények átadásához lásd az [eredményformátum leírását](docs/result-format.md).

### Gyors indítás (Linux/macOS kliens, Python 3.12 javasolt)

```sh
python3.12 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -B -m unittest -v selftest test_pilot test_coat test_full test_community
cp metadata.example.json metadata.local.json
# Szerkeszd a metadata.local.json fájlt, és indítsd el a saját izolált helyi modellszerveredet.
```

A metaadatokban rögzítsd a modellt, a kvantálást, a futtatómotort, a beszélgetési sablont, a hardvert és a tényleges beállításokat. Ismeretlen adatot jelölj ismeretlennek, ne találgass.

Megbízható Git-commitból indulj ki. Ha rendelkezésre áll külön átadott ellenőrzőösszeg, vesd össze vele a `SHA256SUMS` fájl lenyomatát. A fájlok integritását Linuxon a `sha256sum -c SHA256SUMS`, macOS-en a `shasum -a 256 -c SHA256SUMS` paranccsal ellenőrizd. A `MANIFEST` változó értéke az elvárt manifest SHA-256 lenyomata legyen. Ha külön átadott lenyomat nélkül, megbízható Git-commitból dolgozol, a következő parancs csak helyi ellenőrzési alapot hoz létre, nem a hitelesség független bizonyítékát:

```sh
MANIFEST=$(python -c 'import hashlib; print(hashlib.sha256(open("SHA256SUMS","rb").read()).hexdigest())')
```

A szerver legyen elérhető a 127.0.0.1 címen, és a válaszában pontosan a `--model` kapcsolóval megadott modellazonosítót adja vissza. Egy betöltött modellt, egy kiszolgálási helyet (slot), 16 384 tokenes kontextust és kikapcsolt spekulatív generálást/MTP-t használj. Dokumentáld a tényleges reasoning-beállításokat és a beszélgetési sablont. Először a Bare, majd a Coated-HU profilt futtasd, külön kimeneti könyvtárba:

```sh
python -B run.py --manifest-sha256 "$MANIFEST" --model YOUR_API_MODEL_ID --port 8080 --profile bare --metadata metadata.local.json --output runs/bare
python -B run.py --manifest-sha256 "$MANIFEST" --model YOUR_API_MODEL_ID --port 8080 --profile coated-hu --metadata metadata.local.json --output runs/coated-hu
```

A `--check-input-tokens` kapcsoló a llama.cpp saját tokenszámláló végpontját igényli; nélküle a tényleges bemeneti tokenkeret nincs függetlenül ellenőrizve. A kliens a következő paramétereket kéri: `seed=17`, `temperature=0.3`, `top_p=0.95`, `reasoning_effort=low`, `cache_prompt=false`. Ezek kért beállítások, nem bizonyítékai annak, hogy a futtatómotor pontosan így működik. A T/C/C7 válaszok tokenkorlátja 4096, a P feladatoké 8192. Minden feladat friss beszélgetésből indul. Eszközhasználatnál legfeljebb négy forduló és három továbbított hívás engedélyezett. A profil kliensoldali időkorlátja 3600 másodperc (már betöltött szerver, csak a kliens feladatciklusa). Nincs automatikus újrapróbálkozás, kivéve a feladatban meghatározott, modell által kezdeményezett ismételt hívást. Az adapter nem streamelt, OpenAI-kompatibilis alakú végpontot vár; nem minden ilyen backend működik azonos módon. Részletek: [integrációs követelmények](docs/integration.md).

### Értékelés és bizonyítékok

A 17 pontozott feladat maximális összpontszáma 170: szándékértelmezés (T) 60, eszközhasználat (C) 60, Python (P) 50 pont. A C7 diagramkészítés külön, pontozatlan szintetikus demonstráció. A `events.jsonl` a kéréseket és a base64-kódolt nyers válaszokat, a `summary.json` a végső szöveget, az eszközeseményeket, az előzetes naptárpontozást, a tokenhasználatot és a C7 artefaktum hashét rögzíti. A teljes adatgyűjtés nem jelenti automatikusan a feladatok sikeres teljesítését. A hiányzó, nem támogatott vagy infrastruktúrahiba miatt kieső eredmény nem automatikusan nulla pont. A teljes pontszámhoz külön vak értékelés és izolált Python-funkcionalitási tesztelés szükséges; ez a kiadás nem készít automatikusan összpontszámot.

Az [értékelési útmutató](docs/evaluation.md) és az eredeti magyar feladatspecifikációk tartalmazzák a pontozási szabályokat. Az [eredményátadási útmutató](docs/result-format.md) és az [üres JSON-minta](examples/result-envelope.json) segíti a külső eredmények összevetését.

### Biztonság, adatkezelés és felhasználási feltételek

A modellnek ne adj hozzáférést a repository böngészéséhez, az értékelői referenciaanyagokhoz, valós naptárhoz, parancsértelmezőhöz (shell) vagy fájlrendszerhez. A mellékelt memóriabeli eszközök szintetikusak. A generált Python-kódot soha ne futtasd közvetlenül a gazdagépen. Az eredeti külön Bubblewrap-értékelőhöz nem root jogosultságú x86-64 Ubuntu, Python 3.12 és sikeres referencia-előellenőrzés szükséges. Az értékelő nem minősített, ellenséges kód elleni teljes körű védelemre alkalmas rendszer; ne kerüld meg a korlátozásait. Nem megbízható kódhoz használj eldobható, izolált gépet.

Csak megtisztított kimeneteket, modell- és futtatókörnyezeti metaadatokat, valamint az összehasonlításhoz szükséges hasheket oszd meg; a nyers válaszok gondolkodási nyomokat (reasoning) is tartalmazhatnak. A nyilvános hozzáférés nem jelent automatikusan nyílt forráskódú licencet. Általános újrafelhasználási licenc még nincs kiválasztva; a megállapodott kutatási együttműködésen túli adaptációról és továbbterjesztésről egyeztess a projekt gazdájával. A csomagot jelen állapotában adjuk közre, külső futtatókörnyezeti kompatibilitási garancia és biztonsági minősítés nélkül.

---

## English

**v0.1 — Exploratory Reproduction Kit (not externally qualified).** iDea.Kode.Soft / Ada Hybrid Lab. [Magyar útmutató](#magyar) · [Coat concept](docs/coat.en.md).

**What is this for?** Aurora investigates which local language model is suitable for which task in a hybrid human–AI development system, on hardware an individual can actually operate. Reliability, time and resource cost of obtaining a usable result matter more than decoding speed alone. This is not a universal model leaderboard.

**Purpose of the community kit:** it is not a universal ready-to-run harness, but a starting point for building an adapter for your own hardware, runtime and models with the help of your own AI assistant. The assistant should start with [AGENTS.md](AGENTS.md). The original Phase 0 examined nine models: eight complete Bare/Coated-HU pairs, with the ninth reaching the operational deadline. External inference with this portable release is a separate question.

Phase 0 is the first exploratory measurement stage: 17 model-independent Hungarian-language tasks across three areas — intent understanding (T), synthetic calendar tool use (C), and Python programming (P) — plus a separate unscored chart demo (C7). Models are evaluated without the supplemental system context (Bare) and with the same fixed Hungarian context package (Coated-HU, the “coat”). The coat's effect is one investigated factor, not the sole research objective.

**Why run it?** Examine where your own model and runtime succeed or fail, task by task, and whether supplemental context is useful. The run captures responses and tool events; full scoring requires separate blind review and isolated Python testing. Compare your findings cautiously with [our initial exploratory results](https://github.com/ideakodesoft-ai-lab/aurora-research-preview-en). Voluntarily shared, sanitized results may help identify differences across configurations, methodological limitations and directions for further investigation. One seed, one run per condition, different adapters and a single blind AI judge do not establish causality or statistical significance. Do not treat small score differences as decisive.

The project is also a practical experiment in human–AI collaboration: task ideas originated with the human lead, and the methodology and implementation were developed with AI assistance. The research preview above describes the project's history and the role of human oversight.

**What does this release contain?** A portable extraction of the original Hungarian Phase 0 exploratory benchmark. It preserves the exact task registry, coat texts, synthetic fixtures, calendar scoring and Python test/reference files from the verified v0.12 archive. It does **not** reproduce the original hardware-specific supervisor, telemetry or every model-specific adapter. The supplied local HTTP adapter has a deliberately narrow compatibility contract. No external runtime or real model has been validated with this portable extraction yet. DGX Spark and MLX adapters are not included. The task registry, fixtures and scoring material may be adapted to a local stack independently of the bundled client.

For integration assistants, start with [AGENTS.md](AGENTS.md). For return data, see [result format](docs/result-format.md).

### Quick start (Linux/macOS client; Python 3.12 recommended)

```sh
python3.12 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -B -m unittest -v selftest test_pilot test_coat test_full test_community
cp metadata.example.json metadata.local.json
# Edit metadata.local.json and start your own isolated local inference server.
```

Use a trusted source commit and verify its `SHA256SUMS` against the separately supplied digest when available. Run `sha256sum -c SHA256SUMS` (Linux) or `shasum -a 256 -c SHA256SUMS` (macOS). Set `MANIFEST` to the expected manifest digest. If using a trusted Git commit without a separately supplied digest, `MANIFEST=$(python -c 'import hashlib; print(hashlib.sha256(open("SHA256SUMS","rb").read()).hexdigest())')` establishes the local baseline only, not independent proof of authenticity. The server must be reachable at 127.0.0.1 and return the exact `--model` ID in its completion envelope. Configure one loaded model, one slot, 16,384-token context, no speculative decoding/MTP, and document effective reasoning and template settings. Example:

```sh
python -B run.py --manifest-sha256 "$MANIFEST" --model YOUR_API_MODEL_ID --port 8080 --profile bare --metadata metadata.local.json --output runs/bare
python -B run.py --manifest-sha256 "$MANIFEST" --model YOUR_API_MODEL_ID --port 8080 --profile coated-hu --metadata metadata.local.json --output runs/coated-hu
```

`--check-input-tokens` enables the original llama.cpp-specific token-count endpoint; without it actual input budget is not independently checked. The client sends `seed=17`, `temperature=0.3`, `top_p=0.95`, `reasoning_effort=low`, `cache_prompt=false`; these are requests, not proof of effective backend behavior. T/C/C7 caps 4096, P cap 8192; each task starts fresh, four turns/three forwarded calls maximum for tools. The client profile deadline is 3600 s (server already loaded, client-loop scope only). No retry, except the specified model-driven fixture retry. See [integration contract](docs/integration.md).

### Evaluation and evidence

17 scored tasks (T=60, C=60, P=50); C7 is a separate unscored synthetic visualization demo. `events.jsonl` captures requests and base64 raw responses; `summary.json` records final text, tool events, preliminary calendar scores, usage and C7 artifact hash. A complete capture is not a successful score. Missing/unsupported/infrastructure results are not zeros. Full blind review and Python functionality evaluation are separate; no aggregate score is automatically produced by this candidate. See [evaluation](docs/evaluation.md).

Never give the model repository browsing, the evaluator references, a real calendar, a shell, or filesystem access. The provided in-memory tools are synthetic. Never execute generated Python on the host. The original separate Bubblewrap evaluator requires a non-root x86-64 Ubuntu Python 3.12 environment and successful reference preflight. It is not a hostile-code-proof grader. Do not bypass these restrictions. Use a disposable isolated machine for untrusted code.

Share only redacted outputs, model/runtime metadata and the hashes needed for comparison; raw responses may contain reasoning traces. Public availability does not imply an open-source license. No general reuse license has been selected; contact the project owner for permission to redistribute or adapt beyond an agreed research collaboration. This kit is supplied as-is, with no external runtime compatibility or security certification.
