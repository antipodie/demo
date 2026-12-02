# Thierschbau · TUM Z3

Otwórz `scene.usda`, aby obejrzeć budynek z sześciu kamer. Do własnej sceny dodaj referencję do `building.usdc` i zachowaj obok niego katalog `textures`. Plik [three_buildings.usda](../../scenes/three_buildings.usda) składa Thierschbau, Alte Pinakothek i Gabelsbergerstraße 49 jako trzy osobne primy w `/World/Buildings`. Ustawienie wynika z zapisanych współrzędnych, z metrem jako jednostką i osią Z w górę.

## Geometria i tekstury

Bryłę dopasowałem do chmury TUM2TWIN. Wycinek z buforem 5 m zawierał 42,6 mln punktów, z których ok. 6,1 mln trafiło do przekrojów, rastrów i tekstur. Do określenia przebiegu połaci użyłem obrysu LoD2 `DEBY_LOD2_4906965`. Północny fragment skrzydła przy granicy z Z4 dopasowałem bezpośrednio z chmury w zasięgu obrysu OSM Z3. Ściana na styku zamyka wycinek budynku.

Wysunięcia nad dopasowanymi połaciami pomogły znaleźć lukarny. Wnęki okienne, przeszkloną klatkę schodową przy dziedzińcu i wieżę odtworzyłem z przekrojów oraz zdjęć. Wieża ma cztery ażurowe tarcze zegara, osobne wskazówki, okrągłe okna i balustrady. Pozycje wskazówek są statyczne. Profile rzeźb kamiennych, głębokości części wnęk i słabiej widoczne elewacje to przybliżenia. Asset przedstawia zewnętrzną architekturę budynku.

Tekstury elewacji łączą RGB chmury po korekcie cieni z proceduralną fakturą materiału. Tekstura dachu wykorzystuje ortofotomapę DOP20 z korektą koloru. Zdjęcia uliczne posłużyły jako referencje do modelowania. Podglądy zapisano z OpenUSD Storm.

## Semantyka i pomiary

Budynek ma `class=building`. Okna, drzwi, lukarny, świetliki, zegary, wskazówki i pozostałe modelowane części mają etykiety w taksonomii `part` przez `UsdSemantics.LabelsAPI`. Geometria używa 15 066 primów `Cube`, 153 primów `Cylinder` i **0 primów `Mesh`**. Pliki USD sprawdzono przez `usdchecker --strict`, a test kompozycji potwierdził dostępność tekstur i etykiet. Maski semantyczne w Isaac Sim RTX pozostają do sprawdzenia.

Mediana bezwzględnej pionowej różnicy wysokości gotowego USD względem chmury wyniosła **4,6 cm**, a 95. percentyl **1,19 m**, dla 16 813 odłożonych komórek o boku 19 cm. Na 14 457 komórkach wspólnych z LoD2 mediana wyniosła 4,3 cm w USD i 20,8 cm w LoD2. Wartości dotyczą dachów i lukarn. Wysokości do testu pochodzą z osobnych bloków przestrzennych tej samej chmury. Szczegółowe wyniki i liczby primów zapisano w `report.json`.

## Dane

- Chmura `TUM_Downtown_Photogrammetry_20241217.laz`. [TUM2TWIN · UAV Laser Scanning and Photogrammetry of TUM Downtown Campus](https://doi.org/10.5281/zenodo.15282970).
- Geometria CityGML LoD2 i ortofotomapa DOP20. Bayerische Vermessungsverwaltung – www.geodaten.bayern.de, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Geometrię przeliczono i dopasowano do chmury. Ortofotomapę przycięto, przeliczono i skorygowano kolorystycznie. [LoD2](https://geodaten.bayern.de/opengeodata/OpenDataDetail.html?pn=lod2) · [DOP20 WMS](https://geodatenonline.bayern.de/geodatenonline/seiten/wms_dop20cm).
- Obrys budynku. [OpenStreetMap way 61408163](https://www.openstreetmap.org/way/61408163) · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
- Zdjęcia referencyjne. [Gabelsbergerstraße i Luisenstraße](https://commons.wikimedia.org/wiki/File:Luisenstr._Gabelsbergerstr._TU_Muenchen-1.jpg) · [Wieża](https://commons.wikimedia.org/wiki/File:Technische_Universitaet_Muenchen-1.jpg) · [Dziedziniec, NavigaTUM](https://nav.tum.de/en/building/z3).
