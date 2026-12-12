# Lekce 11: Dejte svému agentovi hlas pomocí hlasových agentů Foundry

> **Stav (ověřeno podle Microsoft Learn dne 10. prosince 2026).** Microsoft Foundry **hlasoví agenti jsou
> obecně dostupní (GA)**. Několik souvisejících částí je stále ve verzi **Preview**: hlasoví agenti GPT-Live
> (`sub_protocol: live`), model `microsoft-realtime-flash-1` , vazby SIP, telefonní kampaně,
> doručování po hovoru, vložení dílčích agentů a WebRTC. Tato lekce používá pouze cestu GA a označuje každou
> součást Preview. *Preview* znamená, že neplatí smlouva o úrovni služeb, funkce se mohou měnit a Microsoft je
> nedoporučuje pro produkční prostředí.

> **Co je ověřeno.** Živý běh 10. prosince 2026 oproti dočasnému projektu Foundry:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), vytvoření spravovaného
> hlasového agenta a `voice_client.py` s `--text` a `--wav` (pozdrav, volání nástroje, přepis a zvuk
> zpět). **Nebyl spuštěn:** `azd deploy` až do dokončení (viz poslední část), klient s mikrofonem, cesta přes hostovaný wrapper a playground. Offline testy běží v CI bez účtu Azure.
> V

Lekci 2 [jste vytvářeli textové agenty. Mnoho skutečných uživatelů nechce](../lesson-2-agent-development/README.md) psát: chtějí mluvit bez použití rukou a slyšet odpověď za méně než sekundu. Hlasový
agent **dělá přesně to. V této lekci ho vytvoříte jediným**
příkazem, nasadíte a povedete s ním `azd` konverzaci z Pythonu
bez mikrofonu **Co se naučíte**.

## Jak se hlasový agent liší od textových agentů, které jste vytvořili dříve.

- Dva způsoby, jak ho spustit:
- spravovanou variantu **kde Foundry hostuje vše,** (nebo) hostovaný wrapper, **který generuje odpovědi** (váš kód
  .).
- Co dělají nastavení modelu v reálném čase, hlasu, detekce konce tahu a přepisu.
- Jak se klient připojuje přes WebSocket a v jakém pořadí se zobrazují události konverzace.
- Jak testovat zadáním textu nebo souborem se zvukovým záznamem a (případně) pomocí mikrofonu.
- Základy latence, nákladů, oblastí a zabezpečení.

## Požadavky

