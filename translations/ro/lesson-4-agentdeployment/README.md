# Lecția 4: Implementarea agenților cu Microsoft Foundry Hosted Agents + ChatKit

Această lecție arată cum să implementezi un agent care folosește instrumente în Microsoft Foundry ca agent găzduit și să creezi un frontend bazat pe ChatKit pentru a interacționa cu acesta.

## Arhitectură

Agentul găzduit este un **unic `DevOnboardingAgent`** (care rulează pe `gpt-5.1`) și răspunde la întrebări despre integrarea noilor angajați folosind două instrumente găzduite: un instrument **File Search** pentru magazinul vectorial al directorului angajaților și instrumentul **Microsoft Learn MCP** Un frontend React ChatKit comunică cu un backend FastAPI, care apelează agentul prin intermediul Foundry **Responses API**.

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

1. **Proiect Microsoft Foundry** într-o regiune care acceptă agenți găzduiți și instrumentele pe care le folosești
   (Exemplul cursului folosește North Central US; verifică [disponibilitatea actuală](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** autentificat (`az login`)
3. **Azure Developer CLI** (`azd`) cu extensia Microsoft Foundry pentru implementarea recomandată
4. **Python 3.13** pentru mediul de execuție găzduit (ChatKit acceptă și Python 3.12), iar **Node.js 22.12+** pentru Vite
5. O `gpt-5.1` implementare și un magazin vectorial al directorului angajaților **în același proiect**. Dacă este necesar, folosește [scriptul de configurare a magazinului vectorial al cursului](../../../setup_vector_store.py) .
6. Rolul **Foundry Project Manager** pentru implementare și accesul adecvat la modele și instrumente pentru identitatea agentului. Consultă [permisiunile agenților găzduiți](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Pornire rapidă

> **De ce să folosești un agent găzduit?** Un agent bazat pe prompturi îi permite lui Foundry să ruleze o configurație de model, instrucțiuni
> și instrumente acceptate; un agent găzduit rulează propriul cod și propriul cadru de lucru.
> Acest curs păstrează controlul asupra orchestrării Microsoft Agent Framework, a dependențelor și a viitoarelor
> transferuri, în timp ce Foundry gestionează găzduirea.
> Implementarea de mai jos începe cu un singur agent de integrare care folosește instrumente, nu cu întregul flux de lucru multi-agent
> din lecțiile 2–3.
> Recitește [Alegerea unui tip de agent în Lecția 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> înainte de a alege un mediu de execuție pentru propriul scenariu.

### 1. Configurarea variabilelor de mediu

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Implementarea agentului găzduit

**Opțiunea A: Implementarea codului sursă cu `azd` (recomandată; nu necesită Docker sau un registru).** Începe din
`lesson-4-agentdeployment`. Manifestul folosește proiectul și modelul existente; nu crea un proiect nou doar pentru a rula acest exemplu. Cu
1.40.2 și extensia `azd` , un șablon Python neinteractiv folosește implicit implementarea codului. Aici, șablonul `azure.ai.agents` 1.3.1
o selectează deja:
specifică Python 3.13 și `codeConfiguration` încarcă `main.py`. `azd deploy` codul sursă pentru o compilare la distanță; acesta nu
compilează Dockerfile-ul din același director. Fișierul **exclude** mediul virtual, fișierele
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) și `.env` alte artefacte locale din încărcare. Implementările și invocările pot genera costuri.
Folosește un director țintă nou pentru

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

; execută comenzile ulterioare și modifică agentul în copia `init`inițializată. Folosește ID-ul resursei proiectului `azd` pentru
, nu punctul final API HTTPS al acestuia. **Implementarea citește** mediul `--project-id`, nu
lecția ta `azd` . Foundry injectează **valorile modelului și magazinului vectorial furnizate în manifest. Așteaptă până când versiunea ta raportează starea** activă `.env`apoi setează `FOUNDRY_PROJECT_ENDPOINT`;
în lecție
**la numele agentului**, implementat `HOSTED_AGENT_NAME` din `.env` . Dacă reutilizezi numele agentului altei persoane, vei crea o versiune a agentului acesteia. **Pentru a inspecta punctul final, fișierele sesiunii și jurnalele, consultă**
Gestionarea unui agent găzduit `show`implementat
Consultă și [găzduirea cu Agent Framework
Opțiunea B: Înregistrarea propriului container Linux](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Folosește un registru existent. Ai nevoie de acces pentru încărcare [iar identitatea gestionată a proiectului Foundry are nevoie de rolul](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**AcrPull.** sau de rolul
Container Registry Repository **Reader** (într-un registru cu ABAC activat **. Consultă
cerințele și permisiunile containerului** Setează)în lecție [la serverul de conectare al registrului, depozit și o etichetă unică.](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Din `IMAGE_URI` Foundry furnizează automat fiecare versiune înregistrată. Opționalul `.env` Bicep pentru registru
creează doar un ACR și un grup de resurse; nu configurează Foundry și nu atribuie roluri pentru registru. `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

3. Pornirea backendului ChatKit [Într-un](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
terminal nou, din directorul rădăcină al depozitului

### Serverul încarcă

. Accesează **pentru a verifica disponibilitatea locală**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

fără a apela Foundry. Folosește identitatea ta de dezvoltator și versiunea implicită a agentului specificat `../.env`atunci când trimiți un mesaj. ChatKit păstrează istoricul local în SQLite și trimite mesajele recente `http://127.0.0.1:8001/health` la fiecare tură.
4. Pornirea frontendului ChatKit
Într-un alt
terminal nou, din directorul rădăcină al depozitului

### Deschide

. Vite redirecționează cererile **către**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

; dacă modifici portul `http://localhost:3000`backendului, setează `/chatkit` la pornirea Vite. Ambele servere sunt demonstrații locale `127.0.0.1:8001`cu un singur utilizator
Backendul acceptă cereri `BACKEND_URL` doar de la originea exactă a browserului **și cu un tip de conținut**.
. Cererile fără Origin, cu Origin `/chatkit` lipsă
`http://localhost:3000` sau diferită sunt respinse, inclusiv apelurile API din linia de comandă care nu au origine. `application/json` Aceste verificări ale cererilor din browser nu reprezintă autentificare.
`null`Nu expune proxy-ul sau backendul altor utilizatori. În producție sunt necesare autentificarea, un context de magazin specific utilizatorului, o rută
same-origin
și un
public înregistrat `/chatkit` la compilarea frontendului. Browserul are nevoie și de acces la CDN-ul OpenAI ChatKit. `VITE_CHATKIT_API_DOMAIN_KEY`
5. Testarea aplicației

### Deschide

în browser și încearcă următoarele interogări: `http://localhost:3000` Căutare de angajați

**„Sunt nou aici:**
- A mai lucrat cineva la Microsoft?”! „Cine are experiență cu Azure Functions?”
- Resurse de învățare

**„Creează un parcurs de învățare pentru Kubernetes”:**
- „Ce certificări ar trebui să obțin pentru arhitectura cloud?”
- Asistență pentru programare

**„Ajută-mă să scriu cod Python pentru conectarea la CosmosDB”:**
- „Arată-mi cum să creez o funcție Azure”
- Întrebări care implică două instrumente

**„Încep ca inginer cloud. Cu cine ar trebui să iau legătura și ce ar trebui să învăț?”:**
- Structura proiectului

## Agentul și instrumentele sale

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

## Agentul găzduit este un

singur agent **, definit în** (`DevOnboardingAgent`, care acoperă trei domenii de integrare. În loc să orchestreze subagenți separați, pune la dispoziție fiecare capabilitate ca instrument `hosted-agent/main.py`) sau se bazează direct pe model (Capabilitate):

| Mod de gestionare | Instrument | Căutarea angajaților și stabilirea de conexiuni |
|-----------|------------------|------|
| **File Search găzduit în Foundry, peste magazinul vectorial al directorului angajaților** | Învățare și instruire | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Server Microsoft Learn MCP** | instrument MCP găzduit (Asistență pentru programare) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Gestionată direct de** | model — fără instrument extern `gpt-5.1` Agentul este creat cu | — |

și este servit pe portul 8088 cu `Agent(client=client, ...)` . Adaptorul gazdă gestionează istoricul Responses; clientul intern al modelului
`ResponsesHostServer(agent).run()`nu păstrează și un istoric duplicat.
Notă de proiectare

> **Versiunile anterioare ale acestei lecții foloseau un.** flux de lucru multi-agent `HandoffBuilder` Triaj → specialiști (. Agentul livrat este un singur agent care folosește instrumente, fiind mai simplu de implementat și de înțeles pentru întrebări și răspunsuri de integrare. Pentru un exemplu de orchestrare multi-agent și transferuri, consultă Lecția 2 și Lecția 3.)Testarea rapidă a agentului găzduit

## Verificare CI (Implementarea cu succes a unui agent găzduit dovedește doar că planul de control a acceptat)

definiția — nu
dovedește **că agentul răspunde efectiv. O dependență lipsă,** o rutare incorectă a modelului sau o conexiune expirată pot lăsa un agent care pare funcțional, dar nu răspunde.
Această lecție include un

test rapid **ușor, care servește drept verificare rapidă și ieftină după implementare** . Acesta folosește
acțiunea GitHub [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
pentru a trimite prin POST prompturi către punctul final Foundry **Responses** al agentului
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
și verifică textul returnat. Detectează în câteva secunde implementările defecte, regresiile de autentificare,
abaterile de la promptul de sistem și problemele de gestionare a firelor de conversație.

> Testele rapide **nu sunt** un înlocuitor pentru evaluările complete din
> [Lecția 3](../lesson-3-agent-evals/README.md) — sunt complementare. Testele rapide răspund la întrebarea
> dacă *"agentul este accesibil, răspunde și respectă așteptările de bază ale promptului?"*;
> iar evaluările răspund la întrebarea *"cât de bun este răspunsul?"*. . Rulează verificarea rapidă la fiecare implementare.

### Ce se testează

Catalogul se află în [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
și testează cele trei domenii ale agentului, precum și respectarea promptului și gestionarea conversațiilor cu mai multe ture:

| Test | Ce verifică |
|------|------------------|
| `reachability` | Agentul răspunde cu un text relevant și nevid |
| `employee-search` | Domeniul căutării de fișiere returnează un răspuns `200` (valid, bazat pe date) |
| `learning-path` | Domeniul de învățare menționează subiectul și oferă un răspuns în format de parcurs |
| `coding-assistance` | Domeniul de programare returnează un răspuns Python cu aspect de cod |
| `prompt-adherence-offtopic` | Răspunsul evită termeni specifici rețetelor de tort; acesta este un indicator indirect, nu o evaluare a calității |
| `threading-turn-1/2` | Starea conversației este păstrată între ture prin `previous_response_id` |

### Rulare în CI

Fluxul de lucru [de validare a cursului Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
verifică comportamentul Python, compilările frontendului, împachetarea implementării și documentația fără un cont
Azure. Consultă [Validarea exemplelor](../README.md#validate-the-samples) pentru comenzile locale.
Testul rapid conectat la Azure este separat: în Actions, alege **Foundry course validation → Run workflow
din** , selectează `main`și indică un agent existent. Trimite prompturi facturabile; `hosted` nu implementează resurse.
Configurează următoarele

variabile **și** secrete **din depozit** pentru testul rapid:

| Tip | Nume | Valoare |
|------|------|-------|
| Variabilă | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variabilă | `HOSTED_AGENT_NAME` | Numele agentului implementat (de exemplu, `dev-onboarding` — trebuie să corespundă implementării tale) |
| Secret | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Identitate federată OIDC pentru `azure/login` |

Identitatea runnerului are nevoie de rolul **Foundry User** la nivelul **domeniului de aplicare al proiectului Foundry** pentru operațiunile Responses și conversații ale acestui
exemplu. Acest rol se numea anterior **Azure AI User**;
; ID-ul rolului este neschimbat. Folosește ID-ul rolului în perioada de tranziție a redenumirii:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Rulare locală

Poți rula același catalog înainte de a-l încărca. Obține un token pentru planul de date cu domeniul de aplicare
`https://ai.azure.com/` și configurează runnerul să folosească implementarea ta:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Coduri de ieșire: `0` toate au trecut, `1` o afirmație de test a eșuat, `2` eroare a runnerului (catalog nevalid / token).

## Ce a fost validat

Verificat la 10 decembrie 2026 folosind un proiect Microsoft Foundry temporar, cu o implementare `gpt-5.1` .

| Pas | Rezultat |
|------|--------|
| `setup_vector_store.py` așteaptă indexarea, apoi agentul răspunde la întrebări despre directorul angajaților | Rulare reală |
| Agentul găzduit rulat local: răspuns bazat pe director și răspuns de programare | Rulare reală |
| Implementarea codului sursă, opțiunea A, `show`, `doctor`, două invocări într-o singură sesiune, în care este reamintită prima tură | Rulare reală cu o versiune anterioară a extensiei `azure.ai.agents` beta (.22) și din nou cu `azd` 1.40.2 și `azure.ai.agents` 1.3.1 |
| Cazurile de testare rapidă din `hosted-agent/tests/smoke-tests.json` pentru agentul implementat | Prima rulare a trecut 6 din 7 teste, deoarece agentul a răspuns la o solicitare care nu ținea de subiect. Instrucțiunile privind domeniul de aplicare din `main.py` au fost consolidate, iar reluarea testului a trecut apoi 7 din 7, pe ambele lanțuri de instrumente |
| Backendul ChatKit conectat la agentul implementat: răspuns transmis în flux, reluarea conversației după repornire | Rulare live doar cu versiunea anterioară a extensiei. Interfața frontend a fost compilată, nu testată printr-un browser |
| `azd ai agent delete --force` | Rulare live; agentul și versiunile sale au fost eliminate |
| Teste offline (`hosted-agent` 2, `chatkit-server` 4), compilarea containerului și `/readiness` verificarea | Testele și compilarea containerului reușesc local; `/readiness` returnează HTTP 200, iar verificarea de sănătate Docker reușește. Acestea sunt configurate ca verificări CI pentru cererile de extragere; fluxul de lucru rescris nu a rulat încă pe GitHub |

**Nerulat:** Opțiunea B (`deploy.py` încărcarea în propriul registru și înregistrarea imaginii), jobul
manual de testare rapidă GitHub Actions și compilarea containerului CI găzduită de GitHub.

## Depanare

### Agentul nu răspunde
- Verifică dacă agentul găzduit este implementat și rulează în Microsoft Foundry
- Verifică dacă `HOSTED_AGENT_NAME` corespunde implementării tale și dacă o versiune **activă**

### Erori ale magazinului vectorial
- Asigură-te că `VECTOR_STORE_ID` este configurat corect
- Verifică dacă magazinul vectorial conține datele angajaților

### Erori de autentificare
- Execută `az login` pentru a reîmprospăta acreditările
- Asigură-te că ai acces la proiectul Microsoft Foundry

## Resurse

- [Agenți găzduiți Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Exemple OpenAI ChatKit autogăzduite](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Acțiunea GitHub AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [Testează rapid agenții Microsoft Foundry cu GitHub Actions (articol)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Prezentare generală a Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenți de prompt în Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizarea Microsoft Copilot harness cu agenții de prompt (versiune preliminară)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunțul Microsoft Copilot harness și reziliența agenților găzduiți](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenți bazați pe Microsoft Copilot harness în Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compararea agenților declarativi cu cei cu motor personalizat pentru Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrarea Microsoft Agent Framework cu Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Controlul accesului bazat pe roluri în Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Pașii următori

Pentru un **agent de testare dedicat**, execută `azd ai agent show --output json` în copia inițializată
și confirmă numele înainte de a-l rula `azd ai agent delete --force`. Aceasta șterge **toate versiunile**
și încheie sesiunile agentului. Șterge conversațiile de testare și employee-directory,
magazinul de vectori **și fișierul sursă încărcat separat** numai dacă le-ai creat pentru acest exercițiu.
Elimină imaginile pe care le-ai creat. Șterge un grup de resurse dedicat laboratorului
numai după ce confirmi că nu conține proiecte, modele sau date partajate. Oprește serverele
locale și șterge `chatkit-server/chatkit_onboarding.db` dacă nu mai ai nevoie de transcrierea sa.

Agentul tău rulează pe o infrastructură gestionată de Microsoft. Pentru a-l duce în producție la nivel enterprise —
controlând locul în care se află datele sale ((suveranitatea datelor, rețele private, utilizarea propriilor servicii Azure
Cosmos DB / Storage / AI Search) și guvernarea instrumentelor sale — continuă cu
**[Lecția 5: Agenți găzduiți pentru producție](../lesson-5-hosted-agents-production/README.md)**, care
explică diferența esențială dintre **Hosted Agents** și **Capability Hosts**.

După implementarea agentului, îl poți și [rula conform unui program cu ajutorul rutinelor](../lesson-10-routines/README.md)
(versiune preliminară) și [îl poți monitoriza în producție](../lesson-12-production-monitoring/README.md).
Pentru a condiționa modificările de teste rapide și evaluări, apoi pentru a promova o versiune testată, consultă
[Lecția 13: CI/CD pentru agenți](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->