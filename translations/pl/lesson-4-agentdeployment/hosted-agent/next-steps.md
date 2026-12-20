# Po wdrożeniu

Sprawdź, czy wersja agenta jest **aktywna** w portalu Foundry przed uruchomieniem
[backendu ChatKit z lekcji 4](../README.md#3-start-the-chatkit-backend). Utworzenie wersji rozpoczyna
aprowizację; nie ma osobnego `start` polecenia.

Zalecana `azd` ścieżka wdraża kod do **istniejącego** projektu. Opcjonalne `infra/`
Pliki Bicep aprowizują tylko rejestr i grupę zasobów; nie **tworzą** projektu Foundry,
nie przypisują uprawnień do rejestru ani nie wdrażają kodu agenta. Nie są używane przez `azure.yaml`.

Po zakończeniu usuń wersje agenta szkoleniowego i wszelkie utworzone obrazy. Usuń grupę zasobów
tylko wtedy, gdy była przeznaczona wyłącznie do tego ćwiczenia. Nie usuwaj współdzielonego projektu Foundry, wdrożenia modelu
ani magazynu wektorowego pracowników.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->