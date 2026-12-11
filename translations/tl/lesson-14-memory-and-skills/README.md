# Aralin 14: Pangmatagalang memorya at mga kasanayang magagamit muli para sa mga ahente ng Foundry (paunang bersyon)

> **Katayuan: paunang bersyon. Sinuri sa Learn noong 10 Disyembre 2026.** Mga memory store, ang tool sa paghahanap ng memorya, mga skill ng Foundry
> at ang Microsoft Copilot harness ay pawang mga feature na nasa paunang bersyon. Maaaring magbago ang mga pangalan, limitasyon, at rehiyon.
> Tingnan ang [Mga Karagdagang Tuntunin ng Paggamit para sa Mga Preview ng Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Ano ang matututunan mo

- Paano **memory store** nag-iingat ng mga katotohanan tungkol sa isang user sa iba't ibang pag-uusap, at kung paano ito naiiba sa
  imbakan ng pag-uusap sa [Aralin 5](../lesson-5-hosted-agents-production/README.md).
- Paano magtakda ng saklaw ng memorya para sa bawat user, iugnay ito sa isang ahente gamit ang tool sa paghahanap ng memorya, at magtanggal ng
  mga memorya ng user.
- Paano gumawa ng **skill** (isang naka-bersyong `SKILL.md` package), mag-publish ng bersyon 2, at mag-ugnay ng nakapirming
  bersyon sa isang ahente.
- Paano naiiba ang mga skill sa mga tool at MCP server na pinamahalaan mo sa [Aralin 6](../lesson-6-toolbox/README.md).

## Mga kailangan

| Kailangan | Detalye |
|------|--------|
| Proyekto ng Foundry | Proyekto ng Microsoft Foundry sa rehiyong sumusuporta sa memorya (at Copilot harness para sa hakbang ng pag-ugnay ng skill). Tingnan ang mga pahina ng Learn sa [Mga Pinagmulan](#sources). |
| Tungkulin | Foundry User sa proyekto |
| Modelo sa chat | Isang `gpt-5.1` deployment (`FOUNDRY_MODEL`) |
| Modelo ng embedding | Isang embedding deployment sa parehong proyekto (`MEMORY_EMBEDDING_MODEL`). Ang halimbawa sa Learn ay gumagamit ng `text-embedding-3-small`. Suriin ang iskedyul ng pagreretiro ng modelo bago pumili. |
| Mga tool | Python 3.12+, naka-sign in sa Azure CLI (`az login`), `azd` 1.40.2 o mas bago, kasama ang extension na `azure.ai.skills` 1.0.1 |
| Mga package | `pip install -r requirements.txt` (gumagamit ng `azure-ai-projects` 2.11.0) |
| Gastos | Sinisingil ang embedding deployment, mga tawag sa modelo, at pagkuha ng memorya. Panatilihing maliit ang kapasidad at maglinis sa dulo. |

## 1. Mga konsepto

### Memorya kumpara sa kasaysayan ng pag-uusap

| | Imbakan ng pag-uusap (Aralin 5) | Memory store (araling ito, paunang bersyon) | Kasaysayang ikaw mismo ang nag-iimbak |
|---|---|---|---|
| Naglalaman ng | Bawat palitan sa isang pag-uusap | Mga hinango na katotohanan tungkol sa user, buod, at natutuhang tagubilin | Anumang idisenyo mo |
| Tagal | Isang pag-uusap | Sa iba't ibang pag-uusap, naka-key ayon sa `scope` | Hanggang tanggalin mo ito |
| Pagkuha ng impormasyon | Wala (pag-playback) | Awtomatikong ginagawa ng isang modelo sa chat, saka ini-embed para sa paghahanap | Ikaw ang magsusulat nito |
| Mga kailangan | Isang ID ng pag-uusap | Modelo sa chat, modelo ng embedding, at saklaw para sa bawat user | Isang database at code para sa pagkuha ng impormasyon |
| Pagtanggal | Tanggalin ang pag-uusap | `delete_scope` para sa isang user, o tanggalin ang store | Ang code mo |

Gamitin ang memorya para sa mga katotohanang *natutuhan* ng ahente tungkol sa isang tao. Gamitin ang Foundry IQ o AI Search para sa piniling
kaalaman ng kumpanya, at paghahanap ng file para sa sariling mga dokumento ng user.

### Mga skill kumpara sa mga tool at MCP

| | Tool o MCP server ([Aralin 6](../lesson-6-toolbox/README.md)) | Skill (araling ito, paunang bersyon) |
|---|---|---|
| Ano ito | Isang endpoint na puwedeng tawagin at *gumagawa* ng isang bagay | Isang folder na may `SKILL.md` nagsasabi sa modelo *kung paano* gagawa ng isang bagay |
| Pag-bersyon | Mga bersyon ng toolbox | Hindi nagbabagong mga bersyon ng skill at nababagong default |
| Nagpapatakbo ng code | Oo, sa server | Hindi, mga tagubilin ito (kasama ang mga opsyonal na reference file) |

Maaaring i-pin ang isang skill sa isang prompt agent na gumagamit ng Microsoft Copilot harness (paunang bersyon), iugnay sa
isang toolbox, o i-download sa isang proyekto ng ahente.

## 2. Memorya

### Gumawa ng embedding deployment

Kailangan ng memory store ng embedding deployment. Gumawa nito sa iyong Foundry account (nasa account ang mga deployment
hindi sa subscription). Sapat na ang kapasidad 1 para sa araling ito. Kung `Standard` hindi ito iniaalok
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

### Gumawa ng store at ahente, saka patakbuhin ang demo

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` gumagawa ng memory store (`MemoryStoreDefaultDefinition` gamit ang iyong mga modelo sa chat at embedding,
naka-enable ang profile ng user at buod ng chat) at isang prompt agent na may `MemorySearchPreviewTool`. Ang
saklaw ng tool ay `{{$userId}}`, na pinupunan ng Foundry mula sa `x-memory-user-id` header na ipinapadala mo sa bawat tawag.

`demo` nagpapatakbo ng tatlong pag-uusap:

1. Sinabi ni Alice na vegetarian siya, mahilig sa dark roast coffee, at nagtatrabaho siya gamit ang Python.
2. Naghihintay ang script **nang isang beses** (default na 70 s) dahil asynchronous ang pagkuha ng impormasyon at may debounce ito sa pamamagitan ng
   `update_delay`.
3. Sa isang bagong-bagong pag-uusap, tinanong ni Alice kung ano ang oorderin. Naaalala ng ahente ang mga katotohanan tungkol sa kanya.
4. Sa bagong pag-uusap ni Bob, itinanong ang parehong tanong. Walang alam ang ahente tungkol sa kanya.

Naobserbahang output (pinaikli):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Suriin at tanggalin ang mga memorya ng isang user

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

Kasama sa limang item ang mga katotohanan sa profile, buod ng chat, at dalawang *pamamaraan* item (na natutuhang
tagubilin). Naka-on bilang default ang procedural memory, kaya asahang higit pa sa mga katotohanang ipinasok mo ang makikita.

### Pagkapribado at kaligtasan

- Nag-iimbak ang mga memory store ng personal na data. Sabihin sa mga user kung ano ang iniingatan at bigyan sila ng paraan para tanggalin ito
  (`delete_scope` para sa bawat user; hindi na maibabalik ang pagtanggal ng store).
- Gamitin ang `user_profile_details` para hindi isama ang sensitibong data, at `default_ttl_seconds` (itakda ito sa paggawa)
  para sa awtomatikong pag-expire.
- Maaaring lasunin ang memorya sa pamamagitan ng prompt injection. Gamitin ang Content Safety at subukan ito laban sa mga mapanlinlang na input.
- Mga limitasyon: 100 saklaw bawat store at 10,000 memorya bawat saklaw. Hindi ito sinusuportahan sa VNet.

## 3. Mga skill

Ang dalawang bersyon ng skill sa folder na ito ay `skills/dev-onboarding/v1` at `v2`. Nagdaragdag ang bersyon 2 ng
obligadong hakbang para sa pagsasanay sa seguridad. Bawat folder ay may `SKILL.md` kasamang `name` at `description` front
matter (na parehong walang panipi; ang pangalan ay dapat binubuo ng maliliit na titik, numero, at gitling, at hindi lalampas sa 64 na karakter).

### Gamit ang azd

Isahan ang command group na `azd ai skill` (pangngalan). Ang front matter na `name` ay dapat tumugma sa pangalan ng skill,
kaya gumamit ng kopya ng folder na ang `name` pangalan ay tumutugma sa skill na gagawin mo.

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

`update` hindi kailanman binabago ang kasalukuyang bersyon; ginagawa nito ang kasunod na bersyon. `--set-default-version` itinatakda ang
default para sa pagbabalik sa dating bersyon.

### Gamit ang SDK

`manage_skill.py` gumagamit ng `project.beta.skills`. Kino-compress nito ang folder bilang zip (kasama ang `SKILL.md` sa ugat ng archive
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

Ginawa ring default ng pag-upload ng bersyon ang bersyong iyon, kaya patakbuhin ang `default` kapag gusto mong bumalik sa dating bersyon.

### Iugnay sa isang ahente at magtanong

Nangangailangan ang pag-ugnay ng rehiyon at proyekto na sumusuporta sa Microsoft Copilot harness (paunang bersyon). I-pin ang isang
bersyon para hindi magbago ang ahente kapag nagbago ang default:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Sinunod ng sagot ang checklist ng skill, pati ang hakbang sa seguridad ng bersyon 2. Ang mga harness agent ay
naaabot lamang sa pamamagitan ng sarili nilang agent endpoint at nangangailangan ng pag-uusap sa bawat tawag, na
`ask` pinangangasiwaan ng

## 4. Maglinis

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Tanggalin ang skill agent gamit ang agents API (`force`), saka tanggalin ang embedding deployment:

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
| Hindi naaalala ng ikalawang session ni Alice | Asynchronous ang pagkuha ng impormasyon. Maghintay nang mas matagal sa `MEMORY_UPDATE_DELAY`, o dagdagan ang `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` Nabibigo ang pag-upload ng skill | May sarili itong pag-sign in sa azd: patakbuhin ang `azd auth login`. Ginagamit ng SDK script ang `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Gamitin ang `get_openai_client(agent_name=...)` bilang `manage_skill.py ask` ginagawa rin. |
| `conversation parameter is required` | Gumawa muna ng pag-uusap at ibigay ang ID nito. |
| Tinanggihan ang pag-upload ng skill | Walang panipi ang `name` at `description`, dapat tumugma ang pangalan sa pangalan ng skill, at hanggang 512 file lamang. |

## Ano ang napatunayan

**Aktuwal na sinubukan (10 Disyembre 2026, pansamantalang proyekto, North Central US):** paggawa ng embedding deployment,
memory store at ahente; pag-alala sa iba't ibang pag-uusap para sa isang user at paghihiwalay para sa isa pa;
`search_memories`, `delete_scope`, pagtanggal ng store at ahente; paggawa ng skill gamit ang SDK, ikalawang bersyon, paglilista ng
mga bersyon, pagpapalit ng default, pag-ugnay sa Copilot harness agent, isang `ask`, at pagtanggal ng embedding
deployment.

**Hindi sinubukan nang aktuwal:** ang mga `azd ai skill` command (nabigo ang pagpapatotoo ng azd sa kapaligiran ng pagsubok
, kaya sinuri ang mga ito offline batay lamang sa tulong ng CLI), `azd ai skill download`, at
ang pag-ugnay ng skill sa isang toolbox.

**Offline:** `tests/test_memory_and_skills.py` sinusuri ang front matter at mga bersyon ng skill, mga command sa README
at mga helper sa halimbawa, nang walang network.

## Mga Pinagmulan

- [Memorya sa Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Gumawa at gumamit ng memorya](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Mga skill](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Gumamit ng mga tool at skill kasama ang Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Iskedyul ng pagreretiro ng modelo](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Format ng Agent Skills](https://agentskills.io)

## Mga susunod na hakbang

Bumalik sa [Aralin 5](../lesson-5-hosted-agents-production/README.md) para sa imbakan ng pag-uusap, o
pumunta sa [Aralin 6](../lesson-6-toolbox/README.md) para pamahalaan ang mga tool at iugnay ang mga skill sa isang toolbox.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->