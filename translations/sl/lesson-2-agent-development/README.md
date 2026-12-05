# Lekcija 2 Razvoj agentov

Dobrodošli v drugi lekciji tečaja "Gradnja AI agenta od nič do produkcije"!

V tej lekciji bomo pokrili:

- Orodja za ustvarjanje naših AI agentov
  
- Navodila za nastavitev naših razvojnih virov

- Najboljše prakse razvoja AI agentov
  
- Pregled kode za ustvarjanje naših AI agentov
  
Začnimo z ogledom orodij, ki jih bomo uporabljali za ustvarjanje naših AI agentov.

## Orodja in navodila za nastavitev

### Microsoft Foundry

Za dostop do velikih jezikovnih modelov (LLMs) bomo uporabljali [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry). Uporaba Foundry ima povezane stroške, zato se prosim prepričajte, da sledite navodilom za nastavitev računa, če dostop še nimate.

### OpenAI modeli

Vzorce kode agentov v tem tečaju so nastavljeni tako, da uporabljajo modele OpenAI preko [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry).

Uporabite ta vodič za učenje, kako implementirati model z uporabo Foundry: [Implementirajte Microsoft Foundry modele v portalu Foundry](https://learn.microsoft.com/azure/ai-foundry/foundry-models/how-to/deploy-foundry-models?view=foundry-classic)

Izberite en model iz serije GPT-5 (na primer `gpt-5.1`) za ta tečaj. Izogibajte se upokojene modele, kot so GPT-4o in GPT-4.1, ki prenehajo delovati leta 2026.

### Microsoft Agent Framework

Kot smo že omenili, bomo uporabljali [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) tako za ustvarjanje kot za orkestracijo naših AI agentov.

Potrebovali boste **Python 3.12 ali novejšo različico**. Za namestitev Microsoft Agent Framework in drugih potrebnih paketov zaženite naslednji ukaz v korenski mapi tega projekta:

```bash
pip install -r requirements.txt
```

### Avtentikacija z Azure

Agenti se avtenticirajo do Microsoft Foundry z vašimi Azure CLI poverilnicami
(`AzureCliCredential`), zato se morate prijaviti pred zagonom kakršnihkoli vzorcev:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Prepričajte se, da ima vaš račun vlogo **Azure AI uporabnika** (ali ekvivalentno) na Foundry
projektu, da lahko kliče API-je modelov in agentov.

### Nastavitev .env spremenljivk

Za zagon vzorcev kode v tem tečaju boste morali ustvariti datoteko `.env` v korenski mapi tega projekta.

Za lažje delo lahko kopirate priloženo datoteko `.env.example`:

```bash
cp .env.example .env
``` 

Nato vnesite dve spremenljivki, ki ju agenti berejo (`FoundryChatClient` ju zazna
samodejno):

| Spremenljivka | Kaj je | Kje jo najti |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Končna točka vašega Foundry **projekta**, ki se konča z `/api/projects/<project>` | Portal Foundry → vaš projekt → **Pregled** → *Končne točke* |
| `FOUNDRY_MODEL` | Ime nameščanja modela, na katerem tečejo vaši agenti (na primer `gpt-5.1`) | Portal Foundry → **Modeli + končne točke** |

### Ustvarite vektorsko shrambo za zaposlene

En primer — **Agent za iskanje zaposlenih** — išče v imeniku zaposlenih, ki je shranjen v
Microsoft Foundry **vektorski shrambi**. Ustvarite jo enkrat in kopirajte ID, ki ga izpiše, v vašo `.env`
kot `VECTOR_STORE_ID` (zaženite iz korena repozitorija, da uporabi vaš `.env`):

```bash
python lesson-2-agent-development/setup_vector_store.py
```

### Zaženite primer

Vsak agent poganja svoj lasten lokalni DevUI. Na primer:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Nato odprite izpisani URL `http://localhost:<port>` v vašem brskalniku, da se pogovarjate z agentom.

## Agentje v tej lekciji

Vsak primer je samostojen agent, zgrajen z Microsoft Agent Framework. Skupaj
izvajajo scenarije, ki ste jih oblikovali v [Lekcija 1](../lesson-1-agent-design/README.md):

| Primer | Scenarij Lekcije 1 | Orodje uporabljeno | Vrata |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenario 1 — Iskanje zaposlenih | Iskanje **datotek**, ki ga gosti Foundry, preko vektorskega skladišča | 8090 |
| `task-recommendation-agent.py` | Scenarij 2 — Priporočilo naloge | **GitHub MCP** strežnik (gostovano MCP orodje) | 8095 |
| `azure-learning-agent.py` | Scenarij 3 — Pomočnik za kodo (raziskave) | **Microsoft Learn MCP** strežnik (gostovano MCP orodje) | 8092 |
| `coding-agent.py` | Scenarij 3 — Pomočnik za kodo (koda) | **Code Interpreter** | 8093 |
| `learning-recommendation-agent.py` | Podporni agent | Learn MCP + sklepanje | 8091 |
| `agent-orchestration.py` | Povezuje scenarije skupaj | Orkestracija **predajanja** več-agentnega sistema | 8094 |

> **Opomba o agentu za priporočanje nalog.** `task-recommendation-agent.py` potrebuje
> `GITHUB_PERSONAL_ACCESS_TOKEN` v vašem `.env` (ustvarite ga na
> <https://github.com/settings/personal-access-tokens/new>). Bere nedavno
> aktivnost razvijalca na GitHub-u in priporoča 1–3 odprte zadeve, ki se ujemajo — točno po zasnovi scenarija 2.
> To je edini vzorec, ki kliče GitHub; ostali potrebujejo samo vaš projekt Foundry.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->