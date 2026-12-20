# Construirea agenților AI de la zero până la producție

![Construirea agenților AI de la zero până la producție](../../translated_images/ro/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Suport multilingv

#### Traduceri întreținute cu ajutorul [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabă](../ar/README.md) | [Bengaleză](../bn/README.md) | [Bulgară](../bg/README.md) | [Birmană (Myanmar)](../my/README.md) | [Chineză (Simplificată)](../zh-CN/README.md) | [Chineză (Tradițională, Hong Kong)](../zh-HK/README.md) | [Chineză (Tradițională, Macao)](../zh-MO/README.md) | [Chineză (Tradițională, Taiwan)](../zh-TW/README.md) | [Croată](../hr/README.md) | [Cehă](../cs/README.md) | [Daneză](../da/README.md) | [Neerlandeză](../nl/README.md) | [Estonă](../et/README.md) | [Finlandeză](../fi/README.md) | [Franceză](../fr/README.md) | [Germană](../de/README.md) | [Greacă](../el/README.md) | [Ebraică](../he/README.md) | [Hindi](../hi/README.md) | [Maghiară](../hu/README.md) | [Indoneziană](../id/README.md) | [Italiană](../it/README.md) | [Japoneză](../ja/README.md) | [Kannada](../kn/README.md) | [Khmeră](../km/README.md) | [Coreeană](../ko/README.md) | [Lituaniană](../lt/README.md) | [Malaeză](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepaleză](../ne/README.md) | [Pidgin nigerian](../pcm/README.md) | [Norvegiană](../no/README.md) | [Persană (Farsi)](../fa/README.md) | [Poloneză](../pl/README.md) | [Portugheză (Brazilia)](../pt-BR/README.md) | [Portugheză (Portugalia)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Română](./README.md) | [Rusă](../ru/README.md) | [Sârbă (Chirilică)](../sr/README.md) | [Slovacă](../sk/README.md) | [Slovenă](../sl/README.md) | [Spaniolă](../es/README.md) | [Swahili](../sw/README.md) | [Suedeză](../sv/README.md) | [Tagalog (Filipineză)](../tl/README.md) | [Tamilă](../ta/README.md) | [Telugu](../te/README.md) | [Thailandeză](../th/README.md) | [Turcă](../tr/README.md) | [Ucraineană](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnameză](../vi/README.md)

> **Preferi să clonezi local??**
>
> Acest depozit include traduceri în peste 50 de limbi, ceea ce mărește semnificativ dimensiunea descărcării. Pentru a-l clona fără traduceri, folosește checkout-ul parțial:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> Astfel obții tot ce îți trebuie pentru a parcurge cursul, cu o descărcare mult mai rapidă.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Un curs care te învață elementele fundamentale ale ciclului de dezvoltare a agenților AI

[![Licență GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Contributori GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Probleme GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Solicitări de extragere GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Contribuțiile prin PR sunt binevenite](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 Noțiuni introductive

Acest curs cuprinde lecții despre elementele fundamentale ale construirii și implementării agenților AI.

Fiecare lecție se bazează pe cea anterioară, așa că îți recomandăm să începi de la început și să parcurgi cursul până la final.

Dacă vrei să afli mai multe despre subiecte legate de agenții AI, poți consulta [Cursul Agenți AI pentru începători](https://aka.ms/ai-agents-beginners).

### Cunoaște alți cursanți și primește răspunsuri la întrebări

Dacă te blochezi sau ai întrebări despre construirea agenților AI, alătură-te canalului nostru dedicat de Discord de pe [Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### De ce ai nevoie

Lecțiile 1 și 5 se concentrează pe deciziile de proiectare și de producție. Celelalte lecții includ exemple executabile. Poți [să faci un fork al acestui depozit](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) pentru a-ți crea propria copie.

În prezent, acest curs utilizează următoarele:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — un proiect cu o implementare pentru **seria GPT-5** model (de exemplu `gpt-5.1`). Nu **folosi** modelele GPT-4o retrase / și GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — autentifică-te cu `az login` înainte de a rula orice exemplu
- **Python 3.12 sau o versiune ulterioară**

Asigură-te că ai acces la aceste servicii înainte de a începe.

**Ciclul de viață al modelelor:** Modelele Foundry sunt retrase conform unui calendar publicat. La 10 decembrie 2026, Microsoft Learn indică faptul că `gpt-5-codex` (modelul agentului de programare) va fi retras la **17 martie 2027** și `gpt-5.1` la **13 iulie 2027**; modelele mai noi GPT-5 și GPT-6 sunt disponibile în general. Majoritatea exemplelor cu agenți text preiau numele implementării dintr-o variabilă de mediu, precum `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` sau `MODEL_DEPLOYMENT`; unele o solicită, în timp ce altele oferă o valoare implicită. Pentru a trece la un model mai nou, implementează-l și modifică variabila din exemplu sau configurația agentului salvat. Câteva manifeste specifică direct un model, inclusiv cel din Lecția 8 `azure.yaml`. Consultă [calendarul de retragere a modelelor](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) înainte de a începe. O verificare săptămânală CI avertizează când un model menționat în acest curs se apropie de retragere.

### Dezvoltare într-un container

Configurația [devcontainer](../../.devcontainer/devcontainer.json) utilizează imaginea publică
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` și oferă Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI și extensiile Python și Bicep
pentru VS Code. Funcționează și în GitHub Codespaces. Prefixul `3-` fixează versiunea majoră a imaginii
; `3.12` fixează versiunea Python la cea utilizată de CI-ul cursului.
Configurarea containerului nu necesită un registru privat sau autentificarea în Azure.

1. Pentru dezvoltare locală, instalează Docker Desktop (sau un alt mediu de execuție compatibil cu Docker) și extensia VS Code **Dev Containers** , apoi pornește Docker.
2. Deschide acest depozit în VS Code și execută **Dev Containers: Redeschide în container** din Paleta de comenzi sau creează un Codespace pentru depozit.
3. Așteaptă ca procesul de configurare să instaleze cerințele Python din rădăcină în `/home/vscode/.venvs/course`, selectat automat pentru Python și terminalele noi. Nu activa un mediu virtual creat pe sistemul de operare al gazdei.
4. Creează un fișier `.env` în rădăcină, pe baza [`.env.example`](../../.env.example), păstrând orice valori existente și completând setările proiectului și modelului Microsoft Foundry.
5. În terminalul containerului, autentifică-te cu `az login --use-device-code`. Pentru lecțiile despre implementare, execută și `azd auth login --use-device-code`.

Urmează instrucțiunile lecției pentru a rula exemplele. Porturile DevUI **8090-8096**, A2A
portul serverului **9000**, și porturile ChatKit **3000** și **8001** sunt redirecționate automat.
În timpul configurării containerului nu se pornesc agenți și nu se creează resurse Azure.

Lecția 4 are dependențe suplimentare pentru backend, agenți găzduiți și interfața frontend. Urmează
[instrucțiunile de configurare](./lesson-4-agentdeployment/README.md), folosind medii virtuale separate
pentru componentele Python, astfel încât fiecare să-și utilizeze propriile cerințe.
Instalează pachetele frontend cu `npm ci`
din directorul său frontend.

Python 3.12 din containerul de dezvoltare poate rula exemplele cursului și ChatKit. Pentru
mediul de execuție găzduit în sine, folosește Dockerfile-ul său Python 3.13 sau implementarea `azd` din sursă
a lecției; ambele selectează mediul de execuție independent de containerul de dezvoltare.

Când folosești GitHub Codespaces în browser, pornește frontend-ul din acel director
permițând explicit numele de gazdă redirecționat prin executarea comenzii
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Containerul poate accesa demonul Docker al gazdei pentru a construi imaginile din lecția 4. Deschide doar depozite
de încredere, deoarece accesul la Docker permite controlul demonului de pe gazdă.
Datele de autentificare Azure nu sunt montate de pe gazdă; autentifică-te din nou în container
după reconstruirea acestuia. Fișierele existente `.env` nu sunt niciodată suprascrise în timpul configurării containerului.

> **💰 Costuri și curățare.** Lecțiile practice creează resurse Azure reale — un proiect Microsoft Foundry,
> o implementare de model, un depozit vectorial și, (în lecțiile 4–6,) agenți găzduiți și seturi de instrumente.
> Acestea pot genera costuri cât timp există. Când termini o lecție — sau cursul — șterge
> resursele de care nu mai ai nevoie. Cea mai simplă metodă este să pui totul într-un grup de resurse dedicat
> și să ștergi întregul grup când ai terminat:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Poți șterge și agenți individuali, depozite vectoriale și seturi de instrumente din portalul Foundry.

> **Notă despre modele.** Acest curs oferă toate modelele prin intermediul **Microsoft Foundry**. și **nu**
> utilizează *GitHub Models*, , care a fost retras la **30 iulie 2026** — Microsoft Foundry este calea oficială de migrare. Dacă ai cod mai vechi care apelează GitHub Models, direcționează-l către o implementare de model Foundry
> în schimb.
> — în locul acesteia.

Începe cu [Alegerea unui tip de agent](./lesson-1-agent-design/README.md#choosing-an-agent-type)
pentru a compara agenții Foundry de tip prompt și găzduiți, cadrul Microsoft Copilot **(în previzualizare)** din
Foundry și agenții Microsoft 365 Copilot. În acest curs,
logica agentului Developer Onboarding rămâne în codul tău, în timp ce Foundry gestionează găzduirea sa în producție.

Pentru a vedea diferența în cod, rulează laboratorul pentru [agentul prompt salvat și cadrul gestionat](./lesson-2-agent-development/saved-agents/README.md). Agentul prompt implicit returnează o listă de verificare pentru integrare. Exemplul cu cadrul o salvează într-un spațiu de lucru al conversației și o citește la următoarea tură. Folosește [Lecția 4](./lesson-4-agentdeployment/README.md) în schimb, când ai nevoie ca Foundry să ruleze propriul proces Python. Consultă [tabelul de disponibilitate Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) înainte de a alege un model, un instrument sau un mediu de execuție în previzualizare.

## 🗃️ Lecții

| **Lecție**         | **Descriere**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Proiectarea agenților](./lesson-1-agent-design/README.md)       | O introducere în cazul nostru de utilizare a agentului „Developer Onboarding” și în proiectarea unor agenți eficienți  |
| [Dezvoltarea agenților](./lesson-2-agent-development/README.md)  | Folosind Microsoft Agent Framework (MAF), construiește un set de agenți specializați care să ajute noii dezvoltatori să se integreze.       |
| [Evaluarea agenților](./lesson-3-agent-evals/README.md)  | Folosind Microsoft Foundry, află cât de bine funcționează agenții noștri AI și cum îi poți îmbunătăți. |
| [Implementarea agenților](./lesson-4-agentdeployment/README.md)   | Folosind agenții găzduiți Microsoft Foundry și OpenAI ChatKit, vezi cum să implementezi un agent AI în producție.       |
| [Agenți găzduiți în producție](./lesson-5-hosted-agents-production/README.md)   | Du un agent găzduit în producția pentru companii: agenți găzduiți versus gazde de capabilități, stocare proprie, memorie și guvernanță.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Definiți instrumentele o singură dată și gestionați-le centralizat: creați o casetă de instrumente, utilizați-o dintr-un agent printr-un singur endpoint MCP și gestionați în siguranță versiunile instrumentelor.       |
| [Multi-agent și A2A](./lesson-7-multi-agent-a2a/README.md)   | Combinați agenți ca servicii interconectate: expuneți un agent prin protocolul deschis Agent-to-Agent (A2A) și utilizați un agent la distanță ca partener.       |
| [Agenți găzduiți pe propriul AKS (Previzualizare)](./lesson-8-hosted-agents-on-aks/README.md)   | Rulați un agent găzduit într-un cluster Kubernetes pe care îl administrați: propriul AKS, modelul operațional partajat, o verificare preliminară a clusterului și un ghid de implementare.       |
| [Agent Optimizer (Previzualizare)](./lesson-9-agent-optimizer/README.md)   | Îmbunătățiți un agent printr-un ciclu ghidat de evaluări: evaluați o configurație de bază, lăsați Agent Optimizer să propună variante, apoi examinați și aplicați varianta câștigătoare.       |
| [Rutine (Previzualizare)](./lesson-10-routines/README.md)   | Rulați un agent după un program sau ca răspuns la un eveniment, consultați istoricul rulărilor și ștergeți rutinele pentru a opri consumul de tokenuri.       |
| [Agenți vocali](./lesson-11-voice-agents/README.md)   | Dați-i o voce agentului: creați un agent vocal gestionat, vorbiți cu el din Python fără microfon și acoperiți fluxul de evenimente, latența și securitatea.       |
| [Monitorizare în producție](./lesson-12-production-monitoring/README.md)   | Operați un agent după lansare: trimiteți urme către Application Insights, interogați-le cu KQL și evaluați traficul în timp real prin evaluare continuă (previzualizare).       |
| [CI/CD pentru agenți](./lesson-13-agent-cicd/README.md)   | Împiedicați regresiile agenților: rulați evaluări și teste rapide în GitHub Actions și promovați în producție o versiune testată.       |
| [Memorie și competențe (Previzualizare)](./lesson-14-memory-and-skills/README.md)   | Oferiți unui agent memorie pe termen lung între conversații și împachetați competențe reutilizabile, cu versiuni, pe care le atașați agenților.       |


## Validarea exemplelor

Fluxul de validare al [cursului](../../.github/workflows/smoke-test-hosted-agent.yml) rulează la cererile de extragere, la încărcările de modificări `main`și săptămânal. Rularea săptămânală detectează modificări din afara acestui depozit, inclusiv dependențe, versiuni noi ale extensiilor azd sau Foundry și documentație mutată. Aceste sarcini au nevoie de acces la rețea pentru a instala pachete, dar **nu necesită un cont Azure, o implementare de model, un PAT sau un `.env`**.

| Verificare | Reproducere locală |
| --- | --- |
| Comportamentul exemplelor Python și compatibilitatea SDK-ului | Utilizați un **mediu virtual separat** în rădăcina depozitului (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, conform versiunii utilizate la rulare)și `lesson-4-agentdeployment/chatkit-server` (3.12). În fiecare, rulați `python -m pip install -r requirements.txt`, `python -m pip check`, apoi `python -m unittest discover -v -s tests`. |
| Container de dezvoltare | CI compilează întregul `.devcontainer` configurație, inclusiv caracteristicile și `postCreateCommand`, apoi rulează `python -m pip check` și suita de teste din rădăcină ca `vscode` în mediul virtual al cursului. Pentru a reproduce procesul, reconstruiți containerul de dezvoltare în VS Code sau Codespaces și rulați verificările în terminalul său. Testele de contract ale depozitului necesită, de asemenea, ca versiunea Python să corespundă matricei CI a cursului. |
| Contracte ale depozitului | Parte din suita rădăcină (`tests/test_repository_contracts.py`). Eșuează când o definiție azd indică spre un punct de intrare, Dockerfile sau dosar de proiect care nu există, citește o variabilă nedocumentată sau are o suită de teste pe care CI nu o rulează. De asemenea, scanează sursele pentru modele retrase, clienți vechi și identificatori sau secrete reale. |
| Interfață frontend ChatKit | Din `lesson-4-agentdeployment/chatkit-server/frontend`, rulați `npm ci` și `npm run build` cu Node.js 22. |
| Împachetarea implementării | CI compilează Bicep-ul opțional al registrului, construiește imaginile Docker pentru agentul găzduit din Lecția 4 și agentul AKS din Lecția 8 folosind cerințele fixate ale acestora și verifică `/readiness` pentru fiecare. Rulează `azd ai agent doctor --local-only` cu un endpoint de test nerutabil pentru fiecare `azure.yaml` din curs, în (mediul de testare găzduit și gestionat și [găzduit în AKS](./lesson-8-hosted-agents-on-aks/README.md) în prezent). Cererile de extragere folosesc versiuni fixate de azd și extensii (`.github/azd-extensions.txt`); rularea săptămânală instalează și cele mai recente versiuni cu `azd ext install microsoft.foundry`. Nu implementează un agent. |
| Sintaxa fluxurilor de lucru | CI rulează actionlint asupra fluxului de lucru al cursului și șabloanelor de implementare și evaluare din Lecția 13. Local, rulați `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Comenzi azd documentate | `python .github/scripts/check_azd_docs.py` verifică exemplele Markdown și `run:` blocurile GitHub Actions, eșuând dacă o `azd` comandă, subcomandă sau opțiune lipsește din CLI-ul instalat. Rulați-l după instalarea extensiilor enumerate în `.github/azd-extensions.txt`; nu necesită autentificare. |
| Ciclul de viață al modelului | În rularea săptămânală, `python .github/scripts/check_model_lifecycle.py` compară fiecare model menționat în surse cu [programul de retragere Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Emite un avertisment cu 180 de zile înainte de retragere și eșuează cu 60 de zile înainte. |
| Documentație și sintaxă | CI compilează fișierele Python urmărite și verifică căile locale, ancorele și linkurile publice din Markdown-ul sursă. Traducerile generate nu sunt editate. |

**Ce necesită Azure:** verificările locale nu pot stabili dacă un model este disponibil în regiunea dvs., dacă o identitate poate citi datele dvs. sau dacă un agent oferă un răspuns util. Pentru a testa rapid o implementare **existentă** , rulați **Validarea cursului Foundry → Rulare flux de lucru** pe `main`. Alegeți `hosted`, `prompt`, sau `harness` și furnizați numele agentului corespunzător. Verificarea promptului/verifică mediul de execuție salvat, trimite un prompt prin endpointul Responses asociat agentului, solicită un text complet și nevid și șterge conversația. Verificarea mediului găzduit folosește [cazurile de testare rapidă din Lecția 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Niciuna dintre sarcini nu implementează un agent.

Configurați variabila depozitului `FOUNDRY_PROJECT_ENDPOINT`și secretele `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` și `AZURE_SUBSCRIPTION_ID` pentru o [identitate GitHub federată prin OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) cu acces **Foundry User** la proiectul de testare. Apelurile către modele și instrumente pot genera costuri. Utilizați [Lecția 3](./lesson-3-agent-evals/README.md) pentru evaluarea calității; un test rapid reușit nu reprezintă un scor de calitate.

## 🎒 Alte cursuri

Echipa noastră creează și alte cursuri! Consultați:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j pentru începători](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js pentru începători](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain pentru începători](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agenți
[![AZD pentru începători](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI pentru începători](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP pentru începători](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Agenți AI pentru începători](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Seria despre IA generativă
[![IA generativă pentru începători](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![IA generativă (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![IA generativă (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![IA generativă (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Învățare fundamentală
[![ML pentru începători](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Știința datelor pentru începători](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![IA pentru începători](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Securitate cibernetică pentru începători](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Dezvoltare web pentru începători](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT pentru începători](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Dezvoltare XR pentru începători](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Seria Copilot
[![Copilot pentru programare în pereche cu IA](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot pentru C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Aventura Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Contribuții

Acest proiect acceptă contribuții și sugestii. Pentru majoritatea contribuțiilor, trebuie să acceptați un
Acord de licență pentru contribuitori (CLA) care declară că aveți dreptul și că acordați efectiv
drepturile de a utiliza contribuția dvs. Pentru detalii, vizitați <https://cla.opensource.microsoft.com>.

Când trimiteți o cerere de extragere, un bot CLA va stabili automat dacă trebuie să furnizați
un CLA și va adăuga marcajele corespunzătoare cererii de extragere (de exemplu, o verificare de stare sau un comentariu). Urmați pur și simplu instrucțiunile
oferite de bot. Va trebui să faceți acest lucru o singură dată pentru toate depozitele care utilizează CLA-ul nostru.

Acest proiect a adoptat [Codul de conduită Microsoft pentru proiecte open source](https://opensource.microsoft.com/codeofconduct/).
Pentru mai multe informații, consultați [Întrebările frecvente despre Codul de conduită](https://opensource.microsoft.com/codeofconduct/faq/) sau
contactați [opencode@microsoft.com](mailto:opencode@microsoft.com) pentru orice alte întrebări sau comentarii.

## Mărci comerciale

Acest proiect poate conține mărci comerciale sau sigle ale unor proiecte, produse sau servicii. Utilizarea autorizată a mărcilor comerciale sau siglelor Microsoft
este supusă și trebuie să respecte
[Instrucțiunile Microsoft privind mărcile comerciale și identitatea de brand](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Utilizarea mărcilor comerciale sau siglelor Microsoft în versiuni modificate ale acestui proiect nu trebuie să creeze confuzie sau să sugereze sponsorizarea de către Microsoft.
Orice utilizare a mărcilor comerciale sau siglelor terților este supusă politicilor respectivilor terți.

## Obțineți ajutor

Dacă vă blocați sau aveți întrebări despre crearea aplicațiilor AI, alăturați-vă:

[Discordul Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

Dacă aveți sugestii despre produs sau întâmpinați erori în timpul dezvoltării, vizitați:

[![Forumul Microsoft Foundry pentru dezvoltatori](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->