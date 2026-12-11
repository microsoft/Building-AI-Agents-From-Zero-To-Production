# Lekcia 11: Dajte svojmu agentovi hlas pomocou hlasových agentov Foundry

> **Stav (overené podľa Microsoft Learn 10. decembra 2026).** Hlasoví agenti Microsoft Foundry **sú
> všeobecne dostupní (GA)**. Niekoľko súvisiacich funkcií je stále v stave **ukážky**: hlasoví agenti GPT-Live
> (`sub_protocol: live`), `microsoft-realtime-flash-1` model, väzby SIP, telefonické kampane,
> doručovanie po hovore, vložené podriadené agenty a WebRTC. Táto lekcia používa iba všeobecne dostupnú cestu a označuje každú funkciu v stave
> ukážky. *Ukážka* znamená, že sa na funkciu nevzťahuje zmluva o úrovni služieb, môže sa zmeniť a Microsoft ju
> neodporúča používať v produkčnom prostredí.

> **Čo je overené.** Spustené naživo 10. decembra 2026 voči jednorazovému projektu Foundry:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), vytvorenie spravovaného
> hlasového agenta a `voice_client.py` s `--text` a `--wav` (pozdravom, volaním nástroja, prepisom a zvukom
> späť). **Nespustené:** `azd deploy` až do konca (pozrite si poslednú časť), klient mikrofónu, cesta cez
> hostovaný obal a ihrisko. Offline testy sa spúšťajú v CI bez účtu Azure.

V [lekcii 2](../lesson-2-agent-development/README.md) ste vytvorili textových agentov. Mnohí skutoční používatelia nechcú
písať: chcú hovoriť bez použitia rúk a počuť odpoveď za menej než sekundu. Hlasový **agent**
robí presne to. V tejto lekcii ho vytvoríte jediným `azd` príkazom, nasadíte a budete s ním viesť
konverzáciu v jazyku Python **bez mikrofónu**.

## Čo sa naučíte

- V čom sa hlasový agent líši od textových agentov, ktorých ste vytvorili predtým.
- Dva spôsoby jeho spustenia: **spravovaný** (Foundry hostuje všetko) alebo **hostovaný obal** (váš kód
  generuje odpovede).
- Čo robia nastavenia modelu v reálnom čase, hlasu, detekcie ťahu a prepisu.
- Ako sa klient pripája cez WebSocket a v akom poradí sa počas konverzácie zobrazujú udalosti.
- Ako testovať zadaným textom alebo nahraným zvukovým súborom a (prípadne) pomocou mikrofónu.
- Základy latencie, nákladov, oblastí a zabezpečenia.

## Požiadavky

