# Lekcija 14: Dugoročna memorija i veštine za ponovnu upotrebu za Foundry agente (pregled)

> **Status: pregled. Provereno na Learn-u 10. decembra 2026..** Skladišta memorije, alat za pretragu memorije, Foundry
> veštine i Microsoft Copilot harness su funkcije u pregledu. Nazivi, ograničenja i regioni mogu da se
> promene. Pogledajte [Dodatne uslove korišćenja za Microsoft Azure pretpreglede](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Šta ćete naučiti

- Kako **skladište memorije** čuva činjenice o korisniku između razgovora i po čemu se to razlikuje od
  skladištenja razgovora u [Lekciji 5](../lesson-5-hosted-agents-production/README.md).
- Kako da ograničite memoriju za svakog korisnika, povežete je sa agentom pomoću alata za pretragu memorije i izbrišete
  memorije korisnika.
- Kako da kreirate **veštinu** (verzionisani `SKILL.md` paket), objavite verziju 2 i povežete fiksiranu
  verziju sa agentom.
- Po čemu se veštine razlikuju od alatki i MCP servera kojima ste upravljali u [Lekciji 6](../lesson-6-toolbox/README.md).

## Preduslovi

| Potrebno | Detalji |
|------|--------|
| Foundry projekat | Microsoft Foundry projekat u regionu koji podržava memoriju (i Copilot harness za korak povezivanja veštine). Proverite stranice na Learn-u u odeljku [Izvori](#sources). |
| Uloga | Foundry User u projektu |
| Model za ćaskanje | Primena `gpt-5.1` modela (`FOUNDRY_MODEL`) |
| Model za ugrađivanje | Primena modela za ugrađivanje u istom projektu (`MEMORY_EMBEDDING_MODEL`). Primer na Learn-u koristi `text-embedding-3-small`. Pre izbora proverite raspored povlačenja modela iz upotrebe. |
| Alatke | Python 3.12+, prijava u Azure CLI (`az login`), `azd` 1.40.2 ili novija verzija sa proširenjem `azure.ai.skills` 1.0.1 |
| Paketi | `pip install -r requirements.txt` (koristi `azure-ai-projects` 2.11.0) |
| Cena | Obračunavaju se primena modela za ugrađivanje, pozivi modela i izdvajanje memorije. Ograničite kapacitet i očistite resurse na kraju. |

## 1. Osnovni pojmovi

### Memorija i istorija razgovora

| | Skladištenje razgovora (Lekcija 5) | Skladište memorije (ova lekcija, pregled) | Istorija koju sami čuvate |
|---|---|---|---|
| Sadrži | Svaki potez jednog razgovora | Sažete činjenice o korisniku, sažeci i naučena uputstva | Sve što osmislite |
| Trajanje | Jedan razgovor | Između razgovora, vezano za `scope` | Dok je ne izbrišete |
| Izdvajanje | Nema ga (ponovno reprodukovanje) | Automatski ga obavlja model za ćaskanje, a zatim se ugrađuje radi pretrage | Vi ga pišete |
| Potrebno | ID razgovora | Model za ćaskanje, model za ugrađivanje, opseg po korisniku | Baza podataka i kôd za pronalaženje |
| Brisanje | Izbrišite razgovor | `delete_scope` za jednog korisnika ili izbrišite skladište | Vaš kôd |

Koristite memoriju za činjenice koje je agent *naučio* o nekoj osobi. Koristite Foundry IQ ili AI Search za odabrane
informacije o preduzeću, a pretragu datoteka za lične dokumente korisnika.

### Veštine, alatke i MCP

| | Alatka ili MCP server ([Lekcija 6](../lesson-6-toolbox/README.md)) | Veština (ova lekcija, pregled) |
|---|---|---|
| Šta je to | Pozivna krajnja tačka koja *obavlja* neku radnju | Fascikla sa `SKILL.md` koje modelu govore *kako* da obavi neku radnju |
| Verzionisanje | Verzije alatke | Nepromенljive verzije veštine uz promenljivo podrazumevano izdanje |
| Pokreće kôd | Da, na serveru | Ne, to su uputstva (uz opcione referentne datoteke) |

Veština može da bude fiksirana u prompt agentu koji koristi Microsoft Copilot harness (pregled), povezana sa
kutijom alatki ili preuzeta u projekat agenta.

## 2. Memorija

### Kreirajte primenu modela za ugrađivanje

Skladištu memorije potrebna je primena modela za ugrađivanje. Kreirajte je u svom Foundry nalogu (primene se nalaze na
nalogu, a ne u pretplati). Kapacitet 1 je dovoljan za ovu lekciju. Ako `Standard` nije ponuđen
u vašem regionu, upotrebite `GlobalStandard`.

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

### Podesite okruženje

Kopirajte `.env.example`, popunite ga i izvezite. Primer za jednu sesiju:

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

### Kreirajte skladište i agenta, pa pokrenite demonstraciju

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` kreira skladište memorije (`MemoryStoreDefaultDefinition` sa vašim modelima za ćaskanje i ugrađivanje,
uz omogućene korisnički profil i sažetak ćaskanja) i prompt agenta sa `MemorySearchPreviewTool`. Opseg alatke je
opseg je `{{$userId}}`, koji Foundry popunjava iz `x-memory-user-id` zaglavlja koje šaljete pri svakom pozivu.

`demo` pokreće tri razgovora:

1. Alisa kaže da je vegetarijanka, da voli tamno prženu kafu i da radi u Python-u.
2. Skripta čeka **jednom** (podrazumevano 70 s) jer je izdvajanje asinhrono i odloženo pomoću
   `update_delay`.
3. U potpuno novom razgovoru Alisa pita šta da naruči. Agent se priseća njenih podataka.
4. U novom razgovoru Bob postavlja isto pitanje. Agent ne zna ništa o njemu.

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

Pet stavki obuhvatalo je činjenice iz profila, sažetak ćaskanja i dve *proceduralne* stavke (naučena
uputstva). Proceduralna memorija je podrazumevano uključena, zato očekujte više od činjenica koje ste uneli.

### Privatnost i bezbednost

- Skladišta memorije sadrže lične podatke. Obavestite korisnike šta se čuva i omogućite im da to izbrišu
  (`delete_scope` za svakog korisnika; brisanje skladišta je nepovratno).
- Koristite `user_profile_details` da biste izuzeli osetljive podatke, a `default_ttl_seconds` (podešeno pri kreiranju)
  za automatski istek.
- Memorija može biti zatrovana ubrizgavanjem prompta. Koristite Content Safety i testirajte je protivničkim scenarijima.
- Ograničenja: 100 opsega po skladištu i 10.000 memorija po opsegu. Nije podržano uz VNet.

## 3. Veštine

Dve verzije veština u ovoj fascikli su `skills/dev-onboarding/v1` i `v2`. Verzija 2 dodaje
obavezni korak bezbednosne obuke. Svaka fascikla sadrži `SKILL.md` sa `name` i `description` front
matter (bez navodnika; naziv se sastoji od malih slova, cifara i crtica, najviše 64 znaka).

### Uz azd

Grupa komandi je u `azd ai skill` (jednini). Polje front matter `name` mora da odgovara nazivu veštine,
zato koristite kopiju fascikle čiji se `name` poklapa sa veštinom koju kreirate.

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

`update` nikad ne menja postojeću verziju; kreira sledeću. `--set-default-version` postavlja
podrazumevanu verziju za vraćanje na prethodnu.

### Uz SDK

`manage_skill.py` koristi `project.beta.skills`. On kompresuje fasciklu (sa `SKILL.md` u korenu arhive
i), proverava naziv i otprema je.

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

Otpremanje verzije postavlja je i kao podrazumevanu, zato pokrenite `default` kada želite da se vratite na prethodnu verziju.

### Povežite je sa agentom i postavite pitanje

Za povezivanje su potrebni region i projekat koji podržavaju Microsoft Copilot harness (pregled). Fiksirajte
verziju da se agent ne bi menjao kada se promeni podrazumevana verzija:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Odgovor je pratio kontrolni spisak veštine, uključujući bezbednosni korak iz verzije 2. Harness agenti su
dostupni samo preko sopstvene krajnje tačke agenta i zahtevaju razgovor pri svakom pozivu, čime
`ask` se upravlja.

## 4. Čišćenje

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Izbrišite agenta veštine pomoću API-ja agenata (`force`), a zatim izbrišite primenu modela za ugrađivanje:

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

## Rešavanje problema

| Simptom | Rešenje |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Koristite `--sku-name GlobalStandard`. |
| Druga Alisina sesija ne priseća se | Izdvajanje je asinhrono. Sačekajte duže od `MEMORY_UPDATE_DELAY`ili povećajte `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` ne uspeva uz grešku pri autentifikaciji | azd koristi zasebnu prijavu: pokrenite `azd auth login`. Skripta SDK-a koristi `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Koristite `get_openai_client(agent_name=...)` kao `manage_skill.py ask` što to čini. |
| `conversation parameter is required` | Prvo kreirajte razgovor i prosledite njegov ID. |
| Otpremanje veštine je odbijeno | Bez navodnika `name` i `description`, naziv je jednak nazivu veštine, najviše 512 datoteka. |

## Šta je provereno

**Uživo (10. decembra 2026, privremeni projekat, Северни централни део САД):** kreiranje primene modela za ugrađivanje,
skladišta memorije i agenta; prisećanje između razgovora za jednog korisnika i izolacija za drugog;
`search_memories`, `delete_scope`, brisanje skladišta i agenta; kreiranje veštine pomoću SDK-a, druga verzija, listanje
verzija, promena podrazumevane verzije, povezivanje sa Copilot harness agentom, jedan `ask`, i brisanje primene modela za ugrađivanje
.

**Nije provereno uživo:** komande `azd ai skill` nisu (autentifikacija za azd nije uspela u testnom
okruženju, pa su komande proverene van mreže samo prema pomoći CLI-ja), `azd ai skill download`, kao ni
povezivanje veštine sa kutijom alatki.

**Van mreže:** `tests/test_memory_and_skills.py` su provereni front matter i verzije veštine, README
komande i pomoćne funkcije primera, bez mreže.

## Izvori

- [Memorija u Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Kreiranje i korišćenje memorije](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Veštine](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Korišćenje alatki i veština uz Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Raspored povlačenja modela iz upotrebe](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Format Agent Skills](https://agentskills.io)

## Sledeći koraci

Vratite se na [Lekciju 5](../lesson-5-hosted-agents-production/README.md) za skladištenje razgovora ili pređite
na [Lekciju 6](../lesson-6-toolbox/README.md) da biste upravljali alatkama i povezali veštine sa kutijom alatki.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Изјава о одрицању одговорности**:
Овај документ је преведен коришћењем услуге за аутоматски превод [Co-op Translator](https://github.com/Azure/co-op-translator). Иако тежимо тачности, имајте у виду да аутоматски преводи могу садржати грешке или нетачности. Оригинални документ на његовом изворном језику треба сматрати ауторитативним извором. За критичне информације препоручује се професионални људски превод. Нисмо одговорни за било каква неспоразума или погрешна тумачења која произилазе из коришћења овог превода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->