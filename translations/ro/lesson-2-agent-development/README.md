# Lecția 2 Dezvoltarea Agenților  

În Lecția 1 ai asociat întrebările de integrare cu instrumentele. Aici îți vei configura primul agent local, vei verifica un răspuns folosind directorul angajaților și vei vedea cum un coordonator transmite o solicitare unui specialist.

## Unelte și Instrucțiuni de Configurare  

### Microsoft Foundry  

Exemplele rulează în procesul dvs. Python și folosesc [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) pentru inferența modelelor și instrumente găzduite. Deschiderea DevUI-ului acestora nu implementează un agent. Trimiterea mesajelor și stocarea fișierelor pot genera costuri.

### Modele OpenAI  

Exemplele de cod ale agenților din acest curs sunt configurate să utilizeze modele OpenAI prin [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Urmați [Configurați resursele Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) pentru a implementa `gpt-5.1` pentru chat. Pentru solicitările de programare, implementați și `gpt-5-codex` în același proiect. Notați **numele implementărilor**, care nu trebuie să fie neapărat numele modelelor.

### Microsoft Agent Framework  

Așa cum s-a menționat anterior, vom folosi [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) atât pentru a crea, cât și pentru a orchestra agenții noștri AI.  

Din rădăcina depozitului, creați un mediu virtual cu **Python 3.12 sau o versiune ulterioară** și activați-l. Apoi instalați pachetele de curs cu versiunile fixate:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autentificarea cu Azure  

Agenții se autentifică la Microsoft Foundry folosind acreditările Azure CLI  
(`AzureCliCredential`), deci trebuie să vă autentificați înainte de a rula orice exemplu:  

```bash
az login
# Dacă aveți mai multe abonamente, selectați-l pe cel care corespunde proiectului dumneavoastră Foundry:
az account set --subscription "<your-subscription-id>"
```
  
Asigurați-vă că contul dvs. are rolul **Foundry User** în proiectul Foundry pentru a putea crea
și testa agenți. Acest rol era denumit anterior **Azure AI User**; ; ID-ul său de rol și permisiunile de bază
au rămas neschimbate. Consultați [controlul accesului bazat pe roluri din Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
dacă portalul încă afișează numele vechi în timpul implementării treptate a redenumirii.

### Configurați variabilele .env  

Pentru a rula exemplele de cod din acest curs, va trebui să creați un fișier `.env` în directorul rădăcină al acestui proiect.  

Pentru a fi mai ușor, puteți copia fișierul `.env.example` oferit:  

```bash
cp .env.example .env
``` 
  
Completați aceste setări de implementare:

| Variabilă | Ce este | Unde o găsești |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Foundry-ul tău **proiect** endpoint, care se termină în `/api/projects/<project>` | Portalul Foundry → proiectul tău → **Prezentare generală** → *Endpointuri* |
| `FOUNDRY_MODEL` | Numele implementării modelului pe care rulează agenții tăi (de exemplu `gpt-5.1`) | Portalul Foundry → **Modele + endpointuri** |
| `FOUNDRY_CODING_MODEL` | Implementarea utilizată pentru programare (valoarea implicită este `gpt-5-codex`) | Același proiect → **Modele + endpointuri** |

### Creați magazinul vectorial pentru angajați  

Agentul pentru angajați, fluxul de predare și căutarea din Lecția 3 interoghează un director de angajați stocat într-un
Microsoft Foundry **depozit vectorial**. Creați-l o singură dată și copiați ID-ul pe care îl afișează în propriul `.env`
ca `VECTOR_STORE_ID` (rulați din rădăcina depozitului, astfel încât să preia `.env`):

```bash
python setup_vector_store.py
```

Ambele puncte de intrare pentru configurare încarcă același [`data/employees.md`](../data/employees.md) într-un magazin nou; rulați doar unul. Dacă utilizați propriul cont de stocare, verificați [permisiunile pentru căutarea fișierelor](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), inclusiv **Storage Blob Data Contributor** pentru încărcări.

### Rulați un exemplu  

Fiecare agent rulează propria interfață locală DevUI. De exemplu:  

```bash
python lesson-2-agent-development/employee-search-agent.py
```
  
Deschideți `http://localhost:8090`. Dacă DevUI vă solicită un token bearer, lipiți **tokenul local DevUI** din terminal, nu acreditările Azure sau GitHub. Încercați „Cine gestionează echipa de inginerie AI?” și verificați răspunsul în raport cu [`data/employees.md`](../data/employees.md). Opriți serverul cu Ctrl+C. Reutilizați depozitul vectorial pentru Lecția 3; eliminați-l și fișierul încărcat din proiect după ce terminați cursul.

## Agenții din această lecție  

Fiecare exemplu este un agent independent construit cu Microsoft Agent Framework. Împreună  
implementează scenariile pe care le-ați proiectat în [Lecția 1](../lesson-1-agent-design/README.md):  

| Exemplu | Scenariul lecției 1 | Instrument utilizat | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenariul 1 — Căutarea angajaților | găzduit în Foundry **căutare în fișiere** peste un depozit vectorial | 8090 |
| `task-recommendation-agent.py` | Scenariul 2 — Recomandarea de sarcini | **GitHub MCP** server (instrument MCP găzduit) | 8095 |
| `azure-learning-agent.py` | Scenariul 3 — Asistent de programare (cercetare) | **Microsoft Learn MCP** server (instrument MCP găzduit) | 8092 |
| `coding-agent.py` | Scenariul 3 — Asistent de programare (programare) | Model de programare direct; fără instrumentul Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Agent de sprijin | Learn MCP + raționament | 8091 |
| `agent-orchestration.py` | Gestionează întrebări despre oameni, învățare și programare (nu apelează GitHub) | multi-agent **transfer** orchestrare | 8094 |

Pentru a încerca o predare, porniți `python lesson-2-agent-development/agent-orchestration.py` și deschideți portul 8094. Întrebați „Arătați-mi un exemplu Python de Azure Function declanșată prin HTTP.” Urmăriți cum trierea predă sarcina agentului de învățare pentru documentație, apoi agentului de programare pentru un fragment de cod. Verificați codul generat înainte de a-l rula.

> **Notă despre agentul de recomandare a sarcinilor.** `task-recommendation-agent.py` necesită un
> `GITHUB_PERSONAL_ACCESS_TOKEN` în contul tău `.env` (creează unul la
> <https://github.com/settings/personal-access-tokens/new>). Acesta citește activitatea recentă a unui dezvoltator:
> commiturile GitHub și problemele deschise din depozitul specificat de tine. Folosește un token cu granularitate fină și durată scurtă
> cu acces doar pentru citire **Contents** și **Issues** acces numai la depozitele dorite.
> Agentul transmite tokenul prin Foundry către GitHub. Nu îl lipi în DevUI.

Pentru a compara acești agenți care rulează în proces cu o resursă cu versiuni din Foundry, continuă la [exemplele cu agentul cu prompt salvat și harness-ul Microsoft Copilot](./saved-agents/README.md). Pentru a-i permite unui utilizator să vorbească cu un agent în loc să tasteze, vezi [Lecția 11: agenți vocali](../lesson-11-voice-agents/README.md).

## Resurse

- [Prezentare generală a Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenți bazați pe prompturi în Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizarea cadrului Microsoft Copilot cu agenți bazați pe prompturi (versiune preliminară)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunț privind cadrul Microsoft Copilot și reziliența agenților găzduiți](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenți bazați pe cadrul Microsoft Copilot în Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compararea agenților declarativi cu agenții cu motor personalizat pentru Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrarea Microsoft Agent Framework cu Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Controlul accesului bazat pe roluri în Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->