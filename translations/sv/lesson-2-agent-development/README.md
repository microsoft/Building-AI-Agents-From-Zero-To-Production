# Lektion 2: Agentutveckling

I lektion 1 kopplade du introduktionsfrågor till verktyg. Här konfigurerar du din första lokala agent, verifierar ett svar mot medarbetarkatalogen och ser hur en koordinator överlämnar en förfrågan till en specialist.

## Verktyg och installationsanvisningar

### Microsoft Foundry

Exemplen körs i din Python-process och använder [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) för modellinferens och värdbaserade verktyg. Att öppna deras DevUI distribuerar inte en agent. Det kan medföra kostnader att skicka meddelanden och lagra filer.

### OpenAI-modeller

Agentkodexemplen i den här kursen är konfigurerade för att använda OpenAI-modeller via [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Följ anvisningarna för att [konfigurera Microsoft Foundry-resurser](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) och distribuera `gpt-5.1` för chatt. För kodningsförfrågningar distribuerar du även `gpt-5-codex` i samma projekt. Anteckna **distributionsnamnen**, som inte behöver vara modellnamnen.

### Microsoft Agent Framework

Som nämnts tidigare kommer vi att använda [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) för att både skapa och orkestrera våra AI-agenter.

Skapa en virtuell miljö från lagringsplatsens rotkatalog med **Python 3.12 eller senare** och aktivera den. Installera sedan kursens låsta paketversioner:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autentisera med Azure

Agenterna autentiserar till Microsoft Foundry med dina autentiseringsuppgifter från Azure CLI
(`AzureCliCredential`), så du måste logga in innan du kör något exempel:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Se till att ditt konto har rollen **Foundry User** i Foundry-projektet så att det kan skapa
och testa agenter. Rollen kallades tidigare **Azure AI User**; Dess roll-ID och grundläggande
behörigheter är oförändrade. Se [rollbaserad åtkomstkontroll i Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
om portalen fortfarande visar det gamla namnet under namnbytet.

### Konfigurera .env-variabler

För att köra kodexemplen i den här kursen behöver du skapa en `.env` fil 

För att göra det enklare kan du kopiera den medföljande `.env.example` filen:

```bash
cp .env.example .env
``` 

Fyll i dessa distributionsinställningar:

| Variabel | Vad det är | Var du hittar det |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Din Foundry- **projekt** slutpunkt som slutar på `/api/projects/<project>` | Foundry-portalen → ditt projekt → **Översikt** → *Slutpunkter* |
| `FOUNDRY_MODEL` | Namnet på modelldistributionen som dina agenter körs på (till exempel `gpt-5.1`) | Foundry-portalen → **Modeller + slutpunkter** |
| `FOUNDRY_CODING_MODEL` | Distribution som används för kodning (är som standard `gpt-5-codex`) | Samma projekt → **Modeller + slutpunkter** |

### Skapa vektorlagret för medarbetare

Medarbetaragenten, överlämningsflödet och lektion 3 söker i en medarbetarkatalog som finns i ett
Microsoft Foundry- **vektorlager**. Skapa det en gång och kopiera ID:t som visas till din `.env`
som `VECTOR_STORE_ID` (körs från lagringsplatsens rotkatalog så att den hittar din `.env`):

```bash
python setup_vector_store.py
```

Båda konfigurationsalternativen laddar upp samma [`data/employees.md`](../data/employees.md) till ett nytt lager; kör bara ett av dem. Om du använder ditt eget lagringskonto kontrollerar du [behörigheterna för filsökning](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), inklusive **Storage Blob Data Contributor** för uppladdningar.

### Kör ett exempel

Varje agent kör sin egen lokala DevUI. Till exempel:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Öppna `http://localhost:8090`. Om DevUI ber om en bearer-token klistrar du in **den lokala DevUI-tokenen** från terminalen, inte dina Azure- eller GitHub-autentiseringsuppgifter. Prova ”Vem är chef för AI Engineering Team?” och kontrollera svaret mot [`data/employees.md`](../data/employees.md). Stoppa servern med Ctrl+C. Återanvänd vektorlagret för lektion 3; ta bort det och den uppladdade filen från projektet när du är klar med kursen.

## Agenterna i den här lektionen

Varje exempel är en fristående agent byggd med Microsoft Agent Framework. Tillsammans
implementerar de scenarierna som du utformade i [Lektion 1](../lesson-1-agent-design/README.md):

| Exempel | Scenario från lektion 1 | Använt verktyg | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenario 1 — Medarbetarsökning | Värdbaserad i Foundry **filsökning** i ett vektorlager | 8090 |
| `task-recommendation-agent.py` | Scenario 2 — Uppgiftsrekommendation | **GitHub MCP** server (värdbaserat MCP-verktyg) | 8095 |
| `azure-learning-agent.py` | Scenario 3 — Kodassistent (research) | **Microsoft Learn MCP** server (värdbaserat MCP-verktyg) | 8092 |
| `coding-agent.py` | Scenario 3 — Kodassistent (kod) | kodningsmodell direkt; inget Code Interpreter-verktyg | 8093 |
| `learning-recommendation-agent.py` | Stödjande agent | Learn MCP + resonemang | 8091 |
| `agent-orchestration.py` | Dirigerar frågor om personer, lärande och kodning (anropar inte GitHub) | Fleragents- **överlämning** orkestrering | 8094 |

Om du vill prova en överlämning startar du `python lesson-2-agent-development/agent-orchestration.py` och öppnar port 8094. Fråga ”Visa mig ett Python-exempel på en Azure-funktion med HTTP-utlösare.” Se hur triageringen överlämnar frågan till lärandeagenten för dokumentation och sedan till kodningsagenten för ett kodavsnitt. Granska den genererade koden innan du kör den själv.

> **Obs om uppgiftsrekommendationsagenten.** `task-recommendation-agent.py` behöver en
> `GITHUB_PERSONAL_ACCESS_TOKEN` i ditt `.env` (skapa en på
> <https://github.com/settings/personal-access-tokens/new>). Den läser en utvecklares senaste
> GitHub-incheckningar och öppna ärenden i den lagringsplats du anger. Använd en finkornig token med kort giltighetstid och skrivskyddad
> åtkomst till **Contents** och **Issues** endast för de önskade lagringsplatserna.
> Agenten vidarebefordrar tokenen via Foundry till GitHub. Klistra inte in den i DevUI.

Om du vill jämföra dessa agenter som körs i processen med en versionshanterad resurs i Foundry fortsätter du till [exemplen med sparade promptagenter och Microsoft Copilot-harness](./saved-agents/README.md). Om du vill låta en användare prata med en agent i stället för att skriva kan du läsa [Lektion 11: röstagenter](../lesson-11-voice-agents/README.md).

## Resurser

- [Översikt över Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Använd Microsoft Copilot-harness med promptagenter (förhandsversion)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tillkännagivande av Microsoft Copilot-harness och robusthet för värdbaserade agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter som drivs av Microsoft Copilot-harness i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Jämför deklarativa agenter och agenter med anpassad motor för Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrering av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollbaserad åtkomstkontroll i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->