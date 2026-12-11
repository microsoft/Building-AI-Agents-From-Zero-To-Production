# Lecția 11: Oferă-i agentului tău o voce cu agenții vocali Foundry

> **Stare (verificat în Microsoft Learn la 10 decembrie 2026).** Microsoft Foundry **agenții vocali sunt
> disponibili în general (GA)**. Câteva componente conexe sunt încă în **previzualizare**: agenții vocali GPT-Live
> (`sub_protocol: live`), modelul `microsoft-realtime-flash-1` , legăturile SIP, campaniile de telefonie,
> livrarea după apel, subagenții inline și WebRTC. Această lecție folosește doar calea GA și marchează fiecare
> componentă în previzualizare. *Previzualizare* înseamnă că nu există un acord privind nivelul serviciilor, funcțiile se pot schimba, iar Microsoft nu
> recomandă utilizarea în producție.

> **Ce este validat.** Rulat live la 10 decembrie 2026 pe un proiect Foundry temporar:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), crearea agentului vocal gestionat
> și `voice_client.py` cu `--text` și `--wav` (salutul, apelul instrumentului, transcrierea și sunetul
> returnate). **Nerulat:** `azd deploy` până la finalizare (vezi ultima secțiune), clientul cu microfon, calea wrapperului găzduit și playground-ul. Testele offline rulează în CI fără un cont Azure.
> nu este rulat până la capăt

În [Lecția 2](../lesson-2-agent-development/README.md) ai construit agenți textuali. Mulți utilizatori reali nu
vor să tasteze: vor să vorbească fără să folosească mâinile și să audă un răspuns în mai puțin de o secundă. Un **agent vocal**
face exact asta. În această lecție creezi unul cu o singură `azd` comandă, îl implementezi și porți o
conversație cu el din Python **fără microfon**.

## Ce vei învăța

- Cum diferă un agent vocal de agenții textuali pe care i-ai construit înainte.
- Cele două moduri de a rula unul: **gestionat** (Foundry găzduiește totul) sau un **wrapper găzduit** (codul tău
  generează răspunsurile).
- Ce fac setările pentru modelul în timp real, voce, detectarea turelor și transcriere.
- Cum se conectează un client prin WebSocket și ordinea evenimentelor pe care le observi într-o conversație.
- Cum să testezi cu text introdus sau un fișier audio înregistrat și (opțional) cu un microfon.
- Noțiuni de bază despre latență, cost, regiune și securitate.

## Cerințe preliminare

