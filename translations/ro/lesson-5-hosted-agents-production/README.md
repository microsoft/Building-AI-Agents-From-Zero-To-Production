# Lecția 5: Agenți găzduiți pentru producție — stocare, memorie și guvernanță

În [Lecția 4](../lesson-4-agentdeployment/README.md) ai implementat agentul pentru integrarea dezvoltatorilor
ca **agent găzduit Microsoft Foundry** și ai pus un frontend ChatKit în fața lui. Acea
lecție a răspuns la întrebarea *„cum public un agent?”*. Această lecție răspunde la întrebările care urmează
într-o întreprindere: **Unde sunt stocate datele agentului meu? Cine le controlează? Cum respect cerințele de conformitate,
rețelistică și guvernanță?**

Cea mai importantă idee din această lecție este diferența dintre un **agent găzduit** și o
**gazdă de capabilități** — două concepte ușor de confundat, dar care rezolvă probleme complet diferite
.

## Obiective de învățare

La sfârșitul acestei lecții, vei putea:

- Să explici ce îți oferă un **agent găzduit** (execuție gestionată de Microsoft) și ce **nu** îți oferă.
- Să explici ce este o **gazdă de capabilități** și când ai nevoie de una.
- Să alegi între **configurarea de bază a agentului** (stocare gestionată de Microsoft) și **configurarea standard a agentului**
  (folosești propriile resurse Azure).
- Să înțelegi cum sunt păstrate **istoricul conversațiilor, încărcările de fișiere și depozitele vectoriale** și cum
  să le redirecționezi către propriul Azure Cosmos DB, Azure Storage și Azure AI Search.
- Să aplici controale de guvernanță: suveranitatea datelor, rețelistică privată și **aprobarea instrumentelor MCP găzduite**.

---

## Cerințe preliminare

1. Ai finalizat [Lecția 4](../lesson-4-agentdeployment/README.md) — ai implementat un agent găzduit.
2. Un proiect **Microsoft Foundry** și un cont Azure cu permisiunea de a crea resurse
   (Cosmos DB, Storage, Azure AI Search) și de a atribui roluri în abonament/grupul de resurse.
3. **Azure CLI** autentificat: `az login` (și `az account set --subscription <id>` dacă ai
   mai multe abonamente).
4. **Azure Developer CLI** (`azd`) instalat — folosit pentru fluxul de provisionare a configurării standard.
5. **Python 3.12+** cu dependențele cursului instalate (`pip install -r ../requirements.txt`).
6. O implementare de model actuală, care nu a fost retrasă (de exemplu `gpt-5.1`). Evită GPT-4o / GPT-4.1 retrase.

> Această lecție se concentrează în principal pe concepte și pe planul de control. O poți parcurge integral fără
> să provizionezi nimic, apoi să folosești exercițiile practice atunci când ești gata să configurezi o
> configurare standard.

---

## 1. Agenți găzduiți: ce gestionează Foundry în locul tău

Un **agent găzduit** este un agent al cărui *mediu de execuție* este gestionat integral de serviciul
Microsoft Foundry Agent Service. Când implementezi un agent găzduit (așa cum ai făcut în Lecția 4), Foundry oferă:

- **Resurse de calcul** — mediul de execuție care rulează codul și instrumentele agentului.
- **Scalare** — numărul de replici crește și scade în funcție de încărcare (vezi `agent.yaml` `scale` în Lecția 4).
- **Identitate** — o identitate gestionată pentru agent, astfel încât să se autentifice la Azure fără secrete.
- **Observabilitate** — urmărire și telemetrie (vezi secțiunea despre observabilitate din Lecția 3).
- **Gestionarea sesiunilor** — fire/conversații, astfel încât conversațiile cu mai multe schimburi „să-și amintească” schimburile anterioare.

> **Ideea-cheie:** Nu trebuie să configurezi o gazdă de capabilități doar pentru a *rula* un
> agent găzduit. Un agent găzduit funcționează imediat pe infrastructura gestionată de Microsoft.

---

## 2. Agenți găzduiți și gazde de capabilități

**Agenții găzduiți și gazdele de capabilități rezolvă probleme diferite.**

