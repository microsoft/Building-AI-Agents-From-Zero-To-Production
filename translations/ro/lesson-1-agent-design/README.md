# Lecția 1: Proiectarea agenților AI

În această lecție, veți proiecta un asistent pentru prima săptămână de lucru a unui dezvoltator. Veți alege tipul de agent, veți decide cine controlează rutarea între specialiști și veți asocia fiecărei sarcini de integrare instrumentele și datele necesare.

> **Înainte de a începe cursul.** Această primă lecție este conceptuală — nu există cod de rulat.
> Începând cu [Lecția 2](../lesson-2-agent-development/README.md) veți avea nevoie de: un **abonament
> Azure** cu acces la **Microsoft Foundry**, un **`gpt-5.1` model implementat**
> (`gpt-5-codex` pentru sarcini de programare), **Python 3.12+**, și de **Azure CLI**
> (`az login`). Consultați [De ce aveți nevoie](../README.md#what-you-need) din README-ul cursului pentru lista completă
> și linkuri.

## Ce sunt agenții AI?

![Ce sunt agenții AI?](../../../translated_images/ro/what-are-ai-agents.47a544a1d03481ab.webp)

Un agent folosește un model și instrucțiuni pentru a decide cum să îndeplinească o sarcină. De exemplu, când o persoană nou angajată întreabă „Cine îmi conduce echipa?”, agentul pentru angajați ar trebui să caute răspunsul, nu să ghicească.

- **Model și instrucțiuni:** Modelul interpretează cererea; instrucțiunile sale explică ce are de făcut și când să consulte directorul.
- **Instrumente:** Un instrument îi permite agentului să facă ceva în afara modelului, cum ar fi să caute într-un fișier sau să solicite unui API lista problemelor deschise.
- **Starea conversației:** Starea păstrează contextul între schimburile de mesaje. Reținerea informațiilor între conversații separate necesită o soluție explicită de stocare și recuperare; nu se întâmplă automat.

## Alegerea unui tip de agent

Înainte de a alege instrumentele, decideți cât de mult control trebuie să aveți asupra agentului. Microsoft descrie
tipurile de agenți pentru fiecare platformă, astfel că un agent de tip prompt din Foundry și un agent declarativ Microsoft 365
nu sunt denumiri interschimbabile. Porniți de la această întrebare privind mediul de producție: **cine controlează orchestrarea
și mediul de execuție — Microsoft sau dumneavoastră?** Orchestrarea este logica ce alege următorul apel al modelului,
instrument, specialist sau pas de aprobare. Găzduirea gestionată nu înseamnă neapărat că Microsoft controlează această
logică: un agent găzduit execută codul dumneavoastră pe o infrastructură gestionată de Foundry.

### Începeți cu platforma și limitele responsabilității

Folosiți această prezentare pentru a alege nivelul de control potrivit scenariului de integrare, în loc să
alegeți implicit cea mai flexibilă opțiune.

| Platformă și opțiune | Ce furnizați | Cine controlează orchestrarea și execuția? | Alegeți când |
|---|---|---|---|
| **Foundry Agent Service: agent de tip prompt** | Un model, instrucțiuni și instrumente acceptate, salvate ca o configurație versionată | Foundry execută agentul și îi coordonează modelul și instrumentele; îl apelați prin Responses API | Instrucțiunile și instrumentele acceptate acoperă sarcina, fără cod personalizat pentru mediul de execuție |
| **Foundry Agent Service: agent de tip prompt bazat pe voce** | Configurația agentului vocal | Foundry gestionează orchestrarea; clienții se conectează prin Voice Live | Aveți nevoie de interacțiune vocală în timp real fără să găzduiți orchestrarea vocală |
| **Foundry Agent Service: agent găzduit** | Codul și frameworkul dumneavoastră, împachetate într-un container | Controlați logica aplicației; Foundry furnizează punctul de acces, identitatea, scalarea, sesiunile și observabilitatea | Aveți nevoie de orchestrare personalizată, middleware, stare, ramificare, aprobări umane sau fluxuri cu mai mulți agenți |
| **Microsoft 365 Copilot: agent declarativ** | Instrucțiuni, cunoștințe și acțiuni | Copilot furnizează propriul orchestrator și propriile modele, fără găzduirea unui motor suplimentar | Doriți să extindeți Copilot în cadrul orchestrării și al controalelor Microsoft 365 existente |
| **Microsoft 365 Copilot: agent cu motor personalizat** | Modelele și orchestrarea dumneavoastră | Controlați motorul și organizați găzduirea în afara Microsoft 365 | Aveți nevoie de fluxuri de lucru complexe sau autonome ori de colaborare între agenți |

Acest curs folosește **Microsoft Foundry**. Un agent găzduit poate folosi Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK sau un alt framework; containerul este unitatea de implementare,
nu o cerință de a folosi o anumită bibliotecă de orchestrare. Reziliența pentru execuții de lungă durată ale
agenților găzduiți a devenit disponibilă general la **28 octombrie 2026**. Această disponibilitate nu face ca fiecare
aplicație să fie automat rezilientă: includeți în proiect mecanisme de recuperare și de gestionare a acțiunilor duplicate.

Apelarea **directă a Responses API** este o altă opțiune atunci când aplicația dumneavoastră controlează
definiția și nu are nevoie de o resursă de agent salvată. Nu confundați acest tipar cu implementarea unui
agent de tip prompt versionat sau a unei aplicații găzduite. Fluxurile de lucru declarative Foundry (previzualizare) au fost retrase
la **1 decembrie 2026**; pentru fluxuri de lucru personalizate noi, folosiți orchestrare bazată pe cod cu Microsoft
Agent Framework într-un agent găzduit.

### Considerați Microsoft Copilot harness o opțiune de mediu de execuție

Componenta **Microsoft Copilot harness** furnizează o buclă de execuție a agentului gestionată de Microsoft. Alege pașii pe măsură ce
lucrul avansează, apelează instrumente, aplică abilități reutilizabile, lucrează cu fișiere într-un sandbox și
deleagă sarcini delimitate unor subagenți încorporați. Nu este un al patrulea tip de agent Foundry.

În Foundry, componenta harness a intrat în **previzualizare publică la 28 octombrie 2026**. Selectați-o pentru un
**agent de tip prompt** care are nevoie de lucrul în mai mulți pași cu instrumente, abilități, fișiere sau comenzi, fără ca
echipa dumneavoastră să administreze bucla. Resursa rămâne un agent de tip prompt, apelat prin propriul punct de acces
Responses API. Capacitățile sale includ instrumente pentru sistemul de fișiere, shell, preluarea de conținut web și subagenți,
abilități împachetate în foldere `SKILL.md` și instrumente MCP compatibile. Fiecare conversație are un
spațiu de lucru separat, izolat într-un sandbox.

> **Aspect esențial:** În Foundry, selectați Microsoft Copilot harness **(previzualizare)** numai la
> crearea agentului; schimbarea unui agent existent nu este acceptată. Utilizarea propriului model nu este
> acceptată în acest mediu de execuție. Microsoft nu recomandă previzualizarea pentru sarcini de producție.

Comparați cele două medii de execuție în [laboratorul pentru agenți salvați](../lesson-2-agent-development/saved-agents/README.md):
cereți mai întâi unui agent de tip prompt implicit o listă de verificare, apoi cereți componentei harness să salveze una și să o citească la următorul schimb de mesaje.

Copilot Studio oferă și Microsoft Copilot harness, alături de componenta sa harness standard.
Crearea în limbaj natural **(previzualizare)** înlocuiește crearea explicită a subiectelor; abilitățile înlocuiesc
instrumentele de tip prompt, iar hook-urile înlocuiesc subiectele pentru comportamentul pe durata ciclului de viață. Include Code
Interpreter nativ și memorie **(previzualizare)**, cu facturare în funcție de utilizare în **Copilot Credits**.
Actualizarea din Studio **(previzualizare)** poate crea un agent harness nou dintr-un agent standard; nu
presupuneți că limitele de selecție din Foundry se aplică identic pe toate platformele.

### Luați separat deciziile privind producția

Alegeți o buclă gestionată de Microsoft când comportamentul acceptat este suficient. Alegeți un agent găzduit
când trebuie să controlați frameworkul, orchestrarea, middleware-ul, dependențele sau modelul de proces.
În ambele cazuri, analizați identitățile, permisiunile instrumentelor, limitele aprobărilor, trasarea și costurile înainte de
implementare. Un mediu de execuție gestionat nu elimină responsabilitatea pentru acțiunile instrumentelor dumneavoastră.

Pentru utilizatorii Microsoft 365, agenții declarativi moștenesc controalele Microsoft 365 de securitate, conformitate și
AI responsabilă. Agenții cu motor personalizat vă oferă controlul, dar vă lasă responsabilitatea pentru securitatea
și conformitatea motorului. Agenții Foundry pot fi publicați și în Microsoft
Teams și Microsoft 365 Copilot: locul în care utilizatorii interacționează cu un agent nu determină cine controlează motorul acestuia.

> **Aspect esențial:** Doriți ca Microsoft să execute bucla de decizie? Alegeți un agent declarativ sau un
> agent de tip prompt Foundry; luați în considerare Copilot harness **(previzualizare)** în Foundry numai după acceptarea
> condițiilor de previzualizare. Trebuie să controlați acea buclă? Alegeți un agent cu motor personalizat sau un agent găzduit în Foundry.

### De ce folosește acest curs un agent găzduit

Agentul dumneavoastră de integrare a dezvoltatorilor acoperă responsabilitățile de **căutare a angajaților**, **recomandare de sarcini** și
**asistență la programare** Microsoft Agent Framework vă permite să controlați rutarea acestora,
transferurile și orchestrarea mai multor agenți, în loc să depindeți de o buclă gestionată fixă. **Acesta este
motivul pentru care Lecția 4 implementează un agent găzduit.** Acea implementare începe în mod deliberat cu un singur agent care folosește instrumente
și acoperă căutarea angajaților, învățarea și programarea, nu cu întregul flux de lucru al specialiștilor; Lecțiile 2–3
prezintă transferurile, iar Lecția 7 adaugă agenți parteneri conectați prin rețea. Un agent găzduit păstrează această cale către
orchestrarea personalizată, fără a fi nevoie să gestionați personal infrastructura de găzduire.

## Cazul nostru de utilizare pentru agenți AI

![Ce construim?](../../../translated_images/ro/what-are-we-building.1ff3b9a752eb8570.webp)

Pentru acest curs, vom construi o aplicație cu agenți AI care îi ajută pe noii dezvoltatori să se integreze în echipa noastră de dezvoltare a agenților AI!

Înainte de a începe dezvoltarea, primul pas pentru crearea unei aplicații de succes cu agenți AI este definirea unor scenarii clare privind modul în care ne așteptăm ca utilizatorii să lucreze cu agenții noștri AI.

Pentru această aplicație, vom lucra cu următoarele scenarii:

**Scenariul 1**:  O persoană nou angajată se alătură organizației noastre și dorește să afle mai multe despre echipa sa și despre cum poate lua legătura cu membrii acesteia.

**Scenariul 2:** O persoană nou angajată dorește să afle care ar fi cea mai potrivită primă sarcină la care să lucreze.

**Scenariul 3:** O persoană nou angajată dorește să adune resurse de învățare și exemple de cod care să o ajute să înceapă rezolvarea acestei sarcini.

## Identificarea instrumentelor și serviciilor

Acum că am creat aceste scenarii, următorul pas este să le asociem cu instrumentele și serviciile de care agenții noștri AI vor avea nevoie pentru a îndeplini aceste sarcini.

Acest proces se încadrează în categoria ingineriei contextului, deoarece ne vom concentra pe asigurarea faptului că agenții noștri AI au contextul potrivit la momentul potrivit pentru a îndeplini sarcinile.

Să parcurgem fiecare scenariu și să aplicăm principii bune de proiectare a agenților, enumerând sarcina, instrumentele și rezultatele dorite pentru fiecare agent.

![Proiectarea agenților](../../../translated_images/ro/agent-design.07edb7ae37f47803.webp)

### Scenariul 1 - Agentul de căutare a angajaților

**Sarcină** - Să răspundă la întrebări despre angajații organizației, precum data angajării, echipa actuală, locația și poziția anterioară.

**Instrumente** - Un depozit de date cu lista actuală a angajaților și organigrama

**Rezultate** - Poate prelua informații din depozitul de date pentru a răspunde la întrebări generale despre organizație și la întrebări specifice despre angajați.

### Scenariul 2 - Agentul de recomandare a sarcinilor

**Sarcină** - Pe baza experienței de dezvoltare a persoanei nou angajate, să propună 1–3 probleme la care aceasta poate lucra.

**Instrumente** - GitHub MCP Server pentru a obține problemele deschise și a construi un profil al dezvoltatorului

**Rezultate** - Asociază commiturile recente vizibile ale unui dezvoltator cu problemele deschise dintr-un repository specificat de acesta. Dacă istoricul disponibil este prea scurt pentru o recomandare, explică ce lipsește.

### Scenariul 3 - Agentul asistent pentru programare

**Sarcină** - Pe baza problemelor deschise recomandate de agentul „Recomandare de sarcini”, să caute și să furnizeze resurse și să genereze fragmente de cod pentru a ajuta angajatul.

**Instrumente** - Microsoft Learn MCP pentru a găsi resurse; un model de programare pentru a genera fragmente de cod personalizate.

**Rezultate** - Dacă solicitați ajutor suplimentar pentru programare, fluxul de lucru folosește Microsoft Learn MCP pentru a
găsi resurse, apoi transferă sarcina agentului de programare pentru a genera fragmente de cod cu explicații.
Exemplul de programare furnizat generează cod cu ajutorul modelului; nu execută acel cod în Code
Interpreter.

## Proiectarea arhitecturii aplicației noastre cu agenți

Acum că am definit fiecare agent, să creăm o diagramă de arhitectură care ne va ajuta să înțelegem cum vor lucra agenții împreună și separat, în funcție de sarcină:

![Arhitectura agenților](../../../translated_images/ro/agent-architecture.4fd5efa371e77a3c.webp)

În Lecția 2, sistemul de recomandare a sarcinilor GitHub rulează separat. Copiați o problemă recomandată în fluxul de integrare dacă doriți ajutor pentru documentare sau programare. Fluxul însuși rutează cererile între specialiștii în angajați, învățare și programare.

## Pașii următori

Acum că am proiectat fiecare agent și sistemul nostru de agenți, să trecem la următoarea lecție, în care vom dezvolta fiecare dintre acești agenți!

## Resurse

- [Prezentare generală Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenți de tip prompt în Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizarea Microsoft Copilot harness cu agenți de tip prompt (previzualizare)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunțul Microsoft Copilot harness și reziliența agenților găzduiți](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenți bazați pe Microsoft Copilot harness în Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compararea agenților declarativi și a celor cu motor personalizat pentru Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrarea Microsoft Agent Framework cu Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Retragerea fluxurilor de lucru declarative Foundry și migrarea](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Reziliența agenților găzduiți cu execuție de lungă durată](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**În continuare:** [Lecția 2 — Dezvoltarea agenților](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->