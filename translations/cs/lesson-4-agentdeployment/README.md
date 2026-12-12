# Lekce 4: Nasazení agenta pomocí Microsoft Foundry Hosted Agents + ChatKit

Tato lekce ukazuje, jak nasadit agenta využívajícího nástroje do Microsoft Foundry jako hostovaného agenta a vytvořit frontend založený na ChatKit, se kterým lze komunikovat.

## Architektura

Hostovaný agent je **samostatný `DevOnboardingAgent`** (běžící na `gpt-5.1`) který odpovídá na otázky nových zaměstnanců vývojářského týmu pomocí dvou hostovaných nástrojů: nástroje **File Search** nad vektorovým úložištěm zaměstnaneckého adresáře a nástroje **Microsoft Learn MCP** . Frontend v Reactu s ChatKit komunikuje s backendem FastAPI, který volá agenta prostřednictvím Foundry **Responses API**.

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

1. **Projekt Microsoft Foundry** v oblasti podporující hostované agenty a používané nástroje
   (Příkladem v kurzu je oblast North Central US; ověřte si [aktuální dostupnost](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** s ověřeným přihlášením (`az login`)
3. **Azure Developer CLI** (`azd`) s rozšířením Microsoft Foundry pro doporučené nasazení
4. **Python 3.13** pro hostované běhové prostředí (ChatKit podporuje také Python 3.12)a **Node.js 22.12+** pro Vite
5. Vektorové úložiště `gpt-5.1` pro nasazení a zaměstnanecký adresář **ve stejném projektu**. V případě potřeby použijte [skript kurzu pro nastavení vektorového úložiště](../../../setup_vector_store.py) .
6. Role **Foundry Project Manager** pro nasazení a odpovídající přístup agenta k modelu a nástrojům. Viz [oprávnění hostovaného agenta](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Rychlý start

> **Proč hostovaný agent?** Agent s promptem umožňuje Foundry spouštět konfiguraci modelu, pokynů
> a podporovaných nástrojů; hostovaný agent spouští váš vlastní kód a framework.
> V tomto kurzu si zachováte kontrolu nad orchestrací Microsoft Agent Framework, závislostmi a budoucími
> předáními, zatímco hostování spravuje Foundry.
> Níže uvedené nasazení začíná jediným agentem pro onboarding, který používá nástroje, nikoli úplným víceagentovým
> pracovním postupem z lekcí 2–3.
> Před výběrem běhového prostředí pro vlastní scénář si znovu projděte téma [Výběr typu agenta v lekci 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> .

### 1. Nastavení proměnných prostředí

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Nasazení hostovaného agenta

**Možnost A: Nasazení zdrojového kódu pomocí `azd` (doporučeno; není potřeba Docker ani registr).** Začněte v
`lesson-4-agentdeployment`. Manifest používá existující projekt a model; kvůli spuštění tohoto příkladu nevytvářejte
nový projekt. Při použití `azd` 1.40.2 a rozšíření `azure.ai.agents` 1.3.1
se v neinteraktivním scaffoldu Pythonu jako výchozí nastaví nasazení kódu. Zde ho šablona
už vybírá: `codeConfiguration` určuje Python 3.13 a `main.py`. `azd deploy` nahrává
zdrojový kód pro vzdálené sestavení; nevytváří **se** sousední Dockerfile. Soubor
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) vylučuje z nahrávání virtuální prostředí, `.env` soubory a
další místní artefakty. Za nasazení a volání mohou být účtovány poplatky.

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

Pro `init`použijte nový cílový adresář; pozdější `azd` příkazy spouštějte a změny agenta provádějte v této
inicializované kopii. Použijte ID prostředku projektu **resource ID** pro `--project-id`, nikoli jeho koncový bod HTTPS API.
Nasazení načítá `azd` prostředí, **nikoli** vaši lekci `.env`. Foundry vkládá hodnoty modelu a vektorového úložiště z manifestu. Počkejte, dokud se u vaší verze nezobrazí stav `FOUNDRY_PROJECT_ENDPOINT`;
aktivní
**a pak v lekci nastavte**, na `HOSTED_AGENT_NAME` název nasazeného agenta `.env` z **. Opětovné použití názvu agenta někoho jiného by vytvořilo verzi jeho agenta.**
Chcete-li zkontrolovat koncový bod, soubory relace a protokoly, přečtěte si `show`Provoz nasazeného hostovaného agenta
Viz [hostování s Agent Framework
Možnost B: Registrace vlastního kontejneru Linuxu](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Použijte existující registr. Potřebujete oprávnění k nahrávání [a spravovaná identita projektu Foundry musí mít roli](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**AcrPull.** nebo
Container Registry Repository **Reader** (v registru s povoleným ABAC **. Viz
požadavky na kontejnery a oprávnění** V lekci nastavte)na přihlašovací server registru, úložiště a jedinečnou značku. [V prostředí](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Foundry automaticky zřídí každou zaregistrovanou verzi. Volitelný `IMAGE_URI` soubor Bicep pro registr `.env` vytvoří pouze ACR a skupinu prostředků; nekonfiguruje Foundry ani nepřiřazuje role registru.
3. Spuštění backendu ChatKit `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Na [novém terminálu v kořenovém adresáři úložiště](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
Server načítá

### . Navštivte

a ověřte připravenost místního serveru **bez volání Foundry. Při odeslání zprávy použije vaši vývojářskou identitu a výchozí verzi zadaného agenta**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

ChatKit uchovává vlastní místní přepis v SQLite a odesílá poslední zprávy `../.env`s každým tahem konverzace. `http://127.0.0.1:8001/health` 4. Spuštění frontendu ChatKit
V dalším
novém terminálu v kořenovém adresáři úložiště
Otevřete

### . Vite přesměrovává požadavky

na **; pokud změníte port backendu, nastavte**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

při spouštění Vite. Oba servery jsou `http://localhost:3000`místní ukázky pro jednoho uživatele `/chatkit` Proxy ani backend nezpřístupňujte ostatním uživatelům. Produkční prostředí vyžaduje ověřování, kontext úložiště specifický pro uživatele, cestu `127.0.0.1:8001`stejného původu a veřejný
zaregistrovaný při sestavování frontendu. Prohlížeč také potřebuje přístup k CDN OpenAI ChatKit. `BACKEND_URL` 5. Testování aplikace **Otevřete**.
v prohlížeči a vyzkoušejte tyto dotazy:
Vyhledávání zaměstnanců `/chatkit` „Jsem tu nový `VITE_CHATKIT_API_DOMAIN_KEY`
Pracoval někdo v Microsoftu?“

### „Kdo má zkušenosti s Azure Functions?“

Vzdělávací zdroje `http://localhost:3000` „Vytvoř mi vzdělávací plán pro Kubernetes“

**„Jaké certifikace bych měl získat pro cloudovou architekturu?“:**
- Pomoc s programováním! „Pomoz mi napsat kód v Pythonu pro připojení k CosmosDB“
- „Ukaž mi, jak vytvořit Azure Function“

**Otázky vyžadující dva nástroje:**
- „Začínám jako cloudový inženýr. S kým bych se měl spojit a co bych se měl naučit?“
- Struktura projektu

**Agent a jeho nástroje:**
- Hostovaný agent je
- samostatný agent

**, definovaný v:**
- , který pokrývá tři oblasti onboardingu. Místo orchestrací samostatných dílčích agentů zpřístupňuje každou schopnost jako nástroj

## nebo se spoléhá přímo na model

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

## Schopnost

Způsob zpracování **Nástroj** (`DevOnboardingAgent`Vyhledávání zaměstnanců a kontaktů `hosted-agent/main.py`) Hostovaný File Search ve Foundry nad vektorovým úložištěm zaměstnaneckého adresáře (Vzdělávání a školení):

| Server Microsoft Learn MCP | hostovaný nástroj MCP | Pomoc s programováním |
|-----------|------------------|------|
| **Zpracovává přímo** | samotný model — bez externího nástroje | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Agent se vytváří pomocí** | a obsluhuje na portu 8088 pomocí (. Adaptér hostitele zpracovává historii Responses; vnitřní klient modelu) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **navíc neukládá duplicitní přepis.** | Poznámka k návrhu `gpt-5.1` Dřívější verze této lekce používaly | — |

víceagentový pracovní postup `Agent(client=client, ...)` Třídění → specialisté
`ResponsesHostServer(agent).run()`. Dodávaný agent používá nástroje, ale je jediný, což zjednodušuje nasazení a uvažování o něm při otázkách souvisejících s onboardingem. Příklad orchestrací a předávání mezi více agenty najdete v lekci 2 a lekci 3.
Ověřovací test hostovaného agenta

> **Kontrola CI.** Úspěšné nasazení hostovaného agenta pouze dokazuje, že řídicí rovina přijala jeho `HandoffBuilder` definici — (nedokazuje)to, že agent skutečně odpovídá. Chybějící závislost, nesprávné směrování modelu

## nebo neplatné připojení mohou způsobit, že agent bude mít zelený stav, ale nebude odpovídat. (Tato lekce obsahuje odlehčený)

ověřovací test
který slouží jako rychlá a levná kontrola po nasazení **. Používá akci GitHubu** AI Smoke Test
k odesílání požadavků POST s promptem agentovi ve Foundry

Responses **a ověření vráceného textu. Během několika sekund odhalí nefunkční nasazení, regresi ověřování,** změny systémového promptu a poruchy vláken konverzace.
Ověřovací testy [nenahrazují](https://github.com/marketplace/actions/ai-smoke-test)
úplná vyhodnocení v **lekci 3** — doplňují je. Ověřovací testy zjišťují,
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
zda je agent dostupný, odpovídá a dodržuje základní očekávání ohledně promptu
zatímco vyhodnocení zjišťují,

> jak kvalitní je odpověď **. Levnou kontrolu spouštějte při každém nasazení.** Co se testuje
> [Katalog je uložen v](../lesson-3-agent-evals/README.md) a testuje tři oblasti agenta, dodržování promptu a konverzaci na více tahů:
> Test *"Co ověřuje?"*;
> Agent odpoví neprázdným textem, který se drží tématu *"Oblast File Search vrátí smysluplnou?"*. odpověď závislou na datech

### Vzdělávací oblast zopakuje téma a vytvoří odpověď ve formě vzdělávacího plánu

Programovací oblast vrátí odpověď v Pythonu připomínající kód [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
Odpověď neobsahuje konkrétní výrazy týkající se receptů na dort; jde o zástupný ukazatel, nikoli hodnocení kvality

| Stav konverzace se zachovává mezi tahy pomocí | Spuštění v CI |
|------|------------------|
| `reachability` | Pracovní postup |
| `employee-search` | ověřování kurzu Foundry `200` (kontroluje chování Pythonu, sestavení frontendu, balení pro nasazení a dokumentaci bez účtu Azure. Viz) |
| `learning-path` | Ověření ukázek |
| `coding-assistance` | s místními příkazy. |
| `prompt-adherence-offtopic` | Ověřovací test připojený k Azure se spouští samostatně: v Actions vyberte |
| `threading-turn-1/2` | Foundry course validation → Run workflow `previous_response_id` |

### na větvi

, zvolte [a zadejte existujícího agenta. Odesílají se dotazy, za které se účtuje;](../../../.github/workflows/smoke-test-hosted-agent.yml)
prostředky se nenasazují.
Pro úlohu ověřovacího testu nastavte tyto proměnné [a tajné údaje úložiště:](../README.md#validate-the-samples) Typ
Název **Hodnota
Proměnná** Proměnná `main`Název nasazeného agenta `hosted` např.
— musí odpovídat vašemu nasazení

Tajný údaj **Federovaná identita OIDC pro** Identita běhového prostředí potřebuje roli **Foundry User** v rozsahu

| projektu Foundry | pro operace Responses a konverzace této | ukázky. Tato role se dříve jmenovala |
|------|------|-------|
| Azure AI User | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| její ID role se nezměnilo. Během přechodu na nový název použijte ID role: | `HOSTED_AGENT_NAME` | Místní spuštění (Stejný katalog můžete spustit před odesláním změn. Získejte token datové roviny s rozsahem `dev-onboarding` a nasměrujte běhové prostředí na své nasazení:) |
| Návratové kódy: | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | všechny testy prošly, `azure/login` |

assertion selhal, **chyba běhového prostředí** neplatný katalog **token** Co se ověřuje
Ověřeno 10. prosince 2026 oproti dočasnému projektu Microsoft Foundry s nasazením **.**;
Krok

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Výsledek

počkejte na indexování, poté agent odpoví na otázky týkající se zaměstnaneckého adresáře
`https://ai.azure.com/` Spuštění naživo

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Místní spuštění hostovaného agenta: odpověď o adresáři podložená daty a odpověď s kódem `0` Spuštění naživo `1` Nasazení zdrojového kódu, možnost A, `2` , dvě volání v jedné relaci, která si vybaví první tah (Spuštění naživo se starším sestavením rozšíření / beta.22).

## a znovu s

1.40.2 a `gpt-5.1` Případy ověřovacího testu v

| proti nasazenému agentovi | První běh prošel v 6 ze 7 případů, protože agent odpověděl na požadavek mimo téma. Pokyny k rozsahu v |
|------|--------|
| `setup_vector_store.py` byly zpřísněny a opakovaný běh pak prošel v 7 ze 7 případů u obou nástrojových řetězců | Backend ChatKit vůči nasazenému agentovi: streamovaná odpověď, obnovení konverzace po restartu |
| Spuštěno naživo pouze se starším sestavením rozšíření. Frontend byl sestaven, ale nebyl ovládán přes prohlížeč | Spuštěno naživo; agent i jeho verze byly odstraněny |
| Místní běh čeká na indexování; poté agent odpovídá na otázky týkající se zaměstnaneckého adresáře `show`, `doctor`Spuštění naživo | Hostovaný agent spuštěný místně: odpověď o adresáři podložená daty a odpověď s kódem `azure.ai.agents` Spuštění naživo (Nasazení zdrojového kódu, možnost A,) , dvě volání v jedné relaci, která si vybaví první tah `azd` Spuštění naživo se starším sestavením rozšíření `azure.ai.agents` 1.3.1 |
| beta.22 `hosted-agent/tests/smoke-tests.json` a znovu s | 1.40.2 a `main.py` Případy ověřovacího testu v |
| proti nasazenému agentovi | První běh prošel v 6 ze 7 případů, protože agent odpověděl na požadavek mimo téma. Pokyny k rozsahu v |
| `azd ai agent delete --force` | byly zpřísněny a opakovaný běh pak prošel v 7 ze 7 případů u obou nástrojových řetězců |
| Offline testy (`hosted-agent` 2, `chatkit-server` 4), sestavení kontejneru a `/readiness` kontrola | Testy a sestavení kontejneru proběhnou lokálně; `/readiness` vrací HTTP 200 a kontrola stavu Dockeru projde. Jsou nastaveny jako kontroly CI pro žádosti o začlenění změn; přepracovaný pracovní postup zatím na GitHubu neběžel |

**Nespuštěno:** Varianta B (`deploy.py` odeslání do vlastního registru a registrace image), manuální
smoke test v GitHub Actions a sestavení kontejneru v CI hostovaném GitHubem.

## Řešení problémů

### Agent neodpovídá
- Ověřte, že je hostovaný agent nasazený a spuštěný v Microsoft Foundry
- Zkontrolujte, že `HOSTED_AGENT_NAME` odpovídá vašemu nasazení a že je aktivní verze **vydání**

### Chyby vektorového úložiště
- Ujistěte se, že `VECTOR_STORE_ID` je správně nastaveno
- Ověřte, že vektorové úložiště obsahuje údaje o zaměstnancích

### Chyby ověřování
- Spusťte `az login` a obnovte přihlašovací údaje
- Ujistěte se, že máte přístup k projektu Microsoft Foundry

## Zdroje

- [Hostovaní agenti Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Příklady OpenAI ChatKit s vlastním hostováním](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Akce GitHubu AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [Smoke test agentů Microsoft Foundry pomocí GitHub Actions (článek na blogu)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Přehled služby Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti promptů ve službě Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Použití prostředí Microsoft Copilot s agenty promptů (verze Preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Oznámení prostředí Microsoft Copilot a odolnost hostovaných agentů](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti využívající prostředí Microsoft Copilot v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porovnání deklarativních agentů a agentů s vlastním modulem pro Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrace Microsoft Agent Framework se službou Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Řízení přístupu na základě rolí v Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Další kroky

Pro **vyhrazeného testovacího agenta**, spusťte `azd ai agent show --output json` v inicializované kopii
a před spuštěním potvrďte název `azd ai agent delete --force`. Tím odstraníte **všechny verze**
a ukončíte relace agenta. Odstraňte všechny testovací konverzace, vektorové úložiště employee-directory
a jeho samostatně nahraný zdrojový soubor **a jeho samostatně nahraný zdrojový soubor** pouze pokud jste je vytvořili pro toto cvičení.
Odstraňte všechny obrázky, které jste vytvořili. Vyhrazenou skupinu prostředků pro cvičení odstraňte
až poté, co ověříte, že neobsahuje žádné sdílené projekty, modely ani data. Zastavte
místní servery a odstraňte `chatkit-server/chatkit_onboarding.db` pokud už jeho přepis nepotřebujete.

Váš agent běží na infrastruktuře spravované společností Microsoft. Chcete-li jej nasadit do podnikového produkčního prostředí —
a mít pod kontrolou, kde jsou jeho data uložena (suverenita dat, privátní síťování, vlastní Azure
Cosmos DB / Storage / AI Search) a řízení jeho nástrojů — pokračujte na
**[Lekce 5: Produkční hostovaní agenti](../lesson-5-hosted-agents-production/README.md)**, která
vysvětluje zásadní rozdíl mezi **hostovanými agenty** a **hostiteli schopností.**.

Po nasazení agenta jej můžete také [spouštět podle plánu pomocí rutin](../lesson-10-routines/README.md)
(verze Preview) a [monitorovat v produkčním prostředí](../lesson-12-production-monitoring/README.md).
Informace o tom, jak pomocí smoke testů a vyhodnocení blokovat změny a poté nasadit ověřenou verzi, najdete v
[Lekce 13: CI/CD pro agenty](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->