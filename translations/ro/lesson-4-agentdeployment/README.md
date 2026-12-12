# Lecția 4: Implementarea agenților găzduiți în Microsoft Foundry + ChatKit

Această lecție demonstrează cum să implementezi un agent care utilizează instrumente în Microsoft Foundry ca agent găzduit și cum să creezi un frontend bazat pe ChatKit pentru a interacționa cu acesta.

## Arhitectură

Agentul găzduit este un **singur `DevOnboardingAgent`** (care rulează pe `gpt-5.1`) și răspunde la întrebări despre integrarea dezvoltatorilor folosind două instrumente găzduite: un instrument **File Search** pentru magazinul vectorial al directorului angajaților și instrumentul **Microsoft Learn MCP** Un frontend React ChatKit comunică cu un backend FastAPI, care apelează agentul prin intermediul **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## Cerințe preliminare

1. **proiect Microsoft Foundry** într-o regiune care acceptă agenții găzduiți și instrumentele pe care le folosiți
   (Exemplul cursului folosește regiunea North Central US; verificați [disponibilitatea curentă](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** autentificat (`az login`)
3. **Azure Developer CLI** (`azd`) cu extensia Microsoft Foundry pentru implementarea recomandată
4. **Python 3.13** pentru mediul de execuție găzduit (ChatKit acceptă și Python 3.12), iar **Node.js 22.12+** pentru Vite
5. O `gpt-5.1` implementare și un magazin vectorial al directorului angajaților **în același proiect**. Folosiți [scriptul de configurare a magazinului vectorial al cursului](../../../setup_vector_store.py) dacă este necesar.
6. Rolul **Foundry Project Manager** pentru implementare și accesul corespunzător la model și instrumente pentru identitatea agentului. Consultați [permisiunile pentru agenții găzduiți](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Pornire rapidă

> **De ce un agent găzduit?** Un agent bazat pe prompturi permite Foundry să ruleze o configurație formată din model, instrucțiuni
> și instrumente acceptate; un agent găzduit rulează propriul cod și propriul cadru de lucru.
> Acest curs păstrează controlul asupra orchestrării, dependențelor și transferurilor viitoare din Microsoft Agent Framework
> în timp ce Foundry gestionează găzduirea.
> Implementarea de mai jos începe cu un singur agent de integrare care utilizează un instrument, nu cu fluxul de lucru complet cu mai mulți agenți
> din lecțiile 2–3.
> Recitiți [Alegerea unui tip de agent în lecția 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> înainte de a alege un mediu de execuție pentru propriul scenariu.

### 1. Configurarea variabilelor de mediu

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Implementarea agentului găzduit

**Opțiunea A: Implementarea codului sursă cu `azd` (recomandată; nu este necesar Docker sau un registru).** Începeți în
`lesson-4-agentdeployment`. Manifestul folosește proiectul și modelul existente; nu configurați
un proiect nou doar pentru a rula acest exemplu. Cu `azd` 1.40.2 și extensia `azure.ai.agents` 1.3.1
, un șablon Python non-interactiv folosește implicit implementarea codului. În acest caz, șablonul
o selectează deja: `codeConfiguration` specifică Python 3.13 și `main.py`. `azd deploy` încarcă
codul sursă pentru o compilare la distanță; nu **construiește** Dockerfile-ul alăturat. Serviciul
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) exclude mediul virtual, `.env` fișierele
și alte artefacte locale din încărcare. Implementările și invocările pot genera costuri.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

Folosiți un director-țintă nou pentru `init`; rulați comenzile ulterioare `azd` și modificați agentul în copia
inițializată. Folosiți ID-ul resursei proiectului **pentru** , nu `--project-id`punctul său final API HTTPS.
Implementarea citește `azd` mediul, **nu** lecția `.env`. Foundry injectează valorile pentru model și magazinul vectorial furnizate de manifest. Așteptați până când versiunea dvs. raportează starea `FOUNDRY_PROJECT_ENDPOINT`;
activă;
**apoi setați**, în lecție `HOSTED_AGENT_NAME` la `.env` numele agentului implementat **din**
. Folosirea numelui agentului altcuiva ar crea o versiune a agentului respectiv. `show`Pentru a inspecta punctul final, fișierele sesiunii și jurnalele, consultați
Gestionarea unui agent găzduit implementat [agent
Consultați](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
găzduirea cu Agent Framework [Opțiunea B: Înregistrarea propriului container Linux](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Folosiți un registru existent. Aveți nevoie de acces pentru încărcare.** iar identitatea gestionată a proiectului Foundry trebuie să aibă rolul
AcrPull **sau** (Container Registry Repository **Reader
într-un registru cu ABAC activat** . Consultați)cerințele și permisiunile pentru containere [Setați](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
în lecție `IMAGE_URI` la serverul de conectare al registrului, la depozit și la o etichetă unică. `.env` Din
Foundry furnizează automat fiecare versiune înregistrată. Bicep-ul opțional pentru `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

registru [creează doar un ACR și un grup de resurse; nu configurează Foundry și nu atribuie roluri pentru registru.](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
3. Pornirea backendului ChatKit

### Într-un

terminal nou, din rădăcina depozitului **Serverul încarcă**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

. Accesați `../.env`pentru a verifica starea locală `http://127.0.0.1:8001/health` fără a apela Foundry. Când trimiteți un mesaj, folosește identitatea dvs. de dezvoltator și versiunea implicită a agentului specificat
. ChatKit își păstrează propriul istoric local SQLite și trimite mesajele recente
la fiecare tură.
4. Pornirea frontendului ChatKit

### Într-un alt

terminal nou, din rădăcina depozitului **Deschideți**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

. Vite redirecționează proxy-ul `http://localhost:3000`către `/chatkit` ; dacă modificați portul `127.0.0.1:8001`backendului, setați
la pornirea Vite. Ambele servere sunt `BACKEND_URL` demonstrații locale pentru un singur utilizator **Nu expuneți proxy-ul sau backendul altor utilizatori. Mediul de producție necesită autentificare, un context de stocare**.
specific utilizatorului, o rută
de aceeași origine și un `/chatkit` public înregistrat `VITE_CHATKIT_API_DOMAIN_KEY`
la compilarea frontendului. De asemenea, browserul trebuie să poată accesa CDN-ul OpenAI ChatKit.

### 5. Testarea aplicației

Deschideți `http://localhost:3000` în browser și încercați aceste interogări:

**Căutare în rândul angajaților:**
- „Sunt nou aici! A lucrat cineva la Microsoft?”
- „Cine are experiență cu Azure Functions?”

**Resurse de învățare:**
- „Creează un parcurs de învățare pentru Kubernetes”
- „Ce certificări ar trebui să obțin pentru arhitectura cloud?”

**Ajutor la programare:**
- „Ajută-mă să scriu cod Python pentru conectarea la CosmosDB”
- „Arată-mi cum să creez o Azure Function”

**Întrebări care folosesc două instrumente:**
- „Încep ca inginer cloud. Cu cine ar trebui să iau legătura și ce ar trebui să învăț?”

## Structura proiectului

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## Agentul și instrumentele sale

Agentul găzduit este un **agent unic** (`DevOnboardingAgent`, definit în `hosted-agent/main.py`) care acoperă trei domenii de integrare. În loc să orchestreze subagenți separați, expune fiecare capabilitate ca instrument (sau se bazează direct pe model):

| Capabilitate | Mod de gestionare | Instrument |
|-----------|------------------|------|
| **Căutare și contacte între angajați** | File Search găzduit în Foundry, peste magazinul vectorial al directorului angajaților | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Învățare și instruire** | Server Microsoft Learn MCP (instrument MCP găzduit) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Asistență la programare** | Gestionată direct de `gpt-5.1` model — fără instrument extern | — |

Agentul este creat cu `Agent(client=client, ...)` și este furnizat pe portul 8088 cu
`ResponsesHostServer(agent).run()`. Adaptorul gazdă gestionează istoricul Responses; clientul modelului intern
nu stochează și el un istoric duplicat.

> **Notă de proiectare.** Versiunile anterioare ale acestei lecții foloseau un `HandoffBuilder` flux de lucru cu mai mulți agenți (Triaj → specialiști). Agentul livrat este un singur agent care utilizează instrumente, fiind mai simplu de implementat și de analizat pentru întrebări și răspunsuri de tip integrare. Pentru un exemplu de orchestrare și transferuri între mai mulți agenți, consultați lecțiile 2 și 3.

## Testarea rapidă a agentului găzduit (Poartă CI)

Implementarea cu succes a unui agent găzduit demonstrează doar că planul de control a acceptat
definiția — nu **demonstrează** că agentul răspunde efectiv. O dependență lipsă,
rutarea incorectă a modelului sau o conexiune expirată pot lăsa un agent cu stare verde, dar fără răspunsuri.

Această lecție include un **test rapid** simplu și ieftin, care servește drept verificare rapidă după implementare
. Acesta folosește acțiunea GitHub [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
pentru a trimite solicitări POST către agentul **Responses** din Foundry
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
și a verifica textul returnat. Detectează în câteva secunde implementări defecte, regresii de autentificare,
derivări ale promptului de sistem și probleme cu firele de conversație.

> Testele rapide **nu sunt** un înlocuitor pentru evaluările complete din
> [Lecția 3](../lesson-3-agent-evals/README.md) — sunt complementare. Testele rapide
> răspund la întrebarea *"dacă agentul este accesibil, răspunde și respectă așteptările de bază privind prompturile?"*;
> în timp ce evaluările răspund la întrebarea *"cât de bun este răspunsul?"*. Rulați această verificare ieftină la fiecare implementare.

### Ce se testează

Catalogul se află în [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
și testează cele trei domenii ale agentului, respectarea promptului și gestionarea firelor cu mai multe tururi:

| Test | Ce verifică |
|------|------------------|
| `reachability` | Agentul răspunde cu un text relevant și fără să fie gol |
| `employee-search` | Domeniul de căutare în fișiere returnează un răspuns valid `200` (răspunsul depinde de date) |
| `learning-path` | Domeniul de învățare menționează subiectul și oferă un răspuns de tip parcurs |
| `coding-assistance` | Domeniul de programare returnează un răspuns Python cu structură de cod |
| `prompt-adherence-offtopic` | Răspunsul evită termeni specifici despre rețete de prăjituri; acesta este un indicator indirect, nu o evaluare a calității |
| `threading-turn-1/2` | Starea conversației se păstrează între tururi prin intermediul `previous_response_id` |

### Rularea în CI

Fluxul de lucru [de validare a cursului Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
verifică comportamentul Python, compilarea frontendului, împachetarea pentru implementare și documentația fără un cont
Azure. Consultați [Validarea exemplelor](../README.md#validate-the-samples) pentru comenzile locale.
Testul rapid conectat la Azure este separat: în Actions, alegeți **Foundry course validation → Run
workflow** pentru `main`, selectați `hosted` și indicați un agent existent. Trimite solicitări facturabile;
nu implementează resurse.

Configurați următoarele **variabile** și **secrete** ale depozitului pentru procesul de testare rapidă:

| Tip | Nume | Valoare |
|------|------|-------|
| Variabilă | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variabilă | `HOSTED_AGENT_NAME` | Numele agentului implementat (de exemplu `dev-onboarding` — trebuie să corespundă implementării) |
| Secret | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Identitatea federată OIDC pentru `azure/login` |

Identitatea runnerului necesită rolul **Foundry User** la nivelul **domeniului de aplicare al proiectului Foundry** pentru operațiunile Responses și conversații ale acestui
exemplu. Acest rol se numea anterior **Azure AI User**;
ID-ul rolului nu s-a schimbat. Folosiți ID-ul rolului în timpul tranziției la noua denumire:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Rularea locală

Puteți rula același catalog înainte de a face push. Obțineți un token pentru planul de date, cu domeniul de aplicare
`https://ai.azure.com/` și configurați runnerul să folosească implementarea dvs.:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Coduri de ieșire: `0` toate testele au trecut, `1` o aserțiune a eșuat, `2` eroare a runnerului (catalog invalid / token).

## Ce este validat

Verificat pe 10 decembrie 2026, folosind un proiect Microsoft Foundry temporar cu o implementare `gpt-5.1` .

| Pas | Rezultat |
|------|--------|
| `setup_vector_store.py` așteaptă indexarea, apoi agentul răspunde la întrebări despre directorul angajaților | Rulat în direct |
| Agent găzduit rulat local: răspuns bazat pe director și răspuns despre programare | Rulat în direct |
| Implementare de cod sursă cu opțiunea A, `show`, `doctor`, două invocări în aceeași sesiune, cu reamintirea primului tur | Rulat în direct cu o versiune anterioară a extensiei `azure.ai.agents` extensie (beta.22) și din nou cu `azd` 1.40.2 și `azure.ai.agents` 1.3.1 |
| Cazuri de testare rapidă în `hosted-agent/tests/smoke-tests.json` pentru agentul implementat | Prima rulare a trecut 6 din 7 teste, deoarece agentul a răspuns la o solicitare fără legătură cu subiectul. Instrucțiunile privind domeniul de aplicare din `main.py` au fost înăsprite, iar reluarea testelor a trecut apoi toate cele 7, pe ambele lanțuri de instrumente |
| Backend ChatKit conectat la agentul implementat: răspuns transmis în flux și reluarea conversației după repornire | Rulat în direct doar cu versiunea anterioară a extensiei. Frontendul a fost compilat, dar nu a fost testat într-un browser |
| `azd ai agent delete --force` | Rulat în direct; agentul și versiunile sale au fost eliminate |
| Teste offline (`hosted-agent` 2, `chatkit-server` 4), compilarea containerului și `/readiness` verificarea | Testele și compilarea containerului trec local; `/readiness` returnează HTTP 200, iar verificarea de sănătate Docker trece. Acestea sunt configurate ca verificări CI pentru solicitările de integrare; fluxul de lucru rescris nu a fost încă executat pe GitHub |

**Nu a fost rulat:** Opțiunea B (`deploy.py` publicarea într-un registru propriu și înregistrarea imaginii), iar
jobul manual de testare rapidă GitHub Actions și compilarea containerului CI găzduită pe GitHub.

## Depanare

### Agentul nu răspunde
- Verificați dacă agentul găzduit este implementat și rulează în Microsoft Foundry
- Verificați dacă `HOSTED_AGENT_NAME` corespunde implementării dvs. și dacă o versiune **este activă**

### Erori ale magazinului vectorial
- Asigurați-vă că `VECTOR_STORE_ID` este setat corect
- Verificați dacă magazinul vectorial conține datele angajaților

### Erori de autentificare
- Rulați `az login` pentru a reîmprospăta acreditările
- Asigurați-vă că aveți acces la proiectul Microsoft Foundry

## Resurse

- [Agenți găzduiți Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Exemple ChatKit OpenAI găzduite local](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Acțiunea GitHub AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [Testarea rapidă a agenților Microsoft Foundry cu GitHub Actions (articol de blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Prezentare generală a Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenți prompt în Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizarea Microsoft Copilot harness cu agenți prompt (versiune preliminară)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunțul Microsoft Copilot harness și reziliența agenților găzduiți](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenți susținuți de Microsoft Copilot harness în Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compararea agenților declarativi și cu motor personalizat pentru Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrarea Microsoft Agent Framework cu Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Controlul accesului bazat pe roluri în Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Pașii următori

Pentru un **agent de testare dedicat**, rulați `azd ai agent show --output json` în copia inițializată
și confirmați numele înainte de a-l rula `azd ai agent delete --force`. Acest lucru șterge **toate versiunile**
și încheie sesiunile agentului. Eliminați orice conversații de testare, employee-directory
vector store **și fișierul sursă încărcat separat** numai dacă le-ați creat pentru acest exercițiu.
Eliminați orice imagini create. Ștergeți un grup de resurse dedicat laboratorului
numai după ce confirmați că nu conține proiecte, modele sau date partajate. Opriți
serverele locale și ștergeți `chatkit-server/chatkit_onboarding.db` dacă nu mai aveți nevoie de transcrierea acestuia.

Agentul dvs. rulează pe o infrastructură gestionată de Microsoft. Pentru a-l utiliza în producție la nivel de întreprindere —
controlând locul în care sunt stocate datele sale (suveranitatea datelor, rețele private, utilizarea propriului Azure
Cosmos DB / Storage / AI Search) și guvernarea instrumentelor sale — continuați cu
**[Lecția 5: Agenți găzduiți pentru producție](../lesson-5-hosted-agents-production/README.md)**, care
explică diferența esențială dintre **Agenții găzduiți** și **Gazdele de capabilități**.

După implementarea agentului, îl puteți și [rula după un program, folosind rutine](../lesson-10-routines/README.md)
(versiune preliminară) și [monitoriza în producție](../lesson-12-production-monitoring/README.md).
Pentru a condiționa modificările de teste rapide și evaluări, apoi a promova o versiune testată, consultați
[Lecția 13: CI/CD pentru agenți](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->