**Agenții găzduiți** oferă mediul de execuție gestionat de Microsoft, inclusiv resurse de calcul, scalare,
identitate, observabilitate și gestionarea sesiunilor. Nu ai nevoie de gazde de capabilități doar pentru a rula
un agent găzduit.

**Gazdele de capabilități** sunt necesare numai când vrei ca Agent Service să folosească **resurse
deținute de client** în locul stocării gestionate de Microsoft. Dacă ești mulțumit de stocarea gestionată implicit de Microsoft,
căutarea vectorială și păstrarea conversațiilor, **nu este necesară nicio configurare a
gazdei de capabilități.**

Dacă organizația ta impune **suveranitatea datelor, rețelistică privată, controale de conformitate sau
stocarea în propriile resurse Azure Cosmos DB, Azure Storage Account și Azure AI Search**, atunci
configurezi gazde de capabilități pentru a conecta Agent Service la aceste resurse.

Într-o singură propoziție:

> Un **agent găzduit** ține de *locul în care rulează agentul*. O **gazdă de capabilități** ține de *locul în care se află datele
> agentului*.

| Aspect | Agent găzduit | Gazdă de capabilități |
|---------|--------------|-----------------|
| Resurse de calcul / scalare / identitate | ✅ Furnizate | — |
| Observabilitate / urmărire | ✅ Furnizate | — |
| Gestionarea sesiunilor conversațiilor și firelor | ✅ Furnizată | Redirecționează *locul de stocare* |
| Locul de stocare a istoricului conversațiilor | Gestionat implicit de Microsoft | Propriul Azure Cosmos DB |
| Locul de stocare a fișierelor încărcate | Gestionat implicit de Microsoft | Propriul Azure Storage Account |
| Locul de stocare a încorporărilor vectoriale | Gestionat implicit de Microsoft | Propriul Azure AI Search |
| Necesară pentru a rula un agent? | ✅ Da (este *gazda* agentului) | ❌ Nu — opțională |
| Necesară pentru suveranitatea datelor / propriul spațiu de stocare? | ❌ Nu este suficientă de una singură | ✅ Da |

---

## 3. Configurarea de bază și cea standard a agentului

Foundry descrie cele două configurații de date drept configurarea **de bază** și **standard** a agentului.

