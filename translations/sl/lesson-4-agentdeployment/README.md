# Lekcija 4&#58; Uvajanje agentov z Microsoft Foundry Hosted Agents in ChatKit

Ta lekcija prikazuje, kako uvesti agenta, ki uporablja orodja, v Microsoft Foundry kot gostovanega agenta ter ustvariti frontend na osnovi ChatKita za njegovo uporabo&#46;

## Arhitektura

Gostovani agent je **en samostojen `DevOnboardingAgent`** (ki deluje v `gpt-5.1`) in odgovarja na vprašanja o uvajanju razvijalcev z uporabo dveh gostovanih orodij&#58; orodja **File Search** za vektorsko zbirko imenika zaposlenih in orodja **Microsoft Learn MCP** &#46; Reactov frontend ChatKit komunicira z zaledjem FastAPI, ki kliče agenta prek Foundryjevega **Responses API**.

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

## Predpogoji

1. **projekt Microsoft Foundry** v regiji, ki podpira gostovane agente in orodja, ki jih uporabljate
   (Primer v tečaju uporablja regijo North Central US; preverite [trenutno razpoložljivost](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** z vzpostavljeno prijavo (`az login`)
3. **Azure Developer CLI** (`azd`) z razširitvijo Microsoft Foundry za priporočeno uvajanje
4. **Python 3.13** za gostovano izvajalno okolje (ChatKit podpira tudi Python 3&#46;12), in **Node.js 22.12+** za Vite
5. A `gpt-5.1` uvedbo in vektorsko zbirko imenika zaposlenih **v istem projektu**. Po potrebi uporabite [skript za nastavitev vektorske zbirke iz tečaja](../../../setup_vector_store.py) &#46;
6. Vloga **Foundry Project Manager** za uvajanje ter ustrezen dostop do modela in orodij za identiteto agenta&#46; Glejte [dovoljenja za gostovanega agenta](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Hiter začetek

> **Zakaj gostovani agent?** Agent s pozivom omogoča Foundryju izvajanje konfiguracije modela, navodil
> in podprtih orodij; gostovani agent pa izvaja vašo kodo in ogrodje&#46;
> V tem tečaju ohranite nadzor nad orkestracijo Microsoft Agent Framework, odvisnostmi in prihodnjimi
> predajami, medtem ko Foundry upravlja gostovanje&#46;
> Spodaj uvedemo agenta za uvajanje, ki uporablja eno orodje, ne pa celotnega poteka dela z več agenti
> iz lekcij 2–3&#46;
> Pred izbiro izvajalnega okolja za svoj scenarij si znova oglejte [Izbira vrste agenta v 1&#46; lekciji](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> &#46;

### 1&#46; Nastavitev spremenljivk okolja

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2&#46; Uvedba gostovanega agenta

**Možnost A&#58; uvedite izvorno kodo z `azd` (priporočeno; Docker ali register nista potrebna).** Začnite v
`lesson-4-agentdeployment`&#46; Manifest uporablja obstoječi projekt in model; za zagon tega primera ne ustvarjajte
novega projekta&#46; Z `azd` 1&#46;40&#46;2 in razširitvijo `azure.ai.agents` 1.3.1
se netežavna predloga Python privzeto nastavi na uvajanje kode&#46; V tem primeru je predloga
že tako nastavljena&#58; `codeConfiguration` določa Python 3&#46;13 in `main.py`. `azd deploy` naloži
izvorno kodo za oddaljeno gradnjo; ne **zgradi** sosednje datoteke Dockerfile&#46; Datoteka
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) iz nalaganja izključi navidezno okolje, `.env` datoteke
in druge lokalne artefakte&#46; Uvajanje in klici lahko povzročijo stroške&#46;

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

Za `init`uporabite novo ciljno mapo; poznejše `azd` ukaze izvajajte in spreminjajte agenta v tej
inicializirani kopiji&#46; Uporabite ID vira **za** in `--project-id`, ne njegove končne točke HTTPS API&#46;
Uvajanje prebere `azd` okolje, **ne pa** vaše lekcije `.env`&#46; Foundry vstavi vrednosti za model in vektorsko zbirko, ki jih določa manifest&#46; Počakajte, da vaša različica prikaže stanje `FOUNDRY_PROJECT_ENDPOINT`;
aktivno
**; nato v lekciji nastavite**, vrednost `HOSTED_AGENT_NAME` na `.env` ime uvedenega agenta **iz**
&#46; Če znova uporabite ime agenta nekoga drugega, boste ustvarili njegovo različico&#46; `show`Če želite pregledati končno točko, datoteke sej in dnevnike, glejte
Upravljanje uvedenega gostovanega [agenta
Glejte](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
gostovanje z Agent Framework [Možnost B&#58; registrirajte svoj vsebnik Linux](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Uporabite obstoječi register&#46; Potrebujete dovoljenje za pošiljanje.** a upravljana identiteta projekta Foundry potrebuje vlogo
AcrPull **ali** (Container Registry Repository **Reader
v registru z omogočenim ABAC** &#46; Glejte)zahteve za vsebnik in dovoljenja [Nastavite](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
v lekciji `IMAGE_URI` na strežnik za prijavo v register, repozitorij in enolično oznako&#46; `.env` Iz
Foundry samodejno zagotovi vsako registrirano različico&#46; Izbirni `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Bicep za register [ustvari samo ACR in skupino virov; ne konfigurira Foundryja in ne dodeljuje vlog registra&#46;](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
3&#46; Zagon zaledja ChatKit

### V

novem terminalu v korenski mapi repozitorija **Strežnik naloži**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

&#46; Obiščite `../.env`za preverjanje pripravljenosti lokalnega okolja `http://127.0.0.1:8001/health` brez klica Foundryja&#46; Ko pošljete sporočilo, uporabi vašo identiteto razvijalca in privzeto izdajo imenovanega agenta
&#46; ChatKit hrani svoj lokalni prepis v SQLite in ob vsakem koraku pošlje nedavna sporočila&#46;
4&#46; Zagon frontenda ChatKit
V drugem

### novem terminalu v korenski mapi repozitorija

Odprite **&#46; Vite posreduje zahteve prek**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

do `http://localhost:3000`; če spremenite `/chatkit` vrata zaledja, ob zagonu Vite nastavite `127.0.0.1:8001`&#46; Oba strežnika sta
lokalni predstavitvi za enega uporabnika `BACKEND_URL` &#46; Posrednika ali zaledja ne izpostavljajte drugim uporabnikom&#46; Produkcijsko okolje potrebuje preverjanje pristnosti, kontekst shrambe, prilagojen uporabniku, pot **istega izvora**.
in registriran javni
ob gradnji frontenda&#46; Brskalnik mora imeti tudi dostop do CDN&#45;ja OpenAI ChatKit&#46; `/chatkit` 5&#46; Preizkus aplikacije `VITE_CHATKIT_API_DOMAIN_KEY`
Odprite

### v brskalniku in preizkusite te poizvedbe&#58;

Iskanje zaposlenih `http://localhost:3000` »Tukaj sem nov

**Ali je kdo delal v Microsoftu?«:**
- »Kdo ima izkušnje z Azure Functions?«! Učni viri
- »Ustvari učno pot za Kubernetes«

**»Katere certifikate naj pridobim za arhitekturo oblaka?«:**
- Pomoč pri programiranju
- »Pomagaj mi napisati kodo Python za povezavo s CosmosDB«

**»Pokaži mi, kako ustvarim Azure Function«:**
- Vprašanja, ki zajemajo dve orodji
- »Začenjam kot inženir za oblak&#46; S kom naj se povežem in kaj naj se naučim?«

**Struktura projekta:**
- Agent in njegova orodja

## Gostovani agent je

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

## en sam agent

, določen v **, ki obravnava tri področja uvajanja&#46; Namesto orkestriranja ločenih podagentov vsako zmogljivost izpostavi kot orodje** (`DevOnboardingAgent`ali pa se neposredno zanese na model `hosted-agent/main.py`) Zmogljivost (Način obravnave):

| Orodje | Iskanje zaposlenih in povezovanje | Gostovani Foundry File Search nad vektorsko zbirko imenika zaposlenih |
|-----------|------------------|------|
| **Učenje in usposabljanje** | strežnik Microsoft Learn MCP | `client.get_file_search_tool(vector_store_ids=[...])` |
| **gostovano orodje MCP** | Pomoč pri programiranju (Obravnava ga) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **neposredno model — brez zunanjega orodja** | Agent je ustvarjen z `gpt-5.1` in streže na vratih 8088 z | — |

&#46; Gostiteljski adapter upravlja zgodovino Responses; notranji odjemalec modela `Agent(client=client, ...)` ne shranjuje še enega podvojenega prepisa&#46;
`ResponsesHostServer(agent).run()`Opomba o zasnovi
V prejšnjih osnutkih te lekcije je bil uporabljen

> **potek dela z več agenti.** Triage → specialisti `HandoffBuilder` &#46; Objavljeni agent je en sam agent, ki uporablja orodja, zato ga je za vprašanja in odgovore ob uvajanju preprosteje uvesti in razumeti&#46; Primer orkestracije in predaj med več agenti je v 2&#46; in 3&#46; lekciji&#46; (Preizkus gostovanega agenta)Preverjanje CI

## Uspešna uvedba gostovanega agenta dokazuje le, da je nadzorna ravnina sprejela (definicijo — ne dokazuje)

pa,
da agent dejansko odgovarja&#46; Manjkajoča odvisnost, **napačno usmerjanje modela ali potekla povezava lahko povzročijo, da je agent navidezno uspešen, a neodziven&#46;** V tej lekciji je na voljo lahek
preizkus delovanja

ki služi kot hitro in poceni preverjanje po uvedbi **&#46; Uporablja dejanje GitHub** AI Smoke Test
za pošiljanje pozivov z metodo POST na končno točko Foundry [Responses](https://github.com/marketplace/actions/ai-smoke-test)
in preverjanje vrnjenega besedila&#46; V nekaj sekundah zazna nedelujoče uvedbe, regresije preverjanja pristnosti, **odmike v sistemskem pozivu in težave z nitmi&#46;** Preizkusi delovanja
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
niso
nadomestilo za celovita vrednotenja iz

> 3&#46; lekcije **— so njihovo dopolnilo&#46; Preizkusi delovanja odgovorijo na vprašanje&#58;** ali je agent dosegljiv, se odziva in upošteva osnovna pričakovanja glede pozivov
> [; vrednotenja pa odgovorijo na vprašanje&#58;](../lesson-3-agent-evals/README.md) kako dober je odgovor
> &#46; Poceni preverjanje zaženite ob vsaki uvedbi&#46; *"Kaj se preizkuša?"*;
> Katalog je v *"in preizkuša tri področja agenta ter upoštevanje pozivov in večobratno povezovanje v niti&#58;?"*. Preizkus

### Kaj preverja

Agent odgovori z nepraznim besedilom, ki ustreza temi [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
Iskanje datotek vrne ustrezen odgovor iz področja

| odgovor je odvisen od podatkov | Učni del omeni temo in pripravi odgovor v obliki učne poti |
|------|------------------|
| `reachability` | Programerski del vrne odgovor v slogu kode Python |
| `employee-search` | Odgovor ne vsebuje izrazov, povezanih z določenim receptom za torto; to je približno preverjanje, ne vrednotenje kakovosti `200` (Stanje pogovora se ohrani med obrati prek) |
| `learning-path` | Zagon v CI |
| `coding-assistance` | Delovni tok za preverjanje tečaja Foundry |
| `prompt-adherence-offtopic` | preverja delovanje Pythona, gradnje frontenda, pripravo paketa za uvedbo in dokumentacijo, ne da bi potreboval račun Azure&#46; Glejte |
| `threading-turn-1/2` | Preverjanje primerov `previous_response_id` |

### za lokalne ukaze&#46;

Preizkus delovanja, povezan z Azure, je ločen&#58; v Actions izberite [Foundry course validation → Run workflow](../../../.github/workflows/smoke-test-hosted-agent.yml)
na
, izberite [in mu določite obstoječega agenta&#46; Pošilja pozive, ki se zaračunajo;](../README.md#validate-the-samples) virov pa ne uvede&#46;
Za opravilo preizkusa delovanja nastavite te **spremenljivke
in** skrivnosti `main`v repozitoriju&#58; `hosted` Vrsta
Ime

Vrednost **Spremenljivka** Spremenljivka **Ime uvedenega agenta** agent odgovori na vprašanja o imeniku zaposlenih

| Nastavitev v živo | Ime uvedenega agenta | npr&#46; |
|------|------|-------|
| — se mora ujemati z vašo uvedbo | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Skrivnost | `HOSTED_AGENT_NAME` | Federirana identiteta OIDC za (Identiteta izvajalnika potrebuje vlogo `dev-onboarding` Foundry User) |
| na ravni obsega | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | projekta Foundry `azure/login` |

za operacije Responses in pogovore v tem **primeru&#46; Ta vloga se je prej imenovala** Azure AI User **njen ID vloge se ni spremenil&#46; Med preimenovanjem uporabite ID vloge&#58;** Zaženite lokalno
Isti katalog lahko zaženete pred potiskanjem sprememb&#46; Pridobite žeton za podatkovno ravnino z obsegom **in izvajalnik usmerite na svojo uvedbo&#58;**;
Izhodne kode&#58;

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### vse uspešno,

trditev ni uspela,
`https://ai.azure.com/` napaka izvajalnika

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

napačen katalog `0` žeton `1` Kaj je preverjeno `2` Preverjeno 10&#46; decembra 2026 glede na začasni projekt Microsoft Foundry z uvedbo (&#46; / Korak).

## Rezultat

počaka na indeksiranje, nato agent odgovarja na vprašanja o imeniku zaposlenih `gpt-5.1` Zagon v živo

| Lokalno izvajanje gostovanega agenta&#58; utemeljen odgovor iz imenika in odgovor s kodo | Zagon v živo |
|------|--------|
| `setup_vector_store.py` Uvajanje izvorne kode po možnosti A, | , dva klica v eni seji, pri čemer se prikliče vsebina prvega obrata |
| Zagon v živo s starejšo gradnjo razširitve | različica beta&#46;22 |
| in znova z `show`, `doctor`1&#46;40&#46;2 ter | Primeri preizkusov v `azure.ai.agents` z uvedenim agentom (Prvi zagon je uspel v 6 od 7 primerov, ker je agent odgovoril na zahtevo, ki ni bila povezana s temo&#46; Navodila za omejitev obsega v) so bila zaostrena, ponovljeni preizkus pa je nato uspel v vseh 7 primerih v obeh verigah orodij `azd` Zaledje ChatKit z uvedenim agentom&#58; pretočni odgovor, ponovitev pogovora po vnovičnem zagonu `azure.ai.agents` 1.3.1 |
| Zagon v živo samo s starejšo gradnjo razširitve&#46; Frontend je bil zgrajen, vendar ne preizkušen v brskalniku `hosted-agent/tests/smoke-tests.json` Zagon v živo; agent in njegove različice so bili odstranjeni&#46; | Zaledje ChatKit z uvedenim agentom&#58; pretočni odgovor, ponovitev pogovora po vnovičnem zagonu `main.py` Zagon v živo samo s starejšo gradnjo razširitve&#46; Frontend je bil zgrajen, vendar ne preizkušen v brskalniku |
| Zagon v živo; agent in njegove različice so bili odstranjeni | Zagon v živo; agent in njegove različice so bile odstranjene |
| `azd ai agent delete --force` | Zagon v živo; agent in njegove različice so bili odstranjeni |
| Preskusi brez povezave (`hosted-agent` 2, `chatkit-server` 4), gradnja vsebnika in `/readiness` preverjanje | Preskusi in gradnja vsebnika lokalno uspešno prestanejo preverjanje; `/readiness` vrača HTTP 200, preverjanje stanja Docker pa je uspešno. Ti so nastavljeni kot preverjanja CI za zahteve za združitev; prepisani potek dela se v GitHubu še ni zagnal |

**Ni zagnano:** Možnost B (`deploy.py` potiskanje v lasten register in registracija slike), ročni
preizkusni posel GitHub Actions in gradnja vsebnika CI v okolju GitHub-hosted.

## Odpravljanje težav

### Agent se ne odziva
- Preverite, ali je gostovani agent uveden in deluje v Microsoft Foundry
- Preverite, ali je `HOSTED_AGENT_NAME` nastavljen za vašo uvedbo in ali je različica izdaje **aktivna**

### Napake v vektorski shrambi
- Prepričajte se, da je `VECTOR_STORE_ID` pravilno nastavljen
- Preverite, ali vektorska shramba vsebuje podatke o zaposlenih

### Napake pri preverjanju pristnosti
- Zaženite `az login` za osvežitev poverilnic
- Prepričajte se, da imate dostop do projekta Microsoft Foundry

## Viri

- [Gostovani agenti Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Primeri OpenAI ChatKit za samostojno gostovanje](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Dejanje GitHub AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [Preizkus gostovanih agentov Microsoft Foundry z GitHub Actions (blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Pregled storitve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Pozivni agenti v Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Uporaba ogrodja Microsoft Copilot s pozivnimi agenti (predogled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Napoved ogrodja Microsoft Copilot in odpornost gostovanih agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti, ki jih poganja ogrodje Microsoft Copilot, v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Primerjava deklarativnih agentov in agentov s prilagojenim mehanizmom za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija Microsoft Agent Framework s Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Nadzor dostopa na podlagi vlog v Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Naslednji koraki

Za **namenskega preizkusnega agenta**, zaženite `azd ai agent show --output json` v inicializirani kopiji
in pred zagonom preverite ime `azd ai agent delete --force`. S tem izbrišete **vse različice**
in končate seje agenta. Odstranite vse preizkusne pogovore, vektorsko shrambo
vektorsko shrambo **in ločeno naloženo izvorno datoteko** samo, če ste jih ustvarili za to vajo.
Odstranite vse slike, ki ste jih ustvarili. Namensko laboratorijsko
skupino virov izbrišite šele, ko se prepričate, da ne vsebuje projektov, modelov ali podatkov v skupni rabi. Ustavite
lokalne strežnike in izbrišite `chatkit-server/chatkit_onboarding.db` če njegovega prepisa ne potrebujete več.

Vaš agent deluje v infrastrukturi, ki jo upravlja Microsoft. Če ga želite prenesti v produkcijsko okolje podjetja —
z nadzorom nad tem, kje so njegovi podatki (suverenost podatkov, zasebno omrežje, lastni Azure
Cosmos DB / Storage / AI Search) in upravljanje njegovih orodij — nadaljujte z
**[Lekcija 5: Produkcijski gostovani agenti](../lesson-5-hosted-agents-production/README.md)**, ki
pojasnjuje bistveno razliko med **Hosted Agents** in **Capability Hosts**.

Ko je agent uveden, ga lahko tudi [zaženete po urniku z rutinami](../lesson-10-routines/README.md)
(predogled) in [spremljate v produkciji](../lesson-12-production-monitoring/README.md).
Če želite spremembe preverjati s preizkusi in vrednotenji ter nato uvesti preizkušeno različico, glejte
[Lekcija 13: CI/CD za agente](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->