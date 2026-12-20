# Budování agentů AI od nuly až po produkční nasazení

![Budování agentů AI od nuly až po produkční nasazení](../../translated_images/cs/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Podpora více jazyků

#### Překlady spravuje [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[arabština](../ar/README.md) | [bengálština](../bn/README.md) | [bulharština](../bg/README.md) | [barmština (Myanmar)](../my/README.md) | [čínština (zjednodušená)](../zh-CN/README.md) | [čínština (tradiční, Hongkong)](../zh-HK/README.md) | [čínština (tradiční, Macao)](../zh-MO/README.md) | [čínština (tradiční, Tchaj-wan)](../zh-TW/README.md) | [chorvatština](../hr/README.md) | [čeština](./README.md) | [dánština](../da/README.md) | [nizozemština](../nl/README.md) | [estonština](../et/README.md) | [finština](../fi/README.md) | [francouzština](../fr/README.md) | [němčina](../de/README.md) | [řečtina](../el/README.md) | [hebrejština](../he/README.md) | [hindština](../hi/README.md) | [maďarština](../hu/README.md) | [indonéština](../id/README.md) | [italština](../it/README.md) | [japonština](../ja/README.md) | [kannadština](../kn/README.md) | [khmerština](../km/README.md) | [korejština](../ko/README.md) | [litevština](../lt/README.md) | [malajština](../ms/README.md) | [malajálamština](../ml/README.md) | [maráthština](../mr/README.md) | [nepálština](../ne/README.md) | [nigerijský pidžin](../pcm/README.md) | [norština](../no/README.md) | [perština (fársí)](../fa/README.md) | [polština](../pl/README.md) | [portugalština (Brazílie)](../pt-BR/README.md) | [portugalština (Portugalsko)](../pt-PT/README.md) | [pandžábština (gurmukhí)](../pa/README.md) | [rumunština](../ro/README.md) | [ruština](../ru/README.md) | [srbština (cyrilice)](../sr/README.md) | [slovenština](../sk/README.md) | [slovinština](../sl/README.md) | [španělština](../es/README.md) | [svahilština](../sw/README.md) | [švédština](../sv/README.md) | [tagalog (filipínština)](../tl/README.md) | [tamilština](../ta/README.md) | [telugština](../te/README.md) | [thajština](../th/README.md) | [turečtina](../tr/README.md) | [ukrajinština](../uk/README.md) | [urdština](../ur/README.md) | [vietnamština](../vi/README.md)

> **Chcete klonovat úložiště lokálně??**
>
> Toto úložiště obsahuje překlady do více než 50 jazyků, což výrazně zvětšuje velikost stahování. Chcete-li klonovat úložiště bez překladů, použijte řídké načtení:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> Získáte tak vše potřebné k absolvování kurzu a stahování bude mnohem rychlejší.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Kurz, který vás naučí základy životního cyklu vývoje agentů AI

[![Licence GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Přispěvatelé na GitHubu](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Problémy na GitHubu](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Žádosti o přijetí změn na GitHubu](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Příspěvky PR vítány](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 Začínáme

Tento kurz obsahuje lekce věnované základům vytváření a nasazování agentů AI.

Každá lekce navazuje na předchozí, proto doporučujeme začít od začátku a postupně projít celý kurz až do konce.

Chcete-li se dozvědět více o tématech týkajících se agentů AI, podívejte se na [kurz Agenti AI pro začátečníky](https://aka.ms/ai-agents-beginners).

### Poznejte ostatní studenty a získejte odpovědi na své otázky

Pokud se zaseknete nebo budete mít otázky ohledně vytváření agentů AI, připojte se k našemu vyhrazenému kanálu Discord na serveru [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Co budete potřebovat

Lekce 1 a 5 se zaměřují na rozhodnutí týkající se návrhu a produkčního nasazení. Ostatní lekce obsahují spustitelné ukázky. Můžete [vytvořit fork tohoto úložiště](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) a vytvořit si vlastní kopii.

Tento kurz aktuálně používá následující nástroje:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — projekt s nasazeným modelem **řady GPT-5** modelem (například `gpt-5.1`). **Nepoužívejte** již vyřazené modely GPT-4o / a GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — před spuštěním jakékoli ukázky se přihlaste pomocí `az login` před spuštěním jakékoli ukázky
- **Python 3.12 nebo novější**

Než začnete, ověřte, že máte k těmto službám přístup.

**Životní cyklus modelů:** Modely Foundry se vyřazují podle zveřejněného plánu. K 10. prosinci 2026 uvádí Microsoft Learn, že model kódovacího agenta `gpt-5-codex` (model kódovacího agenta) bude vyřazen **17. března 2027** a `gpt-5.1` dne **13. července 2027**; Novější modely GPT-5 a GPT-6 jsou obecně dostupné. Většina ukázek textových agentů načítá název nasazení z proměnné prostředí, například `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` nebo `MODEL_DEPLOYMENT`; některé ji vyžadují, zatímco jiné používají výchozí hodnotu. Chcete-li přejít na novější model, nasaďte ho a změňte proměnnou v ukázce nebo uloženou konfiguraci agenta. Několik manifestů nastavuje model přímo, například manifest lekce 8 `azure.yaml`. Než začnete, podívejte se na [plán vyřazování modelů](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) . Týdenní kontrola CI upozorní, pokud se některý model uvedený v tomto kurzu blíží k vyřazení.

### Vývoj v kontejneru

Konfigurace [devcontainer](../../.devcontainer/devcontainer.json) používá veřejný obraz
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` a poskytuje Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI a rozšíření Python a Bicep
pro VS Code. Funguje také v GitHub Codespaces. Předpona `3-` uzamyká hlavní verzi
obrazu; `3.12` uzamyká verzi Pythonu na verzi používanou v CI tohoto kurzu.
Nastavení kontejneru nevyžaduje soukromý registr ani přihlášení k Azure.

1. Pro místní vývoj nainstalujte Docker Desktop (nebo jiné prostředí kompatibilní s Dockerem) a rozšíření VS Code **Dev Containers** a poté spusťte Docker.
2. Otevřete toto úložiště ve VS Code a spusťte příkaz **Dev Containers: Reopen in Container** z palety příkazů, nebo pro toto úložiště vytvořte Codespace.
3. Počkejte, než se při nastavování nainstalují kořenové požadavky Pythonu v `/home/vscode/.venvs/course`, které se automaticky vybere pro Python a nové terminály. Neaktivujte virtuální prostředí vytvořené v hostitelském operačním systému.
4. Vytvořte v kořenovém adresáři soubor `.env` z [`.env.example`](../../.env.example)a zachovejte všechny stávající hodnoty. Poté vyplňte nastavení projektu Microsoft Foundry a modelu.
5. V terminálu kontejneru se přihlaste pomocí `az login --use-device-code`. Pro lekce zaměřené na nasazení spusťte také `azd auth login --use-device-code`.

Při spouštění ukázek postupujte podle pokynů v lekci. Porty DevUI **8090-8096**, port A2A
port serveru **9000**, a porty ChatKit **3000** a **8001** se předávají automaticky.
Během nastavování kontejneru se nespouštějí žádní agenti ani se nezřizují žádné prostředky Azure.

Lekce 4 vyžaduje další závislosti pro backend, hostovaného agenta a frontend. Postupujte podle jejích
[pokynů k nastavení](./lesson-4-agentdeployment/README.md)a použijte samostatná
virtuální prostředí pro její komponenty Pythonu, aby každá používala vlastní požadavky.
Balíčky frontendu nainstalujte pomocí `npm ci`
z jeho adresáře.

Python 3.12 v kontejneru pro vývoj umožňuje spouštět ukázky kurzu a ChatKit. Pro
samotné hostované prostředí použijte jeho Dockerfile pro Python 3.13 nebo nasazení podle zdrojového kódu v lekci `azd` zdrojový kód
; obě možnosti vybírají prostředí nezávisle na vývojovém kontejneru.

Při používání GitHub Codespaces v prohlížeči spusťte frontend z tohoto adresáře
a výslovně povolte jeho předávaný název hostitele příkazem
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Kontejner může při sestavování obrazů pro lekci 4 přistupovat k démonu Docker na hostiteli. Otevírejte v něm pouze
důvěryhodná úložiště, protože přístup k Dockeru umožňuje ovládat démona hostitele.
Přihlašovací údaje Azure se z hostitele nepřipojují; po opětovném vytvoření kontejneru se přihlaste znovu
. Stávající soubory `.env` nebudou při nastavování kontejneru nikdy přepsány.

> **💰 Náklady a úklid.** Praktické lekce vytvářejí skutečné prostředky Azure — projekt Microsoft Foundry
> , nasazení modelu, vektorové úložiště a (v lekcích 4–6) hostované agenty a sady nástrojů.
> Za dobu jejich existence mohou vznikat náklady. Po dokončení lekce nebo celého kurzu odstraňte
> prostředky, které už nepotřebujete. Nejjednodušší je umístit vše do vyhrazené skupiny prostředků
> a po dokončení odstranit celou skupinu:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Jednotlivé agenty, vektorová úložiště a sady nástrojů můžete odstranit také na portálu Foundry.

> **Poznámka k modelům.** Tento kurz poskytuje všechny modely prostřednictvím **Microsoft Foundry**. a **nepoužívá**
> službu *GitHub Models*, , jejíž provoz skončil **30. července 2026** — Microsoft Foundry je oficiální cestou pro migraci. Pokud máte starší kód, který volá GitHub Models, nasměrujte jej místo toho na nasazení modelu ve Foundry.
> Pokud máte starší kód, který volá GitHub Models, nasměrujte jej místo toho na nasazení modelu ve Foundry.
> nasazení modelu ve Foundry.

Začněte tématem [Výběr typu agenta](./lesson-1-agent-design/README.md#choosing-an-agent-type)
a porovnejte agenty promptů a hostované agenty Foundry, prostředí Microsoft Copilot **(ve verzi Preview)** ve službě
Foundry a agenty Microsoft 365 Copilot. Kurz ponechává logiku agenta Developer Onboarding Agent
ve vašem kódu, zatímco Foundry spravuje jeho produkční hostování.

Chcete-li si rozdíl prohlédnout v kódu, spusťte [laboratoř s uloženým agentem promptu a spravovaným prostředím](./lesson-2-agent-development/saved-agents/README.md). Výchozí agent promptu vrátí kontrolní seznam pro nástup do zaměstnání. Ukázka prostředí jej uloží do pracovního prostoru konverzace a při dalším tahu znovu načte. Pokud potřebujete, aby Foundry spouštělo vlastní proces Pythonu, použijte místo toho [lekci 4](./lesson-4-agentdeployment/README.md) . Než vyberete model, nástroj nebo běhové prostředí ve verzi Preview, podívejte se na [tabulku dostupnosti Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) .

## 🗃️ Lekce

| **Lekce**         | **Popis**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Návrh agenta](./lesson-1-agent-design/README.md)       | Úvod do případu použití agenta „Developer Onboarding“ a do návrhu efektivních agentů  |
| [Vývoj agenta](./lesson-2-agent-development/README.md)  | Pomocí Microsoft Agent Framework (MAF)vytvořte sadu specializovaných agentů, kteří pomohou novým vývojářům se zapracováním.       |
| [Hodnocení agentů](./lesson-3-agent-evals/README.md)  | Pomocí Microsoft Foundry zjistěte, jak dobře naši agenti AI fungují a jak jejich výkon zlepšit. |
| [Nasazení agenta](./lesson-4-agentdeployment/README.md)   | Pomocí hostovaných agentů Microsoft Foundry a OpenAI ChatKit zjistěte, jak nasadit agenta AI do produkčního prostředí.       |
| [Hostovaní agenti v produkci](./lesson-5-hosted-agents-production/README.md)   | Přeneste hostovaného agenta do podnikového produkčního prostředí: hostovaní agenti vs. Capability Hosts, vlastní úložiště, paměť a správa.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Definujte nástroje jednou a spravujte je centrálně: vytvořte sadu nástrojů, používejte ji z agenta prostřednictvím jediného koncového bodu MCP a bezpečně verzujte nástroje.       |
| [Více agentů a A2A](./lesson-7-multi-agent-a2a/README.md)   | Skládejte agenty jako síťové služby: zpřístupněte agenta prostřednictvím otevřeného protokolu Agent-to-Agent (A2A) a používejte vzdáleného agenta jako rovnocenného partnera.       |
| [Hostovaní agenti ve vlastním AKS (Náhled)](./lesson-8-hosted-agents-on-aks/README.md)   | Spusťte hostovaného agenta v clusteru Kubernetes, který spravujete: vlastní AKS, sdílený provozní model, předběžnou kontrolu clusteru a návod k nasazení.       |
| [Optimalizátor agentů (Náhled)](./lesson-9-agent-optimizer/README.md)   | Vylepšete agenta pomocí cyklu řízeného vyhodnocováním: ohodnoťte výchozí stav, nechte Optimalizátor agentů navrhnout kandidáty a pak zkontrolujte a použijte nejlepší variantu.       |
| [Rutiny (Náhled)](./lesson-10-routines/README.md)   | Spouštějte agenta podle plánu nebo při události, čtěte historii spuštění a odstraňujte rutiny, aby přestaly spotřebovávat tokeny.       |
| [Hlasoví agenti](./lesson-11-voice-agents/README.md)   | Dejte agentovi hlas: vytvořte spravovaného hlasového agenta, komunikujte s ním z Pythonu bez mikrofonu a seznamte se s tokem událostí, latencí a zabezpečením.       |
| [Monitorování v produkčním prostředí](./lesson-12-production-monitoring/README.md)   | Provozujte agenta i po spuštění: odesílejte trasování do Application Insights, dotazujte se na ně pomocí KQL a vyhodnocujte živý provoz průběžným vyhodnocováním (náhled).       |
| [CI/CD pro agenty](./lesson-13-agent-cicd/README.md)   | Zabraňte regresím agentů: spouštějte vyhodnocování a testy smoke v GitHub Actions a nasazujte otestovanou verzi do produkčního prostředí.       |
| [Paměť a dovednosti (Náhled)](./lesson-14-memory-and-skills/README.md)   | Dejte agentovi dlouhodobou paměť napříč konverzacemi a vytvářejte opakovaně použitelné, verzované dovednosti, které připojíte k agentům.       |


## Ověření ukázek

Pracovní postup [ověřování kurzu](../../.github/workflows/smoke-test-hosted-agent.yml) se spouští při pull requestech, pushích do `main`, a také každý týden. Týdenní spuštění zachytí změny mimo tento repozitář, včetně závislostí, nových vydání rozšíření azd nebo Foundry a změn v dokumentaci. Tyto úlohy potřebují přístup k síti, aby mohly instalovat balíčky, ale **nepotřebují účet Azure, nasazení modelu, PAT ani skutečné `.env`**.

| Kontrola | Reprodukce místně |
| --- | --- |
| chování ukázek Pythonu a kompatibilita s SDK | Použijte **samostatné virtuální prostředí** v kořenovém adresáři repozitáře (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, odpovídající jeho běhovému prostředí)a `lesson-4-agentdeployment/chatkit-server` (3.12). V každém z nich spusťte `python -m pip install -r requirements.txt`, `python -m pip check`a potom `python -m unittest discover -v -s tests`. |
| Vývojový kontejner | CI sestaví úplnou `.devcontainer` konfiguraci včetně jejích funkcí a `postCreateCommand`a potom spustí `python -m pip check` a kořenovou testovací sadu jako `vscode` ve virtuálním prostředí kurzu. Chcete-li postup zopakovat, znovu sestavte vývojový kontejner ve VS Code nebo Codespaces a spusťte tyto kontroly v jeho terminálu. Testy kontraktů repozitáře také vyžadují, aby verze Pythonu odpovídala matici CI kurzu. |
| Kontrakty repozitáře | Součást kořenové testovací sady (`tests/test_repository_contracts.py`). Test selže, pokud definice azd odkazuje na chybějící vstupní bod, Dockerfile nebo složku projektu, používá nedokumentovanou proměnnou nebo obsahuje testovací sadu, kterou CI nespouští. Prohledává také zdrojové soubory a hledá vyřazené modely, zastaralé klienty, aktivní identifikátory a tajné údaje. |
| Frontend ChatKit | V `lesson-4-agentdeployment/chatkit-server/frontend`spusťte `npm ci` a `npm run build` s Node.js 22. |
| Příprava balíčků k nasazení | CI zkompiluje volitelný registr Bicep, sestaví obrazy Dockeru pro hostovaného agenta Lekce 4 a agenta AKS Lekce 8 z připnutých požadavků a ověří `/readiness` v každém z nich. Spustí `azd ai agent doctor --local-only` s testovacím koncovým bodem, na který nelze směrovat, při každém `azure.yaml` v kurzu (hostovaný, spravovaný testovací mechanismus a [hostovaný v AKS](./lesson-8-hosted-agents-on-aks/README.md) dnes). Pull requesty používají připnuté verze azd a rozšíření (`.github/azd-extensions.txt`); týdenní spuštění navíc nainstaluje nejnovější verze pomocí `azd ext install microsoft.foundry`. Agenta nenasazuje. |
| Syntaxe pracovního postupu | CI spouští actionlint nad pracovním postupem kurzu a šablonami nasazení a vyhodnocování pro Lekci 13. Místně spusťte `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Dokumentované příkazy azd | `python .github/scripts/check_azd_docs.py` kontrolují příklady Markdownu a bloky GitHub Actions `run:` a selžou, pokud `azd` příkaz, podřízený příkaz nebo příznak v nainstalovaném CLI chybí. Spusťte je po instalaci rozšíření uvedených v `.github/azd-extensions.txt`; není nutné se přihlašovat. |
| Životní cyklus modelu | Při týdenním spuštění `python .github/scripts/check_model_lifecycle.py` porovná všechny modely uvedené ve zdrojových souborech s [plánem vyřazování služby Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Upozorní 180 dní před vyřazením a selže 60 dní před ním. |
| Dokumentace a syntaxe | CI kompiluje sledované soubory Pythonu a kontroluje místní cesty, kotvy a veřejné odkazy ve zdrojovém Markdownu. Vygenerované překlady se neupravují. |

**Co vyžaduje Azure:** Místní kontroly nemohou ověřit, zda je model dostupný ve vaší oblasti, zda má identita přístup ke čtení vašich dat ani zda agent poskytuje užitečné odpovědi. Chcete-li provést test smoke nad **existujícím** nasazením, spusťte **Ověření kurzu Foundry → Spustit pracovní postup** v `main`. Vyberte `hosted`, `prompt`nebo `harness` a zadejte odpovídající název agenta. Kontrola/testovacího mechanismu ověří uložené běhové prostředí, odešle výzvu prostřednictvím koncového bodu Responses vymezeného na agenta, vyžaduje dokončený neprázdný text a odstraní jeho konverzaci. Kontrola hostovaného agenta používá [případy testu smoke z Lekce 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Žádná z těchto úloh agenta nenasazuje.

Nakonfigurujte proměnnou repozitáře `FOUNDRY_PROJECT_ENDPOINT`a tajné údaje `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` a `AZURE_SUBSCRIPTION_ID` pro identitu GitHubu federovanou pomocí OIDC [s](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) přístupem Foundry User **k testovacímu projektu. Volání modelů a nástrojů mohou být zpoplatněna. K vyhodnocení kvality použijte** Lekci 3 [; úspěšný test smoke není hodnocením kvality.](./lesson-3-agent-evals/README.md) 🎒 Další kurzy

## Náš tým vytváří další kurzy

Podívejte se na:! LangChain

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain4j pro začátečníky
[![LangChain.js pro začátečníky](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain pro začátečníky](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![Azure](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Edge / MCP / Agenti / AZD pro začátečníky
[![Edge AI pro začátečníky](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP pro začátečníky](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Agenti AI pro začátečníky](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Série o generativní AI](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Generativní AI pro začátečníky
[![Generativní AI](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![.NET (Generativní AI)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Java (Generativní AI)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![JavaScript (Základní vzdělávání)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Strojové učení pro začátečníky
[![Datová věda pro začátečníky](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![AI pro začátečníky](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![Kybernetická bezpečnost pro začátečníky](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Vývoj webu pro začátečníky](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![IoT pro začátečníky](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![Vývoj XR pro začátečníky](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Série Copilot](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot pro programování s podporou AI
[![Copilot pro C](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![.NET#/Dobrodružství s Copilotem](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Přispívání](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Tento projekt vítá příspěvky a návrhy. Většina příspěvků vyžaduje, abyste souhlasili s

Licenční smlouvou přispěvatele
CLA (, ve které prohlašujete, že máte právo poskytnout a skutečně nám poskytujete) práva k použití vašeho příspěvku. Podrobnosti najdete na adrese
Když odešlete žádost o přijetí změn, robot CLA automaticky určí, zda potřebujete poskytnout <https://cla.opensource.microsoft.com>.

CLA, a odpovídajícím způsobem žádost označí
například kontrolou stavu nebo komentářem (. Postupujte podle pokynů)poskytnutých robotem. Tento krok budete muset provést pouze jednou pro všechny repozitáře, které používají naše CLA.
Tento projekt přijal

Kodex chování pro open source od Microsoftu [. Další informace najdete v](https://opensource.microsoft.com/codeofconduct/).
častých dotazech ke Kodexu chování [nebo](https://opensource.microsoft.com/codeofconduct/faq/) se obraťte na
opencode@microsoft.com [s dalšími dotazy nebo připomínkami.](mailto:opencode@microsoft.com) Ochranné známky

## Tento projekt může obsahovat ochranné známky nebo loga projektů, produktů či služeb. Povolené používání ochranných známek nebo log společnosti Microsoft

podléhá
pokynům společnosti Microsoft pro ochranné známky a značku
[. Používání ochranných známek nebo log společnosti Microsoft v upravených verzích tohoto projektu nesmí způsobovat nejasnosti ani naznačovat sponzorství ze strany společnosti Microsoft.](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Jakékoli používání ochranných známek nebo log třetích stran podléhá zásadám příslušných třetích stran.
Potřebujete pomoc?

## Pokud si nevíte rady nebo máte otázky ohledně tvorby aplikací AI, připojte se:

Discord Microsoft Foundry

[Pokud chcete poskytnout zpětnou vazbu k produktu nebo nahlásit chyby při vývoji, navštivte:](https://discord.gg/Kuaw3ktsu6)

Fórum pro vývojáře Microsoft Foundry

[![Fórum pro vývojáře Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->