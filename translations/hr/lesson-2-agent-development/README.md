# Lekcija 2: Razvoj agenata

U 1. lekciji povezali ste pitanja tijekom uvođenja u posao s alatima. Ovdje ćete konfigurirati svoj prvi lokalni agent, provjeriti odgovor u direktoriju zaposlenika i vidjeti kako koordinator prosljeđuje zahtjev specijaliziranom agentu.

## Alati i upute za postavljanje

### Microsoft Foundry

Primjeri se izvode u vašem Python procesu i koriste [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) za izvođenje modela i alate smještene u oblaku. Otvaranjem njihova DevUI-ja ne postavlja se agent. Slanje poruka i pohrana datoteka mogu uzrokovati troškove.

### OpenAI modeli

Primjeri koda agenata u ovom tečaju konfigurirani su za upotrebu OpenAI modela putem [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Slijedite upute za [postavljanje resursa Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) da biste postavili `gpt-5.1` za razgovor. Za zahtjeve povezane s programiranjem postavite i `gpt-5-codex` u istom projektu. Zabilježite **nazive implementacija**, koji ne moraju biti jednaki nazivima modela.

### Microsoft Agent Framework

Kao što je ranije spomenuto, koristit ćemo [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) za izradu i orkestraciju naših AI agenata.

U korijenskom direktoriju repozitorija stvorite virtualno okruženje s **Pythonom 3.12 ili novijom verzijom** i aktivirajte ga. Zatim instalirajte zaključane pakete za tečaj:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autentifikacija uz Azure

Agenti se autentificiraju u Microsoft Foundryju pomoću vaših vjerodajnica za Azure CLI
(`AzureCliCredential`), stoga se morate prijaviti prije pokretanja bilo kojeg primjera:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Provjerite ima li vaš račun ulogu **Foundry User** u projektu Foundry kako bi mogao izrađivati
i testirati agente. Ta se uloga ranije zvala **Azure AI User**; ; njezin ID i temeljna
dopuštenja nisu se promijenili. Pogledajte [kontrolu pristupa utemeljenu na ulogama u Foundryju](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ako portal tijekom postupnog uvođenja promjene naziva još prikazuje stari naziv.

### Postavljanje varijabli .env

Da biste pokrenuli primjere koda u ovom tečaju, morat ćete stvoriti `.env` datoteku u korijenskom direktoriju ovog projekta. 

Kako biste si olakšali, možete kopirati priloženu `.env.example` datoteku:

```bash
cp .env.example .env
``` 

Unesite postavke tih implementacija:

| Varijabla | Što je to | Gdje je pronaći |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Krajnja točka projekta **Foundry** , koja završava s `/api/projects/<project>` | Portal Foundry → vaš projekt → **Pregled** → *Krajnje točke* |
| `FOUNDRY_MODEL` | Naziv implementacije modela koji vaši agenti koriste (na primjer `gpt-5.1`) | Portal Foundry → **Modeli + krajnje točke** |
| `FOUNDRY_CODING_MODEL` | Implementacija koja se upotrebljava za programiranje (zadano je `gpt-5-codex`) | Isti projekt → **Modeli + krajnje točke** |

### Stvorite spremište vektora zaposlenika

Agent za zaposlenike, tijek rada s prosljeđivanjem i Lekcija 3 pretražuju direktorij zaposlenika pohranjen u
Microsoft Foundry **spremištu vektora**. Stvorite ga jednom i kopirajte ID koji ispiše u svoju `.env`
kao `VECTOR_STORE_ID` (pokrenite iz korijenskog direktorija repozitorija kako bi prepoznao vaš `.env`):

```bash
python setup_vector_store.py
```

Obje ulazne točke za postavljanje prenose isti [`data/employees.md`](../data/employees.md) u novo spremište; pokrenite samo jednu. Ako upotrebljavate vlastiti račun za pohranu, provjerite [dopuštenja za pretraživanje datoteka](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), uključujući **Storage Blob Data Contributor** za prijenos.

### Pokrenite primjer

Svaki agent pokreće vlastiti lokalni DevUI. Na primjer:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Otvorite `http://localhost:8090`. Ako DevUI zatraži bearer token, zalijepite **token za lokalni DevUI** iz terminala, a ne svoje vjerodajnice za Azure ili GitHub. Pitajte „Tko je voditelj tima za AI inženjerstvo?” i usporedite odgovor s [`data/employees.md`](../data/employees.md). Zaustavite poslužitelj kombinacijom Ctrl+C. Ponovno upotrijebite spremište vektora u Lekciji 3; kada završite tečaj, uklonite ga i prenesenu datoteku iz projekta.

## Agenti u ovoj lekciji

Svaki je primjer samostalan agent izrađen pomoću Microsoft Agent Frameworka. Zajedno
implementiraju scenarije koje ste osmislili u [1. lekciji](../lesson-1-agent-design/README.md):

| Primjer | Scenarij iz 1. lekcije | Korišteni alat | Priključak |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenarij 1 — Pretraživanje zaposlenika | Smješten u Foundryju **pretraživanje datoteka** u spremištu vektora | 8090 |
| `task-recommendation-agent.py` | Scenarij 2 — Preporuka zadataka | **GitHub MCP** poslužitelj (MCP alat smješten u oblaku) | 8095 |
| `azure-learning-agent.py` | Scenarij 3 — Pomoćnik za kod (istraživanje) | **Microsoft Learn MCP** poslužitelj (MCP alat smješten u oblaku) | 8092 |
| `coding-agent.py` | Scenarij 3 — Pomoćnik za kod (programiranje) | Model za programiranje izravno; bez alata Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Pomoćni agent | Learn MCP + zaključivanje | 8091 |
| `agent-orchestration.py` | Usmjerava pitanja o ljudima, učenju i programiranju (ne poziva GitHub) | predaje zadataka **s više agenata** orkestracija | 8094 |

Da biste isprobali predaju zadatka, pokrenite `python lesson-2-agent-development/agent-orchestration.py` i otvorite priključak 8094. Pitajte „Pokaži mi primjer Python koda za Azure Function koja se aktivira putem HTTP-a.” Provjerite prosljeđuje li se zahtjev najprije agentu za učenje radi dokumentacije, a zatim agentu za programiranje radi isječka koda. Pregledajte generirani kod prije nego što ga sami pokrenete.

> **Napomena o agentu za preporuku zadataka.** `task-recommendation-agent.py` potreban je
> `GITHUB_PERSONAL_ACCESS_TOKEN` u vašem `.env` (izradite ga na
> <https://github.com/settings/personal-access-tokens/new>). Čita nedavne
> GitHub commitove i otvorene probleme u repozitoriju koji navedete. Upotrijebite kratkotrajni, detaljno ograničeni
> token s pristupom samo za čitanje za **Contents** i **Issues** samo u željenim repozitorijima.
> Agent prosljeđuje token GitHubu putem Foundryja. Nemojte ga zalijepiti u DevUI.

Da biste usporedili te agente koji se izvode u procesu s resursom s verzijama u Foundryju, nastavite na primjere [spremljenog agenta s promptom i Microsoft Copilot harnessom](./saved-agents/README.md). Da biste korisniku omogućili razgovor s agentom umjesto tipkanja, pogledajte [Lekciju 11: glasovni agenti](../lesson-11-voice-agents/README.md).

## Resursi

- [Pregled usluge Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s promptom u usluzi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Upotreba Microsoft Copilot harnessa s agentima s promptom (pretpregled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Najava Microsoft Copilot harnessa i otpornost agenata smještenih u oblaku](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti koje pokreće Microsoft Copilot harness u Copilot Studiju](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Usporedba deklarativnih agenata i agenata s prilagođenim mehanizmom za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija Microsoft Agent Frameworka s uslugom Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kontrola pristupa utemeljena na ulogama u Microsoft Foundryju](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->