# Lekce 14: Dlouhodobá paměť a opakovaně použitelné dovednosti pro agenty Foundry (náhled)

> **Stav: náhled. Informace ověřeny 10. prosince 2026.** Úložiště paměti, nástroj pro vyhledávání v paměti, dovednosti Foundry
> a harness Microsoft Copilot jsou funkce ve verzi Preview. Názvy, limity a oblasti se mohou
> změnit. Viz [Doplňující podmínky použití pro Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Co se naučíte

- Jak **úložiště paměti** uchovává fakta o uživateli napříč konverzacemi a jak se liší od
  ukládání konverzací v [lekci 5](../lesson-5-hosted-agents-production/README.md).
- Jak vymezit paměť pro jednotlivé uživatele, připojit ji k agentovi pomocí nástroje pro vyhledávání v paměti a odstranit
  vzpomínky uživatele.
- Jak vytvořit **dovednost** (balíček s verzemi `SKILL.md` balíček), publikovat verzi 2 a připojit připnutou
  verzi k agentovi.
- Jak se dovednosti liší od nástrojů a serverů MCP, jejichž správu jste řešili v [lekci 6](../lesson-6-toolbox/README.md).

## Předpoklady

| Požadavek | Podrobnosti |
|------|--------|
| Projekt Foundry | Projekt Microsoft Foundry v oblasti, která podporuje paměť (a harness Copilot pro krok připojení dovednosti). Zkontrolujte stránky Learn v části [Zdroje](#sources). |
| Role | Uživatel Foundry v projektu |
| Model chatu | Nasazení `gpt-5.1` nasazení (`FOUNDRY_MODEL`) |
| Model pro vkládání | Nasazení modelu pro vkládání ve stejném projektu (`MEMORY_EMBEDDING_MODEL`). Příklad v Learn používá `text-embedding-3-small`. Před výběrem zkontrolujte plán vyřazování modelů. |
| Nástroje | Python 3.12+, přihlášení v Azure CLI (`az login`), `azd` 1.40.2 nebo novější s rozšířením `azure.ai.skills` 1.0.1 |
| Balíčky | `pip install -r requirements.txt` (používá `azure-ai-projects` 2.11.0) |
| Náklady | Nasazení modelu pro vkládání, volání modelu a extrakce paměti jsou zpoplatněny. Ponechte kapacitu nízkou a na konci prostředky odstraňte. |

## 1. Pojmy

### Paměť vs. historie konverzací

| | Ukládání konverzací (lekce 5) | Úložiště paměti (tato lekce, náhled) | Historie, kterou ukládáte sami |
|---|---|---|---|
| Obsahuje | Každý tah jedné konverzace | Odvozená fakta o uživateli, souhrny a naučené pokyny | Cokoli navrhnete |
| Životnost | Jedna konverzace | Napříč konverzacemi, s klíčem `scope` | Dokud ji neodstraníte |
| Extrakce | Žádná (opakování) | Automaticky ji provede model chatu a poté se vloží do vektorového prostoru pro vyhledávání | Píšete ji vy |
| Vyžaduje | ID konverzace | Model chatu, model pro vkládání, rozsah pro každého uživatele | Databázi a kód pro načítání |
| Odstranění | Odstraňte konverzaci | `delete_scope` pro jednoho uživatele nebo odstraňte úložiště | Váš kód |

Paměť používejte pro fakta, která si agent *zapamatoval* o určité osobě. Pro spravované
firemní znalosti použijte Foundry IQ nebo AI Search a pro vlastní dokumenty uživatele vyhledávání souborů.

### Dovednosti vs. nástroje vs. MCP

| | Nástroj nebo server MCP ([lekce 6](../lesson-6-toolbox/README.md)) | Dovednost (tato lekce, náhled) |
|---|---|---|
| Co to je | Volatelný koncový bod, který *provádí* nějakou činnost | Složka se souborem `SKILL.md` který modelu říká *jak* něco udělat |
| Správa verzí | Verze nástrojů | Neměnné verze dovednosti a měnitelná výchozí verze |
| Spouští kód | Ano, na serveru | Ne, jde o pokyny (a případné referenční soubory) |

Dovednost lze připnout k agentovi s promptem, který používá harness Microsoft Copilot (ve verzi Preview), připojit k
toolboxu nebo stáhnout do projektu agenta.

## 2. Paměť

### Vytvoření nasazení modelu pro vkládání

Úložiště paměti potřebuje nasazení modelu pro vkládání. Vytvořte ho ve svém účtu Foundry (nasazení jsou vázána na
účet, nikoli předplatné). Pro tuto lekci stačí kapacita 1. Pokud `Standard` není k dispozici
ve vaší oblasti, použijte `GlobalStandard`.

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

### Nastavení prostředí

Zkopírujte `.env.example`, doplňte hodnoty a exportujte. Příklad pro jednu relaci:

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

### Vytvoření úložiště a agenta a spuštění ukázky

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` vytvoří úložiště paměti (`MemoryStoreDefaultDefinition` s vašimi modely chatu a pro vkládání,
se zapnutým uživatelským profilem a souhrnem chatu) a agenta s promptem a `MemorySearchPreviewTool`. Rozsah nástroje
je `{{$userId}}`, který Foundry doplní z `x-memory-user-id` hlavičky odeslané při každém volání.

`demo` spustí tři konverzace:

1. Alice řekne, že je vegetariánka, má ráda tmavě praženou kávu a pracuje v Pythonu.
2. Skript počká **jednou** (výchozí hodnota je 70 s) protože extrakce je asynchronní a její spouštění je omezeno odloženým slučováním požadavků
   `update_delay`.
3. V úplně nové konverzaci se Alice zeptá, co si má objednat. Agent si vybaví její fakta.
4. V nové konverzaci položí Bob stejnou otázku. Agent o něm nic neví.

Pozorovaný výstup (zkráceno):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Kontrola a odstranění vzpomínek uživatele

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

Pět položek zahrnovalo profilová fakta, souhrn chatu a dvě *procedurální* položky (naučené
pokyny). Procedurální paměť je ve výchozím nastavení zapnutá, takže počítejte s více položkami než jen s fakty, která jste zadali.

### Ochrana osobních údajů a bezpečnost

- V úložištích paměti jsou osobní údaje. Informujte uživatele, co se uchovává, a umožněte jim tyto údaje odstranit
  (`delete_scope` pro každého uživatele; odstranění úložiště je nevratné).
- Použijte `user_profile_details` k vyloučení citlivých údajů a `default_ttl_seconds` (nastavte při vytvoření)
  automatické vypršení platnosti.
- Paměť může být otrávena injektáží promptu. Používejte Content Safety a testujte odolnost vůči útočným vstupům.
- Limity: 100 rozsahů na úložiště a 10 000 vzpomínek na rozsah. Nepodporováno se sítí VNet.

## 3. Dovednosti

Dvě verze dovednosti v této složce jsou `skills/dev-onboarding/v1` a `v2`. Verze 2 přidává
povinný krok bezpečnostního školení. Každá složka obsahuje soubor `SKILL.md` s `name` a `description` front
matter (obě hodnoty bez uvozovek; název tvoří malá písmena, číslice a pomlčky, maximálně 64 znaků).

### Pomocí azd

Skupina příkazů je v `azd ai skill` (jednotném čísle). Hodnota front matter `name` se musí shodovat s názvem dovednosti,
proto použijte kopii složky, jejíž `name` odpovídá vytvářené dovednosti.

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

`update` nikdy nemění existující verzi; vytvoří další verzi. `--set-default-version` nastaví
výchozí verzi pro návrat zpět.

### Pomocí SDK

`manage_skill.py` používá `project.beta.skills`. Složku zazipuje (tak, aby `SKILL.md` byl v kořeni archivu
archivu), ověří název a nahraje ji.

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

Nahráním verze se také nastavila jako výchozí, takže spusťte `default` pokud se chcete vrátit k předchozí verzi.

### Připojení k agentovi a položení dotazu

Připojení vyžaduje oblast a projekt, které podporují harness Microsoft Copilot (ve verzi Preview). Připněte
verzi, aby se agent nezměnil při změně výchozí verze:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Odpověď se řídila kontrolním seznamem dovednosti včetně bezpečnostního kroku verze 2. Agenti harnessu jsou
dostupní pouze přes vlastní koncový bod agenta a při každém volání potřebují konverzaci, což
`ask` zajišťuje.

## 4. Vyčištění

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Odstraňte agenta dovednosti pomocí rozhraní API agents (`force`), a poté odstraňte nasazení modelu pro vkládání:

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

## Řešení potíží

| Příznak | Oprava |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Použijte `--sku-name GlobalStandard`. |
| Druhá relace Alice si nic nevybaví | Extrakce je asynchronní. Počkejte déle než `MEMORY_UPDATE_DELAY`nebo zvyšte `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` selhává s chybou ověřování | azd používá vlastní přihlášení: spusťte `azd auth login`. Skript SDK používá `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Použijte `get_openai_client(agent_name=...)` jako `manage_skill.py ask` to dělá. |
| `conversation parameter is required` | Nejprve vytvořte konverzaci a předejte její ID. |
| Nahrání dovednosti bylo odmítnuto | Bez uvozovek `name` a `description`, název se shoduje s názvem dovednosti, maximálně 512 souborů. |

## Co bylo ověřeno

**Živě (10. prosince 2026, jednorázový projekt, oblast North Central US):** vytvoření nasazení modelu pro vkládání,
úložiště paměti a agenta; vybavení napříč konverzacemi pro jednoho uživatele a izolace pro jiného;
`search_memories`, `delete_scope`, odstranění úložiště a agenta; vytvoření dovednosti pomocí SDK, druhá verze, výpis
verzí, změna výchozí verze, připojení k agentovi harnessu Copilot, jedna `ask`, a odstranění nasazení modelu pro vkládání
.

**Neověřeno živě:** příkazy `azd ai skill` příkazy (ověřování azd v testovacím
prostředí selhalo, proto jsou příkazy ověřené pouze offline podle nápovědy CLI), `azd ai skill download`a
připojení dovednosti k toolboxu.

**Offline:** `tests/test_memory_and_skills.py` ověření kontroluje front matter dovednosti a verze, příkazy README
a pomocné funkce ukázky, bez připojení k síti.

## Zdroje

- [Paměť v Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Vytvoření a používání paměti](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Dovednosti](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Používání nástrojů a dovedností s harness Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Plán vyřazování modelů](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Formát Agent Skills](https://agentskills.io)

## Další kroky

Vraťte se k [lekci 5](../lesson-5-hosted-agents-production/README.md) pro ukládání konverzací, nebo přejděte
na [lekci 6](../lesson-6-toolbox/README.md) pro správu nástrojů a připojování dovedností k toolboxu.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->