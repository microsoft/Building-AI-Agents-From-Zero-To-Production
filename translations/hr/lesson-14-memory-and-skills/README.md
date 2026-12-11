# Lekcija 14: Dugoročna memorija i vještine za ponovnu upotrebu za Foundry agente (pretpregled)

> **Status: pretpregled. Provjereno 10. prosinca 2026..** Spremišta memorije, alat za pretraživanje memorije, Foundry
> vještine i okruženje Microsoft Copilot značajke su u pretpregledu. Nazivi, ograničenja i regije mogu se
> promijeniti. Pogledajte [Dodatne uvjete korištenja za pretpreglede usluge Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Što ćete naučiti

- Kako **spremište memorije** čuva podatke o korisniku između razgovora i po čemu se razlikuje od
  pohrane razgovora u [Lekciji 5](../lesson-5-hosted-agents-production/README.md).
- Kako ograničiti memoriju po korisniku, priložiti je agentu pomoću alata za pretraživanje memorije i izbrisati
  memorije korisnika.
- Kako stvoriti **vještinu** (paket s verzijama `SKILL.md` paket), objaviti verziju 2 i priložiti određenu
  verziju agentu.
- Po čemu se vještine razlikuju od alata i MCP poslužitelja kojima ste upravljali u [Lekciji 6](../lesson-6-toolbox/README.md).

## Preduvjeti

| Potreba | Pojedinosti |
|------|--------|
| Projekt Foundry | Projekt Microsoft Foundry u regiji koja podržava memoriju (i okruženje Copilot za korak prilaganja vještine). Provjerite stranice Learn navedene u [Izvorima](#sources). |
| Uloga | Foundry User u projektu |
| Model za čavrljanje | Implementacija `gpt-5.1` modela (`FOUNDRY_MODEL`) |
| Model za ugrađivanje | Implementacija modela za ugrađivanje u istom projektu (`MEMORY_EMBEDDING_MODEL`). Primjer na Learnu koristi `text-embedding-3-small`. Prije odabira provjerite raspored povlačenja modela iz upotrebe. |
| Alati | Python 3.12+, prijavljena sesija Azure CLI-ja (`az login`), `azd` 1.40.2 ili noviji, s proširenjem `azure.ai.skills` 1.0.1 |
| Paketi | `pip install -r requirements.txt` (koristi `azure-ai-projects` 2.11.0) |
| Trošak | Naplaćuju se implementacija modela za ugrađivanje, pozivi modela i izdvajanje memorije. Ograničite kapacitet i očistite resurse na kraju. |

## 1. Pojmovi

### Memorija i povijest razgovora

| | Pohrana razgovora (Lekcija 5) | Spremište memorije (ova lekcija, pretpregled) | Povijest koju sami pohranjujete |
|---|---|---|---|
| Sadrži | Svaku poruku jednog razgovora | Sažete činjenice o korisniku, sažetke i naučene upute | Što god osmislite |
| Trajanje | Jedan razgovor | Razgovore, prema ključu `scope` | Dok ga ne izbrišete |
| Izdvajanje | Nema (ponovne reprodukcije) | Automatski ga obavlja model za čavrljanje, a zatim se ugrađuje radi pretraživanja | Vi ga zapisujete |
| Potrebno je | ID razgovora | Model za čavrljanje, model za ugrađivanje i opseg po korisniku | Baza podataka i kod za dohvaćanje |
| Brisanje | Izbrišite razgovor | `delete_scope` za jednog korisnika ili izbrišite spremište | Vaš kod |

Memoriju koristite za činjenice koje je agent *naučio* o osobi. Za probrano
znanje tvrtke koristite Foundry IQ ili AI Search, a za korisnikove vlastite dokumente pretraživanje datoteka.

### Vještine, alati i MCP

| | Alat ili MCP poslužitelj ([Lekcija 6](../lesson-6-toolbox/README.md)) | Vještina (ova lekcija, pretpregled) |
|---|---|---|
| Što je to | Pozivna krajnja točka koja *obavlja* neku radnju | Mapa s datotekom `SKILL.md` koja modelu govori *kako* nešto učiniti |
| Upravljanje verzijama | Verzije alata | Nepromjenjive verzije vještina i promjenjiva zadana verzija |
| Pokreće kod | Da, na poslužitelju | Ne, to su upute (uz neobavezne referentne datoteke) |

Vještina se može fiksirati za agenta s promptom koji koristi okruženje Microsoft Copilot (pretpregled), priložiti
alatnom skupu ili preuzeti u projekt agenta.

## 2. Memorija

### Stvorite implementaciju modela za ugrađivanje

Spremište memorije zahtijeva implementaciju modela za ugrađivanje. Stvorite je u svom računu Foundry (implementacije se nalaze u
računu, a ne u pretplati). Za ovu lekciju dovoljan je kapacitet 1. Ako `Standard` nije ponuđen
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

Kopirajte `.env.example`, ispunite vrijednosti i izvezite ih. Primjer za jednu sesiju:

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

### Stvorite spremište i agenta, a zatim pokrenite demonstraciju

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` stvara spremište memorije (`MemoryStoreDefaultDefinition` s vašim modelima za čavrljanje i ugrađivanje,
omogućenom korisničkom profilom i sažetkom razgovora) te agentom s promptom i `MemorySearchPreviewTool`. Opseg alata je
postavljen na `{{$userId}}`, a Foundry ga popunjava iz `x-memory-user-id` zaglavlja koje šaljete pri svakom pozivu.

`demo` pokreće tri razgovora:

1. Alice kaže da je vegetarijanka, voli tamno prženu kavu i radi u Pythonu.
2. Skripta čeka **jednom** (zadano 70 s) jer je izdvajanje asinkrono i odgođeno pomoću
   `update_delay`.
3. U potpuno novom razgovoru Alice pita što naručiti. Agent se prisjeti njezinih podataka.
4. U novom razgovoru Bob postavlja isto pitanje. Agent o njemu ništa ne zna.

Uočeni izlaz (skraćeno):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Pregledajte i izbrišite memorije korisnika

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
upute). Proceduralna memorija uključena je prema zadanim postavkama, pa očekujte više od činjenica koje ste upisali.

### Privatnost i sigurnost

- Spremišta memorije sadrže osobne podatke. Obavijestite korisnike o tome što se čuva i omogućite im brisanje
  (`delete_scope` po korisniku; brisanje spremišta ne može se poništiti).
- Upotrijebite `user_profile_details` da biste isključili osjetljive podatke, a `default_ttl_seconds` (postavljenu pri stvaranju)
  za automatski istek.
- Memorija može biti zatrovana ubrizgavanjem prompta. Upotrijebite Content Safety i provodite testove s neprijateljskim unosima.
- Ograničenja: 100 opsega po spremištu i 10 000 memorija po opsegu. Nije podržano s VNetom.

## 3. Vještine

Dvije verzije vještine u ovoj mapi su `skills/dev-onboarding/v1` i `v2`. Verzija 2 dodaje
obavezni korak sigurnosne obuke. Svaka mapa sadrži datoteku `SKILL.md` s `name` i `description` prednjim
metapodacima (bez navodnika; naziv sadrži mala slova, znamenke i crtice, a najviše 64 znaka).

### Uz azd

Naziv grupe naredbi je `azd ai skill` (u jednini). Metapodatak `name` mora biti jednak nazivu vještine,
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
zadanu verziju radi vraćanja na prethodnu.

### Uz SDK

`manage_skill.py` upotrebljava `project.beta.skills`. Komprimira mapu (s datotekom `SKILL.md` u korijenu arhive
mape), provjerava naziv i prenosi je.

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

Prijenos verzije ujedno ju je postavio kao zadanu, stoga pokrenite `default` kada želite vratiti prethodnu verziju.

### Priložite agentu i postavite pitanje

Za prilaganje su potrebni regija i projekt koji podržavaju okruženje Microsoft Copilot (pretpregled). Fiksirajte
verziju kako se agent ne bi mijenjao pri promjeni zadane verzije:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Odgovor je slijedio kontrolni popis vještine, uključujući sigurnosni korak iz verzije 2. Agenti okruženja
dostupni su samo putem vlastite krajnje točke agenta i pri svakom pozivu trebaju razgovor, čime se
`ask` upravlja.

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
| Druga sesija Alice ne prisjeća se podataka | Izdvajanje je asinkrono. Pričekajte dulje od `MEMORY_UPDATE_DELAY`ili povećajte `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` ne uspijeva uz pogrešku provjere autentičnosti | azd ima vlastitu prijavu: pokrenite `azd auth login`. Skripta SDK-a upotrebljava `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Upotrijebite `get_openai_client(agent_name=...)` kao `manage_skill.py ask` što i čini. |
| `conversation parameter is required` | Najprije stvorite razgovor i proslijedite njegov ID. |
| Prijenos vještine odbijen | Bez navodnika `name` i `description`, naziv jednak nazivu vještine, najviše 512 datoteka. |

## Što je provjereno

**U stvarnom okruženju (10. prosinca 2026., privremeni projekt, North Central US):** stvaranje implementacije modela za ugrađivanje,
spremišta memorije i agenta; prisjećanje podataka iz razgovora za jednog korisnika i izolacija za drugog;
`search_memories`, `delete_scope`, brisanje spremišta i agenta; stvaranje vještine SDK-om, druga verzija, popis
verzija, promjena zadane verzije, prilaganje agentu okruženja Copilot, jedan `ask`i brisanje implementacije
modela.

**Nije provjereno u stvarnom okruženju:** naredbe `azd ai skill` naredbi (autentifikacija azd-a nije uspjela u testnom
okruženju, pa su provjerene samo izvan mreže prema pomoći za CLI), `azd ai skill download`, kao i
prilaganje vještine alatnom skupu.

**Izvan mreže:** `tests/test_memory_and_skills.py` provjerava prednje metapodatke i verzije vještine, naredbe u README-u
i pomoćne funkcije primjera, bez mrežne veze.

## Izvori

- [Memorija u usluzi Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Stvaranje memorije i njezina upotreba](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Vještine](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Upotreba alata i vještina s okruženjem Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Raspored povlačenja modela iz upotrebe](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Format Agent Skills](https://agentskills.io)

## Sljedeći koraci

Vratite se na [Lekciju 5](../lesson-5-hosted-agents-production/README.md) za pohranu razgovora ili prijeđite na
na [Lekciju 6](../lesson-6-toolbox/README.md) za upravljanje alatima i prilaganje vještina alatnom skupu.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->