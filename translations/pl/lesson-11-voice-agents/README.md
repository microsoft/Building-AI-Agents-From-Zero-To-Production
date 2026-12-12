# Lekcja 11: Nadaj agentowi głos dzięki agentom głosowym Foundry

> **Stan (sprawdzone w Microsoft Learn 10 grudnia 2026 r.).** Microsoft Foundry **agenci głosowi są
> ogólnie dostępni (GA)**. Niektóre powiązane elementy są nadal w **wersji zapoznawczej**: agenci głosowi GPT-Live
> (`sub_protocol: live`), `microsoft-realtime-flash-1` model, powiązania SIP, kampanie telefoniczne,
> dostarczanie po zakończeniu rozmowy, podrzędni agenci wbudowani i WebRTC. W tej lekcji używamy wyłącznie ścieżki GA i oznaczamy każdy element
> w wersji zapoznawczej. *Wersja zapoznawcza* oznacza brak umowy o poziomie świadczenia usług, możliwość zmian funkcji, a Microsoft nie
> zaleca używania jej w środowisku produkcyjnym.

> **Co zostało zweryfikowane.** Uruchomiono na żywo 10 grudnia 2026 r. w tymczasowym projekcie Foundry:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), tworzenie zarządzanego
> agenta głosowego, a także `voice_client.py` z `--text` oraz `--wav` (powitaniem, wywołaniem narzędzia, transkrypcją i dźwiękiem
> z powrotem). **Nie uruchomiono:** `azd deploy` do końca (zobacz ostatnią sekcję), klienta mikrofonowego, ścieżki opakowanej i środowiska testowego. Testy offline są uruchamiane w CI bez konta Azure.
> Ścieżka opakowana i środowisko testowe. Testy offline są uruchamiane w CI bez konta Azure.

W [Lekcji 2](../lesson-2-agent-development/README.md) tworzono agentów tekstowych. Wielu użytkowników nie
chce pisać: wolą rozmawiać bez użycia rąk i usłyszeć odpowiedź w mniej niż sekundę. Agent **głosowy**
robi dokładnie to. W tej lekcji utworzysz go za pomocą jednego `azd` polecenia, wdrożysz i przeprowadzisz
z nim rozmowę z poziomu Pythona **bez mikrofonu**.

## Czego się nauczysz

- Czym agent głosowy różni się od wcześniej utworzonych agentów tekstowych.
- Dwóch sposobów uruchamiania: **zarządzanego** (Foundry hostuje wszystko) lub **hostowanego opakowania** (Twój kod
  generuje odpowiedzi).
- Do czego służą ustawienia modelu czasu rzeczywistego, głosu, wykrywania tury i transkrypcji.
- Jak klient łączy się przez WebSocket i w jakiej kolejności widzisz zdarzenia podczas rozmowy.
- Jak testować za pomocą wpisanego tekstu lub nagranego pliku audio oraz (opcjonalnie) za pomocą mikrofonu.
- Podstawy dotyczące opóźnień, kosztów, regionów i zabezpieczeń.

## Wymagania wstępne

