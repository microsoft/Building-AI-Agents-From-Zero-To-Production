# Lekcija 4: Uvajanje agenta z gostovanimi agenti Microsoft Foundry + ChatKit

V tej lekciji je prikazano, kako v Microsoft Foundry uvedete agenta, ki uporablja orodja, kot gostovanega agenta in ustvarite vmesnik za interakcijo z njim, ki temelji na ChatKitu.

## Arhitektura

Gostovani agent je **samostojen `DevOnboardingAgent`** (na `gpt-5.1`) ki odgovarja na vprašanja o uvajanju razvijalcev s pomočjo dveh gostovanih orodij: **File Search** za vektorsko shrambo zaposlenih in orodja **Microsoft Learn MCP** . Vmesnik React s ChatKitom komunicira s strežnikom FastAPI, ta pa kliče agenta prek Foundryjevega **API-ja Responses**.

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

1. **Projekt Microsoft Foundry** v regiji, ki podpira gostovane agente in uporabljena orodja
   (V tem tečaju je uporabljen primer North Central US; preverite [trenutno razpoložljivost](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** z vzpostavljeno overitvijo (`az login`)
3. **Azure Developer CLI** (`azd`) z razširitvijo Microsoft Foundry za priporočeno uvajanje
4. **Python 3.13** za gostovano izvajalno okolje (ChatKit podpira tudi Python 3.12)in **Node.js 22.12+** za Vite
5. A `gpt-5.1` uvedba in vektorska shramba zaposlenih **v istem projektu**. Po potrebi uporabite [skript za nastavitev vektorske shrambe v tečaju](../../../setup_vector_store.py) .
6. Vloga **Foundry Project Manager** za uvedbo ter ustrezen dostop do modela in orodij za identiteto agenta. Glejte [dovoljenja za gostovanega agenta](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Hitri začetek

> **Zakaj gostovani agent?** Pozivni agent omogoča Foundryju izvajanje konfiguracije modela, navodil
> in podprtih orodij; gostovani agent pa izvaja vašo kodo in ogrodje.
> V tem tečaju ostanejo orkestracija Microsoft Agent Framework, odvisnosti in prihodnje
> predaje pod vašim nadzorom, medtem ko Foundry upravlja gostovanje.
> Spodnja uvedba začne z enim agentom za uvajanje, ki uporablja orodja, ne pa s celotnim večagentnim
> potekom dela iz lekcij 2–3.
> Preden izberete izvajalno okolje za svoj scenarij, znova preglejte [Izbira vrste agenta v lekciji 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> .

### 1. Nastavite spremenljivke okolja

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Uvedite gostovanega agenta

**Možnost A: Uvedite izvorno kodo z `azd` (priporočeno; Docker ali register nista potrebna).** Začnite v
`lesson-4-agentdeployment`. Manifest uporablja obstoječi projekt in model; za zagon tega vzorca ne ustvarjajte
novega projekta. Z različicama `azd` 1.40.2 in razširitvijo `azure.ai.agents` 1.3.1
se v neinteraktivnem ogrodju Python privzeto uporabi uvedba kode. Ta predloga
jo že izbere: `codeConfiguration` določa Python 3.13 in `main.py`. `azd deploy` naloži
izvorno kodo za oddaljeno gradnjo; ne **izdela** sosednje datoteke Dockerfile. Storitev
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) iz nalaganja izključi navidezno okolje, `.env` datoteke
in druge lokalne artefakte. Uvedbe in klici lahko povzročijo stroške.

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

Za `init`uporabite novo ciljno mapo; nadaljnje `azd` ukaze izvajajte in spreminjajte agenta v tej
inicializirani kopiji. Za projekt uporabite **ID vira** za `--project-id`, ne njegove končne točke HTTPS API.
Uvedba bere `azd` okolje, **ne pa** vaše lekcije `.env`. Foundry vstavi vrednosti modela in vektorske shrambe iz manifesta. Počakajte, da se za vašo različico izpiše stanje `FOUNDRY_PROJECT_ENDPOINT`;
;
**active**, nato v lekciji nastavite `HOSTED_AGENT_NAME` na `.env` ime uvedenega agenta **iz**
. Če znova uporabite ime agenta nekoga drugega, boste ustvarili različico njegovega agenta. `show`Če si želite ogledati končno točko, datoteke sej in dnevnike, glejte
Upravljanje uvedenega gostovanega [agenta
Glejte](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
gostovanje z Agent Framework [Možnost B: Registrirajte svoj vsebnik Linux](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Uporabite obstoječi register. Potrebujete dovoljenje za potiskanje,.** upravljana identiteta projekta Foundry pa potrebuje vlogo
AcrPull **ali** (Container Registry Repository **Reader
v registru, ki podpira ABAC** . Glejte)zahteve za vsebnike in dovoljenja [V lekciji nastavite](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
na strežnik za prijavo v register, repozitorij in enolično oznako. `IMAGE_URI` Iz `.env` Foundry samodejno zagotovi vsako registrirano različico. Izbirna možnost
registry Bicep `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

ustvari samo ACR in skupino virov; ne konfigurira Foundryja in ne dodeljuje vlog registra. [3. Zaženite zaledni del ChatKita](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
V

### novem terminalu v korenski mapi repozitorija

Strežnik naloži **. Obiščite**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

za preverjanje lokalne pripravljenosti `../.env`brez klicanja Foundryja. Ko pošljete sporočilo, uporabi vašo identiteto razvijalca in privzeto izdajo imenovanega agenta. `http://127.0.0.1:8001/health` ChatKit hrani lasten lokalni prepis v SQLite in pri vsakem obratu pošlje nedavna sporočila.
4. Zaženite sprednji del ChatKita
V drugem
novem terminalu v korenski mapi repozitorija

### Odprite

. Vite posreduje zahteve **na**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

; če spremenite vrata `http://localhost:3000`zalednega dela, ob zagonu Vite nastavite `/chatkit` . Oba strežnika sta `127.0.0.1:8001`lokalni predstavitvi za enega uporabnika
Zaledni del sprejema `BACKEND_URL` zahteve samo iz natančno določenega izvora brskalnika **z vrsto vsebine**.
. Zahteve z manjkajočim, `/chatkit` ali drugačnim Originom so zavrnjene, vključno s klici API-ja iz ukazne vrstice brez izvora.
`http://localhost:3000` Ta preverjanja zahtev brskalnika niso preverjanje pristnosti. `application/json` Posrednika ali zalednega dela ne izpostavljajte drugim uporabnikom. Produkcijsko okolje potrebuje preverjanje pristnosti, kontekst shrambe za posameznega uporabnika,
`null`pot
istega izvora in registriran javni
ob izdelavi sprednjega dela. Brskalnik potrebuje tudi dostop do CDN-ja OpenAI ChatKit.
5. Preizkusite aplikacijo `/chatkit` Odprite `VITE_CHATKIT_API_DOMAIN_KEY`
v brskalniku in preizkusite te poizvedbe:

### Iskanje zaposlenih

»Tukaj sem nov `http://localhost:3000` Je kdo delal pri Microsoftu?«

**»Kdo ima izkušnje z Azure Functions?«:**
- Učni viri! »Ustvari učno pot za Kubernetes«
- »Katere certifikate naj pridobim za arhitekturo oblaka?«

**Pomoč pri programiranju:**
- »Pomagaj mi napisati kodo Python za povezavo s CosmosDB«
- »Pokaži mi, kako ustvarim Azure Function«

**Vprašanja, ki zajemajo dve orodji:**
- »Začenjam kot inženir za oblak. S kom naj se povežem in kaj naj se naučim?«
- Struktura projekta

**Agent in njegova orodja:**
- Gostovani agent je

## en sam agent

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

## , opredeljen v

, ki pokriva tri področja uvajanja. Namesto da orkestrira ločene podagente, vsako zmogljivost izpostavi kot orodje **ali pa se zanese neposredno na model** (`DevOnboardingAgent`Zmogljivost `hosted-agent/main.py`) Način obravnave (Orodje):

| Iskanje zaposlenih in povezovanje | Gostovani File Search v Foundryju nad vektorsko shrambo zaposlenih | Učenje in usposabljanje |
|-----------|------------------|------|
| **Strežnik Microsoft Learn MCP** | gostovano orodje MCP | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Pomoč pri programiranju** | Obravnava jo (neposredno model — brez zunanjega orodja) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Agent je ustvarjen z** | in strežen na vratih 8088 z `gpt-5.1` . Prilagojevalnik gostitelja upravlja zgodovino Responses; notranji odjemalec modela | — |

ne shranjuje še enega podvojenega prepisa. `Agent(client=client, ...)` Opomba o zasnovi
`ResponsesHostServer(agent).run()`V zgodnejših osnutkih te lekcije je bil uporabljen
večagentni potek dela

> **Razvrščanje → specializirani agenti.** . Objavljeni agent je en sam agent, ki uporablja orodja; takšnega je preprosteje uvesti in razumeti za vprašanja o uvajanju. Primer večagentne orkestracije in predaj si oglejte v lekcijah 2 in 3. `HandoffBuilder` Preizkus gostovanega agenta (Vrata CI)Uspešna uvedba gostovanega agenta dokazuje samo, da je nadzorna ravnina sprejela

## definicijo — ne dokazuje, da agent dejansko odgovarja. Manjkajoča odvisnost, (napačno usmerjanje modela ali potekla povezava lahko povzročijo, da je agent navidezno uspešen, a molči.)

V tej lekciji je priložen lahek
preizkus delovanja **, ki je hiter in poceni preveritveni korak po uvedbi** . Uporablja
dejanje GitHub AI Smoke Test za pošiljanje pozivov agentu Foundry z metodo POST prek njegove končne točke

Responses **in preverjanje vrnjenega besedila. V nekaj sekundah odkrije nedelujoče uvedbe, nazadovanje pri preverjanju pristnosti,** odmik sistemskega poziva in težave z nitenjem.
Preizkusi delovanja [niso](https://github.com/marketplace/actions/ai-smoke-test)
nadomestilo za celovita vrednotenja v **lekciji 3** — so njihovo dopolnilo. Preizkusi delovanja odgovorijo na vprašanje,
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ali je agent dosegljiv, ali se odziva in ali upošteva osnovna pričakovanja glede pozivov
vrednotenja pa odgovorijo na vprašanje,

> kako dober je odgovor **. Poceni preveritveni korak zaženite ob vsaki uvedbi.** Kaj se preizkuša
> [Katalog je shranjen v](../lesson-3-agent-evals/README.md) in preizkuša tri področja agenta ter upoštevanje pozivov in večobratno nitje:
> Preizkus *"Kaj preverja?"*;
> Agent se odzove z nepraznim besedilom, ki ustreza temi *"Področje iskanja po datotekah vrne veljaven?"*. odgovor je odvisen od podatkov

### Učno področje ponovi temo in ustvari odgovor v obliki učne poti

Programersko področje vrne odgovor v obliki kode Python [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
Odgovor se izogne izrazom, značilnim za recepte za torte; to je približek, ne vrednotenje kakovosti

| Stanje pogovora se ohrani med obrati prek | Zagon v CI |
|------|------------------|
| `reachability` | Delovni tok |
| `employee-search` | za preverjanje tečaja Foundry `200` (preverja delovanje Pythona, gradnje sprednjega dela, pakiranje uvedbe in dokumentacijo brez) |
| `learning-path` | računa Azure. Glejte |
| `coding-assistance` | Preverjanje vzorcev |
| `prompt-adherence-offtopic` | za lokalne ukaze. |
| `threading-turn-1/2` | Preizkus delovanja, povezan z Azure, je ločen: v razdelku Actions izberite `previous_response_id` |

### Foundry course validation → Run workflow

na [, izberite](../../../.github/workflows/smoke-test-hosted-agent.yml)
in ga usmerite na obstoječega agenta. Pošilja pozive, ki se zaračunajo;
ne uvede virov. [Za opravilo preizkusa delovanja konfigurirajte te](../README.md#validate-the-samples) spremenljivke
in **skrivnosti
v repozitoriju:** Vrsta `main`Ime `hosted` Vrednost
Spremenljivka

Spremenljivka **Ime uvedenega agenta** npr. **— se mora ujemati z vašo uvedbo** Skrivnost

| Federirana identiteta OIDC za | Identiteta izvajalnika potrebuje vlogo | Foundry User |
|------|------|-------|
| na ravni | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| obsega projekta Foundry | `HOSTED_AGENT_NAME` | za operacije Responses in pogovorov tega (vzorca. Ta vloga se je prej imenovala `dev-onboarding` Azure AI User) |
| ID vloge je nespremenjen. Med uvajanjem preimenovanja uporabite ID vloge: | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Zaženite lokalno `azure/login` |

Pred pošiljanjem lahko isti katalog zaženete lokalno. Pridobite žeton za podatkovno ravnino z obsegom **in usmerite izvajalnik na svojo uvedbo:** Izhodne kode: **vse uspešno,** trditev ni uspela,
napaka izvajalnika **napačen katalog**;
žeton

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Kaj je preverjeno

Preverjeno 10. decembra 2026 v začasnem projektu Microsoft Foundry z uvedbo
`https://ai.azure.com/` .

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Korak `0` Rezultat `1` počaka na indeksiranje, nato agent odgovori na vprašanja o imeniku zaposlenih `2` Izvedba v živo (Lokalni zagon gostovanega agenta: utemeljen odgovor iz imenika in odgovor s kodo / Izvedba v živo).

## Uvedba izvorne kode z možnostjo A,

, dva klica v eni seji, pri katerih se prikliče prvo sporočilo `gpt-5.1` Izvedba v živo s starejšo gradnjo razširitve

| beta.22 | in znova z različico |
|------|--------|
| `setup_vector_store.py` 1.40.2 ter | Primeri preizkusov v |
| nad uvedenim agentom | Prvi zagon je prestal 6 od 7 preizkusov, ker je agent odgovoril na zahtevo, ki ni bila povezana s temo. Navodila za obseg v |
| so bila zaostrena, ponovljeni preizkus pa je nato uspel 7 od 7 tako v obeh naborih orodij `show`, `doctor`zagotovljeni različici Microsoft Foundry | registru `azure.ai.agents` in pravicah (ustrezno) vnovič `azd` v `azure.ai.agents` 1.3.1 |
| V obeh naborih orodij `hosted-agent/tests/smoke-tests.json` z uvedenim agentom | Prvi zagon je uspel v 6 od 7 primerov, ker je agent odgovoril na zahtevo, ki ni bila povezana s temo. Navodila za obseg v `main.py` so bila zaostrena, ponovitev pa je nato uspela v 7 od 7 primerih v obeh naborih orodij |
| Preizkus zalednega okolja ChatKit z uvedenim agentom: pretočni odgovor, ponovitev pogovora po ponovnem zagonu | V živo zaženite samo s predhodno gradnjo razširitve. Frontend je bil zgrajen, ne pa preizkušen v brskalniku |
| `azd ai agent delete --force` | Zaženite v živo; agent in njegove različice so bili odstranjeni |
| Preskusi brez povezave (`hosted-agent` 2, `chatkit-server` 4), gradnja vsebnika in `/readiness` preizkus | Preskusi in gradnja vsebnika lokalno uspejo; `/readiness` vrne HTTP 200, preverjanje stanja Dockerja pa uspe. To je konfigurirano kot preverjanje CI za zahteve za združitev; prepisani potek dela v GitHubu še ni bil zagnan |

**Ni izvedeno:** Možnost B (`deploy.py` potiskanje v lastni register in registracija slike), in sicer
ročni preizkusni opravek GitHub Actions in gradnja vsebnika CI, ki gostuje v GitHubu.

## Odpravljanje težav

### Agent se ne odziva
- Preverite, ali je gostujoči agent uveden in se izvaja v Microsoft Foundry
- Preverite, ali se `HOSTED_AGENT_NAME` ujema z vašo uvedbo in ali je različica izdaje **aktivna**

### Napake v vektorski shrambi
- Preverite, ali je `VECTOR_STORE_ID` pravilno nastavljen
- Preverite, ali vektorska shramba vsebuje podatke o zaposlenih

### Napake pri preverjanju pristnosti
- Zaženite `az login` za osvežitev poverilnic
- Preverite, ali imate dostop do projekta Microsoft Foundry

## Viri

- [Gostujoči agenti Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Primeri za samostojno gostovanje OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Dejanje GitHub AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [Preizkusite agente Microsoft Foundry z GitHub Actions (spletni dnevnik)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Pregled storitve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s pozivi v storitvi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Uporaba ogrodja Microsoft Copilot s pozivnimi agenti (predogledna različica)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Napoved ogrodja Microsoft Copilot in odpornost gostujočih agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti, ki jih poganja ogrodje Microsoft Copilot v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Primerjava deklarativnih agentov in agentov po meri s pogonom v Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija ogrodja Microsoft Agent Framework s storitvijo Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Nadzor dostopa na podlagi vlog v Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Naslednji koraki

Za **namenskega testnega agenta**, zaženite `azd ai agent show --output json` v inicializirani kopiji
in pred zagonom potrdite ime `azd ai agent delete --force`. S tem izbrišete **vse različice**
in končate seje agenta. Odstranite vse testne pogovore, vektorsko shrambo
vektorsko shrambo **in ločeno naloženo izvorno datoteko** samo, če ste jih ustvarili za to vajo.
Odstranite vse slike, ki ste jih ustvarili. Namensko laboratorijsko
skupino virov izbrišite šele, ko se prepričate, da ne vsebuje nobenih skupnih projektov, modelov ali podatkov. Ustavite
lokalne strežnike in izbrišite `chatkit-server/chatkit_onboarding.db` če ne potrebujete več njegovega prepisa.

Vaš agent se izvaja v infrastrukturi, ki jo upravlja Microsoft. Če ga želite prenesti v produkcijsko okolje za podjetja —
nadzor nad tem, kje so njegovi podatki (suverenost podatkov, zasebno omrežje, lastno okolje Azure
Cosmos DB / Storage / AI Search) ter upravljanje njegovih orodij — nadaljujte na
**[Lekcija 5: Gostujoči agenti za produkcijsko okolje](../lesson-5-hosted-agents-production/README.md)**, kjer
je pojasnjena ključna razlika med **gostujočimi agenti** in **gostitelji zmogljivosti**.

Ko je agent uveden, ga lahko tudi [zaženete po urniku z rutinami](../lesson-10-routines/README.md)
(v predogledni različici) in [spremljate v produkcijskem okolju](../lesson-12-production-monitoring/README.md).
Če želite spremembe preverjati s preizkusi delovanja in vrednotenji ter nato uvesti preizkušeno različico, glejte
[Lekcija 13: CI/CD za agente](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->