# Lecția 5: Agenți găzduiți în producție — stocare, memorie și guvernanță

În [Lecția 4](../lesson-4-agentdeployment/README.md) ai implementat Agentul de integrare a dezvoltatorilor
ca **agent găzduit Microsoft Foundry** și i-ai conectat un frontend ChatKit. Acea
lecție a răspuns la întrebarea *"cum implementez un agent?"*. Această lecție răspunde la următoarele întrebări
din mediul enterprise: **Unde sunt stocate datele agentului meu? Cine le controlează? Cum respect cerințele de conformitate,
de rețea și de guvernanță?**

Cea mai importantă idee din această lecție este diferența dintre un **agent găzduit** și o
**gazdă de capabilități** — două concepte ușor de confundat, dar care rezolvă probleme complet diferite
.

## Obiective de învățare

La sfârșitul acestei lecții, vei putea:

- Să explici ce îți oferă un **agent găzduit** — (execuție gestionată de Microsoft) — și ce **nu**.
- Să alegi cine deține orchestration-ul: un agent bazat pe prompt, mecanismul Microsoft Copilot **(în versiune preliminară)** din
  Foundry sau codul agentului tău găzduit.
- Să explici ce este o **gazdă de capabilități** și când ai nevoie de una, mai exact.
- Să alegi între **configurarea de bază a agentului** (stocare gestionată de Microsoft) și **configurarea standard a agentului**
  (resurse Azure proprii).
- Să înțelegi cum **sunt persistate istoricul conversațiilor, încărcările de fișiere și depozitele vectoriale** și cum
  să le redirecționezi către propriile resurse Azure Cosmos DB, Azure Storage și Azure AI Search.
- Să aplici controale de guvernanță: suveranitatea datelor, rețele private și **aprobarea instrumentelor MCP găzduite**.

---

## Cerințe preliminare

1. Ai parcurs [Lecția 4](../lesson-4-agentdeployment/README.md) — ai implementat un agent găzduit.
2. Un proiect **Microsoft Foundry** și un cont Azure cu permisiunea de a crea resurse
   (Cosmos DB, Storage, Azure AI Search) și de a atribui roluri în abonamentul/și grupul de resurse.
3. **Azure CLI** autentificat: `az login` (iar `az account set --subscription <id>` dacă ai
   mai multe abonamente).
4. Dacă urmezi procedura opțională de furnizare a resurselor, **Azure CLI cu Bicep** și cotă disponibilă pentru
   modelul, SKU-ul și regiunea alese. Pentru această lecție nu este necesară instalarea niciunui pachet Python.

> Această lecție este în mare parte conceptuală și axată pe planul de control. O poți parcurge integral fără
> să furnizezi resurse, apoi să folosești exercițiile practice când ești gata să configurezi o
> configurare standard.

---

## 1. Agenți găzduiți: ce gestionează Foundry pentru tine

Un **agent găzduit** este un agent al cărui *mediu de execuție* este gestionat integral de Microsoft
Foundry Agent Service. Când implementezi un agent găzduit (așa cum ai făcut în Lecția 4), Foundry oferă:

- **Resurse de calcul** — mediul de execuție în care rulează codul și instrumentele agentului.
- **Dimensionarea resurselor de calcul** — Foundry gestionează alocarea sandbox-urilor; solicitările din Lecția 4 `azure.yaml` cer
  CPU și memorie pentru fiecare sandbox.
- **Identitate** — o identitate gestionată pentru agent, astfel încât să se autentifice în Azure fără secrete.
- **Observabilitate** — urmărire și telemetrie (vezi secțiunea despre observabilitate din Lecția 3).
- **Gestionarea sesiunilor** — platforma gestionează sesiunile găzduite. Apelanții trebuie totuși să identifice
  conversația, să lege răspunsurile sau să trimită istoricul necesar pentru următoarea interacțiune.

