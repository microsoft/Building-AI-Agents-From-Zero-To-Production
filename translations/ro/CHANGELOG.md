# Jurnalul modificărilor

Toate modificările notabile aduse **Building AI Agents from Zero to Production** sunt documentate aici.

Formatul se bazează pe [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Acest curs este un curriculum viu, nu un pachet software cu versiuni, așa că intrările sunt grupate
după data la care a fost publicat un set de modificări, nu după un număr de versiune semantică.

## 11 decembrie 2026

- Am actualizat imaginea de bază publică a containerului de dezvoltare la
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, păstrând mediul de execuție
  Python 3.12 al cursului și fixarea explicită a versiunii majore a imaginii.
- Am adăugat teste CI care construiesc întregul container de dezvoltare, îi execută comanda de configurare,
  verifică dependențele și rulează suita de teste din rădăcină ca `vscode` utilizator non-root.
  Un test contractual offline împiedică actualizările imaginii să modifice pe nesimțite versiunea Python
  fără a actualiza matricea CI a cursului.

## 10 decembrie 2026

- Am adăugat [Lesson 8: Hosted Agents on Your Own AKS Cluster](./lesson-8-hosted-agents-on-aks/README.md)
  pentru **opțiunea preview** de a folosi propriul cluster AKS. Sunt prezentate situațiile în care merită aleasă, modelul operațional
  partajat și identitățile, limitările versiunii preview (inclusiv lipsa implementării codului sursă, ceea ce înseamnă că este necesară o
  imagine de container), rețeaua și permisiunile, precum și un ghid de implementare, invocare și monitorizare
  pas cu pas. Include un agent demonstrativ bazat pe un container, cu un `azure.yaml` care folosește
  `agentHosting`și un instrument offline `aks_preflight.py` care verifică dacă un cluster AKS respectă cerințele
  documentate. Sunt incluse o nouă `aks-hosted-agents` competență și teste offline. Agentul
  demonstrativ și imaginea sa de container au fost rulate într-o `gpt-5.1` implementare live în afara AKS.
  Furnizarea clusterului, implementarea pe AKS și monitorizarea urmează Microsoft Learn și exemplul oficial
  și nu au fost rulate integral, deoarece necesită un abonament cu acces la versiunea preview și noduri
  Kata cu tarifare.
- Am adăugat un laborator pentru [un agent cu prompt salvat și un harness Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Cursanții pot compara o definiție de prompt cu versiuni, un harness preview cu un spațiu de lucru
  pentru fișiere per conversație și mediul de execuție Python găzduit existent. Exemplul harness permite citirea și/scrierea
  fișierelor, fără a activa comenzile shell, preluarea de conținut de pe web sau subagenții.
- Am actualizat exemplele executabile pentru a folosi componente SDK compatibile, cu versiuni fixate. Am corectat înregistrarea DevUI,
  indexarea vector store, intrările evaluării, implementarea găzduită, redarea conversațiilor ChatKit,
  descoperirea autentificată a Toolbox și gestionarea cererilor și/răspunsurilor A2A.
- Am extins [CI-ul cursului](./README.md#validate-the-samples) de la compilarea octeților și linkurile din documentele modificate
  la teste contractuale de execuție, verificări frontend, compilări de containere care pornesc agenții găzduiți din Lecția 4
  și agentul AKS din Lecția 8, verificări ale definițiilor azd și verificarea întregului Markdown întreținut.
  Solicitările de modificare și rulările săptămânale nu necesită acreditări Azure. Un test smoke manual separat poate
  viza o implementare existentă de harness găzduit, prompt implicit sau gestionat. Fluxurile GitHub Actions
  sunt verificate cu actionlint, inclusiv șabloanele de implementare și evaluare din Lecția 13.
  Prima rulare găzduită de GitHub a identificat două probleme pe care rulările locale nu le-au detectat: lychee 0.24 și-a reîmpachetat
  arhiva, așa că verificatorul de linkuri a fost actualizat la `lychee-action` 2.9.0, iar verificările containerului
  reîncearcă acum orice eroare de conexiune, deoarece Docker pe Linux resetează conexiunea la un port publicat
  până când serverul din container începe să asculte.
- Am extins Dependabot dincolo de GitHub Actions la cele șapte seturi de cerințe Python cu versiuni fixate, frontendul ChatKit
  și imaginile de bază ale containerelor. Actualizările sunt grupate în solicitări săptămânale de modificare, după o
  perioadă de așteptare de șapte zile, astfel încât fluxul de validare al cursului să le testeze înainte de integrare.
- Am actualizat lanțul de instrumente validat la **azd 1.40.2** și la extensia **Foundry agents 1.3.1**
  (folosită anterior `1.0.0-beta.22`). Solicitările de modificare testează aceste versiuni fixate. Rularea săptămânală testează și
  cea mai recentă versiune azd și `azd ext install microsoft.foundry`, care este calea de instalare predată în lecții,
  astfel încât o nouă versiune din amonte este semnalată înainte să ajungă la cursanți. Pachetul
  `microsoft.foundry` nu include extensia Beta evaluations
  (`azure.ai.evaluations`, folosită de `azd ai eval`) sau extensia Beta dataset
  (`azure.ai.dataset`, folosită de `azd ai dataset`); lecțiile care au nevoie de ele le instalează explicit.
  O rulare de instalare curată a arătat că comenzile dataset din procedura de curățare a Lecției 9 nu treceau verificarea
  documentației până când extensia nu era fixată la o versiune.
- Am adăugat teste contractuale offline pentru depozit (`tests/test_repository_contracts.py`). Rularea verificării CI
  împotriva unui manifest defect intenționat a arătat că `azd ai agent doctor --local-only` nu
  verifică existența unui punct de intrare pentru implementarea codului, așa că testele verifică folderul proiectului, punctul de intrare, Dockerfile-ul și variabilele documentate ale fiecărei definiții azd. De asemenea, eșuează dacă o suită de teste nu este
  integrată în CI și scanează sursele pentru modele retrase, clienți vechi și identificatori sau secrete reale.
  Fiecare regulă a fost confirmată printr-o încălcare introdusă intenționat, fără a afișa valoarea identificată.
  Am adăugat o verificare a documentației,
- , care rezolvă `.github/scripts/check_azd_docs.py`comenzile din `azd` exemplele Markdown și blocurile
  GitHub Actions `run:` în raport cu `--help`CLI-ului instalat și eșuează
  la o subcomandă sau un indicator necunoscut. Rulează în CI cu versiunile extensiilor fixate în
  `.github/azd-extensions.txt`, iar săptămânal cu cea mai recentă versiune, astfel încât redenumirea unui indicator să fie detectată
  înainte să întâmpine problema un cursant. Rularea locală finală, într-o configurație azd curată care conținea doar extensiile
  fixate, a verificat 337 de comenzi (distincte, fără comenzi învechite. O verificare anterioară a unui) document
  cu șase erori introduse intenționat le-a semnalat pe toate.
- Am documentat ciclul de viață al modelelor și am adăugat o verificare săptămânală. Microsoft Learn indică faptul că `gpt-5-codex` va fi retras
  la 17 martie 2027, iar `gpt-5.1` la 13 iulie 2027, așa că fișierul README rădăcină și `AGENTS.md` menționează acum acest lucru și
  explică modul de trecere la un model mai nou. `.github/scripts/check_model_lifecycle.py` Citește
  calendarul de retragere din Learn, identifică fiecare model menționat în surse și avertizează cu 180 de zile înainte de retragere, iar
  eșuează cu 60 de zile înainte. Rulează conform programării săptămânale, nu la solicitările de modificare. Modelele cursului
  nu s-au schimbat și este în continuare necesară luarea unei decizii înainte de acele date.
- Am rulat Lecțiile 1–7 împotriva unui proiect Microsoft Foundry live (`gpt-5.1`) și am corectat problemele identificate.
  Clientul din Lecția 7 citește acum Agent Card-ul A2A înainte de a apela serverul, iar serverul nu mai
  repetă răspunsul final. La primul test smoke live, agentul găzduit din Lecția 4 a răspuns la o
  solicitare în afara subiectului, așa că instrucțiunile privind domeniul de aplicare sunt mai stricte, iar setul complet de teste smoke trece acum. Un
  exemplu din Lecția 2 care necesită un token GitHub personal nu a fost rulat, iar pașii din Lecția 5 pentru stocarea proprie și
  gazda de capabilități nu au fost rulați live.
- Am adăugat [Lesson 9: Agent Optimizer](./lesson-9-agent-optimizer/README.md) (în versiunea preview), cu un
  ciclu de optimizare bazat pe evaluare și de examinare a candidaților. Candidatul câștigător live a îmbunătățit scorul
  măsurat, dar s-a supraadaptat la setul mic de date, așa că lecția impune o evaluare pe un set de date separat înainte de utilizare.
- Am adăugat [Lesson 10: Routines](./lesson-10-routines/README.md) (în versiunea preview), cu rulări de agenți programate și declanșate de
  evenimente, istoricul rulărilor, gestionarea ciclului de viață și curățarea. Rutinele one-time și cron la fiecare cinci minute
  au fost testate live; căile declanșate de evenimente sunt documentate, dar nu au fost verificate.
- Am adăugat [Lesson 11: Voice Agents](./lesson-11-voice-agents/README.md), despre calea vocală gestionată GA
  și limitele versiunii preview pentru funcțiile realtime, de telefonie și conexe. Clienții pentru text introdus și WAV
  au fost testați live; un flux curat `azd deploy` și intrarea prin microfon rămân neverificate.
- Am adăugat [Lesson 12: Production Monitoring](./lesson-12-production-monitoring/README.md), despre
  urmele Application Insights, KQL și evaluarea continuă. Interogările finale filtrate pentru rulări, volum și
  erori au fost rulate din nou live și numără o singură dată intervalele agentului de pe server.
- Am adăugat [Lesson 13: CI/CD pentru agenți](./lesson-13-agent-cicd/README.md), cu șabloane GitHub Actions
  pentru verificări offline ale solicitărilor de modificare, teste smoke în staging, praguri de evaluare, promovare și revenire la versiunea anterioară.
  Comenzile au fost reluate pe un proiect temporar; nici o rulare găzduită de GitHub și nici
  `azd pipeline config` nu au fost executate.
- Am adăugat [Lesson 14: Memory and Skills](./lesson-14-memory-and-skills/README.md) (în versiunea preview), despre
  memoria între conversații, izolarea utilizatorilor, ștergerea memoriei și competențe reutilizabile cu versiuni. Fluxurile de lucru
  SDK au fost testate live; `azd ai skill` operațiunile CLI rămân neverificate.

## 2 decembrie 2026

### Am adăugat
- **Alegerea tipului de agent** în Lecția 1: agenți Foundry prompt, prompt vocal și agenți găzduiți;
  apeluri directe către Responses API; agenți declarativi Microsoft 365 Copilot și agenți cu motor personalizat; și
  harness-ul Microsoft Copilot ca opțiune de mediu de execuție, nu ca un alt tip de agent.
- Conexiuni scurte în Lecțiile 4–7 care explică de ce Developer Onboarding Agent folosește un agent
  găzduit, cum se folosesc toolbox-urile pentru mai multe tipuri de agenți și cum diferă subagenții încorporați de omologii A2A conectați prin rețea.
- O comparație pentru producție, un element din lista de verificare a guvernanței mediului de execuție și un exercițiu de clasificare a scenariilor
  în Lecția 5, plus linkuri către sursele actuale în fiecare lecție.

### Am modificat
- Am validat actualizarea în raport cu documentația Microsoft din **2 decembrie 2026**. Microsoft
  Copilot harness din Foundry rămâne în **(versiune preview)**, cu selecție disponibilă doar la creare, fără
  suport pentru modele proprii și fără recomandare pentru producție.
- Am diferențiat actualizarea Copilot Studio **(în versiunea preview)**, care creează un nou agent harness pornind de la un
  agent standard, de opțiunea de mediu de execuție din Foundry disponibilă doar la creare.
- Am corectat recomandările vechi: **Azure AI User → Foundry User**, gratuit/urmărirea permanentă →
  telemetrie configurată explicit, cu posibile costuri; migrarea în curs → exemplul deja
  migrat, iar afirmațiile despre Code Interpreter → exemplul de programare livrat, bazat doar pe model.
- Am separat rețeaua privată de opțiunea de stocare/standard de bază: rețeaua virtuală proprie
  le acceptă pe ambele. Am păstrat distincția dintre Hosted Agent și Capability Host.
- Am semnalat fragmentele mai vechi de SDK Toolbox ca fiind istorice sau ilustrative și am inclus linkuri către
  îndrumările actuale de gestionare, fără a schimba exemplele de cod sau dependențele cu versiuni fixate. Am clarificat că ghidul de migrare
  înregistrează semnăturile SDK din iulie, nu versiunile actuale ale dependențelor.
- Am înlocuit substituentul privind opțiunile viitoare de găzduire din fișierul README rădăcină cu prezentarea tipurilor de agenți și
  am reformulat la timpul trecut recomandările privind retragerea GitHub Models.
- Am reparat linkurile mutate către resurse ChatKit și A2A, am adăugat link către documentația Learn MCP în locul punctului său final
  programatic și am eliminat din Lecția 4 o intrare inexistentă din planul de implementare.

### Învechit / Eliminat
- **Fluxurile de lucru declarative Foundry (în versiunea preview) au fost retrase la 1 decembrie 2026.** Folosiți orchestrarea
  bazată pe cod cu Microsoft Agent Framework într-un agent găzduit. Acest lucru nu retrage fluxurile de lucru Agent
  Framework. Consultați [îndrumările pentru migrarea serviciului](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` rămâne o referință SDK din iulie 2026, nu un ghid privind modificările serviciului.

## 13 iulie 2026

### Am adăugat
- **Igienizarea depozitului pentru distribuirea publică** — am securizat `.gitignore` cu o secțiune dedicată pentru
  Python / notebookuri / secrete / și sisteme de operare (variante de fișiere env, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), păstrând toate fișierele `*.env.example`
  urmărite. Am adăugat acest `CHANGELOG.md`, un ghid pentru `AGENTS.md` agenții/colaboratori și competența cursului
  fișiere.

### Am modificat
- Am pregătit depozitul pentru distribuirea publică: am eliminat identificatorii personali și ai mediilor active
  (— nume de conturi, proiecte, grupuri de resurse și identități —) din documentele publicate și am mutat raportul intern de analiză a lacunelor privind
  modernizarea/în afara depozitului (; rezumatul destinat cursanților se află în acest
  jurnal al modificărilor).

## [2026 Foundry modernisation]

O actualizare tehnică, terminologică și curriculară completă, care aliniază cursul la platforma
**Microsoft Foundry 2026** . Consultați `MIGRATION-GUIDE.md` pentru detalii despre migrarea la nivel de cod.

### Am adăugat
- **Lesson 5 – Production Hosted Agents** (`lesson-5-hosted-agents-production/`): Hosted Agents vs
  Capability Hosts, Cosmos DB propriu / Storage / AI Search, memorie și persistența firelor de conversație,
  fluxuri de aprobare Hosted MCP și o listă de verificare a guvernanței.
- **Lesson 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definiți instrumentele o singură dată și gestionați-le
  centralizat, plus un exemplu executabil de utilizare (`toolbox_agent.py`) care accesează un toolbox printr-un
  singur punct final MCP.
- **Lesson 7 – Multi-Agent & A2A** (`lesson-7-multi-agent-a2a/`): expuneți un agent prin protocolul deschis
  Agent-to-Agent (A2A) și utilizați protocolul (`a2a_server.py`) pentru a folosi un agent la distanță ca partener
  (`a2a_client.py`). Validat live de la un capăt la altul.
- **Agent de recomandare a sarcinilor** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementează Scenariul 2 din Lecția 1 folosind serverul MCP la distanță GitHub ca instrument.
- **Script de configurare a vector store-ului** (`setup_vector_store.py`): creează și populează vector store-ul
  de care depinde agentul de căutare a angajaților (menționat anterior, dar absent).
- **Test smoke CI + verificare statică** (`.github/workflows/smoke-test-hosted-agent.yml`): un `static` job rulează
  `py_compile` și markdown-link-check la fiecare PR/push; un `smoke` job rulează acțiunea AI Smoke Test
  asupra unui agent găzduit și implementat (OIDC, `workflow_dispatch`).
- **Cerințe preliminare și instrucțiuni de configurare** adăugate la fiecare lecție și la README-ul rădăcină
  (Python 3.12+, `az login`, îndrumări privind modelele, costurile și curățarea).
- **Document nou emblematic**: `MIGRATION-GUIDE.md`.

### Modificări
- **Rebranding**: *Azure AI Foundry* → **Microsoft Foundry** în întregul curs.
- **Migrarea SDK-ului** la interfața actuală Microsoft Agent Framework — exemplele folosesc acum
  `agent-framework` `1.2.0` cu `FoundryChatClient` și **Responses API**, înlocuind
  modelele anterioare `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` .
- **Versiuni fixate ale dependențelor**: `requirements.txt` fixează acum `agent-framework`, `agent-framework-foundry`
  și pachetele asociate, în loc să instaleze versiuni pre-lansare fără versiuni fixate, făcând exemplele reproductibile.
- **Variabile de mediu** aliniate între `deploy.py`, `agent.yaml`, `main.py` și
  `.env.example` fișierele.
- Diagramele de arhitectură din README și agentul/catalogul de scenarii rescris pentru a corespunde codului livrat.

### Remedieri
- S-a corectat linkul defect din README-ul rădăcină către Lecția 4 (`lesson-4-agentdeployment`).
- S-a redactat README-ul Lecției 3, care era anterior gol (evaluări + observabilitate).
- A fost înlocuit tiparul învechit `asyncio.get_event_loop().run_until_complete` din
  agentul de recomandare a învățării.

### Învechit / Eliminat
- S-a eliminat orice utilizare a modelelor retrase **GPT-4o / GPT-4.1** . Acum, exemplele de chat și evaluare folosesc
  **gpt-5.1**; exemplele de codare folosesc **gpt-5-codex**.
- S-a documentat faptul că **GitHub Models** va fi retras (30 iulie 2026); cursul oferă toate modelele
  prin Microsoft Foundry și nu depinde de GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->