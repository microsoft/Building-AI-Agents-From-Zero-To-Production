# Po wdrożeniu

Sprawdź, czy wersja Twojego agenta jest **aktywna** w portalu Foundry przed rozpoczęciem
[backendu ChatKit — lekcja 4](../README.md#3-start-the-chatkit-backend). Utworzenie wersji rozpoczyna
proces aprowizacji; nie ma osobnego `start` polecenia.

Zalecana `azd` ścieżka wdraża kod do **istniejącego** projektu. Opcjonalne `infra/`
pliki Bicep tworzą tylko rejestr i grupę zasobów; nie **tworzą** projektu Foundry,
nie przypisują uprawnień do rejestru ani nie wdrażają kodu agenta. Nie są używane przez `azure.yaml`.

Po zakończeniu usuń wersje agenta szkoleniowego oraz wszelkie utworzone obrazy. Usuń grupę
zasobów tylko wtedy, gdy była przeznaczona wyłącznie do tego ćwiczenia. Nie usuwaj współdzielonego projektu Foundry ani modelu
wdrożonego ani magazynu wektorowego pracowników.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->