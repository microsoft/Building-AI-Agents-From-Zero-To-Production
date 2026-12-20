# Lekcija 14: Dolgoročni pomnilnik in ponovno uporabne veščine za agente Foundry (predogled)

> **Stanje: predogled. Preverjeno 10. decembra 2026.** Pomnilniške shrambe, orodje za iskanje po pomnilniku, veščine Foundry
> in ogrodje Microsoft Copilot so vse funkcije v predogledu. Imena, omejitve in regije se lahko
> spremenijo. Glejte [Dodatne pogoje uporabe za predoglede Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Kaj se boste naučili

- Kako **pomnilniška shramba** hrani podatke o uporabniku med pogovori in kako se to razlikuje od
  shrambe pogovorov v [lekciji 5](../lesson-5-hosted-agents-production/README.md).
- Kako omejiti pomnilnik na posameznega uporabnika, ga priključiti agentu z orodjem za iskanje po pomnilniku in izbrisati
  pomnilnike uporabnika.
- Kako ustvariti **veščino** (paket z različico `SKILL.md` paket), objaviti različico 2 in agentu priključiti določeno
  različico.
- Kako se veščine razlikujejo od orodij in strežnikov MCP, ki ste jih upravljali v [lekciji 6](../lesson-6-toolbox/README.md).

## Predpogoji

| Zahteva | Podrobnosti |
|------|--------|
| Projekt Foundry | Projekt Microsoft Foundry v regiji, ki podpira pomnilnik (in ogrodje Copilot za korak priključitve veščine). Preverite strani Learn v razdelku [Viri](#sources). |
| Vloga | Foundry User v projektu |
| Model za klepet | Namestitev `gpt-5.1` modela (`FOUNDRY_MODEL`) |
| Vdelavni model | Namestitev vdelavnega modela v istem projektu (`MEMORY_EMBEDDING_MODEL`). Primer v Learn uporablja `text-embedding-3-small`. Pred izbiro preverite urnik ukinitve modelov. |
| Orodja | Python 3.12+, prijavljena seja Azure CLI (`az login`), `azd` 1.40.2 ali novejša z razširitvijo `azure.ai.skills` 1.0.1 |
| Paketi | `pip install -r requirements.txt` (uporablja `azure-ai-projects` 2.11.0) |
| Stroški | Za namestitev vdelavnega modela, klice modela in pridobivanje pomnilnika se zaračunajo stroški. Omejite zmogljivost in na koncu počistite vire. |

## 1. Koncepti

### Pomnilnik v primerjavi z zgodovino pogovorov

| | Shramba pogovorov (lekcija 5) | Pomnilniška shramba (ta lekcija, predogled) | Zgodovina, ki jo shranite sami |
|---|---|---|---|
| Vsebuje | Vse poteze enega pogovora | Izluščene uporabniške podatke, povzetke in naučena navodila | Kar koli določite sami |
| Življenjska doba | En pogovor | Med pogovori, vezano na `scope` | Dokler je ne izbrišete |
| Izluščanje | Brez (ponovnega predvajanja) | Samodejno ga opravi model za klepet, nato se vsebina vdelá za iskanje | Zapišete sami |
| Zahteve | ID pogovora | Model za klepet, vdelavni model, obseg za vsakega uporabnika | Baza podatkov in koda za pridobivanje |
| Brisanje | Izbrišite pogovor | `delete_scope` za enega uporabnika ali izbrišite shrambo | Vaša koda |

Pomnilnik uporabite za podatke, ki se jih agent *nauči* o osebi. Za izbrano
znanje podjetja uporabite Foundry IQ ali AI Search, za uporabnikove dokumente pa iskanje po datotekah.

### Veščine v primerjavi z orodji in MCP

| | Orodje ali strežnik MCP ([lekcija 6](../lesson-6-toolbox/README.md)) | Veščina (ta lekcija, predogled) |
|---|---|---|
| Kaj je to | Klicna končna točka, ki *izvede* neko dejanje | Mapa z datoteko `SKILL.md` ki modelu pove *kako* nekaj izvesti |
| Upravljanje različic | Različice zbirke orodij | Nespremenljive različice veščine in spremenljiva privzeta različica |
| Izvaja kodo | Da, v strežniku | Ne, gre za navodila (in izbirne referenčne datoteke) |

Veščino je mogoče določiti za agenta s pozivom, ki uporablja ogrodje Microsoft Copilot (v predogledu), jo priključiti
zbirki orodij ali prenesti v projekt agenta.

## 2. Pomnilnik

### Ustvarite namestitev vdelavnega modela

Pomnilniška shramba potrebuje namestitev vdelavnega modela. Ustvarite jo v svojem računu Foundry; (namestitve so v
računu, ne naročnini). Za to lekcijo zadostuje zmogljivost 1. Če `Standard` ni na voljo
v vaši regiji, uporabite `GlobalStandard`.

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

### Nastavite okolje

Kopirajte `.env.example`, izpolnite in izvozite. Primer za eno sejo:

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

### Ustvarite shrambo in agenta, nato zaženite predstavitev

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` ustvari pomnilniško shrambo (`MemoryStoreDefaultDefinition` z vašima modeloma za klepet in vdelave,
z omogočenim uporabniškim profilom in povzetkom klepeta) ter agentom s pozivom `MemorySearchPreviewTool`. Obseg orodja je
nastavljen na `{{$userId}}`, kar Foundry izpolni iz `x-memory-user-id` glave, ki jo pošljete ob vsakem klicu.

`demo` zažene tri pogovore:

1. Alice pove, da je vegetarijanka, da ima rada temno praženo kavo in da programira v Pythonu.
2. Skript počaka **enkrat** (privzeto 70 s) ker je izluščanje asinhrono in se njegovi klici združujejo zaradi zakasnitve
   `update_delay`.
3. V novem pogovoru Alice vpraša, kaj naj naroči. Agent se spomni njenih podatkov.
4. V novem pogovoru Bob zastavi isto vprašanje. Agent o njem ničesar ne ve.

Zabeleženi izpis (skrajšano):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Preglejte in izbrišite pomnilnike uporabnika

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

Pet elementov je vključevalo podatke profila, povzetek klepeta in dva *postopkovna* elementa (naučena
navodila). Postopkovni pomnilnik je privzeto vklopljen, zato pričakujte več kot le vnesene podatke.

### Zasebnost in varnost

- Pomnilniške shrambe vsebujejo osebne podatke. Uporabnikom povejte, kaj se hrani, in jim omogočite brisanje
  (`delete_scope` za posameznega uporabnika; izbris shrambe je nepovraten).
- Uporabite `user_profile_details` za izključitev občutljivih podatkov in `default_ttl_seconds` (nastavite ob ustvarjanju)
  za samodejni potek veljavnosti.
- Pomnilnik je mogoče zastrupiti z vbrizgavanjem pozivov. Uporabite Content Safety in izvedite nasprotniške preizkuse.
- Omejitve: 100 obsegov na shrambo in 10.000 pomnilnikov na obseg. VNet ni podprt.

## 3. Veščine

Dve različici veščine v tej mapi sta `skills/dev-onboarding/v1` in `v2`. Različica 2 doda
obvezen korak varnostnega usposabljanja. Vsaka mapa vsebuje datoteko `SKILL.md` z `name` in `description` začetnimi
podatki (oboje brez narekovajev; ime vsebuje male črke, številke in vezaje ter je dolgo največ 64 znakov).

### Z azd

Skupina ukazov je v `azd ai skill` (ednini). Začetni podatki `name` se morajo ujemati z imenom veščine,
zato uporabite kopijo mape, katere `name` se ujema z veščino, ki jo ustvarjate.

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

`update` ne spremeni obstoječe različice, temveč ustvari naslednjo. `--set-default-version` premakne
privzeto različico za povrnitev.

### S SDK-jem

`manage_skill.py` uporablja `project.beta.skills`. Mapo stisne v arhiv (z `SKILL.md` na vrhu arhiva
v korenu), preveri ime in jo naloži.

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

Z nalaganjem različice je ta postala tudi privzeta, zato za povrnitev zaženite `default` .

### Priključite veščino agentu in mu zastavite vprašanje

Za priključitev potrebujete regijo in projekt, ki podpirata ogrodje Microsoft Copilot (predogled). Določite
različico, da se agent ne spremeni ob spremembi privzete različice:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Odgovor je sledil kontrolnemu seznamu veščine, vključno z varnostnim korakom iz različice 2. Do agentov ogrodja je mogoče
dostopati samo prek njihove lastne končne točke agenta, za vsak klic pa potrebujejo pogovor, kar
`ask` uredi.

## 4. Čiščenje

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Izbrišite agenta veščine z API-jem za agente (`force`), nato izbrišite namestitev vdelavnega modela:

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

## Odpravljanje težav

| Simptom | Rešitev |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Uporabite `--sku-name GlobalStandard`. |
| Druga seja Alice se ne spomni | Izluščanje je asinhrono. Počakajte dlje kot `MEMORY_UPDATE_DELAY`ali povečajte `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` se konča z napako pri preverjanju pristnosti | azd uporablja lastno prijavo: zaženite `azd auth login`. Skript SDK uporablja `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Uporabite `get_openai_client(agent_name=...)` kot `manage_skill.py ask` did. |
| `conversation parameter is required` | Najprej ustvarite pogovor in posredujte njegov ID. |
| Nalaganje veščine je zavrnjeno | Brez narekovajev `name` in `description`, ime se ujema z imenom veščine, največ 512 datotek. |

## Kaj je bilo preverjeno

**V živo (10. decembra 2026, začasni projekt, North Central US):** ustvarjanje namestitve vdelavnega modela,
pomnilniške shrambe in agenta; priklic med pogovori za enega uporabnika in izolacija za drugega;
`search_memories`, `delete_scope`, brisanje shrambe in agenta; ustvarjanje veščine SDK, druga različica, seznam
različic, preklop privzete različice, priključitev agentu ogrodja Copilot, en `ask`in brisanje namestitve vdelavnega
modela.

**Ni preverjeno v živo:** ukazi `azd ai skill` za (Preverjanje pristnosti azd v testnem
okolju ni uspelo, zato so bili ukazi preverjeni samo brez povezave z uporabo pomoči CLI), `azd ai skill download`, prav tako pa
priključitev veščine zbirki orodij.

**Brez povezave:** `tests/test_memory_and_skills.py` preveri začetne podatke in različice veščine, ukaze v datoteki README
ter vzorčne pripomočke brez omrežne povezave.

## Viri

- [Pomnilnik v storitvi Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Ustvarjanje in uporaba pomnilnika](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Veščine](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Uporaba orodij in veščin z ogrodjem Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Urnik ukinitve modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Oblika Agent Skills](https://agentskills.io)

## Naslednji koraki

Vrnite se na [lekcijo 5](../lesson-5-hosted-agents-production/README.md) za shrambo pogovorov ali nadaljujte
na [lekcijo 6](../lesson-6-toolbox/README.md) za upravljanje orodij in priključitev veščin zbirki orodij.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->