1. [Lekcji 2](../lesson-2-agent-development/README.md) (znasz już pojęcia agenta, instrukcji i narzędzia).
2. Projekt Microsoft Foundry w regionie, w którym dostępni są agenci głosowi (zobacz
   [obsługiwane regiony](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   oraz stronę **Modele** w swoim projekcie).
3. Rola **Użytkownik Foundry** w projekcie (umożliwia tworzenie agentów i wywoływanie ich).
4. Zalogowane Azure CLI (`az login`), **Azure Developer CLI (`azd`) w wersji 1.37.0 lub nowszej** z rozszerzeniem
   `azure.ai.agents` rozszerzenie **w wersji 1.0.0 lub nowszej** (lekcję uruchomiono z azd 1.40.2 i rozszerzeniem 1.3.1), a także
   **Python 3.12 lub nowszy**.
5. **Informacja o kosztach.** Agenci głosowi są rozliczani za dane wejściowe i wyjściowe modelu czasu rzeczywistego (tokeny audio), rozpoznawanie mowy
   na potrzeby transkrypcji oraz wszelkie dodane funkcje telefoniczne lub awatara. Krótka rozmowa testowa
   kosztuje kilka centów; pozostawienie otwartej sesji — nie. Zobacz
   [Cennik agentów głosowych](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Skonfiguruj Pythona z folderu lekcji:

```powershell
cd lesson-11-voice-agents
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
cd lesson-11-voice-agents
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 1. Agent głosowy czy tekstowy?

Agent **głosowy** to agent Foundry, którego środowisko uruchomieniowe obsługuje aktywną **sesję mowy na mowę** zamiast modelu
żądania i odpowiedzi. Dźwięk przepływa w obu kierunkach przez jedno otwarte połączenie. Foundry obsługuje
sesję za pośrednictwem **Voice Live**, usługi obsługującej rozpoznawanie mowy, **zarządzanie turami** (czyli rozpoznawanie
kiedy przestajesz mówić), model i syntezę mowy.

| | Agent tekstowy (Lekcja 2) | Agent głosowy |
|---|---|---|
| Dane wejściowe i wyjściowe | Tekst, jedno żądanie i jedna odpowiedź | Strumieniowe przesyłanie dźwięku w obu kierunkach (działa też tekst) |
| Połączenie | HTTPS (Responses API) | Jeden WebSocket na rozmowę |
| Kto decyduje, kiedy kończy się tura | Ty (wysyłasz wiadomość) | Usługa (wykrywanie tury) |
| Czy użytkownik może przerwać? | Nie | Tak (wtrącenie się) |
| Testowanie za pomocą `azd ai agent invoke` | Tak | **Nie.** To nie jest klient głosowy. Użyj środowiska testowego lub klienta Voice Live, takiego jak ten z tej lekcji |
| Tryb interakcji | Można zmienić | **Ustalany podczas tworzenia.** Aby go zmienić, utwórz kolejnego agenta |

Istnieją dwie **architektury** . Usługa wybiera jedną na podstawie wybranego modelu:

| Architektura | Przepływ | Wybierz, gdy |
|---|---|---|
| **Natywna mowa na mowę** (model czasu rzeczywistego) | dźwięk wejściowy, model, dźwięk wyjściowy | Chcesz uzyskać najbardziej naturalną rozmowę o najniższych opóźnieniach. W tej lekcji używamy tej opcji |
| **Łańcuchowa** | rozpoznawanie mowy, model tekstowy, synteza mowy | Potrzebujesz modelu tekstowego, pełnej kontroli nad transkrypcją lub głosami Azure i akceptujesz większe opóźnienie |

## 2. Opcja zarządzana czy hostowane opakowanie?

| Opcja | Co uruchamia logikę | Stan | Użyj, gdy |
|---|---|---|---|
| **Zarządzany agent głosowy** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Bez kodu, bez kontenera, **bez własnego wdrożenia modelu** | GA | Wystarczą instrukcje i narzędzia. **Ta lekcja** |
| Zarządzany agent głosowy z własnym modelem (`modelType: self_deployed`) | Foundry, we wdrożeniu utworzonym przez Ciebie | GA | Musisz używać własnego wdrożenia (limity przydziału, zgodność lub łańcuchowy model tekstowy) |
| **Hostowane opakowanie głosowe** (`conversationEngine: { type: hosted_agent }`) | Twój hostowany agent ([Lekcja 4](../lesson-4-agentdeployment/README.md)) generuje tekst odpowiedzi; opakowanie głosowe dodaje mowę | Sprawdź artykuł Learn: niektóre jego części są oznaczone jako wersja zapoznawcza | Twoja logika wymaga niestandardowego kodu, na przykład struktury aplikacji lub dostępu do danych prywatnych |

Obie opcje zarządzane zapewniają takie samo doświadczenie klienta. Hostowane opakowanie łączy w jednym dwa składniki
`azure.yaml` (hostowany element docelowy i opakowanie głosowe, które wskazuje go za pomocą `conversationEngine`). Ta lekcja
nie wdraża go; skorzystaj z
[instrukcji w Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Ustawienia kształtujące rozmowę

| Ustawienie | Działanie | W tej lekcji |
|---|---|---|
| **Model** (`model.id`) | Model mowy czasu rzeczywistego. W przypadku `modelType: managed`, **usługa** hostuje go | `gpt-realtime-2.1` |
| **Głos** (`voice`, czyli `audio.output.voice`) | Jak brzmi agent. Na przykład standardowe głosy Azure, takie jak `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Wykrywanie tury** (`audio.input.turnDetection`) | Kiedy rozmówca skończył mówić. Domyślnie włączone. Typy obejmują `server_vad` (wykrywanie na podstawie ciszy), `semantic_vad` oraz typy semantyczne Azure | Domyślnie |
| **Transkrypcja** (`audio.input.transcription`) | Tekst wypowiedzi rozmówcy do dzienników i wyświetlania. Nazwa *modelu* na przykład `azure-speech`, a nie wdrożenie | Domyślnie |
| **Powitanie** (`greeting`) | Co mówi agent po rozpoczęciu sesji | Szablon |
| **Instrukcje** | Polecenia głosowe są krótkie: osobowość, otoczenie („podczas rozmowy telefonicznej”), ton, cel i ograniczenia | Zobacz `azure.yaml` |
| **Narzędzia** (`tools`) | Funkcje, które agent może wywoływać. Klient uruchamia `function` narzędzie i zwraca wynik | `get_onboarding_checklist` |
| **Format audio** | Domyślnie: 24 kHz, 16-bitowe, mono PCM | Tak samo |

Otwórz `azure.yaml` w tym folderze. Wszystkie powyższe ustawienia znajdują się w jednym bloku usługi, bez kodu.
Learn zawiera pełną listę pól zaawansowanych
[Konfigurowanie agenta głosowego](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Wybierając model, miej otwarty harmonogram wycofywania.** Modele czasu rzeczywistego są wycofywane zgodnie z opublikowanym
> harmonogramem. 10 grudnia 2026 r. w Learn podano, że `gpt-realtime` (2025-08-28) zostanie wycofany 2 marca 2027 r. (zastępczy
> `gpt-realtime-2.1`), `gpt-realtime-mini` 15 czerwca 2027 r. (zastępczy `gpt-realtime-2.1-mini`) oraz
> `gpt-live-1` 10 września 2027 r. (zastępczy `gpt-live-1.1`). `azd` pomoc nadal pokazuje
> `gpt-realtime` jako model domyślny, dlatego w tej lekcji ustawiamy `gpt-realtime-2.1` jawnie. Sprawdź
> [harmonogram wycofywania modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> przed rozpoczęciem pracy. Zasady kursu dotyczące `gpt-5.1` agentów tekstowych nie mają zastosowania do modeli czasu rzeczywistego. To
> odrębne rodziny modeli z własnymi terminami.

## 4. Tworzenie i wdrażanie agenta głosowego

`azd ai agent init --kind prompt-voice` utworzy za Ciebie manifest. To repozytorium zawiera już
wynik z instrukcjami, powitaniem i narzędziem Dev Buddy, więc możesz pominąć `init` i użyć `azure.yaml` bez zmian.
Aby zobaczyć, co generuje `init` , uruchom polecenie w pustym folderze tymczasowym:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Polecenie zapisuje `kind: prompt-voice`, `modelType: managed`, `model.id` i `voice`. Flaga `--voice`
jest przeznaczona tylko dla **nowych** agentów głosowych: aby później zmienić głos, edytuj `azure.yaml`. Pamiętaj, że `init` w
istniejącym projekcie zapisuje również punkt końcowy projektu w `azure.yaml`. Nie zatwierdzaj tego pliku, jeśli zawiera prawdziwy
punkt końcowy.

Aby wdrożyć agenta z tej lekcji, skopiuj `azure.yaml` do pustego folderu, a następnie uruchom `azd ai agent init`
i wybierz projekt albo wskaż projekt, który już masz. Poniższe kroki zakładają, że jesteś w
folderze, którego `azure.yaml` definiuje `dev-onboarding-voice` usługę i środowisko azd:

```powershell
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

```bash
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

`azd provision` jest potrzebne tylko wtedy, gdy projekt jeszcze nie istnieje; jeśli używasz istniejącego projektu,
pomiń ten krok. W danych wyjściowych punktu końcowego znajdź `endpoints.voice` kończący się na `/endpoint/protocols/voice?api-version=v1`.
To adres WebSocket protokołu głosowego.

## 5. Łączenie z poziomu Pythona bez mikrofonu

`voice_client.py` otwiera połączenie WebSocket Voice Live z agentem przy użyciu pakietu SDK Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) i własnego logowania
(`DefaultAzureCredential`). Potrzebuje tylko punktu końcowego projektu i nazwy agenta:

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:VOICE_AGENT_NAME = "dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export VOICE_AGENT_NAME="dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

Klient wyświetla powitanie, zadaje pytanie, lokalnie obsługuje każde wywołanie narzędzia i wyświetla transkrypcję,
ilość odebranego dźwięku, czas do pierwszego dźwięku i typy odebranych zdarzeń. Aby przekazać nagrane pytanie
tak, jakby pochodziło z mikrofonu, podaj plik WAV: 24 kHz, 16-bitowy, mono, używając `--wav question.wav`; klient
przesyła strumień w czasie rzeczywistym, a następnie dodaje sekundę ciszy, aby wykrywanie tury rozpoznało koniec wypowiedzi.

### Przepływ zdarzeń

Nie musisz zapamiętywać protokołu, ale znajomość kolejności ułatwia debugowanie:

| Krok | Zdarzenie (serwer do klienta, chyba że zaznaczono inaczej) | Znaczenie |
|---|---|---|
| 1 | `session.created`, `session.updated` | Sesja rozpoczęła się z ustawieniami agenta |
| 2 | `response.created`, a następnie `response.output_audio.delta` oraz `response.output_audio_transcript.*` | Odtwarzane jest powitanie |
| 3 | `conversation.item.create` oraz `response.create` (klient do serwera) | Wysyłasz turę tekstową. W przypadku dźwięku wysyłasz `input_audio_buffer.append` zamiast tego |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Wykrywanie tury rozpoznało początek i koniec mówienia (tylko audio) |
| 5 | `conversation.item.input_audio_transcription.completed` | Tekst wypowiedzianej przez Ciebie kwestii |
| 6 | `response.function_call_arguments.done` | Agent chce użyć Twojego narzędzia. Odpowiadasz elementem `function_call_output` i `response.create` |
| 7 | `response.output_audio.delta` (wieloma), `response.output_audio_transcript.done` | Wypowiedź agenta w małych fragmentach, odtwarzanych po ich odebraniu |
| 8 | `response.done` | Tura się zakończyła. `status` to `completed`albo podaje przyczynę odmowy |

Wszystko jest tekstem JSON przesyłanym przez jedno połączenie WebSocket; dźwięk jest zakodowany w base64 w `delta`. W przeglądarce używa się
tych samych zdarzeń, dlatego SDK udostępnia je jako typowane obiekty.

## 6. Opcjonalnie: użyj mikrofonu

`voice_mic.py` przesyła dźwięk z mikrofonu do agenta i odtwarza odpowiedź, umożliwiając przerwanie (gdy zaczniesz mówić,
dźwięk oczekujący w kolejce zostanie odrzucony). Użyj zestawu słuchawkowego, aby agent nie słyszał samego siebie.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Ten krok jest **opcjonalny i nie został zweryfikowany** w tym kursie: maszyna testowa nie miała sprzętu audio. Jeśli
> coś nie działa poprawnie, przetestuj tego samego agenta w środowisku testowym portalu Foundry (**Twórz > Agentów >** swojego agenta **> Otwórz
> w środowisku testowym**) aby rozróżnić problem z klientem od problemu z agentem.

## 7. Opóźnienia, koszty, regiony i bezpieczeństwo

- **Opóźnienia.** Naturalna rozmowa wymaga, aby pierwszy dźwięk pojawił się znacznie przed upływem sekundy. Klient wyświetla
  *czas do pierwszego dźwięku*. Wywołania narzędzi go wydłużają, więc dbaj o szybkość narzędzi i używaj odpowiedzi wstępnej (krótkiej
  „chwileczkę”) w przypadku wolnych operacji. Architektura kaskadowa dodaje etap pośredni na każdym kroku.
- **Koszty.** Opłaty zależą od tokenów audio i usług mowy, więc nawet długa, cicha sesja nadal
  kosztuje. Zamykaj niepotrzebne już sesje. Zdarzenie `response.done` może zawierać szacowany koszt, który
  wyświetla klient. Traktuj go jako szacunek, a nie rachunek.
- **Regiony i modele.** Dostępność zależy od regionu projektu, modelu, głosu i subskrypcji.
  Sprawdź stronę **Modele** w portalu, a nie tylko w tej lekcji.
- **Bezpieczeństwo.** Nigdy nie umieszczaj kluczy ani tokenów na stronie internetowej ani w aplikacji mobilnej. Klient w Pythonie uwierzytelnia się przy użyciu
  Twojej tożsamości Microsoft Entra ID. Aplikacja przeglądarkowa powinna pobierać krótkotrwałe poświadczenie z **własnego
  zaplecza**, przechowującego tożsamość i rolę Foundry User. Nie zapisuj pełnych nagrań ani transkrypcji:
  głos może pozwolić zidentyfikować osobę, dlatego `.gitignore` wyklucza `*.wav`.
- **Zabezpieczenia.** W instrukcjach określ, że agent nie może prosić o hasła ani tokeny, tak jak zrobiono to w instrukcjach
  tej lekcji, i dodaj zasady bezpieczeństwa treści, tak jak w [Lekcji 5](../lesson-5-hosted-agents-production/README.md).

## 8. Czyszczenie zasobów

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Dodaj `--force` ponieważ w przeciwnym razie agent z aktywnymi lub niedawnymi sesjami nie zostanie usunięty. Usuń lokalne
`reply.wav` pliki. Jeśli `azd` utworzono dla Ciebie dedykowany projekt, `azd down` usuwa całą **grupę
zasobów**: nigdy nie uruchamiaj tego polecenia dla projektu współdzielonego.

## Rozwiązywanie problemów

| Objaw | Przyczyna | Rozwiązanie |
|---|---|---|
| `azd ai agent invoke` informuje, że nie może rozpocząć rozmowy głosowej | Agenci głosowi nie są agentami tekstowymi | Użyj `voice_client.py` albo środowiska testowego |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Brak zmiennej | Ustaw ją na punkt końcowy projektu (przy użyciu `/api/projects/<project>`) |
| `Could not get an access token` | Brak uwierzytelnienia | Uruchom `az login` |
| `403` lub błąd uprawnień przy nawiązywaniu połączenia | Brak roli | Poproś o rolę **Foundry User** w projekcie |
| Model lub głos odrzucony podczas wdrażania | Niedostępne w Twoim regionie | Wybierz inny model lub głos na stronie **Modele** w portalu albo wybierz inny region |
| `needs 24 kHz, 16-bit, mono PCM` | Nieprawidłowy format WAV | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agent kończy działanie bez dźwięku | Usunięto tryb wyjściowy audio | Pozostaw `outputModalities` jako domyślny albo uwzględnij `audio` |
| Brak transkrypcji tego, co zostało powiedziane | Transkrypcja wyłączona | Ustaw `audio.input.transcription.model` na `azure-speech` |
| Agent ciągle odpowiada samemu sobie | Dźwięk z głośników trafia do mikrofonu | Użyj zestawu słuchawkowego |
| `Timed out waiting for the agent` | Wolne narzędzie lub ograniczona wydajność | Zwiększ `--timeout`, sprawdź narzędzie |

## Co zostało zweryfikowane

Testy na żywo przeprowadzono z `azure-ai-projects` 2.11.0 i zarządzanym modelem `gpt-realtime-2.1` (nie był potrzebny model
wdrożony samodzielnie):

- **`azd ai agent init`** z `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  wygenerowało użyty tutaj kształt manifestu (`modelType: managed`, `model.id`, na poziomie głównym `voice`). Zapisuje
  rzeczywisty punkt końcowy projektu w wygenerowanym `azure.yaml`, więc nie zatwierdzaj tego pliku w repozytorium.
- **`azd deploy`** zaakceptowało manifest i przeszło do etapu „Wdrażanie agenta głosowego”, ale na maszynie testowej
  trzykrotnie zakończyło się niepowodzeniem z powodu `AzureDeveloperCLICredential: exit status 1`: powolne żądanie `az` tokenu przekroczyło
  krótki limit czasu uwierzytelniania azd. Zamiast tego utworzyliśmy tę samą wersję agenta za pomocą SDK języka Python
  (`agents.create_version` z tym samym modelem, instrukcjami, powitaniem i narzędziem). Jeśli zobaczysz ten błąd,
  rozgrzej połączenie za pomocą `az account get-access-token`, a następnie ponów próbę. W tym kursie nie potwierdzono pomyślnego wdrożenia za pomocą azd.
- **`--text "What should I do on day two?"`**: powitanie zostało odtworzone jako dźwięk (po około 9 s), agent wywołał
  `get_onboarding_checklist` z `{"day": 2}`, odczytał trzy elementy i przesłał strumieniowo około 14 s dźwięku
  wraz z transkrypcją. Czas do pierwszego dźwięku wyniósł 0,78 s, łącznie z wywołaniem narzędzia. Około 120 zdarzeń, głównie
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` oraz `response.output_item.added`. Usługa zgłosiła koszt około
  0,013 USD za turę (— to szacunek).
- **`--wav`** z plikiem mono 24 kHz przesyłanym strumieniowo w czasie rzeczywistym: agent odpowiedział i wywołał narzędzie
  (pierwszy dźwięk pojawił się po 1,5 s), ale klient wyświetlił `Heard: (nothing)`, więc transkrypcja wejściowa nie została zwrócona w
  tym przebiegu. Traktuj transkrypcję własnej wypowiedzi jako niepotwierdzoną.
- Czyszczenie: agenta usunięto z wymuszeniem, a późniejsze wyświetlenie listy potwierdziło, że nic nie pozostało.

## Źródła

- [Szybki start: tworzenie agenta promptów obsługującego głos](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfigurowanie agenta głosowego](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenci w Microsoft Foundry (agenci głosowi, funkcje ogólnodostępne i w wersji zapoznawczej)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Wdrażanie hostowanego agenta głosowego](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Cennik agentów obsługujących głos](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Obsługiwane regiony i limity](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Harmonogram wycofywania modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Następne kroki

- Wróć do [Lekcja 2: tworzenie agentów](../lesson-2-agent-development/README.md).
- Następnie: [Lekcja 12: monitorowanie agentów na środowisku produkcyjnym](../lesson-12-production-monitoring/README.md). Wykresy dotyczące głosu
  takie jak opóźnienie połączenia, wymagają usługi Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->