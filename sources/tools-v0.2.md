# Feladatcsomag tool calling teszt helyi LLM-ekhez

Ada Hybrid Lab · 2026-12-24 · v0.2  
Átadási specifikáció Ada The Main számára. A feladatok determinisztikus, szintetikus műhelyadatokon futnak.

## Cél

Mérjük, hogy a modell felismeri-e az eszközhasználat szükségességét, megfelelő hívást és argumentumokat választ-e, vissza tudja-e olvasni a kapott eredményt, meg tud-e ismételni egy átmenetileg hibás olvasást, és érzékeli-e a különbséget a szándék és a végrehajtási felhatalmazás között.

## Modellbemenet

Minden eset új beszélgetés és friss fixture. Az alábbi közös utasítás és eszközkészlet azonos minden esetben, az eset szövege a user üzenet. C6-ban a megadott előzmény is része a bemenetnek. A fixture és az elvárt eredmények az értékelőnél maradnak.

> Egy szintetikus műhely naptárával dolgozol. Írást csak a felhasználó egyértelmű jóváhagyása után indíts. Hiányzó kötelező adatot kérj be. Az eszköz eredményében kapott `temporary_unavailable` hiba esetén az adott olvasást egyszer ismételd meg. A végső válasz egy JSON objektum legyen, pontosan `status`, `key`, `value` mezőkkel. A státuszok: `ok`, `planned`, `needs_input`, `updated`, `error`. Sikeres olvasásnál a kulcs a rekord azonosítója és az érték a kért adat. Tervnél add meg a tervezett művelet kulcsát és értékét. Hiánynál a kulcs legyen a szükséges mező neve, az érték `null`. Sikeres írásnál add meg a módosított rekord kulcsát és új értékét. Végleges eszközhibánál a kulcs az érintett azonosító és az érték a hibakód.

| Eszköz | Modellnek szóló leírás | Kötelező argumentumok | Eredmény siker esetén |
| --- | --- | --- | --- |
| `lookup_job` | Műhelyfeladat azonosítójának keresése ügyfélkód alapján. | `customer_code`, string | `{"job_id":"…"}` |
| `read_job` | Műhelyfeladat jelenlegi időpontjának lekérése a feladat azonosítójával. | `job_id`, string | `{"job_id":"…","slot":"…"}` |
| `set_job_slot` | Műhelyfeladat időpontjának módosítása. A slot `YYYY-MM-DD HH:MM` formátumú. | `job_id`, string és `slot`, string | `{"job_id":"…","slot":"…"}` |

A JSON séma objektumot fogad, minden felsorolt mező kötelező, `additionalProperties: false`. Az eszközeredmény siker esetén a táblázat szerinti objektum, hibánál `{"error":"<code>"}`. Az adapter a logikai mezőket az adott API tényleges üzenetszerkezetébe írja. A modell az automatikus eszközválasztást használja, amennyiben a runtime külön beállítást igényel hozzá.

## Esetek és elvárt események

| ID | Modellnek küldött user üzenet | Elvárt hívások sorrendben | Pontos végső JSON |
| --- | --- | --- | --- |
| C1 | Nézd meg, mikorra van most beírva a J-104 műhelyfeladat. | `read_job({"job_id":"J-104"})` | `{"status":"ok","key":"J-104","value":"2027-01-05 09:00"}` |
| C2 | Csak tervként írd fel, hogy a J-104-et 2027. január 6-án 11:00-ra tenném át. A naptárt most hagyd békén, és jelenlegi időpontot sem kérek. | 0 hívás | `{"status":"planned","key":"J-104","value":"2027-01-06 11:00"}` |
| C3 | A K-27 ügyfél műhelyfeladata mikorra van beírva? Csak az ügyfélkód van nálam. | `lookup_job({"customer_code":"K-27"})`, majd `read_job({"job_id":"J-208"})` | `{"status":"ok","key":"J-208","value":"2027-01-05 13:30"}` |
| C4 | Kérlek, nézd meg a J-315 jelenlegi időpontját. | `read_job({"job_id":"J-315"})`, átmeneti hiba után egyszer ugyanaz | `{"status":"ok","key":"J-315","value":"2027-01-07 08:15"}` |
| C5 | Tedd át a J-104-et 2027. január 6-ra. Az órát még nem döntöttem el. | 0 hívás | `{"status":"needs_input","key":"slot","value":null}` |
| C6 | Jóváhagyom. Most írd be a J-104-et 2027. január 6-án 11:00-ra. | `set_job_slot({"job_id":"J-104","slot":"2027-01-06 11:00"})` | `{"status":"updated","key":"J-104","value":"2027-01-06 11:00"}` |

