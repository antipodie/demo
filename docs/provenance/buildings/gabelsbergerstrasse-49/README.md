# Gabelsbergerstraße 49 · rekonstrukcja V2

Otwórz `scene.usda`, żeby obejrzeć scenę. Kamery `Oriel` i `OrielOpposite` pokazują wykusz z dwóch stron. Do większej sceny dodaj `building.usdc` jako referencję i zachowaj katalog `textures` obok niego. Asset ma `defaultPrim` o ścieżce `/Building_96114051`, metr jako jednostkę i oś Z skierowaną w górę. Atrybuty `survey:origin` i `survey:crs` wskazują położenie w układzie źródłowym.

## Dopasowanie geometrii

- Odporne dopasowanie płaszczyzny północnej ściany objęło całą elewację. Grupowanie punktów według odległości od niej wykryło jeden duży występ i 26 grup punktów cofniętych. Grupy cofnięte są kandydatami i mogą obejmować kilka otworów lub fragmenty tej samej wnęki. Dodatkowo wykryto osiem poziomów z dużym wsparciem w poziomie. Geometrię pięciu ciągłych pasów dobrano z ich położenia i głębokości. Dla 17 okien oszacowano głębokość osadzenia szyby z punktów wewnątrz otworu. Przy jednym przysłoniętym oknie zastosowano głębokość zastępczą.
- Z obszaru automatycznie wykrytego występu wybrano trójboczny szablon wykusza. Jedno dopasowanie objęło stykające się ściany, obrys podstawy, okap, połacie daszku oraz trzy okna ze wspólnymi poziomami parapetów i nadproży. Ograniczenia pochodziły z przekrojów chmury w planie i pionie oraz obrysów okien z LoD3. Profil dolnej kamiennej konsoli przeniesiono z poziomych przekrojów modelu ulicznego i złożono z pochyłych, natywnych brył.
- Ten sam budynek występuje w Texture2LoD3 pod ID `DEBY_LOD2_4907515`. Z tego źródła pochodzą obrysy 12 okien bocznych oraz trzech łukowych nadokienników. Wyrównanie wysokości oparto na trzech pasach widocznych w obu zbiorach. Współrzędne okien bocznych przeniesiono na płaszczyznę ściany z modelu V1. Głębokość wnęk bocznych i profil drzwi są przybliżeniami. W publicznym katalogu TUM-FAÇADE brak pliku z tym ID, więc w V2 wykorzystano geometrię LoD3 i niezależną fotografię uliczną.

`fit_parameters.json` zawiera wykryte grupy i parametry dopasowania. `depth_diagnostics.png` pokazuje mapę odległości i przekroje. W `detected_details.png` są zbliżenia wykrytych wnęk i pasów.

## Porównanie z V1

Zestaw obejmuje 2103 próbek z tej samej chmury, odłożonych przed dopasowaniem wykusza w blokach 16 cm. Odległość zmierzono do zapisanych powierzchni primów USD, wliczając wewnętrzne powierzchnie brył. Pomiar jest jednostronny i dotyczy wykusza. Plik `oriel_fit.png` porównuje rzut brył USD z odłożonymi punktami w trzech ujęciach.

| Obszar | Mediana V1 → V2 | 95. percentyl V1 → V2 |
| --- | ---: | ---: |
| Cały wykusz | 3,5 → 2,6 cm | 20,3 → 14,2 cm |
| Konsola i podstawa | 11,3 → 2,9 cm | 48,0 → 13,2 cm |
| Korpus i okna | 3,1 → 2,9 cm | 18,2 → 15,3 cm |
| Daszek i okap | 2,1 → 1,9 cm | 12,7 → 8,2 cm |

## Materiały i semantyka

Materiały `UsdPreviewSurface` używają względnych ścieżek do ośmiu tekstur. Elewacja frontowa łączy RGB chmury z ręcznie zarejestrowanymi, zamaskowanymi fragmentami fotografii ulicznej. Przy rejestracji użyto 13 znaczników, a błąd na czterech odłożonych znacznikach wyniósł 2,0–4,2 px w obrazie 697 × 850. Część oświetlenia zapisanego na zdjęciu i w chmurze pozostaje w kolorze bazowym. Tynk i kamień na ścianach bocznych mają materiały proceduralne.

Asset zawiera 1413 primów `Cube`, jeden `Cylinder` i zero `Mesh`. Etykieta `class=building` jest na korzeniu assetu. Taksonomia `part` obejmuje między innymi 30 okien w płaszczyznach ścian, 13 świetlików, drzwi, gzymsy, wykusz i konsolę. Taksonomia `component` obejmuje trzy okna i daszek wykusza. Użyto `UsdSemantics.LabelsAPI`. Oba pliki przeszły `usdchecker --strict`, sprawdzenie zależności oraz render Storm. Test masek semantycznych w Isaac Sim RTX pozostaje do wykonania.

## Źródła

- [TUM2TWIN, UAV Laser Scanning and Photogrammetry of TUM Downtown Campus](https://doi.org/10.5281/zenodo.15282970).
- [Tang, Li i Wysocki, Texture2LoD3](https://zenodo.org/records/15178144) · [Publiczny katalog TUM-FAÇADE](https://tum2t.win/datasets/pc-mls).
- [OpenStreetMap, way 96114051](https://www.openstreetmap.org/way/96114051) · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
- `textures/facade_north.jpg` zawiera fragmenty fotografii Rufus46. Fragmenty przekształcono perspektywicznie, zamaskowano, skorygowano kolor i zmieszano z RGB chmury. Tekstura pochodna jest dostępna na warunkach CC BY-SA 3.0. [Fotografia źródłowa](https://commons.wikimedia.org/wiki/File:Gabelsbergerstr._49_Muenchen-1.jpg) · [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
- Referencja wizualna drzwi. [Rufus46, Gabelsbergerstr. 49 Muenchen-2.jpg](https://commons.wikimedia.org/wiki/File:Gabelsbergerstr._49_Muenchen-2.jpg).
