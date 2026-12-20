# Lekcija 14: Dugoročno pamćenje i ponovno upotrebljive vještine za agente Foundry (pretpregled)

> **Status: pretpregled. Provjereno na Learnu 10. prosinca 2026..** Trgovine memorije, alat za pretraživanje memorije, vještine Foundry
> i Microsoft Copilot harness značajke su u pretpregledu. Nazivi, ograničenja i regije mogu se
> promijeniti. Pogledajte [Dodatne uvjete korištenja za pretpreglede usluge Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Što ćete naučiti

- Kako **trgovina memorije** čuva činjenice o korisniku između razgovora i po čemu se to razlikuje od
  pohrane razgovora iz [lekcije 5](../lesson-5-hosted-agents-production/README.md).
- Kako ograničiti opseg memorije po korisniku, povezati je s agentom pomoću alata za pretraživanje memorije i izbrisati
  memorije korisnika.
- Kako stvoriti **vještinu** (verzionirani `SKILL.md` paket), objaviti verziju 2 i povezati prikvačenu
  verziju s agentom.
- Po čemu se vještine razlikuju od alata i MCP poslužitelja kojima ste upravljali u [lekciji 6](../lesson-6-toolbox/README.md).

## Preduvjeti

| Potrebno | Pojedinosti |
|------|--------|
| Projekt Foundry | Projekt Microsoft Foundry u regiji koja podržava memoriju (i Copilot harness za korak povezivanja vještine). Provjerite stranice na Learnu u odjeljku [Izvori](#sources). |
| Uloga | Foundry User u projektu |
| Model za razgovor | Implementacija `gpt-5.1` modela (`FOUNDRY_MODEL`) |
| Model za ugrađivanje | Implementacija modela za ugrađivanje u istom projektu (`MEMORY_EMBEDDING_MODEL`). Primjer na Learnu koristi `text-embedding-3-small`. Prije odabira provjerite raspored povlačenja modela iz upotrebe. |
| Alati | Python 3.12+, prijava u Azure CLI (`az login`), `azd` 1.40.2 ili noviji s proširenjem `azure.ai.skills` 1.0.1 |
| Paketi | `pip install -r requirements.txt` (koristi `azure-ai-projects` 2.11.0) |
| Trošak | Implementacija modela za ugrađivanje, pozivi modela i izdvajanje memorije naplaćuju se. Održavajte kapacitet malim i na kraju očistite resurse. |

## 1. Pojmovi

### Memorija u odnosu na povijest razgovora

| | Pohrana razgovora (lekcija 5) | Trgovina memorije (ova lekcija, pretpregled) | Povijest koju sami pohranjujete |
|---|---|---|---|
| Sadrži | Svaki potez jednog razgovora | Sažete činjenice o korisniku, sažetke i naučene upute | Što god osmislite |
| Trajanje | Jedan razgovor | Između razgovora, uz ključ `scope` | Dok je ne izbrišete |
| Izdvajanje | Nema (ponovne reprodukcije) | Obavlja ga chat model, a zatim se sadržaj ugrađuje radi pretraživanja | Pišete sami |
| Potrebno je | ID razgovora | Chat model, model za ugrađivanje i opseg po korisniku | Baza podataka i kod za dohvaćanje |
| Brisanje | Izbrišite razgovor | `delete_scope` za jednog korisnika ili izbrišite trgovinu | Vaš kod |

Memoriju upotrebljavajte za činjenice koje je agent *naučio* o osobi. Za odabrano znanje tvrtke upotrijebite Foundry IQ ili AI Search, a za
vlastite dokumente korisnika pretraživanje datoteka.

### Vještine u odnosu na alate i MCP

| | Alat ili MCP poslužitelj ([lekcija 6](../lesson-6-toolbox/README.md)) | Vještina (ova lekcija, pretpregled) |
|---|---|---|
| Što je to | Pozivna krajnja točka koja *obavlja* nešto | Mapa s datotekom `SKILL.md` koja modelu govori *kako* nešto obaviti |
| Verzioniranje | Verzije alata | Nepromjenjive verzije vještine uz pomični zadani odabir |
| Izvršava kod | Da, na poslužitelju | Ne, to su upute (uz moguće referentne datoteke) |

Vještinu je moguće prikvačiti u agentu prompta koji koristi Microsoft Copilot harness (pretpregled), povezati s
alatom ili preuzeti u projekt agenta.

## 2. Memorija

### Stvorite implementaciju modela za ugrađivanje

Trgovini memorije potrebna je implementacija modela za ugrađivanje. Stvorite je u svojem računu Foundry (implementacije se nalaze na
računu, a ne u pretplati). Kapacitet 1 dovoljan je za ovu lekciju. Ako `Standard` nije ponuđen
u vašoj regiji, upotrijebite `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Postavite okruženje

Kopirajte `.env.example`, unesite vrijednosti i izvezite ih. Primjer za jednu sesiju:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### Stvorite trgovinu i agenta, a zatim pokrenite demonstraciju

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` stvara trgovinu memorije (`MemoryStoreDefaultDefinition` s vašim chat modelom i modelom za ugrađivanje,
uključenim korisničkim profilom i sažetkom razgovora) te agentom prompta s `MemorySearchPreviewTool`. Opseg alata je
postavljen na `{{$userId}}`, što Foundry popunjava iz `x-memory-user-id` zaglavlja koje šaljete pri svakom pozivu.

`demo` pokreće tri razgovora:

1. Alice kaže da je vegetarijanka, voli tamno prženu kavu i radi u Pythonu.
2. Skripta čeka **jednom** (zadano 70 s) jer je izdvajanje asinkrono i odgođeno pomoću
   `update_delay`.
3. U potpuno novom razgovoru Alice pita što naručiti. Agent se prisjeća njezinih činjenica.
4. U novom razgovoru Bob postavlja isto pitanje. Agent o njemu ne zna ništa.

Uočeni izlaz (skraćeno):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Pregledajte i izbrišite korisnikove memorije

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

Pet stavki obuhvaćalo je činjenice iz profila, sažetak razgovora i dvije *proceduralne* stavke (naučene
upute). Proceduralna memorija uključena je prema zadanim postavkama, stoga očekujte više od činjenica koje ste unijeli.

### Privatnost i sigurnost

- Trgovine memorije sadrže osobne podatke. Obavijestite korisnike o tome što se čuva i omogućite im brisanje
  (`delete_scope` po korisniku; brisanje trgovine nepovratno je).
- Upotrijebite `user_profile_details` za isključivanje osjetljivih podataka, a `default_ttl_seconds` (postavljeno pri stvaranju)
  za automatski istek.
- Memorija može biti zatrovana ubrizgavanjem upita. Upotrijebite Content Safety i testirajte je protivničkim scenarijima.
- Ograničenja: 100 opsega po trgovini i 10 000 memorija po opsegu. Nije podržano uz VNet.

## 3. Vještine

Dvije verzije vještine u ovoj mapi su `skills/dev-onboarding/v1` i `v2`. Verzija 2 dodaje
obvezni korak sigurnosne obuke. Svaka mapa sadrži `SKILL.md` s `name` i `description` prednjim
dijelom (oboje bez navodnika; naziv sadrži mala slova, znamenke i crtice, najviše 64 znaka).

### Uz azd

Grupa naredbi je u `azd ai skill` (jednini). Vrijednost u prednjem dijelu `name` mora biti jednaka nazivu vještine,
stoga upotrijebite kopiju mape čiji se `name` podudara s vještinom koju stvarate.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` nikad ne mijenja postojeću verziju; stvara sljedeću. `--set-default-version` postavlja
zadanu verziju za povratak na prethodnu.

### Uz SDK

`manage_skill.py` upotrebljava `project.beta.skills`. Komprimira mapu (s `SKILL.md` u korijenu arhive
,”), provjerava naziv i prenosi je.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

Prijenos verzije ujedno ju je postavio kao zadanu, stoga pokrenite `default` kada se želite vratiti na prethodnu verziju.

### Povežite s agentom i postavite pitanje

Za povezivanje je potrebna regija i projekt koji podržavaju Microsoft Copilot harness (pretpregled). Prikvačite
verziju kako se agent ne bi promijenio kada se promijeni zadana verzija:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Odgovor je slijedio kontrolni popis vještine, uključujući sigurnosni korak iz verzije 2. Agenti harness dostupni su
samo putem vlastite krajnje točke agenta i pri svakom pozivu zahtijevaju razgovor, čime upravlja
`ask` .

## 4. Očistite resurse

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Izbrišite agenta vještine pomoću API-ja agents (`force`), a zatim izbrišite implementaciju modela za ugrađivanje:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## Otklanjanje poteškoća

| Simptom | Rješenje |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Upotrijebite `--sku-name GlobalStandard`. |
| Aliceina druga sesija ne prisjeća se | Izdvajanje je asinkrono. Pričekajte dulje od `MEMORY_UPDATE_DELAY`, ili povećajte `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` ne uspijeva uz pogrešku provjere autentičnosti | azd ima vlastitu prijavu: pokrenite `azd auth login`. Skripta SDK-a upotrebljava `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Upotrijebite `get_openai_client(agent_name=...)` kao `manage_skill.py ask` što i radi. |
| `conversation parameter is required` | Najprije stvorite razgovor i proslijedite njegov ID. |
| Prijenos vještine odbijen | Bez navodnika `name` i `description`, naziv jednak nazivu vještine, najviše 512 datoteka. |

## Što je provjereno

**U stvarnom okruženju (10. prosinca 2026., privremeni projekt, North Central US):** stvaranje implementacije modela za ugrađivanje,
trgovine memorije i agenta; prisjećanje među razgovorima za jednog korisnika i izolacija za drugoga;
`search_memories`, `delete_scope`, brisanje trgovine i agenta; stvaranje vještine pomoću SDK-a, druga verzija, popis
verzija, promjena zadane verzije, povezivanje s agentom Copilot harness, jedan `ask`, i brisanje implementacije
modela.

**Nije provjereno u stvarnom okruženju:** naredbe `azd ai skill` azd (provjera autentičnosti nije uspjela u testnom
okruženju, stoga su provjerene izvanmrežno samo u odnosu na pomoć CLI-ja), `azd ai skill download`, kao i
povezivanje vještine s alatom.

**Izvanmrežno:** `tests/test_memory_and_skills.py` provjerava prednji dio vještine i verzije, naredbe u datoteci README
i pomoćne primjere, bez mrežne veze.

## Izvori

- [Memorija u Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Stvaranje memorije i njezina upotreba](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Vještine](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Upotreba alata i vještina uz Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Raspored povlačenja modela iz upotrebe](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Format Agent Skills](https://agentskills.io)

## Sljedeći koraci

Vratite se na [lekciju 5](../lesson-5-hosted-agents-production/README.md) za pohranu razgovora ili
prijeđite na [lekciju 6](../lesson-6-toolbox/README.md) da biste upravljali alatima i povezali vještine s alatom.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->