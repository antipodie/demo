# Alte Pinakothek · Monachium

`scene.usda` otwiera budynek z kamerami `Overview`, `South`, `North`, `EastPortal` i `Roof`. Do większej sceny dodaj `building.usdc` jako referencję. Zachowaj katalog `textures` obok assetu. Budynek ma własny `defaultPrim`, metr jako jednostkę i oś Z w górę. Atrybuty `survey:origin`, `survey:crs` i `survey:sourceCrs` pozwalają go ustawić w tym samym układzie co Gabelsbergerstraße 49.

## Bryła i dane wysokościowe

Obrys i początkowe 46 połaci pochodzą z bawarskiego CityGML LoD2, obiekt `DEBY_LOD2_4959320`. Połacie dopasowano do pomiarów DOM20. Dane wysokościowe rozstrzygają, gdzie zaczyna się wyższy dach galerii, a ortofotomapa pozwala wydzielić 13 świetlików. Do wyrównania wysokości z chmurą TUM2TWIN użyto 1712 komórek pokrywających się w terenie wokół budynku. Mediana przesunięcia wyniosła +45,83 m. Wcześniejszy wycinek TUM2TWIN obejmował około 1% dachu Pinakoteki.

W 17 331 odłożonych komórkach DOM20, o boku 20 cm, mediana bezwzględnej różnicy wysokości wyniosła **6,6 cm dla zapisanego USD**, a 95. percentyl wyniósł **59,6 cm**. Dla wejściowych połaci LoD2 na tym samym zestawie było to odpowiednio 30,9 cm i 241,7 cm. Pomiar dotyczy pionowej różnicy wysokości we wnętrzu połaci dachu. Pochodzi z tej samej serii DOM20 co dane dopasowania, z odłożonych bloków przestrzennych. Szczegóły elewacji nie były objęte tym pomiarem. Mapa porównawcza jest w `roof_diagnostics.png`.

## Elewacje, tekstury i etykiety

Model obejmuje oba skrzydła, rytm łukowych okien, blendy okienne, pilastry, kolumny, narożne boniowania, gzymsy, portal wschodni oraz pozostałe wejścia. Układ detali odczytano ze zdjęć. Głębokości wnęk i drobne profile kamieniarskie są przybliżeniami. Cztery główne elewacje łączą zamaskowane i zrektyfikowane fragmenty zdjęć z proceduralną cegłą. Uskoki dachu galerii i partie bez odpowiedniego zdjęcia mają proceduralne tekstury. Dach wykorzystuje ortofotomapę DOP20.

Geometria używa natywnych primów `Cube`, `Cylinder` i `Sphere`. Asset zawiera **0 primów `Mesh`**. Budynek ma `class=building`, a okna, drzwi, świetliki i inne części mają własne primy i etykiety w taksonomii `part` zapisanej przez `UsdSemantics.LabelsAPI`. Oba pliki przeszły `usdchecker --strict`, sprawdzenie zależności i render w Storm. Przetestowano też złożenie z Gabelsbergerstraße 49 V2. Test masek w Isaac Sim RTX pozostaje do wykonania.

## Źródła i licencje

- Dane LoD2, DOM20 i ortofotomapa dla `textures/roof_dop20.jpg`. Bayerische Vermessungsverwaltung – www.geodaten.bayern.de, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Geometrię przeliczono i dopasowano do DOM20. Ortofotomapę przycięto, przeliczono i skorygowano kolor. [Katalog LoD2](https://geodaten.bayern.de/opengeodata/OpenDataDetail.html?pn=lod2) · [DOM20](https://geodaten.bayern.de/opengeodata/OpenDataDetail.html?pn=dom20) · [DOP20 WMS](https://geodatenonline.bayern.de/geodatenonline/seiten/wms_dop20cm).
- Chmura do wyrównania wysokości. [TUM2TWIN, UAV Laser Scanning and Photogrammetry of TUM Downtown Campus](https://doi.org/10.5281/zenodo.15282970).
- Identyfikacja i zasięg wycinka. [OpenStreetMap way 4647135](https://www.openstreetmap.org/way/4647135) · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
- Tekstury `south.jpg`, `east.jpg` i `west.jpg`. Ricardalovesmonuments / Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Wykadrowano, zrektyfikowano i zamaskowano zdjęcia, skorygowano kolor i zmieszano z proceduralną cegłą. [Południe](https://commons.wikimedia.org/wiki/File:Alte_Pinakothek_S%C3%BCd_Nov_2018.jpg) · [Wschód](https://commons.wikimedia.org/wiki/File:Alte_Pinakothek_Ost_Nov_2018.jpg) · [Zachód](https://commons.wikimedia.org/wiki/File:Alte_Pinakothek_West_Nov_2018.jpg).
- Tekstura `north.jpg`. Gras-Ober / Wikimedia Commons, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). Zrektyfikowany, zamaskowany i skorygowany kolorystycznie fragment zdjęcia zmieszano z proceduralną cegłą. [Zdjęcie północnej elewacji](https://commons.wikimedia.org/wiki/File:Alte_Pinakothek_GO-5.jpg).
- Opis oryginalnych podziałów architektury i późniejszej odbudowy. [LMU, Fassade der Alten Pinakothek](https://www.projekte.kunstgeschichte.uni-muenchen.de/stadtfuehrer/alte_pinakothek/fassade.html) · [Bayerische Staatsgemäldesammlungen](https://www.pinakothek.de/de/alles-gute-zum-geburtstag-alte-pinakothek).
