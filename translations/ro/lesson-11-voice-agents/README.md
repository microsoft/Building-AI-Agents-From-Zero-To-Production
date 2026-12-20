# Lecția 11: Oferă-i agentului tău o voce cu agenții vocali Foundry

> **Stare (verificat în raport cu Microsoft Learn la 10 decembrie 2026).** Microsoft Foundry **agenții vocali sunt
> disponibili în general (GA)**. Câteva componente asociate sunt încă în **versiune preliminară**: agenții vocali GPT-Live
> (`sub_protocol: live`), modelul `microsoft-realtime-flash-1` , legăturile SIP, campaniile de telefonie,
> livrarea după apel, subagenții inline și WebRTC. Această lecție folosește numai calea GA și marchează fiecare componentă
> în versiune preliminară. *Versiune preliminară* înseamnă că nu există un acord privind nivelul serviciilor, caracteristicile se pot schimba, iar Microsoft nu le
> recomandă pentru producție.

> **Ce a fost validat.** Rulat efectiv la 10 decembrie 2026 împotriva unui proiect Foundry temporar:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), crearea agentului vocal gestionat
> și `voice_client.py` cu `--text` și `--wav` (salutul, apelul instrumentului, transcrierea și sunetul
> înapoi). **Nerulat:** `azd deploy` până la finalizare (consultă ultima secțiune), clientul cu microfon, calea cu wrapper găzduit și mediul de testare. Testele offline rulează în CI fără un cont Azure.
> Setarea

În [Lecția 2](../lesson-2-agent-development/README.md) ai creat agenți textuali. Mulți utilizatori reali nu
vor să tasteze: vor să vorbească, fără să folosească mâinile, și să audă un răspuns în mai puțin de o secundă. Un **agent vocal**
face exact asta. În această lecție creezi unul cu o singură `azd` comandă, îl implementezi și porți o
conversație cu el din Python **fără microfon**.

## Ce vei învăța

- Prin ce se deosebește un agent vocal de agenții textuali creați anterior.
- Cele două moduri de a rula unul: **gestionat** (Foundry găzduiește totul) sau un **wrapper găzduit** (codul tău
  generează răspunsurile).
- Rolul setărilor pentru modelul în timp real, voce, detectarea turelor și transcriere.
- Cum se conectează un client prin WebSocket și ordinea evenimentelor pe care le vezi într-o conversație.
- Cum să testezi cu text tastat sau cu un fișier audio înregistrat și (opțional) cu un microfon.
- Noțiuni de bază despre latență, cost, regiune și securitate.

## Cerințe preliminare

