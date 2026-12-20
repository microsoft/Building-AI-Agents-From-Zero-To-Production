# Lecția 2: Dezvoltarea agenților

În Lecția 1, ai asociat întrebările de onboarding cu instrumentele. Aici îți vei configura primul agent local, vei verifica un răspuns folosind directorul angajaților și vei vedea cum un coordonator transmite o solicitare unui specialist.

## Instrumente și instrucțiuni de configurare

### Microsoft Foundry

Exemplele rulează în procesul Python și folosesc [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) pentru inferența modelului și instrumentele găzduite. Deschiderea DevUI nu implementează un agent. Trimiterea mesajelor și stocarea fișierelor pot genera costuri.

### Modele OpenAI

Exemplele de cod pentru agenți din acest curs sunt configurate să folosească modele OpenAI prin intermediul [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Urmați [Configurarea resurselor Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) pentru a implementa `gpt-5.1` pentru chat. Pentru solicitări de programare, implementați și `gpt-5-codex` în același proiect. Notați **numele implementărilor**, care nu trebuie să fie neapărat numele modelelor.

### Microsoft Agent Framework

După cum am menționat anterior, vom folosi [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) atât pentru a crea, cât și pentru a orchestra agenții noștri AI.

Din rădăcina depozitului, creați un mediu virtual cu **Python 3.12 sau o versiune ulterioară** și activați-l. Apoi instalați pachetele fixate ale cursului:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autentificarea cu Azure

Agenții se autentifică în Microsoft Foundry folosind acreditările Azure CLI
(`AzureCliCredential`); prin urmare, trebuie să vă conectați înainte de a rula orice exemplu:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Asigurați-vă că rolul contului dvs. în proiectul Foundry este **Foundry User** pentru ca acesta să poată crea
și testa agenți. Anterior, acest rol se numea **Azure AI User**; ; ID-ul rolului și
permisiunile de bază [au rămas neschimbate. Consultați](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
Controlul accesului bazat pe roluri în Foundry

### dacă portalul încă afișează vechiul nume în timpul tranziției.

Configurarea variabilelor .env `.env` Pentru a rula exemplele de cod din acest curs, va trebui să creați un 

fișier în directorul rădăcină al acestui proiect. `.env.example` Pentru a simplifica lucrurile, puteți copia fișierul

```bash
cp .env.example .env
``` 

furnizat:

| Variabilă | Ce reprezintă | Unde se găsește |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Punctul final al proiectului **Foundry** care se termină în `/api/projects/<project>` | Portalul Foundry → proiectul dvs. → **Prezentare generală** → *Puncte finale* |
| `FOUNDRY_MODEL` | Numele implementării modelului pe care îl folosesc agenții (de exemplu `gpt-5.1`) | Portalul Foundry → **Modele + puncte finale** |
| `FOUNDRY_CODING_MODEL` | Implementarea folosită pentru programare (implicit `gpt-5-codex`) | Același proiect → **Modele + puncte finale** |

### Crearea magazinului vectorial pentru angajați

Agentul pentru angajați, fluxul de lucru de transfer și Lecția 3 caută într-un director al angajaților stocat într-un
Microsoft Foundry **magazin vectorial**. Creați-l o singură dată și copiați ID-ul afișat în `.env`
ca `VECTOR_STORE_ID` (rulați din rădăcina depozitului, pentru a prelua `.env`):

```bash
python setup_vector_store.py
```

Ambele puncte de intrare pentru configurare încarcă același [`data/employees.md`](../data/employees.md) într-un magazin nou; rulați doar unul. Dacă folosiți propriul cont de stocare, verificați [permisiunile de căutare a fișierelor](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), inclusiv permisiunea **Storage Blob Data Contributor** pentru încărcări.

### Rularea unui exemplu

Fiecare agent rulează propriul DevUI local. De exemplu:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Deschideți `http://localhost:8090`. Dacă DevUI solicită un token de tip bearer, lipiți **tokenul DevUI local** din terminal, nu acreditările Azure sau GitHub. Încercați „Cine conduce echipa de inginerie AI?” și verificați răspunsul folosind [`data/employees.md`](../data/employees.md). Opriți serverul cu Ctrl+C. Reutilizați magazinul vectorial pentru Lecția 3; la finalul cursului, eliminați-l împreună cu fișierul încărcat din proiect.

## Agenții din această lecție

Fiecare exemplu este un agent independent creat cu Microsoft Agent Framework. Împreună, aceștia
implementează scenariile proiectate în [Lecția 1](../lesson-1-agent-design/README.md):

| Exemplu | Scenariul din Lecția 1 | Instrument folosit | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenariul 1 — Căutare de angajați | Găzduit în Foundry **căutare de fișiere** într-un magazin vectorial | 8090 |
| `task-recommendation-agent.py` | Scenariul 2 — Recomandarea sarcinilor | **GitHub MCP** server (instrument MCP găzduit) | 8095 |
| `azure-learning-agent.py` | Scenariul 3 — Asistent de programare (cercetare) | **Microsoft Learn MCP** server (instrument MCP găzduit) | 8092 |
| `coding-agent.py` | Scenariul 3 — Asistent de programare (programare) | Model de programare folosit direct; fără instrument Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Agent de asistență | Learn MCP + raționament | 8091 |
| `agent-orchestration.py` | Direcționează întrebările despre persoane, învățare și programare (nu apelează GitHub) | Transfer între mai mulți agenți **transfer** orchestrare | 8094 |

Pentru a încerca un transfer, porniți `python lesson-2-agent-development/agent-orchestration.py` și deschideți portul 8094. Întrebați „Arată-mi un exemplu Python de funcție Azure declanșată de o solicitare HTTP.” Urmăriți cum agentul de triere transferă solicitarea agentului de învățare pentru documentație, apoi agentului de programare pentru un fragment de cod. Verificați codul generat înainte de a-l rula.

> **Notă despre agentul de recomandare a sarcinilor.** `task-recommendation-agent.py` necesită un
> `GITHUB_PERSONAL_ACCESS_TOKEN` în contul dvs. `.env` (creați unul la
> <https://github.com/settings/personal-access-tokens/new>). Acesta citește activitatea recentă a unui dezvoltator:
> commit-urile GitHub și problemele deschise din depozitul specificat. Folosiți un token cu acces doar la citire, cu durată scurtă
> și permisiunile **Contents** și **Issues** numai pentru depozitele dorite.
> Agentul transmite tokenul prin Foundry către GitHub. Nu îl lipiți în DevUI.

Pentru a compara acești agenți care rulează în proces cu o resursă cu versiuni în Foundry, continuați la exemplele despre [agentul cu prompt salvat și infrastructura Microsoft Copilot](./saved-agents/README.md). Pentru a permite unui utilizator să vorbească cu un agent în loc să tasteze, consultați [Lecția 11: agenți vocali](../lesson-11-voice-agents/README.md).

## Resurse

- [Prezentare generală a Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenți cu prompt în Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizarea infrastructurii Microsoft Copilot cu agenți cu prompt (previzualizare)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunțul despre infrastructura Microsoft Copilot și reziliența agenților găzduiți](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenți susținuți de infrastructura Microsoft Copilot în Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compararea agenților declarativi cu cei cu motor personalizat pentru Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrarea Microsoft Agent Framework cu Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Controlul accesului bazat pe roluri în Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->