1. [Lekce 2](../lesson-2-agent-development/README.md) (znáte pojem agent, instrukce a nástroj).
2. Projekt Microsoft Foundry v oblasti, kde jsou dostupní hlasoví agenti (viz
   [podporované oblasti](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   a stránku **Modely** vašeho projektu).
3. Role **Uživatel Foundry** v projektu (umožňuje vytvářet agenty a volat je).
4. Přihlášení k Azure CLI (`az login`), **Azure Developer CLI (`azd`) verze 1.37.0 nebo novější** s rozšířením
   `azure.ai.agents` verze **1.0.0 nebo novější** (lekce byla spuštěna s azd 1.40.2 a rozšířením 1.3.1)a
   **Python 3.12 nebo novější**.
5. **Poznámka k nákladům.** Hlasoví agenti účtují vstupní a výstupní tokeny modelu v reálném čase, (zvukové tokeny), rozpoznávání řeči
   pro přepis a všechny přidané funkce telefonu nebo avatara. Krátká testovací konverzace
   stojí pár centů; ponechání relace otevřené nic nestojí. Viz
   [Ceny agentů využívajících hlas](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Nastavte Python ze složky lekce:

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

## 1. Hlasový agent, nebo textový agent?

Hlasový **agent** je agent Foundry, jehož běhové prostředí používá živou **řeč-řeč** relaci namísto
požadavku a odpovědi. Zvuk proudí oběma směry přes jedno otevřené připojení. Foundry provozuje
relaci prostřednictvím **Voice Live,**, služby, která zajišťuje rozpoznávání řeči, **střídání tahů** (zjišťování,
kdy jste přestali mluvit), model a syntézu řeči.

| | Textový agent (Lekce 2) | Hlasový agent |
|---|---|---|
| Vstup a výstup | Text, jeden požadavek a jedna odpověď | Obousměrné streamování zvuku (funguje také text) |
| Připojení | HTTPS (Responses API) | Jeden WebSocket pro každou konverzaci |
| Kdo rozhoduje, kdy tah končí | Vy (odesíláte zprávu) | Služba (detekce konce tahu) |
| Může uživatel přerušit? | Ne | Ano (vstup do hovoru) |
| Testování pomocí `azd ai agent invoke` | Ano | **Ne.** Nejde o hlasového klienta. Použijte playground nebo klienta Voice Live, například toho z této lekce |
| Režim interakce | Lze změnit | **Pevně nastaveno při vytvoření.** Chcete-li jej změnit, vytvořte dalšího agenta |

Existují dvě **architektury. Služba jednu vybere podle zvoleného modelu:** Architektura

| Tok | Zvolte, když | Nativní řeč-řeč |
|---|---|---|
| **model v reálném čase** (zvukový vstup, model, zvukový výstup) | Chcete co nejpřirozenější konverzaci s nejnižší latencí. Tato lekce používá tuto možnost | Kaskádová |
| **rozpoznávání řeči, textový model, syntéza řeči** | Potřebujete textový model, plnou kontrolu nad přepisem nebo hlasovými službami Azure a nevadí vám vyšší latence | 2. Spravované řešení, nebo hostovaný wrapper? |

## Možnost

| Kde běží vaše logika | Stav | Použijte, když | Spravovaný hlasový agent |
|---|---|---|---|
| **Foundry. Bez kódu a kontejneru,** (`kind: prompt-voice`, `modelType: managed`) | bez vlastního nasazení modelu **GA** | Stačí instrukce a nástroje. | Tato lekce **Spravovaný hlasový agent s vlastním modelem** |
| Foundry s nasazením, které jste vytvořili (`modelType: self_deployed`) | GA | Musíte použít vlastní nasazení | kvóta, dodržování předpisů, kaskádový textový model (Hostovaný hlasový wrapper) |
| **Váš hostovaný agent** (`conversationEngine: { type: hosted_agent }`) | Lekce 4 ([vytváří text odpovědi; hlasový wrapper přidává řeč](../lesson-4-agentdeployment/README.md)) V článku Learn zkontrolujte, které části jsou označené jako Preview | Vaše logika potřebuje vlastní kód, například framework nebo přístup k soukromým datům | Obě spravované možnosti poskytují stejný klientský zážitek. Hostovaný wrapper přidává dvě služby do jednoho |

hostovaný cíl a hlasový wrapper, který na něj ukazuje pomocí
`azure.yaml` (. Tato lekce `conversationEngine`)jej nenasazuje; začněte podle
postupu v Learn
[3. Nastavení, která ovlivňují konverzaci](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## Nastavení

| Co dělá | V této lekci | Model |
|---|---|---|
| **Model řeči v reálném čase. S** (`model.id`) | , služba `modelType: managed`jej **hostuje** Hlas | `gpt-realtime-2.1` |
| **, případně** (`voice`Jak agent zní. Standardní hlasy Azure, například `audio.output.voice`) | Detekce konce tahu `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Kdy volající domluvil. Ve výchozím nastavení zapnuto. Typy zahrnují** (`audio.input.turnDetection`) | detekci založenou na tichu `server_vad` (a sémantické typy Azure), `semantic_vad` Výchozí | Přepis |
| **Text toho, co volající řekl, pro protokoly a zobrazení. Název modelu** (`audio.input.transcription`) | například *jako* , nikoli nasazení `azure-speech`Výchozí | Pozdrav |
| **Co agent řekne při zahájení relace** (`greeting`) | Šablona | Instrukce |
| **Hlasové pokyny jsou stručné: osobnost, prostředí** | „při hovoru“ (, tón, cíl, ochranná pravidla)Viz | Nástroje `azure.yaml` |
| **Funkce, které může agent volat. Váš klient spustí** (`tools`) | nástroj a vrátí výsledek `function` Zvukový formát | `get_onboarding_checklist` |
| **Ve výchozím nastavení 24 kHz, 16bitové monofonní PCM** | Stejné | Otevřete |

v této složce. Vše výše uvedené, co jste nastavili, tvoří jeden blok služby, bez kódu. `azure.yaml` Learn uvádí úplný seznam pokročilých polí
Konfigurace hlasového agenta
[Při výběru modelu mějte otevřený plán vyřazování](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Modely v reálném čase se vyřazují podle zveřejněného.** plánu. Dne 10. prosince 2026 Learn uváděl, že
> bude vyřazen 2. března 2027 `gpt-realtime` (2025-08-28) náhrada (15. června 2027
> `gpt-realtime-2.1`), `gpt-realtime-mini` náhrada (a `gpt-realtime-2.1-mini`) 10. září 2027
> `gpt-live-1` náhrada (. Nápověda `gpt-live-1.1`)stále uvádí jako výchozí, proto tato lekce nastavuje `azd` výslovně. Před vytvořením zkontrolujte
> `gpt-realtime` plán vyřazování modelů `gpt-realtime-2.1` Tato zásada kurzu pro
> [textové agenty se na modely v reálném čase nevztahuje. Jde o](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> samostatné rodiny modelů s vlastními daty. `gpt-5.1` 4. Vytvoření a nasazení hlasového agenta
> vám vytvoří manifest. Toto úložiště už obsahuje

## výsledek s pokyny, pozdravem a nástrojem Dev Buddyho, takže můžete přeskočit

`azd ai agent init --kind prompt-voice` a použít
tak, jak je. `init` Chcete-li zjistit, co `azure.yaml` generuje, spusťte jej v prázdné pracovní složce:
Příkaz zapíše `init` a

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

. Příznak `kind: prompt-voice`, `modelType: managed`, `model.id` je určen pouze pro `voice`nové hlasové agenty: chcete-li hlas změnit později, upravte `--voice`
. Všimněte si, že spuštění **proti** existujícímu projektu také zapíše koncový bod projektu do `azure.yaml`. Tento soubor se skutečným `init` koncovým bodem
nepotvrzujte do úložiště. `azure.yaml`Chcete-li nasadit agenta z této lekce, zkopírujte
do prázdné složky a spusťte

a vyberte svůj projekt, nebo zadejte projekt, který už máte. Následující kroky předpokládají, že jste ve `azure.yaml` složce, jejíž `azd ai agent init`
definuje
službu a prostředí azd: `azure.yaml` je potřeba pouze v případě, že projekt ještě neexistuje; při opětovném použití existujícího projektu `dev-onboarding-voice` tento krok přeskočte. Ve výstupu koncového bodu hledejte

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

`azd provision` končící na
. To je adresa WebSocket protokolu hlasu. `endpoints.voice` 5. Připojení z Pythonu bez mikrofonu `/endpoint/protocols/voice?api-version=v1`.
otevře připojení Voice Live WebSocket k vašemu agentovi pomocí sady SDK Foundry

## a vlastního přihlášení

`voice_client.py` . Potřebuje pouze koncový bod projektu a název agenta:
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) Klient vypíše pozdrav, provede váš požadavek, místně obslouží každé volání nástroje a vypíše přepis,
(`DefaultAzureCredential`)množství přijatého zvuku, čas do prvního zvuku a typy přijatých událostí. Chcete-li, aby rozpoznal nahranou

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

otázku jako z mikrofonu, předejte soubor WAV s parametry 24 kHz, 16 bitů, mono pomocí
; klient
jej streamuje rychlostí odpovídající reálnému času a poté přidá sekundu ticha, aby detekce konce tahu zaznamenala, že jste domluvili. `--wav question.wav`Průběh událostí
Protokol si nemusíte pamatovat, ale znalost pořadí vám pomůže při ladění:

### Krok

Událost

| server ke klientovi, pokud není uvedeno jinak | Význam (1) | Nastavení agenta otevřelo relaci |
|---|---|---|
| 1 | `session.created`, `session.updated` | , poté |
| 2 | `response.created`a `response.output_audio.delta` Přehraje se pozdrav `response.output_audio_transcript.*` | a |
| 3 | `conversation.item.create` klient ke serveru `response.create` (Odešlete textový tah. Se zvukem místo toho odešlete) | Zvuk `input_audio_buffer.append` Detekce konce tahu zaznamenala začátek a konec vaší řeči |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | pouze zvuk (Text toho, co jste řekli) |
| 5 | `conversation.item.input_audio_transcription.completed` | Agent chce použít váš nástroj. Odpovíte |
| 6 | `response.function_call_arguments.done` | položkou a `function_call_output` mnoha `response.create` |
| 7 | `response.output_audio.delta` (Mluvená odpověď v malých částech, které přehráváte, jakmile dorazí), `response.output_audio_transcript.done` | Tah skončil. |
| 8 | `response.done` | uvádí `status` , nebo vysvětluje proč ne `completed`. |

Veškerý obsah tvoří text JSON na jednom WebSocketu; zvuk je zakódován jako base64 uvnitř `delta`.
stejných událostí, proto je SDK zpřístupňuje jako typované objekty.

## 6. Volitelné: použijte mikrofon

`voice_mic.py` streamuje zvuk z mikrofonu agentovi a přehrává odpověď, přičemž umožňuje přerušení (když promluvíte,
zvuk ve frontě se zahodí). Použijte náhlavní soupravu, aby agent neslyšel sám sebe.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Tento krok je **volitelný a v tomto kurzu nebyl ověřen** : testovací počítač neměl zvukový hardware. Pokud
> se něco chová nesprávně, otestujte stejného agenta v testovacím prostředí portálu Foundry (**Sestavení > agentů >** svého agenta **> Otevřete
> v testovacím prostředí**) a oddělte tak problém klienta od problému agenta.

## 7. Latence, náklady, oblasti a zabezpečení

- **Latence.** Přirozená konverzace vyžaduje, aby se první zvuk přehrál za výrazně méně než sekundu. Klient vypisuje
  *dobu do prvního zvuku*. Volání nástrojů tuto dobu prodlužují, proto je udržujte rychlé a použijte průběžnou odpověď (krátké
  „chvilku strpení“) u pomalých volání. Kaskádová architektura přidává jeden krok za každou fázi.
- **Náklady.** Poplatky se odvíjejí od zvukových tokenů a hlasových služeb, takže i dlouhá relace bez zvuku něco
  stojí. Ukončete relace, které už nepotřebujete. Událost `response.done` může obsahovat odhad nákladů, který
  klient vypisuje. Považujte jej za odhad, nikoli za fakturu.
- **Oblasti a modely.** Dostupnost závisí na oblasti projektu, modelu, hlasu a předplatném.
  Podívejte se na stránku **Modely** na portálu, nejen na tuto lekci.
- **Zabezpečení.** Nikdy nevkládejte klíče ani tokeny do webové stránky nebo mobilní aplikace. Klient Python se přihlašuje pomocí
  vaší identity Microsoft Entra ID. Webová aplikace by měla získávat krátkodobé přihlašovací údaje z **vlastního
  back-endu**, který uchovává identitu a roli Foundry User. Nezaznamenávejte úplný zvuk ani přepisy:
  hlas může identifikovat osobu, proto `.gitignore` vylučuje `*.wav`.
- **Bezpečnostní opatření.** Uveďte v pokynech, že agent nesmí žádat o hesla ani tokeny, stejně jako to dělají pokyny v
  této lekci, a přidejte zásady bezpečnosti obsahu stejně jako v [Lekci 5](../lesson-5-hosted-agents-production/README.md).

## 8. Úklid

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Přidejte `--force` protože jinak se agent s aktivními nebo nedávnými relacemi neodstraní. Odstraňte místní
`reply.wav` soubory. Pokud `azd` jste pro sebe vytvořili vyhrazený projekt, `azd down` odstraní celou **skupinu prostředků
;**: nikdy to nespouštějte pro projekt, který sdílíte.

## Řešení problémů

| Příznak | Příčina | Řešení |
|---|---|---|
| `azd ai agent invoke` hlásí, že nelze zahájit hlasovou konverzaci | Hlasoví agenti nejsou textoví agenti | Použijte `voice_client.py` nebo testovací prostředí |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Chybí proměnná | Nastavte ji na koncový bod projektu (pomocí `/api/projects/<project>`) |
| `Could not get an access token` | Nejste přihlášeni | Spusťte `az login` |
| `403` nebo při připojení dojde k chybě oprávnění | Chybí role | Požádejte o roli **Foundry User** v projektu |
| Model nebo hlas je při nasazení odmítnut | Ve vaší oblasti není k dispozici | Na portálu vyberte jiný model nebo hlas na stránce **Modely** nebo jinou oblast |
| `needs 24 kHz, 16-bit, mono PCM` | Nesprávný formát WAV | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agent skončí bez zvuku | Odebrán režim výstupu zvuku | Ponechte `outputModalities` jako výchozí nebo zahrňte `audio` |
| Žádný přepis toho, co jste řekli | Přepis je vypnutý | Nastavte `audio.input.transcription.model` na `azure-speech` |
| Agent stále odpovídá sám sobě | Zvuk z reproduktorů se dostává do mikrofonu | Použijte náhlavní soupravu |
| `Timed out waiting for the agent` | Pomalý nástroj nebo nedostatečná kapacita | Zvyšte `--timeout`, zkontrolujte nástroj |

## Co bylo ověřeno

Ověřeno v živém prostředí pomocí `azure-ai-projects` verze 2.11.0 a spravovaného modelu `gpt-realtime-2.1` (bez nasazení modelu
vlastního modelu):

- **`azd ai agent init`** pomocí `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  vytvořil tvar manifestu použitý zde (`modelType: managed`, `model.id`, nejvyšší úrovně `voice`). Zapíše
  skutečný koncový bod vašeho projektu do vygenerovaného souboru `azure.yaml`, proto tento soubor nezařazujte do správy verzí.
- **`azd deploy`** manifest přijalo a přešlo do stavu „Nasazování hlasového agenta“, ale na testovacím počítači
  třikrát selhalo s chybou `AzureDeveloperCLICredential: exit status 1`: pomalý `az` požadavek na token překročil
  krátký časový limit přihlášení nástroje azd. Stejnou verzi agenta jsme místo toho vytvořili pomocí SDK Python
  (`agents.create_version` se stejným modelem, pokyny, pozdravem a nástrojem). Pokud se vám zobrazí tato chyba,
  nejprve se zahřejte pomocí `az account get-access-token`, a pak to zkuste znovu. V tomto kurzu se nepodařilo potvrdit úspěšné nasazení pomocí azd.
- **`--text "What should I do on day two?"`**: pozdrav byl přehrán jako zvuk (přibližně po 9 s), agent zavolal
  `get_onboarding_checklist` pomocí `{"day": 2}`, přečetl tři položky zpět a streamoval přibližně 14 s zvuku
  s přepisem. Doba do prvního zvuku byla 0,78 s včetně volání nástroje. Přibližně 120 událostí, převážně
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` a `response.output_item.added`. Služba vykázala přibližně
  0,013 USD za tah ((odhad)).
- **`--wav`** se souborem mono 24 kHz streamovaným v reálném čase: agent odpověděl a zavolal nástroj
  (první zvuk se přehrál po 1,5 s), ale klient vypsal `Heard: (nothing)`, takže se nevrátil žádný přepis vstupu
  v tomto běhu. Přepis vlastní řeči považujte za nepotvrzený.
- Úklid: agent byl odstraněn pomocí parametru force a následný výpis potvrdil, že nezůstal žádný.

## Zdroje

- [Rychlý start: Vytvoření agenta s hlasovým promptem](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfigurace hlasového agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenti v Microsoft Foundry (hlasoví agenti, všeobecná dostupnost a funkce ve verzi Preview)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Nasazení hostovaného hlasového agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Ceny hlasových agentů](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Podporované oblasti a limity](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Plán vyřazování modelů](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Další kroky

- Zpět na [Lekci 2: sestavení agentů](../lesson-2-agent-development/README.md).
- Dále: [Lekce 12: monitorování agentů v produkčním prostředí](../lesson-12-production-monitoring/README.md). Hlasové
  grafy, například latence připojení, vyžadují Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->