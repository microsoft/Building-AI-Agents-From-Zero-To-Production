# Lekcija 4: Implementacija agenta s Microsoft Foundry Hosted Agents + ChatKit

U ovoj se lekciji prikazuje kako implementirati agenta koji upotrebljava alate na Microsoft Foundryju kao hostiranog agenta te izraditi sučelje utemeljeno na ChatKitu za interakciju s njim.

## Arhitektura

Hostirani agent je **jedan `DevOnboardingAgent`** (koji se izvodi na `gpt-5.1`) i odgovara na pitanja o uvođenju razvojnih inženjera u posao pomoću dvaju hostiranih alata: alata **File Search** nad vektorskom bazom direktorija zaposlenika i alata **Microsoft Learn MCP** Sučelje ChatKit React komunicira s pozadinskim sustavom FastAPI, koji poziva agenta putem Foundryjeva **Responses API**.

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

1. **Projekt Microsoft Foundry** u regiji koja podržava hostirane agente i alate koje upotrebljavate
   (Primjer u tečaju koristi regiju North Central US; provjerite [trenutačnu dostupnost](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** s autentifikacijom (`az login`)
3. **Azure Developer CLI** (`azd`) s proširenjem za Microsoft Foundry za preporučenu implementaciju
4. **Python 3.13** za hostirano okruženje izvođenja (ChatKit podržava i Python 3.12), a **Node.js 22.12+** za Vite
5. A `gpt-5.1` implementacija i vektorska baza direktorija zaposlenika **u istom projektu**. Ako je potrebno, upotrijebite [skriptu za postavljanje vektorske baze tečaja](../../../setup_vector_store.py) .
6. Uloga **Foundry Project Manager** za implementaciju te odgovarajući pristup modelu i alatima za identitet agenta. Pogledajte [dozvole za hostirane agente](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Brzi početak

> **Zašto hostirani agent?** Agent s upitom omogućuje Foundryju pokretanje konfiguracije modela, uputa
> i podržanih alata; hostirani agent pokreće vaš vlastiti kod i okvir.
> U ovom tečaju zadržavamo vlasništvo nad orkestracijom Microsoft Agent Frameworka, ovisnostima i budućim
> primopredajama, dok Foundry upravlja hostingom.
> Implementacija u nastavku započinje jednim agentom za uvođenje u posao koji upotrebljava alate, a ne cjelovitim viš agentskim
> tijekom rada iz lekcija 2–3.
> Ponovno pogledajte [Odabir vrste agenta u lekciji 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> prije odabira okruženja izvođenja za vlastiti scenarij.

### 1. Postavljanje varijabli okruženja

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Implementacija hostiranog agenta

**Mogućnost A: Implementacija izvornog koda pomoću `azd` (preporučeno; Docker ni registar nisu potrebni).** Započnite u
`lesson-4-agentdeployment`. Manifest upotrebljava postojeći projekt i model; nemojte dodjeljivati resurse za
novi projekt samo radi pokretanja ovog primjera. Uz verziju `azd` 1.40.2 i `azure.ai.agents` 1.3.1
proširenje, neinteraktivni Pythonov predložak prema zadanim postavkama koristi implementaciju koda. Ovdje je predložak
već tako postavljen: `codeConfiguration` navodi Python 3.13 i `main.py`. `azd deploy` učitava
izvorni kod za udaljenu izgradnju; ne **izgrađuje** susjednu datoteku Dockerfile. Datoteka
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) isključuje virtualno okruženje, `.env` datoteke i
druge lokalne artefakte iz učitavanja. Implementacije i pozivi mogu uzrokovati troškove.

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

Upotrijebite novi ciljni direktorij za `init`; kasnije pokrenite `azd` naredbe i izmjene agenta izvršavajte u toj
inicijaliziranoj kopiji. Za projekt upotrijebite njegov **ID resursa** za `--project-id`, a ne HTTPS krajnju točku API-ja.
Implementacija čita `azd` okruženje, **a ne** vašu lekciju `.env`. Foundry umeće vrijednosti modela i vektorske baze iz manifesta. Pričekajte dok se za vašu verziju ne prikaže status `FOUNDRY_PROJECT_ENDPOINT`;
da je aktivna
**zatim postavite**, u lekciji `HOSTED_AGENT_NAME` na `.env` naziv implementiranog agenta **iz**
. Ponovnom upotrebom naziva agenta nekog drugog stvorila bi se nova verzija njegova agenta. `show`Za pregled krajnje točke, datoteka sesije i zapisnika pogledajte
Upravljanje implementiranim hostiranim [agentom
Pogledajte](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
hosting pomoću Agent Frameworka [Mogućnost B: Registracija vlastitog Linuxova spremnika](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Upotrijebite postojeći registar. Potreban vam je pristup za slanje sadržaja.** a upravljani identitet projekta Foundry mora imati ulogu
AcrPull **ili** (Container Registry Repository **Reader
u registru s omogućenim ABAC-om** . Pogledajte)zahtjeve i dozvole za spremnike [Postavite](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
u lekciji `IMAGE_URI` na poslužitelj za prijavu u registar, spremište i jedinstvenu oznaku. `.env` Iz
Foundry automatski dodjeljuje resurse za svaku registriranu verziju. Neobavezni `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Bicep predložak registra [stvara samo ACR i grupu resursa; ne konfigurira Foundry ni dodjeljuje uloge registra.](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
3. Pokretanje pozadinskog sustava ChatKit

### U

novom terminalu u korijenu spremišta **Poslužitelj učitava**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

. Posjetite `../.env`da biste provjerili lokalnu spremnost `http://127.0.0.1:8001/health` bez pozivanja Foundryja. Pri slanju poruke koristi vaš identitet razvojnog inženjera i zadano izdanje imenovanog agenta
. ChatKit vodi vlastiti lokalni SQLite transkript i šalje nedavne poruke
uz svaki potez razgovora.
4. Pokretanje sučelja ChatKit

### U drugom

novom terminalu u korijenu spremišta **Otvorite**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

. Vite prosljeđuje zahtjeve na `http://localhost:3000`; ako promijenite `/chatkit` priključak pozadinskog sustava, postavite `127.0.0.1:8001`pri pokretanju Vitea. Oba su poslužitelja
lokalni primjeri za jednog korisnika `BACKEND_URL` Nemojte izložiti proxy ni pozadinski sustav drugim korisnicima. Za produkciju su potrebni autentifikacija, kontekst spremišta specifičan za korisnika, ruta **istog izvora i registrirani javni**.
u vrijeme izgradnje sučelja. Preglednik također mora imati pristup CDN-u OpenAI ChatKita.
5. Testiranje aplikacije `/chatkit` Otvorite `VITE_CHATKIT_API_DOMAIN_KEY`
u pregledniku i isprobajte ove upite:

### Pretraživanje zaposlenika

„Tek sam se zaposlio `http://localhost:3000` Je li netko radio u Microsoftu?”

**„Tko ima iskustva s Azure Functions?”:**
- Obrazovni resursi! „Izradi obrazovni plan za Kubernetes”
- „Koje certifikate trebam steći za arhitekturu oblaka?”

**Pomoć pri programiranju:**
- „Pomozi mi napisati Pythonov kod za povezivanje s CosmosDB-om”
- „Pokaži mi kako stvoriti Azure Function”

**Pitanja koja obuhvaćaju dva alata:**
- „Počinjem raditi kao inženjer za oblak. S kim bih se trebao povezati i što bih trebao naučiti?”
- Struktura projekta

**Agent i njegovi alati:**
- Hostirani agent je

## jedan agent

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

## , definiran u

koji obrađuje tri područja uvođenja u posao. Umjesto orkestriranja zasebnih podagenata, svaku mogućnost izlaže kao alat **ili se oslanja izravno na model** (`DevOnboardingAgent`Mogućnost `hosted-agent/main.py`) Način obrade (Alat):

| Pretraživanje zaposlenika i povezivanje | Foundryjev hostirani File Search nad vektorskom bazom direktorija zaposlenika | Učenje i osposobljavanje |
|-----------|------------------|------|
| **Poslužitelj Microsoft Learn MCP** | hostirani MCP alat | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Pomoć pri programiranju** | Obrađuje ga (izravno model — nema vanjskog alata) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Agent se stvara pomoću** | i poslužuje na priključku 8088 uz `gpt-5.1` . Prilagodnik hosta obrađuje povijest Responses; unutarnji klijent modela | — |

ne pohranjuje i dodatni duplikat transkripta. `Agent(client=client, ...)` Napomena o dizajnu
`ResponsesHostServer(agent).run()`U ranijim nacrtima ove lekcije upotrebljavao se
viš agentski tijek rada

> **Trijaža → specijalisti.** . Isporučeni agent jedan je agent koji upotrebljava alate, što pojednostavnjuje implementaciju i zaključivanje za pitanja i odgovore pri uvođenju u posao. Primjer orkestracije viš agentskih sustava i primopredaja potražite u lekcijama 2 i 3. `HandoffBuilder` Testiranje hostiranog agenta (Kontrolna provjera CI-ja)Uspješna implementacija hostiranog agenta samo dokazuje da je upravljačka ravnina prihvatila

## definiciju — ona (ne)

dokazuje da agent doista odgovara. Nedostajuća ovisnost,
neispravno usmjeravanje modela ili istekla veza mogu ostaviti agenta koji izgleda uspješno, ali ne odgovara. **U ovoj je lekciji uključen lagani** dimni test
koji služi kao brza i jeftina provjera nakon implementacije

. Upotrebljava **GitHubovu akciju AI Smoke Test** za slanje upita POST agentu putem Foundryjeva
Responses [krajnjeg odredišta](https://github.com/marketplace/actions/ai-smoke-test)
i provjeru vraćenog teksta. U nekoliko sekundi otkriva neispravne implementacije, probleme s autentifikacijom, **odstupanja u sistemskom upitu i probleme s nizovima razgovora.** Dimni testovi
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
nisu
zamjena za cjelovite evaluacije iz

> lekcije 3 **— oni ih nadopunjuju. Dimni testovi odgovaraju na pitanje** je li agent dostupan, odgovara li i slijedi li osnovna očekivanja upita
> [dok evaluacije odgovaraju na pitanje](../lesson-3-agent-evals/README.md) koliko je dobar odgovor
> . Pokrenite jeftinu provjeru pri svakoj implementaciji. *"Što se testira?"*;
> Katalog se nalazi u *"i provjerava tri područja agenta te pridržavanje upita i višekoračno vođenje razgovora:?"*. Test

### Što provjerava

Agent odgovara tekstom koji nije prazan i odnosi se na temu [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
Domena pretraživanja datoteka vraća ispravan odgovor

| odgovor ovisi o podacima | Domena učenja ponavlja temu i daje odgovor u obliku plana |
|------|------------------|
| `reachability` | Domena programiranja vraća odgovor u obliku Pythonova koda |
| `employee-search` | Odgovor izbjegava određene izraze povezane s receptima za kolače; ovo je zamjenska provjera, a ne evaluacija kvalitete `200` (Stanje razgovora zadržava se između poteza pomoću) |
| `learning-path` | Pokretanje u CI-ju |
| `coding-assistance` | Tijek rada |
| `prompt-adherence-offtopic` | za provjeru tečaja Foundry |
| `threading-turn-1/2` | provjerava ponašanje Pythona, izgradnju sučelja, pakiranje implementacije i dokumentaciju bez Azure `previous_response_id` |

### računa. Za lokalne naredbe pogledajte

Provjera primjera [.](../../../.github/workflows/smoke-test-hosted-agent.yml)
Dimni test povezan s Azureom zaseban je: u odjeljku Actions odaberite
Provjera tečaja Foundry → Pokreni [tijek rada](../README.md#validate-the-samples) na
, odaberite **i usmjerite ga na postojeći agent. Šalje upite koji se naplaćuju;
ne implementira resurse.** Konfigurirajte ove `main`varijable `hosted` i
tajne

repozitorija **za dimni posao:** Vrsta **Naziv** Vrijednost

| Varijabla | Varijabla | Implementirani naziv agenta |
|------|------|-------|
| npr. | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| — mora odgovarati vašoj implementaciji | `HOSTED_AGENT_NAME` | Tajna (Federirani identitet OIDC-a za `dev-onboarding` Identitetu izvršitelja potrebna je uloga) |
| Foundry User | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | na `azure/login` |

razini projekta Foundry **za operacije Responses i razgovora ovog** primjera. Ta se uloga ranije zvala **Azure AI User** ; njezin ID uloge nije se promijenio. Tijekom preimenovanja upotrebljavajte ID uloge:
Pokretanje lokalno **Isti katalog možete pokrenuti prije slanja promjena. Dohvatite token za podatkovnu ravninu s opsegom**;
i usmjerite izvršitelja na svoju implementaciju:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Izlazni kodovi:

sve je prošlo,
`https://ai.azure.com/` provjera tvrdnje nije uspjela,

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

pogreška izvršitelja `0` neispravan katalog `1` token `2` Što je provjereno (Provjereno 10. prosinca 2026. na privremenom projektu Microsoft Foundry s implementacijom / .).

## Korak

Rezultat `gpt-5.1` pričeka indeksiranje, a zatim agent odgovara na pitanja o direktoriju zaposlenika

| Pokrenuto uživo | Pokrenut hostirani agent lokalno: utemeljen odgovor iz direktorija i odgovor o programiranju |
|------|--------|
| `setup_vector_store.py` Pokrenuto uživo | Implementacija izvornog koda, mogućnost A, |
| , dva poziva u jednoj sesiji koji se prisjećaju prvog poteza | Pokrenuto uživo uz raniju međuverziju proširenja |
| proširenje `show`, `doctor`beta.22 | i ponovno uz `azure.ai.agents` 1.40.2 i (Testni slučajevi u) za implementirani agent `azd` Prvo pokretanje prošlo je 6 od 7 testova jer je agent odgovorio na zahtjev koji nije bio povezan s temom. Upute za ograničavanje opsega u `azure.ai.agents` 1.3.1 |
| pooštrene su, a ponovljeno pokretanje zatim je prošlo svih 7 testova na oba lanca alata `hosted-agent/tests/smoke-tests.json` Pozadinski sustav ChatKit povezan s implementiranim agentom: odgovor u toku, ponavljanje razgovora nakon ponovnog pokretanja | Pokrenuto uživo samo s ranijom međuverzijom proširenja. Sučelje je izgrađeno, ali nije testirano u pregledniku `main.py` Pokrenuto uživo; agent i njegove verzije uklonjeni su |
| Pokrenuto uživo | Korisničko sučelje je izgrađeno, ali nije upravljano putem preglednika |
| `azd ai agent delete --force` | Pokrenuto uživo; agent i njegove verzije uklonjeni su |
| Testovi izvan mreže (`hosted-agent` 2, `chatkit-server` 4), izgradnja spremnika i `/readiness` provjera | Testovi i izgradnja spremnika prolaze lokalno; `/readiness` vraća HTTP 200, a provjera ispravnosti Dockera prolazi. Ovo je konfigurirano kao provjera CI-ja za zahtjeve za povlačenje; prepravljeni tijek rada još se nije pokrenuo na GitHubu |

**Nije pokrenuto:** Opcija B (`deploy.py` slanje u vlastiti registar i registracija slike), ručni
smoke test GitHub Actionsa i izgradnja CI spremnika koju hostira GitHub.

## Rješavanje problema

### Agent ne odgovara
- Provjerite je li hostirani agent implementiran i pokrenut u Microsoft Foundryju
- Provjerite je li `HOSTED_AGENT_NAME` usklađen s vašom implementacijom i je li verzija izdanja **aktivna**

### Pogreške vektorske pohrane
- Provjerite je li `VECTOR_STORE_ID` ispravno postavljen
- Provjerite sadrži li vektorska pohrana podatke o zaposlenicima

### Pogreške pri provjeri autentičnosti
- Pokrenite `az login` kako biste osvježili vjerodajnice
- Provjerite imate li pristup projektu Microsoft Foundry

## Resursi

- [Hostirani agenti Microsoft Foundryja](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Primjeri za samostalno hostiranje OpenAI ChatKita](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [GitHubova akcija AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [Testirajte agente Microsoft Foundryja smoke testom pomoću GitHub Actionsa (blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Pregled usluge Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s promptovima u usluzi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Korištenje okruženja Microsoft Copilot s agentima s promptovima (pretpregled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Najava okruženja Microsoft Copilot i otpornost hostiranih agenata](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti koje pokreće okruženje Microsoft Copilot u Copilot Studiju](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Usporedba deklarativnih agenata i agenata s prilagođenim mehanizmom za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija Microsoft Agent Frameworka s uslugom Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kontrola pristupa na temelju uloga u Microsoft Foundryju](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Sljedeći koraci

Za **namjenskog testnog agenta**, pokrenite `azd ai agent show --output json` u inicijaliziranoj kopiji
i prije pokretanja potvrdite naziv `azd ai agent delete --force`. Time se brišu **sve verzije**
i prekidaju sesije agenta. Uklonite sve testne razgovore i zaposleničku
vektorsku pohranu **te zasebno prenesenu izvornu datoteku** samo ako ste ih izradili za ovu vježbu.
Uklonite sve slike koje ste izradili. Namjensku laboratorijsku
grupu resursa izbrišite tek nakon što potvrdite da ne sadrži zajedničke projekte, modele ni podatke. Zaustavite
lokalne poslužitelje i izbrišite `chatkit-server/chatkit_onboarding.db` ako vam više ne treba njezin transkript.

Vaš agent radi na infrastrukturi kojom upravlja Microsoft. Da biste ga pripremili za upotrebu u velikom poduzeću —
kontrolirajući gdje se pohranjuju njegovi podaci (suverenost podataka, privatno umrežavanje, korištenje vlastitog Azurea
Cosmos DB / Storage / AI Search) i upravljanje njegovim alatima — nastavite na
**[Lekcija 5: Produkcijski hostirani agenti](../lesson-5-hosted-agents-production/README.md)**, u kojoj se
objašnjava ključna razlika između **hostiranih agenata** i **Capability Hosts**.

Nakon implementacije agenta možete ga i [pokretati prema rasporedu pomoću rutina](../lesson-10-routines/README.md)
(pretpregled) i [nadzirati u produkciji](../lesson-12-production-monitoring/README.md).
Da biste promjene ograničili smoke testovima i evaluacijama, a zatim promaknuli testiranu verziju, pogledajte
[Lekcija 13: CI/CD za agente](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->