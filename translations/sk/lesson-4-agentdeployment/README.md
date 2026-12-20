# Lekcia 4: Nasadenie agenta pomocou Microsoft Foundry Hosted Agents + ChatKit

Táto lekcia ukazuje, ako nasadiť agenta využívajúceho nástroje do Microsoft Foundry ako hosťovaného agenta a vytvoriť frontend založený na ChatKit na interakciu s ním.

## Architektúra

Hosťovaný agent je **jediný `DevOnboardingAgent`** (bežiaci na `gpt-5.1`) ktorý odpovedá na otázky týkajúce sa zaškoľovania vývojárov pomocou dvoch hosťovaných nástrojov: nástroja **File Search** nad vektorovým úložiskom adresára zamestnancov a nástroja **Microsoft Learn MCP** . Frontend React ChatKit komunikuje s backendom FastAPI, ktorý volá agenta cez Foundry **Responses API**.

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

1. **Projekt Microsoft Foundry** v oblasti podporujúcej hosťovaných agentov a používané nástroje
   (V kurze sa používa príklad North Central US; overte si [aktuálnu dostupnosť](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** s overeným prihlásením (`az login`)
3. **Azure Developer CLI** (`azd`) s rozšírením Microsoft Foundry pre odporúčané nasadenie
4. **Python 3.13** pre hosťované runtime prostredie (ChatKit podporuje aj Python 3.12)a **Node.js 22.12+** pre Vite
5. A `gpt-5.1` nasadenie a vektorové úložisko adresára zamestnancov **v tom istom projekte**. V prípade potreby použite [skript kurzu na nastavenie vektorového úložiska](../../../setup_vector_store.py) .
6. Rola **Foundry Project Manager** na nasadenie a príslušný prístup agenta k modelom a nástrojom. Pozrite si [povolenia hosťovaného agenta](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Rýchly začiatok

> **Prečo hosťovaný agent?** Agent s výzvou umožňuje Foundry spustiť konfiguráciu modelu, pokynov
> a podporovaných nástrojov; hosťovaný agent spúšťa váš vlastný kód a framework.
> V tomto kurze si ponecháte zodpovednosť za orchestráciu Microsoft Agent Framework, závislosti a budúce
> odovzdávanie riadenia, zatiaľ čo Foundry spravuje hosting.
> Nasadenie nižšie začína jediným agentom na zaškoľovanie, ktorý používa nástroje, nie úplným viacerými agentmi tvoreným
> pracovným postupom z lekcií 2–3.
> Pred výberom runtime prostredia pre svoj vlastný scenár si pozrite [Výber typu agenta v lekcii 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> .

### 1. Nastavenie premenných prostredia

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Nasadenie hosťovaného agenta

**Možnosť A: Nasadenie zdrojového kódu pomocou `azd` (odporúčané; nevyžaduje Docker ani register).** Začnite v
`lesson-4-agentdeployment`. Manifest používa existujúci projekt a model; nevytvárajte
nový projekt len kvôli spusteniu tejto ukážky. Pri použití `azd` 1.40.2 a rozšírenia `azure.ai.agents` 1.3.1
sa pri neinteraktívnej šablóne Python predvolene používa nasadenie kódu. Tu ho už šablóna
vyberá: `codeConfiguration` určuje Python 3.13 a `main.py`. `azd deploy` nahráva
zdrojový kód na vzdialené zostavenie; nevytvára **sa** súbor Dockerfile vedľa neho. Služba
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) vylúči virtuálne prostredie, súbory `.env` a
ďalšie lokálne artefakty z nahrávania. Za nasadenia a volania môžu byť účtované poplatky.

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

Pre `init`použite nový cieľový adresár; nasledujúce `azd` príkazy spúšťajte a zmeny agenta vykonávajte v tejto
inicializovanej kópii. Pre projekt použite **ID prostriedku** pre `--project-id`, nie jeho koncový bod HTTPS API.
Nasadenie načíta `azd` prostredie, **nie** prostredie z lekcie `.env`. Foundry vloží `FOUNDRY_PROJECT_ENDPOINT`;
hodnoty modelu a vektorového úložiska uvedené v manifeste. Počkajte, kým sa pri vašej verzii zobrazí stav
**aktívna**, a potom v lekcii nastavte `HOSTED_AGENT_NAME` na `.env` názov nasadeného agenta **z**
. Opätovné použitie názvu agenta niekoho iného by vytvorilo verziu jeho agenta. `show`Ak chcete skontrolovať koncový bod, súbory relácie a denníky, pozrite si
Prevádzka nasadeného hosťovaného [agenta
Pozrite si](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
hosting s Agent Framework [Možnosť B: Registrácia vlastného kontajnera Linux](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Použite existujúci register. Potrebujete oprávnenie na odosielanie.** a spravovaná identita projektu Foundry potrebuje rolu
AcrPull **alebo** (Container Registry Repository **Reader
v registri s povoleným ABAC** . Pozrite si)požiadavky na kontajner a povolenia [V lekcii nastavte](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
na prihlasovací server registra, úložisko a jedinečnú značku. `IMAGE_URI` Z adresára `.env` Foundry automaticky zriaďuje každú zaregistrovanú verziu. Voliteľný
Bicep pre register `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

vytvorí iba ACR a skupinu prostriedkov; nekonfiguruje Foundry ani nepriraďuje roly registra. [3. Spustenie backendu ChatKit](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
V

### novom termináli v koreňovom adresári úložiska

Server načíta **. Navštívte**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

a skontrolujte pripravenosť lokálneho prostredia `../.env`bez volania Foundry. Pri odoslaní správy použije vašu identitu vývojára a predvolené vydanie pomenovaného agenta `http://127.0.0.1:8001/health` . ChatKit uchováva vlastný lokálny prepis v SQLite a pri každom ťahu odosiela posledné správy.
4. Spustenie frontendu ChatKit
V ďalšom
novom termináli v koreňovom adresári úložiska

### Otvorte

. Vite presmeruje **na**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

; ak zmeníte port `http://localhost:3000`backendu, pri spúšťaní Vite nastavte `/chatkit` . Oba servery sú `127.0.0.1:8001`lokálne ukážky pre jedného používateľa
Backend prijíma `BACKEND_URL` požiadavky iba z presného pôvodu prehliadača **s typom obsahu**.
. Požiadavky bez hlavičky `/chatkit` , s iným pôvodom alebo s chýbajúcim pôvodom sa odmietajú vrátane volaní API z príkazového riadka bez pôvodu.
`http://localhost:3000` Tieto kontroly požiadaviek prehliadača nie sú overovaním identity. `application/json` Proxy ani backend nesprístupňujte iným používateľom. Produkčné nasadenie potrebuje overovanie identity, kontext úložiska špecifický pre používateľa, trasu
`null`na tom istom pôvode
a zaregistrovaný verejný
pri zostavovaní frontendu. Prehliadač musí mať tiež prístup k CDN OpenAI ChatKit.
5. Testovanie aplikácie `/chatkit` Otvorte `VITE_CHATKIT_API_DOMAIN_KEY`
v prehliadači a vyskúšajte tieto otázky:

### Vyhľadávanie zamestnancov

„Som tu nový `http://localhost:3000` Pracoval už niekto v spoločnosti Microsoft?“

**„Kto má skúsenosti s Azure Functions?“:**
- Vzdelávacie zdroje! „Vytvor vzdelávaciu cestu pre Kubernetes“
- „Aké certifikácie by som mal absolvovať v oblasti cloudovej architektúry?“

**Pomoc s programovaním:**
- „Pomôž mi napísať kód v Pythone na pripojenie k CosmosDB“
- „Ukáž mi, ako vytvoriť Azure Function“

**Otázky zahŕňajúce dva nástroje:**
- „Začínam ako cloudový inžinier. S kým by som sa mal spojiť a čo by som sa mal naučiť?“
- Štruktúra projektu

**Agent a jeho nástroje:**
- Hosťovaný agent je

## jeden agent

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

## , definovaný v

, ktorý pokrýva tri oblasti zaškoľovania. Namiesto orchestrácie samostatných podagentov sprístupňuje každú schopnosť ako nástroj **alebo sa spolieha priamo na model** (`DevOnboardingAgent`Schopnosť `hosted-agent/main.py`) Spôsob spracovania (Nástroj):

| Vyhľadávanie zamestnancov a nadväzovanie kontaktov | Hosťovaný nástroj File Search vo Foundry nad vektorovým úložiskom adresára zamestnancov | Vzdelávanie a školenia |
|-----------|------------------|------|
| **Server Microsoft Learn MCP** | hosťovaný nástroj MCP | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Pomoc s programovaním** | Zabezpečuje (priamo model — bez externého nástroja) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Agent sa vytvára pomocou** | a obsluhuje na porte 8088 pomocou `gpt-5.1` . Adaptér hostiteľa spracováva históriu Responses; vnútorný klient modelu | — |

neukladá aj duplicitný prepis. `Agent(client=client, ...)` Agent bol vytvorený ako
`ResponsesHostServer(agent).run()`a obsluhuje sa na porte 8088 pomocou
. Adaptér hostiteľa spracováva históriu Responses; vnútorný klient modelu

> **neukladá aj duplicitný prepis..** Poznámka k návrhu `HandoffBuilder` V starších návrhoch tejto lekcie sa používal (pracovný postup s viacerými agentmi)Triedenie → špecialisti

## . Dodávaný agent používa nástroje ako jediný agent, čo sa pri otázkach súvisiacich so zaškoľovaním jednoduchšie nasadzuje a vysvetľuje. Príklad orchestrácie viacerých agentov a odovzdávania riadenia nájdete v lekciách 2 a 3. (Testovanie hosťovaného agenta)

Kontrola CI
Úspešné nasadenie hosťovaného agenta dokazuje iba to, že riadiaca rovina prijala jeho **definíciu — nedokazuje** skutočnú schopnosť agenta odpovedať. Chýbajúca závislosť,
nesprávne smerovanie modelu alebo neplatné pripojenie môžu viesť k tomu, že agent bude označený ako aktívny, ale nebude odpovedať.

Táto lekcia obsahuje jednoduchý **test funkčnosti** ktorý slúži ako rýchla a lacná kontrola po nasadení. Používa akciu GitHub
AI Smoke Test [na odoslanie výziev metódou POST na koncový bod Foundry](https://github.com/marketplace/actions/ai-smoke-test)
Responses **a overenie vráteného textu. V priebehu niekoľkých sekúnd odhalí nefunkčné nasadenia, regresie overovania identity,** zmeny systémovej výzvy a problémy s vláknami konverzácie.
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
Testy funkčnosti
nenahrádzajú

> úplné vyhodnotenia z **lekcie 3** — dopĺňajú ich. Testy funkčnosti
> [odpovedajú na otázku](../lesson-3-agent-evals/README.md) či je agent dostupný, odpovedá a dodržiava základné očakávania týkajúce sa výziev
> a vyhodnotenia odpovedajú na otázku *"aká kvalitná je odpoveď?"*;
> Lacnú kontrolu spúšťajte pri každom nasadení. *"Čo sa testuje?"*. Katalóg sa nachádza v

### a testuje tri oblasti agenta, ako aj dodržiavanie výziev a spracovanie viacerých ťahov konverzácie:

Test [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
Čo overuje

| Agent odpovedá neprázdnym textom, ktorý sa týka témy | Doména vyhľadávania v súboroch vracia zmysluplnú odpoveď |
|------|------------------|
| `reachability` | odpoveď závisí od údajov |
| `employee-search` | Doména vzdelávania zopakuje tému a vytvorí odpoveď v podobe vzdelávacej cesty `200` (Doména programovania vracia odpoveď v podobe kódu v Pythone) |
| `learning-path` | Odpoveď neobsahuje konkrétne výrazy súvisiace s receptom na tortu; ide o náhradnú kontrolu, nie o vyhodnotenie kvality |
| `coding-assistance` | Stav konverzácie sa zachováva medzi ťahmi pomocou |
| `prompt-adherence-offtopic` | Spustenie v CI |
| `threading-turn-1/2` | Pracovný postup `previous_response_id` |

### validácie kurzu Foundry

kontroluje správanie Pythonu, zostavenie frontendu, balenie nasadenia a dokumentáciu bez účtu Azure. Pozrite si [Overenie ukážok](../../../.github/workflows/smoke-test-hosted-agent.yml)
s lokálnymi príkazmi.
Test funkčnosti pripojený k Azure je samostatný: v časti Actions vyberte [Foundry course validation → Spustiť](../README.md#validate-the-samples) pracovný postup
na **, vyberte
a zadajte existujúceho agenta. Odosielajú sa spoplatnené výzvy;** prostriedky sa nenasadzujú. `main`Nastavte tieto `hosted` premenné
a

tajné kľúče **úložiska pre úlohu testovania funkčnosti:** Typ **Názov** Hodnota

| Premenná | Premenná | Názov nasadeného agenta |
|------|------|-------|
| napr. | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| — musí zodpovedať vášmu nasadeniu | `HOSTED_AGENT_NAME` | Tajný kľúč (Federovaná identita OIDC pre `dev-onboarding` Identita spúšťača potrebuje rolu) |
| Foundry User | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | na úrovni rozsahu `azure/login` |

projektu Foundry **pre operácie Responses a konverzácie tejto** ukážky. Táto rola sa predtým nazývala **Azure AI User** jej ID roly sa nezmenilo. Počas postupného premenovania používajte ID roly:
Lokálne spustenie **Pred odoslaním môžete spustiť rovnaký katalóg. Získajte token pre dátovú rovinu s rozsahom**;
a nasmerujte spúšťač na svoje nasadenie:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Kódy ukončenia:

všetky testy prešli,
`https://ai.azure.com/` assertion zlyhalo,

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

chyba spúšťača `0` neplatný katalóg `1` token `2` Čo sa overuje (Overené 10. decembra 2026 voči dočasnému projektu Microsoft Foundry s nasadením / .).

## Krok

Výsledok `gpt-5.1` čaká na indexovanie a potom agent odpovedá na otázky o adresári zamestnancov

| Spustiť naživo | Hosťovaný agent spustený lokálne: odpoveď adresára podložená údajmi a odpoveď s kódom |
|------|--------|
| `setup_vector_store.py` Spustiť naživo | Nasadenie zdrojového kódu, možnosť A, |
| , dve volania v jednej relácii, ktoré si vybavia prvý ťah | Spustiť naživo s predchádzajúcou zostavou rozšírenia |
| rozšírenie `show`, `doctor`beta.22 | a znova s `azure.ai.agents` 1.40.2 a (Prípady testovania funkčnosti v) voči nasadenému agentovi `azd` Prvé spustenie prešlo 6 zo 7 testov, pretože agent odpovedal na otázku mimo témy. Pokyny týkajúce sa rozsahu v `azure.ai.agents` 1.3.1 |
| boli sprísnené a následné spustenie potom prešlo všetkými 7 testami v oboch reťazcoch nástrojov `hosted-agent/tests/smoke-tests.json` Prvé spustenie prešlo 6 zo 7 testov, pretože agent odpovedal na otázku mimo témy. Pokyny týkajúce sa rozsahu v | boli sprísnené `main.py` a opakované spustenie potom prešlo 7 zo 7 testov v oboch reťazcoch nástrojov |
| Backend ChatKitu voči nasadenému agentovi: streamovaná odpoveď, obnovenie konverzácie po reštarte | Živé spustenie iba s predchádzajúcou zostavou rozšírenia. Frontend bol zostavený, ale nebol testovaný v prehliadači |
| `azd ai agent delete --force` | Živé spustenie; agent a jeho verzie boli odstránené |
| Offline testy (`hosted-agent` 2, `chatkit-server` 4), zostavenie kontajnera a `/readiness` sonda | Testy a zostavenie kontajnera prechádzajú lokálne; `/readiness` vracia HTTP 200 a kontrola stavu Dockeru prechádza. Sú nakonfigurované ako kontroly CI pri požiadavkách na zlúčenie; prepísaný pracovný postup ešte nebol spustený na GitHube |

**Nespustené:** Možnosť B (`deploy.py` nahranie do vlastného registra a registrácia obrazu), ako aj
manuálna úloha smoke testu v GitHub Actions a zostavenie kontajnera v CI hostovanom na GitHube.

## Riešenie problémov

### Agent neodpovedá
- Overte, či je hostovaný agent nasadený a spustený v Microsoft Foundry
- Skontrolujte, či `HOSTED_AGENT_NAME` zodpovedá vášmu nasadeniu a či je verzia vydania **aktívna**

### Chyby vektorového úložiska
- Uistite sa, že `VECTOR_STORE_ID` je správne nastavené
- Overte, či vektorové úložisko obsahuje údaje o zamestnancoch

### Chyby overovania
- Spustite `az login` na obnovenie poverení
- Uistite sa, že máte prístup k projektu Microsoft Foundry

## Zdroje

- [Hostovaní agenti Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Príklady vlastného hostovania OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Akcia GitHub AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [Testovanie agentov Microsoft Foundry pomocou GitHub Actions (blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Prehľad služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s promptmi v službe Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Používanie nástroja Microsoft Copilot harness s agentmi s promptmi (ukážka)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámenie o Microsoft Copilot harness a odolnosti hostovaných agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívajúci Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnanie deklaratívnych agentov a agentov s vlastným mechanizmom pre Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrácia Microsoft Agent Framework so službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Riadenie prístupu na základe rolí v Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Ďalšie kroky

Pre **vyhradeného testovacieho agenta**, spustite `azd ai agent show --output json` v inicializovanej kópii
a pred spustením potvrďte názov `azd ai agent delete --force`. Tým sa odstránia **všetky verzie**
a ukončia sa relácie agenta. Odstráňte všetky testovacie konverzácie a úložisko vektorov adresára zamestnancov –
vektorové úložisko **a jeho samostatne nahraný zdrojový súbor** iba ak ste ich vytvorili na účely tohto cvičenia.
Odstráňte všetky obrazy, ktoré ste vytvorili. Vyhradenú laboratórnu
skupinu prostriedkov odstráňte až po potvrdení, že neobsahuje žiadne zdieľané projekty, modely ani údaje. Zastavte
lokálne servery a odstráňte `chatkit-server/chatkit_onboarding.db` ak už nepotrebujete jeho prepis.

Váš agent beží na infraštruktúre spravovanej spoločnosťou Microsoft. Ak ho chcete nasadiť do podnikového produkčného prostredia —
a určovať, kde sa nachádzajú jeho údaje (suverenita údajov, súkromná sieťová komunikácia, vlastné Azure
Cosmos DB / Storage / AI Search) a riadenie jeho nástrojov — pokračujte na
**[Lekcia 5: Hostovaní agenti v produkčnom prostredí](../lesson-5-hosted-agents-production/README.md)**, kde sa
vysvetľuje zásadný rozdiel medzi **Hosted Agents** a **Capability Hosts**.

Po nasadení agenta ho môžete tiež [spúšťať podľa plánu pomocou rutín](../lesson-10-routines/README.md)
(ukážka) a [monitorovať v produkčnom prostredí](../lesson-12-production-monitoring/README.md).
Informácie o tom, ako pomocou smoke testov a vyhodnocovaní kontrolovať zmeny a následne nasadiť otestovanú verziu, nájdete v
[Lekcii 13: CI/CD pre agentov](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->