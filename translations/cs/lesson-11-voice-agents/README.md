# Lekce 11: Dejte svému agentovi hlas pomocí hlasových agentů Foundry

> **Stav (ověřeno podle Microsoft Learn dne 10. prosince 2026).** Hlasoví agenti Microsoft Foundry **jsou
> obecně dostupní (GA)**. Některé související funkce jsou stále ve verzi **Preview**: hlasoví agenti GPT-Live
> (`sub_protocol: live`), `microsoft-realtime-flash-1` model, vazby SIP, telefonní kampaně,
> doručení po hovoru, vložené podagenty a WebRTC. Tato lekce používá pouze obecně dostupnou variantu a označuje všechny funkce ve verzi
> Preview. *Preview* znamená, že se na funkci nevztahuje smlouva o úrovni služeb, její vlastnosti se mohou změnit a Microsoft ji
> nedoporučuje používat v produkčním prostředí.

> **Co je ověřeno.** Živě otestováno 10. prosince 2026 na jednorázovém projektu Foundry:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), vytvoření spravovaného
> hlasového agenta `voice_client.py` s `--text` pozdravem, voláním nástroje, přepisem a zvukem `--wav` (a
> zpět). **Nebyl dokončen:** `azd deploy` úspěšně (viz poslední část), klient s mikrofonem, cesta přes hostovaný wrapper a testovací prostředí. Offline testy běží v CI bez účtu Azure.
> a

V [lekci 2](../lesson-2-agent-development/README.md) jste vytvořili textové agenty. Mnoho skutečných uživatelů nechce
psát: chtějí mluvit bez použití rukou a slyšet odpověď za méně než sekundu. Hlasový **agent**
dělá přesně to. V této lekci ho vytvoříte jediným `azd` příkazem, nasadíte ho a povedete s ním
konverzaci v Pythonu **bez mikrofonu**.

## Co se naučíte

- Jak se hlasový agent liší od textových agentů, které jste vytvořili dříve.
- Dva způsoby, jak ho spustit: **spravovaný** (Foundry hostuje vše) nebo **hostovaný wrapper** (váš kód
  generuje odpovědi).
- Co dělají nastavení modelu v reálném čase, hlasu, detekce konce tahu a přepisu.
- Jak se klient připojuje přes WebSocket a v jakém pořadí se zobrazují události v konverzaci.
- Jak testovat pomocí zadaného textu nebo nahraného zvukového souboru a (případně) pomocí mikrofonu.
- Základy latence, nákladů, oblastí a zabezpečení.

## Požadavky

