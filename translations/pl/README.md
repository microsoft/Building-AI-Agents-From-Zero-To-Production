# Tworzenie agentów AI od podstaw do wdrożenia produkcyjnego

![Tworzenie agentów AI od podstaw do wdrożenia produkcyjnego](../../translated_images/pl/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Obsługa wielu języków

#### Tłumaczenia przygotowywane przez [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabski](../ar/README.md) | [Bengalski](../bn/README.md) | [Bułgarski](../bg/README.md) | [Birmański (Mjanma)](../my/README.md) | [Chiński (uproszczony)](../zh-CN/README.md) | [Chiński (tradycyjny, Hongkong)](../zh-HK/README.md) | [Chiński (tradycyjny, Makau)](../zh-MO/README.md) | [Chiński (tradycyjny, Tajwan)](../zh-TW/README.md) | [Chorwacki](../hr/README.md) | [Czeski](../cs/README.md) | [Duński](../da/README.md) | [Niderlandzki](../nl/README.md) | [Estoński](../et/README.md) | [Fiński](../fi/README.md) | [Francuski](../fr/README.md) | [Niemiecki](../de/README.md) | [Grecki](../el/README.md) | [Hebrajski](../he/README.md) | [Hindi](../hi/README.md) | [Węgierski](../hu/README.md) | [Indonezyjski](../id/README.md) | [Włoski](../it/README.md) | [Japoński](../ja/README.md) | [Kannada](../kn/README.md) | [Khmerski](../km/README.md) | [Koreański](../ko/README.md) | [Litewski](../lt/README.md) | [Malajski](../ms/README.md) | [Malajalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepalski](../ne/README.md) | [Nigeryjski pidżyn](../pcm/README.md) | [Norweski](../no/README.md) | [Perski (Farsi)](../fa/README.md) | [Polski](./README.md) | [Portugalski (Brazylia)](../pt-BR/README.md) | [Portugalski (Portugalia)](../pt-PT/README.md) | [Pendżabski (gurmukhi)](../pa/README.md) | [Rumuński](../ro/README.md) | [Rosyjski](../ru/README.md) | [Serbski (cyrylica)](../sr/README.md) | [Słowacki](../sk/README.md) | [Słoweński](../sl/README.md) | [Hiszpański](../es/README.md) | [Suahili](../sw/README.md) | [Szwedzki](../sv/README.md) | [Tagalski (Filipiński)](../tl/README.md) | [Tamilski](../ta/README.md) | [Telugu](../te/README.md) | [Tajski](../th/README.md) | [Turecki](../tr/README.md) | [Ukraiński](../uk/README.md) | [Urdu](../ur/README.md) | [Wietnamski](../vi/README.md)

> **Wolisz sklonować repozytorium lokalnie??**
>
> To repozytorium zawiera tłumaczenia na ponad 50 języków, co znacznie zwiększa rozmiar pobieranych danych. Aby sklonować repozytorium bez tłumaczeń, użyj rzadkiego pobierania:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> Dzięki temu pobierzesz wszystko, czego potrzebujesz, aby ukończyć kurs, znacznie szybciej.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Kurs omawiający podstawy cyklu tworzenia agentów AI

[![Licencja GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Współtwórcy GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Zgłoszenia GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Żądania ściągnięcia GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Zapraszamy do przesyłania PR-ów](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 Pierwsze kroki

Kurs obejmuje lekcje poświęcone podstawom tworzenia i wdrażania agentów AI.

Każda lekcja opiera się na poprzedniej, dlatego zalecamy rozpoczęcie od początku i przejście całego kursu.

Jeśli chcesz dowiedzieć się więcej o agentach AI, zajrzyj do [kursu „Agenci AI dla początkujących”](https://aka.ms/ai-agents-beginners).

### Poznaj innych uczestników i uzyskaj odpowiedzi na pytania

Jeśli napotkasz trudności lub masz pytania dotyczące tworzenia agentów AI, dołącz do naszego dedykowanego kanału Discord na [Discordzie Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### Wymagania

Lekcje 1 i 5 dotyczą decyzji projektowych i produkcyjnych. Pozostałe lekcje zawierają przykłady, które można uruchomić. Możesz [utworzyć fork tego repozytorium](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) i stworzyć własną kopię.

W tym kursie obecnie korzystamy z następujących narzędzi:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — projekt z wdrożonym modelem z serii **GPT-5** model (na przykład `gpt-5.1`). **Nie** używaj wycofanych modeli GPT-4o / i GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — zaloguj się za pomocą `az login` przed uruchomieniem dowolnego przykładu
- **Python 3.12 lub nowszy**

Przed rozpoczęciem upewnij się, że masz dostęp do tych usług.

**Cykl życia modelu:** Modele Foundry są wycofywane zgodnie z opublikowanym harmonogramem. Według stanu na 10 grudnia 2026 r. Microsoft Learn podaje, że model agenta do programowania `gpt-5-codex` (model agenta do programowania) zostanie wycofany **17 marca 2027 r.** oraz `gpt-5.1` 13 lipca 2027 r. **nowsze modele GPT-5 i GPT-6 są ogólnie dostępne. Większość przykładów agentów tekstowych odczytuje nazwę wdrożenia ze zmiennej środowiskowej, takiej jak**; lub `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` ; niektóre wymagają jej podania, a inne mają wartość domyślną. Aby przejść na nowszy model, wdróż go i zmień zmienną w przykładzie lub zapisaną konfigurację agenta. Niektóre manifesty określają model bezpośrednio, w tym manifest z lekcji 8 `MODEL_DEPLOYMENT`. Przed rozpoczęciem sprawdź `azure.yaml`harmonogram wycofywania modeli [. Cotygodniowa kontrola CI ostrzega, gdy model wymieniony w tym kursie zbliża się do wycofania.](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) Opracowuj w kontenerze

### Konfiguracja

konfiguracja devcontainer [korzysta z publicznego obrazu](../../.devcontainer/devcontainer.json) i zawiera Python 3.12,
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` Node.js 22, Azure CLI, Azure Developer CLI
, Docker CLI oraz rozszerzenia Python i Bicep (`azd`)dla VS Code. Działa również w GitHub Codespaces. Prefiks
blokuje główną wersję obrazu; `3-` ustawia wersję Pythona na tę używaną przez CI kursu.
Konfiguracja kontenera nie wymaga prywatnego rejestru ani logowania do Azure. `3.12` Do pracy lokalnej zainstaluj Docker Desktop
lub inne środowisko zgodne z Dockerem

1. oraz rozszerzenie VS Code (Dev Containers) , a następnie uruchom Docker. **Otwórz to repozytorium w VS Code i uruchom polecenie** Dev Containers: Reopen in Container
2. z palety poleceń albo utwórz Codespace dla repozytorium. **Poczekaj, aż konfiguracja zainstaluje główne wymagania Pythona w** , automatycznie wybranym dla Pythona i nowych terminali. Nie aktywuj środowiska wirtualnego utworzonego w systemie hosta.
3. Utwórz główny plik `/home/vscode/.venvs/course`na podstawie
4. i zachowaj istniejące wartości, a następnie uzupełnij ustawienia projektu Microsoft Foundry i modelu. `.env` W terminalu kontenera zaloguj się za pomocą [`.env.example`](../../.env.example). W przypadku lekcji dotyczących wdrażania uruchom również
5. Postępuj zgodnie z instrukcjami lekcji, aby uruchomić przykłady. Porty DevUI `az login --use-device-code`port A2A `azd auth login --use-device-code`.

port serwera **8090-8096**, i porty ChatKit
oraz **9000**, są automatycznie przekazywane. **3000** Podczas konfiguracji kontenera nie są uruchamiani agenci ani tworzone zasoby Azure. **8001** Lekcja 4 wymaga dodatkowych zależności zaplecza, hostowanego agenta i frontendu. Postępuj zgodnie z jej
instrukcjami konfiguracji

, używając osobnych
[środowisk wirtualnych dla poszczególnych komponentów Pythona, tak aby każdy korzystał z własnych wymagań.](./lesson-4-agentdeployment/README.md)Zainstaluj pakiety frontendu za pomocą
z jego katalogu.
Python 3.12 w kontenerze deweloperskim może uruchamiać przykłady kursu i ChatKit. W przypadku `npm ci`
samego środowiska hostowanego użyj pliku Dockerfile z Pythonem 3.13 albo

źródła
z lekcji; oba rozwiązania wybierają środowisko wykonawcze niezależnie od kontenera deweloperskiego. `azd` Korzystając z GitHub Codespaces w przeglądarce, uruchom frontend z tego katalogu
i jawnie zezwól na przekazywaną nazwę hosta, uruchamiając

Kontener może uzyskać dostęp do demona Docker hosta, aby tworzyć obrazy na potrzeby lekcji 4. Otwieraj w nim tylko
zaufane repozytoria, ponieważ dostęp do Dockera daje kontrolę nad demonem hosta.
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Dane uwierzytelniające Azure nie są montowane z hosta; po przebudowaniu kontenera zaloguj się w nim ponownie
. Istniejące pliki
nigdy nie są nadpisywane podczas konfiguracji kontenera.
Koszty i usuwanie zasobów `.env` Lekcje praktyczne tworzą rzeczywiste zasoby Azure — projekt Microsoft Foundry

> **💰 , wdrożenie modelu, magazyn wektorowy oraz.** w lekcjach 4–6
> hostowani agenci i zestawy narzędzi. (Mogą one generować koszty, dopóki istnieją. Po ukończeniu lekcji lub kursu usuń) zasoby, których już nie potrzebujesz. Najprościej umieścić wszystko w dedykowanej grupie zasobów
> i po zakończeniu usunąć całą grupę:
> Możesz też usuwać poszczególnych agentów, magazyny wektorowe i zestawy narzędzi z portalu Foundry.
> Uwaga dotycząca modeli
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Ten kurs udostępnia wszystkie modele za pośrednictwem

> **Microsoft Foundry.** . Nie **korzysta z**. GitHub Models **, który został wycofany**
> 30 lipca 2026 r. *— Microsoft Foundry to*, oficjalna ścieżka migracji. Jeśli masz starszy kod korzystający z GitHub Models, wskaż zamiast niego wdrożenie modelu Foundry. **Rozpocznij od** wyboru typu agenta
> , aby porównać agentów promptowych i hostowanych Foundry, uprzednio udostępniony
> podgląd

w Foundry oraz agentów Microsoft 365 Copilot. W tym kursie logika agenta Developer Onboarding pozostaje [w Twoim kodzie, a Foundry zarządza jego środowiskiem produkcyjnym.](./lesson-1-agent-design/README.md#choosing-an-agent-type)
Aby zobaczyć różnicę w kodzie, uruchom **(laboratorium zapisanego agenta promptowego i zarządzanego mechanizmu)** . Domyślny agent promptowy zwraca listę kontrolną wdrożenia. Przykład z mechanizmem zapisuje ją w obszarze roboczym konwersacji i odczytuje przy następnej turze. Użyj
lekcji 4
zamiast tego, gdy potrzebujesz, aby Foundry uruchamiało własny proces Pythona. Przed wyborem modelu, narzędzia lub środowiska wykonawczego w wersji zapoznawczej sprawdź

tabelę dostępności Foundry [.](./lesson-2-agent-development/saved-agents/README.md)Lekcje [Lekcja](./lesson-4-agentdeployment/README.md) Opis [Projektowanie agentów](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) Wprowadzenie do przypadku użycia agenta „Developer Onboarding” oraz do projektowania skutecznych agentów

## Tworzenie agentów

| **Korzystając z Microsoft Agent Framework**         | **MAF**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [, zbuduj zestaw wyspecjalizowanych agentów, którzy pomogą nowym programistom rozpocząć pracę.](./lesson-1-agent-design/README.md)       | Ewaluacja agentów  |
| [Korzystając z Microsoft Foundry, sprawdź skuteczność naszych agentów AI i dowiedz się, jak ją poprawić.](./lesson-2-agent-development/README.md)  | Wdrażanie agentów (Korzystając z hostowanych agentów Microsoft Foundry i OpenAI ChatKit, dowiedz się, jak wdrożyć agenta AI w środowisku produkcyjnym.)Hostowani agenci w środowisku produkcyjnym       |
| [Przygotuj hostowanego agenta do wdrożenia w środowisku korporacyjnym: hostowani agenci a hosty możliwości, własny magazyn danych, pamięć i nadzór.](./lesson-3-agent-evals/README.md)  | Kurs obejmujący podstawy cyklu tworzenia agentów AI |
| [Licencja GitHub](./lesson-4-agentdeployment/README.md)   | Współtwórcy GitHub       |
| [Zgłoszenia GitHub](./lesson-5-hosted-agents-production/README.md)   | Żądania ściągnięcia GitHub       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Zdefiniuj narzędzia raz i zarządzaj nimi centralnie: utwórz zestaw narzędzi, korzystaj z niego z poziomu agenta za pośrednictwem jednego punktu końcowego MCP i bezpiecznie wersjonuj narzędzia.       |
| [Wielu agentów i A2A](./lesson-7-multi-agent-a2a/README.md)   | Łącz agentów jako usługi sieciowe: udostępniaj agenta za pośrednictwem otwartego protokołu Agent-to-Agent (A2A) i korzystaj ze zdalnego agenta jak z równorzędnego.       |
| [Agenci hostowani we własnym klastrze AKS (Wersja zapoznawcza)](./lesson-8-hosted-agents-on-aks/README.md)   | Uruchom hostowanego agenta w zarządzanym przez siebie klastrze Kubernetes: użyj własnego klastra AKS, wspólnego modelu operacyjnego, sprawdzenia klastra przed wdrożeniem i instrukcji wdrażania.       |
| [Optymalizator agentów (Wersja zapoznawcza)](./lesson-9-agent-optimizer/README.md)   | Ulepszaj agenta w oparciu o ewaluację: oceń wersję bazową, pozwól optymalizatorowi agentów zaproponować kandydatów, a następnie sprawdź i zastosuj najlepszy.       |
| [Procedury (Wersja zapoznawcza)](./lesson-10-routines/README.md)   | Uruchamiaj agenta według harmonogramu lub w odpowiedzi na zdarzenie, przeglądaj historię uruchomień i usuwaj procedury, aby przestały zużywać tokeny.       |
| [Agenci głosowi](./lesson-11-voice-agents/README.md)   | Nadaj agentowi głos: utwórz zarządzanego agenta głosowego, rozmawiaj z nim z poziomu Pythona bez mikrofonu oraz poznaj przepływ zdarzeń, opóźnienia i zabezpieczenia.       |
| [Monitorowanie środowiska produkcyjnego](./lesson-12-production-monitoring/README.md)   | Zarządzaj agentem po uruchomieniu: wysyłaj ślady do Application Insights, wykonuj na nich zapytania za pomocą KQL i oceniaj ruch na żywo przy użyciu ciągłej ewaluacji (wersja zapoznawcza).       |
| [CI/CD dla agentów](./lesson-13-agent-cicd/README.md)   | Zapobiegaj regresjom agentów: uruchamiaj ewaluacje i testy dymne w GitHub Actions, a następnie promuj przetestowaną wersję do środowiska produkcyjnego.       |
| [Pamięć i umiejętności (Wersja zapoznawcza)](./lesson-14-memory-and-skills/README.md)   | Zapewnij agentowi pamięć długoterminową między konwersacjami i twórz wielokrotnego użytku, wersjonowane umiejętności dołączane do agentów.       |


## Weryfikowanie przykładów

Przepływ pracy [weryfikacji kursu](../../.github/workflows/smoke-test-hosted-agent.yml) jest uruchamiany przy żądaniach ściągnięcia, wypchnięciach do `main`i co tydzień. Cotygodniowe uruchomienie wykrywa zmiany spoza tego repozytorium, w tym zależności, nowe wydania rozszerzeń azd lub Foundry oraz zmiany w dokumentacji. Te zadania wymagają dostępu do sieci, aby instalować pakiety, ale **nie wymagają konta Azure, wdrożenia modelu, PAT ani prawdziwego `.env`**.

| Test | Odtwarzanie lokalne |
| --- | --- |
| Zachowanie przykładów w Pythonie i zgodność zestawu SDK | Użyj **oddzielnego środowiska wirtualnego** w katalogu głównym repozytorium (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, zgodnego ze środowiskiem uruchomieniowym), a także `lesson-4-agentdeployment/chatkit-server` (3.12). W każdym z nich uruchom `python -m pip install -r requirements.txt`, `python -m pip check`, a następnie `python -m unittest discover -v -s tests`. |
| Kontener deweloperski | CI kompiluje cały `.devcontainer` konfigurację, w tym jej funkcje i `postCreateCommand`, a następnie uruchamia `python -m pip check` i główny zestaw testów jako `vscode` w środowisku wirtualnym kursu. Aby odtworzyć ten proces, przebuduj kontener deweloperski w VS Code lub Codespaces i uruchom te kontrole w jego terminalu. Testy kontraktowe repozytorium wymagają również, aby jego wersja Pythona była zgodna z macierzą CI kursu. |
| Kontrakty repozytorium | Część głównego zestawu testów (`tests/test_repository_contracts.py`). Test kończy się niepowodzeniem, gdy definicja azd wskazuje brakujący punkt wejścia, plik Dockerfile lub folder projektu, odczytuje nieudokumentowaną zmienną albo zawiera zestaw testów, którego CI nie uruchamia. Skanuje również źródła w poszukiwaniu wycofanych modeli, starszych klientów oraz aktywnych identyfikatorów lub sekretów. |
| Frontend ChatKit | Wykonaj `lesson-4-agentdeployment/chatkit-server/frontend`, uruchom `npm ci` i `npm run build` z Node.js 22. |
| Pakowanie wdrożeniowe | CI kompiluje opcjonalny rejestr Bicep, buduje obrazy Docker agenta hostowanego z Lekcji 4 i agenta AKS z Lekcji 8 na podstawie przypiętych wymagań oraz sprawdza `/readiness` w każdym z nich. Uruchamia `azd ai agent doctor --local-only` z nieroutowalnym testowym punktem końcowym przy każdym `azure.yaml` w (hostowanym, zarządzanym środowisku testowym i [hostowanym w AKS](./lesson-8-hosted-agents-on-aks/README.md) obecnie). Żądania ściągnięcia korzystają z przypiętych wersji azd i rozszerzeń (`.github/azd-extensions.txt`); cotygodniowe uruchomienie instaluje również najnowsze wersje za pomocą `azd ext install microsoft.foundry`. Nie wdraża agenta. |
| Składnia przepływów pracy | CI uruchamia actionlint dla przepływu pracy kursu oraz szablonów wdrażania i ewaluacji z Lekcji 13. Lokalnie uruchom `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Udokumentowane polecenia azd | `python .github/scripts/check_azd_docs.py` sprawdza przykłady w Markdown i bloki GitHub Actions `run:` i kończy się niepowodzeniem, gdy `azd` polecenia, podpolecenia lub flagi nie ma w zainstalowanym interfejsie CLI. Uruchom go po zainstalowaniu rozszerzeń wymienionych w `.github/azd-extensions.txt`; logowanie nie jest potrzebne. |
| Cykl życia modeli | Podczas cotygodniowego uruchomienia `python .github/scripts/check_model_lifecycle.py` porównuje każdy model wymieniony w źródłach z [harmonogramem wycofywania modeli w Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Ostrzega 180 dni przed wycofaniem i kończy się niepowodzeniem 60 dni przed nim. |
| Dokumentacja i składnia | CI kompiluje śledzone pliki Pythona oraz sprawdza lokalne ścieżki, kotwice i publiczne linki w źródłowym Markdown. Wygenerowane tłumaczenia nie są edytowane. |

**Co wymaga Azure:** kontrole lokalne nie mogą potwierdzić, że model jest dostępny w Twoim regionie, tożsamość może odczytywać Twoje dane ani że agent udziela przydatnych odpowiedzi. Aby przeprowadzić test dymny **istniejącego** wdrożenia, uruchom **Weryfikacja kursu Foundry → Uruchom przepływ pracy** w `main`. Wybierz `hosted`, `prompt`lub `harness` i podaj odpowiednią nazwę agenta. Test/harness sprawdza zapisane środowisko uruchomieniowe, wysyła monit przez punkt końcowy Responses przypisany do agenta, wymaga ukończonego, niepustego tekstu i usuwa jego konwersację. Test hostowany korzysta z [przypadków testów dymnych z Lekcji 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Żadne z tych zadań nie wdraża agenta.

Skonfiguruj zmienną repozytorium `FOUNDRY_PROJECT_ENDPOINT`, a także sekrety `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` i `AZURE_SUBSCRIPTION_ID` dla tożsamości GitHub sfederowanej za pomocą OIDC [OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) z **uprawnieniem Użytkownik Foundry** do projektu testowego. Wywołania modeli i narzędzi mogą wiązać się z opłatami. Użyj [Lekcji 3](./lesson-3-agent-evals/README.md) do oceny jakości; pomyślny test dymny nie jest oceną jakości.

## 🎒 Inne kursy

Nasz zespół tworzy inne kursy! Zobacz:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j dla początkujących](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js dla początkujących](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain dla początkujących](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agenci
[![AZD dla początkujących](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI dla początkujących](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP dla początkujących](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Agenci AI dla początkujących](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Seria o generatywnej AI
[![Generatywna AI dla początkujących](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generatywna AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generatywna AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generatywna AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Podstawy
[![Uczenie maszynowe dla początkujących](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Nauka o danych dla początkujących](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI dla początkujących](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Cyberbezpieczeństwo dla początkujących](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Tworzenie aplikacji internetowych dla początkujących](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT dla początkujących](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Tworzenie aplikacji XR dla początkujących](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Seria o Copilot
[![Copilot do programowania w parze z AI](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot dla C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Przygoda z Copilotem](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Współtworzenie

Ten projekt jest otwarty na wkład i sugestie. Większość form wkładu wymaga zaakceptowania
Umowy licencyjnej współtwórcy (CLA) , potwierdzającej, że masz prawo i faktycznie udzielasz nam
praw do wykorzystania Twojego wkładu. Szczegóły znajdziesz pod adresem <https://cla.opensource.microsoft.com>.

Po przesłaniu żądania ściągnięcia bot CLA automatycznie ustali, czy musisz dostarczyć
umowę CLA, i odpowiednio oznaczy żądanie ściągnięcia (np. kontrolą stanu lub komentarzem). Wystarczy postępować zgodnie z instrukcjami
przekazanymi przez bota. Będzie to potrzebne tylko raz we wszystkich repozytoriach korzystających z naszej umowy CLA.

Ten projekt przyjął [Kodeks postępowania projektów Open Source firmy Microsoft](https://opensource.microsoft.com/codeofconduct/).
Więcej informacji znajdziesz w [sekcji FAQ dotyczącej Kodeksu postępowania](https://opensource.microsoft.com/codeofconduct/faq/) lub
skontaktuj się z [opencode@microsoft.com](mailto:opencode@microsoft.com) w razie dodatkowych pytań lub uwag.

## Znaki towarowe

Ten projekt może zawierać znaki towarowe lub logotypy projektów, produktów albo usług. Dozwolone użycie znaków towarowych lub logotypów firmy Microsoft
podlega zasadom określonym w
[wytycznych firmy Microsoft dotyczących znaków towarowych i marki](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Używanie znaków towarowych lub logotypów firmy Microsoft w zmodyfikowanych wersjach tego projektu nie może wprowadzać w błąd ani sugerować, że projekt jest sponsorowany przez Microsoft.
Każde użycie znaków towarowych lub logotypów stron trzecich podlega zasadom tych podmiotów.

## Uzyskiwanie pomocy

Jeśli napotkasz problem lub masz pytania dotyczące tworzenia aplikacji AI, dołącz do:

[serwera Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

Jeśli chcesz przekazać opinię o produkcie lub zgłosić błędy napotkane podczas tworzenia aplikacji, odwiedź:

[![forum deweloperów Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->