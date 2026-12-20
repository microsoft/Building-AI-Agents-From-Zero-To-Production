# Lecția 5: Agenți găzduiți în producție — stocare, memorie și guvernanță

În [Lecția 4](../lesson-4-agentdeployment/README.md) ați implementat agentul Developer Onboarding
ca **agent găzduit Microsoft Foundry** și i-ați adăugat un frontend ChatKit. Acea
lecție a răspuns la întrebarea *"cum lansez un agent?"*. Această lecție răspunde la întrebările care urmează
într-o întreprindere: **Unde sunt stocate datele agentului meu? Cine le controlează? Cum îndeplinesc cerințele de conformitate,
de rețea și de guvernanță?**

Cea mai importantă idee din această lecție este diferența dintre un **agent găzduit** și un
**Host de capabilități** — două concepte ușor de confundat, dar care rezolvă probleme complet diferite
.

## Obiective de învățare

La sfârșitul acestei lecții, veți putea să:

- Explicați ce vă oferă un **agent găzduit** datorită (execuției gestionate de Microsoft) și ce **nu**.
- Alegeți cine deține orchestrarea: un agent bazat pe prompt, cadrul Microsoft Copilot **(în previzualizare)** din
  Foundry sau codul agentului găzduit.
- Explicați ce este un **Host de capabilități** și când aveți nevoie de unul, mai exact.
- Alegeți între **configurarea de bază a agentului** (stocare gestionată de Microsoft) și **configurarea standard a agentului**
  (resurse Azure proprii).
- Înțelegeți cum sunt păstrate **istoricul conversațiilor, încărcările de fișiere și magazinele vectoriale** și cum
  să le redirecționați către propriile resurse Azure Cosmos DB, Azure Storage și Azure AI Search.
- Aplicați controale de guvernanță: suveranitatea datelor, rețele private și **aprobarea instrumentelor MCP găzduite**.

---

## Cerințe preliminare

1. Ați parcurs [Lecția 4](../lesson-4-agentdeployment/README.md) — ați implementat un agent găzduit.
2. Un proiect **Microsoft Foundry** și un cont Azure cu permisiunea de a crea resurse
   (Cosmos DB, Storage, Azure AI Search) și de a atribui roluri în abonament/și în grupul de resurse.
3. **Azure CLI** autentificat: `az login` (și `az account set --subscription <id>` dacă aveți
   mai multe abonamente).
4. Dacă urmați procedura opțională de furnizare, **Azure CLI cu Bicep** și cotă disponibilă pentru
   modelul, SKU-ul și regiunea alese. Pentru această lecție nu este necesară instalarea niciunui pachet Python.

> Această lecție este în principal conceptuală și axată pe planul de control. O puteți citi integral fără
> să furnizați resurse, apoi să folosiți exercițiile practice când sunteți gata să configurați o
> configurare standard.

---

## 1. Agenți găzduiți: ce gestionează Foundry pentru dvs.

Un **agent găzduit** este un agent al cărui *mediu de execuție* este gestionat în întregime de Microsoft
Foundry Agent Service. Când implementați un agent găzduit (așa cum ați făcut în Lecția 4), Foundry furnizează:

- **Resurse de calcul** — mediul de execuție care rulează codul și instrumentele agentului.
- **Dimensionarea resurselor de calcul** — Foundry gestionează alocarea sandbox-ului; solicitările din Lecția 4 `azure.yaml` cer
  CPU și memorie pentru fiecare sandbox.
- **Identitate** — o identitate gestionată pentru agent, astfel încât să se autentifice în Azure fără secrete.
- **Observabilitate** — trasare și telemetrie (consultați secțiunea despre observabilitate din Lecția 3).
- **Gestionarea sesiunilor** — platforma gestionează sesiunile găzduite. Apelanții trebuie totuși să identifice
  conversația, să lege răspunsurile sau să trimită istoricul necesar pentru următoarea tură.

