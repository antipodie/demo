# Mensa Arcisstraße 17 (S6)

Otwórz `scene.usda` lub wstaw referencję do `building.usdc`. Trzymaj katalog `textures` przy pliku USDC. Asset ma metry, oś Z w górę i punkt zakotwiczenia `survey:origin` w EPSG:32632+5773. Semantykę zapisano w `UsdSemantics.LabelsAPI`, między innymi jako `class=building`, `function=university_cafeteria` i `part=window`, `door`, `arcade`, `roof`. Każda tafla ma własny prim z `component=glass_pane`.

Dopasowanie bryły wykorzystuje TUM2TWIN, bawarski CityGML LoD2 `DEBY_LOD2_4907519` i obrys [OSM way/19183732](https://www.openstreetmap.org/way/19183732). Tekstura dachu korzysta z RGB chmury punktów. Beton, zielone panele i kamienne płyty mają proceduralne albedo. Przęsła, drzwi i szyld odczytano ze zdjęć. Zdjęcia służyły jako referencje do modelowania. [NavigaTUM](https://nav.tum.de/building/s6) · [widok frontu](https://commons.wikimedia.org/wiki/File:Munich_%E2%80%94_Arcisstra%C3%9Fe_17_%E2%80%94_Mensa.JPG) · [podcień i wejście](https://commons.wikimedia.org/wiki/File:Entrance_Mensa_Arcisstrasse,_Munich.jpg).

Głębokość wnęki wejściowej i słabo widoczne otwory na elewacjach południowej i zachodniej są przybliżone. Szkło wykorzystuje nieprzezroczysty materiał odbijający, a model obejmuje zewnętrze. Wyniki pomiarów i inwentaryzacja primów są w `report.json`.
