# Construirea agenților AI de la zero până la producție

![Construirea agenților AI de la zero până la producție](../../translated_images/ro/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Suport multilingv

#### Traduceri întreținute cu [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabă](../ar/README.md) | [Bengaleză](../bn/README.md) | [Bulgară](../bg/README.md) | [Birmană (Myanmar)](../my/README.md) | [Chineză (Simplificată)](../zh-CN/README.md) | [Chineză (Tradițională, Hong Kong)](../zh-HK/README.md) | [Chineză (Tradițională, Macao)](../zh-MO/README.md) | [Chineză (Tradițională, Taiwan)](../zh-TW/README.md) | [Croată](../hr/README.md) | [Cehă](../cs/README.md) | [Daneză](../da/README.md) | [Neerlandeză](../nl/README.md) | [Estonă](../et/README.md) | [Finlandeză](../fi/README.md) | [Franceză](../fr/README.md) | [Germană](../de/README.md) | [Greacă](../el/README.md) | [Ebraică](../he/README.md) | [Hindi](../hi/README.md) | [Maghiară](../hu/README.md) | [Indoneziană](../id/README.md) | [Italiană](../it/README.md) | [Japoneză](../ja/README.md) | [Kannada](../kn/README.md) | [Khmeră](../km/README.md) | [Coreeană](../ko/README.md) | [Lituaniană](../lt/README.md) | [Malaeză](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepaleză](../ne/README.md) | [Pidgin nigerian](../pcm/README.md) | [Norvegiană](../no/README.md) | [Persană (Farsi)](../fa/README.md) | [Poloneză](../pl/README.md) | [Portugheză (Brazilia)](../pt-BR/README.md) | [Portugheză (Portugalia)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Română](./README.md) | [Rusă](../ru/README.md) | [Sârbă (Chirilică)](../sr/README.md) | [Slovacă](../sk/README.md) | [Slovenă](../sl/README.md) | [Spaniolă](../es/README.md) | [Swahili](../sw/README.md) | [Suedeză](../sv/README.md) | [Tagalog (Filipineză)](../tl/README.md) | [Tamilă](../ta/README.md) | [Telugu](../te/README.md) | [Thailandeză](../th/README.md) | [Turcă](../tr/README.md) | [Ucraineană](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnameză](../vi/README.md)

> **Preferi să clonezi local??**
>
> Acest depozit include traduceri în peste 50 de limbi, ceea ce mărește semnificativ dimensiunea descărcării. Pentru a clona fără traduceri, folosește checkout parțial:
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
> Astfel obții tot ce-ți trebuie pentru a parcurge cursul, cu o descărcare mult mai rapidă.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Un curs care te învață elementele fundamentale ale ciclului de viață al dezvoltării agenților AI

[![Licență GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Contribuitori GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Probleme GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Solicitări de extragere GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Contribuțiile PR sunt binevenite](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 Noțiuni introductive

Acest curs cuprinde lecții despre elementele fundamentale ale construirii și implementării agenților AI.

Fiecare lecție se bazează pe cea anterioară, așa că îți recomandăm să începi de la început și să parcurgi cursul până la final.

Dacă vrei să afli mai multe despre agenții AI, poți consulta [Cursul Agenți AI pentru începători](https://aka.ms/ai-agents-beginners).

### Cunoaște alți cursanți și găsește răspunsuri la întrebările tale

Dacă întâmpini dificultăți sau ai întrebări despre construirea agenților AI, alătură-te canalului nostru Discord dedicat de pe [Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### De ce ai nevoie

Lecțiile 1 și 5 se concentrează pe deciziile de proiectare și de producție. Celelalte lecții includ exemple executabile. Poți [să creezi un fork al acestui depozit](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) pentru a-ți crea propria copie.

În prezent, acest curs folosește următoarele:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — un proiect cu un **model din seria GPT-5** implementat (de exemplu `gpt-5.1`). Nu **folosi** modelele GPT-4o retrase / și GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — autentifică-te cu `az login` înainte de a rula orice exemplu
- **Python 3.12 sau o versiune ulterioară**

Asigură-te că ai acces la aceste servicii înainte de a începe.

**Ciclul de viață al modelelor:** Modelele Foundry sunt retrase conform unui program publicat. La 10 decembrie 2026, Microsoft Learn indică faptul că `gpt-5-codex` (modelul agentului de programare) va fi retras la data de **17 martie 2027** și `gpt-5.1` la data de **13 iulie 2027**; modelele GPT-5 și GPT-6 mai noi sunt disponibile în general. Majoritatea exemplelor cu agenți text preiau numele implementării dintr-o variabilă de mediu, precum `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` sau `MODEL_DEPLOYMENT`; unele o impun, în timp ce altele au o valoare implicită. Pentru a trece la un model mai nou, implementează-l și modifică variabila exemplului sau configurația salvată a agentului. Câteva manifeste specifică direct un model, inclusiv cel din Lecția 8 `azure.yaml`. Consultă [programul de retragere a modelelor](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) înainte de a începe. O verificare CI săptămânală avertizează când un model menționat în acest curs se apropie de data retragerii.

### Dezvoltarea într-un container

Configurația [devcontainer](../../.devcontainer/devcontainer.json) oferă Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI și extensii Python și Bicep
pentru VS Code. Funcționează și în GitHub Codespaces.

1. Pentru dezvoltare locală, instalează Docker Desktop (sau un alt mediu de execuție compatibil cu Docker) și extensia VS Code **Dev Containers** , apoi pornește Docker.
2. Deschide acest depozit în VS Code și execută **Dev Containers: Reopen in Container** din Paleta de comenzi sau creează un Codespace pentru depozit.
3. Așteaptă ca procesul de configurare să instaleze cerințele Python din rădăcina depozitului în `/home/vscode/.venvs/course`, selectat automat pentru Python și terminalele noi. Nu activa un mediu virtual creat pe sistemul de operare al gazdei.
4. Creează un fișier `.env` în rădăcină [`.env.example`](../../.env.example), păstrând valorile existente, și completează setările proiectului Microsoft Foundry și ale modelului.
5. Autentifică-te în terminalul containerului cu `az login --use-device-code`. Pentru lecțiile de implementare, execută și `azd auth login --use-device-code`.

Urmează instrucțiunile lecției pentru a rula exemplele. Porturile DevUI **8090-8096**, și ale serverului A2A
și porturile ChatKit **9000**, și **3000** sunt **8001** redirecționate automat.
În timpul configurării containerului nu se pornesc agenți și nu se alocă resurse Azure.

Lecția 4 are dependențe suplimentare pentru backend, agenți găzduiți și frontend. Urmează
[instrucțiunile de configurare](./lesson-4-agentdeployment/README.md), folosind medii virtuale separate
pentru componentele Python, astfel încât fiecare să-și folosească propriile cerințe.
Instalează pachetele frontend cu `npm ci`
din directorul său frontend.

Python 3.12 din containerul de dezvoltare poate rula exemplele cursului și ChatKit. Pentru
mediul de execuție găzduit propriu-zis, folosește Dockerfile-ul său Python 3.13 sau `azd` codul sursă
pentru implementare; ambele selectează mediul de execuție independent de containerul de dezvoltare.

Când folosești GitHub Codespaces în browser, pornește frontendul din directorul respectiv
permițând explicit numele gazdei redirecționate prin executarea
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Containerul poate accesa daemonul Docker al gazdei pentru a construi imaginile Lecției 4. Deschide numai
depozite de încredere în container, deoarece accesul la Docker oferă control asupra daemonului gazdei.
Datele de autentificare Azure nu sunt montate de pe gazdă; autentifică-te din nou în container
după reconstruirea acestuia. Fișierele existente `.env` nu sunt niciodată suprascrise în timpul configurării containerului.

> **💰 Costuri și curățare.** Lecțiile practice creează resurse Azure reale — un proiect Microsoft Foundry,
> o implementare de model, un depozit vectorial și, (în Lecțiile 4–6,) agenți găzduiți și truse de instrumente.
> Acestea pot genera costuri cât timp există. Când termini o lecție — sau cursul — șterge
> resursele de care nu mai ai nevoie. Cea mai simplă abordare este să pui totul într-un grup de resurse dedicat
> și să ștergi întregul grup când ai terminat:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Poți șterge și agenți individuali, depozite vectoriale și truse de instrumente din portalul Foundry.

> **Notă despre modele.** Acest curs furnizează toate modelele prin **Microsoft Foundry**. și nu **folosește**
> serviciul *GitHub Models*, care a fost retras la data de **30 iulie 2026** — Microsoft Foundry este calea oficială de migrare. Dacă ai cod mai vechi care apelează GitHub Models, direcționează-l către o implementare de model Foundry
> în schimb.
> Începe cu

Alegerea unui tip de agent [pentru a compara agenții prompt și agenții găzduiți Foundry, cadrul Microsoft Copilot](./lesson-1-agent-design/README.md#choosing-an-agent-type)
în previzualizare **(din)** Foundry și agenții Microsoft 365 Copilot. Cursul păstrează
logica agentului Developer Onboarding în codul tău, în timp ce Foundry îi gestionează găzduirea pentru producție.
Pentru a vedea diferența în cod, rulează laboratorul

cu agentul prompt salvat și cadrul gestionat [. Agentul prompt implicit returnează o listă de verificare pentru integrare. Exemplul cu cadrul salvează lista într-un spațiu de lucru al conversației și o citește la următoarea tură. Folosește](./lesson-2-agent-development/saved-agents/README.md)Lecția 4 [în schimb, când ai nevoie ca Foundry să ruleze propriul tău proces Python. Consultă](./lesson-4-agentdeployment/README.md) tabelul de disponibilitate Foundry [înainte de a alege un model, un instrument sau un mediu de execuție în previzualizare.](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) 🗃️ Lecții

## Lecție

| **Descriere**         | **Proiectarea agentului**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [O introducere în cazul nostru de utilizare a agentului „Developer Onboarding” și în proiectarea unor agenți eficienți](./lesson-1-agent-design/README.md)       | Dezvoltarea agentului  |
| [Folosind Microsoft Agent Framework](./lesson-2-agent-development/README.md)  | MAF (, construiește un set de agenți specializați care să ajute noii dezvoltatori să înceapă.)Evaluarea agenților       |
| [Folosind Microsoft Foundry, află cât de bine funcționează agenții noștri AI și cum îi poți îmbunătăți.](./lesson-3-agent-evals/README.md)  | Implementarea agentului |
| [Folosind agenți găzduiți Microsoft Foundry și OpenAI ChatKit, află cum să implementezi un agent AI în producție.](./lesson-4-agentdeployment/README.md)   | Agenți găzduiți pentru producție       |
| [Du un agent găzduit până la nivelul producției enterprise: agenți găzduiți vs. gazde de capabilități, stocare proprie, memorie și guvernanță.](./lesson-5-hosted-agents-production/README.md)   | Microsoft Toolbox       |
| [Definește instrumentele o singură dată și gestionează-le centralizat: construiește o trusă de instrumente, folosește-o dintr-un agent printr-un singur endpoint MCP și versionează instrumentele în siguranță.](./lesson-6-toolbox/README.md)   | Definește instrumentele o singură dată și gestionează-le centralizat: construiește o trusă de instrumente, folosește-o dintr-un agent printr-un singur endpoint MCP și versionează instrumentele în siguranță.       |
| [Multi-agent și A2A](./lesson-7-multi-agent-a2a/README.md)   | Compuneți agenți ca servicii conectate în rețea: expuneți un agent prin protocolul deschis Agent-to-Agent (A2A) și utilizați un agent la distanță ca partener.       |
| [Agenți găzduiți pe propriul AKS (Versiune preliminară)](./lesson-8-hosted-agents-on-aks/README.md)   | Rulați un agent găzduit pe un cluster Kubernetes pe care îl administrați: propriul AKS, modelul de operare partajat, o verificare preliminară a clusterului și un ghid de implementare.       |
| [Optimizatorul de agenți (Versiune preliminară)](./lesson-9-agent-optimizer/README.md)   | Îmbunătățiți un agent printr-un ciclu bazat pe evaluare: evaluați o versiune de bază, lăsați Optimizatorul de agenți să propună variante, apoi examinați și aplicați varianta câștigătoare.       |
| [Rutine (Versiune preliminară)](./lesson-10-routines/README.md)   | Rulați un agent conform unui program sau ca răspuns la un eveniment, consultați istoricul rulărilor și ștergeți rutinele pentru a opri consumul de tokenuri.       |
| [Agenți vocali](./lesson-11-voice-agents/README.md)   | Dați-i o voce unui agent: creați un agent vocal gestionat, interacționați cu el din Python fără microfon și aflați despre fluxul de evenimente, latență și securitate.       |
| [Monitorizare pentru producție](./lesson-12-production-monitoring/README.md)   | Operați un agent după lansare: trimiteți urmele către Application Insights, interogați-le cu KQL și evaluați traficul live prin evaluare continuă (versiune preliminară).       |
| [CI/CD pentru agenți](./lesson-13-agent-cicd/README.md)   | Preveniți regresiile agenților: rulați evaluări și teste de verificare în GitHub Actions și promovați în producție o versiune testată.       |
| [Memorie și competențe (Versiune preliminară)](./lesson-14-memory-and-skills/README.md)   | Oferiți unui agent memorie pe termen lung între conversații și grupați competențe reutilizabile, cu versiuni, pe care le atașați agenților.       |


## Validați exemplele

Fluxul de lucru de validare a [cursului](../../.github/workflows/smoke-test-hosted-agent.yml) rulează la cererile de extragere, la trimiterile către `main`, și săptămânal. Rularea săptămânală detectează schimbări din afara acestui depozit, inclusiv dependențe, versiuni noi ale extensiilor azd sau Foundry și documentație mutată. Aceste sarcini au nevoie de acces la rețea pentru instalarea pachetelor, dar **nu necesită un cont Azure, implementarea unui model, un PAT sau un `.env`**.

| Verificare | Reproducere locală |
| --- | --- |
| Comportamentul exemplelor Python și compatibilitatea SDK-ului | Folosiți un **mediu virtual separat** în directorul rădăcină al depozitului (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, conform mediului său de execuție), și `lesson-4-agentdeployment/chatkit-server` (3.12). În fiecare, rulați `python -m pip install -r requirements.txt`, `python -m pip check`, apoi `python -m unittest discover -v -s tests`. |
| Contracte ale depozitului | Face parte din suita rădăcină (`tests/test_repository_contracts.py`). Eșuează dacă o definiție azd indică spre un punct de intrare, Dockerfile sau dosar de proiect inexistent, citește o variabilă nedocumentată sau are o suită de teste pe care CI nu o rulează. De asemenea, scanează sursele pentru modele retrase, clienți vechi și identificatori sau secrete reale. |
| Interfața ChatKit | Din `lesson-4-agentdeployment/chatkit-server/frontend`, rulați `npm ci` și `npm run build` cu Node.js 22. |
| Împachetarea pentru implementare | CI compilează Bicep-ul opțional pentru registru, construiește imaginile Docker ale agentului găzduit din Lecția 4 și ale agentului AKS din Lecția 8, folosind cerințele fixate, și verifică `/readiness` pentru fiecare. Rulează `azd ai agent doctor --local-only` cu un punct final de testare nerutabil pentru fiecare `azure.yaml` din curs (gazdă, cadru de testare gestionat și [găzduit pe AKS](./lesson-8-hosted-agents-on-aks/README.md) în prezent). Cererile de extragere folosesc versiuni fixate de azd și extensii (`.github/azd-extensions.txt`); rularea săptămânală instalează și cea mai nouă versiune cu `azd ext install microsoft.foundry`. Nu implementează un agent. |
| Sintaxa fluxurilor de lucru | CI rulează actionlint pentru fluxul de lucru al cursului și șabloanele de implementare și evaluare din Lecția 13. Local, rulați `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Comenzi azd documentate | `python .github/scripts/check_azd_docs.py` verifică exemplele Markdown și blocurile GitHub Actions `run:` eșuând atunci când o `azd` comandă, subcomandă sau opțiune nu există în CLI-ul instalat. Rulați-l după instalarea extensiilor enumerate în `.github/azd-extensions.txt`; nu necesită autentificare. |
| Ciclul de viață al modelelor | În rularea săptămânală, `python .github/scripts/check_model_lifecycle.py` compară fiecare model menționat în surse cu [programul de retragere din Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Emite un avertisment cu 180 de zile înainte de retragere și eșuează cu 60 de zile înainte. |
| Documentație și sintaxă | CI compilează fișierele Python urmărite și verifică căile locale, ancorele și linkurile publice din Markdown-ul sursă. Traducerile generate nu sunt editate. |

**Ce necesită Azure:** verificările locale nu pot stabili dacă un model este disponibil în regiunea dvs., dacă o identitate vă poate citi datele sau dacă un agent oferă un răspuns util. Pentru a testa rapid o **existentă** implementare, rulați **Validarea cursului Foundry → Rulare flux de lucru** în `main`. Alegeți `hosted`, `prompt`, sau `harness` și furnizați numele agentului corespunzător. Verificarea promptului/verifică cadrul de execuție salvat, trimite un prompt prin punctul final Responses asociat agentului, solicită text nevid cu starea finalizată și șterge conversația. Verificarea agentului găzduit folosește [cazurile de testare rapidă din Lecția 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Niciuna dintre sarcini nu implementează un agent.

Configurați variabila de depozit `FOUNDRY_PROJECT_ENDPOINT`și secretele `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` și `AZURE_SUBSCRIPTION_ID` pentru o identitate GitHub federată prin OIDC [cu](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) acces Foundry User **la proiectul de testare. Apelurile către modele și instrumente pot genera costuri. Folosiți** Lecția 3 [pentru evaluarea calității; un test rapid reușit nu reprezintă un scor de calitate.](./lesson-3-agent-evals/README.md) 🎒 Alte cursuri

## Echipa noastră creează alte cursuri

Consultați:! LangChain

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain4j pentru începători
[![LangChain.js pentru începători](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain pentru începători](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![Azure](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Edge / MCP / Agenți / AZD pentru începători
[![AI Edge pentru începători](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP pentru începători](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Agenți AI pentru începători](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Seria despre IA generativă](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### IA generativă pentru începători
[![IA generativă](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![.NET (IA generativă)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Java (IA generativă)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![JavaScript (Învățare fundamentală)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Învățare automată pentru începători
[![Știința datelor pentru începători](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![IA pentru începători](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![Securitate cibernetică pentru începători](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Dezvoltare web pentru începători](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![IoT pentru începători](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![Dezvoltare XR pentru începători](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Seria Copilot](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot pentru programare asistată de IA
[![Copilot pentru C](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![.NET#/Aventura Copilot](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Contribuții](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Acest proiect încurajează contribuțiile și sugestiile. Pentru majoritatea contribuțiilor, trebuie să acceptați un

Acord de licență pentru contribuții
CLA (care declară că aveți dreptul și că acordați efectiv) drepturile de a utiliza contribuția dvs. Pentru detalii, vizitați
Când trimiteți o cerere de extragere, un bot CLA va stabili automat dacă trebuie să furnizați <https://cla.opensource.microsoft.com>.

un CLA și va adăuga elementele corespunzătoare cererii de extragere
de exemplu, o verificare de stare sau un comentariu (. Urmați pur și simplu instrucțiunile)furnizate de bot. Va trebui să faceți acest lucru o singură dată pentru toate depozitele care utilizează CLA-ul nostru.
Acest proiect a adoptat

Codul de conduită Microsoft Open Source [Pentru mai multe informații, consultați](https://opensource.microsoft.com/codeofconduct/).
Întrebări frecvente despre Codul de conduită [sau](https://opensource.microsoft.com/codeofconduct/faq/) contactați
opencode@microsoft.com [dacă aveți alte întrebări sau comentarii.](mailto:opencode@microsoft.com) Mărci comerciale

## Acest proiect poate conține mărci comerciale sau sigle ale unor proiecte, produse sau servicii. Utilizarea autorizată a mărcilor comerciale sau a siglelor Microsoft

este supusă și trebuie să respecte
Regulile Microsoft privind mărcile comerciale și identitatea de brand
[Utilizarea mărcilor comerciale sau a siglelor Microsoft în versiuni modificate ale acestui proiect nu trebuie să creeze confuzie sau să sugereze sponsorizarea de către Microsoft.](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Orice utilizare a mărcilor comerciale sau a siglelor terților este supusă politicilor respectivilor terți.
Obțineți ajutor

## Dacă întâmpinați dificultăți sau aveți întrebări despre crearea aplicațiilor IA, alăturați-vă:

Discordul Microsoft Foundry

[Dacă aveți comentarii despre produse sau întâmpinați erori în timp ce construiți, vizitați:](https://discord.gg/Kuaw3ktsu6)

Forum pentru dezvoltatori Microsoft Foundry

[![Forum pentru dezvoltatori Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->