1. [Lecția 2](../lesson-2-agent-development/README.md) (știi ce sunt un agent, instrucțiunile și un instrument).
2. Un proiect Microsoft Foundry într-o regiune în care sunt disponibili agenții vocali (consultă
   [regiunile acceptate](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   și pagina **Modele** din proiectul tău).
3. Rolul **Utilizator Foundry** în proiect (îți permite să creezi și să apelezi agenți).
4. Conectat la Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 sau o versiune ulterioară** cu extensia
   `azure.ai.agents` extensie **1.0.0 sau o versiune ulterioară** (lecția a fost rulată cu azd 1.40.2 și extensia 1.3.1), și
   **Python 3.12 sau o versiune ulterioară**.
5. **Notă privind costurile.** Agenții vocali sunt facturați pentru intrarea și ieșirea modelului în timp real (jetoane audio), recunoașterea
   vocală pentru transcriere și orice funcții de telefonie sau avatar pe care le adaugi. O conversație scurtă de test
   costă câțiva cenți; menținerea unei sesiuni deschise nu. Consultă
   [Prețurile pentru agenții vocali](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Configurează Python din folderul lecției:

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

## 1. Agent vocal sau agent textual?

Un **agent vocal** este un agent Foundry al cărui runtime este o **sesiune vocală în timp real** în loc de o
cerere și un răspuns. Sunetul circulă în ambele direcții printr-o singură conexiune deschisă. Foundry gestionează
sesiunea prin **Voice Live**, serviciul care se ocupă de recunoașterea vocală, **gestionarea turelor** (adică stabilirea
momentului în care ai terminat de vorbit), modelul și sinteza vocală.

| | Agent textual (Lecția 2) | Agent vocal |
|---|---|---|
| Intrare și ieșire | Text, o cerere și un răspuns | Audio transmis în flux în ambele direcții (funcționează și cu text) |
| Conexiune | HTTPS (Responses API) | Un WebSocket pentru fiecare conversație |
| Cine decide când se încheie o tură | Tu (trimiți un mesaj) | Serviciul (detectarea turelor) |
| Poate utilizatorul să întrerupă? | Nu | Da (întrerupere în timpul redării) |
| Testare cu `azd ai agent invoke` | Da | **Nu.** Nu este un client vocal. Folosește mediul de testare sau un client Voice Live, precum cel din această lecție |
| Modul de interacțiune | Modificabil | **Fixat la creare.** Pentru a schimba, creează un alt agent |

Există două **arhitecturi** . Serviciul alege una în funcție de modelul selectat:

| Arhitectură | Flux | Alege-o când |
|---|---|---|
| **Vocală nativă, de la vorbire la vorbire** (model în timp real) | audio la intrare, model, audio la ieșire | Vrei o conversație cât mai naturală, cu latență minimă. Această lecție o folosește |
| **În cascadă** | recunoaștere vocală, model textual, sinteză vocală | Ai nevoie de un model textual, de control complet asupra transcrierii sau vocilor Azure și accepți o latență mai mare |

## 2. Gestionat sau wrapper găzduit?

| Opțiune | Unde rulează logica ta | Stare | Folosește-o când |
|---|---|---|---|
| **Agent vocal gestionat** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Fără cod, fără container, **fără implementarea propriului model** | GA | Sunt suficiente instrucțiunile și instrumentele. **Această lecție** |
| Agent vocal gestionat cu propriul model (`modelType: self_deployed`) | Foundry, pe o implementare creată de tine | GA | Trebuie să-ți folosești propria implementare (cotă, conformitate, model textual în cascadă) |
| **Wrapper vocal găzduit** (`conversationEngine: { type: hosted_agent }`) | Agentul tău găzduit ([Lecția 4](../lesson-4-agentdeployment/README.md)) generează textul răspunsului; un wrapper vocal adaugă vorbirea | Consultă articolul Learn: unele părți sunt marcate ca versiune preliminară | Logica ta necesită cod personalizat, de exemplu un cadru de lucru sau acces la date private |

Ambele opțiuni gestionate oferă aceeași experiență de client. Wrapperul găzduit adaugă două servicii într-un singur
`azure.yaml` (ținta găzduită și un wrapper vocal care o indică folosind `conversationEngine`). Această lecție
nu îl implementează; începe cu
[tutorialul Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Setările care modelează o conversație

| Setare | Rol | În această lecție |
|---|---|---|
| **Model** (`model.id`) | Modelul vocal în timp real. Cu `modelType: managed`, **serviciul** îl găzduiește | `gpt-realtime-2.1` |
| **Voce** (`voice`sau `audio.output.voice`) | Cum sună agentul. Voci Azure standard, precum `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Detectarea turelor** (`audio.input.turnDetection`) | Momentul în care apelantul a terminat de vorbit. Activată implicit. Tipurile includ `server_vad` (bazată pe perioade de liniște), `semantic_vad` și tipurile semantice Azure | Implicit |
| **Transcriere** (`audio.input.transcription`) | Textul spus de apelant, pentru jurnale și afișare. Un *nume de model* precum `azure-speech`, nu o implementare | Implicit |
| **Salut** (`greeting`) | Ce spune agentul la începerea unei sesiuni | Un șablon |
| **Instrucțiuni** | Solicitările vocale sunt scurte: personalitate, context („într-un apel”), ton, obiectiv, limite de siguranță | Consultă `azure.yaml` |
| **Instrumente** (`tools`) | Funcții pe care le poate apela agentul. Clientul tău execută un `function` instrument și returnează rezultatul | `get_onboarding_checklist` |
| **Format audio** | 24 kHz, PCM mono pe 16 biți, implicit | La fel |

Deschide `azure.yaml` în acest folder. Tot ce ai configurat mai sus este un singur bloc de servicii, fără cod.
Learn prezintă lista completă de câmpuri avansate
[Configurarea unui agent vocal](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Alege modelul având deschis calendarul de retragere.** Modelele în timp real sunt retrase conform unui
> calendar publicat. La 10 decembrie 2026, Learn indica `gpt-realtime` (2025-08-28) cu retragerea programată pentru 2 martie 2027 (înlocuitor
> `gpt-realtime-2.1`), `gpt-realtime-mini` la 15 iunie 2027 (înlocuitor `gpt-realtime-2.1-mini`) și
> `gpt-live-1` la 10 septembrie 2027 (înlocuitor `gpt-live-1.1`). Pagina de `azd` ajutor încă îl afișează
> `gpt-realtime` ca implicit, așa că această lecție îl setează `gpt-realtime-2.1` explicit. Consultă
> [calendarul de retragere a modelelor](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> înainte de a crea. Politica cursului privind `gpt-5.1` agenții textuali nu se aplică modelelor în timp real. Acestea
> sunt familii de modele distincte, cu propriile date.

## 4. Creează și implementează agentul vocal

`azd ai agent init --kind prompt-voice` creează automat manifestul. Acest depozit include deja
rezultatul cu instrucțiunile, salutul și instrumentul Dev Buddy, așa că poți omite `init` și poți folosi `azure.yaml` așa cum este.
Pentru a vedea ce `init` generează, rulează comanda într-un folder temporar gol:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Comanda scrie `kind: prompt-voice`, `modelType: managed`, `model.id` și `voice`. Opțiunea `--voice`
este destinată doar **agenților vocali** noi: pentru a schimba vocea ulterior, editează `azure.yaml`. Reține că `init` pentru un
proiect existent scrie și punctul final al proiectului în `azure.yaml`. Nu comite acel fișier dacă include punctul final
real.

Pentru a implementa agentul din această lecție, copiază `azure.yaml` într-un folder gol, apoi rulează `azd ai agent init`
și alege proiectul sau indică un proiect existent. Pașii de mai jos presupun că te afli într-un
folder al cărui fișier `azure.yaml` definește serviciul `dev-onboarding-voice` și un mediu azd:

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

`azd provision` este necesar numai dacă proiectul nu există încă; dacă reutilizezi un proiect existent,
omite-l. În rezultatul cu punctul final, caută `endpoints.voice` care se termină în `/endpoint/protocols/voice?api-version=v1`.
Aceasta este adresa WebSocket a protocolului vocal.

## 5. Conectează-te din Python fără microfon

`voice_client.py` deschide un WebSocket Voice Live către agentul tău folosind SDK-ul Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) și propriile tale date de autentificare
(`DefaultAzureCredential`). Necesită numai punctul final al proiectului și numele agentului:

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

Clientul afișează salutul, trimite întrebarea ta, răspunde local la orice apel de instrument și afișează transcrierea,
cantitatea de audio primită, timpul până la primul fragment audio și tipurile de evenimente primite. Pentru a-l face să audă o
întrebare înregistrată ca și cum ar veni de la un microfon, furnizează un fișier WAV mono de 24 kHz și 16 biți cu `--wav question.wav`; clientul
îl transmite în flux la viteză reală, apoi adaugă o secundă de liniște pentru ca detectarea turelor să observe că te-ai oprit.

### Fluxul evenimentelor

Nu trebuie să memorezi protocolul, dar cunoașterea ordinii te ajută la depanare:

| Pas | Eveniment (de la server la client, dacă nu se specifică altfel) | Semnificație |
|---|---|---|
| 1 | `session.created`, `session.updated` | Sesiunea s-a deschis cu setările agentului tău |
| 2 | `response.created`, apoi `response.output_audio.delta` și `response.output_audio_transcript.*` | Se redă salutul |
| 3 | `conversation.item.create` și `response.create` (de la client la server) | Trimiți o tură textuală. Pentru audio, trimiți `input_audio_buffer.append` în schimb |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Detectarea turelor a observat că ai început și ai terminat de vorbit (numai pentru audio) |
| 5 | `conversation.item.input_audio_transcription.completed` | Textul celor spuse de tine |
| 6 | `response.function_call_arguments.done` | Agentul solicită instrumentul tău. Răspunzi cu un element `function_call_output` și un `response.create` |
| 7 | `response.output_audio.delta` (multiplu), `response.output_audio_transcript.done` | Răspunsul rostit, în fragmente mici pe care le redai pe măsură ce sosesc |
| 8 | `response.done` | Tura s-a încheiat. `status` este `completed`, sau indică motivul pentru care nu s-a încheiat |

Totul este text JSON pe un singur WebSocket; sunetul este codificat base64 în `delta`. Într-un browser ați folosi
aceleași evenimente, motiv pentru care SDK-ul le expune ca obiecte tipizate.

## 6. Opțional: folosiți un microfon

`voice_mic.py` transmite sunetul de la microfon către agent și redă răspunsul, cu posibilitatea de a-l întrerupe (când vorbiți,
sunetul aflat în coadă este eliminat). Folosiți căști, astfel încât agentul să nu se audă pe sine.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Acest pas este **opțional și nu a fost validat** în acest curs: mașina de testare nu avea hardware audio. Dacă
> nu funcționează corect, testați același agent în mediul de testare din portalul Foundry (**Creați > agenți >** agentul dvs. **> Deschideți
> în mediul de testare**) pentru a distinge o problemă a clientului de una a agentului.

## 7. Latență, cost, regiuni și securitate

- **Latență.** O conversație naturală necesită ca primul sunet să sosească cu mult sub o secundă. Clientul afișează
  *timpul până la primul sunet*. Apelurile către instrumente sporesc acest timp, așa că mențineți instrumentele rapide și folosiți un răspuns intermediar (un scurt
  „o clipă”) pentru cele lente. O arhitectură în cascadă adaugă o etapă de procesare pentru fiecare componentă.
- **Cost.** Costurile depind de tokenurile audio și de serviciile de vorbire, așa că și o sesiune lungă fără sunet tot
  costă. Închideți sesiunile de care nu mai aveți nevoie. Evenimentul `response.done` poate include un cost estimat pe care
  clientul îl afișează. Considerați-l o estimare, nu o factură.
- **Regiuni și modele.** Disponibilitatea depinde de regiunea proiectului, de model, de voce și de abonament.
  Verificați pagina **Modele** din portal, nu doar această lecție.
- **Securitate.** Nu includeți niciodată chei sau tokenuri într-o pagină web sau într-o aplicație mobilă. Clientul Python se autentifică folosind
  identitatea dvs. Microsoft Entra ID. O aplicație de browser ar trebui să obțină o acreditare cu durată scurtă de la **propriul
  serviciu back-end**, care deține identitatea și rolul Foundry User. Nu înregistrați audio sau transcrieri integrale:
  vocea poate identifica o persoană, motiv pentru care `.gitignore` exclude `*.wav`.
- **Măsuri de protecție.** Menționați în instrucțiuni că agentul nu trebuie să ceară parole sau tokenuri, așa cum fac instrucțiunile din
  această lecție, și adăugați o politică de siguranță a conținutului, ca în [Lecția 5](../lesson-5-hosted-agents-production/README.md).

## 8. Curățare

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Adăugați `--force` deoarece altfel un agent cu sesiuni active sau recente nu va fi șters. Ștergeți fișierele locale.
`reply.wav` Dacă `azd` ați creat un proiect dedicat pentru dvs., `azd down` șterge **întregul
grup de resurse**: nu rulați niciodată comanda într-un proiect pe care îl partajați.

## Depanare

| Simptom | Cauză | Soluție |
|---|---|---|
| `azd ai agent invoke` indică faptul că nu poate începe o conversație vocală | Agenții vocali nu sunt agenți textuali | Folosiți `voice_client.py` sau mediul de testare |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Variabila lipsește | Setați-o la punctul final al proiectului (cu `/api/projects/<project>`) |
| `Could not get an access token` | Nu sunteți autentificat | Rulați `az login` |
| `403` sau apare o eroare de permisiuni la conectare | Rolul lipsește | Solicitați rolul **Foundry User** pentru proiect |
| Modelul sau vocea este respinsă la implementare | Nu este disponibil(ă) în regiunea dvs. | Alegeți un alt model sau o altă voce pe pagina **Modele** din portal sau alegeți altă regiune |
| `needs 24 kHz, 16-bit, mono PCM` | Format WAV incorect | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agentul termină fără sunet | Modalitatea de ieșire audio a fost eliminată | Păstrați `outputModalities` ca valoare implicită sau includeți `audio` |
| Nu există o transcriere a ceea ce ați spus | Transcrierea este dezactivată | Setați `audio.input.transcription.model` la `azure-speech` |
| Agentul continuă să-și răspundă singur | Difuzoarele transmit sunetul către microfon | Purtați căști |
| `Timed out waiting for the agent` | Instrument lent sau capacitate insuficientă | Măriți `--timeout`, verificați instrumentul |

## Ce a fost validat

Verificat în timp real, cu `azure-ai-projects` 2.11.0 și modelul gestionat `gpt-realtime-2.1` (nu a fost necesară nicio implementare de model
proprie):

- **`azd ai agent init`** cu `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  a produs structura manifestului folosită aici (`modelType: managed`, `model.id`la nivel superior `voice`). Acesta scrie
  punctul final real al proiectului dvs. în fișierul generat `azure.yaml`, așa că nu includeți acel fișier în commit.
- **`azd deploy`** a acceptat manifestul și a ajuns la „Deploying voice agent”, dar pe mașina de testare
  a eșuat de trei ori cu `AzureDeveloperCLICredential: exit status 1`: o solicitare lentă de `az` token a depășit
  limita scurtă de timp pentru autentificare a azd. În schimb, am creat aceeași versiune a agentului cu SDK-ul Python,
  (`agents.create_version` cu același model, aceleași instrucțiuni, același salut și același instrument). Dacă întâlniți această eroare,
  încălziți conexiunea cu `az account get-access-token`, apoi reîncercați. Acest curs nu a confirmat o implementare azd reușită.
- **`--text "What should I do on day two?"`**: salutul a sosit ca sunet (după aproximativ 9 s), agentul a apelat
  `get_onboarding_checklist` cu `{"day": 2}`, a citit cele trei elemente și a transmis aproximativ 14 s de sunet
  cu o transcriere. Timpul până la primul sunet a fost de 0,78 s, incluzând apelul instrumentului. Aproximativ 120 de evenimente, în principal
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` și `response.output_item.added`. Serviciul a raportat aproximativ
  0,013 USD pentru tură (o estimare).
- **`--wav`** cu un fișier mono de 24 kHz transmis în timp real: agentul a răspuns și a apelat instrumentul
  (primul sunet a sosit după 1,5 s), dar clientul a afișat `Heard: (nothing)`, așa că nu a fost returnată nicio transcriere a intrării în
  acea rulare. Considerați neconfirmată transcrierea propriului discurs.
- Curățare: agentul a fost șters cu force, iar o listare efectuată ulterior nu a indicat niciun agent rămas.

## Surse

- [Ghid de pornire rapidă: creați un agent prompt vocal](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Configurați un agent vocal](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenți în Microsoft Foundry (agenți vocali, funcționalități GA și de previzualizare)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Implementați un agent vocal găzduit](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Prețuri pentru agenții vocali](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Regiuni și limite acceptate](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Calendarul retragerii modelelor](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Pașii următori

- Înapoi la [Lecția 2: creați agenți](../lesson-2-agent-development/README.md).
- În continuare, [Lecția 12: monitorizați agenții în producție](../lesson-12-production-monitoring/README.md). Graficele vocale
  precum latența conexiunii necesită Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->