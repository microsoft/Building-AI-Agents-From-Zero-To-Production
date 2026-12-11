# Dnevnik sprememb

Vse pomembne spremembe **Ustvarjanje agentov umetne inteligence od nič do produkcije** so dokumentirane tukaj.

Oblika temelji na [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Ta tečaj je sproti razvijajoč se učni načrt in ne različicami opredeljen programski paket, zato so vnosi razvrščeni
po datumu objave posameznega sklopa sprememb, ne po številki semantične različice.

## 10. december 2026

- Dodano [Lekcija 8: Gostovani agenti v lastnem gruči AKS](./lesson-8-hosted-agents-on-aks/README.md)
  za **predogledno** možnost uporabe lastne gruče AKS. Obravnava, kdaj jo izbrati, skupni operativni
  model in identitete, omejitve predogleda (vključno z nezmožnostjo uvajanja izvorne kode, zato je potrebna
  slika vsebnika), omrežje in dovoljenja ter potek uvajanja, klicanja in nadzora
  vodnik. Vključuje vzorčnega agenta na osnovi vsebnika z `azure.yaml` ki uporablja
  `agentHosting`, in orodje za delo brez povezave `aks_preflight.py` za preverjanje gruče AKS glede na
  dokumentirane zahteve. Vključena sta nova `aks-hosted-agents` veščina in testi brez povezave. Vzorčni
  agent in njegova slika vsebnika sta bila preizkušena v delujoči `gpt-5.1` uvedbi zunaj gruče AKS.
  Ustvarjanje gruče, uvajanje v AKS in nadzor sledijo storitvi Microsoft Learn in uradnemu
  vzorcu ter niso bili preizkušeni od začetka do konca, saj zahtevajo naročnino z omogočenim predogledom in
  plačljiva vozlišča Kata.
- Dodana sta bila [laboratorij za agenta s shranjenim pozivom in ogrodje Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Udeleženci lahko primerjajo različico definicije poziva, ogrodje v predogledu z delovnim prostorom
  datotek za vsak pogovor ter obstoječe gostovano izvajalno okolje Python. Vzorec ogrodja omogoča branje/in pisanje
  datotek, ne da bi omogočil ukaze lupine, pridobivanje spletnih vsebin ali podagente.
- Izvedljive vzorce smo posodobili na združljive, zaklenjene komponente SDK. Popravili smo registracijo DevUI,
  indeksiranje vektorske shrambe, vhodne podatke za vrednotenje, gostovano uvajanje, predvajanje pogovorov ChatKit,
  preverjanje pristnosti pri odkrivanju Toolbox in obravnavo zahtev/ter odgovorov A2A.
- Razširili smo [neprekinjeno integracijo tečaja](./README.md#validate-the-samples) z bajtno kompilacijo in povezavami do spremenjenih dokumentov
  na izvajalne teste pogodb, preverjanja sprednjega dela, gradnje vsebnikov, ki zaženejo gostovana agenta iz lekcij 4
  in 8 AKS, preverjanja definicij azd ter vse vzdrževane datoteke Markdown.
  Za zahtevke za združitev in tedenske zagone poverilnice Azure niso potrebne. Ločen ročni hitri preizkus lahko
  cilja obstoječo gostovano uvedbo, privzeto uvedbo poziva ali uvedbo upravljanega ogrodja. Poteki dela GitHub Actions
  se preverjajo z actionlint, vključno s predlogami za uvajanje in vrednotenje iz lekcije 13.
  Prvi zagon na GitHub-hosted runnerju je odkril dve napaki, ki ju lokalni zagoni niso: lychee 0.24 je znova zapakiral
  svoj arhiv, zato je bil preverjevalnik povezav prestavljen na `lychee-action` različico 2.9.0, preverjanja vsebnika pa
  zdaj ponovijo poskus ob vsaki napaki povezave, ker Docker v Linuxu ponastavi povezavo na objavljena vrata
  dokler strežnik v vsebniku ne začne poslušati.
- Dependabot smo razširili z GitHub Actions na sedem zaklenjenih naborov zahtev za Python, sprednji del ChatKit
  in osnovne slike vsebnikov. Posodobitve so združene v tedenske zahtevke za združitev po
  sedemdnevnem čakalnem obdobju, da jih potek preverjanja tečaja preizkusi pred združitvijo.
- Preverjeno orodjarno smo posodobili na **azd 1.40.2** in razširitev Foundry agents **1.3.1**
  (prej `1.0.0-beta.22`). Zahtevki za združitev preizkušajo te zaklenjene različice. Tedenski zagon preizkuša tudi
  najnovejši azd in `azd ext install microsoft.foundry`, torej način namestitve, ki ga učijo lekcije,
  zato se tam pokaže nova izdaja pred prihodom do udeležencev. Paket
  `microsoft.foundry` ne vključuje razširitve Beta evaluations
  (`azure.ai.evaluations`, ki jo uporablja `azd ai eval`) ali razširitve Beta dataset
  (`azure.ai.dataset`, ki jo uporablja `azd ai dataset`); lekcije, ki ju potrebujejo, ju namestijo izrecno.
  Preizkus čiste namestitve je pokazal, da ukazi za nabor podatkov v postopku čiščenja lekcije 9 niso prestali
  preverjanja dokumentacije, dokler ni bila ta razširitev zaklenjena.
- Dodani so bili testi pogodb repozitorija brez povezave (`tests/test_repository_contracts.py`). Preverjanje v CI
  z namerno poškodovanim manifestom je pokazalo, da `azd ai agent doctor --local-only` ne
  preverja obstoja vstopne točke za uvajanje kode, zato testi preverjajo projektno mapo, vstopno točko, Dockerfile in dokumentirane spremenljivke vsake definicije azd.
  Prav tako povzročijo napako, če testni nabor ni povezan s CI, ter pregledujejo izvorno kodo za umaknjene modele, stare odjemalce in delujoče identifikatorje ali skrivnosti.
  Vsako pravilo je bilo potrjeno z napako pri vnaprej vneseni kršitvi, ne da bi se izpisala ustrezna vrednost.
  Vsako pravilo je bilo potrjeno z napako pri vnaprej vneseni kršitvi, ne da bi se izpisala ustrezna vrednost.
- Dodano je bilo preverjanje dokumentacije, `.github/scripts/check_azd_docs.py`, ki razreši `azd` ukaze v primerih Markdown in blokih GitHub Actions
  glede na nameščeni CLI `run:` in javi napako `--help`ob neznanem podukazu ali zastavici. V CI se izvaja z različicami razširitev, zaklenjenimi v
  , tedensko pa z najnovejšo izdajo, zato se preimenovana zastavica zazna
  `.github/azd-extensions.txt`preden jo uporabi udeleženec. Zadnji lokalni zagon je v čisti konfiguraciji azd, ki je vsebovala samo
  zaklenjene razširitve, preveril 337 ukazov
  in 64 različnih (brez zastarelih ukazov. Predhodni preizkusni) dokument s šestimi vnaprej vnesenimi napakami je poročal o vseh šestih.
  dokument s šestimi vnaprej vnesenimi napakami je poročal o vseh šestih.
- Dokumentiran je življenjski cikel modelov in dodano tedensko varovalo. Microsoft Learn navaja, da se `gpt-5-codex` umikajo
  17. marca 2027 in `gpt-5.1` 13. julija 2027, zato osnovni README in `AGENTS.md` zdaj to navajata ter
  pojasnjujeta, kako preiti na novejši model. `.github/scripts/check_model_lifecycle.py` bere urnik
  umikanja v Learn, poišče vse modele, navedene v izvornih datotekah, ter opozori 180 dni pred umikom in
  povzroči napako 60 dni pred njim. Izvaja se po tedenskem urniku in ne ob zahtevkih za združitev. Sami modeli tečaja
  ostajajo nespremenjeni in pred navedenimi datumi še vedno zahtevajo odločitev.
- Lekcije 1–7 so bile preizkušene v delujočem projektu Microsoft Foundry (`gpt-5.1`) in ugotovljene težave so bile odpravljene.
  Odjemalec iz lekcije 7 zdaj prebere kartico agenta A2A, preden pokliče strežnik, strežnik pa ne
  ponovi več končnega odgovora. Prvi delujoči hitri preizkus gostovanega agenta iz lekcije 4 je odgovoril na
  nepovezano zahtevo, zato so navodila o njegovem obsegu strožja, celoten nabor hitrih preizkusov pa zdaj uspe. Eden od
  vzorcev v lekciji 2, ki potrebuje osebni žeton GitHub, ni bil zagnan, koraki za lastno
  shrambo in gostitelja zmogljivosti v lekciji 5 pa niso bili preizkušeni v delujočem okolju.
- Dodana je bila [lekcija 9: Agent Optimizer](./lesson-9-agent-optimizer/README.md) (v predogledu), ki vključuje
  zanko optimizacije na podlagi vrednotenja in pregleda kandidatov. Zmagovalec v delujočem okolju je izboljšal izmerjeni
  rezultat, vendar se je preveč prilagodil majhnemu naboru podatkov, zato lekcija pred uporabo zahteva vrednotenje na ločenem naboru.
- Dodana je bila [lekcija 10: Rutine](./lesson-10-routines/README.md) (v predogledu), ki vključuje načrtovane in
  z dogodki sprožene zagone agentov, zgodovino izvajanj, upravljanje življenjskega cikla in čiščenje. Enkratne in petminutne
  rutine cron so bile preizkušene v delujočem okolju; poti, sprožene z dogodki, so dokumentirane, a nepreverjene.
- Dodana je bila [lekcija 11: Glasovni agenti](./lesson-11-voice-agents/README.md), ki obravnava splošno dostopno pot upravljanega glasu
  ter omejitve predogleda za funkcije sprotnega izvajanja, telefonije in sorodne funkcije. Odjemalca za vneseno besedilo in WAV
  sta bila preizkušena v delujočem okolju; čista `azd deploy` in vhod z mikrofonom ostajata nepreverjena.
- Dodana je bila [lekcija 12: Nadzor v produkciji](./lesson-12-production-monitoring/README.md), ki obravnava
  sledi Application Insights, KQL in neprekinjeno vrednotenje. Končne filtrirane poizvedbe za zagone, količino in
  napake so bile znova izvedene v delujočem okolju in strežniške razpone agenta štejejo enkrat.
- Dodana je bila [lekcija 13: CI/CD za agente](./lesson-13-agent-cicd/README.md), s predlogami za GitHub Actions
  za preverjanja zahtevkov za združitev brez povezave, hitre preizkuse v uprizoritvenem okolju, vrata vrednotenja, promocijo in povrnitev.
  Ukazi so bili znova izvedeni v začasnem projektu; niti zagon na GitHub-hosted runnerju niti
  `azd pipeline config` nista bila izvedena.
- Dodana je bila [lekcija 14: Pomnilnik in veščine](./lesson-14-memory-and-skills/README.md) (v predogledu), ki obravnava
  pomnilnik med pogovori, izolacijo uporabnikov, brisanje pomnilnika in različicami opredeljene veščine za ponovno uporabo. Poteki dela SDK
  so bili preizkušeni v delujočem okolju; `azd ai skill` operacije CLI ostajajo nepreverjene.

## 2. december 2026

### Dodano
- **Izbira vrste agenta** v lekciji 1: agent prompta Foundry, glasovni agent prompta in gostovani agenti;
  neposredni klici API-ja Responses; deklarativni agenti in agenti z mehanizmom po meri za Microsoft 365 Copilot; ter
  ogrodje Microsoft Copilot kot izbira izvajalnega okolja, ne pa dodatna vrsta agenta.
- Kratke povezave v lekcijah 4–7 pojasnjujejo, zakaj Developer Onboarding Agent uporablja gostovanega
  agenta, kako orodjarne delujejo z različnimi vrstami agentov in kako se vgrajeni podagenti razlikujejo od omrežnih vrstnikov A2A.
- Primerjava za produkcijo, postavka kontrolnega seznama za upravljanje izvajalnega okolja in vaja za razvrščanje scenarijev
  v lekciji 5 ter aktualne izvorne povezave v vsaki lekciji.

### Spremenjeno
- Osvežitev je bila preverjena glede na dokumentacijo Microsofta z dne **2. decembra 2026**. Microsoftov
  Copilot harness v okolju Foundry ostaja v **(predogledu)**, z izbiro samo ob ustvarjanju, brez podpore za
  lastni model in brez priporočila za produkcijsko uporabo.
- Razlikovali smo nadgradnjo v Copilot Studio, ki je v **(predogledu)**, in iz standardnega agenta ustvari novega agenta ogrodja, od
  izbire izvajalnega okolja v Foundryju, ki je na voljo samo ob ustvarjanju.
- Popravljene so bile zastarele smernice: **Azure AI User → Foundry User**, brezplačno/vedno vklopljeno sledenje →
  izrecno konfigurirana telemetrija z morebitnimi stroški, selitev v teku → že
  preseljeni vzorec, trditve o Code Interpreter → priloženi vzorec kodiranja samo z modelom.
- Zasebno omrežje je bilo ločeno od osnovne izbire/standardne shrambe: BYO virtualno omrežje
  podpira oboje. Razlikovanje med Hosted Agent in Capability Host je ohranjeno.
- Prejšnji odlomki SDK za Toolbox so označeni kot zgodovinski ali ponazoritveni, dodane pa so povezave do aktualnih navodil za upravljanje, ne da bi spreminjali vzorce kode ali zaklenjene odvisnosti. Pojasnjeno je, da vodnik za selitev
  beleži podpise SDK iz julija in ne trenutnih različic odvisnosti.
  beleži podpise SDK iz julija in ne trenutnih različic odvisnosti.
- Nadomestili smo nadomestno besedilo o prihodnjih možnostih gostovanja v osnovnem README s pregledom vrst agentov ter navodila o umiku GitHub Models spremenili v preteklik.
  Nadomestili smo nadomestno besedilo o prihodnjih možnostih gostovanja v osnovnem README s pregledom vrst agentov ter navodila o umiku GitHub Models spremenili v preteklik.
- Popravili smo prestavljene povezave do virov ChatKit in A2A, namesto programskega končne točke povezali dokumentacijo Learn MCP ter iz lekcije 4 odstranili neobstoječi vnos načrta izvedbe.
  Popravili smo prestavljene povezave do virov ChatKit in A2A, namesto programskega končne točke povezali dokumentacijo Learn MCP ter iz lekcije 4 odstranili neobstoječi vnos načrta izvedbe.

### Zastarelo / Odstranjeno
- **Deklarativni poteki dela Foundry (v predogledu) so bili umaknjeni 1. decembra 2026.** Uporabite orkestracijo na osnovi kode
  z Microsoft Agent Framework v gostovanem agentu. To ne pomeni umika potekov dela Agent
  Framework. Glejte [navodila za selitev storitve](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` ostaja referenca za SDK iz julija 2026, ne pa vodnik po spremembah storitve.

## 13. julij 2026

### Dodano
- **Higiena repozitorija za javno deljenje** — utrjeni so bili `.gitignore` namenski razdelki za
  Python / zvezke / skrivnosti / in operacijske sisteme (različice datotek env, pri čemer so ostali vsi `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)sledeni. Dodani so bili ta `*.env.example`
  dnevnik sprememb `CHANGELOG.md`, `AGENTS.md` vodnik za sodelavce/in veščina tečaja
  datoteke.

### Spremenjeno
- Repozitorij je bil pripravljen za javno deljenje: iz objavljene dokumentacije so bili odstranjeni osebni identifikatorji in identifikatorji delujočih okolij
  (ter imena računov, projektov, skupin virov in identitet) zasebno
  posodobitev/poročila o analizi vrzeli je bilo odstranjeno iz repozitorija (; povzetek za udeležence je v tem
  dnevniku sprememb).

## [2026 Foundry modernisation]

Popolna tehnična, terminološka in učna posodobitev, s katero je tečaj usklajen s platformo
**Microsoft Foundry 2026** . Glejte `MIGRATION-GUIDE.md` za podrobnosti o selitvi na ravni kode.

### Dodano
- **Lekcija 5 – Gostovani agenti za produkcijo** (`lesson-5-hosted-agents-production/`): gostovani agenti v primerjavi z
  gostitelji zmogljivosti, lastna shramba Cosmos DB / in / AI Search, pomnilnik in trajna hramba niti,
  poteki odobritve MCP za gostovane agente ter kontrolni seznam upravljanja.
- **Lekcija 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): orodja definirajte enkrat in jih upravljajte
  centralno; vključuje tudi izvedljiv vzorec uporabe (`toolbox_agent.py`) ki doseže orodjarno prek
  ene same končne točke MCP.
- **Lekcija 7 – Več agentov in A2A** (`lesson-7-multi-agent-a2a/`): izpostavite agenta prek odprtega protokola
  Agent-to-Agent ((A2A)) in (`a2a_server.py`) uporabite oddaljenega agenta kot vrstnika
  (`a2a_client.py`). Preverjeno v delujočem okolju od začetka do konca.
- **Agent za priporočila opravil** (`lesson-2-agent-development/task-recommendation-agent.py`):
  izvede scenarij 2 iz lekcije 1 z oddaljenim strežnikom MCP GitHub kot orodjem.
- **Skript za nastavitev vektorske shrambe** (`setup_vector_store.py`): ustvari in napolni vektorsko shrambo,
  od katere je odvisen agent za iskanje zaposlenih, (ki je bil prej naveden, vendar je manjkal.).
- **CI-smoke preizkus + statična kontrola** (`.github/workflows/smoke-test-hosted-agent.yml`): eno `static` opravilo izvaja
  `py_compile` in markdown-link-check ob vsakem PR/; drugo `smoke` opravilo izvaja preizkus AI Smoke Test
  akcija za nameščenega gostovanega agenta (OIDC, `workflow_dispatch`).
- **Predpogoji in navodila za nastavitev** so dodani vsaki lekciji in korenskemu README-ju
  (Python 3.12+, `az login`navodila glede modelov, stroškov in čiščenja).
- **Nov osrednji dokument**: `MIGRATION-GUIDE.md`.

### Spremenjeno
- **Sprememba blagovne znamke**: *Azure AI Foundry* → **Microsoft Foundry** v celotnem tečaju.
- **Selitev SDK-ja** na aktualni vmesnik Microsoft Agent Framework — vzorci zdaj uporabljajo
  `agent-framework` `1.2.0` skupaj z `FoundryChatClient` ter **Responses API**, ki nadomešča
  prejšnje `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` vzorce.
- **Zaklenjene odvisnosti**: `requirements.txt` zdaj zaklepa različice `agent-framework`, `agent-framework-foundry`
  ter povezanih paketov namesto nameščanja nezaklenjenih predizdaj, zaradi česar so vzorci ponovljivi.
- **Spremenljivke okolja** usklajene v `deploy.py`, `agent.yaml`, `main.py` ter
  `.env.example` datotekah.
- Arhitekturni diagrami v README-ju in/katalog scenarijev za agente sta preoblikovana tako, da ustrezata objavljeni kodi.

### Popravljeno
- Popravljena napačna povezava v korenskem README-ju do lekcije 4 (`lesson-4-agentdeployment`).
- Napisana prej prazna datoteka README za lekcijo 3 (vrednotenje + opazljivost).
- Nadomeščen zastareli `asyncio.get_event_loop().run_until_complete` vzorec v
  agentu za priporočanje učenja.

### Zastarelo / Odstranjeno
- Odstranjena je vsa uporaba umaknjenih **GPT-4o / GPT-4.1** modelov. Vzorci za klepet in vrednotenje zdaj uporabljajo
  **gpt-5.1**; vzorci za programiranje uporabljajo **gpt-5-codex**.
- Dokumentirano je, da se **GitHub Models** ukinja (30. julija 2026); tečaj uporablja vse modele
  prek Microsoft Foundry in ni odvisen od GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->