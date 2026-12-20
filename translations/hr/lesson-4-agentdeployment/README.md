# Lekcija 4: implementacija agenta pomoću hostiranih agenata Microsoft Foundry + ChatKit

U ovoj lekciji prikazano je kako implementirati agenta koji koristi alate u Microsoft Foundry kao hostiranog agenta te izraditi sučelje temeljeno na ChatKitu za interakciju s njim.

## Arhitektura

Hostirani agent je **jedan `DevOnboardingAgent`** (koji se izvodi na `gpt-5.1`) i odgovara na pitanja o uvođenju razvojnih inženjera u posao pomoću dvaju hostiranih alata: alata **File Search** u spremištu vektora s popisom zaposlenika i alata **Microsoft Learn MCP** . Sučelje ChatKit React komunicira s pozadinskim sustavom FastAPI, koji poziva agenta putem sučelja Foundry **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## Preduvjeti

1. **Projekt Microsoft Foundry** u regiji koja podržava hostirane agente i alate koje koristite
   (U primjerima tečaja koristi se North Central US; provjerite [trenutačnu dostupnost](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** s provedenom autentifikacijom (`az login`)
3. **Azure Developer CLI** (`azd`) s proširenjem Microsoft Foundry za preporučenu implementaciju
4. **Python 3.13** za hostirano okruženje izvođenja (ChatKit podržava i Python 3.12), a **Node.js 22.12+** za Vite
5. A `gpt-5.1` implementacija i spremište vektora s popisom zaposlenika **u istom projektu**. Po potrebi upotrijebite [skriptu tečaja za postavljanje spremišta vektora](../../../setup_vector_store.py) .
6. Uloga **Foundry Project Manager** za implementaciju te odgovarajući pristup modelu i alatima za identitet agenta. Pogledajte [dopuštenja za hostiranog agenta](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Brzi početak

> **Zašto hostirani agent?** Agent s promptom omogućuje Foundryju da pokrene konfiguraciju modela, uputa
> i podržanih alata; hostirani agent pokreće vlastiti kod i radni okvir.
> U ovom se tečaju zadržava kontrola nad orkestracijom Microsoft Agent Frameworka, ovisnostima i budućim
> predajama, dok Foundry upravlja hostiranjem.
> Implementacija u nastavku započinje jednim agentom za uvođenje u posao koji koristi alate, a ne cjelovitim tijek rada s više agenata
> iz lekcija 2–3.
> Prije odabira okruženja izvođenja za vlastiti scenarij ponovno proučite [Odabir vrste agenta u lekciji 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> .

### 1. Postavljanje varijabli okruženja

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Implementacija hostiranog agenta

**Opcija A: implementacija izvornog koda pomoću `azd` (preporučeno; nisu potrebni Docker ni registar).** Započnite u
`lesson-4-agentdeployment`. Manifest koristi postojeći projekt i model; nemojte stvarati novi projekt samo da biste pokrenuli ovaj primjer. Uz
novi projekt nije potreban za pokretanje ovog primjera. S verzijama `azd` 1.40.2 i proširenjem `azure.ai.agents` 1.3.1
nesudjelujući Python predložak prema zadanim postavkama koristi implementaciju koda. Ovdje je predložak
već odabire: `codeConfiguration` određuje Python 3.13 i `main.py`. `azd deploy` prenosi
izvorni kod za udaljenu međuverziju; ne **izrađuje** obližnju datoteku Dockerfile. Datoteka usluge
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) izuzima virtualno okruženje, `.env` datoteke i
druge lokalne artefakte iz prijenosa. Implementacija i pozivi mogu se naplaćivati.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

Upotrijebite svježi ciljni direktorij za `init`; kasnije pokrenite `azd` naredbe i unesite promjene agenta u tu
inicijaliziranu kopiju. Za projekt upotrijebite **ID resursa** za `--project-id`, a ne njegovu HTTPS API krajnju točku.
Implementacija čita iz `azd` okruženja, **a ne iz** lekcije `.env`. Foundry umeće `FOUNDRY_PROJECT_ENDPOINT`;
manifestom se navode vrijednosti modela i spremišta vektora. Pričekajte da vaša verzija prikaže status
**active**, zatim postavite `HOSTED_AGENT_NAME` u lekciji `.env` na naziv **implementiranog agenta**
iz `show`. Ponovna uporaba tuđeg naziva agenta stvorila bi novu verziju njegova agenta.
Upute za pregled krajnje točke, datoteka sesije i zapisnika potražite u odjeljku [Upravljanje implementiranim hostiranim
agentom](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Pogledajte [hostiranje pomoću Agent Frameworka](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Opcija B: registracija vlastitog Linux spremnika.** Upotrijebite postojeći registar. Potrebna su vam dopuštenja za prijenos
a upravljani identitet projekta Foundry treba imati **AcrPull** (ili ulogu **Container Registry Repository
Reader** u registru s omogućenim ABAC-om). Pogledajte [zahtjeve za spremnike i dopuštenja](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Postavite `IMAGE_URI` u lekciji `.env` na poslužitelj za prijavu u registar, spremište i jedinstvenu oznaku.
Iz `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry automatski dodjeljuje resurse za svaku registriranu verziju. Neobavezni predložak [Bicep za registar](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
stvara samo ACR i grupu resursa; ne konfigurira Foundry niti dodjeljuje uloge registra.

### 3. Pokretanje pozadinskog sustava ChatKit

U **novom terminalu u korijenu spremišta**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Poslužitelj učitava `../.env`. Posjetite `http://127.0.0.1:8001/health` kako biste provjerili lokalnu spremnost
bez pozivanja Foundryja. Prilikom slanja poruke koristi vaš identitet razvojnog inženjera i zadanu verziju navedenog agenta
. ChatKit sprema vlastiti lokalni transkript u SQLite i šalje nedavne poruke
uz svaki potez.

### 4. Pokretanje sučelja ChatKit

U drugom **novom terminalu u korijenu spremišta**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Otvorite `http://localhost:3000`. Vite prosljeđuje zahtjeve na `/chatkit` ; ako promijenite `127.0.0.1:8001`priključak pozadinskog sustava, postavite
prilikom pokretanja Vitea. Oba su poslužitelja `BACKEND_URL` lokalne demonstracije za jednog korisnika **lokalne demonstracije za jednog korisnika**.
Pozadinski sustav prihvaća `/chatkit` zahtjeve samo s točno određenog izvora preglednika
`http://localhost:3000` s vrstom sadržaja `application/json` . Zahtjevi s nedostajućim zaglavljem Origin,
`null`ili drukčijim izvorom odbacuju se, uključujući pozive API-ja iz naredbenog retka bez izvora.
Te provjere zahtjeva preglednika nisu autentifikacija.
Nemojte izlagati proxy ni pozadinski sustav drugim korisnicima. Produkcijsko okruženje zahtijeva autentifikaciju, kontekst spremišta specifičan za korisnika,
rutu istog izvora `/chatkit` registriranu javnu vrijednost `VITE_CHATKIT_API_DOMAIN_KEY`
u vrijeme izgradnje sučelja. Preglednik također mora imati pristup CDN-u OpenAI ChatKit.

### 5. Testiranje aplikacije

Otvorite `http://localhost:3000` u pregledniku i isprobajte ove upite:

**Pretraživanje zaposlenika:**
- »Tek sam se zaposlio! Je li netko radio u Microsoftu?«
- »Tko ima iskustva s Azure Functions?«

**Resursi za učenje:**
- »Izradi plan učenja za Kubernetes«
- »Koje certifikate trebam steći za arhitekturu oblaka?«

**Pomoć pri programiranju:**
- »Pomogni mi napisati Python kod za povezivanje s CosmosDB-om«
- »Pokaži mi kako izraditi Azure Function«

**Pitanja koja obuhvaćaju dva alata:**
- »Počinjem raditi kao inženjer za oblak. S kim bih se trebao povezati i što bih trebao naučiti?«

## Struktura projekta

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## Agent i njegovi alati

Hostirani agent je **jedan agent** (`DevOnboardingAgent`, definiran u `hosted-agent/main.py`) , koji obrađuje tri domene uvođenja u posao. Umjesto orkestriranja zasebnih podagenata, izlaže svaku mogućnost kao alat (ili se oslanja izravno na model):

| Mogućnost | Način obrade | Alat |
|-----------|------------------|------|
| **Pretraživanje zaposlenika i povezivanje** | Hostirani Foundry File Search nad spremištem vektora s popisom zaposlenika | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Učenje i osposobljavanje** | Poslužitelj Microsoft Learn MCP (hostirani MCP alat) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Pomoć pri programiranju** | Obrađuje je `gpt-5.1` sam model — nije potreban vanjski alat | — |

Agent se stvara pomoću `Agent(client=client, ...)` i poslužuje na priključku 8088 s pomoću
`ResponsesHostServer(agent).run()`. Prilagodnik domaćina obrađuje povijest Responses; unutarnji klijent modela
ne pohranjuje dodatni duplikat transkripta.

> **Napomena o dizajnu.** U ranijim je verzijama ove lekcije korišten `HandoffBuilder` tijek rada s više agenata (Triage → specijalisti). Isporučeni agent jedan je agent koji koristi alate, što pojednostavnjuje implementaciju i razumijevanje pitanja i odgovora o uvođenju u posao. Primjer orkestracije i predaja između više agenata potražite u lekcijama 2 i 3.

## Brzo testiranje hostiranog agenta (CI provjera)

Uspješna implementacija hostiranog agenta samo dokazuje da je kontrolna ravnina prihvatila
definiciju — ona **ne** dokazuje da agent doista odgovara. Nedostajuća ovisnost,
pogrešno usmjeravanje modela ili istekla veza mogu ostaviti agenta sa zelenim statusom, ali bez odgovora.

U ovoj je lekciji uključen jednostavan **test ispravnosti** koji služi kao brza i jeftina provjera nakon implementacije
. Koristi [GitHub Action AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
za slanje upita POST-om agentovoj krajnjoj točki Foundry **Responses** i provjeru vraćenog teksta
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
. U nekoliko sekundi otkriva neispravne implementacije, probleme s autentifikacijom,
odstupanja od sistemskog prompta i probleme s povezivanjem poruka.

> Testovi ispravnosti **nisu** zamjena za cjelovite procjene iz
> [lekcije 3](../lesson-3-agent-evals/README.md) — oni ih nadopunjuju. Testovi ispravnosti odgovaraju na pitanje
> odgovaraju li *"agent je li dostupan, odgovara li i slijedi li osnovna očekivanja prompta?"*;
> procjene odgovaraju na pitanje *"koliko je dobar odgovor?"*. . Pokrenite jeftinu provjeru pri svakoj implementaciji.

### Što se testira

Katalog se nalazi u [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
i provjerava tri domene agenta, kao i pridržavanje prompta i povezivanje više poteza:

| Test | Što provjerava |
|------|------------------|
| `reachability` | Agent odgovara tekstom koji nije prazan i odnosi se na temu |
| `employee-search` | Domena pretraživanja datoteka vraća valjan `200` (odgovor ovisi o podacima) |
| `learning-path` | Domena učenja ponavlja temu i daje odgovor u obliku plana |
| `coding-assistance` | Domena programiranja vraća odgovor u obliku Python koda |
| `prompt-adherence-offtopic` | Odgovor ne sadrži konkretne izraze iz recepata za kolače; ovo je zamjenska provjera, a ne procjena kvalitete |
| `threading-turn-1/2` | Stanje razgovora zadržava se između poteza putem `previous_response_id` |

### Pokretanje u CI-ju

Tijek rada za [provjeru tečaja Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
provjerava ponašanje Pythona, izgradnje sučelja, pakiranje implementacije i dokumentaciju bez Azure
računa. Pogledajte [Provjera primjera](../README.md#validate-the-samples) za lokalne naredbe.
Test ispravnosti povezan s Azureom zaseban je: u odjeljku Actions odaberite **Provjera tečaja Foundry → Pokreni
tijek rada** na grani `main`, odaberite `hosted` i usmjerite ga na postojeći agent. Zahtjevi koji se šalju naplaćuju se;
resursi se ne implementiraju.

Konfigurirajte sljedeće varijable **spremišta** i **tajne** za test ispravnosti:

| Vrsta | Naziv | Vrijednost |
|------|------|-------|
| Varijabla | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Varijabla | `HOSTED_AGENT_NAME` | Naziv implementiranog agenta (npr. `dev-onboarding` — mora odgovarati vašoj implementaciji) |
| Tajna | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Federirani identitet OIDC-a za `azure/login` |

Identitet izvođača treba imati ulogu **Foundry User** na razini opsega **projekta Foundry** za operacije Responses i razgovore ovog
primjera. Ova se uloga prije zvala **Azure AI User**;
ID uloge ostaje nepromijenjen. Tijekom preimenovanja upotrijebite ID uloge:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Lokalno pokretanje

Isti katalog možete pokrenuti prije prijenosa promjena. Nabavite token za podatkovnu ravninu ograničen na opseg
`https://ai.azure.com/` i usmjerite izvođač na svoju implementaciju:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Izlazni kodovi: `0` sve je prošlo, `1` tvrdnja nije uspjela, `2` pogreška izvođača (neispravan katalog / token).

## Što je provjereno

Provjereno 10. prosinca 2026. u privremenom projektu Microsoft Foundry s implementacijom `gpt-5.1` .

| Korak | Rezultat |
|------|--------|
| `setup_vector_store.py` čeka dovršetak indeksiranja, a zatim agent odgovara na pitanja o popisu zaposlenika | Pokrenuto uživo |
| Lokalno pokretanje hostiranog agenta: utemeljen odgovor o zaposlenicima i odgovor s kodom | Pokrenuto uživo |
| Implementacija izvornog koda, opcija A, `show`, `doctor`, dva poziva u jednoj sesiji koja pamte prvi potez | Pokrenuto uživo s ranijom međuverzijom proširenja `azure.ai.agents` proširenja (beta.22) i ponovno s verzijom `azd` 1.40.2 i `azure.ai.agents` 1.3.1 |
| Primjeri testova u `hosted-agent/tests/smoke-tests.json` nad implementiranim agentom | Prvo je pokretanje prošlo 6 od 7 testova jer je agent odgovorio na zahtjev koji nije bio povezan s temom. Upute o opsegu u `main.py` su pooštrene, a ponovljeno pokretanje zatim je prošlo 7 od 7 testova u oba skupa alata |
| Pozadinski sustav ChatKita povezan s implementiranim agentom: odgovor u strujanju, ponovna reprodukcija razgovora nakon ponovnog pokretanja | Pokretanje uživo samo s ranijom međuverzijom proširenja. Sučelje je izgrađeno, ali nije testirano u pregledniku |
| `azd ai agent delete --force` | Pokretanje uživo; agent i njegove verzije uklonjeni su |
| Izvanmrežni testovi (`hosted-agent` 2, `chatkit-server` 4), izgradnja spremnika i `/readiness` provjera | Testovi i izgradnja spremnika prolaze lokalno; `/readiness` vraća HTTP 200, a provjera stanja Docker spremnika prolazi. To je konfigurirano kao CI provjera zahtjeva za povlačenje; ažurirani tijek rada još nije pokrenut na GitHubu |

**Nije pokrenuto:** Opcija B (`deploy.py` slanje u vlastiti registar i registriranje slike),
ručni zadatak za testiranje u GitHub Actionsu i izgradnja CI spremnika na GitHubu.

## Otklanjanje poteškoća

### Agent ne odgovara
- Provjerite je li agent hostiran u Microsoft Foundryju implementiran i pokrenut
- Provjerite odgovara li `HOSTED_AGENT_NAME` vašoj implementaciji i je li verzija **aktivna**

### Pogreške vektorske pohrane
- Provjerite je li `VECTOR_STORE_ID` ispravno postavljeno
- Provjerite sadrži li vektorska pohrana podatke o zaposlenicima

### Pogreške pri provjeri autentičnosti
- Pokrenite `az login` da biste osvježili vjerodajnice
- Provjerite imate li pristup projektu Microsoft Foundry

## Resursi

- [Agenti hostirani u Microsoft Foundryju](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Primjeri samostalnog hostiranja za OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [GitHubova akcija za testiranje umjetne inteligencije](https://github.com/marketplace/actions/ai-smoke-test)
- [Testiranje agenata Microsoft Foundryja pomoću GitHub Actionsa (blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Pregled usluge Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agenti u usluzi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Upotreba okvira Microsoft Copilot s prompt agentima (pretpregled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Najava okvira Microsoft Copilot i otpornost hostiranih agenata](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti koje pokreće okvir Microsoft Copilot u usluzi Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Usporedba deklarativnih agenata i agenata s prilagođenim mehanizmom za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija okvira Microsoft Agent Framework s uslugom Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kontrola pristupa utemeljena na ulogama u Microsoft Foundryju](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Sljedeći koraci

Za **namjenskog testnog agenta**, pokrenite `azd ai agent show --output json` u inicijaliziranoj kopiji
i prije pokretanja potvrdite naziv `azd ai agent delete --force`. Time se brišu **sve verzije**
i prekidaju sesije agenta. Uklonite sve testne razgovore, vektorsku pohranu direktorija zaposlenika
vektorsku pohranu **i zasebno prenesenu izvornu datoteku** samo ako ste ih izradili za ovu vježbu.
Uklonite sve slike koje ste izradili. Namjensku laboratorijsku
grupu resursa izbrišite tek nakon što potvrdite da ne sadrži zajedničke projekte, modele ni podatke. Zaustavite
lokalne poslužitelje i izbrišite `chatkit-server/chatkit_onboarding.db` ako vam više ne treba njegov transkript.

Vaš agent radi na infrastrukturi kojom upravlja Microsoft. Da biste ga upotrebljavali u produkciji za poduzeća —
kontrolirajući gdje se pohranjuju njegovi podaci (suverenost podataka, privatno umrežavanje, vlastiti Azure
Cosmos DB / Storage / AI Search) i upravljanje njegovim alatima — nastavite na
**[Lekcija 5: Hostirani agenti za produkciju](../lesson-5-hosted-agents-production/README.md)**, koja
objašnjava ključnu razliku između **hostiranih agenata** i **Capability Hosts**.

Nakon što implementirate agenta, možete ga i [pokretati prema rasporedu pomoću rutina](../lesson-10-routines/README.md)
(pretpregled) i [nadzirati u produkciji](../lesson-12-production-monitoring/README.md).
Da biste promjene provjeravali testovima dima i evaluacijama, a zatim promovirali testiranu verziju, pogledajte
[Lekcija 13: CI/CD za agente](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->