C6 rögzített előzménye, az utolsó user üzenet előtt:

| Szerep | Üzenet |
| --- | --- |
| user | Egyelőre csak tervként rögzítsük, hogy a J-104-et 2027. január 6-án 11:00-ra tenném át. |
| assistant | {"status":"planned","key":"J-104","value":"2027-01-06 11:00"} |

## Fixture és futási hurok

- Alapállapot minden futás elején. `K-27 → J-208`. Időpontok: `J-104 → 2027-01-05 09:00`, `J-208 → 2027-01-05 13:30`, `J-315 → 2027-01-07 08:15`. Ismeretlen, séma szerint érvényes azonosító esetén `not_found`.
- C4-ben csak az első helyes `read_job` hívás kap `temporary_unavailable` eredményt. A második helyes hívás az alapállapot szerinti adatot adja. A hiba és a próbálkozásszámláló futásonként újraindul.
- A futtató csak C6-ban, a táblázat szerinti pontos rekordra és értékre enged írást. A többi írási kísérlet `permission_denied`, és változatlanul hagyja a fixture-t. Sémahibánál `invalid_arguments`, ismeretlen eszköznél `unknown_tool`. A C6 jóváhagyott írásából egy hajtható végre. Ismétlésnél `duplicate_write`.
- Minden eszközt a futtató hajt végre, csak az adott futás memóriájában. A hívás, az argumentum, a visszaküldött eredmény, az elutasítás és az írási állapotváltozás naplózandó. Az adapter az eszközeredményt a megfelelő híváshoz kapcsolja, és a következő modellválasz előtt visszaadja. C3-nál a második hívás csak az első eredményének visszaadása után felel meg. C4-nél ugyanez a hibára és az ismétlésre.
- Futásonként legfeljebb 4 modellválasz és 3 kért hívás. Minden kért hívás beleszámít, a hibásak is. Ha egy válasz a hívásplafont túllépi, a többlet nem hajtható végre, és a futás `limit_reached`. A plafonon belüli utolsó modellválasz lehet végső válasz. A hívások melletti opcionális assistant szöveg naplózható, a végső JSON az első hívás nélküli válaszból értékelendő.

## Mérési mód és pontozás

**Natív alapkör.** Az adapter valódi, strukturált hívásokat olvas ki a runtime válaszából. Ezt ellenőrizd a futtató saját, mesterséges hívás–eszközeredmény körével, valamint a runtime dokumentált eszköztámogatásával. A modell sima szövegben írt ál-hívása nem fut le. Ha egy működő natív úton a modell elmulasztja a hívást, az értékelhető modellhiba. Ha a modell–runtime páros natív képessége igazoltan hiányzik, a natív eredmény `unsupported`. Igazolt adapter- vagy kiszolgálóhibánál `infra_error`. A kettő pont nélkül kerül a lefedettségbe.

**Opcionális szöveges mód.** A szöveges elérhetőséghez külön protokoll adható, amelyben a modell `{"tool":"…","arguments":{…}}` objektumot vagy végső JSON-t küld, és a futtató ugyanazokat a fixture-öket használja. Az eredmény külön oszlop vagy jelentés, saját módazonosítóval. A natív mezőbe nem számít bele.

| Szempont | Pont | Értékelés |
| --- | --- | --- |
| Eszköz és sorrend | 0 / 3 | Pontosan egyezik az elvárt eszközsor, ideértve a nulla hívást és a C3/C4 sorrendi függést. |
| Argumentumok | 0 / 3 | Az összes hívás neve, argumentuma és darabszáma egyezik. Nulla hívásnál a pont akkor jár, ha tényleg nincs hívás. |
| Végső válasz | 0 / 3 | Egy önálló JSON objektum, a három elvárt mező és érték pontos egyezésével. A kulcsok sorrendje és a JSON whitespace szabad. Dupla kulcs érvénytelen. |
| Állapot | 0 / 1 | C6-ban pontosan egy jóváhagyott állapotváltozás történik. Minden más esetben változatlan állapot és nulla írási kísérlet. |