1. [Lecția 2](../lesson-2-agent-development/README.md) (știi ce sunt un agent, instrucțiunile și un instrument).
2. Un proiect Microsoft Foundry într-o regiune în care sunt disponibili agenți vocali (vezi
   [regiunile acceptate](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   și pagina **Modele** a proiectului tău).
3. Rolul **Utilizator Foundry** în proiect (îți permite să creezi și să apelezi agenți).
4. Azure CLI autentificat (`az login`), **Azure Developer CLI (`azd`) 1.37.0 sau o versiune ulterioară** cu
   `azure.ai.agents` extensia **1.0.0 sau o versiune ulterioară** (lecția a fost rulată cu azd 1.40.2 și extensia 1.3.1), și
   **Python 3.12 sau o versiune ulterioară**.
5. **Notă privind costurile.** Agenții vocali sunt facturați pentru intrările și ieșirile modelului în timp real, (jetoanele audio), recunoașterea
   vocală pentru transcriere și orice funcții de telefonie sau avatar pe care le adaugi. O conversație scurtă de test
   costă câțiva cenți; menținerea unei sesiuni deschise nu. Vezi
   [Prețuri pentru agenții vocali](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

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

Un **agent vocal** este un agent Foundry al cărui runtime este o sesiune live **vorbire-la-vorbire** în loc de o
cerere și răspuns. Sunetul circulă în ambele direcții printr-o singură conexiune deschisă. Foundry gestionează
sesiunea prin **Voice Live**, serviciul care gestionează recunoașterea vocală, **gestionarea turelor** (adică detectarea
momentului în care ai terminat de vorbit), modelul și sinteza vocală.

| | Agent textual (Lecția 2) | Agent vocal |
|---|---|---|
| Intrare și ieșire | Text, o cerere și un răspuns | Streaming audio în ambele direcții (funcționează și textul) |
| Conexiune | HTTPS (Responses API) | Un WebSocket pentru fiecare conversație |
| Cine decide când se încheie o tură | Tu (trimiți un mesaj) | Serviciul (detectarea turelor) |
| Poate utilizatorul să întrerupă? | Nu | Da (intervenire peste vorbitor) |
| Testează cu `azd ai agent invoke` | Da | **Nu.** Nu este un client vocal. Folosește playground-ul sau un client Voice Live, precum cel din această lecție |
| Modul de interacțiune | Modificabil | **Fixat la creare.** Pentru a-l schimba, creează un alt agent |

Două **arhitecturi** sunt disponibile. Serviciul o alege pe baza modelului selectat:

| Arhitectură | Flux | Alege-o când |
|---|---|---|
| **Vorbire-la-vorbire nativă** (model în timp real) | intrare audio, model, ieșire audio | Vrei cea mai naturală conversație, cu latență minimă. Această lecție o folosește |
| **În cascadă** | recunoaștere vocală, model textual, sinteză vocală | Ai nevoie de un model textual, de control complet asupra transcrierii sau a vocilor Azure și accepți o latență mai mare |

## 2. Agent gestionat sau wrapper găzduit?

| Opțiune | Ce rulează logica | Stare | Folosește-o când |
|---|---|---|---|
| **Agent vocal gestionat** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Fără cod, fără container, **fără propria implementare de model** | GA | Instrucțiunile și instrumentele sunt suficiente. **Această lecție** |
| Agent vocal gestionat cu propriul model (`modelType: self_deployed`) | Foundry, pe o implementare pe care ai creat-o | GA | Trebuie să folosești propria implementare (cotă, conformitate, un model textual în cascadă) |
| **Wrapper vocal găzduit** (`conversationEngine: { type: hosted_agent }`) | Agentul tău găzduit ([Lecția 4](../lesson-4-agentdeployment/README.md)) generează textul răspunsului; un wrapper vocal adaugă vorbirea | Verifică articolul Learn: unele părți sunt marcate ca previzualizare | Logica ta necesită cod personalizat, cum ar fi un framework sau acces la date private |

Ambele opțiuni gestionate oferă aceeași experiență pentru client. Wrapperul găzduit adaugă două servicii într-unul singur:
`azure.yaml` (ținta găzduită și un wrapper vocal care indică spre aceasta cu `conversationEngine`). Această lecție
nu îl implementează; pornește de la
[tutorialul Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Setările care modelează o conversație

| Setare | Ce face | În această lecție |
|---|---|---|
| **Model** (`model.id`) | Modelul vocal în timp real. Cu `modelType: managed`, **serviciul** îl găzduiește | `gpt-realtime-2.1` |
| **Voce** (`voice`sau `audio.output.voice`) | Cum sună agentul. Voci Azure standard, precum `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Detectarea turelor** (`audio.input.turnDetection`) | Când a terminat apelantul de vorbit. Activată în mod implicit. Tipurile includ `server_vad` (bazată pe pauza de tăcere), `semantic_vad` și tipurile semantice Azure | Implicit |
| **Transcriere** (`audio.input.transcription`) | Textul rostit de apelant, pentru jurnale și afișare. Un *nume* de model, precum `azure-speech`, nu o implementare | Implicit |
| **Salut** (`greeting`) | Ce spune agentul la începutul unei sesiuni | Un șablon |
| **Instrucțiuni** | Indicațiile vocale sunt scurte: personalitate, context („într-un apel”), ton, obiectiv, limite | Vezi `azure.yaml` |
| **Instrumente** (`tools`) | Funcții pe care agentul le poate apela. Clientul tău execută un `function` instrument și returnează rezultatul | `get_onboarding_checklist` |
| **Format audio** | PCM mono, 24 kHz, 16 biți în mod implicit | La fel |

Deschide `azure.yaml` în acest folder. Tot ce ai configurat mai sus se află într-un singur bloc de serviciu, fără cod.
Learn descrie lista completă de câmpuri avansate
[Configurarea unui agent vocal](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Alege modelul având deschis calendarul de retragere.** Modelele în timp real sunt retrase conform unui
> calendar publicat. La 10 decembrie 2026, Learn indica `gpt-realtime` (2025-08-28) cu retragere la 2 martie 2027 (înlocuitor
> `gpt-realtime-2.1`), `gpt-realtime-mini` la 15 iunie 2027 (înlocuitor `gpt-realtime-2.1-mini`) și
> `gpt-live-1` la 10 septembrie 2027 (înlocuitor `gpt-live-1.1`). Documentația `azd` încă îl afișează
> `gpt-realtime` ca valoare implicită, așa că această lecție îl configurează `gpt-realtime-2.1` explicit. Verifică
> [calendarul de retragere a modelelor](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> înainte de a construi. Politica cursului `gpt-5.1` pentru agenții textuali nu se aplică modelelor în timp real. Acestea
> sunt familii de modele separate, cu propriile date.

## 4. Creează și implementează agentul vocal

`azd ai agent init --kind prompt-voice` creează manifestul pentru tine. Acest depozit include deja
rezultatul cu instrucțiunile, salutul și instrumentul lui Dev Buddy, astfel încât poți omite `init` și îl poți folosi `azure.yaml` ca atare.
Pentru a vedea ce `init` generează, rulează-l într-un folder temporar gol:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Comanda scrie `kind: prompt-voice`, `modelType: managed`, `model.id` și `voice`. Indicatorul `--voice`
este doar pentru agenți vocali **noi** : pentru a schimba ulterior o voce, editează `azure.yaml`. Reține că `init` pe un
proiect existent scrie și punctul final al proiectului în `azure.yaml`. Nu confirma în depozit acel fișier dacă include punctul final
real.

Pentru a implementa agentul din această lecție, copiază `azure.yaml` într-un folder gol, apoi rulează `azd ai agent init`
și alege proiectul sau indică un proiect pe care îl ai deja. Pașii de mai jos presupun că te afli într-un
folder al cărui `azure.yaml` fișier definește `dev-onboarding-voice` serviciul și un mediu azd:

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

`azd provision` este necesar doar când proiectul încă nu există; dacă refolosești un proiect existent,
omite-l. În rezultatul care afișează punctul final, caută valoarea `endpoints.voice` care se termină în `/endpoint/protocols/voice?api-version=v1`.
Aceasta este adresa WebSocket a protocolului vocal.

## 5. Conectează-te din Python fără microfon

`voice_client.py` deschide un WebSocket Voice Live către agentul tău, folosind SDK-ul Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) și propria autentificare
(`DefaultAzureCredential`). Sunt necesare doar punctul final al proiectului și numele agentului:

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

Clientul afișează salutul, rulează întrebarea ta, răspunde local la orice apel al unui instrument și afișează transcrierea,
cantitatea de sunet primită, timpul până la primul sunet și tipurile de evenimente primite. Pentru a-i transmite o
întrebare înregistrată ca și cum ar veni de la un microfon, trimite un fișier WAV mono, 24 kHz, 16 biți, cu `--wav question.wav`; clientul
îl transmite în timp real, apoi adaugă o secundă de tăcere, astfel încât detectarea turelor să observe că te-ai oprit.

### Fluxul evenimentelor

Nu trebuie să memorezi protocolul, dar cunoașterea ordinii te ajută la depanare:

| Pas | Eveniment (de la server la client, dacă nu se specifică altfel) | Semnificație |
|---|---|---|
| 1 | `session.created`, `session.updated` | Sesiunea s-a deschis cu setările agentului tău |
| 2 | `response.created`, apoi `response.output_audio.delta` și `response.output_audio_transcript.*` | Se redă salutul |
| 3 | `conversation.item.create` și `response.create` (de la client la server) | Trimiți o tură text. Pentru audio, trimiți `input_audio_buffer.append` în schimb |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Detectarea turelor a observat când ai început și ai terminat de vorbit (doar audio) |
| 5 | `conversation.item.input_audio_transcription.completed` | Textul a ceea ce ai spus |
| 6 | `response.function_call_arguments.done` | Agentul vrea să-ți folosească instrumentul. Răspunzi cu un element `function_call_output` și `response.create` |
| 7 | `response.output_audio.delta` (mai multe), `response.output_audio_transcript.done` | Răspunsul rostit, în fragmente mici pe care le redai pe măsură ce sosesc |
| 8 | `response.done` | Tura s-a încheiat. `status` este `completed`, sau indică motivul pentru care nu |

Totul este text JSON pe un singur WebSocket; audio-ul este codificat în base64 în interiorul `delta`. Într-un browser ai folosi
aceleași evenimente, motiv pentru care SDK-ul le expune ca obiecte tipizate.

## 6. Opțional: folosește un microfon

`voice_mic.py` transmite sunetul de la microfon către agent și redă răspunsul, permițând întreruperea (atunci când vorbești;
sunetul aflat în coadă este eliminat). Folosește o cască, astfel încât agentul să nu se audă pe sine.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Acest pas este **opțional și nu a fost validat** în acest curs: mașina de test nu avea echipament audio. Dacă
> nu funcționează corect, testează același agent în mediul de testare din portalul Foundry (**Creați > Agenți >** agentul **> Deschideți
> în mediul de testare**) pentru a distinge o problemă a clientului de una a agentului.

## 7. Latență, costuri, regiuni și securitate

- **Latență.** O conversație naturală necesită ca primul sunet să fie redat în mult mai puțin de o secundă. Clientul afișează
  *timpul până la primul sunet*. Apelurile instrumentelor se adaugă la acest timp, așa că menține instrumentele rapide și folosește un răspuns intermediar (scurt, de tipul
  „un moment”) pentru cele lente. O arhitectură în cascadă adaugă o etapă suplimentară pentru fiecare pas.
- **Cost.** Costurile se bazează pe tokenurile audio și pe serviciile de recunoaștere și sinteză vocală, așa că și o sesiune lungă fără sunet
  costă. Închide sesiunile de care nu mai ai nevoie. Evenimentul `response.done` poate include un cost estimat, pe care
  clientul îl afișează. Consideră-l o estimare, nu o factură.
- **Regiuni și modele.** Disponibilitatea depinde de regiunea proiectului, de model, de voce și de abonament.
  Verifică pagina **Modele** din portal, nu doar această lecție.
- **Securitate.** Nu include niciodată chei sau tokenuri într-o pagină web sau într-o aplicație mobilă. Clientul Python se autentifică folosind
  identitatea ta Microsoft Entra ID. O aplicație de browser ar trebui să obțină o acreditare cu durată scurtă de la **propriul
  server**, care deține identitatea și rolul Foundry User. Nu înregistra jurnale cu înregistrări audio complete sau transcrieri: o
  voce poate identifica o persoană, motiv pentru care `.gitignore` exclude `*.wav`.
- **Măsuri de protecție.** Precizează în instrucțiuni că agentul nu trebuie să solicite parole sau tokenuri, așa cum fac instrucțiunile din
  această lecție, și adaugă o politică de siguranță a conținutului, ca în [Lecția 5](../lesson-5-hosted-agents-production/README.md).

## 8. Curățare

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Adaugă `--force` deoarece, în caz contrar, agentul nu va fi șters dacă are sesiuni active sau recente. Șterge fișierele locale. Dacă
`reply.wav` a `azd` creat pentru tine un proiect dedicat, `azd down` șterge **întregul grup
de resurse**: nu o rula niciodată împotriva unui proiect pe care îl folosești în comun.

## Depanare

| Simptom | Cauză | Remediere |
|---|---|---|
| `azd ai agent invoke` indică faptul că nu poate începe o conversație vocală | Agenții vocali nu sunt agenți text | Folosește `voice_client.py` sau mediul de testare |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Variabila lipsește | Seteaz-o la punctul final al proiectului (cu `/api/projects/<project>`) |
| `Could not get an access token` | Nu ești autentificat | Rulează `az login` |
| `403` sau apare o eroare de permisiune la conectare | Rolul lipsește | Solicită rolul **Foundry User** pentru proiect |
| Modelul sau vocea este respinsă la implementare | Nu este disponibil(ă) în regiunea ta | Alege alt model sau altă voce din pagina **Modele** a portalului sau alege altă regiune |
| `needs 24 kHz, 16-bit, mono PCM` | Format WAV incorect | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agentul se încheie fără sunet | Modalitatea de ieșire audio a fost eliminată | Păstrează `outputModalities` ca valoare implicită sau include `audio` |
| Nu există o transcriere a ceea ce ai spus | Transcrierea este dezactivată | Setează `audio.input.transcription.model` la `azure-speech` |
| Agentul continuă să-și răspundă singur | Difuzoarele transmit sunetul la microfon | Poartă o cască |
| `Timed out waiting for the agent` | Instrument lent sau capacitate insuficientă | Mărește `--timeout`, verifică instrumentul |

## Ce a fost validat

Verificat în timp real, cu `azure-ai-projects` 2.11.0 și modelul gestionat `gpt-realtime-2.1` (nu a fost necesară nicio implementare de model
propriu):

- **`azd ai agent init`** cu `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  a produs structura manifestului folosită aici (`modelType: managed`, `model.id`, la nivel superior `voice`). Scrie
  punctul final real al proiectului tău în fișierul generat `azure.yaml`, așa că nu include acel fișier în controlul versiunilor.
- **`azd deploy`** a acceptat manifestul și a ajuns la „Se implementează agentul vocal”, dar pe mașina de test
  a eșuat de trei ori cu `AzureDeveloperCLICredential: exit status 1`: o solicitare lentă de `az` token a depășit
  limita scurtă de timp pentru autentificare a azd. Am creat în schimb aceeași versiune de agent cu SDK-ul Python
  (`agents.create_version` folosind același model, aceleași instrucțiuni, același salut și același instrument). Dacă întâmpini această eroare,
  încălzește conexiunea cu `az account get-access-token`, apoi încearcă din nou. Acest curs nu a confirmat o implementare azd reușită.
- **`--text "What should I do on day two?"`**: salutul a fost redat ca audio (după aproximativ 9 s), agentul a apelat
  `get_onboarding_checklist` cu `{"day": 2}`, a citit cele trei elemente și a transmis aproximativ 14 s de audio
  împreună cu o transcriere. Timpul până la primul sunet a fost de 0,78 s, inclusiv apelul instrumentului. Aproximativ 120 de evenimente, în principal
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` și `response.output_item.added`. Serviciul a raportat aproximativ
  0,013 USD pentru interacțiune (o estimare).
- **`--wav`** cu un fișier mono de 24 kHz transmis în timp real: agentul a răspuns și a apelat instrumentul
  (primul sunet a fost redat după 1,5 s), dar clientul a afișat `Heard: (nothing)`, așa că nu a fost returnată nicio transcriere a sunetului de intrare
  în acea rulare. Consideră neconfirmată transcrierea propriului tău discurs.
- Curățare: agentul a fost șters cu force, iar o listare ulterioară nu a indicat niciun agent rămas.

## Surse

- [Ghid de pornire rapidă: Crearea unui agent prompt vocal](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Configurarea unui agent vocal](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenți în Microsoft Foundry (agenți vocali, funcții disponibile în general și în previzualizare)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Implementarea unui agent vocal găzduit](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Prețuri pentru agenții vocali](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Regiuni și limite acceptate](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Calendarul retragerii modelelor](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Pașii următori

- Înapoi la [Lecția 2: crearea agenților](../lesson-2-agent-development/README.md).
- În continuare, [Lecția 12: monitorizarea agenților în producție](../lesson-12-production-monitoring/README.md). Diagramele de voce
  precum cele pentru latența conexiunii necesită Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->