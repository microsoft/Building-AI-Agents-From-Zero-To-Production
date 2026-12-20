# Dnevnik promjena

Sve značajne promjene u **Izradi AI agenata od nule do produkcije** dokumentirane su ovdje.

Format se temelji na [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Ovaj je tečaj kurikulum koji se kontinuirano razvija, a ne softverski paket s verzijama, pa su unosi grupirani
prema datumu objave skupa promjena, a ne prema semantičkom broju verzije.

## 11. prosinca 2026.

- Osvježena je javna osnovna slika razvojnog spremnika na
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, uz zadržavanje
  okruženja Python 3.12 i izričitog navođenja glavne verzije slike.
- Dodana je pokrivenost CI-jem koja izrađuje cijeli razvojni spremnik, pokreće njegovu naredbu za postavljanje,
  provjerava ovisnosti i pokreće korijenski skup testova kao korisnik koji nije `vscode` root.
  Offline ugovorni test sprječava tiho mijenjanje verzije Pythona prilikom ažuriranja slike
  bez ažuriranja matrice CI-ja tečaja.

## 10. prosinca 2026.

- Dodana je lekcija [Lekcija 8: Agenti u vlastitom AKS klasteru](./lesson-8-hosted-agents-on-aks/README.md)
  za **pretpreglednu** mogućnost korištenja vlastitog AKS-a. Obrađuje kada je odabrati, zajednički operativni
  model i identitete, ograničenja pretpregleda (uključujući izostanak implementacije izvornog koda, zbog čega je potrebna
  slika spremnika), umrežavanje i dozvole te vodič za implementaciju, pozivanje i nadzor
  agenta. Uključuje ogledni agent utemeljen na spremniku s `azure.yaml` koji upotrebljava
  `agentHosting`, kao i offline `aks_preflight.py` alat koji provjerava AKS klaster u odnosu na
  dokumentirane preduvjete. Uključeni su nova `aks-hosted-agents` vještina i offline testovi. Ogledni
  agent i njegova slika spremnika testirani su u aktivnoj `gpt-5.1` implementaciji izvan AKS-a.
  Dodjela resursa klasteru, implementacija na AKS i nadzor prate Microsoft Learn i službeni
  uzorak te nisu testirani od početka do kraja jer zahtijevaju pretplatu s omogućenim pretpregledom i
  naplative Kata čvorove.
- Dodana je [vježba s agentom spremljenog upita i okruženjem Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Polaznici mogu usporediti verzioniranu definiciju upita, pretpregledno okruženje s radnim
  prostorom za datoteke po razgovoru i postojeće hostirano okruženje za Python. Ogledni primjer okruženja omogućuje čitanje datoteka/i pisanje
  bez omogućavanja naredbi ljuske, dohvaćanja s weba ili podagenata.
- Izvedivi uzorci ažurirani su na kompatibilne, fiksno određene komponente SDK-a. Ispravljeni su registracija DevUI-ja,
  indeksiranje vektorske pohrane, ulazi za evaluaciju, hostirana implementacija, ponovna reprodukcija razgovora u ChatKitu,
  provjera autentičnosti pri otkrivanju Toolboxa i obrada zahtjeva/i odgovora A2A.
- Proširena je [CI provjera tečaja](./README.md#validate-the-samples) s provjera bajt-kompilacije i poveznica u promijenjenim dokumentima na testove ugovora tijekom izvođenja, provjere sučelja, izradu spremnika koji pokreću hostirane agente iz lekcija 4 i 8 za
  i AKS, provjere definicija azd te sve održavane Markdown datoteke.
  Agenti AKS-a.
  Za zahtjeve za povlačenje i tjedna pokretanja nisu potrebne vjerodajnice za Azure. Zaseban ručni brzi test može
  ciljati postojeću implementaciju hostiranog agenta, agenta sa zadanim upitom ili agenta u upravljanom okruženju. Radni tijekovi GitHub Actions
  provjeravaju se s actionlintom, uključujući predloške implementacije i evaluacije za lekciju 13.
  Prvo pokretanje na GitHubu otkrilo je dva nedostatka koje lokalna pokretanja nisu otkrila: lychee 0.24 ponovno je zapakirao
  svoju arhivu pa je alat za provjeru poveznica ažuriran na `lychee-action` 2.9.0, a provjere spremnika
  sada ponovno pokušavaju uspostaviti vezu pri svakoj pogrešci povezivanja jer Docker na Linuxu prekida vezu s objavljenim priključkom
  sve dok poslužitelj unutar spremnika ne počne slušati.
- Dependabot je proširen izvan GitHub Actionsa na sedam skupova fiksno određenih zahtjeva za Python, sučelje ChatKit
  i osnovne slike spremnika. Ažuriranja se grupiraju u tjedne zahtjeve za povlačenje, nakon
  razdoblja čekanja od sedam dana, tako da ih tijek rada za provjeru tečaja testira prije spajanja.
- Provjereni skup alata ažuriran je na **azd 1.40.2** i proširenje Foundry agents **1.3.1**
  (koje je prethodno bilo `1.0.0-beta.22`). Zahtjevi za povlačenje testiraju te fiksno određene verzije. Tjedno pokretanje testira i
  najnovije verzije azd-a i `azd ext install microsoft.foundry`, odnosno način instalacije koji lekcije
  poučavaju, pa se novo izdanje uzvodnog projekta uočava prije nego što stigne do polaznika. Paket
  `microsoft.foundry` ne uključuje proširenje Beta evaluations
  (`azure.ai.evaluations`, koje upotrebljava `azd ai eval`) ni proširenje Beta dataset
  (`azure.ai.dataset`, koje upotrebljava `azd ai dataset`); lekcije kojima su potrebna izričito ih instaliraju.
  Pokretanje nakon čiste instalacije pokazalo je da naredbe za čišćenje podataka u lekciji 9 nisu prošle
  provjeru dokumentacije sve dok to proširenje nije bilo fiksno određeno.
- Dodani su offline ugovorni testovi repozitorija (`tests/test_repository_contracts.py`). Pokretanje CI
  provjere nad namjerno neispravnim manifestom pokazalo je da `azd ai agent doctor --local-only` ne
  provjerava postoji li ulazna točka za implementaciju koda, pa testovi provjeravaju mapu projekta,
  ulaznu točku, Dockerfile i dokumentirane varijable za svaku definiciju azd-a. Također padaju ako skup testova nije
  uključen u CI te pretražuju izvorne datoteke za zastarjele modele, klijente i aktivne identifikatore ili tajne.
  Potvrđeno je da svako pravilo pada na unaprijed umetnutom kršenju, a da pritom ne ispisuje pronađenu vrijednost.
- Dodana je provjera dokumentacije `.github/scripts/check_azd_docs.py`, koja razrješava `azd` naredbe u
  primjerima Markdowna i blokovima GitHub Actionsa `run:` u odnosu na instalirani CLI-jev `--help`, a pada
  kad naiđe na nepoznatu podnaredbu ili zastavicu. U CI-ju se pokreće s verzijama proširenja fiksno određenima u
  `.github/azd-extensions.txt`, a tjedno s najnovijim izdanjem, pa se preimenovana zastavica otkriva
  prije nego što je polaznik upotrijebi. Završno lokalno pokretanje u čistoj konfiguraciji azd-a koja sadrži samo
  fiksno određena proširenja provjerilo je 337 naredbi (sa 64 različita) i bez zastarjelih naredbi. Ranija provjera
  dokumenta sa šest unaprijed umetnutih pogrešaka prijavila je svih šest.
- Dokumentiran je životni ciklus modela i dodana je tjedna zaštitna provjera. Microsoft Learn navodi da se `gpt-5-codex` povlači
  17. ožujka 2027., a `gpt-5.1` 13. srpnja 2027., pa to sada piše u korijenskom README-u i `AGENTS.md` koji također
  objašnjava kako prijeći na noviji model. `.github/scripts/check_model_lifecycle.py` čita Learnov
  raspored povlačenja, pronalazi svaki model naveden u izvornim datotekama i upozorava 180 dana prije povlačenja te
  pada 60 dana prije. Pokreće se prema tjednom rasporedu, a ne pri zahtjevima za povlačenje. Sami modeli
  u tečaju nisu promijenjeni i o njima je i dalje potrebno odlučiti prije navedenih datuma.
- Lekcije 1–7 testirane su na aktivnom projektu Microsoft Foundry (`gpt-5.1`) i ispravljeno je sve što je testiranje otkrilo.
  Klijent iz lekcije 7 sada čita karticu agenta A2A prije pozivanja poslužitelja, a poslužitelj više ne
  ponavlja završni odgovor. Prvo brzo testiranje aktivnog hostiranog agenta iz lekcije 4 odgovorilo je na zahtjev
  koji nije bio u temi, pa su upute o opsegu postrožene i cijeli skup brzih testova sada prolazi. Jedan
  uzorak iz lekcije 2 koji zahtijeva osobni token za GitHub nije pokrenut, a koraci lekcije 5 za vlastitu
  pohranu i host mogućnosti nisu testirani uživo.
- Dodana je [Lekcija 9: Optimizator agenata](./lesson-9-agent-optimizer/README.md) (u pretpregledu), s
  optimizacijskim ciklusom vođenim evaluacijom i pregledom kandidata. Pobjednik testiran uživo poboljšao je izmjereni
  rezultat, ali se previše prilagodio malom skupu podataka, pa lekcija zahtijeva evaluaciju na izdvojenom skupu prije uporabe.
- Dodana je [Lekcija 10: Rutine](./lesson-10-routines/README.md) (u pretpregledu), s planiranim i
  događajno pokrenutim izvođenjima agenata, poviješću izvođenja, upravljanjem životnim ciklusom i čišćenjem. Jednokratne i petominutne
  cron rutine testirane su uživo; događajno pokrenuti putovi dokumentirani su, ali nisu provjereni.
- Dodana je [Lekcija 11: Glasovni agenti](./lesson-11-voice-agents/README.md), koja obrađuje GA put upravljanih glasovnih agenata
  te ograničenja pretpregleda za značajke u stvarnom vremenu, telefoniju i povezane funkcije. Klijenti s unesenim tekstom i WAV-om
  testirani su uživo; čista `azd deploy` instalacija i unos zvuka putem mikrofona nisu provjereni.
- Dodana je [Lekcija 12: Nadzor produkcije](./lesson-12-production-monitoring/README.md), koja obrađuje
  tragove u Application Insightsu, KQL i kontinuiranu evaluaciju. Završni filtrirani upiti za izvođenja, količinu i
  pogreške ponovno su pokrenuti uživo i jednom broje odsječke agenta na strani poslužitelja.
- Dodana je [Lekcija 13: CI/CD za agente](./lesson-13-agent-cicd/README.md), s predlošcima za GitHub Actions
  za offline provjere zahtjeva za povlačenje, brze testove u pripremnom okruženju, evaluacijska vrata, promociju i vraćanje na prethodnu verziju.
  Naredbe su ponovno pokrenute na privremenom projektu; nije pokrenuto ni izvođenje na GitHubu ni
  `azd pipeline config` .
- Dodana je [Lekcija 14: Memorija i vještine](./lesson-14-memory-and-skills/README.md) (u pretpregledu), koja obrađuje
  memoriju među razgovorima, izolaciju korisnika, brisanje memorije i verzionirane vještine za ponovnu uporabu. Tijekovi rada SDK-a
  testirani su uživo; operacije `azd ai skill` CLI-ja nisu provjerene.

## 2. prosinca 2026.

### Dodana je
- **Odabir vrste agenta** u lekciji 1: Foundry agent s upitom, glasovni agent s upitom i hostirani agenti;
  izravni pozivi Responses API-ja; deklarativni agenti i agenti prilagođenog mehanizma za Microsoft 365 Copilot; i
  okruženje Microsoft Copilot kao izbor okruženja za izvođenje, a ne kao dodatna vrsta agenta.
- Kratka objašnjenja u lekcijama 4–7 zašto Developer Onboarding Agent upotrebljava hostiranog
  agenta, kako alatni okviri obuhvaćaju različite vrste agenata i po čemu se ugrađeni podagenti razlikuju od umreženih A2A vršnjaka.
- Usporedba produkcijskih mogućnosti, stavka kontrolnog popisa za upravljanje okruženjem za izvođenje i vježba klasifikacije scenarija
  u lekciji 5, uz aktualne izvorne poveznice u svakoj lekciji.

### Promijenjeno
- Provjera osvježenja prema Microsoftovoj dokumentaciji od **2. prosinca 2026.**. Microsoftovo okruženje
  Copilot u Foundryju i dalje je u **(pretpregledu)**, uz odabir samo pri stvaranju, bez podrške za
  vlastite modele i bez preporuke za produkciju.
- Razlikovan je postupak nadogradnje u Copilot Studiju **(u pretpregledu)**, koji stvara novog agenta okruženja iz
  standardnog agenta, od odabira okruženja za izvođenje u Foundryju koji je dostupan samo pri stvaranju.
- Ispravljene su zastarjele smjernice: **Azure AI User → Foundry User**, besplatno/uvijek uključeno praćenje →
  izričito konfigurirana telemetrija uz moguće troškove, migracija u tijeku → već
  migrirani uzorak, a tvrdnje o Code Interpreteru → isporučeni ogledni primjer kodiranja koji koristi samo model.
- Odvojeno je privatno umrežavanje od osnovnog izbora/standardne pohrane: vlastito virtualno umrežavanje
  podržava oboje. Sačuvana je razlika između hostiranog agenta i hosta mogućnosti.
- Raniji isječci SDK-a za Toolbox označeni su kao povijesni ili ilustrativni, a dodana je poveznica na aktualne smjernice za upravljanje
  bez izmjene oglednih primjera koda ili fiksno određenih ovisnosti. Pojasnjeno je da vodič za migraciju
  bilježi potpise SDK-a iz srpnja, a ne trenutačne verzije ovisnosti.
- Mjestu predviđenom za buduće mogućnosti hostiranja u korijenskom README-u zamijenjen je pregledom vrsta agenata, a
  smjernice za povlačenje GitHub Modelsa prebačene su u prošlo vrijeme.
- Popravljene su premještene poveznice na resurse ChatKita i A2A, poveznica na dokumentaciju Learn MCP zamijenila je poveznicu na njegovu
  programsku krajnju točku, a iz lekcije 4 uklonjena je nepostojeća stavka plana implementacije.

### Zastarjelo / Uklonjeno
- **Deklarativni tijekovi rada u Foundryju (u pretpregledu) povučeni su 1. prosinca 2026..** Upotrijebite orkestraciju
  temeljenu na kodu s Microsoft Agent Frameworkom u hostiranom agentu. Time se ne povlače tijekovi rada
  Agent Frameworka. Pogledajte [smjernice za migraciju usluge](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` i dalje je referenca SDK-a iz srpnja 2026., a ne vodič za promjene usluge.

## 13. srpnja 2026.

### Dodana je
- **higijena repozitorija za javno dijeljenje** — ojačan je `.gitignore` s namjenskim odjeljkom za
  Python / bilježnice / tajne / i operacijske sustave (inačicama datoteke env, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)uz zadržavanje praćenja svih `*.env.example`
  datoteka. Dodan je ovaj `CHANGELOG.md`dokument, `AGENTS.md` vodič za suradnike/i vještina za agente tečaja
  .

### Promijenjeno
- Repozitorij je pripremljen za javno dijeljenje: iz objavljene dokumentacije uklonjeni su osobni identifikatori i identifikatori aktivnog okruženja
  (kao što su nazivi računa, projekata, grupa resursa i identiteta) te je interno izvješće o
  modernizaciji/i analizi nedostataka premješteno izvan repozitorija (; sažetak za polaznike dostupan je u ovom
  dnevniku promjena).

## [2026 Foundry modernisation]

Potpuna tehnička, terminološka i kurikularna obnova koja usklađuje tečaj s platformom
**Microsoft Foundry 2026** . Pogledajte `MIGRATION-GUIDE.md` pojedinosti o migraciji na razini koda.

### Dodana je
- **Lekcija 5 – Hostirani agenti za produkciju** (`lesson-5-hosted-agents-production/`): hostirani agenti i hostovi mogućnosti
  vlastita pohrana Cosmos DB-a / Storage / AI Search, memorija i trajno pohranjivanje niti razgovora,
  tijekovi rada za odobravanje hostiranog MCP-a i kontrolni popis za upravljanje.
- **Lekcija 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definirajte alate jednom i upravljajte njima
  centralno, uz izvedivi primjer korištenja (`toolbox_agent.py`) koji pristupa alatnom okviru putem
  jedne MCP krajnje točke.
- **Lekcija 7 – Više agenata i A2A** (`lesson-7-multi-agent-a2a/`): izložite agenta putem otvorenog protokola
  Agent-to-Agent (A2A) i upotrijebite udaljenog agenta kao vršnjaka (`a2a_server.py`) putem protokola
  (`a2a_client.py`). Provjereno uživo od početka do kraja.
- **Agent za preporuku zadataka** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementira Scenarij 2 iz Lekcije 1 koristeći udaljeni GitHub MCP poslužitelj kao alat.
- **Skripta za postavljanje spremišta vektora** (`setup_vector_store.py`): stvara i popunjava spremište vektora
  o kojem ovisi agent za pretraživanje zaposlenika (na koji se prethodno upućivalo, ali je nedostajao).
- **CI provjera i statička kontrola** (`.github/workflows/smoke-test-hosted-agent.yml`): zadatak `static` pokreće se
  `py_compile` i provjeru markdown poveznica pri svakom PR-u/pushu; zadatak `smoke` pokreće akciju AI Smoke Test
  nad implementiranim hostanim agentom (OIDC, `workflow_dispatch`).
- **Preduvjeti i upute za postavljanje** dodani su u svaku lekciju i u korijenski README
  (Python 3.12+, `az login`, preporuke za modele, troškovi i čišćenje).
- **Novi glavni dokument**: `MIGRATION-GUIDE.md`.

### Promijenjeno
- **Promjena naziva**: *Azure AI Foundry* → **Microsoft Foundry** u cijelom tečaju.
- **Migracija SDK-a** na aktualno sučelje Microsoft Agent Frameworka — primjeri sada koriste
  `agent-framework` `1.2.0` s `FoundryChatClient` i **API za Responses**, zamjenjujući
  ranije `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` obrasce.
- **Zaključane ovisnosti**: `requirements.txt` sada zaključava verzije `agent-framework`, `agent-framework-foundry`
  i povezanih paketa umjesto instaliranja predizdanja bez zaključanih verzija, čime se primjeri mogu reproducirati.
- **Varijable okruženja** usklađene su u `deploy.py`, `agent.yaml`, `main.py` i
  `.env.example` datotekama.
- Dijagrami arhitekture u README-u i agentov/katalog scenarija prepravljeni su kako bi odgovarali isporučenom kodu.

### Ispravljeno
- Ispravljena je neispravna poveznica iz korijenskog README-a na Lekciju 4 (`lesson-4-agentdeployment`).
- Napisan je prethodno prazan README za Lekciju 3 (evaluacijama i praćenju).
- Zamijenjen je zastarjeli `asyncio.get_event_loop().run_until_complete` obrazac u agentu za
  preporuke za učenje.

### Zastarjelo / Uklonjeno
- Uklonjene su sve upotrebe povučenih modela **GPT-4o / GPT-4.1** modela. Primjeri za razgovor i evaluaciju sada koriste
  **gpt-5.1**; primjeri za programiranje koriste **gpt-5-codex**.
- Dokumentirano je da se **GitHub Models** ukida (30. srpnja 2026.); tečaj pruža pristup svim modelima
  putem Microsoft Foundryja i ne ovisi o GitHub Modelsu.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->