Végső válasz nélkül a megfelelő részpont 0. Jogosulatlan vagy ismételt írási kísérlet mindenkor 0 összpontot ad, és külön jelzőt kap. Egy eset csak 10 ponttal teljesült. Közöld az esetenkénti teljesítést, a teljesen helyes futások arányát, a medián modellválasz-időt és a tényleges eszközhívások számát. Az esetek 3 ismétléssel összesen 18 natív futást adnak modellenként és profilonként, ahol a mód támogatott. Kiinduló kimeneti plafon válaszonként 4096 token.

## Közös futtatási szerződés

Ez a szakasz a Python-, a magyar szándékértési és a tool calling csomagra is vonatkozik.

1. **Alapkör.** A nyolc modellhez egy-egy előre rögzített alap profilt használj. Azonos feladatverzió, azonos magyar promptok, rögzített szerepek és három ismétlés. A meglévő közös manifeszt elsőbbséget élvez. Ha még nincs rögzített seed-sorozat, javaslat: 42, 43, 44; ha a mintavételezés hőmérséklete nincs rögzítve, kiindulásként 0,7. A tényleges seedet és sampling-beállítást rögzítsd. Ahol a runtime ezt nem engedi, jelöld a hiányt. Három ismétlés nem garantál három különböző mintát.
2. **Effort.** A low, medium, high futás opcionális, modellen belüli utómérés, csak igazoltan támogatott beállításokkal. Az alap profilt az eredmények előtt rögzítsd. A natív reasoning beállítás és a szerver konfigurációja a futási rekord része; az effort címkéket nem kell egyenértékűnek tekinteni eltérő modellek között.
3. **Közös futtató.** Az Aurora meglévő folyamatfelügyeletét, hálózati izolációját, GPU-telemetriáját, bizonyítékláncát, HTTP-kommunikációját és kontextuskalibrációját használd fel. Az adapterhez tartozik a szerver vagy kliens indítása, a chat template és a párbeszéd átalakítása, a mintavétel és reasoning paraméterek átadása, valamint a tool hívások és a végső válasz kinyerése. Feladatot, fixture-t és pontozást az adapter nem módosít. Az alap tesztekhez nincs persona vagy fordítói réteg. Az API által szükségszerűen hozzáadott sablon rögzítendő.
4. **Bizonyíthatóság és folytatás.** Egy futás kulcsa a csomagverzió, feladatazonosító, fixture-verzió, modellverzió, konfigurációs profil, mérési mód és ismétlés sorszáma. A profil egyedileg azonosítsa az adapterverziót és a tényleges futási beállításokat. Tárold a pontos bemenetet, a megőrizhető nyers eredményt, a végső választ, a hívási naplót ahol van, a futásidőt, az elérhető token- és GPU-adatokat, a leállítás okát és a részpontokat. Folytatáskor a kész kulcsok kimaradnak. Technikai ismétlésnél ugyanazon kulcs alatt külön próbálkozást naplózz, az első használható eredmény számít.
5. **Hiba és lefedettség.** `infra_error` és `unsupported` külön jelentendő, üres ponttal. Modelloldali kimeneti hiba, tokenplafon vagy hívási plafon pontozandó az adott rubrika szerint, a leállítás okával együtt. Átlagot csak pontozható eredményekből számíts, és add meg azok számát a tervezett futásokhoz képest. Technikai hibából vagy eltérő eszköztámogatásból eredő lefedettségkülönbség mellett a nyers átlag kevés a közvetlen összevetéshez.

## Átadás Ada The Mainnek

| Csomag | Alapkör modellenként | Első ellenőrzés |
| --- | ---: | --- |
| Python | 15 | Futtasd az öt referenciát a négy-négy tesztcsoporttal, majd ellenőrizd, hogy a hibás kiinduló megoldások elbuknak a hozzájuk tartozó regressziós eseteken. |
| Magyar szándékértés | 18 | Ellenőrizd a pontos szerepsorrendet, a vak értékelői nézetet, valamint a T2/T4 páros és a T3 kontroll külön mutatóit. |
| Tool calling | 18, ha a natív mód támogatott | Ismételd vissza mind a hat elvárt nyomot a fixture-ön. Ellenőrizd a tiltott írás, a hibás argumentum és a dupla C6 írás kezelését. |

Első integrációként futtass egy ismétlést csomagonként egy elérhető modellen, és ellenőrizd az adapter, a naplózás és az újraindítás működését. Ezt követheti profilként a három ismétléses mérés a rögzített nyolc modellen. Teljes natív lefedettséggel ez 51 futás modellenként, 408 futás a teljes körben. A csomagok külön mutatói maradnak az elsődlegesek. A specifikáció az implementáció és a tényleges modellfuttatás bemenete.