1. [Lekce 2](../lesson-2-agent-development/README.md) (znáte pojmy agent, instrukce a nástroj).
2. Projekt Microsoft Foundry v oblasti, kde jsou dostupní hlasoví agenti (viz
   [podporované oblasti](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   a stránku **Modely** vašeho projektu).
3. Role **Uživatel Foundry** v projektu (umožňuje vytvářet agenty a volat je).
4. Přihlášení v Azure CLI (`az login`), **Azure Developer CLI (`azd`) verze 1.37.0 nebo novější** s rozšířením
   `azure.ai.agents` rozšíření **verze 1.0.0 nebo novější** (lekce byla spuštěna s azd 1.40.2 a rozšířením 1.3.1)a
   **Python 3.12 nebo novější**.
5. **Poznámka k nákladům.** Hlasoví agenti účtují vstupní a výstupní tokeny modelu v reálném čase (zvuku), rozpoznávání
   řeči pro přepis a případné telefonní nebo avatarové funkce, které přidáte. Krátká testovací konverzace
   stojí několik centů; otevřená relace nikoli. Viz
   [Ceny hlasových agentů](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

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

Hlasový **agent** je agent Foundry, jehož běhové prostředí využívá živou **hlasovou konverzaci** namísto jednoho
požadavku a odpovědi. Zvuk proudí oběma směry přes jedno otevřené připojení. Foundry relaci zpracovává prostřednictvím
služby **Voice Live,**, která zajišťuje rozpoznávání řeči, **střídání mluvčích** (tedy rozpoznání,
kdy jste přestali mluvit), model a syntézu řeči.

| | Textový agent (Lekce 2) | Hlasový agent |
|---|---|---|
| Vstup a výstup | Text, jeden požadavek a jedna odpověď | Obousměrné streamování zvuku (funguje také text) |
| Připojení | HTTPS (Responses API) | Jeden WebSocket pro každou konverzaci |
| Kdo rozhoduje o ukončení tahu | Vy (odesíláte zprávu) | Služba (detekce konce tahu) |
| Může uživatel přerušit? | Ne | Ano (přerušení hovoru) |
| Testování pomocí `azd ai agent invoke` | Ano | **Ne.** Nejde o hlasového klienta. Použijte testovací prostředí nebo klienta Voice Live, například toho z této lekce |
| Režim interakce | Lze změnit | **Pevně daný při vytvoření.** Chcete-li jej změnit, vytvořte jiného agenta |

Existují dvě **architektury** . Služba jednu vybere podle zvoleného modelu:

| Architektura | Průběh | Kdy ji zvolit |
|---|---|---|
| **Nativní převod řeči na řeč** (model v reálném čase) | zvukový vstup, model, zvukový výstup | Chcete co nejpřirozenější konverzaci s co nejnižší latencí. Používá ji tato lekce |
| **Kaskádová** | rozpoznávání řeči, textový model, syntéza řeči | Potřebujete textový model a plnou kontrolu nad přepisem nebo hlasy Azure a nevadí vám vyšší latence |

## 2. Spravovaný agent, nebo hostovaný wrapper?

| Možnost | Kde běží vaše logika | Stav | Kdy ji použít |
|---|---|---|---|
| **Spravovaný hlasový agent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Bez kódu, kontejneru **i vlastního nasazení modelu** | GA | Stačí instrukce a nástroje. **Tato lekce** |
| Spravovaný hlasový agent s vlastním modelem (`modelType: self_deployed`) | Foundry, nad nasazením, které jste vytvořili | GA | Musíte použít vlastní nasazení (kvůli kvótě, dodržování předpisů nebo kaskádovému textovému modelu) |
| **Hostovaný hlasový wrapper** (`conversationEngine: { type: hosted_agent }`) | Váš hostovaný agent ([Lekce 4](../lesson-4-agentdeployment/README.md)) generuje text odpovědi; hlasový wrapper přidá řeč | Zkontrolujte článek Learn: některé jeho části jsou označené jako Preview | Vaše logika potřebuje vlastní kód, například framework nebo přístup k soukromým datům |

Obě spravované možnosti nabízejí stejné prostředí pro klienta. Hostovaný wrapper přidává dvě služby do jednoho
`azure.yaml` (hostovaný cíl a hlasový wrapper, který na něj ukazuje pomocí `conversationEngine`). Tato lekce
jej nenasazuje; začněte podle
[návodu Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Nastavení, která utvářejí konverzaci

| Nastavení | Co dělá | V této lekci |
|---|---|---|
| **Model** (`model.id`) | Model řeči v reálném čase. Při použití `modelType: managed`, jej **služba** hostuje | `gpt-realtime-2.1` |
| **Hlas** (`voice`nebo `audio.output.voice`) | Určuje, jak agent zní. Standardní hlasy Azure, například `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Detekce konce tahu** (`audio.input.turnDetection`) | Určuje, kdy volající domluvil. Ve výchozím nastavení zapnuto. Mezi typy patří `server_vad` (detekce podle ticha), `semantic_vad` a sémantické typy Azure | Výchozí |
| **Přepis** (`audio.input.transcription`) | Text toho, co volající řekl, pro protokoly a zobrazení. Název modelu *modelu* například `azure-speech`, nikoli nasazení | Výchozí |
| **Pozdrav** (`greeting`) | Co agent řekne při zahájení relace | Šablona |
| **Pokyny** | Pokyny pro hlasového agenta jsou stručné: osobnost, prostředí („v hovoru“), tón, cíl a ochranná pravidla | Viz `azure.yaml` |
| **Nástroje** (`tools`) | Funkce, které může agent volat. Váš klient spustí `function` nástroj a vrátí výsledek | `get_onboarding_checklist` |
| **Formát zvuku** | Ve výchozím nastavení 24 kHz, 16bitové mono PCM | Stejné |

Otevřete `azure.yaml` v této složce. Vše výše nastavené tvoří jediný blok služby, bez nutnosti psát kód.
Learn uvádí úplný seznam pokročilých polí
[Konfigurace hlasového agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Model vybírejte s otevřeným plánem ukončení podpory.** Ukončení podpory modelů v reálném čase se řídí zveřejněným
> plánem. Dne 10. prosince 2026 Learn uváděl, že `gpt-realtime` (2025-08-28) bude ukončen 2. března 2027 (náhradní model
> `gpt-realtime-2.1`), `gpt-realtime-mini` 15. června 2027 (náhradní model `gpt-realtime-2.1-mini`) a
> `gpt-live-1` 10. září 2027 (náhradní model `gpt-live-1.1`). Nápověda `azd` stále uvádí jako výchozí
> `gpt-realtime` , proto tato lekce nastavuje `gpt-realtime-2.1` explicitně. Před sestavením si ověřte
> [plán ukončení podpory modelů](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> . Zásada kurzu `gpt-5.1` pro textové agenty se na modely v reálném čase nevztahuje. Jde o
> samostatné rodiny modelů s vlastními termíny.

## 4. Vytvoření a nasazení hlasového agenta

`azd ai agent init --kind prompt-voice` vytvoří manifest za vás. Toto úložiště již obsahuje
výsledek s pokyny, pozdravem a nástrojem Dev Buddyho, takže můžete přeskočit `init` a použít `azure.yaml` tak, jak je.
Chcete-li zjistit, co příkaz `init` generuje, spusťte ho v prázdné pracovní složce:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Příkaz zapíše `kind: prompt-voice`, `modelType: managed`, `model.id` a `voice`. Příznak `--voice`
je určen pouze pro **nové** hlasové agenty: chcete-li později změnit hlas, upravte `azure.yaml`. Upozorňujeme, že `init` při použití
s existujícím projektem se do souboru `azure.yaml`zapíše také koncový bod projektu. Tento soubor
s vaším skutečným koncovým bodem neodevzdávejte.

Chcete-li nasadit agenta z této lekce, zkopírujte `azure.yaml` do prázdné složky a spusťte `azd ai agent init`
a vyberte projekt nebo zadejte projekt, který už máte. Následující kroky předpokládají, že jste ve
složce, jejíž `azure.yaml` definuje `dev-onboarding-voice` službu a prostředí azd:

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

`azd provision` je potřeba pouze v případě, že projekt ještě neexistuje; při opětovném použití existujícího projektu
jej přeskočte. Ve výstupu s koncovým bodem vyhledejte adresu `endpoints.voice` končící na `/endpoint/protocols/voice?api-version=v1`.
. To je adresa WebSocketu hlasového protokolu.

## 5. Připojení z Pythonu bez mikrofonu

`voice_client.py` naváže přes SDK Foundry připojení WebSocket Voice Live k vašemu agentovi
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) a použije vaše vlastní přihlášení
(`DefaultAzureCredential`). Potřebuje pouze koncový bod projektu a název agenta:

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

Klient vypíše pozdrav, zpracuje vaši otázku, místně odpoví na všechna volání nástrojů a vypíše přepis,
množství přijatého zvuku, dobu do prvního zvuku a typy přijatých událostí. Chcete-li mu předat nahranou
otázku, jako by pocházela z mikrofonu, zadejte soubor WAV s parametry 24 kHz, 16bitové mono PCM pomocí `--wav question.wav`; klient ji
streamuje rychlostí v reálném čase a poté přidá sekundu ticha, aby detekce konce tahu zaznamenala, že jste přestali mluvit.

### Průběh událostí

Protokol si nemusíte pamatovat, ale znalost pořadí vám pomůže při ladění:

| Krok | Událost (ze serveru ke klientovi, pokud není uvedeno jinak) | Význam |
|---|---|---|
| 1 | `session.created`, `session.updated` | Relace se otevřela s nastavením vašeho agenta |
| 2 | `response.created`, poté `response.output_audio.delta` a `response.output_audio_transcript.*` | přehraje se pozdrav |
| 3 | `conversation.item.create` a `response.create` (klient serveru) | Odešlete textový tah. Se zvukem místo toho odešlete `input_audio_buffer.append` místo něj |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Detekce konce tahu zaznamenala začátek a konec vaší řeči (pouze zvuk) |
| 5 | `conversation.item.input_audio_transcription.completed` | Text toho, co jste řekli |
| 6 | `response.function_call_arguments.done` | Agent chce použít váš nástroj. Odpovíte položkou `function_call_output` a `response.create` |
| 7 | `response.output_audio.delta` (několik), `response.output_audio_transcript.done` | Mluvená odpověď v krátkých částech, které přehráváte hned po jejich přijetí |
| 8 | `response.done` | Tah skončil. `status` je `completed`, nebo uvádí důvod |

Vše je text JSON na jediném WebSocketu; zvuk je zakódovaný v base64 uvnitř `delta`. V prohlížeči byste použili
stejné události, proto je SDK zpřístupňuje jako typované objekty.

## 6. Volitelné: použijte mikrofon

`voice_mic.py` streamuje mikrofon agenta a přehrává odpověď, přičemž umožňuje přerušení (když začnete mluvit,
zvuk ve frontě se zahodí). Použijte sluchátka, aby agent neslyšel sám sebe.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Tento krok je **volitelný a v tomto kurzu nebyl ověřen** : testovací počítač neměl zvukový hardware. Pokud
> se chová nesprávně, otestujte stejného agenta v prostředí playground portálu Foundry (**Vytvořit > agenty >** svého agenta **> Otevřít
> v prostředí playground**) , abyste rozlišili problém klienta od problému agenta.

## 7. Latence, náklady, oblasti a zabezpečení

- **Latence.** Přirozená konverzace vyžaduje, aby první zvuk dorazil za výrazně méně než sekundu. Klient vypisuje
  *dobu do prvního zvuku*. Volání nástrojů ji prodlužují, proto udržujte nástroje rychlé a použijte průběžnou odpověď (krátké
  „okamžik“) u pomalých nástrojů. Kaskádová architektura přidává jeden krok v každé fázi.
- **Náklady.** Poplatky se odvíjejí od zvukových tokenů a hlasových služeb, takže i dlouhá neaktivní relace stále
  něco stojí. Relace, které už nepotřebujete, ukončete. Událost `response.done` může obsahovat odhad nákladů, který
  klient vypíše. Považujte ho za odhad, nikoli za fakturu.
- **Oblasti a modely.** Dostupnost závisí na oblasti projektu, modelu, hlasu a předplatném.
  Podívejte se na stránku **Modely** na portálu, nejen do této lekce.
- **Zabezpečení.** Nikdy nevkládejte klíče ani tokeny do webové stránky nebo mobilní aplikace. Klient Python se přihlašuje pomocí
  vaší identity Microsoft Entra ID. Aplikace v prohlížeči by měla získat krátkodobé přihlašovací údaje z **vlastního
  backendu**, , který uchovává identitu a roli Foundry User. Nezaznamenávejte celý zvuk ani přepisy:
  hlas může identifikovat osobu, a proto `.gitignore` vylučuje `*.wav`.
- **Ochranná opatření.** Uveďte v pokynech, že agent nesmí žádat o hesla ani tokeny, jak to dělají pokyny v této
  lekci, a přidejte zásady bezpečnosti obsahu jako v [lekci 5](../lesson-5-hosted-agents-production/README.md).

## 8. Úklid

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Přidejte `--force` , protože jinak se agent s aktivními nebo nedávnými relacemi nesmaže. Odstraňte místní
`reply.wav` soubory. Pokud `azd` jste si vytvořili vyhrazený projekt, `azd down` odstraní celý **prostředek
skupiny**: . Nikdy to nespouštějte proti projektu, který sdílíte.

## Řešení problémů

| Příznak | Příčina | Řešení |
|---|---|---|
| `azd ai agent invoke` uvádí, že nelze zahájit hlasovou konverzaci | Hlasoví agenti nejsou textoví agenti | Použijte `voice_client.py` nebo prostředí playground |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Proměnná chybí | Nastavte ji na koncový bod projektu (pomocí `/api/projects/<project>`) |
| `Could not get an access token` | Nejste přihlášeni | Spusťte `az login` |
| `403` nebo dojde k chybě oprávnění při připojování | Chybí role | Požádejte o roli **Foundry User** v projektu |
| Model nebo hlas je při nasazení odmítnut | Ve vaší oblasti není k dispozici | Na stránce **Modely** na portálu vyberte jiný model nebo hlas, případně jinou oblast |
| `needs 24 kHz, 16-bit, mono PCM` | Nesprávný formát WAV | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agent skončí bez zvuku | Režim zvukového výstupu byl odebrán | Ponechte `outputModalities` jako výchozí nebo zahrňte `audio` |
| Chybí přepis toho, co jste řekli | Přepis je zakázán | Nastavte `audio.input.transcription.model` na `azure-speech` |
| Agent si stále odpovídá sám | Reproduktory přivádějí zvuk do mikrofonu | Použijte sluchátka |
| `Timed out waiting for the agent` | Pomalý nástroj nebo nedostatečná kapacita | Zvyšte `--timeout`, zkontrolujte nástroj |

## Co bylo ověřeno

Ověřeno v reálném provozu s verzí `azure-ai-projects` 2.11.0 a spravovaným modelem `gpt-realtime-2.1` ((nebylo třeba nasazovat
vlastní model):

- **`azd ai agent init`** pomocí `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  vytvořil strukturu manifestu použitou zde (`modelType: managed`, `model.id`, na nejvyšší úrovni `voice`). Zapíše
  skutečný koncový bod vašeho projektu do vygenerovaného souboru `azure.yaml`, proto tento soubor nezařazujte do commitu.
- **`azd deploy`** přijal manifest a dospěl do stavu „Deploying voice agent“, ale na testovacím počítači
  třikrát selhal s chybou `AzureDeveloperCLICredential: exit status 1`: pomalý požadavek na `az` token předběhl
  krátký časový limit přihlášení azd. Stejnou verzi agenta jsme místo toho vytvořili pomocí Python SDK
  (`agents.create_version` se stejným modelem, pokyny, uvítáním a nástrojem). Pokud se zobrazí tato chyba,
  nejprve zahřejte pomocí `az account get-access-token`a potom zkuste znovu. Tento kurz nepotvrdil úspěšné čisté nasazení pomocí azd.
- **`--text "What should I do on day two?"`**: uvítání dorazilo jako zvuk (asi po 9 s), agent zavolal
  `get_onboarding_checklist` pomocí `{"day": 2}`, přečetl zpět tři položky a streamoval asi 14 s zvuku
  s přepisem. Doba do prvního zvuku byla 0,78 s včetně volání nástroje. Asi 120 událostí, převážně
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` a `response.output_item.added`. Služba nahlásila asi
  0,013 USD za tah (odhad).
- **`--wav`** se souborem mono 24 kHz streamovaným v reálném čase: agent odpověděl a zavolal nástroj
  (první zvuk po 1,5 s), ale klient vypsal `Heard: (nothing)`, takže se nevrátil přepis vstupu v
  tomto běhu. Přepis vlastní řeči považujte za nepotvrzený.
- Úklid: agent byl odstraněn s parametrem force a následný výpis neukázal žádné zbývající agenty.

## Zdroje

- [Rychlý start: Vytvoření hlasového agenta s pokyny](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfigurace hlasového agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenti v Microsoft Foundry (hlasoví agenti, obecná dostupnost a funkce ve verzi Preview)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Nasazení hostovaného hlasového agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Ceny hlasových agentů](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Podporované oblasti a limity](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Plán vyřazování modelů](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Další kroky

- Zpět na [Lekci 2: vytváření agentů](../lesson-2-agent-development/README.md).
- Dále: [Lekce 12: monitorování agentů v produkčním prostředí](../lesson-12-production-monitoring/README.md). Hlasové
  grafy, například latence připojení, vyžadují Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->