> **Ideea-cheie:** Nu **trebuie** să configurați un Host de capabilități doar pentru a *rula* un agent
> găzduit. Un agent găzduit funcționează imediat pe infrastructura gestionată de Microsoft.

> **Opțiune de găzduire (previzualizare).** În mod implicit, Foundry gestionează și resursele de calcul. Dacă organizația dvs.
> trebuie să ruleze sarcinile de lucru ale agentului în propria limită Kubernetes, Foundry poate găzdui
> același agent containerizat pe un **cluster AKS pe care îl dețineți**. Astfel, operațiunile clusterului vă revin
> și există diferențe de funcționalitate. Consultați [Lecția 8](../lesson-8-hosted-agents-on-aks/README.md).

### Operarea unui agent găzduit implementat

Din **directorul de implementare inițializat** din Lecția 4, verificați versiunea și punctul final
apelabil. `show` raportează dacă versiunea este activă; `endpoint show` raportează cum se pot
conecta la aceasta. Niciuna dintre comenzi nu trimite o solicitare către model.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Folosiți valoarea `agent_session_id` returnată de `create` pentru `SESSION_ID` comanda de mai jos (Bash). Această sesiune este
un sandbox izolat de mașina virtuală, **nu** o transcriere. În mod normal, prima invocare creează unul pentru dvs.;
creați unul explicit când trebuie să pregătiți un fișier înainte de prima solicitare.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` eliberează resursele de calcul în uz și păstrează fișierele unei sesiuni obișnuite; `delete` elimină definitiv
sesiunea și fișierele acesteia. Niciuna dintre operații nu înlocuiește ștergerea unei conversații Responses.
Foundry scalează **per sesiune,**, nu per replică: alocarea CPU și RAM din Lecția 4 este facturată
pentru fiecare sandbox activ, inclusiv în perioadele de inactivitate până la suspendare. Verificați [disponibilitatea regională a agenților găzduiți
și prețurile](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
înainte de a alege o regiune de implementare. Pentru acest exercițiu nu sunt necesare comutatoare de previzualizare.
Pentru a invoca automat agentul după un program sau la un eveniment, consultați [Lecția 10: rutine](../lesson-10-routines/README.md) (previzualizare).
Pentru porți de evaluare a solicitărilor de extragere, teste rapide, implementare etapizată și promovare, consultați
[Lecția 13: CI/și CD pentru agenți](../lesson-13-agent-cicd/README.md).

---

## 2. Agent găzduit, agent bazat pe prompt sau cadru Copilot?

În [Lecția 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), ați ales un tip de agent
înainte de a alege detaliile implementării. Un **agent găzduit** se referă la *locul în care rulează agentul*, dar
alegerea tipului și a mediului de execuție determină și **cine deține orchestrarea**. Găzduirea în Foundry
nu înseamnă că Foundry definește fluxul de control al codului dvs.

| Alegerea în Foundry | Cine deține orchestrarea? | Ce întrețineți | Alegeți această opțiune când |
|---|---|---|---|
| **Agent bazat pe prompt** | Foundry coordonează modelul configurat și instrumentele acceptate | O definiție cu versiuni: model, instrucțiuni și instrumente | Configurarea acoperă sarcina |
| **Agent bazat pe prompt cu cadrul Microsoft Copilot (previzualizare)** | Microsoft operează bucla gestionată, instrumentele, abilitățile, spațiul de lucru sandbox și delegarea încorporată către subagenți | Definiția agentului bazat pe prompt și instrumentele și abilitățile verificate | Aveți nevoie de operațiuni cu mai mulți pași, cu instrumente, abilități, fișiere sau comenzi, fără a opera mediul de execuție |
| **Agent găzduit** | Dvs. dețineți cadrul și fluxul de control al aplicației; Foundry gestionează găzduirea | Codul, containerul, dependențele, middleware-ul și comportamentul de recuperare | Aveți nevoie de stare personalizată, ramificare, aprobări umane, transferuri sau orchestrare multi-agent |

Cadrul este o **alegere a mediului de execuție pentru un agent bazat pe prompt**, nu un alt tip de agent. Agenții bazați pe prompt
cu sau fără cadru sunt invocați prin Responses API. Alegeți un agent găzduit dacă
trebuie să schimbați cadrul, dependențele sau modelul de proces, nu doar să configurați
bucla gestionată. Reziliența la rulări îndelungate pentru agenții găzduiți a devenit disponibilă general la
**28 octombrie 2026**; aplicația dvs. are în continuare nevoie de puncte de control și de protecție împotriva acțiunilor duplicate.
Funcția nu se activează doar prin păstrarea unei conversații.

> **Ideea-cheie:** Cadrul Microsoft Copilot din Foundry este în **(previzualizare)**. Selectați-l doar la
> crearea agentului; nu este acceptată comutarea unui agent existent. Nu este acceptat modelul propriu,
> iar Microsoft nu recomandă acest mediu de execuție în previzualizare pentru sarcini de lucru de producție.

Păstrați separat decizia privind datele. **Gazdele de capabilități** determină în continuare unde sunt stocate datele acceptate de Agent Service,
indiferent de tipul de agent ales; acestea nu selectează motorul de orchestrare.
Spațiul de lucru pentru conversații al cadrului nu înlocuiește stocarea persistentă a rezultatelor, iar un
Host de capabilități nu este un comutator pentru redirecționarea tuturor fișierelor sandbox sau a datelor instrumentelor externe.
Verificați limita de stocare și aprobare a fiecărui serviciu conectat.

Copilot Studio oferă, de asemenea, cadrul Microsoft Copilot alături de cadrul său standard.
Crearea de conținut în limbaj natural **(în previzualizare)**, abilitățile, hook-urile, Code Interpreter nativ și memoria
**(în previzualizare)** au propriile condiții de asistență și facturare pe bază de utilizare, în Copilot Credits.
Funcția de upgrade din Studio **(în previzualizare)** creează un agent cu cadru nou dintr-un agent standard, în loc să
comute agentul existent pe loc.
Nu transferați constrângerile sau presupunerile de facturare ale previzualizării Foundry către altă platformă.

---

## 3. Agenți găzduiți versus gazde de capabilități

**Agenții găzduiți și gazdele de capabilități rezolvă probleme diferite.**

**Agenții găzduiți** furnizează mediul de execuție gestionat de Microsoft, inclusiv resursele de calcul, scalarea,
identitatea, observabilitatea și gestionarea sesiunilor. Nu aveți **nevoie** de gazde de capabilități doar pentru a rula
un agent găzduit.

**Gazdele de capabilități** sunt necesare doar când doriți ca Agent Service să utilizeze **resurse deținute de client,
în locul** stocării gestionate de Microsoft. Dacă setările implicite pentru stocarea gestionată de Microsoft,
căutarea vectorială și persistența conversațiilor vă convin, **nu este necesară configurarea
unui Host de capabilități.**

Dacă organizația dvs. impune **suveranitatea datelor, controale de conformitate sau stocarea în propriile resurse
Azure Cosmos DB, Azure Storage Account și Azure AI Search,**, atunci
configurați gazde de capabilități pentru a conecta Agent Service la aceste resurse.
Alegeți separat configurația de rețea: rețelele private sunt acceptate cu configurarea de bază sau standard,
în funcție de [cerințele de rețea](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Pe scurt:

> Un **agent găzduit** se referă la *locul în care rulează agentul*. Un **Host de capabilități** se referă la *locul în care se află
> datele agentului*.

| Aspect | Agent găzduit | Host de capabilități |
|---------|--------------|-----------------|
| Resurse de calcul / scalare / identitate | ✅ Furnizate | — |
| Observabilitate / trasare | ✅ Furnizată | — |
| Gestionarea sesiunilor pentru conversații și fire | ✅ Furnizată | Redirecționează *locul unde sunt stocate* |
| Locul în care este stocat istoricul conversațiilor | Gestionat de Microsoft în mod implicit | Propriul Azure Cosmos DB |
| Locul în care sunt stocate fișierele încărcate | Gestionat de Microsoft în mod implicit | Propriul Azure Storage Account |
| Locul în care sunt stocate încorporările vectoriale | Gestionat de Microsoft în mod implicit | Propriul Azure AI Search |
| Necesar pentru a rula un agent? | Doar dacă alegeți tipul de agent găzduit | ❌ Nu — opțional |
| Necesar pentru suveranitatea datelor / Stocare proprie? | ❌ Nu este suficientă de una singură | ✅ Da |

---

## 4. Configurarea de bază versus configurarea standard a agentului

Foundry descrie cele două configurații de date ca fiind **de bază** și **standard** pentru agent.

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### Când să rămâneți la configurarea de bază (fără Host de capabilități)

- Dezvoltare, prototipare și testare.
- Instrumente interne pentru care stocarea gestionată de Microsoft respectă politica dvs. de tratare a datelor.
- Doriți cea mai rapidă cale către un agent funcțional, cu infrastructură minimă.

### Când aveți nevoie de configurarea standard (Gazde de capabilități)

- **Suveranitatea datelor** — datele acceptate de Agent Service trebuie să rămână în abonamentul Azure/și în regiunea dvs.
- **Controlul securității** — trebuie să utilizați propriile conturi de stocare, baze de date și servicii de căutare.
- **Conformitate** — aveți cerințe de reglementare sau organizaționale privind locul unde se află datele.

Rețelele private nu impun singure configurarea standard. Atât configurarea de bază, cât și cea standard acceptă
rețele virtuale proprii; în plus, configurarea standard plasează datele acceptate ale agentului în resursele dvs.

> **Recomandare din partea Microsoft:** utilizați *conturi Foundry* și proiecte separate pentru configurarea standard față de cea/de bază. Definițiile agenților, fișierele, conversațiile și magazinele vectoriale existente
> nu sunt **migrate
> la** comutarea stocării. Nu experimentați pe proiectul funcțional din Lecția 4.

---

## 5. Cum funcționează gazdele de capabilități

Un **Host de capabilități** este o subresursă pe care o configurați la **două niveluri:**: contul **Foundry**
și proiectul **Foundry.**. Acesta îi indică Agent Service unde să stocheze și să proceseze datele agentului:
istoricul conversațiilor, încărcările de fișiere și magazinele vectoriale.

Cele mai importante două reguli sunt:

1. **Contul înaintea proiectului.** Nu puteți crea un Host de capabilități la nivel de proiect decât dacă există deja un
   Host de capabilități la nivel de cont.
2. **Configurația nu se moștenește.** Host-ul de capabilități la nivel de **proiect** este cel pe care Agent Service îl
   consultă efectiv pentru a stabili ce resurse de stocare,/conversație și/vectoriale să utilizeze. Conexiunile de la nivel de cont
   sunt *nu* utilizate automat de un proiect — Host-ul de capabilități al proiectului trebuie să
   facă referire explicită la ele.

### Conexiunile necesare pentru o configurare standard

Gazdele de capabilități fac referire la **conexiuni** (create în contul/sau proiectul) Foundry, care indică spre
resursele dvs. Azure:

| Proprietatea Host-ului de capabilități | Stochează | Resursa dvs. Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definițiile agenților + istoricul conversațiilor | Azure Cosmos DB |
| `storageConnections` | Încărcări de fișiere / stocare blob | Azure Storage Account |
| `vectorStoreConnections` | Încorporări vectoriale pentru regăsire/căutare | Azure AI Search |
| `aiServicesConnections` *(opțional)* | Implementările propriilor modele | Azure OpenAI |

Fiecare conexiune trebuie să aibă completate `authType`, `category`, `target` (serviciul **URL-ul punctului final**, nu
ID-ul resursei), și `metadata.ResourceId` (ID-ul complet al resursei Azure,) altfel Agent Service
nu poate rezolva resursa în timpul execuției.

### Configurarea gazdelor de capabilități (din planul de control)

Pentru un mediu de testare nou, utilizați șablonul Bicep Microsoft pentru [configurarea standard](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Acesta furnizează sau conectează serviciile de stocare, configurează conexiunile și atribuirile de roluri
și creează gazdele de capabilități în ordinea necesară. Citiți parametrii șablonului **înainte de**
implementare: selectați versiunea de model și capacitatea acceptate pentru regiunea dvs., în loc să `gpt-5.1` acceptați un model implicit, și verificați resursele opționale de telemetrie. Acestea pot genera costuri
chiar dacă nimeni nu invocă agentul. Folosiți configurarea pentru
rețea privată [în](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
locul șablonului pentru rețea publică atunci când este necesar.

Următoarele **Azure Resource Manager** solicitări ilustrează doar cele două gazde de capabilități
resurse; ele **nu** creează serviciile de bază, permisiunile sau conexiunile. Mai întâi
creați **gazda de capabilități pentru cont** și așteptați finalizarea cu succes a furnizării:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Apoi creați gazda de capabilități pentru **proiect** care face referire la conexiunile dvs.:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **Constrângeri de reținut:**
> - **O singură gazdă de capabilități pentru fiecare domeniu.** O a doua gazdă la același nivel returnează `409 Conflict`.
> - **Fără actualizări.** Pentru a modifica configurația, trebuie să **ștergeți și să recreați** gazda de capabilități.
> - **Ștergerea este distructivă.** Ștergerea unei gazde de capabilități elimină accesul agenților la fișierele,
>   conversațiile și depozitele vectoriale către care trimitea.

### Verificați dacă funcționează

După configurare, rulați o conversație de test și confirmați că:

- Conversațiile apar în **Azure Cosmos DB**.
- Fișierele încărcate apar în **contul Azure Storage**.
- Datele vectoriale apar în **indexul Azure AI Search**.

---

## 6. Gestionarea memoriei și a contextului

„Gestionarea sesiunilor” (o funcționalitate Hosted Agent) și preocuparea legată de „locul în care sunt stocate firele de conversație” (a unei gazde de capabilități
se) combină pentru a oferi agentului dvs. **memorie**:

- O **conversație** Foundry conține elemente de chat ordonate. Alternativ, Responses API poate
  lega apelurile în lanț prin `previous_response_id`, ca în testele smoke din Lecția 4. Acest lucru nu este
  același lucru cu stocarea unei stări arbitrare a procesului sau memorarea tuturor conversațiilor anterioare.
- Într-o **configurație de bază,**, starea conversației din firul de conversație/se află în stocarea gestionată de Microsoft.
- Într-o **configurație standard,**, aceeași stare este păstrată în **Azure Cosmos DB** prin
  `threadStorageConnections` — oferindu-vă un istoric al conversațiilor durabil, interogabil și suveran.

Firul de conversație ChatKit din **Lecția 4** este o înregistrare separată în baza de date SQLite a backendului. Elementele sale
recente sunt redate la următoarea solicitare. O gazdă de capabilități nu **mută** acea
bază de date, urmele de execuție, traficul MCP sau datele instrumentelor externe în Cosmos DB. Luați separat în calcul aceste copii
atunci când proiectați politicile de păstrare, acces și ștergere.

**Memorie pe termen lung (versiune preliminară).** O conversație reține un chat. Pentru a reține informațiile despre un utilizator
între conversații separate, utilizați un depozit de memorie Foundry, prezentat în
[Lecția 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Listă de verificare pentru guvernanță și securitate

Utilizați această listă de verificare când treceți un agent găzduit de la prototip la producție:

- [ ] **Documentați tipul agentului și alegerea mediului de execuție;** nu utilizați în producție medii de execuție în versiune preliminară, precum
      Microsoft Copilot harness **(în versiune preliminară)** din Foundry.
- [ ] **Decideți între configurația de bază și cea standard** folosind întrebările din §4 — documentați decizia.
- [ ] **Suveranitatea datelor:** dacă este necesar, configurați gazdele de capabilități astfel încât istoricul conversațiilor
      (Cosmos DB), fișierele (Storage)și vectorii (AI Search) să rămână în regiunea/abonamentului dvs.
- [ ] **Rețelistică privată:** alegeți o configurație de rețea virtuală BYO acceptată pentru configurația de bază sau
      standard și verificați dependențele de ieșire, în loc să presupuneți că întregul trafic al instrumentelor rămâne
      în rețeaua dvs.
- [ ] **RBAC:** acordați privilegii minime. Crearea gazdelor de capabilități necesită rolul **Contributor** pentru
      contul Foundry; atribuirea accesului la resursele Azure necesită rolul **User Access Administrator**
      sau **Owner**.
- [ ] **Guvernanța instrumentelor MCP găzduite:** verificați fiecare server MCP pe care îl poate apela agentul și setați un
      **mod de aprobare** (consultați §8). Nu expuneți niciodată unui agent de producție un instrument extern neverificat.
- [ ] **Observabilitate:** confirmați că urmărirea/telemetriei este activată (în Lecția 3) pentru a putea audita apelurile instrumentelor.
- [ ] **Cost:** Resursele BYO (Cosmos DB, AI Search, Storage) sunt facturate în *abonamentul* dvs. —
      dimensionați-le și monitorizați-le. Configurația de bază include stocarea în serviciul gestionat.

---

## 8. Instrumente MCP găzduite și fluxuri de lucru de aprobare

Agentul Developer Onboarding din Lecția 4 utilizează deja un **instrument MCP găzduit** — serverul
[Microsoft Learn MCP](https://learn.microsoft.com/en-us/training/support/mcp) — adăugat cu:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **(Protocolul de context al modelului) (MCP)** este un standard deschis care permite unui agent să descopere și să apeleze
instrumente externe printr-o interfață uniformă. **Instrumentele MCP găzduite** permit Foundry să apeleze un server MCP în numele
agentului. În producție contează două mecanisme de guvernanță:

- **`approval_mode`** — controlează dacă un/apelant uman trebuie să aprobe fiecare invocare a instrumentului.
  - `never_require` Este o opțiune convenabilă pentru un server de încredere, cu acces doar pentru citire, precum Microsoft Learn.
  - Pentru serverele care pot **scrie** sau pot accesa sisteme sensibile, solicitați aprobarea, astfel încât apelul să fie
    verificat înainte de execuție. Acesta este fluxul dvs. de lucru pentru **aprobări**.
- **Listă de servere permise** — conectați-vă numai la servere MCP pe care le-ați verificat și în care aveți încredere. Tratați un
  URL ca pe orice altă dependență de producție.

> **Exercițiu de proiectare:** modificați politica pe hârtie la `always_require`. Unde ați afișa
> numele instrumentului și argumentele, cum ați autentifica persoana care face verificarea și cum i-ați transmite aprobarea sau respingerea
> înapoi agentului? Adaptorul ChatKit exclusiv text din Lecția 4 nu **implementează** această interacțiune dus-întors;
> simpla modificare a indicatorului nu va crea o interfață de confirmare.

---

## Ce a fost validat

Verificat la 10 decembrie 2026 cu `azd` 1.40.2 și `azure.ai.agents` 1.3.1 într-un proiect Microsoft Foundry temporar,
folosind agentul din Lecția 4.

- **Rulat în direct:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` și `delete --force`.
- **Rulat în direct prin SDK, nu prin CLI:** la crearea, listarea și afișarea unei sesiuni. Latența de autentificare pe
  mașina de testare a făcut ca apelurile echivalente `azd ai agent sessions create`, `list` și `show` să eșueze intermitent, prin urmare
  comenzile exacte din [Operarea unui agent găzduit implementat](#operate-a-deployed-hosted-agent) nu sunt
  verificate în direct pentru aceste trei subcomenzi (deși există în ajutorul CLI).
- **Nerulat:** o configurație standard cu gazde de capabilități (secțiunile 3–5), stocare proprie și
  lista de verificare pentru guvernanță. Tratați aceste secțiuni drept îndrumări de proiectare și verificați fiecare comandă pe pagina Learn asociată
  înainte de a o rula în mediul dvs.

---

## Exerciții practice

1. **Clasificați un scenariu.** Pentru fiecare dintre scenariile următoare, decideți dacă este vorba despre o configurație *de bază* sau *standard* și justificați alegerea:
   (a) o demonstrație la un hackathon, (b) un asistent de integrare în domeniul sănătății care gestionează date cu caracter personal, (c) un bot intern de
   întrebări frecvente, (d) un agent bancar care trebuie să păstreze toate datele în regiune.
2. **Cartografiați stocarea.** Pentru agentul din Lecția 4, enumerați proprietatea gazdei de capabilități care ar stoca
   datele (a) istoricul conversațiilor, (b) fișierele încărcate ale angajaților, (c) încorporările vectoriale.
3. **Proiectați un flux de lucru de aprobare.** Adăugați agentului un instrument MCP ipotetic „creare tichet Jira”.
   Ce `approval_mode` ați folosi și de ce?
4. **Compromisul privind costurile.** Scrieți două sau trei propoziții despre implicațiile asupra costurilor ale trecerii de la configurația de bază
   la configurația standard pentru un agent cu trafic intens.
5. **Clasificați un scenariu: agent prompt, agent prompt + Copilot harness sau agent găzduit.**
   Alegeți pentru (a) un bot de întrebări frecvente care utilizează instrumente de căutare acceptate, (b) un experiment exclusiv cu funcționalități preliminare, care cercetează
   fișiere folosind competențe și comenzi shell și (c) un flux de lucru de integrare în producție cu middleware personalizat,
   aprobări și transferuri către specialiști. Explicați cine deține orchestrarea și de ce
   Microsoft Copilot harness **(în versiune preliminară)** din Foundry nu este o opțiune pentru producție.

---

## Resurse

- [Șablon Bicep pentru configurația standard și cerințe preliminare](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Gazde de capabilități — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Configurarea standard a agentului (pregătire enterprise încorporată)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Utilizarea propriilor resurse](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Configurarea mediului agentului (configurație de bază vs. standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Configurarea rețelisticii private pentru Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Adăugarea unei conexiuni la proiect](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Serverul Microsoft Learn MCP](https://learn.microsoft.com/training/support/mcp)
- [Protocolul de context al modelului](https://modelcontextprotocol.io/)
- [Prezentare generală a Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenți prompt în Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizarea Microsoft Copilot harness cu agenți prompt (versiune preliminară)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunțul Microsoft Copilot harness și reziliența agenților găzduiți](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenți susținuți de Microsoft Copilot harness în Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compararea agenților declarativi cu cei cu motor personalizat pentru Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrarea Microsoft Agent Framework cu Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Reziliența agenților găzduiți cu execuție de lungă durată](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Opțiuni de rețelistică pentru Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Agent găzduit pe propriul cluster AKS (versiune preliminară)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — consultați [Lecția 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harness-uri în Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Trecerea la Microsoft Copilot harness în Copilot Studio (versiune preliminară)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Curățare:** Dacă ați furnizat un laborator dedicat, verificați resursele acestuia și ștergeți grupul de resurse al
laboratorului când ați terminat. Ștergerea doar a agentului nu oprește facturarea resurselor BYO pentru
căutare, baze de date, stocare sau monitorizare. Nu ștergeți resurse partajate.

**Anterior:** [Lecția 4 — Implementarea agentului](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Următorul:** [Lecția 6 — Setul de instrumente Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->