1. [Lekcia 2](../lesson-2-agent-development/README.md) (viete, čo je agent, pokyn a nástroj).
2. Projekt Microsoft Foundry v oblasti, kde sú dostupní hlasoví agenti (pozrite si
   [podporované oblasti](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   a stránku **Modely** vášho projektu).
3. Rola **Používateľ Foundry** v projekte (umožňuje vytvárať agentov a volať ich).
4. Prihlásené rozhranie Azure CLI (`az login`), **Azure Developer CLI (`azd`) verzia 1.37.0 alebo novšia** s rozšírením
   `azure.ai.agents` rozšírenie **verzia 1.0.0 alebo novšia** (lekcia bola spustená s azd 1.40.2 a rozšírením 1.3.1), a
   **Python 3.12 alebo novší**.
5. **Poznámka o nákladoch.** Hlasové agenty sa účtujú podľa vstupných a výstupných tokenov modelu v reálnom čase (zvuku), rozpoznávanie
   reči pre prepis a všetky pridané telefónne alebo avatarové funkcie. Krátka testovacia konverzácia
   stojí niekoľko centov; ponechanie relácie otvorenej nie. Pozrite si
   [Cenník hlasových agentov](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Nastavte Python v priečinku lekcie:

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

Hlasový **agent** je agent Foundry, ktorého modul runtime používa živú reláciu **reč–reč** namiesto
požiadavky a odpovede. Zvuk prúdi oboma smermi cez jedno otvorené pripojenie. Foundry spracúva
reláciu prostredníctvom **Voice Live**, služby, ktorá zabezpečuje rozpoznávanie reči, **striedanie replík** (teda rozpoznanie,
kedy ste prestali hovoriť), model a syntézu reči.

| | Textový agent (Lekcia 2) | Hlasový agent |
|---|---|---|
| Vstup a výstup | Text, jedna požiadavka a jedna odpoveď | Obojsmerné streamovanie zvuku (funguje aj text) |
| Pripojenie | HTTPS (Responses API) | Jeden WebSocket pre každú konverzáciu |
| Kto rozhoduje o ukončení ťahu | Vy (odošlete správu) | Služba (detekcia ťahu) |
| Môže používateľ prerušiť? | Nie | Áno (vstup do reči počas hovorenia) |
| Testovať pomocou `azd ai agent invoke` | Áno | **Nie.** Nie je to hlasový klient. Použite ihrisko alebo klienta Voice Live, napríklad toho z tejto lekcie |
| Režim interakcie | Možno zmeniť | **Nastaví sa pri vytvorení.** Ak ho chcete zmeniť, vytvorte ďalšieho agenta |

Existujú dve **architektúry** . Služba vyberie jednu podľa zvoleného modelu:

| Architektúra | Tok | Vyberte ju, keď |
|---|---|---|
| **Natívny model reč–reč** (model v reálnom čase) | zvukový vstup, model, zvukový výstup | Chcete čo najprirodzenejšiu konverzáciu s najnižšou latenciou. Táto lekcia ju používa |
| **Kaskádový** | rozpoznávanie reči, textový model, syntéza reči | Potrebujete textový model, úplnú kontrolu nad prepisom alebo hlasmi Azure a akceptujete vyššiu latenciu |

## 2. Spravovaný agent alebo hostovaný obal?

| Možnosť | Kde beží vaša logika | Stav | Použite, keď |
|---|---|---|---|
| **Spravovaný hlasový agent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Bez kódu, bez kontajnera, **bez vlastného nasadenia modelu** | GA | Stačia pokyny a nástroje. **Táto lekcia** |
| Spravovaný hlasový agent s vlastným modelom (`modelType: self_deployed`) | Foundry, v nasadení, ktoré ste vytvorili | GA | Musíte použiť vlastné nasadenie (kvóty, súladu alebo kaskádového textového modelu) |
| **Hostovaný hlasový obal** (`conversationEngine: { type: hosted_agent }`) | Váš hostovaný agent ([Lekcia 4](../lesson-4-agentdeployment/README.md)) generuje text odpovede; hlasový obal pridáva reč | Pozrite si článok v Learn: niektoré jeho časti sú označené ako ukážka | Vaša logika potrebuje vlastný kód, napríklad rámec alebo prístup k súkromným údajom |

Obe spravované možnosti poskytujú rovnaké prostredie klienta. Hostovaný obal spája dve služby do jedného
`azure.yaml` (hostovaného cieľa a hlasového obalu, ktorý naň odkazuje pomocou `conversationEngine`). Táto lekcia
ho nenasadzuje; začnite podľa
[postupu v Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Nastavenia, ktoré formujú konverzáciu

| Nastavenie | Čo robí | V tejto lekcii |
|---|---|---|
| **Model** (`model.id`) | Model reči v reálnom čase. Pri použití `modelType: managed`, **služba** ho hostuje | `gpt-realtime-2.1` |
| **Hlas** (`voice`alebo `audio.output.voice`) | Ako agent znie. Štandardné hlasy Azure, napríklad `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Detekcia ťahu** (`audio.input.turnDetection`) | Kedy volajúci dokončil hovorenie. Predvolene zapnutá. Typy zahŕňajú `server_vad` (detekciu založenú na tichu), `semantic_vad` a sémantické typy Azure | Predvolené |
| **Prepis** (`audio.input.transcription`) | Text toho, čo povedal volajúci, na zaznamenávanie a zobrazenie. Názov modelu *napríklad* taký ako `azure-speech`, nie nasadenie | Predvolené |
| **Pozdrav** (`greeting`) | Čo agent povie pri začiatku relácie | Šablóna |
| **Pokyny** | Hlasové pokyny sú stručné: osobnosť, prostredie („počas hovoru“), tón, cieľ, obmedzenia | Pozrite si `azure.yaml` |
| **Nástroje** (`tools`) | Funkcie, ktoré môže agent volať. Váš klient spustí `function` nástroj a vráti výsledok | `get_onboarding_checklist` |
| **Zvukový formát** | Predvolene 24 kHz, 16-bitové mono PCM | Rovnaké |

Otvorte `azure.yaml` v tomto priečinku. Všetko vyššie, čo nastavujete, tvorí jeden blok služby bez kódu.
Learn uvádza úplný zoznam rozšírených polí
[Konfigurácia hlasového agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Model vyberajte so zobrazeným harmonogramom ukončenia podpory.** Podpora modelov v reálnom čase sa ukončuje podľa zverejneného
> harmonogramu. 10. decembra 2026 Learn uvádzal, že `gpt-realtime` (2025-08-28) bude ukončený 2. marca 2027 (náhradný model
> `gpt-realtime-2.1`), `gpt-realtime-mini` 15. júna 2027 (náhradný model `gpt-realtime-2.1-mini`) a
> `gpt-live-1` 10. septembra 2027 (náhradný model `gpt-live-1.1`). `azd` Pomocník stále uvádza
> `gpt-realtime` ako predvolený model, preto táto lekcia nastavuje `gpt-realtime-2.1` výslovne. Pred vytvorením si pozrite
> [harmonogram ukončenia podpory modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> . Zásady kurzu týkajúce sa `gpt-5.1` textových agentov sa na modely v reálnom čase nevzťahujú. Ide o
> samostatné rodiny modelov s vlastnými dátumami.

## 4. Vytvorenie a nasadenie hlasového agenta

`azd ai agent init --kind prompt-voice` vytvorí manifest za vás. Toto úložisko už obsahuje
výsledok s pokynmi, pozdravom a nástrojom Dev Buddyho, takže môžete preskočiť `init` a použiť `azure.yaml` tak, ako je.
Ak chcete vidieť, čo `init` vygeneruje, spustite ho v prázdnom dočasnom priečinku:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Príkaz zapíše `kind: prompt-voice`, `modelType: managed`, `model.id` a `voice`. Príznak `--voice`
je určený iba pre **nové** hlasové agenty: ak chcete neskôr zmeniť hlas, upravte `azure.yaml`. Upozorňujeme, že `init` voči
existujúcemu projektu zapíše koncový bod projektu aj do `azure.yaml`. Tento súbor so skutočným
koncovým bodom v ňom neukladajte do systému správy verzií.

Ak chcete nasadiť agenta z tejto lekcie, skopírujte `azure.yaml` do prázdneho priečinka a potom spustite `azd ai agent init`
a vyberte svoj projekt alebo zadajte projekt, ktorý už máte. Nasledujúce kroky predpokladajú, že sa nachádzate v
priečinku, ktorého súbor `azure.yaml` definuje `dev-onboarding-voice` službu a prostredie azd:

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

`azd provision` je potrebný iba vtedy, ak projekt ešte neexistuje; pri opätovnom použití existujúceho projektu
ho vynechajte. Vo výstupe koncového bodu hľadajte adresu `endpoints.voice` končiacu na `/endpoint/protocols/voice?api-version=v1`.
. To je adresa WebSocketu hlasového protokolu.

## 5. Pripojenie z Pythonu bez mikrofónu

`voice_client.py` otvorí WebSocket Voice Live k vášmu agentovi pomocou súpravy SDK Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) a vlastného prihlásenia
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
množstvo prijatého zvuku, čas do prvého zvuku a typy prijatých udalostí. Ak chcete, aby vypočul nahranú
otázku tak, akoby prichádzala z mikrofónu, odovzdajte mu súbor WAV s parametrami 24 kHz, 16-bitové mono, pomocou `--wav question.wav`; klient ju
streamuje v reálnom čase a potom pridá sekundu ticha, aby detekcia ťahu zaznamenala, že ste prestali hovoriť.

### Tok udalostí

Protokol si nemusíte zapamätať, no znalosť poradia vám pomôže pri ladení:

| Krok | Udalosť (server → klient, ak nie je uvedené inak) | Význam |
|---|---|---|
| 1 | `session.created`, `session.updated` | Relácia sa otvorila s nastaveniami vášho agenta |
| 2 | `response.created`, potom `response.output_audio.delta` a `response.output_audio_transcript.*` | Prehrá sa pozdrav |
| 3 | `conversation.item.create` a `response.create` (klient → server) | Odošlete textový ťah. Pri zvuku namiesto toho odošlete `input_audio_buffer.append` namiesto toho |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Detekcia ťahu zaznamenala, že ste začali a prestali hovoriť (iba zvuk) |
| 5 | `conversation.item.input_audio_transcription.completed` | Text toho, čo ste povedali |
| 6 | `response.function_call_arguments.done` | Agent chce použiť váš nástroj. Odpoviete položkou `function_call_output` a `response.create` |
| 7 | `response.output_audio.delta` (viacerými), `response.output_audio_transcript.done` | Vyslovená odpoveď v krátkych úsekoch, ktoré prehrávate hneď po ich prijatí |
| 8 | `response.done` | Ťah sa skončil. `status` je `completed`alebo vysvetľuje, prečo nie |

Všetko je text JSON prenášaný cez jeden WebSocket; zvuk je zakódovaný v base64 vo vnútri `delta`. V prehliadači by ste použili
rovnaké udalosti, preto ich SDK sprístupňuje ako typované objekty.

## 6. Voliteľné: použitie mikrofónu

`voice_mic.py` prenáša zvuk z mikrofónu agentovi a prehráva odpoveď, pričom umožňuje prerušenie (keď začnete hovoriť,
zaradený zvuk sa zahodí). Používajte náhlavnú súpravu, aby agent nepočul sám seba.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Tento krok je **voliteľný a v tomto kurze sa neoveroval** : testovací počítač nemal zvukové zariadenie. Ak
> nefunguje správne, otestujte toho istého agenta v testovacom prostredí portálu Foundry (**Vytvorte > agentov >** svojho agenta **> Otvorte
> v testovacom prostredí**) a odlíšte tak problém klienta od problému agenta.

## 7. Latencia, náklady, oblasti a zabezpečenie

- **Latencia.** Pri prirodzenej konverzácii by mal prvý zvuk prísť výrazne skôr než za sekundu. Klient vypisuje
  *čas do prvého zvuku*. Volania nástrojov tento čas predlžujú, preto dbajte na ich rýchlosť a použite priebežnú odpoveď (krátke
  „chvíľku počkajte“) pri pomalých nástrojoch. Kaskádová architektúra pridáva jeden krok pri každej fáze.
- **Náklady.** Poplatky sa odvíjajú od zvukových tokenov a hlasových služieb, takže aj dlhá tichá relácia stále
  niečo stojí. Zatvárajte relácie, ktoré už nepotrebujete. Udalosť `response.done` môže obsahovať odhadované náklady, ktoré
  klient vypisuje. Považujte ich za odhad, nie za faktúru.
- **Oblasti a modely.** Dostupnosť závisí od oblasti projektu, modelu, hlasu a predplatného.
  Pozrite si stránku **Modely** na portáli, nielen túto lekciu.
- **Zabezpečenie.** Nikdy nevkladajte kľúče ani tokeny do webovej stránky alebo mobilnej aplikácie. Klient Pythonu sa prihlasuje pomocou
  vašej identity Microsoft Entra ID. Webová aplikácia by mala získať krátkodobé poverenie z **vlastného
  back-endu,**, v ktorom je uložená identita a rola Foundry User. Nezaznamenávajte celé zvukové záznamy ani prepisy:
  hlas môže identifikovať osobu, a preto `.gitignore` vylučuje `*.wav`.
- **Ochranné mechanizmy.** V pokynoch uveďte, že agent nesmie žiadať heslá ani tokeny, ako je to uvedené v pokynoch tejto
  lekcie, a pridajte zásady bezpečnosti obsahu, ako v [lekcii 5](../lesson-5-hosted-agents-production/README.md).

## 8. Vyčistenie

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Pridajte `--force` pretože agent s aktívnymi alebo nedávnymi reláciami sa inak neodstráni. Odstráňte miestne
`reply.wav` súbory. Ak `azd` ste pre seba vytvorili vyhradený projekt, `azd down` odstráni celú **skupinu
prostriedkov**: nikdy to nespúšťajte v projekte, ktorý zdieľate.

## Riešenie problémov

| Príznak | Príčina | Riešenie |
|---|---|---|
| `azd ai agent invoke` hlási, že sa nedá spustiť hlasová konverzácia | Hlasoví agenti nie sú textoví agenti | Použite `voice_client.py` alebo testovacie prostredie |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Premenná chýba | Nastavte ju na koncový bod projektu (pomocou `/api/projects/<project>`) |
| `Could not get an access token` | Nie ste prihlásení | Spustite `az login` |
| `403` alebo pri pripájaní sa zobrazí chyba oprávnení | Chýba rola | Požiadajte o rolu **Foundry User** v projekte |
| Model alebo hlas sa pri nasadzovaní odmietne | Nie je dostupný vo vašej oblasti | Na portáli vyberte iný model alebo hlas na stránke **Modely** alebo inú oblasť |
| `needs 24 kHz, 16-bit, mono PCM` | Nesprávny formát WAV | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agent skončí bez zvuku | Režim zvukového výstupu bol odstránený | Ponechajte `outputModalities` ako predvolený alebo zahrňte `audio` |
| Žiadny prepis toho, čo ste povedali | Prepis je vypnutý | Nastavte `audio.input.transcription.model` na `azure-speech` |
| Agent stále odpovedá sám sebe | Reproduktory privádzajú zvuk do mikrofónu | Používajte náhlavnú súpravu |
| `Timed out waiting for the agent` | Pomalý nástroj alebo nedostatočná kapacita | Zvýšte hodnotu `--timeout`, skontrolujte nástroj |

## Čo sa overilo

Overené naživo pomocou verzie `azure-ai-projects` 2.11.0 a spravovaného modelu `gpt-realtime-2.1` (nebolo potrebné nasadzovať vlastný model
vlastný model nebolo potrebné nasadzovať):

- **`azd ai agent init`** pomocou `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  sa vytvoril tvar manifestu použitý v tomto príklade (`modelType: managed`, `model.id`, na najvyššej úrovni `voice`). Zapisuje
  skutočný koncový bod vášho projektu do vygenerovaného súboru `azure.yaml`, preto tento súbor nezaraďujte do systému správy verzií.
- **`azd deploy`** prijal manifest a dosiahol stav „Deploying voice agent“, ale na testovacom počítači
  trikrát zlyhal s chybou `AzureDeveloperCLICredential: exit status 1`: pomalá požiadavka na token `az` predbehla
  krátky časový limit prihlásenia azd. Namiesto toho sme vytvorili rovnakú verziu agenta pomocou súpravy SDK Python
  (`agents.create_version` s rovnakým modelom, pokynmi, uvítacou správou a nástrojom). Ak sa zobrazí táto chyba,
  najprv inicializujte `az account get-access-token`, potom to skúste znova. Tento kurz nepotvrdil úspešné nasadenie pomocou azd.
- **`--text "What should I do on day two?"`**: uvítacia správa prišla ako zvuk (približne po 9 s), agent zavolal
  `get_onboarding_checklist` s použitím `{"day": 2}`, prečítal tri položky a streamoval približne 14 s zvuku
  spolu s prepisom. Čas do prvého zvuku bol 0,78 s vrátane volania nástroja. Približne 120 udalostí, prevažne
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` a `response.output_item.added`. Služba nahlásila približne
  0,013 USD za túto interakciu (odhad).
- **`--wav`** so súborom mono s frekvenciou 24 kHz streamovaným v reálnom čase: agent odpovedal a zavolal nástroj
  (prvý zvuk sa ozval po 1,5 s), ale klient vypísal `Heard: (nothing)`, takže v tomto behu neprišiel prepis vstupu
  v tomto behu. Prepis vlastnej reči považujte za nepotvrdený.
- Vyčistenie: agent bol odstránený pomocou force a následný výpis neukázal žiadneho zostávajúceho agenta.

## Zdroje

- [Rýchly úvod: Vytvorenie agenta s hlasovými pokynmi](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfigurácia hlasového agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenti v Microsoft Foundry (hlasoví agenti, všeobecná dostupnosť a funkcie vo verzii Preview)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Nasadenie hostovaného hlasového agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Ceny hlasových agentov](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Podporované oblasti a limity](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Plán ukončovania podpory modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Ďalšie kroky

- Späť na [Lekcia 2: vytváranie agentov](../lesson-2-agent-development/README.md).
- Ďalej, [Lekcia 12: monitorovanie agentov v produkcii](../lesson-12-production-monitoring/README.md). Hlasové
  grafy, napríklad latencia pripojenia, vyžadujú Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->