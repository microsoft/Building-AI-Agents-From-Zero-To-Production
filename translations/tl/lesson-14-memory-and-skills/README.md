# Aralin 14: Pangmatagalang memorya at mga kasanayang magagamit muli para sa mga Foundry agent (preview)

> **Katayuan: preview. Sinuri ng Learn noong 10 Disyembre 2026.** Ang mga memory store, tool sa paghahanap ng memorya, Foundry
> skills, at Microsoft Copilot harness ay pawang mga feature na preview. Maaaring
> magbago ang mga pangalan, limitasyon, at rehiyon. Tingnan ang [Mga Karagdagang Tuntunin sa Paggamit para sa Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Mga matututunan mo

- Kung paano **pinananatili ng memory store ang** mga katotohanan tungkol sa isang user sa magkakaibang pag-uusap, at kung paano ito naiiba sa
  imbakan ng mga pag-uusap sa [Aralin 5](../lesson-5-hosted-agents-production/README.md).
- Paano magtakda ng saklaw ng memorya bawat user, mag-attach nito sa isang agent gamit ang tool sa paghahanap ng memorya, at magtanggal ng mga
  memorya ng user.
- Paano gumawa ng **skill** (na isang naka-bersyong `SKILL.md` package), mag-publish ng bersyon 2, at mag-attach ng naka-pin na
  bersyon sa isang agent.
- Paano naiiba ang mga skill sa mga tool at MCP server na pinamahalaan mo sa [Aralin 6](../lesson-6-toolbox/README.md).

## Mga paunang kailangan

| Kailangan | Detalye |
|------|--------|
| Proyekto ng Foundry | Proyekto ng Microsoft Foundry sa rehiyong sumusuporta sa memory (at sa Copilot harness para sa hakbang ng pag-attach ng skill). Tingnan ang mga pahina ng Learn sa [Mga Pinagmulan](#sources). |
| Tungkulin | Foundry User sa proyekto |
| Modelo ng chat | Isang `gpt-5.1` deployment (`FOUNDRY_MODEL`) |
| Modelo ng embedding | Isang embedding deployment sa parehong proyekto (`MEMORY_EMBEDDING_MODEL`). Ang halimbawang nasa Learn ay `text-embedding-3-small`. Tingnan ang iskedyul ng paghinto sa paggamit ng modelo bago pumili. |
| Mga tool | Python 3.12+, nakapag-sign in na ang Azure CLI (`az login`), `azd` 1.40.2 o mas bago, kasama ang extension na `azure.ai.skills` 1.0.1 |
| Mga package | `pip install -r requirements.txt` (ay gumagamit ng `azure-ai-projects` 2.11.0) |
| Gastos | May singil ang embedding deployment, mga model call, at pagkuha ng memorya. Panatilihing maliit ang kapasidad at maglinis sa katapusan. |

## 1. Mga konsepto

### Memorya kumpara sa kasaysayan ng pag-uusap

| | Imbakan ng mga pag-uusap (Aralin 5) | Memory store (araling ito, preview) | Kasaysayang ikaw mismo ang nag-iimbak |
|---|---|---|---|
| Naglalaman ng | Bawat palitan sa isang pag-uusap | Mga pinagsama-samang katotohanan tungkol sa user, buod, at natutuhang tagubilin | Anumang idisenyo mo |
| Itinatagal | Isang pag-uusap | Sa magkakaibang pag-uusap, na nakatali sa isang `scope` | Hanggang sa tanggalin mo ito |
| Pagkuha | Wala (muling pagpapatakbo) | Awtomatikong ginagawa ng modelo ng chat, at pagkatapos ay ine-embed para sa paghahanap | Ikaw ang sumusulat nito |
| Mga kailangan | Isang ID ng pag-uusap | Modelo ng chat, modelo ng embedding, saklaw bawat user | Isang database at code para sa pagkuha ng datos |
| Pagtanggal | Tanggalin ang pag-uusap | `delete_scope` para sa isang user, o tanggalin ang store | Ang code mo |

Gamitin ang memorya para sa mga katotohanang *natutuhan* ng agent tungkol sa isang tao. Gamitin ang Foundry IQ o AI Search para sa piniling
kaalaman ng kompanya, at paghahanap sa mga file para sa sariling dokumento ng user.

### Mga skill kumpara sa mga tool at MCP

| | Tool o MCP server ([Aralin 6](../lesson-6-toolbox/README.md)) | Skill (araling ito, preview) |
|---|---|---|
| Ano ito | Isang endpoint na maaaring tawagin at *gumagawa* ng isang bagay | Isang folder na may `SKILL.md` na nagsasabi sa modelo *kung paano* gumawa ng isang bagay |
| Pagbe-bersyon | Mga bersyon ng toolbox | Mga hindi nababagong bersyon ng skill at isang naililipat na default |
| Nagpapatakbo ng code | Oo, sa server | Hindi, mga tagubilin ito (kasama ang mga opsyonal na reference file) |

Maaaring i-pin ang isang skill sa isang prompt agent na gumagamit ng Microsoft Copilot harness (preview), i-attach sa
isang toolbox, o i-download sa isang proyekto ng agent.

## 2. Memorya

### Gumawa ng embedding deployment

Nangangailangan ng embedding deployment ang isang memory store. Gumawa nito sa iyong Foundry account (matatagpuan ang mga deployment sa
account, hindi sa subscription). Sapat na ang kapasidad na 1 para sa araling ito. Kung `Standard` hindi iniaalok ang
sa iyong rehiyon, gamitin ang `GlobalStandard`.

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

### Itakda ang kapaligiran

Kopyahin `.env.example`, punan ito, at i-export. Halimbawa para sa isang session:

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

### Gumawa ng store at agent, pagkatapos ay patakbuhin ang demo

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` gumagawa ng memory store (`MemoryStoreDefaultDefinition` gamit ang mga modelo ng chat at embedding mo,
pinagana ang profile ng user at buod ng chat) at prompt agent na may `MemorySearchPreviewTool`. Ang
saklaw ng tool ay `{{$userId}}`, na pinupunan ng Foundry mula sa `x-memory-user-id` header na ipinapadala mo sa bawat tawag.

`demo` nagpapatakbo ng tatlong pag-uusap:

1. Sinabi ni Alice na vegetarian siya, mahilig sa dark roast coffee, at nagtatrabaho siya gamit ang Python.
2. Naghihintay ang script **nang isang** (beses (default na 70 s)) dahil asynchronous ang pagkuha at may debounce ito gamit ang
   `update_delay`.
3. Sa isang bagong-bagong pag-uusap, tinanong si Alice kung ano ang o-orderin. Naalala ng agent ang mga katotohanan tungkol sa kanya.
4. Sa isang bagong pag-uusap, itinanong kay Bob ang parehong tanong. Walang alam ang agent tungkol sa kanya.

Naobserbahang output (pinaikli):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Siyasatin at tanggalin ang mga memorya ng isang user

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

Kasama sa limang item ang mga katotohanan sa profile, buod ng chat, at dalawang *pamamaraan* item (na natutuhan
na tagubilin). Naka-on bilang default ang procedural memory, kaya asahan ang higit pa sa mga katotohanang inilagay mo.

### Pagkapribado at kaligtasan

- Nag-iimbak ng personal na datos ang mga memory store. Sabihin sa mga user kung ano ang iniingatan at bigyan sila ng paraan para burahin ito
  (`delete_scope` bawat user; hindi na maibabalik ang pagtanggal ng store).
- Gamitin ang `user_profile_details` para hindi maisama ang sensitibong datos, at `default_ttl_seconds` (itakda kapag ginagawa)
  para sa awtomatikong pag-expire.
- Maaaring malason ang memorya sa pamamagitan ng prompt injection. Gamitin ang Content Safety at magsagawa ng adversarial na pagsusuri.
- Mga limitasyon: 100 saklaw bawat store at 10,000 memorya bawat saklaw. Hindi ito sinusuportahan gamit ang VNet.

## 3. Mga skill

Ang dalawang bersyon ng skill sa folder na ito ay `skills/dev-onboarding/v1` at `v2`. Nagdaragdag ang bersyon 2 ng
mandatoryong hakbang para sa pagsasanay sa seguridad. May `SKILL.md` ang bawat folder `name` na may `description` at
front matter (na parehong walang panipi; maliliit na titik, digit, at gitling lang ang pangalan at hanggang 64 na character ito).

### Gamit ang azd

Singular ang `azd ai skill` (grupo ng command). Dapat tumugma ang front matter `name` sa pangalan ng skill,
kaya gumamit ng kopya ng folder na ang `name` ay tumutugma sa skill na gagawin mo.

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

`update` hindi kailanman binabago ang umiiral na bersyon; ginagawa nito ang susunod na bersyon. `--set-default-version` Inililipat ang
default para sa rollback.

### Gamit ang SDK

`manage_skill.py` gumagamit ng `project.beta.skills`. Zini-zip nito ang folder (kasama ang `SKILL.md` sa ugat ng archive
nito), sinusuri ang pangalan, at ina-upload ito.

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

Ginawa ring default ng pag-upload ng bersyon ang bersyong iyon, kaya patakbuhin ang `default` kapag gusto mong mag-rollback.

### I-attach sa isang agent at magtanong

Nangangailangan ang pag-attach ng rehiyon at proyekto na sumusuporta sa Microsoft Copilot harness (preview). I-pin ang isang
bersyon para hindi magbago ang agent kapag nagbago ang default:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Sinunod ng tugon ang checklist ng skill, pati ang hakbang sa seguridad ng bersyon 2. Maaabot lang ang mga harness agent sa pamamagitan ng sarili nilang agent endpoint at kailangan nila ng pag-uusap sa bawat tawag;
ito ang nangangasiwa rito.
`ask` ang

## 4. Maglinis

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Tanggalin ang skill agent gamit ang agents API (`force`), pagkatapos ay tanggalin ang embedding deployment:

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

## Pag-troubleshoot

| Sintomas | Solusyon |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Gamitin ang `--sku-name GlobalStandard`. |
| Hindi naaalala ng ikalawang session ni Alice | Asynchronous ang pagkuha. Maghintay nang mas matagal kaysa sa `MEMORY_UPDATE_DELAY`, o dagdagan ang `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` Nabibigo dahil sa error sa pagpapatotoo | May sarili itong pag-sign in sa azd: patakbuhin ang `azd auth login`. Gumagamit ang SDK script ng `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Gamitin ang `get_openai_client(agent_name=...)` bilang `manage_skill.py ask` ginagawa. |
| `conversation parameter is required` | Gumawa muna ng pag-uusap at ipasa ang ID nito. |
| Tinanggihan ang pag-upload ng skill | Walang panipi ang `name` at `description`, dapat tumugma ang pangalan sa pangalan ng skill, at hanggang 512 file lang. |

## Mga napatunayan

**Aktuwal na sinubukan (10 Disyembre 2026, pansamantalang proyekto, North Central US):** paggawa ng embedding deployment,
memory store at agent; pag-alala sa magkakaibang pag-uusap para sa isang user at paghihiwalay nito sa isa pa;
`search_memories`, `delete_scope`, pagtanggal ng store at agent; paggawa ng SDK skill, ikalawang bersyon, paglilista ng
mga bersyon, pagpapalit ng default, pag-attach sa Copilot harness agent, isang `ask`, at pagtanggal ng embedding
deployment.

**Hindi sinubukan nang aktuwal:** ang mga `azd ai skill` command (nabigo ang pagpapatotoo ng azd sa kapaligiran ng pagsubok
, kaya offline lang sinuri ang mga ito batay sa tulong ng CLI), `azd ai skill download`, at
ang pag-attach ng skill sa isang toolbox.

**Mga offline na pagsusuri:** `tests/test_memory_and_skills.py` sa front matter at mga bersyon ng skill, mga command sa README
at mga sample helper, nang walang network.

## Mga Pinagmulan

- [Memory sa Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Gumawa at gumamit ng memory](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Mga skill](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Gumamit ng mga tool at skill sa Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Iskedyul ng paghinto sa paggamit ng modelo](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Format ng Agent Skills](https://agentskills.io)

## Mga susunod na hakbang

Bumalik sa [Aralin 5](../lesson-5-hosted-agents-production/README.md) para sa pag-iimbak ng mga pag-uusap, o
pumunta sa [Aralin 6](../lesson-6-toolbox/README.md) para pamahalaan ang mga tool at mag-attach ng mga skill sa isang toolbox.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->