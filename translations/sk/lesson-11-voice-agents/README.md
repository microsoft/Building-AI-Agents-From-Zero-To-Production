# Lekcia 11: Dajte svojmu agentovi hlas pomocou hlasových agentov Foundry

> **Stav (overené podľa Microsoft Learn 10. decembra 2026).** Microsoft Foundry **hlasoví agenti sú
> všeobecne dostupní (GA)**. Niekoľko súvisiacich častí je stále vo verzii **preview**: hlasoví agenti GPT-Live
> (`sub_protocol: live`), `microsoft-realtime-flash-1` model, väzby SIP, telefonické kampane,
> doručovanie po hovore, vnorení subagenti a WebRTC. Táto lekcia používa iba všeobecne dostupnú možnosť a označuje každú
> funkciu vo verzii *Preview* znamená, že sa na ňu nevzťahuje zmluva o úrovni služieb, funkcie sa môžu zmeniť a Microsoft ju
> neodporúča používať v produkčnom prostredí.

> **Čo je overené.** Spustenie naživo 10. decembra 2026 oproti dočasnému projektu Foundry:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), vytvorenie spravovaného
> hlasového agenta a `voice_client.py` s `--text` a `--wav` (pozdravom, volaním nástroja, prepisom a zvukom
> späť). **Nespustené:** `azd deploy` do konca (pozri poslednú časť), klient mikrofónu, cesta cez
> hostovaný obal a ihrisko. Offline testy sa spúšťajú v CI bez konta Azure.

V [Lekcii 2](../lesson-2-agent-development/README.md) ste vytvorili textových agentov. Mnohí skutoční používatelia nechcú
písať: chcú hovoriť bez použitia rúk a počuť odpoveď za menej než sekundu. Hlasový **agent**
robí presne toto. V tejto lekcii ho vytvoríte jediným `azd` príkazom, nasadíte ho a budete s ním viesť
rozhovor z Pythonu **bez mikrofónu**.

## Čo sa naučíte

- V čom sa hlasový agent líši od textových agentov, ktorých ste vytvorili predtým.
- Dva spôsoby jeho spustenia: **spravovaný** (Foundry hosťuje všetko) alebo **hostovaný obal** (váš kód
  generuje odpovede).
- Na čo slúžia nastavenia modelu v reálnom čase, hlasu, detekcie ťahu a prepisu.
- Ako sa klient pripája cez WebSocket a v akom poradí sa zobrazujú udalosti počas rozhovoru.
- Ako testovať pomocou napísaného textu alebo nahraného zvukového súboru a (prípadne) pomocou mikrofónu.
- Základy latencie, nákladov, oblastí a zabezpečenia.

## Požiadavky

