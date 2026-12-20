# Lekce 4: Nasazení agenta pomocí Microsoft Foundry Hosted Agents + ChatKit

Tato lekce ukazuje, jak nasadit agenta využívajícího nástroje do Microsoft Foundry jako hostovaného agenta a vytvořit frontend založený na ChatKit, který s ním komunikuje.

## Architektura

Hostovaný agent je **samostatný `DevOnboardingAgent`** (běžící na `gpt-5.1`) a odpovídá na otázky týkající se nástupu vývojářů do firmy pomocí dvou hostovaných nástrojů: nástroje **File Search** nad vektorovým úložištěm adresáře zaměstnanců a nástroje **Microsoft Learn MCP** . Frontend v Reactu používající ChatKit komunikuje s backendem FastAPI, který volá agenta prostřednictvím rozhraní Foundry **Responses API**.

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

## Předpoklady

1. **Projekt Microsoft Foundry** v oblasti, která podporuje hostované agenty a nástroje, které používáte
   (Příkladem kurzu je North Central US; ověřte si [aktuální dostupnost](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** s ověřenou identitou (`az login`)
3. **Azure Developer CLI** (`azd`) s rozšířením Microsoft Foundry pro doporučené nasazení
4. **Python 3.13** pro hostované běhové prostředí (ChatKit podporuje také Python 3.12)a **Node.js 22.12+** pro Vite
5. Nasazení `gpt-5.1` a vektorové úložiště adresáře zaměstnanců **ve stejném projektu**. V případě potřeby použijte [skript kurzu pro nastavení vektorového úložiště](../../../setup_vector_store.py) .
6. Role **Foundry Project Manager** k nasazení a odpovídající přístup k modelu a nástrojům pro identitu agenta. Viz [oprávnění hostovaného agenta](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Rychlý start

> **Proč hostovaný agent?** Agent s výzvou umožňuje Foundry spouštět konfiguraci modelu, pokynů
> a podporovaných nástrojů; hostovaný agent spouští váš vlastní kód a framework.
> V tomto kurzu zůstává orchestrace Microsoft Agent Framework, závislosti i budoucí
> předávání řízení pod vaší správou, zatímco Foundry zajišťuje hostování.
> Níže uvedené nasazení začíná jedním agentem pro nástup zaměstnanců, který používá nástroje, nikoli úplným víceagentovým
> workflow z lekcí 2–3.
> Před výběrem běhového prostředí pro vlastní scénář se vraťte k části [Výběr typu agenta v lekci 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> .

### 1. Nastavení proměnných prostředí

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Nasazení hostovaného agenta

**Možnost A: Nasazení zdrojového kódu pomocí `azd` (doporučeno; není potřeba Docker ani registr).** Začněte v
`lesson-4-agentdeployment`. Manifest používá existující projekt a model; kvůli spuštění tohoto příkladu nezřizujte
nový projekt. S verzemi `azd` 1.40.2 a `azure.ai.agents` 1.3.1
rozšířením se při neinteraktivním vytvoření kostry projektu v Pythonu ve výchozím nastavení použije nasazení kódu. Zde jej šablona
už vybírá: `codeConfiguration` určuje Python 3.13 a `main.py`. `azd deploy` nahrává
zdrojový kód pro vzdálené sestavení; nesestavuje **se** sousední Dockerfile. Služba prostřednictvím souboru
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) vyloučí virtuální prostředí, `.env` soubory
a další místní artefakty z nahrávání. Nasazení a volání mohou být zpoplatněny.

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

Pro `init`použijte novou cílovou složku; následující `azd` příkazy spouštějte a změny agenta provádějte v této
inicializované kopii. Jako prostředek projektu použijte **ID prostředku** pro `--project-id`, nikoli jeho koncový bod HTTPS API.
Nasazení načítá `azd` prostředí, **nikoli** prostředí vaší lekce `.env`. Foundry vloží `FOUNDRY_PROJECT_ENDPOINT`;
manifest dodá hodnoty modelu a vektorového úložiště. Počkejte, dokud se u vaší verze nezobrazí stav
**active**, a poté v lekci nastavte `HOSTED_AGENT_NAME` na `.env` název nasazeného agenta **z**
. Opětovné použití názvu agenta někoho jiného by vytvořilo verzi jeho agenta. `show`Chcete-li zkontrolovat koncový bod, soubory relace a protokoly, přečtěte si část
Provoz nasazeného hostovaného [agenta
Viz](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Hostování pomocí Agent Framework [Možnost B: Registrace vlastního kontejneru Linux](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Použijte existující registr. Potřebujete oprávnění k nahrávání.** a spravované identitě projektu Foundry je nutné přiřadit roli
AcrPull **nebo** (Container Registry Repository **Reader
v registru s povoleným ABAC** . Viz)požadavky na kontejnery a oprávnění [V lekci nastavte](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
na přihlašovací server registru, úložiště a jedinečnou značku. `IMAGE_URI` Z `.env` Foundry automaticky zřídí každou registrovanou verzi. Volitelný
soubor Bicep pro registr `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

vytvoří pouze ACR a skupinu prostředků; nekonfiguruje Foundry ani nepřiřazuje role registru. [3. Spuštění backendu ChatKit](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
V

### novém terminálu v kořenové složce úložiště

Server načte **. Přejděte na**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

a ověřte připravenost místního prostředí `../.env`bez volání Foundry. Při odeslání zprávy používá vaši vývojářskou identitu a výchozí vydání agenta s uvedeným názvem. `http://127.0.0.1:8001/health` ChatKit uchovává vlastní místní přepis v SQLite a při každém tahu odesílá nedávné zprávy.
4. Spuštění frontendu ChatKit
V dalším
novém terminálu v kořenové složce úložiště

### Otevřete

. Vite přesměrovává **na**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

; pokud změníte port `http://localhost:3000`backendu, při spuštění Vite nastavte `/chatkit` . Oba servery jsou `127.0.0.1:8001`místní ukázky pro jednoho uživatele
Backend přijímá `BACKEND_URL` požadavky pouze z přesného původu prohlížeče **s typem obsahu**.
. Požadavky s chybějícím, `/chatkit` nebo odlišným Origin jsou odmítnuty, včetně volání API z příkazového řádku bez originu.
`http://localhost:3000` Tyto kontroly požadavků prohlížeče nejsou ověřováním identity. `application/json` Nevystavujte proxy ani backend ostatním uživatelům. Produkční řešení potřebuje ověřování identity, kontext úložiště pro konkrétního uživatele,
`null`trasu stejného původu
a registrovaný veřejný
při sestavení frontendu. Prohlížeč také potřebuje přístup k CDN OpenAI ChatKit.
5. Testování aplikace `/chatkit` Otevřete `VITE_CHATKIT_API_DOMAIN_KEY`
v prohlížeči a vyzkoušejte tyto dotazy:

### Hledání zaměstnanců

„Jsem tu nový `http://localhost:3000` Pracoval někdo v Microsoftu?“

**„Kdo má zkušenosti s Azure Functions?“:**
- Výukové materiály! „Vytvoř výukový plán pro Kubernetes“
- „Jaké certifikace bych měl získat pro cloudovou architekturu?“

**Pomoc s programováním:**
- „Pomoz mi napsat kód v Pythonu pro připojení k CosmosDB“
- „Ukaž mi, jak vytvořit Azure Function“

**Otázky využívající dva nástroje:**
- „Začínám jako cloudový inženýr. S kým bych se měl spojit a co bych se měl naučit?“
- Struktura projektu

**Agent a jeho nástroje:**
- Hostovaný agent je

## samostatný agent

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

který pokrývá tři oblasti nástupu zaměstnanců. Namísto orchestrace samostatných dílčích agentů zpřístupňuje každou schopnost jako nástroj **nebo se spoléhá přímo na model** (`DevOnboardingAgent`Schopnost `hosted-agent/main.py`) Způsob zpracování (Nástroj):

| Vyhledávání zaměstnanců a navazování kontaktů | Hostovaný File Search ve Foundry nad vektorovým úložištěm adresáře zaměstnanců | Vzdělávání a školení |
|-----------|------------------|------|
| **Server Microsoft Learn MCP** | hostovaný nástroj MCP | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Pomoc s programováním** | Zpracovává (přímo model — žádný externí nástroj) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Agent se vytváří pomocí** | a obsluhuje na portu 8088 pomocí `gpt-5.1` . Adaptér hostitele zpracovává historii Responses; vnitřní klient modelu | — |

neukládá navíc duplicitní přepis. `Agent(client=client, ...)` Agent je vytvořen pomocí
`ResponsesHostServer(agent).run()`a obsluhován na portu 8088 pomocí
. Adaptér hostitele zpracovává historii Responses; vnitřní klient modelu

> **také neukládá duplicitní přepis..** Poznámka k návrhu `HandoffBuilder` Starší návrhy této lekce používaly (víceagentový workflow)Třídění → specializovaní agenti

## . Dodávaný agent je jediný agent používající nástroje, jehož nasazení a fungování lze u otázek souvisejících s nástupem zaměstnanců snáze pochopit. Příklad víceagentové orchestrace a předávání řízení najdete v lekcích 2 a 3. (Smoke test hostovaného agenta)

Kontrola v CI
Úspěšné nasazení hostovaného agenta pouze dokazuje, že řídicí rovina přijala **definici — nedokazuje** však, že agent skutečně odpovídá. Chybějící závislost,
chybné směrování modelu nebo vypršené připojení mohou způsobit, že agent bude vypadat jako funkční, ale nebude odpovídat.

Tato lekce obsahuje odlehčený **smoke test** , který slouží jako rychlá a levná kontrola po nasazení
. Používá akci GitHub [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
k odesílání výzev metodou POST do koncového bodu Foundry **Responses** a ověření vráceného textu. Během několika sekund odhalí nefunkční nasazení, regresi ověřování identity,
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
odchylky systémových pokynů
a problémy s vlákny.

> Smoke testy **nejsou** náhradou za úplná hodnocení v
> [lekci 3](../lesson-3-agent-evals/README.md) — doplňují je. Smoke testy zjišťují,
> zda *"je agent dostupný, odpovídá a dodržuje základní očekávání ohledně výzev?"*;
> ; hodnocení odpovídají na otázku, *"jak kvalitní je odpověď?"*. . Levnou kontrolu spusťte při každém nasazení.

### Co se testuje

Katalog se nachází v [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
a testuje tři oblasti agenta, dodržování pokynů i práci s více tahy:

| Test | Co ověřuje |
|------|------------------|
| `reachability` | Agent odpovídá neprázdným textem, který se drží tématu |
| `employee-search` | Odpověď z oblasti vyhledávání v souborech je v pořádku a `200` (závisí na datech) |
| `learning-path` | Odpověď z oblasti vzdělávání zmiňuje téma a vytváří odpověď ve formě studijního plánu |
| `coding-assistance` | Odpověď z oblasti programování obsahuje kód v Pythonu |
| `prompt-adherence-offtopic` | Odpověď neobsahuje konkrétní výrazy týkající se receptů na dort; jde o zástupnou kontrolu, nikoli hodnocení kvality |
| `threading-turn-1/2` | Stav konverzace se mezi tahy uchovává pomocí `previous_response_id` |

### Spuštění v CI

Workflow [pro ověřování kurzu Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
kontroluje chování Pythonu, sestavení frontendu, balení nasazení a dokumentaci bez účtu Azure. Viz
Ověření ukázek [s místními příkazy.](../README.md#validate-the-samples) Smoke test připojený k Azure je samostatný: v Actions vyberte
Foundry course validation → Run **workflow
na** , vyberte `main`a nasměrujte jej na existujícího agenta. Odesílá zpoplatněné výzvy; `hosted` nenasazuje prostředky.
Nastavte tyto proměnné

úložiště **a** tajné údaje **pro úlohu smoke testu:** Typ

| Název | Hodnota | Proměnná |
|------|------|-------|
| Proměnná | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Název nasazeného agenta | `HOSTED_AGENT_NAME` | např. (— musí odpovídat vašemu nasazení `dev-onboarding` Tajný údaj) |
| Federovaná identita OIDC pro | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Identita runneru potřebuje roli `azure/login` |

Foundry User **v rozsahu** projektu Foundry **pro operace Responses a conversation v této** ukázce. Tato role se dříve jmenovala
Azure AI User **její ID role se nezměnilo. Během přejmenování použijte ID role:**;
Místní spuštění

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Stejný katalog můžete spustit před odesláním změn. Získejte token pro datovou rovinu s rozsahem

a nasměrujte runner na své nasazení:
`https://ai.azure.com/` Ukončovací kódy:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

všechny testy prošly, `0` selhalo tvrzení, `1` chyba runneru `2` chybný katalog (token / Co se ověřuje).

## Ověřeno 10. prosince 2026 oproti dočasnému projektu Microsoft Foundry s nasazením

. `gpt-5.1` Krok

| Výsledek | čeká na indexování a poté agent odpovídá na otázky týkající se adresáře zaměstnanců |
|------|--------|
| `setup_vector_store.py` Spuštěno živě | Místní spuštění hostovaného agenta: odpověď založená na adresáři a odpověď s kódem |
| Spuštěno živě | Nasazení zdrojového kódu, možnost A, |
| , dvě volání v jedné relaci, která si vybaví první tah `show`, `doctor`Spuštěno živě se starší verzí sestavení rozšíření | beta.22 `azure.ai.agents` a znovu s verzí (1.40.2 a) Případy smoke testů v `azd` proti nasazenému agentovi `azure.ai.agents` 1.3.1 |
| První spuštění prošlo v 6 ze 7 případů, protože agent odpověděl na požadavek mimo téma. Pokyny k rozsahu v `hosted-agent/tests/smoke-tests.json` byly zpřísněny a opakovaný test poté prošel v 7 ze 7 případů v obou toolchainech | První spuštění prošlo v 6 ze 7 případů, protože agent odpověděl na požadavek mimo téma. Pokyny k rozsahu v `main.py` byly zpřísněny a opakovaný test poté prošel v 7 ze 7 případů v obou toolchainech |
| Backend ChatKitu vůči nasazenému agentovi: streamovaná odpověď, obnovení konverzace po restartu | Pouze živý běh s předchozím sestavením rozšíření. Frontend byl sestaven, ale nebyl ovládán přes prohlížeč |
| `azd ai agent delete --force` | Živý běh; agent a jeho verze byly odstraněny |
| Offline testy (`hosted-agent` 2, `chatkit-server` 4), sestavení kontejneru a `/readiness` sonda | Testy a sestavení kontejneru proběhnou lokálně úspěšně; `/readiness` vrací HTTP 200 a kontrola stavu Dockeru prochází. Jsou nakonfigurovány jako kontroly CI pro žádosti o začlenění; přepsaný pracovní postup zatím na GitHubu neběžel |

**Nebylo spuštěno:** Možnost B (`deploy.py` nahrání do vlastního registru a registrace obrazu), ruční
test kouře GitHub Actions a sestavení kontejneru hostované na GitHubu.

## Řešení potíží

### Agent neodpovídá
- Ověřte, že je hostovaný agent nasazený a spuštěný v Microsoft Foundry
- Zkontrolujte, zda `HOSTED_AGENT_NAME` odpovídá vašemu nasazení a zda je verze vydání **aktivní**

### Chyby vektorového úložiště
- Zajistěte, aby `VECTOR_STORE_ID` bylo správně nastaveno
- Ověřte, že vektorové úložiště obsahuje údaje o zaměstnancích

### Chyby ověřování
- Spusťte `az login` a obnovte přihlašovací údaje
- Zajistěte, abyste měli přístup k projektu Microsoft Foundry

## Zdroje

- [Hostovaní agenti Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Příklady vlastního hostování OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Akce GitHubu AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [Test kouře agentů Microsoft Foundry pomocí GitHub Actions (blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Přehled Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agenti ve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Použití Microsoft Copilot harness s prompt agenty (verze Preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámení Microsoft Copilot harness a odolnost hostovaných agentů](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívající Microsoft Copilot harness v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnání deklarativních agentů a agentů s vlastním enginem pro Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrace Microsoft Agent Framework s Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Řízení přístupu na základě rolí v Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Další kroky

Pro **vyhrazeného testovacího agenta**, spusťte `azd ai agent show --output json` v inicializované kopii
a před spuštěním potvrďte název `azd ai agent delete --force`. Tím se odstraní **všechny verze**
a ukončí relace agenta. Odstraňte všechny testovací konverzace a vektorové úložiště adresáře zaměstnanců
vektorové úložiště **a samostatně nahraný zdrojový soubor** pouze pokud jste je vytvořili pro toto cvičení.
Odstraňte všechny obrazy, které jste vytvořili. Vyhrazenou laboratorní
skupinu prostředků odstraňte až poté, co ověříte, že neobsahuje žádné sdílené projekty, modely ani data. Zastavte
místní servery a odstraňte `chatkit-server/chatkit_onboarding.db` pokud už jeho přepis nepotřebujete.

Váš agent běží na infrastruktuře spravované společností Microsoft. Chcete-li jej nasadit do podnikového produkčního prostředí —
řídit, kde jsou jeho data uložena (suverenita dat, privátní síťování, vlastní Azure
Cosmos DB / Storage / AI Search) a správa jeho nástrojů — pokračujte k
**[Lekci 5: Produkční hostovaní agenti](../lesson-5-hosted-agents-production/README.md)**, , která
vysvětluje zásadní rozdíl mezi pojmy **Hosted Agents** a **Capability Hosts**.

Po nasazení agenta jej můžete také [spouštět podle plánu pomocí rutin](../lesson-10-routines/README.md)
(ve verzi Preview) a [monitorovat v produkčním prostředí](../lesson-12-production-monitoring/README.md).
Chcete-li pomocí testů kouře a evaluací blokovat změny a poté nasadit otestovanou verzi, přečtěte si
[Lekci 13: CI/CD pro agenty](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->