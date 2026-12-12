# Jurnal de modificări

Toate modificările notabile aduse **Building AI Agents from Zero to Production** sunt documentate aici.

Formatul se bazează pe [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Acest curs este un curriculum în continuă evoluție, nu un pachet software cu versiuni, așa că intrările sunt grupate
după data la care a fost introdus un set de modificări, nu după un număr de versiune semantică.

## 10 decembrie 2026

- Adăugat [Lecția 8: Agenți găzduiți în propriul cluster AKS](./lesson-8-hosted-agents-on-aks/README.md)
  pentru **previzualizarea** opțiunii bring-your-own-AKS. Prezintă când este potrivit să o alegeți, modelul operațional și identitățile comune, limitările previzualizării
  și (inclusiv lipsa implementării codului sursă, ceea ce înseamnă că este necesară o
  imagine de container), rețeaua și permisiunile, precum și o prezentare a implementării, invocării și monitorizării
  Un agent exemplu bazat pe container, cu un `azure.yaml` care utilizează
  `agentHosting`, precum și un instrument `aks_preflight.py` offline care verifică un cluster AKS în raport cu cerințele
  documentate. Sunt incluse o nouă `aks-hosted-agents` competență și teste offline. Agentul
  exemplu și imaginea sa de container au fost rulate într-o `gpt-5.1` implementare activă, în afara AKS.
  Aprovizionarea clusterului, implementarea pe AKS și monitorizarea urmează Microsoft Learn și exemplul oficial
  și nu au fost rulate integral, deoarece necesită un abonament cu previzualizarea activată și noduri Kata
  cu costuri facturabile.
- Adăugat un laborator pentru [un agent cu prompt salvat și un mediu de testare Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Cursanții pot compara o definiție de prompt versionată, un mediu de testare în previzualizare cu un spațiu de lucru
  pentru fișiere per conversație și mediul de execuție Python găzduit existent. Exemplul pentru mediul de testare permite citirea/și scrierea
  fișierelor, fără a activa comenzile shell, preluarea de conținut de pe web sau subagenții.
- Exemplele executabile au fost actualizate cu componente SDK compatibile și fixate la versiuni specifice. Au fost corectate înregistrarea DevUI,
  indexarea vector store-ului, intrările de evaluare, implementarea găzduită, redarea conversațiilor ChatKit,
  descoperirea autentificată a Toolbox și gestionarea cererilor/și răspunsurilor A2A.
- Extinsă [integrarea continuă a cursului](./README.md#validate-the-samples) de la compilarea de octeți și linkurile din documentele modificate
  la teste ale contractelor de execuție, verificări frontend, compilări de containere care pornesc agenții găzduiți din Lecția 4
  și Lecția 8 pe AKS, verificări ale definițiilor azd și toate fișierele Markdown întreținute.
  Cererea de integrare și rulările săptămânale nu necesită acreditări Azure. Un test smoke manual separat poate
  viza o implementare existentă de agent găzduit, cu prompt implicit sau cu mediu de testare gestionat. Fluxurile de lucru GitHub Actions
  sunt verificate cu actionlint, inclusiv șabloanele de implementare și evaluare din Lecția 13.
  Prima rulare găzduită de GitHub a găsit două defecte pe care rulările locale nu le-au detectat: lychee 0.24 a reîmpachetat
  arhiva, așa că verificatorul de linkuri a fost actualizat la `lychee-action` 2.9.0, iar verificările containerelor
  reîncearcă acum la orice eroare de conexiune, deoarece Docker pe Linux resetează conexiunea la un port publicat
  până când serverul din container începe să asculte.
- Extins Dependabot dincolo de GitHub Actions, incluzând cele șapte seturi de cerințe Python fixate la versiuni, frontendul ChatKit
  și imaginile de bază ale containerelor. Actualizările sunt grupate în cereri de integrare săptămânale, după o
  perioadă de așteptare de șapte zile, astfel încât fluxul de validare a cursului să le testeze înainte de integrare.
- Setul de instrumente validat a fost actualizat la **azd 1.40.2** și la extensia **Foundry agents 1.3.1**
  (utilizate anterior `1.0.0-beta.22`). Cererile de integrare testează aceste versiuni fixate. Rularea săptămânală testează și
  cea mai nouă versiune azd și `azd ext install microsoft.foundry`, care este metoda de instalare predată de lecții,
  astfel încât o nouă versiune din amonte să fie semnalată înainte să ajungă la cursanți. Pachetul
  `microsoft.foundry` nu include extensia Beta evaluations
  (`azure.ai.evaluations`, utilizată de `azd ai eval`) sau extensia Beta dataset
  (`azure.ai.dataset`, utilizată de `azd ai dataset`); lecțiile care au nevoie de acestea le instalează explicit.
  O rulare de instalare curată a arătat că comenzile dataset din procedura de curățare a Lecției 9 nu treceau
  verificarea documentației până când extensia nu era fixată la o versiune.
- Adăugate teste offline ale contractelor din depozit (`tests/test_repository_contracts.py`). Rularea verificării CI
  cu un manifest defect intenționat a arătat că `azd ai agent doctor --local-only` nu
  verifică existența unui punct de intrare pentru implementarea codului, așa că testele verifică dosarul proiectului, punctul de intrare, Dockerfile-ul și variabilele documentate din fiecare definiție azd.
  De asemenea, eșuează dacă o suită de teste nu este conectată la CI și caută în surse modele retrase, clienți vechi și identificatori sau secrete active.
  Fiecare regulă a fost confirmată ca eșuând în cazul unei încălcări introduse intenționat, fără a afișa valoarea detectată.
  Documentat ciclul de viață al modelelor și adăugat un control săptămânal. Microsoft Learn indică faptul că
- va fi retras `.github/scripts/check_azd_docs.py`la 17 martie 2027, iar `azd` la 13 iulie 2027; prin urmare, README-ul rădăcină și
  acum menționează acest lucru și `run:` explică modul de trecere la un model mai nou. `--help`citește calendarul de
  retragere din Learn, găsește fiecare model menționat în surse și emite un avertisment cu 180 de zile înainte de retragere;
  `.github/azd-extensions.txt`eșuează cu 60 de zile înainte. Rulează conform programului săptămânal, nu la cererile de integrare. Modelele cursului
  nu au fost modificate și necesită în continuare o decizie înainte de acele date.
  Lecțiile 1–7 au fost rulate într-un proiect Microsoft Foundry activ (și au fost remediate problemele găsite.) Clientul din Lecția 7 citește acum A2A Agent Card înainte de a apela serverul, iar serverul nu mai
  repetă răspunsul final. Prima rulare smoke activă a agentului găzduit din Lecția 4 a răspuns la o
- solicitare în afara subiectului, așa că instrucțiunile privind domeniul de aplicare sunt mai stricte, iar întreaga suită smoke trece acum. Un `gpt-5-codex` exemplu din Lecția 2 care necesită un token GitHub personal nu a fost rulat, iar pașii din Lecția 5 pentru stocarea proprie
  și găzduirea capabilităților nu au fost testați într-un mediu activ. `gpt-5.1` Adăugată `AGENTS.md` Lecția 9: Optimizarea agenților
  în previzualizare `.github/scripts/check_model_lifecycle.py` , cu o buclă de optimizare bazată pe evaluare și de revizuire a candidaților. Candidatul câștigător în mediul activ a îmbunătățit scorul măsurat,
  dar s-a supraantrenat pe setul mic de date, așa că lecția impune o evaluare pe un set de date separat înainte de utilizare.
  Adăugată
  Lecția 10: Rutine
- în previzualizare (`gpt-5.1`) , cu execuții de agenți programate și declanșate de evenimente, istoric de execuție, gestionarea ciclului de viață și curățare. Rutinele unice și cele cron la intervale de cinci minute
  au fost testate într-un mediu activ; căile declanșate de evenimente sunt documentate, dar nu au fost verificate.
  Adăugată
  Lecția 11: Agenți vocali
  , care prezintă calea gestionată cu disponibilitate generală și limitele previzualizării pentru funcțiile în timp real, telefonie și cele conexe. Clienții cu text introdus și WAV
  au fost testați într-un mediu activ; un mediu curat
- și intrarea de la microfon rămân neverificate. [Adăugată](./lesson-9-agent-optimizer/README.md) (Lecția 12: Monitorizarea în producție), care prezintă
  urmele Application Insights, KQL și evaluarea continuă. Interogările finale filtrate pentru execuții, volum și
  erori au fost rulate din nou într-un mediu activ și numără o singură dată segmentele agentului de pe server.
- Adăugată [Lecția 13: CI](./lesson-10-routines/README.md) (și CD pentru agenți), cu șabloane GitHub Actions
  pentru verificări offline ale cererilor de integrare, teste smoke în mediul de pregătire, praguri de evaluare, promovare și revenire la versiunea anterioară.
  Comenzile au fost rulate din nou într-un proiect temporar; nici o rulare găzduită de GitHub și nici
- implementarea [nu au fost efectuate.](./lesson-11-voice-agents/README.md)Adăugată
  Lecția 14: Memorie și competențe
  în previzualizare `azd deploy` , care prezintă
- memoria între conversații, izolarea utilizatorilor, ștergerea memoriei și competențele reutilizabile versionate. Fluxurile de lucru SDK [au fost testate într-un mediu activ; operațiile](./lesson-12-production-monitoring/README.md)CLI rămân neverificate.
  2 decembrie 2026
  Adăugat
- Alegerea unui tip de agent [în Lecția 1: prompt Foundry, prompt vocal și agenți găzduiți;/apeluri directe la Responses API; agenți declarativi și cu motor personalizat Microsoft 365 Copilot; și](./lesson-13-agent-cicd/README.md)mediul de testare Microsoft Copilot ca alegere de runtime, nu ca alt tip de agent.
  Scurte legături în Lecțiile 4–7 care explică de ce Developer Onboarding Agent folosește un agent găzduit,
  cum funcționează toolbox-urile pentru mai multe tipuri de agenți și cum diferă subagenții încorporați de omologii A2A conectați prin rețea.
  `azd pipeline config` O comparație pentru producție, un element de verificare pentru guvernanța runtime-ului și un exercițiu de clasificare a scenariilor
- în Lecția 5, plus linkuri către sursele actuale în fiecare lecție. [Modificat](./lesson-14-memory-and-skills/README.md) (Revalidată actualizarea în raport cu documentația Microsoft)din 2 decembrie 2026
  Mediul Microsoft
  Copilot harness din Foundry rămâne în `azd ai skill` previzualizare

## cu selecție disponibilă doar la creare, fără asistență pentru modele proprii și fără recomandare pentru producție.

### Diferențiată actualizarea Copilot Studio
- **în previzualizare** care creează un nou agent harness dintr-un
  agent standard, de alegerea runtime-ului din Foundry, disponibilă doar la creare.
  Corectate îndrumările vechi:
- Azure AI User → Foundry User
  gratuit
- trasare permanentă → telemetrie configurată explicit, cu posibile costuri; migrare în curs → exemplul deja
  migrat; afirmațiile despre Code Interpreter → exemplul de cod livrat, bazat doar pe model.

### Separată rețeaua privată de alegerea de bază a
- stocării standard: BYO virtual networking **le acceptă pe ambele. Păstrată distincția dintre Hosted Agent și Capability Host.**. Semnalate extrasele anterioare din SDK-ul Toolbox ca fiind istorice sau ilustrative și adăugate linkuri către îndrumările actuale de gestionare,
  fără a modifica exemplele de cod sau dependențele fixate. Clarificat faptul că ghidul de migrare **(consemnează semnăturile SDK din iulie, nu versiunile actuale ale dependențelor.)**, Înlocuit substituentul despre opțiunile viitoare de găzduire din README-ul rădăcină cu prezentarea tipurilor de agenți și
  trecute la timpul trecut îndrumările despre retragerea GitHub Models.
- Reparate linkurile mutate către resurse ChatKit și A2A, adăugată documentația Learn MCP în locul punctului său final **(programatic și eliminată din Lecția 4 o intrare inexistentă din planul de implementare.)**, Depreciat
  Eliminat
- Fluxurile declarative Foundry **în previzualizare**, au fost retrase la 1 decembrie 2026./Folosiți orchestrarea
  bazată pe cod cu Microsoft Agent Framework într-un agent găzduit. Aceasta nu înseamnă retragerea fluxurilor Agent
  Framework. Consultați
- îndrumările privind migrarea serviciului;/documentul rămas este o referință SDK din iulie 2026, nu un ghid privind modificările serviciului.
  13 iulie 2026
- Adăugat
  Igienizarea depozitului pentru partajare publică
  — securizat
- cu secțiuni dedicate pentru
  Python,
- notebooks,
  secrete și

### sistemul de operare / și variantele fișierelor env, păstrând fiecare
- **urmărit în Git. Adăugate acest (jurnal de modificări, un ghid pentru) contribuitori.** și fișierele cu competențele cursului.
  Modificat
  Pregătit depozitul pentru partajare publică: eliminate identificatoarele personale și cele din medii active [— nume de conturi, proiecte, grupuri de resurse și identități —](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` din documentele publicate și mutat raportul intern de analiză a lacunelor de

## modernizare

### în afara depozitului;
- **rezumatul destinat cursanților se află în acest** jurnal de modificări `.gitignore` O actualizare tehnică, terminologică și curriculară completă, care aliniază cursul la platforma
  Microsoft Foundry 2026 / . Consultați / pentru detaliile migrării la nivel de cod. / Adăugată (Lecția 5 – Agenți găzduiți pentru producție `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`): agenți găzduiți vs. `*.env.example`
  Capability Hosts, Cosmos DB propriu `CHANGELOG.md`Storage `AGENTS.md` AI Search, memorie și persistența firelor de conversație,/fluxuri de aprobare Hosted MCP și o listă de verificare pentru guvernanță.
  Lecția 6 – Microsoft Toolbox

### : definiți instrumentele o singură dată și gestionați-le
- centralizat, cu un exemplu executabil de utilizare
  (care accesează un toolbox printr-un) singur punct final MCP.
  Lecția 7 – Multi-Agent și A2A/: expuneți un agent prin protocolul deschis (Agent-to-Agent
  A2A).

## [2026 Foundry modernisation]

și utilizați un agent la distanță ca omolog
**. Validat integral, de la un capăt la altul, într-un mediu activ.** Agentul de recomandare a sarcinilor `MIGRATION-GUIDE.md` implementează Scenariul 2 din Lecția 1 folosind serverul MCP remote GitHub ca instrument.

### Scriptul de configurare a vector store-ului
- **: creează și populează vector store-ul** (`lesson-5-hosted-agents-production/`)de care depinde agentul de căutare a angajaților
  și care era menționat anterior, dar lipsea / pentru detaliile migrării la nivel de cod. / Agentul de recomandare a sarcinilor
  implementează Scenariul 2 din Lecția 1 folosind serverul MCP remote GitHub ca instrument.
- **Scriptul de configurare a vector store-ului** (`lesson-6-toolbox/`): creează și populează vector store-ul
  de care depinde agentul de căutare a angajaților (`toolbox_agent.py`) menționat anterior, dar absent
  și verificat integral într-un mediu activ.
- **Protocolul** (`lesson-7-multi-agent-a2a/`)de agent la agent
  A2A (deschis) și utilizați un agent la distanță ca omolog (`a2a_server.py`) . Validat integral, de la un capăt la altul, într-un mediu activ.
  (`a2a_client.py`)Agentul de recomandare a sarcinilor
- **implementează Scenariul 2 din Lecția 1 folosind serverul MCP remote GitHub ca instrument.** (`lesson-2-agent-development/task-recommendation-agent.py`):
  Scriptul de configurare a vector store-ului
- **: creează și populează vector store-ul** (`setup_vector_store.py`)de care depinde agentul de căutare a angajaților
  menționat anterior, dar absent (care era menționat anterior, dar lipsea).
- **Test de fum CI + verificare statică** (`.github/workflows/smoke-test-hosted-agent.yml`): un `static` job rulează
  `py_compile` și markdown-link-check la fiecare PR/și push; un `smoke` job rulează testul AI Smoke Test
  acțiunea pentru un agent găzduit și implementat (OIDC, `workflow_dispatch`).
- **Cerințe preliminare și instrucțiuni de configurare** adăugate în fiecare lecție și în README-ul rădăcină
  (Python 3.12+, `az login`, îndrumări privind modelele, costurile și curățarea).
- **Document nou de referință**: `MIGRATION-GUIDE.md`.

### Modificări
- **Rebranding**: *Azure AI Foundry* → **Microsoft Foundry** în întregul curs.
- **Migrarea SDK-ului** la suprafața actuală a Microsoft Agent Framework — exemplele folosesc acum
  `agent-framework` `1.2.0` cu `FoundryChatClient` și **Responses API**, înlocuind
  modelele anterioare `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` de utilizare.
- **Dependențe fixate**: `requirements.txt` fixează acum `agent-framework`, `agent-framework-foundry`
  și pachetele conexe în loc să instaleze versiuni preliminare fără versiune fixată, făcând exemplele reproductibile.
- **Variabile de mediu** aliniate în `deploy.py`, `agent.yaml`, `main.py` și
  `.env.example` fișiere.
- Diagramele de arhitectură din README și scenariile agentului/catalogul rescris pentru a corespunde codului livrat.

### Remedieri
- Corectat linkul defect din README-ul rădăcină către Lecția 4 (`lesson-4-agentdeployment`).
- Redactat README-ul Lecției 3, care era gol (evaluări + observabilitate).
- Înlocuit modelul depreciat `asyncio.get_event_loop().run_until_complete` din
  agentul de recomandare a învățării.

### Depreciat / Eliminat
- Eliminată orice utilizare a modelelor retrase **GPT-4o / GPT-4.1** modele. Exemplele de chat și de evaluare folosesc acum
  **gpt-5.1**; exemplele de programare folosesc **gpt-5-codex**.
- S-a documentat că **GitHub Models** va fi retras (30 iulie 2026); cursul oferă acces la toate modelele
  prin Microsoft Foundry și nu depinde de GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->