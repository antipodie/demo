# TUM S2 · Gabelsbergerstraße 39

Otwórz `scene.usda` albo wstaw `building.usdc` jako referencję. Zachowaj katalog `textures` obok USDC. Asset używa metrów, osi Z w górę i punktu kotwiczenia EPSG:32632+5773 zapisanego w `survey:origin`. Etykiety `UsdSemantics.LabelsAPI` opisują m.in. budynek, ściany, okna, blendy, drzwi, szyby, połacie i komin.

Obrys pochodzi z bawarskiego CityGML `DEBY_LOD2_4907520`, a dach z dopasowania do chmury TUM2TWIN. Kolory dachówek pochodzą z RGB chmury. Tynk, cokół i opaski są proceduralne i dopasowane kolorystycznie do zdjęć. Układ i wymiary otworów na trzech elewacjach odczytano z przekrojów chmury i porównano ze zdjęciami. [NavigaTUM](https://nav.tum.de/building/s2) · [Zdjęcia budowy Kinderoase](https://kinderoase.team/) · [Chmura i zdjęcia drona TUM2TWIN](https://zenodo.org/records/14548134) · [OSM](https://www.openstreetmap.org/way/54293421).

Na elewacji południowej dane pozwalają określić obrys ściany i krawędź dachu. Układ otworów pozostaje niepotwierdzony. W modelu ta ściana jest pełna i oznaczona atrybutem `survey:openingEvidence=unresolved`. Pomiary i źródła opisano w `report.json`.
