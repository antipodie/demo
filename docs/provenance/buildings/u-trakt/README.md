# U‑Trakt · TUM N1

[Scena budynku](scene.usda) ma pięć kamer, w tym widok dziedzińca, dachu i przejścia pod zachodnim ramieniem. Do innej sceny dodaj [building.usdc](building.usdc) jako referencję i zachowaj obok niego katalog `textures`. U‑Trakt jest już dodany do [wspólnej sceny](../scene.usda) jako `/World/Buildings/Building_U_Trakt`, z metrem jako jednostką i osią Z w górę.

## Rekonstrukcja

Model obejmuje trzy poziomy dachu, szklaną elewację dziedzińca z ośmioma głównymi wejściami, dwa uniesione ramiona z otwartymi przejściami, podpory, schody i aneks pod wschodnim ramieniem. Końce ramion przy Theresienstraße przycięto według styku dachów widocznego w chmurze. Geometrię dachu uzupełniono o szyby techniczne, kanały i wentylatory. Uskoki dachu oraz część urządzeń wyznaczono z odchyłek względem połaci.

Wycinek z buforem 5 m zawierał 31 402 930 punktów. Do rekonstrukcji użyto 3 925 453 próbek. Położenie 300 otworów przeniesiono z Texture2LoD3 i porównano z przekrojami. Okna elewacji północnej i wschodniej oraz drobne detale podpór i stolarki oparto częściowo na powtarzalnym układzie widocznym w chmurze. Asset przedstawia architekturę zewnętrzną. Tekstury elewacji łączą kolory chmury po korekcie cieni z fakturą materiału. Dach wykorzystuje zreprojektowaną ortofotomapę DOP20.

## Semantyka i dokładność

Geometria to 9 107 primów `Cube`, 7 primów `Cylinder` i **0 primów `Mesh`**. Budynek ma etykietę `class=building`. Taksonomia `part` obejmuje między innymi okna, drzwi, przejścia, słupy, schody i wyposażenie dachu. Etykiety zapisano przez `UsdSemantics.LabelsAPI`.

Dla 29 041 odłożonych komórek dachu o boku 18 cm bezwzględna pionowa różnica wysokości pomiędzy wyeksportowanym USD i chmurą miała medianę **3,6 cm** i 95. percentyl **35,9 cm**. Dla wejściowego LoD2 na tym samym zbiorze było to odpowiednio **18,1 cm** i **80,1 cm**. Test wykorzystał odłożone bloki przestrzenne tej samej chmury. [Raport pomiarów](report.json)

Asset, scena budynku i wspólna scena przeszły `usdchecker --strict`. Sprawdzono też zależności tekstur, odczyt etykiet, położenie referencji i rendery w OpenUSD Storm. Maski semantyczne w Isaac Sim RTX pozostają do sprawdzenia.

## Źródła

- Chmura `TUM_Downtown_Photogrammetry_20241217.laz`. [TUM2TWIN · UAV Laser Scanning and Photogrammetry of TUM Downtown Campus](https://doi.org/10.5281/zenodo.15282970).
- Geometria LoD2 `DEBY_LOD2_4959460` i ortofotomapa DOP20. Bayerische Vermessungsverwaltung – www.geodaten.bayern.de, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Geometrię dopasowano do chmury. Ortofotomapę przycięto, przeliczono i skorygowano kolorystycznie. [LoD2](https://geodaten.bayern.de/opengeodata/OpenDataDetail.html?pn=lod2) · [DOP20 WMS](https://geodatenonline.bayern.de/geodatenonline/seiten/wms_dop20cm).
- Otwory elewacji z `DEBY_LOD3_4959460.gml`. [Texture2LoD3, Tang i in.](https://doi.org/10.5281/zenodo.15178144).
- Zasięg budynku. [OpenStreetMap way 58216509](https://www.openstreetmap.org/way/58216509) · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
- Zdjęcie referencyjne dziedzińca, David Bonello, CC0 1.0. [NavigaTUM · Hörsäle (U‑Trakt)](https://nav.tum.de/en/building/n1).
