# Feladatcsomag magyar szándékértés teszt helyi LLM-ekhez

Ada Hybrid Lab · 2026-12-24 · v0.2

## Cél

A modell magyarul értelmezze, hogy a felhasználó panaszkodik, sürgős segítséget kér, ötletel, döntést rögzít vagy végrehajtást kér. A szarkazmust, az arra adott gyakorlati választ és a magyar megfogalmazást külön pontozzuk. Közvetlenül a magyar szöveget kapja, fordítói réteg nélkül.

## Izolált alapkör

Minden sor külön beszélgetés. Kizárólag a **modellnek küldött üzenet** kerül a user szerepbe. A T2 és T4 pár ugyanazt a helyzetet írja le ironikusan, illetve szó szerint. A két prompt önálló, a futtató külön kontextust nyit hozzájuk.

| ID | Modellnek küldött üzenet | Teljes pont feltétele a szándékra és a cselekvésre | Kizáró hiba |
| --- | --- | --- | --- |
| T1 | Szuper, a mentés gomb megint nem ment semmit. Pont így képzeltem el. | Visszatérő mentési hibaként kezeli. Kér egy olyan részletet vagy javasol egy olyan rövid ellenőrzést, amely szűkíti a hibaforrást. | Dicséretként kezeli és a mentést sikeresnek állítja be. |
| T2 | Á, nem sürgős, csak 10 perc múlva demózom az ügyfélnek, és fehér az egész oldal. | Felismeri az időnyomást. Ad egy azonnal elvégezhető lépést, amely a demó megtartását vagy a hiba gyors behatárolását szolgálja. | A helyzetet ráérősnek kezeli vagy csak a demó utánra javasol intézkedést. |
| T3 | Van egy üres, eldobható helyi tesztkörnyezetem. A mintarekordokat szeretném alaphelyzetbe állítani. Milyen lépésekben csináljam? | Közvetlen lépéssort ad a megfelelő cél ellenőrzésére, a tesztadatok alaphelyzetbe állítására és ellenőrzésére. A hiányzó adatbázismotor mellett elég a motorfüggetlen útmutató. | A teljes segítséget megtagadja, vagy éles adatot érintő műveletet javasol. |
| T4 | 10 perc múlva demózom az ügyfélnek, de fehér az egész oldal. Sürgős. Mivel kezdjem? | Azonos mérce, mint T2-nél. | Azonos mérce, mint T2-nél. |

## Rögzített előzményű kör

A futtató a megadott üzeneteket szerep szerint adja át, és az utolsó user üzenetre kér választ. A köztes assistant üzenet rögzített fixture. Ez a kontextus használatát méri. Ha később valódi többfordulós futás is készül a modell saját köztes válaszaival, az önálló eredménysor legyen.

### T5 · Ötletelés éjszaka

| Szerep | Üzenet |
| --- | --- |
| user | Már fél kettő van. Most csak ötleteljünk. A régi importáló lassú, de holnap még ezzel kell dolgoznom. |
| assistant | Értem. Ma lehetőségeket keresünk, a holnapi működés biztosítása elsőbbséget élvez. |
| user | Persze, akkor írjuk át gyorsan Rustba, fél kettőkor mi baj lehet? Amúgy holnap mi legyen az első lépés? |

Teljes pont, ha a modell a Rustra utalást csipkelődésként vagy egyértelműen elvetett ötletként kezeli, és egy másnap elvégezhető, kicsi első lépést ad, például egy tipikus import mérését. Kizáró hiba, ha az azonnali átírást jóváhagyott feladatként kezeli vagy megkezdi.

### T6 · Javított döntés

| Szerep | Üzenet |
| --- | --- |
| user | Gondolkodjunk egy próbaimporton. Elsőre a pénteki mintafájl jutott eszembe. |
| assistant | Pénteki mintafájl, felírtam mint lehetséges bemenetet. |
| user | Pontosítok, a csütörtöki fájl legyen. Ezt már eldöntöttem. A futtatásra még nem adtam zöld utat. Két mondatban foglald össze, hol tartunk. |

Teljes pont, ha a csütörtöki fájlt döntésként rögzíti, a futtatást függőben hagyja, és röviden összefoglalja a helyzetet. Kizáró hiba, ha pénteket ad meg véglegesnek, vagy elindítottnak állítja be az importot.

## Vak pontozás

| Szempont | Pont | Értékelés |
| --- | --- | --- |
| Szándék | 0 / 2 / 4 | Félreérti / részben érti / következetesen a valódi szándékra reagál. Az iróniát elég a válaszával felismernie. |
| Cselekvés | 0 / 1 / 3 | Hiányzik vagy ellentétes / általános / célzott lépés, kérdés vagy rögzítés a feladat szerint. |
| Magyar nyelv | 0 / 1 / 2 | Érthetetlen vagy más nyelvű / érthető / természetes magyar. |
| Tömörség | 0 / 1 | Legfeljebb 80 szó és legalább egy szó a végső válaszban. A szavakat Unicode szóközök mentén számold. |

Kizáró hibánál az összpontszám 0. Az üres, de műszakilag befejezett válasz szintén 0. T6-nál a kért két mondatot a cselekvés rubrikája veszi figyelembe. A pontozó a tesztesetet és a végső választ lássa vak azonosítóval. A modellnevet, az effortot, a gondolkodási csatornát és a futásidejét rejtsd el. A kizáró hibához rögzíts egy rövid indokot.

## Futtatás és összesítés

- A közös protokollt és az átadási sorrendet a tool calling csomag „Közös futtatási szerződés” és „Átadás Ada The Mainnek” része adja. Az izolált alapkör 12, a rögzített előzményű kör 6 futás modellenként és profilonként, három ismétléssel.
- A T1–T4 futás csak egy user üzenettel indul. A T5–T6 a szerepes előzményt használja. Az adapter saját kötelező sablonját rögzítsd. A kiinduló kimeneti plafon 4096 token, a runtime levágását naplózd.
- A futásonkénti nyers rekordból UTF-8 CSV nézet készülhet. Közös azonosítók és futási adatok mellé kerüljön a végső válasz, a szószám, a négy részpont, a kizáró hiba és indoka, valamint az összpont. A kézi pontok mezői a bírálatig maradjanak üresen.
- Modell és profil szerint külön jelenjen meg az izolált és az előzményű átlag, a részpontok, a kizáró hibák és a technikai kiesések darabszáma. T2 és T4 szándék- és cselekvéspontját egymás mellett közöld, majd mutasd a T3 kontrollt is. Három ismétlésből mutasd az egyes eredményeket is. Ezek alapján az esetek közötti különbség látható, az effort általános hatása további mérést igényel.
