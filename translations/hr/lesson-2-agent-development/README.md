# Razvoj agenata – lekcija 2

U 1. lekciji povezali ste pitanja o uvođenju u posao s alatima. Ovdje ćete konfigurirati svog prvog lokalnog agenta, provjeriti odgovor u odnosu na imenik zaposlenika i vidjeti kako koordinator prosljeđuje zahtjev specijaliziranom agentu.

## Alati i upute za postavljanje

### Microsoft Foundry

Primjeri se pokreću u vašem Python procesu i koriste [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) za zaključivanje modela i hostirane alate. Otvaranjem njihova DevUI-ja ne implementira se agent. Slanje poruka i pohrana datoteka mogu uzrokovati troškove.

### OpenAI modeli

Primjeri koda za agente u ovom tečaju postavljeni su tako da koriste OpenAI modele putem [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Slijedite upute [Postavljanje resursa u Microsoft Foundryju](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) kako biste implementirali `gpt-5.1` za chat. Za zahtjeve povezane s kodiranjem implementirajte i `gpt-5-codex` u istom projektu. Zabilježite **nazive implementacija**, koji ne moraju biti nazivi modela.

### Microsoft Agent Framework

Kao što je ranije spomenuto, koristit ćemo [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) za izradu i orkestraciju naših AI agenata.

U korijenskom direktoriju repozitorija stvorite virtualno okruženje s **Python 3.12 ili novijim** i aktivirajte ga. Zatim instalirajte fiksirane pakete za tečaj:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autentifikacija putem Azurea

Agenti se autentificiraju u Microsoft Foundryju pomoću vjerodajnica Azure CLI-ja
(`AzureCliCredential`), stoga se prije pokretanja bilo kojeg primjera morate prijaviti:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Provjerite ima li vaš račun ulogu **Foundry User** u projektu Foundry kako bi mogao izrađivati
i testirati agente. Ta se uloga prije zvala **Azure AI User**; ; njezin ID uloge i temeljna
dopuštenja nisu promijenjeni. Pogledajte [kontrolu pristupa utemeljenu na ulogama u Foundryju](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ako portal tijekom postupnog preimenovanja i dalje prikazuje stari naziv.

### Postavljanje varijabli .env

Da biste pokrenuli primjere koda u ovom tečaju, morat ćete stvoriti `.env` datoteku u korijenskom direktoriju ovog projekta. 

Radi jednostavnijeg postupka možete kopirati priloženu `.env.example` datoteku:

```bash
cp .env.example .env
``` 

Unesite ove postavke implementacije:

| Varijabla | Što je to | Gdje je pronaći |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Krajnja točka vašeg **projekta Foundry** , koja završava s `/api/projects/<project>` | Portal Foundry → vaš projekt → **Overview** → *Endpoints* |
| `FOUNDRY_MODEL` | Naziv implementacije modela na kojoj se pokreću vaši agenti (na primjer `gpt-5.1`) | Portal Foundry → **Models + endpoints** |
| `FOUNDRY_CODING_MODEL` | Implementacija koja se koristi za kodiranje (zadano je `gpt-5-codex`) | Isti projekt → **Models + endpoints** |

### Stvaranje vektorske pohrane zaposlenika

Agent za zaposlenike, tijek rada s predajom i 3. lekcija pretražuju imenik zaposlenika pohranjen u
vektorskoj pohrani u usluzi Microsoft Foundry **vektorska pohrana**. Stvorite je jednom i kopirajte ID koji se ispiše u svoju `.env`
kao `VECTOR_STORE_ID` (pokrenite iz korijenskog direktorija repozitorija kako bi preuzeo vaš `.env`):

```bash
python setup_vector_store.py
```

Obje mogućnosti postavljanja prenose istu [`data/employees.md`](../data/employees.md) u novu pohranu; pokrenite samo jednu. Ako koristite vlastiti račun za pohranu, provjerite [dopuštenja za pretraživanje datoteka](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), uključujući **Storage Blob Data Contributor** za prijenose.

### Pokretanje primjera

Svaki agent ima vlastiti lokalni DevUI. Na primjer:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Otvorite `http://localhost:8090`. Ako DevUI zatraži bearer token, zalijepite **lokalni token DevUI-ja** iz terminala, a ne svoje vjerodajnice za Azure ili GitHub. Isprobajte „Who manages the AI Engineering Team?” i provjerite odgovor u odnosu na [`data/employees.md`](../data/employees.md). Zaustavite poslužitelj pomoću Ctrl+C. Ponovno upotrijebite vektorsku pohranu u 3. lekciji; po završetku tečaja uklonite je i prenesenu datoteku iz projekta.

## Agenti u ovoj lekciji

Svaki je primjer samostalan agent izrađen pomoću Microsoft Agent Frameworka. Zajedno
implementiraju scenarije koje ste osmislili u [1. lekciji](../lesson-1-agent-design/README.md):

| Primjer | Scenarij iz 1. lekcije | Korišteni alat | Priključak |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenarij 1 — Pretraživanje zaposlenika | hostirani u Foundryju **pretraživanje datoteka** u vektorskoj pohrani | 8090 |
| `task-recommendation-agent.py` | Scenarij 2 — Preporuka zadataka | **GitHub MCP** poslužitelj (hostirani MCP alat) | 8095 |
| `azure-learning-agent.py` | Scenarij 3 — Pomoćnik za kodiranje (istraživanje) | **Microsoft Learn MCP** poslužitelj (hostirani MCP alat) | 8092 |
| `coding-agent.py` | Scenarij 3 — Pomoćnik za kodiranje (kod) | Model za kodiranje izravno; bez alata Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Pomoćni agent | Learn MCP + zaključivanje | 8091 |
| `agent-orchestration.py` | Usmjerava pitanja o ljudima, učenju i kodiranju (ne poziva GitHub) | predaja **više agenata** orkestracija | 8094 |

Da biste isprobali predaju, pokrenite `python lesson-2-agent-development/agent-orchestration.py` i otvorite priključak 8094. Zatražite „Show me a Python example of an HTTP-triggered Azure Function.” Provjerite predaje li trijaža zahtjev agentu za učenje radi dokumentacije, a zatim agentu za kodiranje radi isječka koda. Pregledajte generirani kod prije nego što ga sami pokrenete.

> **Napomena o agentu za preporuku zadataka.** `task-recommendation-agent.py` potreban je
> `GITHUB_PERSONAL_ACCESS_TOKEN` u vašem `.env` (izradite ga na adresi
> <https://github.com/settings/personal-access-tokens/new>). Čita nedavne
> GitHubove objave i otvorene probleme u repozitoriju koji navedete. Koristite kratkotrajni
> token s pristupom samo za čitanje za **Contents** i **Issues** samo u željenim repozitorijima.
> Agent prosljeđuje token putem Foundryja GitHubu. Nemojte ga lijepiti u DevUI.

Da biste usporedili te agente koji se izvode unutar procesa s verzioniranim resursom u Foundryju, prijeđite na primjere [agenata s spremljenim upitom i harnessa Microsoft Copilota](./saved-agents/README.md). Da biste korisniku omogućili razgovor s agentom umjesto tipkanja, pogledajte [11. lekciju: glasovni agenti](../lesson-11-voice-agents/README.md).

## Resursi

- [Pregled usluge Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s upitima u usluzi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Korištenje harnessa Microsoft Copilota s agentima s upitima (pretpregled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Najava harnessa Microsoft Copilota i otpornost hostiranih agenata](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti koje pokreće harness Microsoft Copilota u usluzi Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Usporedba deklarativnih agenata i agenata s prilagođenim mehanizmom za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija Microsoft Agent Frameworka s uslugom Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kontrola pristupa utemeljena na ulogama u usluzi Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->