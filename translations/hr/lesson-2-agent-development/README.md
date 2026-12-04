# Lekcija 2 Razvoj Agenta

Dobrodošli u drugu lekciju tečaja "Izgradnja AI Agenta od Nule do Produkcije"!

U ovoj lekciji ćemo pokriti:

- Alate za stvaranje naših AI Agenata
  
- Upute za postavljanje naših razvojnih resursa

- Najbolje prakse za razvoj AI Agenata
  
- Pregled koda za stvaranje naših AI Agenata
  
Počnimo tako da pogledamo alate koje ćemo koristiti za stvaranje naših AI Agenata.

## Alati i upute za postavljanje

### Microsoft Foundry

Za pristup velikim jezičnim modelima (LLM) koristit ćemo [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry). Korištenje Foundry-ja ima povezane troškove, pa vas molimo da slijedite upute za postavljanje računa ako već nemate pristup.

### OpenAI modeli

Primjeri koda agenata u ovom tečaju su postavljeni za korištenje OpenAI modela putem [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry).

Koristite ovaj vodič kako biste naučili kako implementirati model koristeći Foundry: [Deploy Microsoft Foundry Models in the Foundry portal](https://learn.microsoft.com/azure/ai-foundry/foundry-models/how-to/deploy-foundry-models?view=foundry-classic)

Odaberite jedan model iz serije GPT-5 (na primjer `gpt-5.1`) za ovaj tečaj. Izbjegavajte modele koji su povučeni poput GPT-4o i GPT-4.1, koji dosežu kraj životnog vijeka 2026. godine.

### Microsoft Agent Framework

Kao što je ranije spomenuto, koristit ćemo [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) za stvaranje i orkestraciju naših AI Agenata.

Trebat će vam **Python 3.12 ili noviji**. Da biste instalirali Microsoft Agent Framework i druge potrebne pakete, pokrenite sljedeću naredbu dok ste u korijenskom direktoriju ovog projekta:

```bash
pip install -r requirements.txt
```

### Autentikacija s Azureom

Agenti se autentificiraju na Microsoft Foundry koristeći vaše Azure CLI vjerodajnice
(`AzureCliCredential`), pa se morate prijaviti prije pokretanja bilo kojeg primjera:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Provjerite ima li vaš račun ulogu **Azure AI User** (ili ekvivalentnu) na Foundry
projektu kako bi mogao pozivati modele i API-je agenata.

### Postavljanje .env varijabli

Da biste pokrenuli primjere koda u ovom tečaju, morat ćete stvoriti `.env` datoteku u korijenskom direktoriju ovog projekta.

Da bi vam olakšali, možete kopirati priloženu `.env.example` datoteku:

```bash
cp .env.example .env
``` 

Zatim ispunite dvije varijable koje agenti čitaju (`FoundryChatClient` ih
automatski preuzima):

| Varijabla | Što je to | Gdje je pronaći |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Vaša Foundry **projektnu** krajnju točku, završava s `/api/projects/<project>` | Foundry portal → vaš projekt → **Pregled** → *Krajnje točke* |
| `FOUNDRY_MODEL` | Ime nameštenog modela na kojem vaši agenti rade (na primjer `gpt-5.1`) | Foundry portal → **Modeli + krajnje točke** |

### Stvorite vektorsku pohranu za zaposlenike

Jedan uzorak — **Agent za pretraživanje zaposlenika** — pretražuje imenik zaposlenika koji se nalazi u
Microsoft Foundry **vektorskoj pohrani**. Kreirajte je jednom i kopirajte ID koji ispisuje u vaš `.env`
kao `VECTOR_STORE_ID` (pokrenite sa korijena repozitorija kako bi prepoznao vaš `.env`):

```bash
python lesson-2-agent-development/setup_vector_store.py
```

### Pokrenite primjer

Svaki agent pokreće svoj lokalni DevUI. Na primjer:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Zatim otvorite ispisani `http://localhost:<port>` URL u vašem pregledniku da biste razgovarali s agentom.

## Agenti u ovoj lekciji

Svaki primjer je samostalni agent izgrađen pomoću Microsoft Agent Frameworka. Zajedno oni
implementiraju scenarije koje ste dizajnirali u [Lekciji 1](../lesson-1-agent-design/README.md):

| Primjer | Scenarij iz Lekcije 1 | Korišteni alat | Port |
|--------|---------------------|---------------|------|
| `employee-search-agent.py` | Scenarij 1 — Pretraživanje zaposlenika | Foundry hostirani **file search** preko vector storea | 8090 |
| `task-recommendation-agent.py` | Scenarij 2 — Preporuka zadataka | **GitHub MCP** poslužitelj (hostirani MCP alat) | 8095 |
| `azure-learning-agent.py` | Scenarij 3 — Asistent za kod (istraživanje) | **Microsoft Learn MCP** poslužitelj (hostirani MCP alat) | 8092 |
| `coding-agent.py` | Scenarij 3 — Asistent za kod (kod) | **Code Interpreter** | 8093 |
| `learning-recommendation-agent.py` | Podržavajući agent | Learn MCP + rezoniranje | 8091 |
| `agent-orchestration.py` | Povezuje scenarije zajedno | Višeagentna **predaja** orkestracija | 8094 |

> **Napomena o agentu za preporuku zadataka.** `task-recommendation-agent.py` treba
> `GITHUB_PERSONAL_ACCESS_TOKEN` u vašem `.env` (kreirajte jedan na
> <https://github.com/settings/personal-access-tokens/new>). Čita nedavnu
> GitHub aktivnost programera i preporučuje 1–3 otvorena problema koji odgovaraju — upravo dizajnu Scenarija 2.
> Ovo je jedini primjer koji poziva GitHub; ostali trebaju samo vaš Foundry projekt.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->