```mermaid
flowchart TD
    Q{"Do you need data sovereignty,<br/>private networking, or storage<br/>in your own Azure resources?"}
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

### Când să păstrezi configurarea de bază (fără gazdă de capabilități)

- Dezvoltare, prototipare și testare.
- Instrumente interne pentru care stocarea gestionată de Microsoft respectă politica ta de gestionare a datelor.
- Vrei cea mai rapidă cale către un agent funcțional, cu infrastructură minimă.

### Când ai nevoie de configurarea standard (gazde de capabilități)

- **Suveranitatea datelor** — toate datele agentului trebuie să rămână în abonamentul/regiunea ta Azure.
- **Controlul securității** — trebuie să-ți folosești propriile conturi de stocare, baze de date și servicii de căutare.
- **Conformitate** — ai cerințe de reglementare sau organizaționale privind locul în care sunt păstrate datele.
- **Rețelistică privată** — traficul trebuie să rămână în rețeaua virtuală (propria rețea virtuală).

> **Recomandarea Microsoft:** folosește conturi/proiecte Foundry *separate* pentru configurarea standard și cea
> de bază. Evită să combini tipurile de configurare în același cont Foundry.

---

## 4. Cum funcționează gazdele de capabilități

O **gazdă de capabilități** este o subresursă pe care o configurezi la **două niveluri**: la **nivel de cont**
Foundry și la nivel de **proiect** Foundry. Aceasta îi indică Agent Service unde să stocheze și să proceseze datele agentului:
istoricul conversațiilor, încărcările de fișiere și depozitele vectoriale.

Cele mai importante două reguli:

1. **Contul înaintea proiectului.** Nu poți crea o gazdă de capabilități la nivel de proiect dacă nu există deja o
   gazdă de capabilități la nivel de cont.
2. **Configurația nu se moștenește.** Agent Service citește efectiv gazda de capabilități de la nivel de **proiect**
   pentru a decide ce resurse de stocare/conversații/vectori să folosească. Conexiunile de la nivel de cont
   *nu* sunt folosite automat de un proiect — gazda de capabilități a proiectului trebuie să
   facă referire explicită la ele.

### Conexiunile necesare pentru o configurare standard

Gazdele de capabilități fac referire la **conexiuni** (create în contul/proiectul Foundry) care indică spre
resursele tale Azure:

| Proprietatea gazdei de capabilități | Ce stochează | Resursa ta Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definițiile agentului + istoricul conversațiilor | Azure Cosmos DB |
| `storageConnections` | Încărcări de fișiere / stocare blob | Azure Storage Account |
| `vectorStoreConnections` | Încorporări vectoriale pentru regăsire/căutare | Azure AI Search |
| `aiServicesConnections` *(opțională)* | Propriile implementări de modele | Azure OpenAI |

Fiecare conexiune trebuie să aibă completate `authType`, `category`, `target` (URL-ul **endpointului** serviciului, nu
ID-ul resursei) și `metadata.ResourceId` (ID-ul complet al resursei Azure), altfel Agent Service
nu poate rezolva resursa în timpul execuției.

### Configurarea gazdelor de capabilități (planul de control)

Gazdele de capabilități sunt gestionate în prezent prin **Azure Resource Manager REST API** (încă nu există
un SDK pentru gestionarea gazdelor de capabilități). Mai întâi creează gazda de capabilități de la nivel de **cont**:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Apoi creează gazda de capabilități de la nivel de **proiect**, care face referire la conexiunile tale:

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

> **Limitări de reținut:**
> - **O singură gazdă de capabilități pentru fiecare nivel.** A doua gazdă la același nivel returnează `409 Conflict`.
> - **Fără actualizări.** Pentru a schimba configurația, trebuie să **ștergi și să recreezi** gazda de capabilități.
> - **Ștergerea este distructivă.** Ștergerea unei gazde de capabilități elimină accesul agenților la fișiere,
>   conversații și depozite vectoriale la care aceasta făcea trimitere.

### Verifică dacă funcționează

După configurare, inițiază o conversație de test și confirmă că:

- Conversațiile apar în **Azure Cosmos DB-ul tău**.
- Fișierele încărcate apar în **contul tău Azure Storage**.
- Datele vectoriale apar în **indexul tău Azure AI Search**.

---

## 5. Gestionarea memoriei și a contextului

„Gestionarea sesiunilor” (o funcționalitate a agentului găzduit) și „locul de stocare a firelor” (o
responsabilitate a gazdei de capabilități) se combină pentru a oferi agentului **memorie**:

- Un **fir** (conversație) păstrează schimburile unei conversații în ordine. Firele Responses API grupează apelurile
  prin `previous_response_id` (ai văzut acest lucru în testele de verificare rapidă din Lecția 4).
- În **configurarea de bază**, starea firului/conversației se află în stocarea gestionată de Microsoft.
- În **configurarea standard**, aceeași stare este păstrată în **propriul tău Azure Cosmos DB** prin
  `threadStorageConnections` — oferindu-ți un istoric al conversațiilor durabil, interogabil și suveran.

Aceasta este diferența dintre un agent care „își amintește în cadrul unei sesiuni” și un sistem
de întreprindere în care fiecare conversație este păstrată în propriul tău perimetru de conformitate.

---

## 6. Listă de verificare pentru guvernanță și securitate

Folosește această listă de verificare când treci un agent găzduit de la prototip la producție:

- [ ] **Decide între configurarea de bază și cea standard** folosind întrebările din §3 — documentează decizia.
- [ ] **Suveranitatea datelor:** dacă este necesară, configurează gazde de capabilități astfel încât istoricul conversațiilor
      (Cosmos DB), fișierele (Storage) și datele vectoriale (AI Search) să rămână în abonamentul/regiunea ta.
- [ ] **Rețelistică privată:** pentru configurarea standard, restricționează traficul cu propria rețea virtuală
      astfel încât datele să nu poată părăsi rețeaua (ajută la prevenirea exfiltrării datelor).
- [ ] **RBAC:** acordă privilegii minime. Crearea gazdelor de capabilități necesită rolul **Contributor** în
      contul Foundry; atribuirea accesului la resursele tale Azure necesită rolul **User Access Administrator**
      sau **Owner**.
- [ ] **Guvernanța instrumentelor MCP găzduite:** verifică fiecare server MCP pe care îl poate apela agentul și stabilește un
      **mod de aprobare** (vezi §7). Nu expune niciodată unui agent de producție un instrument extern neverificat.
- [ ] **Observabilitate:** confirmă că urmărirea/telemetria este activată (Lecția 3), astfel încât să poți audita apelurile instrumentelor.
- [ ] **Cost:** resursele proprii (Cosmos DB, AI Search, Storage) sunt facturate în *abonamentul tău* —
      dimensionează-le și monitorizează-le. În configurarea de bază, stocarea este inclusă în serviciul gestionat.

---

## 7. Instrumente MCP găzduite și fluxuri de aprobare

Agentul pentru integrarea dezvoltatorilor din Lecția 4 folosește deja un **instrument MCP găzduit** — serverul
[Microsoft Learn MCP server](https://learn.microsoft.com/api/mcp) — adăugat astfel:

```python
client.get_mcp_tool(
    name="Microsoft Learn MCP",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

**Model Context Protocol (MCP)** este un standard deschis care permite unui agent să descopere și să apeleze
instrumente externe printr-o interfață uniformă. **Instrumentele MCP găzduite** permit Foundry să apeleze un server MCP în numele
agentului. Două mecanisme de guvernanță sunt importante în producție:

- **`approval_mode`** — controlează dacă un om/apelant trebuie să aprobe fiecare invocare a unui instrument.
  - `never_require` este convenabil pentru un server de încredere, cu acces doar în citire, precum Microsoft Learn.
  - Pentru serverele care pot **scrie** sau accesa sisteme sensibile, impune aprobarea, astfel încât apelul să fie
    verificat înainte de executare. Acesta este **fluxul de aprobare**.
- **Lista de servere permise** — conectează-te numai la servere MCP pe care le-ai verificat și în care ai încredere. Tratează un URL MCP
  ca pe orice altă dependență de producție.

> **Încearcă:** modifică `approval_mode` al agentului din Lecția 4 astfel încât să solicite aprobare, reimplementează-l și
> observă cum apelurile instrumentelor se opresc acum pentru confirmare înainte de a fi executate.

---

## Exerciții practice

1. **Clasifică un scenariu.** Pentru fiecare dintre următoarele, alege configurarea *de bază* sau *standard* și justifică alegerea:
   (a) o demonstrație la un hackathon, (b) un asistent pentru integrarea în sistemul medical care gestionează date cu caracter personal, (c) un bot intern
   pentru întrebări frecvente, (d) un agent bancar care trebuie să păstreze toate datele în regiune.
2. **Identifică locul de stocare.** Pentru agentul din Lecția 4, indică ce proprietate a gazdei de capabilități ar stoca
   (a) istoricul conversațiilor, (b) fișierele angajaților încărcate, (c) încorporările vectoriale.
3. **Proiectează un flux de aprobare.** Adaugă agentului un instrument MCP ipotetic „creează un tichet Jira”.
   Ce `approval_mode` ai folosi și de ce?
4. **Compromisul privind costurile.** Scrie două sau trei propoziții despre implicațiile asupra costurilor ale trecerii de la configurarea de bază
   la cea standard pentru un agent cu trafic ridicat.

---

## Resurse

- [Gazde de capabilități — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Configurarea standard a agentului (pregătire pentru întreprinderi integrată)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Folosește-ți propriile resurse](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Configurați mediul agentului (de bază vs. standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Configurați rețeaua privată pentru Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Adăugați o conexiune la proiect](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Serverul MCP Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Protocolul Contextului Modelului](https://modelcontextprotocol.io/)

---

**Anterior:** [Lecția 4 — Implementarea agentului](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Următorul:** [Lecția 6 — Trusa de instrumente Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->