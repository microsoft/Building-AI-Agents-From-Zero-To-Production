# Dnevnik sprememb

Vse pomembne spremembe v tečaju **Gradnja agentov umetne inteligence od začetka do produkcije** so dokumentirane tukaj.

Oblika temelji na projektu [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Ta tečaj je živ učni načrt in ne programski paket z različicami, zato so vnosi razvrščeni
po datumu objave sprememb in ne po številki semantične različice.

## 11. december 2026

- Osvežena je bila javna osnovna slika razvojnega vsebnika na
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, pri čemer je ohranjeno okolje izvajanja tečaja
  Python 3.12 in izrecno določena glavna različica slike.
- Dodana je bila pokritost CI, ki zgradi celoten razvojni vsebnik, zažene njegov ukaz za nastavitev,
  preveri odvisnosti in zažene korenski nabor testov kot uporabnik brez skrbniških pravic `vscode` .
  Test pogodbe brez povezave preprečuje, da bi posodobitve slike neopazno spremenile Python
  brez posodobitve matrike CI tečaja.

## 10. december 2026

- Dodana je bila [Lekcija 8: Gostovani agenti v lastnem gručenju AKS](./lesson-8-hosted-agents-on-aks/README.md)
  za **predogledno** možnost uporabe lastnega gručenja AKS. Obravnava, kdaj jo izbrati, skupni operativni
  model in identitete, omejitve predogleda (vključno z odsotnostjo uvajanja izvorne kode, zato je potrebna
  slika vsebnika), omrežje in dovoljenja ter vodnik za uvajanje, klicanje in spremljanje.
  Vključuje vzorčnega agenta, ki temelji na vsebniku, z `azure.yaml` ki uporablja
  `agentHosting`, in orodje brez povezave `aks_preflight.py` za preverjanje gručenja AKS glede na
  dokumentirane zahteve. Vključeni sta nova `aks-hosted-agents` veščina in testi brez povezave. Vzorčni
  agent in njegova slika vsebnika sta bila preizkušena v delujoči `gpt-5.1` uvedbi zunaj gručenja AKS.
  Ustvarjanje gručenja, uvajanje v AKS in spremljanje sledijo dokumentaciji Microsoft Learn in uradnemu
  vzorcu ter niso bili izvedeni od začetka do konca, ker zahtevajo naročnino z omogočenim predogledom in
  plačljiva vozlišča Kata.
- Dodana je bila [laboratorijska vaja z agentom s shranjenim pozivom in ogrodjem Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Udeleženci lahko primerjajo različico definicije poziva, predogledno ogrodje z delovnim prostorom
  za datoteke za posamezen pogovor in obstoječe gostovano izvajalno okolje Python. Vzorec ogrodja omogoča branje/in pisanje
  brez omogočanja ukazov lupine, pridobivanja podatkov s spleta ali podagentov.
- Izvedljive vzorce smo posodobili na združljive komponente SDK z določenimi različicami. Popravili smo registracijo DevUI,
  indeksiranje vektorskih shramb, vhodne podatke za vrednotenje, gostovano uvajanje, predvajanje pogovorov ChatKit,
  preverjanje pristnosti pri odkrivanju Toolbox in obravnavo zahtev ter/odgovorov A2A.
- Razširili smo [CI tečaja](./README.md#validate-the-samples) s preverjanja bajtne kode in povezav v spremenjenih dokumentih
  na izvajalne teste pogodb, preverjanja vmesnika, gradnje vsebnikov, ki zaženejo gostovana agenta za lekciji 4
  in 8 za AKS, preverjanja definicij azd in vse vzdrževane datoteke Markdown.
  Zahteve za združitev in tedenski zagoni ne potrebujejo poverilnic Azure. Ločen ročni preizkus delovanja lahko
  cilja na obstoječo uvedbo gostovanega agenta, agenta s privzetim pozivom ali upravljanega ogrodja. Delovni tokovi
  GitHub Actions se preverjajo z actionlint, vključno s predlogami za uvajanje in vrednotenje v lekciji 13.
  Prvi zagon v okolju GitHub-hosted je odkril dve napaki, ki ju lokalni zagoni niso: lychee 0.24 je prepakiral
  svoj arhiv, zato je bil preverjevalnik povezav posodobljen na `lychee-action` 2.9.0, preverjanja vsebnika pa
  zdaj ponavljajo poskus ob vsaki napaki povezave, saj Docker v Linuxu ponastavi povezavo z objavljenimi vrati,
  dokler strežnik v vsebniku ne začne poslušati.
- Dependabot smo razširili s storitve GitHub Actions še na sedem naborov zahtev za Python z določenimi različicami, vmesnik
  ChatKit in osnovne slike vsebnikov. Posodobitve so združene v tedenske zahteve za združitev po
  sedemdnevnem čakalnem obdobju, da jih potek dela za preverjanje tečaja preizkusi pred združitvijo.
- Preverjeno orodje smo posodobili na **azd 1.40.2** in razširitev **Foundry agents 1.3.1**
  (je bila prej `1.0.0-beta.22`). Zahteve za združitev preverijo te določene različice. Tedenski zagon preveri tudi
  najnovejši azd in `azd ext install microsoft.foundry`, kar je način namestitve, ki ga
  učijo lekcije, zato se nova izdaja v tej preverbi pokaže, še preden doseže udeležence. Paket
  `microsoft.foundry` ne vključuje razširitve Beta evaluations
  (`azure.ai.evaluations`, ki jo uporablja `azd ai eval`) niti razširitve Beta dataset
  (`azure.ai.dataset`, ki jo uporablja `azd ai dataset`); lekcije, ki ju potrebujejo, ju namestijo izrecno.
  Zagon čiste namestitve je pokazal, da ukazi za čiščenje nabora podatkov v lekciji 9 niso prestali
  preverjanja dokumentacije, dokler ni bila ta razširitev dodana z določeno različico.
- Dodani so bili testi pogodb repozitorija brez povezave (`tests/test_repository_contracts.py`). Preverjanje CI
  z namerno pokvarjenim manifestom je pokazalo, da `azd ai agent doctor --local-only` ne
  preverja obstoja vstopne točke za uvedbo kode, zato testi preverijo mapo projekta, vstopno točko, datoteko Dockerfile in dokumentirane spremenljivke za vsako definicijo azd.
  Prav tako odpovejo, če nabor testov ni vključen v CI, ter preiščejo izvorno kodo za umaknjene modele, zastarele odjemalce in delujoče identifikatorje ali skrivnosti.
  Prav tako zaznajo manjkajočo vključitev testov v CI ter pregledajo izvorno kodo za umaknjene modele, podedovane odjemalce in aktivne identifikatorje ali skrivnosti.
  Vsako pravilo je bilo preverjeno tako, da je odpovedalo ob namerno vstavljeni kršitvi, ne da bi izpisalo najdeno vrednost.
- Dodano je bilo preverjanje dokumentacije, `.github/scripts/check_azd_docs.py`, ki razreši `azd` ukaze v
  primerih Markdown in blokih GitHub Actions `run:` glede na `--help`nameščenega vmesnika CLI ter odpove
  ob neznanem podukazu ali zastavici. V CI se izvaja z različicami razširitev, določenimi v
  `.github/azd-extensions.txt`, tedensko pa z najnovejšo izdajo, tako da je preimenovana zastavica zaznana
  še preden naleti nanjo udeleženec. Zadnji lokalni zagon je v čisti konfiguraciji azd, ki je vsebovala samo
  razširitve z določenimi različicami, preveril 337 ukazov (64 različnih) in ni našel zastarelih ukazov. Prejšnji preizkusni
  dokument s šestimi namerno vnesenimi napakami je poročal o vseh šestih.
- Dokumentiran je življenjski cikel modelov in dodano tedensko varovalo. Microsoft Learn navaja, da se `gpt-5-codex` umikata
  17. marca 2027 oziroma `gpt-5.1` 13. julija 2027, zato korenska README in `AGENTS.md` zdaj to navajata ter
  pojasnjujeta, kako preiti na novejši model. `.github/scripts/check_model_lifecycle.py` bere urnik
  umikov v Learn, poišče vse modele, navedene v virih, in opozori 180 dni pred umikom ter
  odpove 60 dni pred njim. Izvaja se po tedenskem urniku in ne ob zahtevah za združitev. Modeli tečaja
  se niso spremenili in je treba o njih še vedno odločiti pred navedenimi datumi.
- Lekcije 1–7 smo preizkusili v delujočem projektu Microsoft Foundry (`gpt-5.1`) in odpravili odkrite težave.
  Odjemalec v lekciji 7 zdaj prebere kartico agenta A2A, preden pokliče strežnik, strežnik pa ne
  ponavlja več končnega odgovora. Prvi preizkus delovanja gostovanega agenta iz lekcije 4 je odgovoril na
  vprašanje zunaj svoje domene, zato so navodila za njegovo področje strožja in zdaj uspe celoten nabor preizkusov. En vzorec
  v lekciji 2, ki potrebuje osebni žeton GitHub, ni bil izveden, prav tako v živo niso bili izvedeni koraki za
  lastno shrambo in gostitelja zmožnosti iz lekcije 5.
- Dodana je bila [Lekcija 9: Optimizator agentov](./lesson-9-agent-optimizer/README.md) (v predogledu), z zanko
  optimizacije na podlagi vrednotenja in pregleda kandidatov. Zmagovalec v živo je izboljšal izmerjeno
  oceno, vendar se je preveč prilagodil majhnemu naboru podatkov, zato lekcija pred uporabo zahteva vrednotenje na ločenem naboru.
- Dodana je bila [Lekcija 10: Rutine](./lesson-10-routines/README.md) (v predogledu), z načrtovanimi in
  z dogodki sproženimi zagoni agentov, zgodovino izvajanj, upravljanjem življenjskega cikla in čiščenjem. Enkratne rutine in rutine cron s petminutnim intervalom
  so bile preizkušene v živo; poti, sprožene z dogodki, so dokumentirane, vendar nepreverjene.
- Dodana je bila [Lekcija 11: Glasovni agenti](./lesson-11-voice-agents/README.md), ki obravnava glasovno pot z upravljanim GA
  in meje predogleda za funkcije v realnem času, telefonijo in sorodne možnosti. Odjemalci za vneseno besedilo in WAV
  so bili preizkušeni v živo; čisto `azd deploy` uvajanje in vhod z mikrofonom ostajata nepreverjena.
- Dodana je bila [Lekcija 12: Spremljanje produkcije](./lesson-12-production-monitoring/README.md), ki obravnava
  sledi Application Insights, KQL in neprekinjeno vrednotenje. Končne filtrirane poizvedbe za izvajanja, količino in
  napake so bile znova izvedene v živo in enkrat štejejo strežniške razpone agentov.
- Dodana je bila [Lekcija 13: CI/CD za agente](./lesson-13-agent-cicd/README.md), s predlogami GitHub Actions
  za preverjanja zahtev za združitev brez povezave, preizkuse delovanja v pripravljalnem okolju, pragove vrednotenja, prehod v produkcijo in povrnitev sprememb.
  Ukazi so bili ponovljeni v začasnem projektu; niti zagon, gostovan v GitHubu, niti
  `azd pipeline config` nista bila izvedena.
- Dodana je bila [Lekcija 14: Pomnilnik in veščine](./lesson-14-memory-and-skills/README.md) (v predogledu), ki obravnava
  pomnilnik med pogovori, izolacijo uporabnikov, brisanje pomnilnika in različicami ponovno uporabnih veščin. Poteki dela SDK
  so bili preizkušeni v živo; `azd ai skill` operacije CLI ostajajo nepreverjene.

## 2. december 2026

### Dodano
- **Izbira vrste agenta** v lekciji 1: agenti Foundry prompt, glasovni agenti prompt in gostovani agenti;
  neposredni klici Responses API; deklarativni agenti in agenti po meri Microsoft 365 Copilot; ter
  ogrodje Microsoft Copilot kot izbira izvajalnega okolja in ne kot druga vrsta agenta.
- Kratke povezave v lekcijah 4–7 pojasnjujejo, zakaj agent Developer Onboarding uporablja gostovanega
  agenta, kako orodjarne povezujejo različne vrste agentov in kako se vgrajeni podagenti razlikujejo od omrežnih vrstnikov A2A.
- Primerjava za produkcijo, kontrolni seznam za upravljanje izvajalnega okolja in vaja za razvrščanje scenarijev
  v lekciji 5 ter aktualne izvorne povezave v vsaki lekciji.

### Spremenjeno
- Osvežitev je bila preverjena glede na dokumentacijo Microsofta z dne **2. decembra 2026**. Microsoftovo ogrodje
  Copilot v Foundry ostaja v **(predogledu)**, z izbiro samo ob ustvarjanju, brez podpore za
  lastni model in brez priporočila za produkcijsko uporabo.
- Razlikovanje med nadgradnjo v Copilot Studio v **(predogledu)**, ki ustvari novega agenta ogrodja iz
  standardnega agenta, in izbiro izvajalnega okolja v Foundry, ki je na voljo samo ob ustvarjanju.
- Popravljena so bila zastarela navodila: **Azure AI User → Foundry User**, brezplačno/neprekinjeno sledenje →
  izrecno konfigurirana telemetrija z morebitnimi stroški, selitev v teku → že
  preseljeni vzorec in trditve o Code Interpreter → dobavljeni vzorec za kodiranje, ki uporablja samo model.
- Zasebno omrežje je bilo ločeno od osnovne izbire/standardne shrambe: BYO virtualno omrežje
  podpira oboje. Razlika med gostovanim agentom in gostiteljem zmožnosti je ohranjena.
- Prejšnji izvlečki SDK za Toolbox so označeni kot zgodovinski ali ponazoritveni; dodane so povezave do aktualnih navodil za upravljanje
  brez sprememb vzorcev kode ali odvisnosti z določenimi različicami. Pojasnjeno je, da vodnik za selitev
  beleži podpise SDK iz julija in ne trenutnih različic odvisnosti.
- Nadomestno besedilo o prihodnjih možnostih gostovanja v korenski datoteki README je bilo zamenjano s pregledom vrst agentov,
  navodila za umik GitHub Models pa so bila spremenjena v pretekli čas.
- Popravljene so bile premaknjene povezave do virov ChatKit in A2A, dodana je bila povezava do dokumentacije Learn MCP namesto njegove
  programske končne točke, iz lekcije 4 pa je bil odstranjen neobstoječ vnos načrta implementacije.

### Zastarelo / Odstranjeno
- **Deklarativni poteki dela Foundry (v predogledu) so bili umaknjeni 1. decembra 2026.** Uporabite
  orkestracijo na podlagi kode z ogrodjem Microsoft Agent Framework v gostovanem agentu. To ne pomeni umika potekov dela
  Agent Framework. Glejte [navodila za selitev storitve](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` ostaja referenca za SDK iz julija 2026 in ne vodnik za spremembe storitve.

## 13. julij 2026

### Dodana je bila
- **higiena repozitorija za javno deljenje** — utrjeno `.gitignore` z namenskim razdelkom za
  Python / beležnice / skrivnosti / in operacijske sisteme (ter različice datotek env, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), pri čemer so vse datoteke `*.env.example`
  še vedno sledene. Dodani so bili ta `CHANGELOG.md`, `AGENTS.md` vodnik za sodelujoče/in veščina tečaja
  datoteke.

### Spremenjeno
- Repozitorij je bil pripravljen za javno deljenje: iz objavljene dokumentacije so bili odstranjeni osebni podatki in identifikatorji delujočih okolij
  (— imena računov, projektov, skupin virov in identitet —) notranje poročilo o analizi vrzeli pri
  posodobitvi/pa je bilo odstranjeno iz repozitorija; (njegov povzetek za udeležence je v tem
  dnevniku sprememb).

## [2026 Foundry modernisation]

Celovita osvežitev tehničnih vsebin, terminologije in učnega načrta, usklajena s platformo
**Microsoft Foundry 2026** . Podrobnosti o selitvi na ravni kode so na voljo `MIGRATION-GUIDE.md` .

### Dodana je bila
- **Lekcija 5 – Gostovani agenti za produkcijo** (`lesson-5-hosted-agents-production/`): gostovani agenti v primerjavi z
  gostitelji zmožnosti, lastna shramba Cosmos DB / Storage / AI Search, pomnilnik in ohranjanje niti pogovorov,
  poteki dela za odobritev Hosted MCP in kontrolni seznam za upravljanje.
- **Lekcija 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): enkratna definicija orodij in njihovo upravljanje
  na osrednjem mestu ter izvedljiv vzorec uporabe (`toolbox_agent.py`) orodjarne prek
  ene same končne točke MCP.
- **Lekcija 7 – Več agentov in A2A** (`lesson-7-multi-agent-a2a/`): izpostavljanje agenta prek odprtega protokola
  Agent-to-Agent (A2A) ter uporaba oddaljenega agenta kot vrstnika (`a2a_server.py`) in uporaba oddaljenega agenta kot vrstnika
  (`a2a_client.py`). Preverjeno od začetka do konca v delujočem okolju.
- **Agent za priporočanje opravil** (`lesson-2-agent-development/task-recommendation-agent.py`):
  izvede scenarij 2 lekcije 1 z uporabo oddaljenega strežnika MCP GitHub kot orodja.
- **Skripta za nastavitev vektorske shrambe** (`setup_vector_store.py`): ustvari in napolni vektorsko shrambo
  od katere je odvisen agent za iskanje zaposlenih (ki je bila prej omenjena, vendar je manjkala).
- **Preizkus CI in statična preverjanja** (`.github/workflows/smoke-test-hosted-agent.yml`): opravilo `static` zažene
  `py_compile` in markdown-link-check pri vsakem PR/push; opravilo `smoke` zažene dejanje AI Smoke Test
  na nameščenem gostovanem agentu (OIDC, `workflow_dispatch`).
- **Pogoji in navodila za nastavitev** dodana vsaki lekciji in korenskemu README-ju
  (Python 3.12+, `az login`, smernice glede modelov, stroški in čiščenje).
- **Nov ključni dokument**: `MIGRATION-GUIDE.md`.

### Spremenjeno
- **Preimenovanje znamke**: *Azure AI Foundry* → **Microsoft Foundry** v celotnem tečaju.
- **Migracija SDK-ja** na trenutno različico vmesnika Microsoft Agent Framework — primeri zdaj uporabljajo
  `agent-framework` `1.2.0` z `FoundryChatClient` in **API Responses**, namesto
  prejšnjih `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` vzorcev.
- **Zaklenjene odvisnosti**: `requirements.txt` zdaj zaklepa različice `agent-framework`, `agent-framework-foundry`
  in povezanih paketov, namesto da bi nameščal predizdaje brez določenih različic, zato so primeri ponovljivi.
- **Spremenljivke okolja** usklajene med `deploy.py`, `agent.yaml`, `main.py` in
  `.env.example` datotekami.
- Arhitekturni diagrami v README-ju in agent/katalog scenarijev sta bila preoblikovana, da ustrezata izdani kodi.

### Popravljeno
- Popravljena je bila nedelujoča povezava v korenskem README-ju do lekcije 4 (`lesson-4-agentdeployment`).
- Pripravljen je bil prej prazen README za lekcijo 3 (evalvacije in opazljivost).
- Zamenjan je bil zastareli `asyncio.get_event_loop().run_until_complete` vzorec v
  agentu za priporočanje učenja.

### Zastarelo / Odstranjeno
- Odstranjena je bila vsa uporaba opuščenih modelov **GPT-4o / GPT-4.1** . Primeri za klepet in evalvacijo zdaj uporabljajo modele
  **gpt-5.1**; primeri za programiranje pa uporabljajo **gpt-5-codex**.
- Dokumentirano je, da se **GitHub Models** opušča (30. julija 2026); tečaj uporablja vse modele
  prek Microsoft Foundry in ni odvisen od GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->