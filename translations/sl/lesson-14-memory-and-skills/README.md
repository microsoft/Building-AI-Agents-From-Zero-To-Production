# Lekcija 14: Dolgoročni pomnilnik in ponovno uporabne veščine za agente Foundry (predogled)

> **Stanje: predogled. Preverjeno 10. decembra 2026.** Shrambe pomnilnika, orodje za iskanje po pomnilniku, veščine Foundry
> in ogrodje Microsoft Copilot so vse funkcije v predogledu. Imena, omejitve in regije se lahko
> spremenijo. Oglejte si [Dodatne pogoje uporabe za predoglede storitve Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Kaj se boste naučili

- Kako **shramba pomnilnika** ohranja podatke o uporabniku med pogovori in kako se razlikuje od
  shranjevanja pogovorov v [lekciji 5](../lesson-5-hosted-agents-production/README.md).
- Kako določiti obseg pomnilnika za posameznega uporabnika, ga povezati z agentom z orodjem za iskanje po pomnilniku in izbrisati
  uporabnikov pomnilnik.
- Kako ustvariti **veščino** (paket z različicami `SKILL.md` paket), objaviti različico 2 in agentu priložiti določeno
  različico.
- Kako se veščine razlikujejo od orodij in strežnikov MCP, ki ste jih upravljali v [lekciji 6](../lesson-6-toolbox/README.md).

## Pogoji

| Zahteva | Podrobnosti |
|------|--------|
| Projekt Foundry | Projekt Microsoft Foundry v regiji, ki podpira pomnilnik (in ogrodje Copilot za korak povezovanja veščine). Preverite strani Learn v razdelku [Viri](#sources). |
| Vloga | Uporabnik Foundry v projektu |
| Model za klepet | Namestitev `gpt-5.1` modela (`FOUNDRY_MODEL`) |
| Model za vdelave | Namestitev modela za vdelave v istem projektu (`MEMORY_EMBEDDING_MODEL`). Primer na Learn uporablja `text-embedding-3-small`. Pred izbiro preverite urnik umika modelov. |
| Orodja | Python 3.12+, prijava v Azure CLI (`az login`), `azd` 1.40.2 ali novejši z razširitvijo `azure.ai.skills` 1.0.1 |
| Paketi | `pip install -r requirements.txt` (uporablja `azure-ai-projects` 2.11.0) |
| Stroški | Namestitev modela za vdelave, klici modela in pridobivanje pomnilnika se obračunavajo. Ohranite majhno zmogljivost in po koncu počistite vire. |

## 1. Pojmi

### Pomnilnik v primerjavi z zgodovino pogovorov

| | Shranjevanje pogovorov (Lekcija 5) | Shramba pomnilnika (ta lekcija, predogled) | Zgodovina, ki jo shranite sami |
|---|---|---|---|
| Vsebuje | Vsak obrat v enem pogovoru | Povzeta dejstva o uporabniku, povzetke in naučena navodila | Kar koli sami določite |
| Trajanje | En pogovor | Med pogovori, vezano na `scope` | Dokler je ne izbrišete |
| Pridobivanje | Brez (ponovno predvajanje) | Samodejno ga opravi model za klepet, nato pa se vdelave uporabijo za iskanje | Napišete sami |
| Zahteva | ID pogovora | Model za klepet, model za vdelave in obseg za vsakega uporabnika | Zbirko podatkov in kodo za pridobivanje |
| Brisanje | Izbrišite pogovor | `delete_scope` za enega uporabnika ali izbrišite shrambo | Vaša koda |

Pomnilnik uporabite za dejstva, ki se jih agent *je naučil* o osebi. Za urejeno
znanje podjetja uporabite Foundry IQ ali AI Search, za lastne dokumente uporabnika pa iskanje po datotekah.

### Veščine v primerjavi z orodji in MCP

| | Orodje ali strežnik MCP ([Lekcija 6](../lesson-6-toolbox/README.md)) | Veščina (ta lekcija, predogled) |
|---|---|---|
| Kaj je to | Klicna končna točka, ki *izvede* nekaj | Mapa z datoteko `SKILL.md` ki modelu pove *kako* nekaj narediti |
| Različice | Različice nabora orodij | Nespremenljive različice veščine in spremenljiv privzeti izbor |
| Izvaja kodo | Da, v strežniku | Ne, vsebuje navodila (ter po želji referenčne datoteke) |

Veščino je mogoče določiti za agentski poziv, ki uporablja ogrodje Microsoft Copilot (predogled), jo priložiti
naboru orodij ali prenesti v projekt agenta.

## 2. Pomnilnik

### Ustvarite namestitev modela za vdelave

Shramba pomnilnika potrebuje namestitev modela za vdelave. Ustvarite jo v svojem računu Foundry (namestitve so v računu
in ne v naročnini). Za to lekcijo zadostuje zmogljivost 1. Če `Standard` ni na voljo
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

`setup` ustvari shrambo pomnilnika (`MemoryStoreDefaultDefinition` z vašima modeloma za klepet in vdelave,
z omogočenima uporabniškim profilom in povzetkom klepeta) ter agentskim pozivom z orodjem `MemorySearchPreviewTool`. Obseg orodja
je `{{$userId}}`, Foundry pa ga izpolni iz `x-memory-user-id` glave, ki jo pošljete pri vsakem klicu.

`demo` zažene tri pogovore:

1. Alice pove, da je vegetarijanka, da ima rada temno praženo kavo in da programira v Pythonu.
2. Skript počaka **enkrat** (privzeto 70 s) ker je pridobivanje asinhrono in časovno združeno z zakasnitvijo
   `update_delay`.
3. V povsem novem pogovoru Alice vpraša, kaj naj naroči. Agent se spomni njenih podatkov.
4. V novem pogovoru Bob postavi isto vprašanje. Agent o njem ne ve ničesar.

Zabeležen izhod (skrajšano):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Preglejte in izbrišite pomnilnik uporabnika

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

Pet elementov je vsebovalo profilna dejstva, povzetek klepeta in dva *proceduralna* elementa (naučena
navodila). Proceduralni pomnilnik je privzeto vklopljen, zato pričakujte več kot le vnesena dejstva.

### Zasebnost in varnost

- Shrambe pomnilnika vsebujejo osebne podatke. Uporabnikom povejte, kaj se hrani, in jim omogočite brisanje
  (`delete_scope` za posameznega uporabnika; izbris shrambe je nepovraten).
- Uporabite `user_profile_details` za izključitev občutljivih podatkov in `default_ttl_seconds` (nastavljeno ob ustvarjanju)
  za samodejni potek veljavnosti.
- Pomnilnik se lahko zastrupi z vbrizgavanjem pozivov. Uporabite Content Safety in izvajajte nasprotniške preizkuse.
- Omejitve: 100 obsegov na shrambo in 10.000 pomnilnikov na obseg. Uporaba z navideznim omrežjem VNet ni podprta.

## 3. Veščine

Dve različici veščine v tej mapi sta `skills/dev-onboarding/v1` in `v2`. Različica 2 doda
obvezen korak varnostnega usposabljanja. Vsaka mapa ima datoteko `SKILL.md` z `name` in `description` sprednjimi
metapodatki (oboje brez narekovajev; ime vsebuje male črke, števke in vezaje ter ima največ 64 znakov).

### Z azd

Skupina ukazov je `azd ai skill` (v ednini). Sprednji metapodatki `name` se morajo ujemati z imenom veščine,
zato uporabite kopijo mape, katere `name` se ujema z veščino, ki jo ustvarite.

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

`update` nikoli ne spremeni obstoječe različice, temveč ustvari naslednjo. `--set-default-version` premakne
privzeto različico za povrnitev.

### S SDK

`manage_skill.py` uporabi `project.beta.skills`. Mapo stisne v arhiv (z `SKILL.md` v korenu
arhiva), preveri ime in jo naloži.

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

Nalaganje različice jo je tudi nastavilo kot privzeto, zato za povrnitev zaženite `default` .

### Povežite z agentom in zastavite vprašanje

Povezovanje zahteva regijo in projekt, ki podpirata ogrodje Microsoft Copilot (predogled). Določite
različico, da se agent ne spremeni, ko se spremeni privzeta različica:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Odgovor je upošteval kontrolni seznam veščine, vključno z varnostnim korakom iz različice 2. Do agentov ogrodja je mogoče
dostopati samo prek njihove lastne končne točke, pri vsakem klicu pa potrebujejo pogovor, kar
`ask` ureja.

## 4. Čiščenje

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Izbrišite agenta veščine z API-jem agents (`force`), nato izbrišite namestitev modela za vdelave:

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

| Simptom | Popravek |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Uporabite `--sku-name GlobalStandard`. |
| Druga Alicina seja se ne spomni | Pridobivanje je asinhrono. Počakajte dlje kot `MEMORY_UPDATE_DELAY`ali povečajte `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` ne uspe zaradi napake pri preverjanju pristnosti | azd uporablja lastno prijavo: zaženite `azd auth login`. Skript SDK uporablja `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Uporabite `get_openai_client(agent_name=...)` kot `manage_skill.py ask` tudi. |
| `conversation parameter is required` | Najprej ustvarite pogovor in posredujte njegov ID. |
| Nalaganje veščine je zavrnjeno | Brez narekovajev `name` in `description`, ime se ujema z imenom veščine, največ 512 datotek. |

## Kaj je bilo preverjeno

**V živo (10. decembra 2026, začasni projekt, North Central US):** ustvarjanje namestitve modela za vdelave,
shrambe pomnilnika in agenta; priklic podatkov med pogovori za enega uporabnika ter izolacija za drugega;
`search_memories`, `delete_scope`, izbris shrambe in agenta; ustvarjanje veščine s SDK-jem, druga različica, seznam
različic, preklop privzete različice, povezava z agentom ogrodja Copilot, en `ask`ter izbris
namestitve.

**Ni bilo preverjeno v živo:** ukazi `azd ai skill` ukazi (preverjanje pristnosti azd v preskusnem
okolju ni uspelo, zato so ukazi preverjeni brez povezave, samo glede na pomoč CLI), `azd ai skill download`, in
povezovanje veščine z naborom orodij.

**Preverjanja brez povezave:** `tests/test_memory_and_skills.py` preverijo sprednje metapodatke in različice veščine, ukaze v datoteki README
ter vzorčne pomočnike, brez omrežne povezave.

## Viri

- [Pomnilnik v storitvi Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Ustvarjanje in uporaba pomnilnika](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Veščine](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Uporaba orodij in veščin z ogrodjem Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Urnik umika modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Oblika zapisa Agent Skills](https://agentskills.io)

## Naslednji koraki

Vrnite se na [lekcijo 5](../lesson-5-hosted-agents-production/README.md) za shranjevanje pogovorov ali
nadaljujte na [lekcijo 6](../lesson-6-toolbox/README.md) za upravljanje orodij in povezovanje veščin z naborom orodij.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->