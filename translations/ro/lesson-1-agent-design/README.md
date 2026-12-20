# Lecția 1: Proiectarea agenților IA

În această lecție, vei proiecta un asistent pentru prima săptămână de lucru a unui dezvoltator. Vei alege tipul de agent, vei decide cine gestionează rutarea între specialiști și vei corela fiecare sarcină de integrare cu instrumentele și datele de care are nevoie.

> **Înainte de a începe cursul.** Această primă lecție este conceptuală — nu există cod de rulat.
> Începând cu [Lecția 2](../lesson-2-agent-development/README.md) vei avea nevoie de: un abonament **Azure
> cu acces la** cu acces la **Microsoft Foundry**, un model **`gpt-5.1` model**
> (`gpt-5-codex` pentru sarcini de programare), **Python 3.12+**, și **Azure CLI**
> (`az login`). Consultați [De ce aveți nevoie](../README.md#what-you-need) în README-ul cursului pentru lista completă
> și linkuri.

## Ce sunt agenții IA?

![Ce sunt agenții IA?](../../../translated_images/ro/what-are-ai-agents.47a544a1d03481ab.webp)

Un agent folosește un model și instrucțiuni pentru a decide cum să îndeplinească o sarcină. De exemplu, când un nou angajat întreabă „Cine îmi coordonează echipa?”, agentul pentru angajați ar trebui să caute răspunsul, nu să-l ghicească.

- **Model și instrucțiuni:** Modelul interpretează solicitarea; instrucțiunile îi explică rolul și când să consulte directorul.
- **Instrumente:** Un instrument îi permite agentului să facă ceva în afara modelului, cum ar fi să caute într-un fișier sau să solicite unei API lista problemelor deschise.
- **Starea conversației:** Starea păstrează contextul între rânduri. Reținerea informațiilor între conversații separate necesită o proiectare explicită a stocării și regăsirii; nu se întâmplă automat.

## Alegerea unui tip de agent

Înainte de a alege instrumentele, decide cât din agent trebuie să gestionezi tu. Microsoft descrie tipuri de agenți
în cadrul fiecărei platforme, așadar un agent prompt din Foundry și un agent declarativ Microsoft 365
nu sunt denumiri interschimbabile. Începe cu această întrebare de producție: **cine deține orchestrarea
și mediul de execuție — Microsoft sau tu?** Orchestrarea este logica ce alege următorul apel de model,
instrument, specialist sau pas de aprobare. Găzduirea gestionată nu înseamnă neapărat că Microsoft deține acea
logică: un agent găzduit rulează codul tău pe infrastructura gestionată de Foundry.

### Începe cu platforma și limita responsabilităților

Folosește această prezentare generală pentru a adapta nivelul de control la scenariul tău de integrare, în loc să
alegi implicit opțiunea cea mai flexibilă.

| Platforma și opțiunea | Ce furnizezi | Cine deține orchestrarea și execuția? | Alege această variantă când |
|---|---|---|---|
| **Foundry Agent Service: agent prompt** | Un model, instrucțiuni și instrumente acceptate, salvate ca o configurație cu versiuni | Foundry rulează agentul și coordonează modelul și instrumentele sale; îl apelezi prin Responses API | Instrucțiunile și instrumentele acceptate sunt suficiente pentru sarcină, fără cod personalizat pentru mediul de execuție |
| **Foundry Agent Service: agent prompt vocal** | Configurația agentului vocal | Foundry gestionează orchestrarea; clienții se conectează prin Voice Live | Ai nevoie de interacțiune vocală în timp real fără să găzduiești orchestrarea vocală |
| **Foundry Agent Service: agent găzduit** | Codul și cadrul tău, împachetate într-un container | Tu deții logica aplicației; Foundry furnizează punctul final, identitatea, scalarea, sesiunile și observabilitatea | Ai nevoie de orchestrare personalizată, middleware, stare, ramificare, aprobări umane sau fluxuri cu mai mulți agenți |
| **Microsoft 365 Copilot: agent declarativ** | Instrucțiuni, cunoștințe și acțiuni | Copilot furnizează orchestratorul și modelele, fără găzduirea unui motor suplimentar | Vrei să extinzi Copilot în cadrul orchestrării și controalelor Microsoft 365 existente |
| **Microsoft 365 Copilot: agent cu motor personalizat** | Modelele și orchestrarea ta | Tu deții motorul și organizezi găzduirea în afara Microsoft 365 | Ai nevoie de fluxuri de lucru complexe sau autonome ori de colaborarea dintre agenți |

Acest curs folosește **Microsoft Foundry**. Un agent găzduit poate folosi Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK sau un alt cadru; containerul este limita de implementare,
nu o cerință de a folosi o anumită bibliotecă de orchestrare. Reziliența la execuții de lungă durată pentru agenții găzduiți
a devenit disponibilă în general la **28 octombrie 2026**. Această disponibilitate nu face automat rezilientă fiecare
aplicație: include în proiectare recuperarea și gestionarea acțiunilor duplicate.

Apelarea directă a **Responses API** este o altă opțiune atunci când aplicația ta deține definiția agentului și nu are nevoie de o resursă de agent salvată. Nu confunda acest model cu implementarea unui
agent prompt cu versiuni sau a unei aplicații găzduite. Fluxurile de lucru declarative din Foundry
previzualizare (au fost retrase) la
la **1 decembrie 2026**; pentru fluxurile de lucru personalizate noi, folosește orchestrarea bazată pe cod cu Microsoft
Agent Framework într-un agent găzduit.

### Privește harness-ul Microsoft Copilot ca pe o opțiune de mediu de execuție

Harness-ul **Microsoft Copilot** furnizează o buclă de agent gestionată de Microsoft. Alege pașii pe măsură ce
lucrul avansează, apelează instrumente, aplică abilități reutilizabile, lucrează cu fișiere într-un mediu izolat și
delegă activități delimitate către subagenți încorporați. Nu este un al patrulea tip de agent Foundry.

În Foundry, harness-ul a intrat în **previzualizare publică la 28 octombrie 2026**. Selectează-l pentru un
**agent prompt** care are nevoie de activități cu mai mulți pași, instrumente, abilități, fișiere sau comenzi, fără ca echipa ta să fie nevoită să
gestioneze bucla. Resursa rămâne un agent prompt, apelat prin punctul său final Responses API specific agentului. Capacitățile sale includ instrumente pentru sistemul de fișiere, shell, preluare web și subagenți,
abilități împachetate în
dosare `SKILL.md` și instrumente MCP compatibile. Fiecare conversație are un
spațiu de lucru separat, izolat.

> **Punct esențial:** În Foundry, selectează harness-ul Microsoft Copilot **(în previzualizare)** doar când
> creezi agentul; comutarea unui agent existent nu este acceptată. Folosirea propriului model nu este
> acceptată cu acest mediu de execuție. Microsoft nu recomandă versiunea preliminară pentru sarcini de producție.

Compară cele două medii de execuție în [laboratorul cu agenți salvați](../lesson-2-agent-development/saved-agents/README.md):
cere mai întâi unui agent prompt implicit o listă de verificare, apoi cere-i harness-ului să salveze una și să o citească la rândul următor.

Copilot Studio oferă și harness-ul Microsoft Copilot, alături de harness-ul standard.
Crearea prin limbaj natural **(versiunea preliminară)** înlocuiește crearea explicită a subiectelor; abilitățile înlocuiesc
instrumentele prompt, iar hook-urile înlocuiesc subiectele pentru comportamentul ciclului de viață. Include Code Interpreter nativ și memoria
nativă și memoria **(în versiune preliminară)**, cu facturare în funcție de utilizare în **Copilot Credits**.
Versiunea preliminară a upgrade-ului **(în versiune preliminară)** poate crea un agent harness nou dintr-un agent standard; nu
presupune că limitele de selecție din Foundry se aplică identic pe toate platformele.

### Păstrează separat deciziile de producție

Alege o buclă gestionată de Microsoft când comportamentul acceptat este suficient. Alege un agent găzduit
când trebuie să deții cadrul, orchestrarea, middleware-ul, dependențele sau modelul de proces.
În ambele cazuri, verifică identitățile, permisiunile instrumentelor, limitele aprobărilor, urmărirea și costurile înainte de
implementare. Un mediu de execuție gestionat nu te scutește de responsabilitatea pentru acțiunile instrumentelor tale.

Pentru utilizatorii Microsoft 365, agenții declarativi moștenesc controalele de securitate, conformitate și IA responsabilă din Microsoft 365. Agenții cu motor personalizat îți oferă control, dar responsabilitatea pentru securitatea
și conformitatea motorului tău îți revine. Agenții Foundry pot fi publicați și în Microsoft
Teams și Microsoft 365 Copilot: locul în care utilizatorii interacționează cu un agent nu determină cine îi deține motorul.
Teams și Microsoft 365 Copilot: locul în care utilizatorii interacționează cu un agent nu determină cine îi deține motorul.

> **Punct esențial:** Vrei ca Microsoft să ruleze bucla decizională? Alege un agent declarativ sau un agent prompt
> Foundry; ia în considerare harness-ul Copilot **(în versiune preliminară)** în Foundry numai după ce accepți termenii versiunii preliminare. Trebuie să deții acea
> buclă? Alege un agent cu motor personalizat sau un agent Foundry găzduit.

### De ce folosește acest curs un agent găzduit

Agentul tău de integrare a dezvoltatorilor acoperă responsabilitățile de **căutare a angajaților**, **recomandare a sarcinilor** și
**asistent de programare** Microsoft Agent Framework îți permite să deții rutarea, transferurile
și orchestrarea cu mai mulți agenți, în loc să depinzi de o buclă gestionată fixă. **Acesta este
motivul pentru care Lecția 4 implementează un agent găzduit.** Implementarea începe intenționat cu un singur agent care folosește instrumente și acoperă căutarea angajaților, învățarea și programarea, nu fluxul complet de lucru cu specialiști; Lecțiile 2–3
predau transferurile, iar Lecția 7 adaugă agenți parteneri conectați în rețea. Un agent găzduit păstrează această cale către orchestrarea personalizată
fără să fie nevoie să gestionezi tu infrastructura de găzduire.
fără să fie nevoie să gestionezi tu infrastructura de găzduire.

## Cazul nostru de utilizare pentru agenți IA

![Ce construim?](../../../translated_images/ro/what-are-we-building.1ff3b9a752eb8570.webp)

În acest curs, vom construi o aplicație cu agent IA care ajută noii dezvoltatori să se integreze în echipa noastră de dezvoltare a agenților IA!

Înainte de a începe dezvoltarea, primul pas pentru crearea unei aplicații de succes cu agent IA este definirea unor scenarii clare despre modul în care ne așteptăm ca utilizatorii să lucreze cu agenții noștri IA.

Pentru această aplicație, vom lucra cu următoarele scenarii:

**Scenariul 1**:  Un nou angajat se alătură organizației noastre și vrea să afle mai multe despre echipa în care a intrat și cum să ia legătura cu membrii acesteia.

**Scenariul 2:** Un nou angajat vrea să afle care ar fi cea mai potrivită primă sarcină pentru a începe lucrul.

**Scenariul 3:** Un nou angajat vrea să adune resurse de învățare și exemple de cod care să-l ajute să înceapă această sarcină.

## Identificarea instrumentelor și serviciilor

Acum că am creat aceste scenarii, următorul pas este să le asociem cu instrumentele și serviciile de care vor avea nevoie agenții noștri IA pentru a îndeplini sarcinile.

Acest proces ține de ingineria contextului, deoarece ne vom concentra pe asigurarea contextului potrivit, la momentul potrivit, pentru ca agenții noștri IA să îndeplinească sarcinile.

Să parcurgem fiecare scenariu și să aplicăm principii bune de proiectare a agenților, enumerând sarcina, instrumentele și rezultatele dorite pentru fiecare agent.

![Proiectarea agenților](../../../translated_images/ro/agent-design.07edb7ae37f47803.webp)

### Scenariul 1 - Agent de căutare a angajaților

**Sarcină** -   Răspunde la întrebări despre angajații organizației, cum ar fi data angajării, echipa actuală, locația și ultimul rol.

**Instrumente** - Depozit de date cu lista actuală a angajaților și organigrama

**Rezultate** - Poate regăsi informații din depozitul de date pentru a răspunde la întrebări generale despre organizație și la întrebări specifice despre angajați.

### Scenariul 2 - Agent de recomandare a sarcinilor

**Sarcină** - Pe baza experienței noului angajat în dezvoltarea de software, propune 1–3 probleme la care acesta poate lucra.

**Instrumente** - Serverul GitHub MCP pentru a obține lista problemelor deschise și a crea un profil de dezvoltator

**Rezultate** - Corelează commit-urile recente vizibile ale unui dezvoltator cu problemele deschise dintr-un depozit specificat de acesta. Dacă istoricul disponibil este prea scurt pentru a face o recomandare, explică ce informații lipsesc.

### Scenariul 3 - Agent asistent de programare

**Sarcină** - Pe baza problemelor deschise recomandate de agentul „Recomandare a sarcinilor”, cercetează și furnizează resurse și generează fragmente de cod pentru a ajuta angajatul.

**Instrumente** - Microsoft Learn MCP pentru a găsi resurse; un model de programare pentru a genera fragmente de cod personalizate.

**Rezultate** - Dacă soliciți ajutor suplimentar la programare, fluxul de lucru folosește Microsoft Learn MCP pentru a
găsi resurse, apoi transferă sarcina agentului de programare, care generează fragmente cu explicații.
Exemplul de programare furnizat generează cod cu ajutorul modelului; nu rulează codul respectiv în Code
Interpreter.

## Proiectarea arhitecturii aplicației noastre cu agenți

Acum că am definit fiecare agent, să creăm o diagramă de arhitectură care să ne ajute să înțelegem cum va funcționa fiecare agent împreună cu ceilalți sau separat, în funcție de sarcină:

![Arhitectura agenților](../../../translated_images/ro/agent-architecture.4fd5efa371e77a3c.webp)

În Lecția 2, instrumentul de recomandare a sarcinilor GitHub rulează separat. Copiază o problemă recomandată în fluxul de integrare dacă vrei ajutor pentru cercetarea sau programarea acesteia. Fluxul de lucru propriu-zis rutează solicitările către specialiștii pentru angajați, învățare și programare.

## Pașii următori

Acum că am proiectat fiecare agent și sistemul nostru de agenți, să trecem la lecția următoare, în care vom dezvolta fiecare dintre acești agenți!

## Resurse

- [Prezentare generală Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenți prompt în Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Folosirea harness-ului Microsoft Copilot cu agenți prompt (versiune preliminară)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunțul harness-ului Microsoft Copilot și reziliența agenților găzduiți](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenți bazați pe harness-ul Microsoft Copilot în Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compararea agenților declarativi cu cei cu motor personalizat pentru Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrarea Microsoft Agent Framework cu Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Retragerea fluxurilor de lucru declarative Foundry și migrarea](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Reziliența agenților găzduiți cu execuție de lungă durată](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Următoarea:** [Lecția 2 — Dezvoltarea agenților](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->