# Lekcia 4: Nasadenie agenta pomocou Microsoft Foundry Hosted Agents + ChatKit

V tejto lekcii si ukážeme, ako nasadiť agenta používajúceho nástroje do Microsoft Foundry ako hostovaného agenta a vytvoriť frontend založený na ChatKit, ktorý s ním komunikuje.

## Architektúra

Hostovaný agent je **jeden `DevOnboardingAgent`** (bežiaci v `gpt-5.1`) ktorý odpovedá na otázky týkajúce sa zaškoľovania vývojárov pomocou dvoch hostovaných nástrojov: nástroja **File Search** nad vektorovým úložiskom adresára zamestnancov a nástroja **Microsoft Learn MCP** . Frontend v Reacte s ChatKit komunikuje s backendom FastAPI, ktorý volá agenta prostredníctvom rozhrania Foundry **Responses API**.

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

## Predpoklady

1. **Projekt Microsoft Foundry** v oblasti podporujúcej hostovaných agentov a používané nástroje
   (Príklad v kurze používa oblasť North Central US; overte si [aktuálnu dostupnosť](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** s overeným prihlásením (`az login`)
3. **Azure Developer CLI** (`azd`) s rozšírením Microsoft Foundry na odporúčané nasadenie
4. **Python 3.13** pre hostované prostredie (ChatKit podporuje aj Python 3.12)a **Node.js 22.12+** pre Vite
5. A `gpt-5.1` nasadenie a vektorové úložisko adresára zamestnancov **v tom istom projekte**. V prípade potreby použite [skript kurzu na nastavenie vektorového úložiska](../../../setup_vector_store.py) .
6. Rola **Foundry Project Manager** na nasadenie a príslušný prístup k modelu a nástrojom pre identitu agenta. Pozrite si [povolenia hostovaného agenta](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Rýchly začiatok

> **Prečo hostovaný agent?** Agent s promptom umožňuje službe Foundry spúšťať konfiguráciu modelu, pokynov
> a podporovaných nástrojov; hostovaný agent spúšťa váš vlastný kód a framework.
> V tomto kurze si ponechávame kontrolu nad orchestráciou Microsoft Agent Framework, závislosťami a budúcimi
> odovzdaniami riadenia, zatiaľ čo Foundry spravuje hostovanie.
> Nasadenie nižšie začína jedným agentom na zaškoľovanie, ktorý používa nástroje, nie úplným viacerými agentmi tvoreným
> pracovným postupom z lekcií 2 – 3.
> Pred výberom runtime prostredia pre vlastný scenár si znova pozrite [Výber typu agenta v lekcii 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> .

### 1. Nastavenie premenných prostredia

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Nasadenie hostovaného agenta

**Možnosť A: Nasadenie zdrojového kódu pomocou `azd` (odporúčané; Docker ani register nie sú potrebné).** Začnite v
`lesson-4-agentdeployment`. Manifest používa existujúci projekt a model; na spustenie tejto ukážky nezriaďujte
nový projekt len kvôli nej. Pri použití `azd` 1.40.2 a `azure.ai.agents` 1.3.1
rozšírenia sa pri neinteraktívnej príprave prostredia Python predvolene použije nasadenie kódu. Šablóna ho tu
už vyberá: `codeConfiguration` určuje Python 3.13 a `main.py`. `azd deploy` nahráva
zdrojový kód na vzdialené zostavenie; nevytvára **sa** súbor Dockerfile vedľa neho. Služba vylúči
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) virtuálne prostredie, `.env` súbory
a ďalšie lokálne artefakty z nahrávania. Nasadenia a vyvolania môžu byť spoplatnené.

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

Použite nový cieľový adresár pre `init`; ďalšie `azd` príkazy spúšťajte a zmeny agenta robte v tejto
inicializovanej kópii. Použite ID prostriedku projektu **zdroja** pre `--project-id`, nie jeho koncový bod HTTPS API.
Nasadenie načíta `azd` prostredie, **nie** lekciu `.env`. Foundry vloží hodnoty modelu a vektorového úložiska z manifestu. Počkajte, kým sa pri vašej verzii zobrazí stav `FOUNDRY_PROJECT_ENDPOINT`;
;
**aktívna**, potom v lekcii nastavte `HOSTED_AGENT_NAME` na `.env` názov nasadeného agenta **z**
. Použitím názvu agenta niekoho iného by ste vytvorili jeho ďalšiu verziu. `show`Informácie o kontrole koncového bodu, súborov relácie a denníkov nájdete v časti
Prevádzka nasadeného hostovaného [agenta
Pozrite si](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
hostovanie pomocou Agent Framework [Možnosť B: Registrácia vlastného kontajnera Linux](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Použite existujúci register. Potrebujete prístup na nahrávanie.** a spravovaná identita projektu Foundry potrebuje rolu
AcrPull **alebo** (Container Registry Repository **Reader
v registri s povoleným ABAC** . Pozrite si)požiadavky a povolenia kontajnera [Nastavte](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
v lekcii `IMAGE_URI` na prihlasovací server registra, úložisko a jedinečnú značku. `.env` Z
Foundry automaticky zriaďuje každú zaregistrovanú verziu. Voliteľný `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Bicep pre register [vytvára iba ACR a skupinu prostriedkov; nekonfiguruje Foundry ani nepriraďuje roly registra.](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
3. Spustenie backendu ChatKit

### V

novom termináli v koreňovom adresári úložiska **Server načíta**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

. Navštívte `../.env`a overte pripravenosť lokálneho prostredia `http://127.0.0.1:8001/health` bez volania Foundry. Používa identitu vývojára a predvolené vydanie pomenovaného agenta
pri odoslaní správy. ChatKit uchováva vlastný lokálny prepis v SQLite a odosiela posledné správy
pri každom ťahu.
4. Spustenie frontendu ChatKit

### V ďalšom

novom termináli v koreňovom adresári úložiska **Otvorte**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

. Vite presmerováva požiadavky `http://localhost:3000`na `/chatkit` ; ak zmeníte `127.0.0.1:8001`port backendu, pri spúšťaní Vite nastavte
. Oba servery sú `BACKEND_URL` lokálne ukážky pre jedného používateľa **Proxy ani backend nesprístupňujte ostatným používateľom. Produkčné nasadenie vyžaduje overovanie, kontext úložiska špecifický pre používateľa,**.
trasu rovnakého pôvodu
a zaregistrovaný verejný `/chatkit` pri zostavovaní frontendu. Prehliadač potrebuje aj prístup k CDN OpenAI ChatKit. `VITE_CHATKIT_API_DOMAIN_KEY`
5. Testovanie aplikácie

### Otvorte

v prehliadači a vyskúšajte tieto otázky: `http://localhost:3000` Vyhľadávanie zamestnancov

**„Som tu nový:**
- Pracoval už niekto v spoločnosti Microsoft?“! „Kto má skúsenosti s Azure Functions?“
- Vzdelávacie zdroje

**„Vytvor vzdelávaciu cestu pre Kubernetes“:**
- „Aké certifikácie by som mal získať v oblasti cloudovej architektúry?“
- Pomoc s programovaním

**„Pomôž mi napísať kód v Pythone na pripojenie k CosmosDB“:**
- „Ukáž mi, ako vytvoriť Azure Function“
- Otázky využívajúce dva nástroje

**„Začínam ako cloudový inžinier. S kým by som sa mal spojiť a čo by som sa mal naučiť?“:**
- Štruktúra projektu

## Agent a jeho nástroje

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

## Hostovaný agent je

jeden agent **, definovaný v** (`DevOnboardingAgent`ktorý pokrýva tri oblasti zaškoľovania. Namiesto orchestrácie samostatných podagentov sprístupňuje jednotlivé funkcie ako nástroje `hosted-agent/main.py`) alebo sa spolieha priamo na model (Schopnosť):

| Ako sa spracúva | Nástroj | Vyhľadávanie zamestnancov a nadväzovanie kontaktov |
|-----------|------------------|------|
| **Hostovaný nástroj File Search vo Foundry nad vektorovým úložiskom adresára zamestnancov** | Vzdelávanie a školenia | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Server Microsoft Learn MCP** | hostovaný nástroj MCP (Pomoc s programovaním) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Spracúva** | priamo `gpt-5.1` model — bez externého nástroja | — |

Agent sa vytvorí pomocou `Agent(client=client, ...)` a obsluhuje na porte 8088 pomocou
`ResponsesHostServer(agent).run()`. Adaptér hostiteľa spracúva históriu Responses; vnútorný klient modelu
neukladá duplicitný prepis konverzácie.

> **Poznámka k návrhu.** Skoršie návrhy tejto lekcie používali `HandoffBuilder` pracovný postup s viacerými agentmi (Triedenie → špecialisti). Dodávaný agent je jediný agent používajúci nástroje, čo zjednodušuje nasadenie a uvažovanie o ňom pri otázkach a odpovediach súvisiacich so zaškoľovaním. Príklad orchestrácie viacerých agentov a odovzdávania riadenia nájdete v lekciách 2 a 3.

## Základný test hostovaného agenta (Brána CI)

Úspešné nasadenie hostovaného agenta dokazuje iba to, že riadiaca rovina prijala
definíciu — **nedokazuje** však, že agent skutočne odpovedá. Chýbajúca závislosť,
nesprávne smerovanie modelu alebo neplatné pripojenie môžu spôsobiť, že agent bude navonok v poriadku, ale nebude reagovať.

Táto lekcia obsahuje jednoduchý **základný test** slúžiaci ako rýchla a lacná kontrola po nasadení
. Používa akciu GitHub [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
na odosielanie požiadaviek POST s promptmi agentovi na koncový bod Foundry **Responses** a kontrolu vráteného textu. V priebehu niekoľkých sekúnd odhalí chybné nasadenia, regresie overovania,
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
odchýlky v systémovom prompte a problémy s vláknami.
Základné testy

> nenahrádzajú **úplné vyhodnotenia v** lekcii 3
> [— dopĺňajú ich. Základné testy odpovedajú na otázku:](../lesson-3-agent-evals/README.md) je agent dostupný, odpovedá a dodržiava základné očakávania týkajúce sa promptu
> ; *"vyhodnotenia odpovedajú na otázku?"*;
> aká kvalitná je odpoveď *". Lacnú kontrolu spúšťajte pri každom nasadení.?"*. Čo sa testuje

### Katalóg sa nachádza v

a overuje tri oblasti agenta, dodržiavanie promptu a prácu s viacerými ťahmi konverzácie: [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
Test

| Čo overuje | Agent odpovedá neprázdnym textom, ktorý sa týka témy |
|------|------------------|
| `reachability` | Oblasť vyhľadávania v súboroch vracia platnú odpoveď |
| `employee-search` | odpoveď závisí od údajov `200` (Oblasť vzdelávania zopakuje tému a vytvorí odpoveď vo forme vzdelávacej cesty) |
| `learning-path` | Oblasť programovania vracia odpoveď v Pythone v podobe kódu |
| `coding-assistance` | Odpoveď sa vyhýba konkrétnym výrazom súvisiacim s receptami na koláče; ide o náhradný ukazovateľ, nie o vyhodnotenie kvality |
| `prompt-adherence-offtopic` | Stav konverzácie sa uchováva medzi ťahmi prostredníctvom |
| `threading-turn-1/2` | Spustenie v CI `previous_response_id` |

### Pracovný postup

validácie kurzu Foundry [kontroluje správanie Pythonu, zostavenie frontendu, balenie nasadenia a dokumentáciu bez účtu Azure. Pozrite si](../../../.github/workflows/smoke-test-hosted-agent.yml)
Validácia ukážok
s lokálnymi príkazmi. [Test základných funkcií pripojený k Azure je samostatný: v časti Actions vyberte](../README.md#validate-the-samples) Foundry course validation → Run
workflow **v
, vyberte** a zadajte existujúceho agenta. Odosielajú sa spoplatnené prompty; `main`prostriedky sa nenasadzujú. `hosted` Nastavte tieto
premenné

a **tajné údaje** úložiska pre úlohu základného testu: **Typ** Názov

| Hodnota | Premenná | Premenná |
|------|------|-------|
| Názov nasadeného agenta | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| napr. | `HOSTED_AGENT_NAME` | — musí zodpovedať vášmu nasadeniu (Tajný údaj `dev-onboarding` Federovaná identita OIDC pre) |
| Identita spúšťača potrebuje rolu | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Foundry User `azure/login` |

na úrovni rozsahu **projektu Foundry** pre operácie Responses a conversation tejto **ukážky. Táto rola sa predtým volala** Azure AI User
jej ID roly zostáva nezmenené. Počas premenovávania použite ID roly: **Lokálne spustenie**;
Pred odoslaním zmien môžete spustiť rovnaký katalóg. Získajte token dátovej roviny s rozsahom

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### a nasmerujte spúšťač na svoje nasadenie:

Návratové kódy:
`https://ai.azure.com/` všetky testy prešli,

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

assertion zlyhal, `0` chyba spúšťača `1` chybný katalóg `2` token (Čo sa overuje / Overené 10. decembra 2026 v dočasnom projekte Microsoft Foundry s nasadením).

## .

Krok `gpt-5.1` Výsledok

| čaká na indexovanie a potom agent odpovedá na otázky o adresári zamestnancov | Spustenie naživo |
|------|--------|
| `setup_vector_store.py` Lokálne spustenie hostovaného agenta: odpoveď podložená údajmi z adresára a odpoveď s kódom | Spustenie naživo |
| Nasadenie zdrojového kódu, možnosť A, | , dve vyvolania v jednej relácii, pričom druhé si vybaví prvý ťah |
| Spustenie naživo so staršou zostavou rozšírenia `show`, `doctor`beta.22 | a znova s `azure.ai.agents` 1.40.2 a (Prípady základných testov v) nad nasadeným agentom `azd` Prvé spustenie prešlo 6 zo 7 testov, pretože agent odpovedal na požiadavku mimo témy. Pokyny týkajúce sa rozsahu v `azure.ai.agents` 1.3.1 |
| boli spresnené a opakovaný test potom prešiel so 7 zo 7 v oboch nástrojoch `hosted-agent/tests/smoke-tests.json` Backend ChatKit s nasadeným agentom: streamovaná odpoveď, prehratie konverzácie po reštarte | Spustenie naživo iba so staršou zostavou rozšírenia. Frontend sa zostavil, ale neovládal sa cez prehliadač `main.py` Spustenie naživo; agent a jeho verzie boli odstránené |
| Výsledok | Názov |
| `azd ai agent delete --force` | agent a jeho verzie boli odstránené |
| Offline testy (`hosted-agent` 2, `chatkit-server` 4), zostavenie kontajnera a `/readiness` kontrola dostupnosti | Testy a zostavenie kontajnera prechádzajú lokálne; `/readiness` vracia HTTP 200 a kontrola stavu Dockeru prechádza. Tieto kontroly sú nakonfigurované ako kontroly CI pri žiadostiach o zlúčenie; prepísaný pracovný postup ešte na GitHube neprebehol |

**Nespustené:** Možnosť B (`deploy.py` nahratie do vlastného registra a registrácia obrazu), ako aj
manuálna testovacia úloha GitHub Actions a zostavenie kontajnera v CI hostovanom na GitHube.

## Riešenie problémov

### Agent neodpovedá
- Overte, či je hostovaný agent nasadený a spustený v Microsoft Foundry
- Skontrolujte, či sa `HOSTED_AGENT_NAME` zhoduje s vaším nasadením a či je verzia vydania **aktívna**

### Chyby vektorového úložiska
- Uistite sa, že `VECTOR_STORE_ID` je správne nastavené
- Overte, či vektorové úložisko obsahuje údaje o zamestnancoch

### Chyby overovania
- Spustite `az login` na obnovenie poverení
- Uistite sa, že máte prístup k projektu Microsoft Foundry

## Zdroje

- [Hostovaní agenti Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Príklady samostatne hostovaného OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Akcia GitHub na testovanie AI](https://github.com/marketplace/actions/ai-smoke-test)
- [Testovanie agentov Microsoft Foundry pomocou GitHub Actions (blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Prehľad služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s promptmi v službe Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Používanie nástroja Microsoft Copilot harness s agentmi s promptmi (ukážka)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámenie nástroja Microsoft Copilot harness a odolnosť hostovaných agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívajúci nástroj Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnanie deklaratívnych agentov a agentov s vlastným modulom pre Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrácia Microsoft Agent Framework so službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Riadenie prístupu na základe rolí v Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Ďalšie kroky

Pre **vyhradeného testovacieho agenta**, spustite `azd ai agent show --output json` v inicializovanej kópii
a pred spustením potvrďte jeho názov `azd ai agent delete --force`. Tým sa odstránia **všetky verzie**
a ukončia relácie agenta. Odstráňte všetky testovacie konverzácie a údaje adresára zamestnancov uložené vo
vektorovom úložisku **a jeho samostatne nahraný zdrojový súbor** iba ak ste ich vytvorili na účely tohto cvičenia.
Odstráňte všetky vytvorené obrázky. Vyhradenú laboratórnu
skupinu prostriedkov odstráňte až po overení, že neobsahuje žiadne zdieľané projekty, modely ani údaje. Zastavte
lokálne servery a odstráňte `chatkit-server/chatkit_onboarding.db` ak už nepotrebujete jeho prepis.

Váš agent beží na infraštruktúre spravovanej spoločnosťou Microsoft. Ak ho chcete nasadiť do podnikového produkčného prostredia —
získať kontrolu nad tým, kde sa nachádzajú jeho údaje (suverenita údajov, súkromné siete, používanie vlastných služieb Azure
Cosmos DB / Storage / AI Search) a riadenie jeho nástrojov — pokračujte na
**[Lekcia 5: Produkční hostovaní agenti](../lesson-5-hosted-agents-production/README.md)**, ktorá
vysvetľuje zásadný rozdiel medzi **hostovanými agentmi** a **hostiteľmi schopností**.

Po nasadení agenta ho môžete aj [spúšťať podľa plánu pomocou rutín](../lesson-10-routines/README.md)
(ukážka) a [monitorovať v produkčnom prostredí](../lesson-12-production-monitoring/README.md).
Ak chcete zmeny podmieniť úspešným testovaním a vyhodnocovaním a potom nasadiť otestovanú verziu, pozrite si
[Lekciu 13: CI/CD pre agentov.](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->