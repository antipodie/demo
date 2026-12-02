# StudiTUM · Gabelsbergerstraße 43

`scene.usda` otwiera osobną scenę budynku. `building.usdc` jest georeferencjonowanym assetem do wstawienia przez referencję. Zachowaj katalog `textures` obok pliku USDC. Scena używa metrów, osi Z w górę i punktu kotwiczenia EPSG:32632+5773 w atrybucie `survey:origin`. Geometria to natywne bryły OpenUSD. Semantyka `UsdSemantics.LabelsAPI` obejmuje budynek, ściany, okna, blendy, tafle, drzwi, wykusz, dach i jego osprzęt.

Obrys bazuje na CityGML `DEBY_LOD2_4907518` i został sprawdzony względem chmury TUM2TWIN oraz OSM. Okna od ulicy mają osobne ościeża, ramy, szyby i parapety. Dach z blachy na rąbek odtworzono z dopasowanych połaci oraz RGB z chmury. Tynk i kamienne opaski mają proceduralne tekstury w kolorach ze zdjęć dziennych. [TUM2TWIN](https://zenodo.org/records/14548134) · [NavigaTUM](https://nav.tum.de/building/0201) · [OSM](https://www.openstreetmap.org/way/96113963) · [Zdjęcia budowy Kinderoase](https://kinderoase.team/).

Od południa zdjęcia potwierdzają otwory na jednej ściance wykusza i we wschodniej części elewacji. Wymiary tych otworów są przybliżone. Pozostałe fragmenty mają niepełne pokrycie skanem i zdjęciami. `report.json` zawiera źródło i wymiary każdego zamodelowanego otworu oraz wyniki dopasowania dachu.
