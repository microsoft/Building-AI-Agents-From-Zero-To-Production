# Dnevnik promjena

Sve značajne promjene u tečaju **Building AI Agents from Zero to Production** dokumentirane su ovdje&#46;

Format se temelji na projektu [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Ovaj je tečaj živi kurikulum, a ne softverski paket s verzijama, pa su unosi grupirani
prema datumu objave skupa promjena, a ne prema semantičkom broju verzije&#46;

## 10&#46; prosinca 2026&#46;

- Dodano [Lekcija 8&#58; Hostirani agenti na vlastitom AKS klasteru](./lesson-8-hosted-agents-on-aks/README.md)
  za **pretpreglednu** opciju korištenja vlastitog AKS&#45;a&#46; Objašnjava kada je odabrati, zajednički operativni
  model i identitete, ograničenja pretpregledne verzije (uključujući izostanak implementacije izvornog koda, stoga je potrebna
  slika spremnika), umrežavanje i dozvole te postupak implementacije, pozivanja i nadzora
  vodič&#46; Uključuje oglednog agenta temeljenog na spremniku s `azure.yaml` koji upotrebljava
  `agentHosting`i izvanmrežni `aks_preflight.py` alat koji provjerava AKS klaster u odnosu na
  dokumentirane preduvjete&#46; Uključeni su nova `aks-hosted-agents` vještina i izvanmrežni testovi&#46; Ogledni
  agent i njegova slika spremnika pokrenuti su u aktivnoj `gpt-5.1` implementaciji izvan AKS&#45;a&#46;
  Dodjela resursa klastera, implementacija na AKS i nadzor slijede Microsoft Learn i službeni
  uzorak te nisu pokrenuti od početka do kraja jer su za to potrebni pretplatnički račun s omogućenim pretpregledom i
  naplativi Kata čvorovi&#46;
- Dodana je [laboratorijska vježba sa spremljenim agentom upita i okruženjem Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Polaznici mogu usporediti verzioniranu definiciju upita, okruženje za pretpregled s radnim prostorom datoteka po razgovoru
  i postojeće hostirano okruženje izvođenja za Python&#46; Ogled okruženja omogućuje čitanje datoteka/i pisanje
  bez omogućavanja naredbi ljuske, dohvaćanja s weba ili podagenata&#46;
- Pokrenuti ogledni primjeri ažurirani su na kompatibilne, fiksirane komponente SDK&#45;a&#46; Ispravljeni su registracija DevUI&#45;ja,
  indeksiranje vektorske pohrane, ulazni podaci za evaluaciju, hostirana implementacija, ponovna reprodukcija razgovora u ChatKitu,
  otkrivanje Toolboxa s provjerom autentičnosti i obrada zahtjeva/i odgovora za A2A&#46;
- Proširen je [CI tečaja](./README.md#validate-the-samples) s provjere bajtkoda i poveznica u izmijenjenim dokumentima
  na testove ugovora tijekom izvođenja, provjere sučelja, izradu spremnika koji pokreću hostirane agente iz Lekcije 4
  i AKS agente iz Lekcije 8, provjere definicija azd&#45;a i sve održavane Markdown datoteke&#46;
  Za zahtjeve za povlačenje i tjedna pokretanja nisu potrebni Azure vjerodajnice&#46; Zasebni ručni test može
  ciljati postojeću hostiranu implementaciju, zadani agent upita ili upravljanu implementaciju okruženja&#46; Radni tijekovi GitHub Actionsa
  provjeravaju se alatom actionlint, uključujući predloške implementacije i evaluacije iz Lekcije 13&#46;
  Prvo pokretanje na GitHub&#45;hosted okruženju otkrilo je dva nedostatka koja lokalna pokretanja nisu mogla otkriti&#58; lychee 0&#46;24 ponovno je zapakirao
  svoju arhivu, pa je alat za provjeru poveznica prešao na `lychee-action` 2&#46;9&#46;0, a provjere spremnika
  sada ponovno pokušavaju nakon svake pogreške povezivanja jer Docker na Linuxu prekida vezu s objavljenim priključkom
  dok se poslužitelj unutar spremnika ne počne osluškivati&#46;
- Dependabot je proširen izvan GitHub Actionsa na sedam skupova fiksiranih zahtjeva za Python, sučelje ChatKita
  i osnovne slike spremnika&#46; Ažuriranja se grupiraju u tjedne zahtjeve za povlačenje nakon
  sedmodnevnog razdoblja čekanja kako bi ih tijek rada za provjeru tečaja testirao prije spajanja&#46;
- Provjereni lanac alata ažuriran je na **azd 1.40.2** i proširenje za agente Foundryja **1&#46;3&#46;1**
  (ranije&#46; Zahtjevi za povlačenje testiraju te fiksirane verzije&#46; Tjedno se pokretanje testira i s `1.0.0-beta.22`)najnovijim azd&#45;om i
  proširenjem `azd ext install microsoft.foundry`, koje lekcije upotrebljavaju za instalaciju, pa se novo izdanje uzvodno prikazuje ondje prije nego što stigne do polaznika&#46; Paket
  ne uključuje proširenje Beta evaluations
  `microsoft.foundry` , koje upotrebljava
  (`azure.ai.evaluations`Lekcija 9 `azd ai eval`) ni proširenje Beta dataset
  (`azure.ai.dataset`, koje upotrebljava `azd ai dataset`)Lekcija 13; lekcije kojima su potrebna ta proširenja izričito ih instaliraju&#46;
  Pokretanje čiste instalacije pokazalo je da naredbe skupa podataka u postupku čišćenja za Lekciju 9 nisu prolazile
  provjeru dokumentacije dok to proširenje nije bilo fiksirano&#46;
- Dodani su izvanmrežni testovi ugovora repozitorija (`tests/test_repository_contracts.py`)&#46; Pokretanje CI&#45;ja
  s namjerno neispravnim manifestom pokazalo je da `azd ai agent doctor --local-only` ne
  provjerava postoji li ulazna točka za implementaciju koda, pa testovi provjeravaju mapu projekta,
  ulaznu točku, Dockerfile i dokumentirane varijable svake definicije azd&#45;a&#46; Padaju i ako skup testova nije
  povezan s CI&#45;jem te pretražuju izvorni kod u potrazi za zastarjelim modelima, naslijeđenim klijentima i aktivnim identifikatorima ili tajnama&#46;
  Potvrđeno je da svako pravilo pada kad se umetne povreda, a da pritom ne ispisuje pronađenu vrijednost&#46;
- Dodana je provjera dokumentacije, `.github/scripts/check_azd_docs.py`, koja razrješava `azd` naredbe u
  primjerima Markdowna i blokovima GitHub Actionsa `run:` u odnosu na instalirani CLI&#45;jev `--help`, i pada
  ako naiđe na nepoznatu podnaredbu ili zastavicu&#46; U CI&#45;ju se pokreće s verzijama proširenja fiksiranima u
  `.github/azd-extensions.txt`, a tjedno i s najnovijim izdanjem, pa se preimenovana zastavica otkrije
  prije nego što je polaznik upotrijebi&#46; Završno lokalno pokretanje, u čistoj konfiguraciji azd&#45;a koja sadrži samo
  fiksirana proširenja, provjerilo je 337 naredbi (s 64 različita) i bez zastarjelih naredbi&#46; Ranija provjera
  dokumenta sa šest namjerno umetnutih pogrešaka prijavila je svih šest&#46;
- Dokumentiran je životni ciklus modela i dodana je tjedna zaštitna provjera&#46; Microsoft Learn navodi da se model `gpt-5-codex` povlači
  17&#46; ožujka 2027&#46;, a da se `gpt-5.1` povlači 13&#46; srpnja 2027&#46;, stoga korijenski README i `AGENTS.md` sada to navode i
  objašnjavaju kako prijeći na noviji model&#46; `.github/scripts/check_model_lifecycle.py` čita raspored povlačenja na Learnu, pronalazi svaki model naveden u izvornim datotekama i izdaje upozorenje 180 dana prije povlačenja te
  pada 60 dana prije njega&#46; Pokreće se prema tjednom rasporedu, a ne pri zahtjevima za povlačenje&#46; Sami modeli tečaja
  nisu promijenjeni i odluku o njima i dalje treba donijeti prije tih datuma&#46;
  Lekcije 1–7 testirane su u aktivnom projektu Microsoft Foundry
- i ispravljeno je ono što je testiranje otkrilo&#46; (`gpt-5.1`) Klijent iz Lekcije 7 sada čita A2A Agent Card prije nego što pozove poslužitelj, a poslužitelj više ne
  ponavlja završni odgovor&#46; Prvi aktivni probni rad hostiranog agenta iz Lekcije 4 odgovorio je na zahtjev koji
  nije bio vezan uz temu, pa su njegove upute o opsegu strože, a cijeli skup probnih testova sada prolazi&#46; Jedan
  ogledni primjer iz Lekcije 2, za koji je potreban osobni GitHub token, nije pokrenut, a koraci za pohranu vlastite
  i host kapaciteta iz Lekcije 5 nisu testirani uživo&#46;
  Dodana je
- Lekcija 9&#58; Agent Optimizer [pretpregledna](./lesson-9-agent-optimizer/README.md) (verzija, s petljom optimizacije i pregleda kandidata vođenom evaluacijom&#46;)Pobjednik iz aktivnog testiranja poboljšao je izmjereni rezultat, ali se previše prilagodio malom skupu podataka, pa lekcija zahtijeva evaluaciju na izdvojenim podacima prije upotrebe&#46;
  Dodana je
  Lekcija 10&#58; Routines
- pretpregledna [verzija, s planiranim pokretanjima agenata i pokretanjima potaknutima događajima, poviješću izvođenja, upravljanjem životnim ciklusom i čišćenjem&#46; Jednokratne i petominutne](./lesson-10-routines/README.md) (cron rutine testirane su uživo; putovi pokrenuti događajima i dalje su dokumentirani, ali nisu provjereni&#46;)Dodana je
  Lekcija 11&#58; Voice Agents
  , koja obuhvaća upravljani put glasovnih agenata u općoj dostupnosti i ograničenja pretpregleda u vezi sa značajkama u stvarnom vremenu, telefonijom i povezanim mogućnostima&#46; Klijenti za upisani tekst i WAV testirani su uživo; čista
- i unos putem mikrofona i dalje nisu provjereni&#46; [Dodana je](./lesson-11-voice-agents/README.md)Lekcija 12&#58; Production Monitoring
  , koja obuhvaća tragove Application Insightsa, KQL i kontinuiranu evaluaciju&#46; Završni filtrirani upiti za izvođenja, količinu i
  pogreške ponovno su pokrenuti uživo i jednom broje raspone agenata na strani poslužitelja&#46; `azd deploy` Dodana je
- Lekcija 13&#58; CI [CD za agente](./lesson-12-production-monitoring/README.md), s predlošcima za GitHub Actions
  za izvanmrežne provjere zahtjeva za povlačenje, probne testove u pripremnom okruženju, evaluacijske pragove, promicanje i vraćanje na prethodnu verziju&#46;
  Naredbe su ponovno pokrenute u privremenom projektu; pokretanje na GitHub&#45;hosted okruženju ni
- nije pokrenuto&#46; [Dodana je/Lekcija 14&#58; Memory and Skills](./lesson-13-agent-cicd/README.md)pretpregledna
  verzija koja obuhvaća memoriju između razgovora, izolaciju korisnika, brisanje memorije i verzionirane vještine za ponovnu upotrebu&#46; Radni tijekovi SDK&#45;a
  testirani su uživo; operacije CLI&#45;ja
  `azd pipeline config` i dalje nisu provjerene&#46;
- 2&#46; prosinca 2026&#46; [Dodano](./lesson-14-memory-and-skills/README.md) (Odabir vrste agenta)u Lekciji 1&#58; agenti upita Foundryja, glasovni agenti upita i hostirani agenti;
  izravni pozivi Responses API&#45;ja; deklarativni agenti i agenti prilagođenog mehanizma Microsoft 365 Copilota; te
  okruženje Microsoft Copilot kao izbor okruženja izvođenja, a ne kao dodatna vrsta agenta&#46; `azd ai skill` Kratke poveznice u Lekcijama 4–7 objašnjavaju zašto Developer Onboarding Agent upotrebljava hostiranog

## agenta, kako alatni skupovi obuhvaćaju različite vrste agenata te kako se ugrađeni podagenti razlikuju od umreženih A2A sudionika&#46;

### Usporedba za produkciju, stavka kontrolnog popisa za upravljanje okruženjem izvođenja i vježba razvrstavanja scenarija
- **u Lekciji 5 te aktualne izvorne poveznice u svakoj lekciji&#46;** Promijenjeno
  Osvježavanje je provjereno u odnosu na Microsoftovu dokumentaciju od
  2&#46; prosinca 2026&#46;
- Microsoftovo
  okruženje Copilot u Foundryju i dalje je u
- pretpregledu
  s odabirom samo pri stvaranju, bez

### podrške za vlastiti model i bez preporuke za produkciju&#46;
- Razlikovano je nadograđivanje u Copilot Studiju **u pretpregledu**. koje stvara novog agenta okruženja iz
  standardnog agenta, odabira okruženja izvođenja samo pri stvaranju u Foundryju&#46; **(Ispravljene su zastarjele upute&#58;)**, Azure AI User → Foundry User
  besplatno
- praćenje uvijek uključeno → **(izričito konfigurirana telemetrija uz moguće troškove, migracija u tijeku → već)**, migrirani ogledni primjer i tvrdnje o Code Interpreteru → isporučeni ogledni primjer kodiranja koji upotrebljava samo model&#46;
  Privatno umrežavanje odvojeno je od osnovnog izbora
- standardne pohrane&#58; vlastito virtualno umrežavanje **podržava oboje&#46; Razlika između Hosted Agenta i Capability Hosta je sačuvana&#46;**, Raniji isječci SDK&#45;a za Toolbox označeni su kao povijesni ili ilustrativni te su dodane poveznice na aktualne smjernice za upravljanje/bez izmjene oglednih primjera koda ili fiksiranih ovisnosti&#46; Pojašnjeno je da vodič za migraciju
  bilježi potpise SDK&#45;a iz srpnja, a ne trenutačne verzije ovisnosti&#46;
  Zamijenjena je oznaka mjesta za buduće mogućnosti hostiranja u korijenskom README&#45;u pregledom vrsta agenata, a
- upute o povlačenju GitHub Modelsa prebačene su u prošlo vrijeme&#46;/Popravljene su premještene poveznice na resurse ChatKita i A2A, dodana je poveznica na dokumentaciju za Learn MCP umjesto na njegovu
  programsku krajnju točku, a iz Lekcije 4 uklonjena je nepostojeća stavka plana implementacije&#46;
- Zastarjelo
  Uklonjeno
  Deklarativni tijekovi rada Foundryja
- u pretpregledu
  povučeni su 1&#46; prosinca 2026&#46;
- Upotrijebite orkestraciju temeljenu na kodu
  s Microsoft Agent Frameworkom u hostiranom agentu&#46; Time se ne povlače tijekovi rada Agent

### Framework&#46; Pogledajte / smjernice za migraciju usluge
- **i dalje je referenca za SDK iz srpnja 2026&#46;, a ne vodič za promjene usluge&#46; (13&#46; srpnja 2026&#46;) Dodano.** Higijena repozitorija za javno dijeljenje
  — ojačana je zaštita
  uz namjensku sekciju za [Python](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` bilježnice

## tajne

### OS
- **varijante datoteka okruženja,** , uz zadržavanje svake `.gitignore` u praćenju&#46; Dodani su ovaj
  , / vodič za agente / suradnike / i datoteke vještina tečaja&#46; (Promijenjeno `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)Repozitorij je pripremljen za javno dijeljenje&#58; uklonjeni su osobni identifikatori i identifikatori aktivnog okruženja `*.env.example`
  &#40;nazivi računa, projekta, grupa resursa i identiteta&#41; `CHANGELOG.md`iz objavljene dokumentacije, a interno `AGENTS.md` modernizacijsko/izvješće analize nedostataka premješteno je izvan repozitorija
  ; sažetak namijenjen polaznicima nalazi se u ovom

### dnevniku promjena
- Cjelovito tehničko, terminološko i kurikularno osvježavanje kojim je tečaj usklađen s platformom
  (Microsoft Foundry 2026) &#46; Pogledajte
  za pojedinosti o migraciji na razini koda&#46;/Dodano (Lekcija 5 – Hostirani agenti za produkciju
  &#58; Hosted Agents u odnosu na).

## [2026 Foundry modernisation]

Capability Hosts, vlastiti Cosmos DB
**Storage** AI Search, memorija i trajnost niti razgovora, `MIGRATION-GUIDE.md` radni tijekovi odobravanja za hostirani MCP i kontrolni popis upravljanja&#46;

### Lekcija 6 – Microsoft Toolbox
- **&#58; definirajte alate jednom i upravljajte njima** (`lesson-5-hosted-agents-production/`)centralno, uz pokrenuti ogledni primjer korištenja
  koji pristupa alatnom skupu putem / jedne MCP krajnje točke&#46; / Lekcija 7 – Više agenata i A2A
  &#58; izložite agenta putem otvorenog
- **Agent&#45;to&#45;Agent** (`lesson-6-toolbox/`)protokola
  A2A (`toolbox_agent.py`) i koristite udaljenog agenta kao ravnopravnog sudionika
  &#46; Potvrđeno aktivnim testiranjem od početka do kraja&#46;
- **Agent za preporuku zadataka** (`lesson-7-multi-agent-a2a/`)implementira scenarij 2 iz Lekcije 1 koristeći udaljeni MCP poslužitelj GitHuba kao alat&#46;
  Skripta za postavljanje vektorske pohrane (&#58; stvara i popunjava vektorsku pohranu) o kojoj ovisi agent za pretraživanje zaposlenika (`a2a_server.py`) koja je prije bila navedena, ali je nedostajala&#46;
  (`a2a_client.py`)prethodno navedena, ali nedostajuća
- **Agent za preporuku zadataka** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementira scenarij 2 iz Lekcije 1 koristeći udaljeni MCP poslužitelj GitHuba kao alat&#46;
- **Skripta za postavljanje vektorske pohrane** (`setup_vector_store.py`)&#58; stvara i popunjava vektorsku pohranu
  o kojoj ovisi agent za pretraživanje zaposlenika (koja je prije bila navedena, ali je nedostajala&#46;).
- **CI smoke test + statička provjera** (`.github/workflows/smoke-test-hosted-agent.yml`): jedan `static` posao pokreće
  `py_compile` i markdown-link-check pri svakom PR-u/pushu; drugi `smoke` posao pokreće AI Smoke Test
  akciju nad implementiranim hostanim agentom (OIDC, `workflow_dispatch`).
- **Preduvjeti i upute za postavljanje** dodani su u svaku lekciju i u korijenski README
  (Python 3.12+, `az login`, smjernice za modele, troškovi i čišćenje).
- **Novi glavni dokument**: `MIGRATION-GUIDE.md`.

### Promijenjeno
- **Promjena naziva**: *Azure AI Foundry* → **Microsoft Foundry** u cijelom tečaju.
- **Migracija SDK-a** na aktualno sučelje Microsoft Agent Frameworka — uzorci sada upotrebljavaju
  `agent-framework` `1.2.0` uz `FoundryChatClient` i **Responses API**, zamjenjujući
  ranije `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` obrasce.
- **Zaključane ovisnosti**: `requirements.txt` sada zaključava `agent-framework`, `agent-framework-foundry`
  i povezane pakete umjesto instaliranja verzija prije izdanja bez zaključanih verzija, čime se uzorci mogu reproducirati.
- **Varijable okruženja** usklađene su u `deploy.py`, `agent.yaml`, `main.py` i
  `.env.example` datotekama.
- README dijagrami arhitekture i/katalog scenarija agenata prepravljeni su kako bi odgovarali isporučenom kodu.

### Ispravljeno
- Ispravljena je neispravna poveznica u korijenskom README-u na Lekciju 4 (`lesson-4-agentdeployment`).
- Napisana je prethodno prazna datoteka README za Lekciju 3 (evaluacije + observabilnost).
- Zamijenjen je zastarjeli obrazac `asyncio.get_event_loop().run_until_complete` u agentu za preporuke učenja
  .

### Zastarjelo / Uklonjeno
- Uklonjena je sva uporaba povučenih modela **GPT-4o / GPT-4.1** . Uzorci za chat i evaluaciju sada upotrebljavaju
  **gpt-5.1**; ; uzorci za kodiranje upotrebljavaju **gpt-5-codex**.
- Dokumentirano je da **GitHub Models** prestaje s radom (30. srpnja 2026.); tečaj omogućuje korištenje svih modela
  putem Microsoft Foundryja i ne ovisi o usluzi GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->