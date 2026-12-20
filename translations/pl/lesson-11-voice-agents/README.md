# Lekcja 11: Nadaj swojemu agentowi głos dzięki agentom głosowym Foundry

> **Stan (zweryfikowano w Microsoft Learn 10 grudnia 2026 r.).** Agenci głosowi Microsoft Foundry **są
> ogólnie dostępni (GA)**. Niektóre powiązane funkcje są nadal **w wersji zapoznawczej**: agenci głosowi GPT-Live
> (`sub_protocol: live`), model `microsoft-realtime-flash-1` , powiązania SIP, kampanie telefoniczne,
> dostarczanie po zakończeniu rozmowy, podagenci wbudowani i WebRTC. W tej lekcji korzystamy wyłącznie ze ścieżki GA i oznaczamy każdą funkcję
> w wersji zapoznawczej. *Wersja zapoznawcza* oznacza brak umowy o poziomie usług, możliwość zmian funkcji i brak
> rekomendacji Microsoft dotyczącej użycia produkcyjnego.

> **Co zweryfikowano.** Uruchomiono na żywo 10 grudnia 2026 r. w tymczasowym projekcie Foundry:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), utworzenie zarządzanego
> agenta głosowego oraz `voice_client.py` z `--text` i `--wav` (powitaniem, wywołaniem narzędzia, transkrypcją i dźwiękiem
> z powrotem). **Nie uruchomiono:** `azd deploy` do końca (zobacz ostatnią sekcję), klient mikrofonowy, ścieżka opakowania hostowanego i środowisko testowe. Testy offline uruchamiane są w CI bez konta Azure.
> Ustaw

W [Lekcji 2](../lesson-2-agent-development/README.md) zbudowano agentów tekstowych. Wielu użytkowników nie chce
pisać: wolą mówić bez użycia rąk i usłyszeć odpowiedź w mniej niż sekundę. Agent **głosowy**
robi właśnie to. W tej lekcji utworzysz go za pomocą jednego `azd` polecenia, wdrożysz go i przeprowadzisz z nim
rozmowę w języku Python **bez mikrofonu**.

## Czego się nauczysz

- Czym agent głosowy różni się od wcześniej utworzonych agentów tekstowych.
- Jak uruchomić agenta na dwa sposoby: **zarządzany** (Foundry obsługuje wszystko) albo **opakowanie hostowane** (twój kod
  generuje odpowiedzi).
- Do czego służą ustawienia modelu czasu rzeczywistego, głosu, wykrywania tury i transkrypcji.
- Jak klient łączy się przez WebSocket i w jakiej kolejności pojawiają się zdarzenia podczas rozmowy.
- Jak testować za pomocą wpisanego tekstu lub nagranego pliku audio, a (opcjonalnie) za pomocą mikrofonu.
- Podstawy opóźnień, kosztów, regionów i zabezpieczeń.

## Wymagania wstępne

