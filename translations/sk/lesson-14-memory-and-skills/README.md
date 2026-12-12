# Lekcia 14: Dlhodobá pamäť a opakovane použiteľné zručnosti pre agentov Foundry (ukážka)

> **Stav: ukážka. Informácie overené 10. decembra 2026.** Úložiská pamäte, nástroj na vyhľadávanie v pamäti, zručnosti Foundry
> a prostredie Microsoft Copilot sú všetko funkcie vo verzii Preview. Názvy, limity a oblasti sa môžu
> zmeniť. Pozrite si [Doplnkové podmienky používania pre ukážkové verzie služby Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Čo sa naučíte

- Ako **úložisko pamäte** uchováva fakty o používateľovi naprieč konverzáciami a čím sa líši od
  ukladania konverzácií v [lekcii 5](../lesson-5-hosted-agents-production/README.md).
- Ako nastaviť rozsah pamäte pre jednotlivých používateľov, pripojiť ju k agentovi pomocou nástroja na vyhľadávanie v pamäti a odstrániť
  spomienky používateľa.
- Ako vytvoriť **zručnosť** (verziovaný `SKILL.md` balík), publikovať verziu 2 a pripojiť pripnutú
  verziu k agentovi.
- Ako sa zručnosti líšia od nástrojov a serverov MCP, ktorých správu ste riešili v [lekcii 6](../lesson-6-toolbox/README.md).

## Predpoklady

| Požiadavka | Podrobnosti |
|------|--------|
| Projekt Foundry | Projekt Microsoft Foundry v oblasti, ktorá podporuje pamäť (a prostredie Copilot pri pripájaní zručnosti). Skontrolujte stránky Learn v časti [Zdroje](#sources). |
| Rola | Používateľ Foundry v projekte |
| Model chatu | Nasadenie `gpt-5.1` modelu (`FOUNDRY_MODEL`) |
| Model vkladania | Nasadenie modelu vkladania v tom istom projekte (`MEMORY_EMBEDDING_MODEL`). Príklad v Learn používa `text-embedding-3-small`. Pred výberom skontrolujte plán vyraďovania modelov. |
| Nástroje | Python 3.12+, prihlásený Azure CLI (`az login`), `azd` 1.40.2 alebo novší s rozšírením `azure.ai.skills` 1.0.1 |
| Balíky | `pip install -r requirements.txt` (používa `azure-ai-projects` 2.11.0) |
| Náklady | Nasadenie modelu vkladania, volania modelu a extrakcia pamäte sú spoplatnené. Udržujte kapacitu nízku a po dokončení zdroje odstráňte. |

## 1. Koncepty

### Pamäť a história konverzácií

| | Ukladanie konverzácií (lekcia 5) | Úložisko pamäte (táto lekcia, ukážka) | História, ktorú ukladáte sami |
|---|---|---|---|
| Obsahuje | Každé kolo jednej konverzácie | Zhrnuté fakty o používateľovi, súhrny a naučené pokyny | Čokoľvek, čo navrhnete |
| Životnosť | Jedna konverzácia | Naprieč konverzáciami, s kľúčom `scope` | Až do odstránenia |
| Extrakcia | Žiadna (opätovné prehratie) | Vykoná ju za vás model chatu a potom sa údaje vložia do vektorovej reprezentácie na vyhľadávanie | Napíšete ju vy |
| Vyžaduje | ID konverzácie | Model chatu, model vkladania, rozsah pre každého používateľa | Databázu a kód na vyhľadávanie |
| Odstránenie | Odstráňte konverzáciu | `delete_scope` pre jedného používateľa alebo odstráňte úložisko | Váš kód |

Pamäť použite na fakty, ktoré sa agent *naučil* o osobe. Na spravované
firemné znalosti použite Foundry IQ alebo AI Search a na vlastné dokumenty používateľa vyhľadávanie v súboroch.

### Zručnosti, nástroje a MCP

| | Nástroj alebo server MCP ([lekcia 6](../lesson-6-toolbox/README.md)) | Zručnosť (táto lekcia, ukážka) |
|---|---|---|
| Čo to je | Volateľný koncový bod, ktorý *vykonáva* nejakú činnosť | Priečinok so súborom `SKILL.md` ktorý modelu hovorí *ako* niečo urobiť |
| Správa verzií | Verzie nástrojov | Nemenné verzie zručností a predvolené nastavenie, ktoré možno meniť |
| Spúšťa kód | Áno, na serveri | Nie, ide o pokyny (a prípadné referenčné súbory) |

Zručnosť možno pripnúť k agentovi promptu, ktorý používa prostredie Microsoft Copilot (ukážka), pripojiť k
súprave nástrojov alebo stiahnuť do projektu agenta.

## 2. Pamäť

### Vytvorenie nasadenia modelu vkladania

Úložisko pamäte potrebuje nasadenie modelu vkladania. Vytvorte ho vo svojom účte Foundry (nasadenia sa nachádzajú v
účte, nie v predplatnom). Na túto lekciu stačí kapacita 1. Ak `Standard` nie je k dispozícii
vo vašej oblasti, použite `GlobalStandard`.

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

### Nastavenie prostredia

Skopírujte `.env.example`, doplňte údaje a exportujte ho. Príklad pre jednu reláciu:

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

### Vytvorte úložisko a agenta a potom spustite ukážku

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` vytvorí úložisko pamäte (`MemoryStoreDefaultDefinition` s vašimi modelmi chatu a vkladania,
so zapnutým používateľským profilom a súhrnom chatu) a prompt agenta s `MemorySearchPreviewTool`. Rozsah nástroja
je `{{$userId}}`, ktorý Foundry vyplní z `x-memory-user-id` hlavičky odosielanej pri každom volaní.

`demo` spustí tri konverzácie:

1. Alice povie, že je vegetariánka, má rada tmavo praženú kávu a pracuje v jazyku Python.
2. Skript počká **raz** (predvolene 70 s) pretože extrakcia prebieha asynchrónne a jej spustenie sa odkladá pomocou
   `update_delay`.
3. Úplne nová konverzácia s Alice sa pýta, čo si má objednať. Agent si spomenie na jej fakty.
4. Nová konverzácia s Bobom kladie rovnakú otázku. Agent o ňom nič nevie.

Pozorovaný výstup (skrátený):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Skontrolujte a odstráňte spomienky používateľa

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

Päť položiek zahŕňalo profilové fakty, súhrn chatu a dve *procedurálne* položky (naučené
pokyny). Procedurálna pamäť je predvolene zapnutá, preto očakávajte viac než len zadané fakty.

### Ochrana súkromia a bezpečnosť

- Úložiská pamäte obsahujú osobné údaje. Informujte používateľov o tom, čo sa ukladá, a umožnite im údaje odstrániť
  (`delete_scope` pre jednotlivých používateľov; odstránenie úložiska je nevratné).
- Použite `user_profile_details` na vylúčenie citlivých údajov a `default_ttl_seconds` (nastavené pri vytváraní)
  pre automatické uplynutie platnosti.
- Pamäť môže byť otrávená prostredníctvom injekcie promptu. Používajte Content Safety a testujte ju aj proti útočným vstupom.
- Limity: 100 rozsahov na úložisko a 10 000 spomienok na rozsah. Nepodporuje sa s VNet.

## 3. Zručnosti

Dve verzie zručnosti v tomto priečinku sú `skills/dev-onboarding/v1` a `v2`. Verzia 2 pridáva
povinný krok bezpečnostného školenia. Každý priečinok obsahuje súbor `SKILL.md` s `name` a `description` front
matter (bez úvodzoviek v oboch prípadoch; názov tvorí najviac 64 malých písmen, číslic a spojovníkov).

### Pomocou azd

Skupina príkazov je v `azd ai skill` (jednotnom čísle). Hodnota front matter `name` sa musí zhodovať s názvom zručnosti,
preto použite kópiu priečinka, ktorej `name` sa zhoduje s vytváranou zručnosťou.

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

`update` nikdy nemení existujúcu verziu; vytvorí ďalšiu. `--set-default-version` nastaví
predvolenú verziu na účely návratu k predchádzajúcej verzii.

### Pomocou SDK

`manage_skill.py` používa `project.beta.skills`. Zazipuje priečinok (so súborom `SKILL.md` v koreňovom priečinku archívu
koreňovom priečinku), skontroluje názov a nahrá ho.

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

Nahratie verzie ju zároveň nastavilo ako predvolenú, preto na návrat k predchádzajúcej verzii spustite `default` .

### Pripojenie k agentovi a položenie otázky

Pripojenie vyžaduje oblasť a projekt, ktoré podporujú prostredie Microsoft Copilot (ukážka). Pripnite
verziu, aby sa agent nezmenil pri zmene predvolenej verzie:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Odpoveď sa riadila kontrolným zoznamom zručnosti vrátane bezpečnostného kroku vo verzii 2. K agentom v prostredí sa
dá pristupovať iba cez ich vlastný koncový bod agenta a pri každom volaní potrebujú konverzáciu, čo
`ask` zabezpečuje.

## 4. Vyčistenie

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Odstráňte agenta zručnosti pomocou rozhrania API agentov (`force`), potom odstráňte nasadenie modelu vkladania:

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

## Riešenie problémov

| Príznak | Riešenie |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Použite `--sku-name GlobalStandard`. |
| Druhá relácia Alice si nič nepamätá | Extrakcia je asynchrónna. Počkajte dlhšie než `MEMORY_UPDATE_DELAY`alebo zvýšte `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` zlyhá s chybou overenia | azd používa vlastné prihlásenie: spustite `azd auth login`. Skript SDK používa `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Použite `get_openai_client(agent_name=...)` ako `manage_skill.py ask` pomôcku. |
| `conversation parameter is required` | Najskôr vytvorte konverzáciu a odovzdajte jej ID. |
| Nahratie zručnosti bolo odmietnuté | bez úvodzoviek `name` a `description`, názov sa zhoduje s názvom zručnosti, najviac 512 súborov. |

## Čo bolo overené

**Aktuálne (10. decembra 2026, jednorazový projekt, North Central US):** vytvorenie nasadenia modelu vkladania,
úložiska pamäte a agenta; vybavenie otázok naprieč konverzáciami pre jedného používateľa a izolácia údajov iného používateľa;
`search_memories`, `delete_scope`, odstránenie úložiska a agenta; vytvorenie zručnosti pomocou SDK, druhá verzia, výpis
verzií, zmena predvolenej verzie, pripojenie k agentovi prostredia Copilot, jedno `ask`a odstránenie nasadenia modelu vkladania
.

**Neoverené v živom prostredí:** príkazy `azd ai skill` príkazy (overenie azd v testovacom
prostredí zlyhalo, preto sa kontrolovali iba offline podľa pomocníka CLI), `azd ai skill download`, a
pripojenie zručnosti k súprave nástrojov.

**Offline:** `tests/test_memory_and_skills.py` kontroluje front matter a verzie zručnosti, príkazy v súbore README
a pomocné funkcie ukážky bez pripojenia k sieti.

## Zdroje

- [Pamäť v službe Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Vytvorenie a používanie pamäte](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Zručnosti](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Používanie nástrojov a zručností s prostredím Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Plán vyraďovania modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Formát Agent Skills](https://agentskills.io)

## Ďalšie kroky

Vráťte sa na [lekciu 5](../lesson-5-hosted-agents-production/README.md) kvôli ukladaniu konverzácií alebo prejdite
na [lekciu 6](../lesson-6-toolbox/README.md) kvôli správe nástrojov a pripájaniu zručností k súprave nástrojov.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->