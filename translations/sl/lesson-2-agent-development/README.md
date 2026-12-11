# Lekcija 2: razvoj agentov

V 1. lekciji ste vprašanja ob uvajanju zaposlenih povezali z orodji. Tukaj boste nastavili svojega prvega lokalnega agenta, preverili odgovor glede na imenik zaposlenih in videli, kako koordinator preda zahtevo specializiranemu agentu.

## Orodja in navodila za nastavitev

### Microsoft Foundry

Vzorci se izvajajo v vašem procesu Python in uporabljajo [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) za sklepanje modela in gostovana orodja. Če odprete njihov DevUI, s tem agenta ne uvedete. Pošiljanje sporočil in shranjevanje datotek lahko povzročita stroške.

### Modeli OpenAI

Vzorci kode agentov v tem tečaju so nastavljeni za uporabo modelov OpenAI prek storitve [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Upoštevajte navodila v razdelku [Nastavitev virov Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) za uvedbo `gpt-5.1` za klepet. Za zahteve glede kodiranja uvedite tudi `gpt-5-codex` v istem projektu. Zabeležite si **imena uvedb**, ki se lahko razlikujejo od imen modelov.

### Microsoft Agent Framework

Kot smo že omenili, bomo uporabljali [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) za ustvarjanje in orkestriranje naših agentov UI.

V korenski mapi repozitorija ustvarite navidezno okolje s programom **Python 3.12 ali novejšo različico** in ga aktivirajte. Nato namestite zaklenjene pakete za tečaj:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Preverjanje pristnosti v Azure

Agenti se za preverjanje pristnosti v storitvi Microsoft Foundry uporabljajo vaše poverilnice Azure CLI
(`AzureCliCredential`), zato se pred zagonom katerega koli vzorca prijavite:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Prepričajte se, da ima vaš račun v projektu Foundry vlogo **Foundry User** da lahko ustvarja
in preizkuša agente. Ta vloga se je prej imenovala **Azure AI User**; ; njen ID vloge in osnovna
dovoljenja so nespremenjena. Oglejte si [nadzor dostopa na podlagi vlog v Foundryju](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
če je med uvajanjem preimenovanja na portalu še vedno prikazano staro ime.

### Nastavitev spremenljivk .env

Če želite zagnati vzorce kode v tem tečaju, morate ustvariti datoteko `.env` v korenski mapi tega projekta. 

Za lažji začetek lahko kopirate priloženo `.env.example` datoteko:

```bash
cp .env.example .env
``` 

Izpolnite te nastavitve za uvedbo:

| Spremenljivka | Kaj je to | Kje jo najdete |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Končna točka vašega projekta **Foundry** , ki se konča z `/api/projects/<project>` | Portal Foundry → vaš projekt → **Pregled** → *Končne točke* |
| `FOUNDRY_MODEL` | Ime uvedbe modela, na katerem delujejo vaši agenti (na primer `gpt-5.1`) | Portal Foundry → **Modeli in končne točke** |
| `FOUNDRY_CODING_MODEL` | Uvedba, uporabljena za kodiranje (privzeta vrednost je `gpt-5-codex`) | Isti projekt → **Modeli in končne točke** |

### Ustvarjanje vektorske shrambe zaposlenih

Agent za zaposlene, potek dela s predajo in 3. lekcija iščejo po imeniku zaposlenih, shranjenem v
Microsoft Foundry **vektorski shrambi**. Ustvarite jo enkrat in kopirajte ID, ki ga izpiše, v svojo `.env`
kot `VECTOR_STORE_ID` (zaženite iz korenske mape repozitorija, da bo zaznal vaš `.env`):

```bash
python setup_vector_store.py
```

Oba načina nastavitve naložita isto datoteko [`data/employees.md`](../data/employees.md) v novo shrambo; zaženite samo enega. Če uporabljate svoj račun za shranjevanje, preverite [dovoljenja za iskanje po datotekah](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), vključno z dovoljenjem **Storage Blob Data Contributor** za nalaganje.

### Zagon vzorca

Vsak agent uporablja svoj lokalni DevUI. Na primer:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Odprite `http://localhost:8090`. Če DevUI zahteva žeton nosilca, prilepite **žeton lokalnega DevUI** iz terminala, ne svojih poverilnic Azure ali GitHub. Poskusite z vprašanjem »Kdo vodi ekipo za inženiring UI?« in odgovor preverite glede na [`data/employees.md`](../data/employees.md). Strežnik zaustavite s Ctrl+C. Vektorsko shrambo znova uporabite v 3. lekciji; ko končate tečaj, jo odstranite skupaj z naloženo datoteko iz projekta.

## Agenti v tej lekciji

Vsak vzorec je samostojen agent, zgrajen z Microsoft Agent Framework. Skupaj
izvajajo scenarije, ki ste jih zasnovali v [1. lekciji](../lesson-1-agent-design/README.md):

| Vzorec | Scenarij iz 1. lekcije | Uporabljeno orodje | Vrata |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenarij 1 — Iskanje zaposlenih | gostovano v Foundryju **iskanje po datotekah** v vektorski shrambi | 8090 |
| `task-recommendation-agent.py` | Scenarij 2 — Priporočila za naloge | **GitHub MCP** strežnik (gostovano orodje MCP) | 8095 |
| `azure-learning-agent.py` | Scenarij 3 — Pomočnik za kodo (raziskovanje) | **Microsoft Learn MCP** strežnik (gostovano orodje MCP) | 8092 |
| `coding-agent.py` | Scenarij 3 — Pomočnik za kodo (koda) | neposredno model za kodiranje; brez orodja Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Podporni agent | Learn MCP + sklepanje | 8091 |
| `agent-orchestration.py` | Usmerja vprašanja o ljudeh, učenju in kodiranju (ne kliče GitHuba) | orkestracija **predaje** z več agenti | 8094 |

Če želite preizkusiti predajo, zaženite `python lesson-2-agent-development/agent-orchestration.py` in odprite vrata 8094. Vprašajte »Pokaži mi primer v Pythonu za funkcijo Azure, ki se sproži prek HTTP.« Preverite, ali triažni agent preda zahtevo učnemu agentu za dokumentacijo in nato kodirnemu agentu za delček kode. Ustvarjeno kodo preglejte, preden jo zaženete sami.

> **Opomba o agentu za priporočila nalog.** `task-recommendation-agent.py` potrebuje žeton
> `GITHUB_PERSONAL_ACCESS_TOKEN` v vašem `.env` (ustvarite ga na strani
> <https://github.com/settings/personal-access-tokens/new>). Bere nedavne
> zaveze GitHub in odprte težave v navedenem repozitoriju. Uporabite kratkotrajni žeton z omejenim obsegom
> s pravicami samo za branje za **Contents** in **Issues** ter dostopom samo do želenih repozitorijev.
> Agent posreduje žeton prek Foundryja v GitHub. Ne prilepite ga v DevUI.

Če želite te agente, ki se izvajajo v procesu, primerjati z različico vira v Foundryju, nadaljujte do primerov [shranjenega agenta s pozivom in ogrodja Microsoft Copilot](./saved-agents/README.md). Če želite uporabniku omogočiti pogovor z agentom namesto tipkanja, si oglejte [11. lekcijo: glasovni agenti](../lesson-11-voice-agents/README.md).

## Viri

- [Pregled storitve Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s pozivi v storitvi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Uporaba ogrodja Microsoft Copilot z agenti s pozivi (predogled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Napoved ogrodja Microsoft Copilot in odpornost gostovanih agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti, ki jih poganja ogrodje Microsoft Copilot v Copilot Studiu](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Primerjava deklarativnih agentov in agentov z mehanizmom po meri za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija Microsoft Agent Framework s storitvijo Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Nadzor dostopa na podlagi vlog v storitvi Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->