1. [Lekcja 2](../lesson-2-agent-development/README.md) (wiesz już, czym jest agent, instrukcje i narzędzie).
2. Projekt Microsoft Foundry w regionie, w którym dostępni są agenci głosowi (zobacz
   [obsługiwane regiony](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   i stronę **Modele** swojego projektu).
3. Rola **Użytkownik Foundry** w projekcie (pozwala tworzyć agentów i wywoływać ich).
4. Zalogowany interfejs wiersza polecenia Azure (`az login`), **Azure Developer CLI (`azd`) w wersji 1.37.0 lub nowszej** z rozszerzeniem
   `azure.ai.agents` rozszerzenie **w wersji 1.0.0 lub nowszej** (lekcję uruchomiono z azd 1.40.2 i rozszerzeniem 1.3.1), oraz
   **Python 3.12 lub nowszy**.
5. **Informacja o kosztach.** Korzystanie z agentów głosowych jest rozliczane na podstawie danych wejściowych i wyjściowych modelu czasu rzeczywistego (tokenów audio), rozpoznawania mowy
   na potrzeby transkrypcji oraz wszelkich dodanych funkcji telefonicznych lub awatarów. Krótka rozmowa testowa
   kosztuje kilka centów; pozostawienie otwartej sesji nie. Zobacz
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

Agent **głosowy** to agent Foundry, którego środowisko uruchomieniowe to aktywna sesja **mowy na mowę** zamiast pojedynczego żądania i odpowiedzi. Dźwięk przesyłany jest w obu kierunkach przez jedno otwarte połączenie. Foundry obsługuje
sesję za pośrednictwem
Voice Live **— usługi obsługującej rozpoznawanie mowy,**, zarządzanie turami **czyli ustalanie** (kiedy przestajesz mówić
, model i syntezę mowy.)Tekstowy agent

| | Agent tekstowy (Lekcja 2) | Agent głosowy |
|---|---|---|
| Dane wejściowe i wyjściowe | Tekst, jedno żądanie i jedna odpowiedź | Strumieniowe przesyłanie dźwięku w obu kierunkach (działa też tekst) |
| Połączenie | HTTPS (Responses API) | Jeden WebSocket na rozmowę |
| Kto decyduje o zakończeniu tury | Ty (wysyłasz wiadomość) | Usługa (wykrywa zakończenie tury) |
| Czy użytkownik może przerwać? | Nie | Tak (przerwanie wypowiedzi) |
| Testowanie za pomocą `azd ai agent invoke` | Tak | **Nie.** To nie jest klient głosowy. Użyj środowiska testowego lub klienta Voice Live, takiego jak ten z tej lekcji |
| Tryb interakcji | Można zmienić | **Ustalany podczas tworzenia.** Aby go zmienić, utwórz kolejnego agenta |

Istnieją **dwie architektury** . Usługa wybiera jedną na podstawie wybranego modelu:

| Architektura | Przepływ | Wybierz, gdy |
|---|---|---|
| **Natywna mowa na mowę** (model czasu rzeczywistego) | dźwięk wejściowy, model, dźwięk wyjściowy | Chcesz uzyskać najbardziej naturalną rozmowę z najniższymi opóźnieniami. W tej lekcji używana jest ta opcja |
| **Kaskadowa** | rozpoznawanie mowy, model tekstowy, synteza mowy | Potrzebujesz modelu tekstowego i pełnej kontroli nad transkrypcją lub głosami Azure, a większe opóźnienie jest akceptowalne |

## 2. Zarządzany agent czy opakowanie hostowane?

| Opcja | Co uruchamia logikę | Stan | Kiedy używać |
|---|---|---|---|
| **Zarządzany agent głosowy** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Bez kodu, kontenera **ani własnego wdrożenia modelu** | GA | Wystarczą instrukcje i narzędzia. **Ta lekcja** |
| Zarządzany agent głosowy z własnym modelem (`modelType: self_deployed`) | Foundry, z użyciem utworzonego przez ciebie wdrożenia | GA | Musisz użyć własnego wdrożenia (limity przydziału, zgodność z przepisami, kaskadowy model tekstowy) |
| **Hostowane opakowanie głosowe** (`conversationEngine: { type: hosted_agent }`) | Twój hostowany agent ([Lekcja 4](../lesson-4-agentdeployment/README.md)) generuje tekst odpowiedzi; opakowanie głosowe dodaje mowę | Sprawdź artykuł w Learn: niektóre jego części są oznaczone jako wersja zapoznawcza | Logika wymaga niestandardowego kodu, na przykład frameworka lub dostępu do danych prywatnych |

Obie opcje zarządzane zapewniają takie samo środowisko klienta. Hostowane opakowanie łączy dwie usługi w jeden
`azure.yaml` (hostowany cel i opakowanie głosowe, które wskazuje na niego za pomocą `conversationEngine`). Ta lekcja
nie obejmuje jego wdrożenia; rozpocznij od
[instrukcji w Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Ustawienia kształtujące rozmowę

| Ustawienie | Działanie | W tej lekcji |
|---|---|---|
| **Model** (`model.id`) | Model mowy czasu rzeczywistego. W przypadku `modelType: managed`, **usługa** hostuje go | `gpt-realtime-2.1` |
| **Głos** (`voice`lub `audio.output.voice`) | Brzmienie agenta. Standardowe głosy Azure, takie jak `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Wykrywanie tury** (`audio.input.turnDetection`) | Ustalanie, kiedy rozmówca skończył mówić. Domyślnie włączone. Typy obejmują `server_vad` (wykrywanie na podstawie ciszy), `semantic_vad` oraz typy semantyczne Azure | Domyślnie |
| **Transkrypcja** (`audio.input.transcription`) | Tekst wypowiedzi rozmówcy, używany w dziennikach i do wyświetlania. Nazwa modelu *taka* jak `azure-speech`, a nie wdrożenie | Domyślnie |
| **Powitanie** (`greeting`) | Wypowiedź agenta po rozpoczęciu sesji | Szablon |
| **Instrukcje** | Polecenia głosowe są krótkie: osobowość, otoczenie („podczas rozmowy telefonicznej”), ton, cel i ograniczenia | Zobacz `azure.yaml` |
| **Narzędzia** (`tools`) | Funkcje, które agent może wywoływać. Klient uruchamia `function` narzędzie i zwraca wynik | `get_onboarding_checklist` |
| **Format audio** | Domyślnie 24 kHz, 16-bitowe, mono PCM | Bez zmian |

Otwórz `azure.yaml` w tym folderze. Wszystko powyżej, co skonfigurujesz, mieści się w jednym bloku usługi i nie wymaga kodu.
W dokumentacji Learn znajduje się pełna lista pól zaawansowanych
[Konfigurowanie agenta głosowego](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Wybierz model, mając otwarty harmonogram wycofywania.** Modele czasu rzeczywistego są wycofywane zgodnie z opublikowanym
> harmonogramem. 10 grudnia 2026 r. w Learn podano, że `gpt-realtime` (2025-08-28) zostanie wycofany 2 marca 2027 r. (zastąpi go model
> `gpt-realtime-2.1`), `gpt-realtime-mini` 15 czerwca 2027 r. (zastąpi go model `gpt-realtime-2.1-mini`) oraz
> `gpt-live-1` 10 września 2027 r. (zastąpi go model `gpt-live-1.1`). Dokumentacja `azd` nadal pokazuje
> `gpt-realtime` jako model domyślny, dlatego w tej lekcji ustawiamy go `gpt-realtime-2.1` jawnie. Sprawdź
> [harmonogram wycofywania modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> przed rozpoczęciem pracy. Zasady kursu dotyczące `gpt-5.1` agentów tekstowych nie mają zastosowania do modeli czasu rzeczywistego. To
> odrębne rodziny modeli z własnymi datami.

## 4. Tworzenie i wdrażanie agenta głosowego

`azd ai agent init --kind prompt-voice` tworzy za ciebie manifest. To repozytorium zawiera już
wynik wraz z instrukcjami Dev Buddy, powitaniem i narzędziem, więc możesz pominąć `init` i użyć `azure.yaml` bez zmian.
Aby zobaczyć, co generuje `init` , uruchom to w pustym folderze tymczasowym:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Polecenie zapisuje `kind: prompt-voice`, `modelType: managed`, `model.id` oraz `voice`. Flaga `--voice`
służy wyłącznie do tworzenia **nowych** agentów głosowych: aby później zmienić głos, edytuj `azure.yaml`. Pamiętaj, że `init` w istniejącym
projekcie zapisuje też punkt końcowy projektu w pliku `azure.yaml`. Nie zatwierdzaj tego pliku do repozytorium, jeśli zawiera twój prawdziwy
punkt końcowy.

Aby wdrożyć agenta z tej lekcji, skopiuj `azure.yaml` do pustego folderu, a następnie uruchom `azd ai agent init`
i wybierz swój projekt albo wskaż projekt, który już masz. Poniższe kroki zakładają, że znajdujesz się w
folderze, którego plik `azure.yaml` definiuje `dev-onboarding-voice` usługę i środowisko azd:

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

`azd provision` jest potrzebne tylko wtedy, gdy projekt jeszcze nie istnieje; w przypadku ponownego użycia istniejącego projektu
pomiń ten krok. W danych wyjściowych punktu końcowego znajdź wartość `endpoints.voice` kończącą się na `/endpoint/protocols/voice?api-version=v1`.
To adres WebSocket protokołu głosowego.

## 5. Łączenie z poziomu Pythona bez mikrofonu

`voice_client.py` otwiera połączenie WebSocket Voice Live z agentem za pomocą zestawu SDK Foundry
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

Klient wyświetla powitanie, zadaje pytanie, lokalnie obsługuje wywołania narzędzi i wyświetla transkrypcję,
ilość odebranego dźwięku, czas do pierwszego dźwięku oraz typy otrzymanych zdarzeń. Aby przekazać nagraną
wypowiedź tak, jakby pochodziła z mikrofonu, przekaż plik WAV 24 kHz, 16-bitowy, mono, używając `--wav question.wav`; klient
przesyła go strumieniowo w czasie rzeczywistym, a następnie odczekuje sekundę w ciszy, aby wykrywanie tury zarejestrowało koniec wypowiedzi.

### Przepływ zdarzeń

Nie musisz zapamiętywać protokołu, ale znajomość kolejności pomaga w diagnozowaniu problemów:

| Krok | Zdarzenie (serwer do klienta, o ile nie zaznaczono inaczej) | Znaczenie |
|---|---|---|
| 1 | `session.created`, `session.updated` | Sesja rozpoczęła się z ustawieniami agenta |
| 2 | `response.created`, a następnie `response.output_audio.delta` i `response.output_audio_transcript.*` | Odtwarzane jest powitanie |
| 3 | `conversation.item.create` i `response.create` (klient do serwera) | Wysyłasz turę tekstową. W przypadku dźwięku wysyłasz zamiast tego `input_audio_buffer.append` zamiast niego |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Wykrywanie tury rozpoznało początek i koniec wypowiedzi (tylko dla dźwięku) |
| 5 | `conversation.item.input_audio_transcription.completed` | Tekst wypowiedzianych słów |
| 6 | `response.function_call_arguments.done` | Agent chce wywołać twoje narzędzie. Odpowiadasz elementem `function_call_output` i `response.create` |
| 7 | `response.output_audio.delta` (wiele), `response.output_audio_transcript.done` | Wypowiedź agenta, przesyłana w małych fragmentach do odtwarzania w miarę ich nadejścia |
| 8 | `response.done` | Tura się zakończyła. `status` to `completed`, albo podaje przyczynę braku |

Całość to tekst JSON przesyłany przez jedno połączenie WebSocket; dźwięk jest w nim zakodowany jako base64 `delta`. W przeglądarce używa się
tych samych zdarzeń, dlatego SDK udostępnia je jako typowane obiekty.

## 6. Opcjonalnie: użyj mikrofonu

`voice_mic.py` przesyła dźwięk z mikrofonu do agenta i odtwarza odpowiedź, umożliwiając przerwanie (gdy zaczniesz mówić,
dźwięk oczekujący w kolejce zostaje odrzucony). Użyj zestawu słuchawkowego, aby agent nie słyszał samego siebie.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Ten krok jest **opcjonalny i nie został zweryfikowany** w tym kursie: komputer testowy nie miał sprzętu audio. Jeśli
> coś działa nieprawidłowo, przetestuj tego samego agenta w środowisku testowym portalu Foundry (**Tworzenie > agentów >** Twój agent **> Otwórz
> w środowisku testowym**) aby ustalić, czy problem dotyczy klienta, czy agenta.

## 7. Opóźnienia, koszty, regiony i bezpieczeństwo

- **Opóźnienia.** Naturalna rozmowa wymaga, aby pierwszy dźwięk pojawił się znacznie wcześniej niż po sekundzie. Klient wyświetla
  *czas do pierwszego dźwięku*. Wywołania narzędzi wydłużają ten czas, dlatego dbaj o ich szybkość i używaj odpowiedzi tymczasowej (krótkiego
  „chwileczkę”) w przypadku wolniejszych operacji. Architektura kaskadowa dodaje jeden etap pośredni na każdym etapie.
- **Koszty.** Opłaty są naliczane za tokeny audio i usługi mowy, więc nawet długa, cicha sesja nadal
  generuje koszty. Zamykaj niepotrzebne już sesje. Zdarzenie `response.done` może zawierać szacunkowy koszt, który
  klient wyświetla. Traktuj go jako szacunek, a nie rachunek.
- **Regiony i modele.** Dostępność zależy od regionu projektu, modelu, głosu i subskrypcji.
  Sprawdź na portalu stronę **Modele** a nie tylko tę lekcję.
- **Bezpieczeństwo.** Nigdy nie umieszczaj kluczy ani tokenów na stronie internetowej ani w aplikacji mobilnej. Klient Python loguje się przy użyciu
  Twojej tożsamości Microsoft Entra ID. Aplikacja przeglądarkowa powinna pobierać krótkotrwałe poświadczenie z **własnego
  zaplecza**, przechowującego tożsamość i przypisaną rolę Foundry User. Nie rejestruj całego dźwięku ani transkrypcji:
  głos może pozwolić zidentyfikować osobę, dlatego `.gitignore` wyklucza `*.wav`.
- **Zabezpieczenia.** Napisz w instrukcjach, że agent nie może prosić o hasła ani tokeny, tak jak w instrukcjach tej
  lekcji, i dodaj zasady bezpieczeństwa treści, tak jak w [Lekcji 5](../lesson-5-hosted-agents-production/README.md).

## 8. Czyszczenie zasobów

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Uruchom `--force` ponieważ agent z aktywnymi lub niedawnymi sesjami nie zostanie w przeciwnym razie usunięty. Usuń pliki lokalne. Jeśli
`reply.wav` utworzyłeś `azd` dla siebie dedykowany projekt, `azd down` usuwa całą **grupę
zasobów**: nigdy nie uruchamiaj tego polecenia w projekcie, który współdzielisz.

## Rozwiązywanie problemów

| Objaw | Przyczyna | Rozwiązanie |
|---|---|---|
| `azd ai agent invoke` informuje, że nie może rozpocząć rozmowy głosowej | Agenci głosowi nie są agentami tekstowymi | Użyj `voice_client.py` lub środowiska testowego |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Brak zmiennej | Ustaw ją na punkt końcowy projektu (przy użyciu `/api/projects/<project>`) |
| `Could not get an access token` | Nie zalogowano się | Uruchom `az login` |
| `403` lub wystąpił błąd uprawnień przy nawiązywaniu połączenia | Brak roli | Poproś o przypisanie roli **Foundry User** w projekcie |
| Model lub głos jest odrzucany podczas wdrażania | Niedostępny w Twoim regionie | Wybierz inny model lub głos na portalu, na stronie **Modele** albo wybierz inny region |
| `needs 24 kHz, 16-bit, mono PCM` | Nieprawidłowy format WAV | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agent kończy działanie bez dźwięku | Usunięto modalność wyjściową audio | Pozostaw `outputModalities` jako domyślną albo uwzględnij `audio` |
| Brak transkrypcji wypowiedzi | Transkrypcja wyłączona | Ustaw `audio.input.transcription.model` na `azure-speech` |
| Agent wciąż odpowiada sam sobie | Głośniki przekazują dźwięk do mikrofonu | Użyj zestawu słuchawkowego |
| `Timed out waiting for the agent` | Wolne narzędzie lub ograniczona wydajność | Zwiększ `--timeout`, sprawdź narzędzie |

## Co zostało zweryfikowane

Przetestowano na żywo, używając `azure-ai-projects` 2.11.0 i zarządzanego modelu `gpt-realtime-2.1` (nie było potrzebne wdrożenie modelu
własnego):

- **`azd ai agent init`** z `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  wygenerował wymagany tu format manifestu (`modelType: managed`, `model.id`, na najwyższym poziomie `voice`). Zapisuje
  rzeczywisty punkt końcowy projektu w wygenerowanym pliku `azure.yaml`, więc nie zatwierdzaj tego pliku w repozytorium.
- **`azd deploy`** zaakceptował manifest i osiągnął etap „Deploying voice agent”, ale na komputerze testowym
  trzykrotnie zakończył się niepowodzeniem z powodu `AzureDeveloperCLICredential: exit status 1`: powolne żądanie `az` tokenu przekroczyło
  krótki limit czasu logowania azd. Zamiast tego utworzyliśmy tę samą wersję agenta za pomocą SDK języka Python,
  (`agents.create_version` używając tego samego modelu, instrukcji, powitania i narzędzia). Jeśli wystąpi ten błąd,
  rozgrzej usługę za pomocą `az account get-access-token`, a następnie ponów próbę. W tym kursie nie potwierdzono pomyślnego wdrożenia za pomocą azd.
- **`--text "What should I do on day two?"`**: powitanie zostało odtworzone jako dźwięk (po około 9 s), agent wywołał
  `get_onboarding_checklist` z `{"day": 2}`, odczytał trzy pozycje i przesłał strumieniowo około 14 s dźwięku
  wraz z transkrypcją. Czas do pierwszego dźwięku wyniósł 0,78 s, łącznie z wywołaniem narzędzia. Około 120 zdarzeń, głównie
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` oraz `response.output_item.added`. Usługa podała wartość około
  0,013 USD za tę turę (— to szacunek).
- **`--wav`** z plikiem mono 24 kHz przesyłanym strumieniowo w czasie rzeczywistym: agent odpowiedział i wywołał narzędzie
  (pierwszy dźwięk pojawił się po 1,5 s), ale klient wyświetlił `Heard: (nothing)`, więc transkrypcja wypowiedzi użytkownika nie została zwrócona podczas
  tego przebiegu. Transkrypcję własnej wypowiedzi traktuj jako niepotwierdzoną.
- Czyszczenie: agent został usunięty z użyciem opcji force, a późniejsze wyświetlenie listy potwierdziło, że nic nie pozostało.

## Źródła

- [Szybki start: tworzenie agenta promptowego obsługującego głos](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfigurowanie agenta głosowego](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenci w Microsoft Foundry (agenci głosowi, funkcje ogólnodostępne i w wersji zapoznawczej)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Wdrażanie hostowanego agenta głosowego](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Cennik agentów głosowych](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Obsługiwane regiony i limity](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Harmonogram wycofywania modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Następne kroki

- Wróć do [Lekcji 2: tworzenie agentów](../lesson-2-agent-development/README.md).
- Dalej: [Lekcja 12: monitorowanie agentów w środowisku produkcyjnym](../lesson-12-production-monitoring/README.md). Wykresy dotyczące głosu
  takie jak opóźnienie nawiązywania połączenia, wymagają usługi Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->