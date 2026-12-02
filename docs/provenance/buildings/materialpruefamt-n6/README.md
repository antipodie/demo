# Materialprüfamt (N6)

Otwórz [scene.usda](scene.usda). Asset do referencji to [building.usdc](building.usdc) z katalogiem `textures/`. Jednostką jest metr, oś Z jest skierowana w górę, a georeferencja korzysta z EPSG:32632 i wysokości EGM96.

Model ma 124 okna, 3 drzwi, wnęki, ramy i podziały szyb. Wejście od Theresienstraße obejmuje betonową ramę, schody, rampę, balustrady i tablicę. Dach ma 17 zakrzywionych połaci szedowych z pasami świetlików. Połacie zapisano jako przylegające bryły USD. Semantyka używa `UsdSemantics.LabelsAPI`. Liczba primów `Mesh` wynosi 0.

Chmura i CityGML wyznaczają obrys i wysokość. Układ otworów od dziedzińca i Theresienstraße oparto na rzutach chmury oraz zdjęciach. Gęsta roślinność ogranicza pomiar ściany od Arcisstraße. Rozstaw tej elewacji odtworzono na podstawie zdjęć historycznych i zdjęcia z 2024 r. Północna ściana ma uproszczoną geometrię ze względu na brak wiarygodnych danych o otworach. Głębokości wnęk, okucia, rampa i balustrady są przybliżeniami.

[Rzut narożny](previews/ArcisCorner.png) · [Theresienstraße](previews/Theresienstrasse.png) · [Dziedziniec](previews/Courtyard.png) · [Dach](previews/Roof.png) · [Raport pomiarowy](report.json)

## Źródła

- Chmura TUM2TWIN z 17 grudnia 2024 r. Dostarczyła pomiar i kolory zewnętrznych pasów dachu do tekstury `roof-survey.jpg`. [TUM2TWIN](https://zenodo.org/records/15282970)
- Obrys `way/22744227`. [© OpenStreetMap contributors](https://www.openstreetmap.org/way/22744227)
- Bryła i położenie połaci `DEBY_LOD2_4959326`. [Bayerische Vermessungsverwaltung, LoD2](https://geodaten.bayern.de/opengeodata/OpenDataDetail.html?pn=lod2) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- Zdjęcie Davida Bonello, CC0 1.0. Fragment cegły po korekcie perspektywy i usunięciu zmian oświetlenia zasilił powtarzalne albedo `brick-albedo.jpg`. [NavigaTUM](https://nav.tum.de/building/n6)
- Zdjęcie AHert z 2011 r., CC BY-SA 3.0. Użyte jako referencja geometrii wejścia. [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:TUM-N6_Muenchen-01.jpg)
- Zdjęcie Johannesa Legatha z 2024 r. oraz archiwalne ujęcia eic-18-1004 i eic-18-1026. Użyte do odczytu podziałów elewacji. [Frauen Bauen](https://frauenbauen.com/projekt/nordgelaende-der-th-muenchen)
