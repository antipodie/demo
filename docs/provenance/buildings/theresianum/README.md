# Theresianum · TUM Z6

[Scena budynku](scene.usda) ma widoki ulicy, dziedzińca, dachu i kładki. [Asset building.usdc](building.usdc) można dodać do innej sceny jako referencję. Przenosząc asset, zachowaj obok niego katalog `textures`. W [scenie kampusu](../scene.usda) budynek ma własny prim `/World/Buildings/Building_Theresianum`. Kamera `TheresianumConnections` pokazuje jego połączenia z U‑Traktem i Wienandsbau.

## Rekonstrukcja

Obiekt bawarskiego LoD2 `DEBY_LOD2_60042` obejmuje większy blok zabudowy. Zasięg Theresianum wyodrębniono według obrysu OSM i styków widocznych w chmurze. Model obejmuje odrębne połacie od ulicy i dziedzińca, obniżony pas techniczny z czterema świetlikami, grupę wentylatorów, elewacje i wejście pod ramieniem U‑Traktu.

Kładka do Wienandsbau jest częścią assetu Theresianum i ma osobny prim `skybridge`. Na osi z OSM odcinek pomiarowy ma ok. 19,8 m, a dopasowany spadek w kierunku Theresianum wynosi ok. 5,2%. Podest, poręcze i cztery cięgna odtworzono z przekrojów chmury. Podział cofniętego wejścia pod U‑Traktem i część stolarki od strony dziedzińca oraz wschodu są przybliżone. Asset przedstawia zewnętrzną architekturę.

Tekstury elewacji łączą RGB chmury po korekcie cieni z fakturą materiału. Dach wykorzystuje zreprojektowaną ortofotomapę DOP20. Do dopasowania geometrii wykorzystano 1 379 340 punktów z wycinka obejmującego 11 033 984 punkty. Położenie 31 otworów od strony ulicy przeniesiono z Texture2LoD3 i sprawdzono na przekrojach.

## Semantyka i dokładność

Geometria zawiera 2 944 primy `Cube`, 18 primów `Cylinder` i **0 primów `Mesh`**. Budynek ma etykietę `class=building`. Okna, drzwi, wejście, kładka, cięgna, świetliki i wyposażenie dachu mają etykiety `part` zapisane przez `UsdSemantics.LabelsAPI`.

W 10 094 odłożonych komórkach dachu o boku 15 cm mediana bezwzględnej pionowej różnicy wysokości pomiędzy USD a chmurą wyniosła **2,4 cm**, a 95. percentyl **32,9 cm**. Dla wejściowego LoD2 na tych samych komórkach było to odpowiednio 23,9 cm i 67,0 cm. Test wykorzystuje odłożone bloki przestrzenne tej samej chmury. [Raport pomiarów](report.json)

Pliki przeszły `usdchecker --strict` i render w OpenUSD Storm. Sprawdzono położenie i etykiety w scenie kampusu oraz rozwiązywanie zależności tekstur. Maski semantyczne w Isaac Sim RTX pozostają do sprawdzenia.

## Źródła

- Chmura `TUM_Downtown_Photogrammetry_20241217.laz`. [TUM2TWIN · UAV Laser Scanning and Photogrammetry of TUM Downtown Campus](https://doi.org/10.5281/zenodo.15282970).
- CityGML LoD2 i DOP20. Bayerische Vermessungsverwaltung – www.geodaten.bayern.de, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Geometrię wycięto i dopasowano do chmury. Ortofotomapę przycięto, przeliczono i skorygowano kolorystycznie. [LoD2](https://geodaten.bayern.de/opengeodata/OpenDataDetail.html?pn=lod2) · [DOP20 WMS](https://geodatenonline.bayern.de/geodatenonline/seiten/wms_dop20cm).
- Otwory uliczne z `DEBY_LOD3_60042.gml`. [Texture2LoD3, Tang i in.](https://doi.org/10.5281/zenodo.15178144).
- Obrys budynku i oś kładki. [OSM way 61408162](https://www.openstreetmap.org/way/61408162) · [OSM way 50295550](https://www.openstreetmap.org/way/50295550) · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
- Zdjęcie referencyjne dziedzińca, David Bonello, CC0 1.0. [NavigaTUM · Theresianum](https://nav.tum.de/en/building/z6) · [Plan wejścia, TUM](https://www.cee.ed.tum.de/fileadmin/w00cbe/wb/Veranstaltungen/Wegbeschreibung_Raum_2601.pdf).