1. [Lekcia 2](../lesson-2-agent-development/README.md) (viete, čo je agent, pokyny a nástroj).
2. Projekt Microsoft Foundry v oblasti, kde sú dostupní hlasoví agenti (pozri
   [podporované oblasti](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   a stránku **Modely** vášho projektu).
3. Rola **Používateľ Foundry** v projekte (umožňuje vytvárať agentov a volať ich).
4. Prihlásenie v Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 alebo novšia** s rozšírením
   `azure.ai.agents` rozšírenie **1.0.0 alebo novšie** (lekcia bola spustená s azd 1.40.2 a rozšírením 1.3.1)a
   **Python 3.12 alebo novší**.
5. **Poznámka k nákladom.** Používanie hlasových agentov sa účtuje podľa vstupných a výstupných tokenov modelu v reálnom čase (zvukové tokeny), rozpoznávanie reči
   pre prepis a všetky telefónne či avatarové funkcie, ktoré pridáte. Krátky testovací rozhovor
   stojí pár centov; ponechanie relácie otvorenej nie. Pozrite si
   [Cenník agentov založených na hlase](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Nastavte Python z priečinka lekcie:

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

## 1. Hlasový agent alebo textový agent?

Hlasový **agent** je agent Foundry, ktorého behové prostredie používa živú reláciu **reč-na-reč** namiesto požiadavky a odpovede. Zvuk prúdi oboma smermi cez jedno otvorené spojenie. Foundry vedie
reláciu cez
Voice Live **službu, ktorá spracúva rozpoznávanie reči,**, striedanie ťahov **zistenie** (kedy ste prestali hovoriť
model a syntézu reči).

| | Textový agent (Lekcia 2) | Hlasový agent |
|---|---|---|
| Vstup a výstup | Text, jedna požiadavka a jedna odpoveď | Streamovanie zvuku oboma smermi (funguje aj text) |
| Pripojenie | HTTPS (Responses API) | Jeden WebSocket pre každý rozhovor |
| Kto rozhoduje o ukončení ťahu | Vy (odosielate správu) | Služba (detekcia ťahu) |
| Môže používateľ prerušiť? | Nie | Áno (vstup do reči počas hovoru) |
| Testovanie pomocou `azd ai agent invoke` | Áno | **Nie.** Nie je to hlasový klient. Použite ihrisko alebo klienta Voice Live, napríklad klienta z tejto lekcie |
| Režim interakcie | Možno zmeniť | **Nastaví sa pri vytvorení.** Ak ho chcete zmeniť, vytvorte ďalšieho agenta |

Existujú dve **architektúry** . Služba vyberie jednu podľa zvoleného modelu:

| Architektúra | Priebeh | Vyberte ju, keď |
|---|---|---|
| **Natívna reč-na-reč** (model v reálnom čase) | zvukový vstup, model, zvukový výstup | Chcete čo najprirodzenejší rozhovor s najnižšou latenciou. Táto lekcia používa túto možnosť |
| **Kaskádová** | rozpoznávanie reči, textový model, syntéza reči | Potrebujete textový model a plnú kontrolu nad prepisom alebo hlasmi Azure a akceptujete vyššiu latenciu |

## 2. Spravované riešenie alebo hostovaný obal?

| Možnosť | Kde sa spúšťa vaša logika | Stav | Použite, keď |
|---|---|---|---|
| **Spravovaný hlasový agent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Bez kódu, bez kontajnera, **bez vlastného nasadenia modelu** | GA | Stačia pokyny a nástroje. **Táto lekcia** |
| Spravovaný hlasový agent s vlastným modelom (`modelType: self_deployed`) | Foundry nad nasadením, ktoré ste vytvorili | GA | Musíte použiť vlastné nasadenie (kvóta, súlad s predpismi, kaskádový textový model) |
| **Hostovaný hlasový obal** (`conversationEngine: { type: hosted_agent }`) | Váš hostovaný agent ([Lekcia 4](../lesson-4-agentdeployment/README.md)) generuje text odpovede; hlasový obal pridáva reč | Pozrite si článok Learn: niektoré jeho časti sú označené ako preview | Vaša logika potrebuje vlastný kód, napríklad framework alebo prístup k súkromným údajom |

Obe spravované možnosti poskytujú rovnaké prostredie klienta. Hostovaný obal pridáva dve služby v jednom
`azure.yaml` (hostovaný cieľ a hlasový obal, ktorý naň odkazuje pomocou `conversationEngine`). Táto lekcia
ho nenasadzuje; začnite podľa
[návodu Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Nastavenia, ktoré formujú rozhovor

| Nastavenie | Čo robí | V tejto lekcii |
|---|---|---|
| **Model** (`model.id`) | Model reči v reálnom čase. Pri použití `modelType: managed`, **služba** ho hosťuje | `gpt-realtime-2.1` |
| **Hlas** (`voice`alebo `audio.output.voice`) | Ako agent znie. Štandardné hlasy Azure, napríklad `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Detekcia ťahu** (`audio.input.turnDetection`) | Kedy volajúci dokončil hovorenie. Predvolene zapnuté. Typy zahŕňajú `server_vad` (na základe ticha), `semantic_vad` a sémantické typy Azure | Predvolené |
| **Prepis** (`audio.input.transcription`) | Text toho, čo volajúci povedal, na zaznamenávanie a zobrazenie. Názov *modelu* napríklad `azure-speech`, nie nasadenie | Predvolené |
| **Pozdrav** (`greeting`) | Čo agent povie pri začatí relácie | Šablóna |
| **Pokyny** | Hlasové výzvy sú stručné: osobnosť, prostredie („počas hovoru“), tón, cieľ a ochranné pravidlá | Pozrite si `azure.yaml` |
| **Nástroje** (`tools`) | Funkcie, ktoré môže agent volať. Klient spustí `function` nástroj a vráti výsledok | `get_onboarding_checklist` |
| **Zvukový formát** | Predvolene 24 kHz, 16-bitové mono PCM | Rovnaké |

Otvorte `azure.yaml` v tomto priečinku. Všetko vyššie, čo ste nastavili, tvorí jeden blok služby bez kódu.
Learn uvádza úplný zoznam rozšírených polí
[Konfigurácia hlasového agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Model vyberajte so zobrazeným harmonogramom ukončovania podpory.** Podpora modelov v reálnom čase sa ukončuje podľa zverejneného
> harmonogramu. Dňa 10. decembra 2026 Learn uvádzal, že `gpt-realtime` (2025-08-28) sa prestane používať 2. marca 2027 (náhrada
> `gpt-realtime-2.1`), `gpt-realtime-mini` 15. júna 2027 (náhrada `gpt-realtime-2.1-mini`) a
> `gpt-live-1` 10. septembra 2027 (náhrada `gpt-live-1.1`). `azd` Pomocník stále uvádza
> `gpt-realtime` ako predvolený, preto táto lekcia nastavuje `gpt-realtime-2.1` explicitne. Pred vytvorením si pozrite
> [harmonogram ukončovania podpory modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> . Pravidlá kurzu pre `gpt-5.1` textových agentov sa na modely v reálnom čase nevzťahujú. Ide o
> samostatné skupiny modelov s vlastnými dátumami.

## 4. Vytvorenie a nasadenie hlasového agenta

`azd ai agent init --kind prompt-voice` vytvorí manifest za vás. Toto úložisko už obsahuje
výsledok s pokynmi, pozdravom a nástrojom Dev Buddy, takže môžete preskočiť `init` a použiť `azure.yaml` ho tak, ako je.
Ak chcete vidieť, čo `init` generuje, spustite príkaz v prázdnom dočasnom priečinku:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Príkaz zapíše `kind: prompt-voice`, `modelType: managed`, `model.id` a `voice`. `--voice`
Príznak **nové** hlasové agenty: ak chcete neskôr zmeniť hlas, upravte `azure.yaml`. Upozorňujeme, že `init` oproti
existujúcemu projektu zapíše koncový bod projektu aj do `azure.yaml`. Tento súbor neukladajte do systému správy verzií, ak obsahuje váš skutočný
koncový bod.

Ak chcete nasadiť agenta z tejto lekcie, skopírujte `azure.yaml` do prázdneho priečinka a potom spustite `azd ai agent init`
a vyberte svoj projekt alebo zadajte projekt, ktorý už máte. Nasledujúce kroky predpokladajú, že sa nachádzate v
priečinku, ktorého `azure.yaml` definuje `dev-onboarding-voice` službu a prostredie azd:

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

`azd provision` je potrebné iba vtedy, ak projekt ešte neexistuje; pri opätovnom použití existujúceho projektu
ho preskočte. Vo výstupe koncového bodu vyhľadajte adresu `endpoints.voice` končiacu na `/endpoint/protocols/voice?api-version=v1`.
. To je adresa WebSocketu pre hlasový protokol.

## 5. Pripojenie z Pythonu bez mikrofónu

`voice_client.py` otvorí WebSocket Voice Live k vášmu agentovi pomocou súpravy SDK Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) a vášho vlastného prihlásenia
(`DefaultAzureCredential`). Potrebuje iba koncový bod projektu a názov agenta:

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

Klient vypíše pozdrav, položí vašu otázku, lokálne odpovie na prípadné volanie nástroja a vypíše prepis,
množstvo prijatého zvuku, čas do prvého zvukového výstupu a typy prijatých udalostí. Ak chcete, aby klient počul nahranú
otázku, akoby bola vyslovená do mikrofónu, odovzdajte mu súbor WAV s parametrami 24 kHz, 16 bitov, mono pomocou `--wav question.wav`; klient
ho streamuje rýchlosťou v reálnom čase a potom pridá sekundu ticha, aby detekcia ťahu zaznamenala, že ste prestali hovoriť.

### Priebeh udalostí

Protokol si nemusíte zapamätať, no poznanie poradia vám pomôže pri ladení:

| Krok | Udalosť (server klientovi, ak nie je uvedené inak) | Význam |
|---|---|---|
| 1 | `session.created`, `session.updated` | Relácia sa otvorila s nastaveniami vášho agenta |
| 2 | `response.created`a potom `response.output_audio.delta` a `response.output_audio_transcript.*` | Zaznie pozdrav |
| 3 | `conversation.item.create` a `response.create` (klient serveru) | Odošlete textový ťah. Pri zvuku namiesto toho odošlete `input_audio_buffer.append` použite |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Detekcia ťahu zaznamenala začiatok a koniec vášho hovorenia (iba zvuk) |
| 5 | `conversation.item.input_audio_transcription.completed` | Text toho, čo ste povedali |
| 6 | `response.function_call_arguments.done` | Agent chce použiť váš nástroj. Odpoviete položkou `function_call_output` a `response.create` |
| 7 | `response.output_audio.delta` (viacero), `response.output_audio_transcript.done` | Hovorená odpoveď v krátkych častiach, ktoré prehrávate hneď po ich prijatí |
| 8 | `response.done` | Ťah sa skončil. `status` je `completed`alebo uvádza dôvod, prečo nie |

Všetko je text JSON na jednom WebSocket-e; zvuk je zakódovaný ako base64 vnútri `delta`.
V prehliadači by ste použili tie isté udalosti, preto ich SDK sprístupňuje ako typované objekty.

## 6. Voliteľné: použitie mikrofónu

`voice_mic.py` prenáša zvuk z mikrofónu agentovi a prehráva odpoveď, pričom umožňuje prerušenie (keď začnete hovoriť,
zvuk vo fronte sa zahodí). Použite náhlavnú súpravu, aby agent nepočul sám seba.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Tento krok je **voliteľný a v tomto kurze sa neoveroval** : testovací počítač nemal zvukový hardvér. Ak
> sa správa nesprávne, otestujte toho istého agenta v testovacom prostredí portálu Foundry (**Vytvoriť > Agenti >** váš agent **> Otvoriť
> v testovacom prostredí**) , aby ste odlíšili problém klienta od problému agenta.

## 7. Latencia, náklady, oblasti a zabezpečenie

- **Latencia.** Pri prirodzenej konverzácii by mal prvý zvuk prísť výrazne skôr než za sekundu. Klient vypisuje
  *čas do prvého zvuku*. Volania nástrojov ho predlžujú, preto dbajte na ich rýchlosť a použite priebežnú odpoveď (krátke
  „hneď to bude“) pri pomalých volaniach. Kaskádová architektúra pridáva jeden krok navyše v každej fáze.
- **Náklady.** Poplatky sa účtujú podľa zvukových tokenov a hlasových služieb, takže aj dlhá neaktívna relácia
  niečo stojí. Zatvorte relácie, ktoré už nepotrebujete. Udalosť `response.done` môže obsahovať odhad nákladov, ktorý
  klient vypisuje. Považujte ho za odhad, nie za faktúru.
- **Oblasti a modely.** Dostupnosť závisí od oblasti projektu, modelu, hlasu a predplatného.
  Pozrite si stránku **Modely** na portáli, nielen túto lekciu.
- **Zabezpečenie.** Nikdy nevkladajte kľúče ani tokeny na webovú stránku alebo do mobilnej aplikácie. Klient v jazyku Python sa prihlasuje pomocou vašej identity
  Microsoft Entra ID. Webová aplikácia by mala získať krátkodobé poverenie od **vlastného
  back-endu**, , ktorý uchováva identitu a rolu Foundry User. Nezaznamenávajte celý zvuk ani prepisy:
  hlas môže identifikovať osobu, preto `.gitignore` lekcia vylučuje `*.wav`.
- **Ochranné mechanizmy.** V pokynoch uveďte, že agent nesmie žiadať heslá ani tokeny, ako je to uvedené aj v pokynoch tejto
  lekcie, a pridajte zásady bezpečnosti obsahu, ako v [Lekcii 5](../lesson-5-hosted-agents-production/README.md).

## 8. Vyčistenie

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Pridajte `--force` pretože agenta s aktívnymi alebo nedávnymi reláciami by inak nebolo možné odstrániť. Odstráňte miestne
`reply.wav` súbory. Ak `azd` ste pre seba vytvorili vyhradený projekt, `azd down` odstráni **celú
skupinu prostriedkov**: . Nikdy to nespúšťajte v projekte, ktorý zdieľate.

## Riešenie problémov

| Príznak | Príčina | Riešenie |
|---|---|---|
| `azd ai agent invoke` hlási, že nemožno spustiť hlasovú konverzáciu | Hlasoví agenti nie sú textoví agenti | Použite `voice_client.py` alebo testovacie prostredie |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Premenná chýba | Nastavte ju na koncový bod projektu (pomocou `/api/projects/<project>`) |
| `Could not get an access token` | Nie ste prihlásení | Spustite `az login` |
| `403` alebo pri pripájaní sa zobrazí chyba povolení | Chýba rola | Požiadajte o rolu **Foundry User** v projekte |
| Model alebo hlas sa pri nasadzovaní odmietne | Vo vašej oblasti nie je dostupný | Vyberte iný model alebo hlas na stránke portálu **Modely** alebo inú oblasť |
| `needs 24 kHz, 16-bit, mono PCM` | Nesprávny formát WAV | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agent skončí bez zvuku | Modalita zvukového výstupu bola odstránená | Ponechajte `outputModalities` ako predvolenú alebo ju zahrňte `audio` |
| Chýba prepis toho, čo ste povedali | Prepis je vypnutý | Nastavte `audio.input.transcription.model` na `azure-speech` |
| Agent stále odpovedá sám sebe | Reproduktory privádzajú zvuk do mikrofónu | Použite náhlavnú súpravu |
| `Timed out waiting for the agent` | Pomalý nástroj alebo nedostatočná kapacita | Zvýšte `--timeout`, skontrolujte nástroj |

## Čo sa overilo

Overené naživo pomocou verzie `azure-ai-projects` 2.11.0 a spravovaného modelu `gpt-realtime-2.1` (bez modelu
nebolo potrebné nasadiť vlastný model):

- **`azd ai agent init`** pomocou `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  vytvoril tvar manifestu použitý tu (`modelType: managed`, `model.id`, na najvyššej úrovni `voice`). Zapíše
  skutočný koncový bod vášho projektu do vygenerovaného `azure.yaml`, preto tento súbor nezaraďujte do systému správy verzií.
- **`azd deploy`** prijal manifest a dosiahol stav „Nasadzuje sa hlasový agent“, ale na testovacom počítači
  trikrát zlyhal s chybou `AzureDeveloperCLICredential: exit status 1`: pomalá `az` žiadosť o token predbehla
  krátky časový limit prihlasovania v azd. Namiesto toho sme vytvorili rovnakú verziu agenta pomocou Python SDK
  (`agents.create_version` s rovnakým modelom, pokynmi, pozdravom a nástrojom). Ak sa zobrazí táto chyba,
  najprv inicializujte pomocou `az account get-access-token`, potom to skúste znova. Tento kurz nepotvrdil úspešné nasadenie pomocou azd.
- **`--text "What should I do on day two?"`**: pozdrav zaznel ako zvuk (približne po 9 s), agent zavolal
  `get_onboarding_checklist` pomocou `{"day": 2}`, prečítal tri položky a prenášal približne 14 s zvuku
  s prepisom. Čas do prvého zvuku bol 0,78 s vrátane volania nástroja. Približne 120 udalostí, najmä
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` a `response.output_item.added`. Služba uviedla približne
  0,013 USD za túto výmenu (odhad).
- **`--wav`** so súborom s mono zvukom s frekvenciou 24 kHz, ktorý sa prenášal v reálnom čase: agent odpovedal a zavolal nástroj
  (prvý zvuk po 1,5 s), ale klient vypísal `Heard: (nothing)`, takže sa nevrátil prepis vstupu
  v tomto spustení. Prepis vlastnej reči považujte za nepotvrdený.
- Vyčistenie: agent bol odstránený pomocou parametra force a následný výpis neukázal žiadne zostávajúce agenty.

## Zdroje

- [Stručný úvod: Vytvorenie promptového agenta založeného na hlase](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfigurácia hlasového agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenti v Microsoft Foundry (hlasoví agenti, všeobecná dostupnosť a funkcie vo verzii Preview)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Nasadenie hostovaného hlasového agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Ceny hlasových agentov](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Podporované oblasti a limity](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Harmonogram ukončovania podpory modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Ďalšie kroky

- Späť na [Lekciu 2: vytváranie agentov](../lesson-2-agent-development/README.md).
- Ďalej, [Lekcia 12: monitorovanie agentov v produkcii](../lesson-12-production-monitoring/README.md). Hlasové
  grafy, ako napríklad latencia pripojenia, vyžadujú Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->