# 14 pamoka: ilgalaikė atmintis ir pakartotinai naudojami Foundry agentų įgūdžiai (peržiūra)

> **Būsena: peržiūra. Informacija patikrinta 2026 m. gruodžio 10 d..** Atminties saugyklos, atminties paieškos įrankis, Foundry
> įgūdžiai ir „Microsoft Copilot“ aplinka yra peržiūros funkcijos. Pavadinimai, apribojimai ir regionai gali
> keistis. Žr. [„Microsoft Azure“ peržiūros papildomas naudojimo sąlygas](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Ko išmoksite

- Kaip **atminties saugykla** išsaugo faktus apie naudotoją įvairiuose pokalbiuose ir kuo tai skiriasi nuo
  pokalbių saugojimo, aptarto [5 pamokoje](../lesson-5-hosted-agents-production/README.md).
- Kaip apriboti atmintį konkrečiam naudotojui, pridėti ją prie agento naudojant atminties paieškos įrankį ir ištrinti
  naudotojo atmintį.
- Kaip sukurti **įgūdį** (versijuojamą `SKILL.md` paketą), paskelbti 2 versiją ir pridėti prisegtą
  versiją prie agento.
- Kuo įgūdžiai skiriasi nuo įrankių ir MCP serverių, kuriuos valdėte [6 pamokoje](../lesson-6-toolbox/README.md).

## Būtinosios sąlygos

| Reikalavimas | Išsami informacija |
|------|--------|
| Foundry projektas | „Microsoft Foundry“ projektas atmintį palaikančiame regione (ir „Copilot“ aplinka įgūdžio pridėjimo veiksmui). Patikrinkite „Learn“ puslapius, nurodytus [Šaltiniuose](#sources). |
| Vaidmuo | Foundry User projekte |
| Pokalbių modelis | Modelio `gpt-5.1` diegimas (`FOUNDRY_MODEL`) |
| Įterpimų modelis | Įterpimų modelio diegimas tame pačiame projekte (`MEMORY_EMBEDDING_MODEL`). „Learn“ pavyzdyje naudojamas `text-embedding-3-small`. Prieš rinkdamiesi patikrinkite modelių naudojimo nutraukimo tvarkaraštį. |
| Įrankiai | Python 3.12+, prisijungta prie Azure CLI (`az login`), `azd` 1.40.2 arba naujesnė versija su plėtiniu `azure.ai.skills` 1.0.1 |
| Paketo versijos | `pip install -r requirements.txt` (naudoja `azure-ai-projects` 2.11.0) |
| Kaina | Už įterpimų modelio diegimą, modelio iškvietimus ir atminties išgavimą taikomi mokesčiai. Naudokite nedidelę talpą ir pabaigoje išvalykite išteklius. |

## 1. Sąvokos

### Atmintis ir pokalbių istorija

| | Pokalbių saugykla (5 pamokoje) | Atminties saugykla (šioje pamokoje, peržiūra) | Jūsų pačių saugoma istorija |
|---|---|---|---|
| Saugo | kiekvieną vieno pokalbio ėjimą | apibendrintus naudotojo faktus, santraukas ir išmoktas instrukcijas | tai, ką suprojektuojate |
| Saugojimo trukmė | Vienas pokalbis | Įvairūs pokalbiai, susieti su `scope` | kol ją ištrinsite |
| Išgavimas | Nėra (pakartojimas) | Automatiškai atlieka pokalbių modelis, tada įterpia, kad būtų galima ieškoti | Rašote jūs |
| Reikia | pokalbio ID | Pokalbių modelio, įterpimų modelio ir kiekvienam naudotojui priskirtos aprėpties | duomenų bazės ir gavimo kodo |
| Ištrynimas | Ištrinti pokalbį | `delete_scope` vienam naudotojui arba ištrinti saugyklą | Jūsų kodas |

Atmintį naudokite faktams, kuriuos agentas *išmoko* apie asmenį, saugoti. Prižiūrimoms
įmonės žinioms naudokite „Foundry IQ“ arba „AI Search“, o naudotojo dokumentams – failų paiešką.

### Įgūdžiai, įrankiai ir MCP

| | Įrankis arba MCP serveris ([6 pamoka](../lesson-6-toolbox/README.md)) | Įgūdis (šioje pamokoje, peržiūra) |
|---|---|---|
| Kas tai | Iškviečiamas galinis punktas, kuris *atlieka* veiksmą | Aplankas su `SKILL.md` kuris nurodo modeliui, *kaip* ką nors atlikti |
| Versijavimas | Įrankių rinkinio versijos | Nekeičiamos įgūdžių versijos ir keičiamas numatytasis įgūdis |
| Vykdo kodą | Taip, serveryje | Ne, tai instrukcijos (ir pasirenkami nuorodiniai failai) |

Įgūdį galima prisegti prie raginimo agento, naudojančio „Microsoft Copilot“ aplinką (peržiūra), pridėti prie
įrankių rinkinio arba atsisiųsti į agento projektą.

## 2. Atmintis

### Sukurkite įterpimų modelio diegimą

Atminties saugyklai reikia įterpimų modelio diegimo. Sukurkite jį savo Foundry paskyroje (diegimai priklauso
paskyrai, o ne prenumeratai). Šiai pamokai pakanka 1 talpos vieneto. Jei `Standard` nėra siūlomas
jūsų regione, naudokite `GlobalStandard`.

**„PowerShell“**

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

### Nustatykite aplinką

Nukopijuokite `.env.example`, užpildykite ir eksportuokite. Vienos sesijos pavyzdys:

**„PowerShell“**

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

### Sukurkite saugyklą ir agentą, tada paleiskite demonstraciją

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` sukuria atminties saugyklą (`MemoryStoreDefaultDefinition` su jūsų pokalbių ir įterpimų modeliais,
įjungtu naudotojo profiliu ir pokalbio santrauka) bei raginimo agentu, turinčiu `MemorySearchPreviewTool`. Įrankio
aprėptis yra `{{$userId}}`, kurią Foundry užpildo pagal `x-memory-user-id` antraštę, kurią siunčiate su kiekvienu iškvietimu.

`demo` vykdo tris pokalbius:

1. Alice sako esanti vegetarė, mėgstanti tamsaus skrudinimo kavą ir dirbanti su Python.
2. Scenarijus laukia **vieną kartą** (numatytoji reikšmė – 70 s) nes išgavimas vyksta asinchroniškai ir yra ribojamas pagal dažnį
   `update_delay`.
3. Naujame Alice pokalbyje klausiama, ką užsisakyti. Agentas prisimena jos faktus.
4. Naujame Bob pokalbyje užduodamas tas pats klausimas. Agentas apie jį nieko nežino.

Stebėta išvestis (sutrumpinta):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Peržiūrėkite ir ištrinkite naudotojo atmintį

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

Penki elementai apėmė profilio faktus, pokalbio santrauką ir du *procedūrinius* elementus (išmoktas
instrukcijas). Procedūrinė atmintis įjungta pagal numatytuosius parametrus, todėl tikėkitės daugiau nei vien įvestų faktų.

### Privatumas ir sauga

- Atminties saugyklose saugomi asmens duomenys. Informuokite naudotojus, kas saugoma, ir suteikite jiems galimybę tai ištrinti
  (`delete_scope` kiekvienam naudotojui; saugyklos ištrinti negrįžtamai).
- Naudokite `user_profile_details` jautriems duomenims neįtraukti ir `default_ttl_seconds` (nustatoma kuriant)
  automatinio galiojimo pabaigos parametro reikšmę.
- Atmintį gali užnuodyti raginimų injekcija. Naudokite „Content Safety“ ir atlikite priešiškus bandymus.
- Apribojimai: 100 aprėpčių vienoje saugykloje ir 10 000 atminčių vienoje aprėptyje. VNet nepalaikomas.

## 3. Įgūdžiai

Šiame aplanke esančios dvi įgūdžių versijos yra `skills/dev-onboarding/v1` ir `v2`. 2 versijoje pridėtas
privalomas saugumo mokymo žingsnis. Kiekviename aplanke yra `SKILL.md` su `name` ir `description` priekinė
dalis (abu be kabučių; pavadinimą sudaro mažosios raidės, skaitmenys ir brūkšneliai, ne daugiau kaip 64 simboliai).

### Naudojant azd

Komandų grupės pavadinimas yra `azd ai skill` (vienaskaitos). Priekinės dalies `name` reikšmė turi sutapti su įgūdžio pavadinimu,
todėl naudokite aplanko kopiją, kurios `name` pavadinimas sutampa su kuriamo įgūdžio pavadinimu.

**„PowerShell“**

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

`update` niekada nekeičia esamos versijos; ji sukuria kitą versiją. `--set-default-version` nustato
numatytąją versiją, kad būtų galima grąžinti ankstesnę.

### Naudojant SDK

`manage_skill.py` naudoja `project.beta.skills`. Jis supakuoja aplanką į ZIP failą (su `SKILL.md` archyvo
šaknyje), patikrina pavadinimą ir jį įkelia.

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

Įkėlus versiją ji taip pat tapo numatytąja, todėl norėdami grąžinti ankstesnę versiją paleiskite `default` .

### Pridėkite prie agento ir užduokite klausimą

Norint pridėti, reikia regiono ir projekto, kuriuose palaikoma „Microsoft Copilot“ aplinka (peržiūra). Prisekite
versiją, kad agentas jos nepakeistų pasikeitus numatytajai versijai:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Atsakyme buvo laikomasi įgūdžio kontrolinio sąrašo, įskaitant 2 versijos saugumo veiksmą. Aplinkos agentai
pasiekiami tik per jiems skirtą agento galinį punktą, o kiekvienam iškvietimui reikia pokalbio; tai
`ask` atlieka.

## 4. Išvalymas

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Ištrinkite įgūdžio agentą naudodami agentų API (`force`), tada ištrinkite įterpimų modelio diegimą:

**„PowerShell“**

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

## Trikčių šalinimas

| Požymis | Sprendimas |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Naudokite `--sku-name GlobalStandard`. |
| Antroje Alice sesijoje jos neprisimena | Išgavimas vyksta asinchroniškai. Palaukite ilgiau nei `MEMORY_UPDATE_DELAY`arba padidinkite `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` nepavyksta dėl autentifikavimo klaidos | azd naudoja atskirą prisijungimą: paleiskite `azd auth login`. SDK scenarijuje naudojama `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Naudokite `get_openai_client(agent_name=...)` kaip `manage_skill.py ask` daro. |
| `conversation parameter is required` | Pirmiausia sukurkite pokalbį ir perduokite jo ID. |
| Įgūdžio įkėlimas atmestas | Be kabučių `name` ir `description`, pavadinimas sutampa su įgūdžio pavadinimu, ne daugiau kaip 512 failų. |

## Kas patikrinta

**Tiesiogiai (2026 m. gruodžio 10 d., laikinas projektas, Šiaurės centrinė JAV dalis):** įterpimų modelio diegimo kūrimas,
atminties saugyklos ir agento kūrimas; prisiminimas įvairiuose vieno naudotojo pokalbiuose ir kito naudotojo izoliavimas;
`search_memories`, `delete_scope`, saugyklos ir agento ištrynimas; SDK įgūdžio kūrimas, antros versijos sukūrimas, sąrašo peržiūra,
versijos, numatytosios versijos pakeitimas, pridėjimas prie „Copilot“ aplinkos agento, vienas `ask`, ir ištrynimas; įterpimų modelio
diegimo ištrynimas.

**Tiesiogiai nepatikrinta:** azd `azd ai skill` komandos (bandymo
aplinkoje nepavyko autentifikuoti, todėl jos patikrintos tik neprisijungus, naudojantis CLI žinynu), `azd ai skill download`, taip pat
įgūdžio pridėjimas prie įrankių rinkinio.

**Neprisijungus:** `tests/test_memory_and_skills.py` patikrinami įgūdžio priekinės dalies metaduomenys ir versijos, README
komandos ir pagalbinės pavyzdinės priemonės be tinklo ryšio.

## Šaltiniai

- [Atmintis „Foundry Agent Service“](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Atminties kūrimas ir naudojimas](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Įgūdžiai](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Įrankių ir įgūdžių naudojimas su „Copilot“ aplinka](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Modelių naudojimo nutraukimo tvarkaraštis](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agentų įgūdžių formatas](https://agentskills.io)

## Tolesni veiksmai

Grįžkite į [5 pamoką](../lesson-5-hosted-agents-production/README.md) apie pokalbių saugyklą arba eikite
į [6 pamoką](../lesson-6-toolbox/README.md) apie įrankių valdymą ir įgūdžių pridėjimą prie įrankių rinkinio.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->