> **Ideea-cheie:** Nu **este necesar** să configurezi o gazdă de capabilități doar pentru a *rula* un
> agent găzduit. Un agent găzduit funcționează imediat pe infrastructura gestionată de Microsoft.

> **Opțiune de găzduire (versiune preliminară).** În mod implicit, Foundry gestionează și resursele de calcul. Dacă
> organizația ta trebuie să ruleze sarcinile agentului în interiorul propriului perimetru Kubernetes, Foundry poate găzdui
> același agent-container pe un cluster **AKS aflat în proprietatea ta**. Astfel, operațiunile clusterului revin ție
> și există diferențe de funcționalitate. Vezi [Lecția 8](../lesson-8-hosted-agents-on-aks/README.md).

### Operarea unui agent găzduit implementat

Din **directorul de implementare inițializat** în Lecția 4, inspectează versiunea și punctul ei final
. `show` indică dacă versiunea este activă; `endpoint show` indică modul în care clienții o pot
accesa. Niciuna dintre comenzi nu trimite o solicitare către model.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Folosește valoarea `agent_session_id` returnată de `create` pentru `SESSION_ID` comanda de mai jos (Bash). Această sesiune este
un sandbox izolat într-o mașină virtuală, **nu** o transcriere. De obicei, prima invocare creează una pentru tine;
creează una explicit când trebuie să pregătești un fișier înainte de prima solicitare.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` eliberează resursele de calcul aflate în uz și păstrează fișierele unei sesiuni obișnuite; `delete` șterge definitiv
sesiunea și fișierele acesteia. Niciuna dintre opțiuni nu înlocuiește ștergerea unei conversații Responses.
Foundry scalează **per sesiune,**, nu per replică: alocarea de CPU și RAM din Lecția 4 este facturată
pentru fiecare sandbox activ, inclusiv în perioadele de inactivitate, până la suspendare. Verifică [disponibilitatea regională a agenților găzduiți
și prețurile](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
înainte de a alege o regiune de implementare. Pentru acest exercițiu nu sunt necesare comutatoare de previzualizare.
Pentru a invoca automat agentul după un temporizator sau un eveniment, vezi [Lecția 10: rutine](../lesson-10-routines/README.md) (în versiune preliminară).
Pentru porți de evaluare a solicitărilor de integrare, teste de verificare rapidă, implementare etapizată și promovare, vezi
[Lecția 13: CI/și CD pentru agenți](../lesson-13-agent-cicd/README.md).

---

## 2. Agent găzduit, agent bazat pe prompt sau mecanism Copilot?

În [Lecția 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), ai ales tipul de agent
înainte de a alege detaliile de implementare. Un **agent găzduit** se referă la *locul în care rulează agentul*, dar
alegerea tipului și a mediului de execuție stabilește și **cine deține orchestration-ul**. Faptul că Foundry asigură găzduirea
nu înseamnă că Foundry definește fluxul de control al codului tău.

| Opțiune în Foundry | Cine deține orchestration-ul? | Ce întreții | Alege această opțiune când |
|---|---|---|---|
| **Agent bazat pe prompt** | Foundry coordonează modelul configurat și instrumentele acceptate | O definiție cu versiuni: model, instrucțiuni și instrumente | Configurarea acoperă sarcina |
| **Agent bazat pe prompt cu mecanism Microsoft Copilot (în versiune preliminară)** | Microsoft operează bucla gestionată, instrumentele, abilitățile, spațiul de lucru sandbox și delegarea încorporată către subagenți | Definiția agentului bazat pe prompt și instrumentele și abilitățile verificate | Ai nevoie de lucrul în mai mulți pași cu instrumente, abilități, fișiere sau comenzi, fără să operezi mediul de execuție |
| **Agent găzduit** | Deții cadrul și fluxul de control al aplicației; Foundry gestionează găzduirea | Cod, container, dependențe, middleware și comportamentul de recuperare | Ai nevoie de stare personalizată, ramificare, aprobări umane, transferuri sau orchestration cu mai mulți agenți |

Mecanismul este o **opțiune de mediu de execuție pentru un agent bazat pe prompt**, nu un alt tip de agent. Agenții bazați pe prompt,
cu sau fără mecanism, sunt invocați prin Responses API. Alege un agent găzduit dacă
trebuie să schimbi cadrul, dependențele sau modelul de proces, în loc să configurezi
bucla gestionată. Reziliența la rulări de lungă durată pentru agenții găzduiți a devenit disponibilă în general la
**28 octombrie 2026**; aplicația ta are în continuare nevoie de puncte de control și de protecție împotriva acțiunilor duplicate.
Nu este activată doar prin păstrarea unei conversații.

> **Ideea-cheie:** Mecanismul Microsoft Copilot din Foundry este în **(versiune preliminară)**. Selectează-l doar la
> crearea agentului; nu este acceptată comutarea unui agent existent. Utilizarea propriului model nu este
> acceptată, iar Microsoft nu recomandă acest mediu de execuție preliminar pentru sarcini de producție.

Separă decizia privind datele. **Gazdele de capabilități** stabilesc în continuare unde sunt păstrate datele acceptate de Agent Service,
indiferent de tipul de agent ales; ele nu selectează motorul de orchestration.
Spațiul de lucru al conversației din mecanism nu înlocuiește stocarea persistentă a rezultatelor, iar o
gazdă de capabilități nu este un comutator pentru redirecționarea tuturor fișierelor sandbox sau a datelor instrumentelor externe.
Verifică limitele de stocare și aprobare ale fiecărui serviciu conectat.

Copilot Studio oferă, de asemenea, mecanismul Microsoft Copilot, alături de mecanismul său standard.
Crearea cu limbaj natural **(în versiune preliminară)**, a abilităților, cârligelor, Code Interpreter nativ și memoriei
**(în versiune preliminară)** are propriile condiții de asistență și facturare Copilot Credits în funcție de utilizare.
Opțiunea de upgrade din Studio **(în versiune preliminară)** creează un agent nou cu mecanism, pornind de la un agent standard, în loc să
comute agentul existent pe loc.
Nu transfera restricțiile versiunii preliminare sau presupunerile de facturare din Foundry pe altă platformă.

---

## 3. Agenți găzduiți și gazde de capabilități

**Agenții găzduiți și gazdele de capabilități rezolvă probleme diferite.**

**Agenții găzduiți** oferă mediul de execuție gestionat de Microsoft, inclusiv resurse de calcul, scalare,
identitate, observabilitate și gestionarea sesiunilor. Nu **ai** nevoie de gazde de capabilități doar pentru a rula
un agent găzduit.

**Gazdele de capabilități** sunt necesare doar dacă vrei ca Agent Service să folosească **resurse deținute de client,
în locul** stocării gestionate de Microsoft. Dacă setările implicite de stocare gestionată de Microsoft, căutare vectorială și persistență a conversațiilor îți sunt potrivite,
stocarea gestionată de Microsoft, căutarea vectorială și persistența conversațiilor, **nu este necesară configurarea
unei gazde de capabilități.**

Dacă organizația ta impune **suveranitatea datelor, controale de conformitate sau stocarea în propriile resurse
Azure Cosmos DB, Azure Storage Account și Azure AI Search,**, atunci
configurezi gazdele de capabilități pentru a conecta Agent Service la acele resurse.
Alege separat configurația de rețea: rețelele private sunt acceptate atât cu configurarea de bază, cât și cu cea standard,
în funcție de [cerințele de rețea](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Într-o propoziție:

> Un **agent găzduit** se referă la *locul în care rulează agentul*. O **gazdă de capabilități** se referă la *locul în care sunt păstrate
> datele agentului*.

| Aspect | Agent găzduit | Gazdă de capabilități |
|---------|--------------|-----------------|
| Resurse de calcul / scalare / identitate | ✅ Furnizate | — |
| Observabilitate / urmărire | ✅ Furnizată | — |
| Gestionarea sesiunilor conversațiilor și firelor de discuție | ✅ Furnizată | Redirecționează *locul în care sunt stocate* |
| Locul de stocare al istoricului conversațiilor | Gestionat implicit de Microsoft | Propriul tău Azure Cosmos DB |
| Locul de stocare al fișierelor încărcate | Gestionat implicit de Microsoft | Propriul tău Azure Storage Account |
| Locul de stocare al încorporărilor vectoriale | Gestionat implicit de Microsoft | Propriul tău Azure AI Search |
| Este necesar pentru a rula un agent? | Doar dacă alegi tipul de agent găzduit | ❌ Nu — opțional |
| Este necesar pentru suveranitatea datelor / Stocare proprie? | ❌ Nu este suficientă de una singură | ✅ Da |

---

## 4. Configurarea de bază și cea standard a agentului

Foundry descrie cele două configurații de date drept **de bază** și **standard** pentru configurarea agentului.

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

### Când să rămâi la configurarea de bază (fără gazdă de capabilități)

- Dezvoltare, prototipare și testare.
- Instrumente interne în care stocarea gestionată de Microsoft respectă politica ta de gestionare a datelor.
- Vrei calea cea mai rapidă către un agent funcțional, cu infrastructură minimă.

### Când ai nevoie de configurarea standard (Gazde de capabilități)

- **Suveranitatea datelor** — datele Agent Service acceptate trebuie să rămână în regiunea abonamentului tău Azure./regiune.
- **Controlul securității** — trebuie să folosești propriile conturi de stocare, baze de date și servicii de căutare.
- **Conformitate** — ai cerințe de reglementare sau organizaționale privind locul în care sunt păstrate datele.

Rețeaua privată nu impune, de una singură, configurarea standard. Atât configurarea de bază, cât și cea standard acceptă
rețele virtuale proprii; configurarea standard plasează suplimentar datele agentului acceptate în resursele tale.

> **Recomandarea Microsoft:** folosește *conturi* și proiecte Foundry separate/pentru configurările standard și
> de bază. Definițiile existente ale agenților, fișierele, conversațiile și depozitele vectoriale **nu sunt
> migrate** când schimbi stocarea. Nu experimenta în proiectul funcțional din Lecția 4.

---

## 5. Cum funcționează gazdele de capabilități

O **gazdă de capabilități** este o subresursă pe care o configurezi la **două niveluri:**: contul **Foundry**
și proiectul **Foundry**. Aceasta îi indică Agent Service unde să stocheze și să proceseze datele agentului:
istoricul conversațiilor, fișierele încărcate și depozitele vectoriale.

Cele mai importante sunt două reguli:

1. **Cont înainte de proiect.** Nu poți crea o gazdă de capabilități la nivel de proiect dacă nu există deja o gazdă de capabilități
   la nivel de cont.
2. **Configurația nu se moștenește.** Agent Service citește efectiv **gazda de capabilități** a proiectului pentru a stabili
   ce resurse de stocare,/conversație/și vectoriale să folosească. Conexiunile la nivel de cont
   sunt *nu* utilizate automat de un proiect — gazda de capabilități a proiectului trebuie să le
   menționeze explicit.

### Conexiunile necesare pentru configurarea standard

Gazdele de capabilități fac referire la **conexiuni** (create în proiectul/contului tău Foundry) care indică spre
resursele tale Azure:

| Proprietatea gazdei de capabilități | Stochează | Resursa ta Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definiții de agent și istoric al conversațiilor | Azure Cosmos DB |
| `storageConnections` | Fișiere încărcate / stocare blob | Azure Storage Account |
| `vectorStoreConnections` | Încorporări vectoriale pentru extragerea informațiilor/căutare | Azure AI Search |
| `aiServicesConnections` *(opțional)* | Implementările propriilor modele | Azure OpenAI |

Fiecare conexiune trebuie să conțină `authType`, `category`, `target` (URL-ul punctului final al **serviciului**, nu ID-ul
resursei), precum și `metadata.ResourceId` (ID-ul complet al resursei Azure) completat, altfel Agent Service
nu poate identifica resursa în timpul execuției.

### Configurarea gazdelor de capabilități (în planul de control)

Pentru un mediu de testare nou, folosește șablonul Bicep Microsoft pentru [configurarea standard](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Acesta furnizează sau conectează serviciile de stocare, configurează conexiunile și atribuirea rolurilor,
și creează gazdele de capabilități în ordinea necesară. Citește parametrii șablonului **înainte de**
implementare: selectează versiunea de model și capacitatea acceptate pentru regiunea ta, în loc să `gpt-5.1` accepți un model implicit, și verifică resursele opționale de telemetrie.
Acestea pot genera costuri
chiar dacă nimeni nu invocă agentul. Folosește [configurarea pentru rețea privată](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
în locul șablonului pentru rețea publică, atunci când este necesar.

Următoarele **Azure Resource Manager** solicitări ilustrează doar cele două gazde de capabilități
resurse; ele nu **creează** serviciile, permisiunile sau conexiunile de bază. Mai întâi
creează gazda de capabilități pentru **cont** și așteaptă finalizarea cu succes a provisionării:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Apoi creează gazda de capabilități pentru **proiect** care face referire la conexiunile tale:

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
> - **O singură gazdă de capabilități pentru fiecare domeniu.** O a doua gazdă în același domeniu returnează `409 Conflict`.
> - **Fără actualizări.** Pentru a schimba configurația, trebuie să **ștergi și să recreezi** gazda de capabilități.
> - **Ștergerea este distructivă.** Ștergerea unei gazde de capabilități elimină accesul agenților la fișierele,
>   conversațiile și depozitele vectoriale către care indica.

### Verifică dacă funcționează

După configurare, rulează o conversație de test și confirmă că:

- Conversațiile apar în **Azure Cosmos DB-ul tău**.
- Fișierele încărcate apar în **contul tău Azure Storage**.
- Datele vectoriale apar în **indexul tău Azure AI Search**.

---

## 6. Gestionarea memoriei și a contextului

„Gestionarea sesiunilor” (o funcționalitate Hosted Agent) și „locul în care sunt stocate firele de conversație” (o gazdă de capabilități
se combină) pentru a-i oferi agentului tău **memorie**:

- O **conversație** Foundry conține elemente de chat ordonate. Ca alternativă, Responses API poate
  lega apelurile în lanț prin `previous_response_id`, ca în testele smoke din Lecția 4. Acest lucru nu este
  același lucru cu stocarea unei stări arbitrare a procesului sau cu memorarea tuturor conversațiilor anterioare.
- În configurația **de bază**, a firului de conversație,/starea conversației se află în spațiul de stocare gestionat de Microsoft.
- În configurația **standard,**, aceeași stare este păstrată în **Azure Cosmos DB-ul tău** prin intermediul
  `threadStorageConnections` — oferindu-ți un istoric al conversațiilor durabil, interogabil și suveran.

Firul de conversație **ChatKit** din Lecția 4 este o înregistrare separată în baza de date SQLite a backendului. Elementele sale
recente sunt redate la următoarea solicitare. O gazdă de capabilități nu **mută** acea
bază de date, urmele, traficul MCP sau datele instrumentelor externe în Cosmos DB. Ține cont separat de aceste copii
atunci când proiectezi politicile de păstrare, acces și ștergere.

**Memorie pe termen lung (versiune preliminară).** O conversație reține un singur chat. Pentru a reține informațiile despre un utilizator
în conversații separate, folosește un depozit de memorie Foundry, prezentat în
[Lecția 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Listă de verificare pentru guvernanță și securitate

Folosește această listă de verificare când treci un agent găzduit de la prototip la producție:

- [ ] **Documentează tipul agentului și alegerea runtime-ului;** nu folosi în producție runtime-uri în versiune preliminară, precum
      Microsoft Copilot harness **(versiunea preliminară)** din Foundry.
- [ ] **Decide între configurația de bază și cea standard** folosind întrebările din §4 — documentează decizia.
- [ ] **Suveranitatea datelor:** dacă este necesară, configurează gazdele de capabilități astfel încât istoricul conversațiilor
      (Cosmos DB), fișierele (Storage)și vectorii (AI Search) să rămână în abonamentul tău/și în regiunea ta.
- [ ] **Rețelistică privată:** alege o configurație de rețea virtuală BYO acceptată pentru configurația de bază sau
      standard și verifică dependențele de ieșire, în loc să presupui că tot traficul instrumentelor rămâne
      în interiorul rețelei tale.
- [ ] **RBAC:** acordă privilegiul minim necesar. Crearea gazdelor de capabilități necesită rolul **Contributor** în
      contul Foundry; atribuirea accesului la resursele Azure necesită rolul **User Access Administrator**
      sau **Owner**.
- [ ] **Guvernanța instrumentelor MCP găzduite:** verifică fiecare server MCP pe care îl poate apela agentul și stabilește un
      **mod de aprobare** (consultă §8). Nu expune niciodată unui agent de producție un instrument extern neverificat.
- [ ] **Observabilitate:** confirmă că urmărirea/telemetriei este activată (în Lecția 3) pentru a putea audita apelurile instrumentelor.
- [ ] **Cost:** Resursele BYO (Cosmos DB, AI Search, Storage) sunt facturate în *abonamentul* tău —
      dimensionează-le și monitorizează-le. În configurația de bază, spațiul de stocare este inclus în serviciul gestionat.

---

## 8. Instrumente MCP găzduite și fluxuri de lucru de aprobare

Agentul de integrare a dezvoltatorilor din Lecția 4 folosește deja un **instrument MCP găzduit** — serverul
[Microsoft Learn MCP](https://learn.microsoft.com/en-us/training/support/mcp) — adăugat cu:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Protocolul **Model Context (MCP)** este un standard deschis care permite unui agent să descopere și să apeleze
instrumente externe printr-o interfață uniformă. **Instrumentele MCP găzduite** permit serviciului Foundry să apeleze un server MCP în numele
agentului. În producție contează două mecanisme de guvernanță:

- **`approval_mode`** — controlează dacă un utilizator/trebuie să aprobe fiecare invocare a unui instrument.
  - `never_require` este convenabil pentru un server de încredere, cu acces doar la citire, precum Microsoft Learn.
  - Pentru serverele care pot **scrie** sau accesa sisteme sensibile, solicită aprobarea, astfel încât apelul să fie
    verificat înainte de executare. Acesta este fluxul tău de **aprobare**.
- **Lista de servere permise** — conectează-te doar la servere MCP pe care le-ai verificat și în care ai încredere. Tratează o adresă
  URL ca pe orice altă dependență de producție.

> **Exercițiu de proiectare:** modifică pe hârtie politica la `always_require`. Unde ai afișa
> numele instrumentului și argumentele, cum ai autentifica persoana care verifică și cum i-ai transmite aprobarea sau respingerea
> agentului? Adaptorul ChatKit exclusiv textual din Lecția 4 nu **implementează** acest schimb dus-întors;
> simpla schimbare a indicatorului nu va crea o interfață de confirmare.

---

## Ce a fost validat

Verificat la 10 decembrie 2026 cu `azd` 1.40.2 și `azure.ai.agents` 1.3.1 într-un proiect Microsoft Foundry temporar, folosind agentul din Lecția 4.
Microsoft Foundry

- **Executat live:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` și `delete --force`.
- **Executat live prin SDK, nu prin CLI:** pentru crearea, listarea și afișarea unei sesiuni. Latența autentificării pe
  mașina de `azd ai agent sessions create`, `list` test a făcut ca apelurile echivalente `show` și
  să eșueze intermitent, așadar [comenzile exacte din](#operate-a-deployed-hosted-agent) Operarea unui agent găzduit implementat
  nu au fost (verificate live pentru aceste trei subcomenzi).
- **deși există în ajutorul CLI:** Netestat (configurația standard cu gazde de capabilități)secțiunile 3–5
  , spațiu de stocare propriu și lista de verificare pentru guvernanță. Tratează aceste secțiuni ca îndrumări de proiectare și verifică fiecare comandă pe pagina Learn asociată
  înainte de a o rula în mediul tău.

---

## Exerciții practice

1. **Clasifică un scenariu.** Pentru fiecare dintre următoarele, decide dacă este vorba de configurația *de bază* sau *standardă* și justifică alegerea:
   (a) o demonstrație la un hackathon, (b) un asistent de integrare în domeniul sănătății care gestionează date cu caracter personal, (c) un bot intern de
   întrebări frecvente, (d) un agent bancar care trebuie să păstreze toate datele în regiune.
2. **Reprezintă stocarea.** Pentru agentul din Lecția 4, enumeră proprietatea gazdei de capabilități care ar stoca
   datele pentru (a) istoricul conversațiilor, (b) fișierele încărcate ale angajaților, (c) încorporările vectoriale.
3. **Proiectează un flux de lucru de aprobare.** Adaugă agentului un instrument MCP ipotetic „creează un tichet Jira”.
   Ce `approval_mode` ai folosi și de ce?
4. **Compromisul legat de costuri.** Scrie două sau trei propoziții despre implicațiile asupra costurilor ale trecerii de la configurația de bază
   la cea standard pentru un agent cu trafic intens.
5. **Clasifică un scenariu: agent prompt, agent prompt + Copilot harness sau agent găzduit.**
   Alege pentru (a) un bot de întrebări frecvente care folosește instrumente de căutare acceptate, (b) un experiment disponibil doar în versiune preliminară, care cercetează
   fișiere folosind competențe și comenzi shell și (c) un flux de lucru de integrare în producție cu componente middleware personalizate, aprobări și transferuri către specialiști. Explică cine controlează orchestrarea și de ce versiunea preliminară
   Microsoft Copilot harness
   din Foundry nu este o opțiune pentru producție. **(versiune preliminară)** din Foundry nu este o opțiune pentru producție.

---

## Resurse

- [Șablon Bicep pentru configurația standard și cerințe preliminare](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Gazde de capabilități — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Configurarea standard a agentului (pregătire enterprise încorporată)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Folosește-ți propriile resurse](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Configurează mediul agentului (configurație de bază vs standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Configurează rețelistică privată pentru Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Adaugă o conexiune la proiectul tău](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Serverul Microsoft Learn MCP](https://learn.microsoft.com/training/support/mcp)
- [Protocolul Model Context](https://modelcontextprotocol.io/)
- [Prezentare generală Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenți prompt în Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Folosește Microsoft Copilot harness cu agenți prompt (versiune preliminară)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunțul Microsoft Copilot harness și reziliența agenților găzduiți](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenți susținuți de Microsoft Copilot harness în Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compară agenții declarativi și cei cu motor personalizat pentru Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrarea Microsoft Agent Framework cu Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Reziliența agenților găzduiți cu execuție de lungă durată](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Opțiuni de rețelistică pentru Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Agent găzduit pe propriul cluster AKS (versiune preliminară)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — consultă [Lecția 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harness-uri în Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Treci la Microsoft Copilot harness în Copilot Studio (versiune preliminară)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Curățare:** Dacă ai provisionat un mediu de laborator dedicat, verifică resursele și șterge grupul de resurse al laboratorului
la final. Ștergerea doar a agentului nu oprește facturarea resurselor BYO pentru
căutare, bază de date, stocare sau monitorizare. Nu șterge resurse partajate.

**Anterior:** [Lecția 4 — Implementarea agentului](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Următorul:** [Lecția 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->