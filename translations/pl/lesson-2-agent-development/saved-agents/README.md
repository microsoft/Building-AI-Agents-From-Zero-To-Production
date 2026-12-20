# Uruchom to samo zadanie wdrożeniowe z dwoma środowiskami uruchomieniowymi promptów Foundry

Zapisany [agent promptów](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) ma nazwę i wersję w projekcie Foundry. Foundry wykonuje jego instrukcje. Różni się to od przykładu DevUI z lekcji 2, w którym Python steruje wywołaniami modelu, a także od [hostowanego agenta z lekcji 4](../../lesson-4-agentdeployment/README.md), w którym Foundry uruchamia **Twój kod**.

| Wypróbuj | Na co zwrócić uwagę |
| --- | --- |
| [Domyślne środowisko uruchomieniowe promptów](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Agent z określoną wersją odpowiada na pytanie z listy kontrolnej. Bez kontenera, własnego mechanizmu orkiestracji ani narzędzi harnessu. |
| [Harness Microsoft Copilot (wersja zapoznawcza)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | To nadal agent promptów. Może zapisać listę kontrolną w zarządzanym obszarze roboczym i odczytać ją w następnej turze. Nie potrzeba obrazu Docker ani lokalnego harnessu. |

## 1. Utwórz domyślnego agenta promptów

Zainstaluj [główne wymagania](../../../../requirements.txt), zaloguj się przy użyciu `az login`i skopiuj [`.env.example`](../../../../.env.example) do `.env` w katalogu głównym repozytorium. Ustaw `FOUNDRY_PROJECT_ENDPOINT` oraz `FOUNDRY_MODEL` na swój **projektowy** endpoint i **nazwę wdrożenia**. Twoja tożsamość musi mieć dostęp **Foundry User** do tego projektu.

W katalogu głównym repozytorium:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Szukaj `Created onboarding-…, version …` a następnie niepustej listy kontrolnej. Skrypt tworzy agenta o unikatowej nazwie, rozpoczyna rozmowę, wywołuje endpoint Responses agenta, a po zakończeniu usuwa rozmowę i przykładowego agenta. SDK `allow_preview=True` umożliwia użycie **klienta przypisanego do agenta**; nie włącza harnessu Copilot. To wywołanie wiąże się z użyciem modelu. Jeśli przerwiesz proces przed sprzątaniem, usuń w Foundry tylko wydrukowanego przykładowego agenta.

## 2. Wypróbuj zarządzany harness Copilot (w publicznej wersji zapoznawczej)

Użyj **nowej nazwy agenta**: w tej wersji zapoznawczej nie można dodawać ani usuwać harnessu przez zmianę istniejącej wersji agenta. Najpierw sprawdź [obsługiwane regiony i modele](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . Wdrożenie musi obsługiwać rozumowanie i wywoływanie narzędzi; wdrożenia z własnym modelem nie są obsługiwane. Ta wersja zapoznawcza nie ma produkcyjnego SLA.

Użyj **istniejącego projektu szkoleniowego** i wdrożenia modelu. Zainstaluj [azd i rozszerzenia Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), zaloguj się przy użyciu `azd auth login`i otwórz `managed-harness` w terminalu. Włącz wersję zapoznawczą w tej powłoce:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

W Bash użyj `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Jawnie ustaw środowisko azd: jest ono oddzielne od środowiska Python w repozytorium `.env`. Zastąp poniższe symbole zastępcze istniejącymi wartościami. Jeśli `onboarding-checklist` jest już używana, przed wdrożeniem zmień `name` usługi w `azure.yaml` na nową nazwę.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Sprawdź opublikowaną wersję: jej definicja powinna zawierać `kind: prompt`, `harness.type: microsoft_copilot_preview`, a w zestawie narzędzi harnessu włączony powinien być tylko odczyt plików/i zapis. Przykład nie wymaga powłoki, dostępu do sieci, podagentów ani połączenia z narzędziem.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Szukaj operacji na plikach w śladzie odpowiedzi, a nie tylko deklaracji, że plik został zapisany. W danych wyjściowych SDK są to `function_call` elementy takie jak `create` i `view`, po których następuje `function_call_output`. W drugiej turze trzeba użyć **tej samej rozmowy**. Nowa rozmowa otrzymuje osobny obszar roboczy i nie ma dostępu do pliku; nie jest to trwały magazyn dokumentów. W kodzie SDK użyj **endpointu Responses agenta** i jawnie wskazuj rozmowę w każdym żądaniu. Nie można tu zamiennie użyć endpointu Responses na poziomie projektu.

Odczytanie listy kontrolnej w postaci tekstu różni się od zwrócenia pliku do pobrania. Aby zwracać wygenerowane pliki lub używać Toolbox, **tożsamość agenta** również musi mieć rolę Foundry User w projekcie; samo nadanie jej deweloperowi nie wystarczy. To laboratorium nie wymaga żadnej z tych funkcji.

Po zakończeniu uruchom `azd ai agent delete` w katalogu tego przykładu. Sprawdź nazwę celu w monicie potwierdzenia; **nie** usuwaj współdzielonego projektu ani grupy zasobów. W skrypcie `--no-prompt` wymaga również `--force` jawnej zgody. Zobacz [Używanie harnessu Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) aby poznać aktualne ograniczenia dotyczące narzędzi, plików, tożsamości i wersji zapoznawczej.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->