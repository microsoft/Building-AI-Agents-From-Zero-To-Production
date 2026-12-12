# Somo la 14: Kumbukumbu ya muda mrefu na ujuzi unaoweza kutumika tena kwa mawakala wa Foundry (hakiki)

> **Hali: hakiki. Taarifa za Learn zimekaguliwa tarehe 10 Desemba 2026.** Hifadhi za kumbukumbu, zana ya kutafuta kumbukumbu, Foundry
> ujuzi na mfumo wa Microsoft Copilot vyote ni vipengele vya hakiki. Majina, vikomo na maeneo vinaweza
> kubadilika. Angalia [Masharti ya Ziada ya Matumizi ya Hakiki za Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Utajifunza nini

- Jinsi **hifadhi ya kumbukumbu** inavyohifadhi ukweli kuhusu mtumiaji katika mazungumzo mbalimbali, na jinsi hilo linavyotofautiana na
  hifadhi ya mazungumzo katika [Somo la 5](../lesson-5-hosted-agents-production/README.md).
- Jinsi ya kuweka kumbukumbu kwa kila mtumiaji, kuiunganisha na wakala kwa kutumia zana ya kutafuta kumbukumbu, na kufuta
  kumbukumbu za mtumiaji.
- Jinsi ya kuunda **ujuzi** (kifurushi chenye matoleo `SKILL.md` kilichowekwa matoleo), kuchapisha toleo la 2, na kuunganisha toleo
  lililofungwa kwenye wakala.
- Jinsi ujuzi unavyotofautiana na zana na seva za MCP ulizosimamia katika [Somo la 6](../lesson-6-toolbox/README.md).

## Mahitaji ya awali

| Mahitaji | Maelezo |
|------|--------|
| Mradi wa Foundry | Mradi wa Microsoft Foundry katika eneo linalotumia kumbukumbu (na mfumo wa Copilot kwa hatua ya kuunganisha ujuzi). Angalia kurasa za Learn katika [Vyanzo](#sources). |
| Jukumu | Mtumiaji wa Foundry kwenye mradi |
| Muundo wa mazungumzo | Usambazaji wa `gpt-5.1` muundo (`FOUNDRY_MODEL`) |
| Muundo wa embeddings | Usambazaji wa embeddings katika mradi huohuo (`MEMORY_EMBEDDING_MODEL`). Mfano wa Learn unatumia `text-embedding-3-small`. Angalia ratiba ya kusitishwa kwa miundo kabla ya kuchagua. |
| Zana | Python 3.12+, Azure CLI ikiwa umeingia (`az login`), `azd` 1.40.2 au toleo la baadaye lenye kiendelezi cha `azure.ai.skills` 1.0.1 |
| Vifurushi | `pip install -r requirements.txt` (inatumia `azure-ai-projects` 2.11.0) |
| Gharama | Usambazaji wa embeddings, miito ya miundo na uchimbaji wa kumbukumbu hutozwa. Weka uwezo mdogo na usafishe mwishoni. |

## 1. Dhana

### Kumbukumbu dhidi ya historia ya mazungumzo

| | Hifadhi ya mazungumzo (Somo la 5) | Hifadhi ya kumbukumbu (somo hili, hakiki) | Historia unayohifadhi mwenyewe |
|---|---|---|---|
| Huhifadhi | Kila zamu ya mazungumzo moja | Ukweli kuhusu mtumiaji uliofupishwa, muhtasari na maagizo yaliyojifunzwa | Unachobuni |
| Muda wa kuhifadhi | Mazungumzo moja | Katika mazungumzo mbalimbali, kwa kutumia kitambulisho cha `scope` | Hadi utakapoifuta |
| Uchimbaji | Hakuna (kucheza tena) | Hufanywa kwa ajili yako na modeli ya mazungumzo, kisha huwekwa kwenye embeddings kwa ajili ya utafutaji | Unaiandika |
| Inahitaji | Kitambulisho cha mazungumzo | Modeli ya mazungumzo, modeli ya embeddings, upeo kwa kila mtumiaji | Hifadhidata na msimbo wa urejeshaji |
| Futa | Futa mazungumzo | `delete_scope` kwa mtumiaji mmoja, au futa hifadhi | Msimbo wako |

Tumia kumbukumbu kwa ukweli ambao wakala *amejifunza* kuhusu mtu. Tumia Foundry IQ au AI Search kwa maarifa ya kampuni yaliyopangwa
na utafutaji wa faili kwa nyaraka za mtumiaji mwenyewe.

### Ujuzi dhidi ya zana dhidi ya MCP

| | Zana au seva ya MCP ([Somo la 6](../lesson-6-toolbox/README.md)) | Ujuzi (somo hili, hakiki) |
|---|---|---|
| Ni nini | Mwisho wa huduma unaoweza kuitwa ambao *hufanya* jambo fulani | Folda iliyo na faili ya `SKILL.md` inayoeleza modeli *jinsi* ya kufanya jambo fulani |
| Uwekaji matoleo | Matoleo ya kisanduku cha zana | Matoleo ya ujuzi yasiyobadilika pamoja na chaguo-msingi linaloweza kubadilishwa |
| Huendesha msimbo | Ndiyo, kwenye seva | Hapana, ni maagizo (pamoja na faili za marejeleo za hiari) |

Ujuzi unaweza kufungwa kwenye wakala wa kidokezo anayetumia mfumo wa Microsoft Copilot (hakiki), kuunganishwa kwenye
kisanduku cha zana, au kupakuliwa kwenye mradi wa wakala.

## 2. Kumbukumbu

### Unda usambazaji wa embeddings

Hifadhi ya kumbukumbu inahitaji usambazaji wa embeddings. Unda mmoja katika akaunti yako ya Foundry (usambazaji hukaa kwenye
akaunti, si kwenye usajili). Uwezo wa 1 unatosha kwa somo hili. Ikiwa `Standard` haipatikani
katika eneo lako, tumia `GlobalStandard`.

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

### Weka mazingira

Nakili `.env.example`, ijaze, kisha uiweke kwa export. Mfano wa kipindi kimoja:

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

### Unda hifadhi na wakala, kisha endesha onyesho

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` huunda hifadhi ya kumbukumbu (`MemoryStoreDefaultDefinition` kwa kutumia miundo yako ya mazungumzo na embeddings,
wasifu wa mtumiaji na muhtasari wa mazungumzo vikiwashwa) na wakala wa kidokezo wenye `MemorySearchPreviewTool`. Upeo wa zana ni
upeo wake ni `{{$userId}}`, ambao Foundry hujaza kutoka kwenye `x-memory-user-id` kichwa unachotuma kwa kila mwito.

`demo` huendesha mazungumzo matatu:

1. Alice anasema yeye ni mlaji mboga, anapenda kahawa iliyokaangwa sana na anafanya kazi na Python.
2. Hati husubiri **mara moja** (sekunde 70 kwa chaguo-msingi) kwa sababu uchimbaji haufanyiki papo hapo na huahirishwa kwa muda mfupi ili kuzuia marudio
   `update_delay`.
3. Mazungumzo mapya kabisa ya Alice yanauliza aagize nini. Wakala anakumbuka ukweli kumhusu.
4. Mazungumzo mapya ya Bob yanauliza swali lilelile. Wakala hajui chochote kumhusu.

Matokeo yaliyoonekana (yamefupishwa):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Kagua na ufute kumbukumbu za mtumiaji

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

Vipengee vitano vilijumuisha ukweli wa wasifu, muhtasari wa mazungumzo na vipengee viwili vya *kiutaratibu* vitu (vilivyojifunza
maagizo). Kumbukumbu ya kiutaratibu imewashwa kwa chaguo-msingi, kwa hiyo tarajia zaidi ya ukweli ulioandika.

### Faragha na usalama

- Hifadhi za kumbukumbu huhifadhi data binafsi. Waambie watumiaji kinachohifadhiwa na uwape njia ya kukifuta
  (`delete_scope` kwa kila mtumiaji; kufuta hifadhi hakuwezi kutenduliwa).
- Tumia `user_profile_details` kuondoa data nyeti, na `default_ttl_seconds` (huwekwa wakati wa kuunda)
  kwa ajili ya kuisha kiotomatiki.
- Kumbukumbu zinaweza kuwekewa maudhui yenye sumu kupitia udungaji wa vidokezo. Tumia Content Safety na ujaribu kwa mashambulizi ya kupinga.
- Vikomo: upeo 100 kwa kila hifadhi na kumbukumbu 10,000 kwa kila upeo. Haitumiki na VNet.

## 3. Ujuzi

Matoleo mawili ya ujuzi katika folda hii ni `skills/dev-onboarding/v1` na `v2`. Toleo la 2 linaongeza hatua ya
lazima ya mafunzo ya usalama. Kila folda ina `SKILL.md` yenye `name` na `description` sehemu ya
mbele (vyote vikiwa bila alama za kunukuu; jina lina herufi ndogo, tarakimu na vistari tu, na lina upeo wa vibambo 64).

### Kwa kutumia azd

Kikundi cha amri kiko katika umbo la `azd ai skill` (umoja). Sehemu ya mbele `name` lazima ilingane na jina la ujuzi,
kwa hiyo tumia nakala ya folda ambayo `name` linalingana na ujuzi unaounda.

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

`update` haibadilishi toleo lililopo; huunda toleo linalofuata. `--set-default-version` hubadilisha
chaguo-msingi kwa ajili ya kurejesha toleo la awali.

### Kwa kutumia SDK

`manage_skill.py` hutumia `project.beta.skills`. Hufunga folda hiyo katika faili ya zip (pamoja na `SKILL.md` kwenye mzizi wa
kumbukumbu), hukagua jina, kisha hupakia.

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

Kupakia toleo pia kulilifanya kuwa chaguo-msingi, kwa hiyo endesha `default` unapotaka kurejesha toleo la awali.

### Unganisha na wakala kisha uulize

Kuunganisha kunahitaji eneo na mradi unaotumia mfumo wa Microsoft Copilot (hakiki). Funga
toleo ili wakala lisibadilike chaguo-msingi linapobadilika:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Jibu lilifuata orodha ya ukaguzi ya ujuzi, ikijumuisha hatua ya usalama ya toleo la 2. Mawakala wa mfumo ni
wanaoweza kufikiwa tu kupitia mwisho wao wa wakala na wanahitaji mazungumzo kwa kila mwito, jambo ambalo
`ask` hushughulikia.

## 4. Safisha

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Futa wakala wa ujuzi kwa kutumia API ya mawakala (`force`), kisha ufute usambazaji wa embeddings:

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

## Utatuzi wa matatizo

| Dalili | Suluhisho |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Tumia `--sku-name GlobalStandard`. |
| Kipindi cha pili cha Alice hakikumbuki | Uchimbaji haufanyiki papo hapo. Subiri zaidi ya `MEMORY_UPDATE_DELAY`, au ongeza `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` inashindwa kwa hitilafu ya uthibitishaji | azd ina mfumo wake wa kuingia: endesha `azd auth login`. Hati ya SDK hutumia `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Tumia `get_openai_client(agent_name=...)` kama `manage_skill.py ask` inavyofanya. |
| `conversation parameter is required` | Unda mazungumzo kwanza kisha upitishe kitambulisho chake. |
| Upakiaji wa ujuzi umekataliwa | Bila alama za kunukuu `name` na `description`, jina linalingana na jina la ujuzi, faili zisizozidi 512. |

## Kilichothibitishwa

**Moja kwa moja (10 Desemba 2026, mradi wa majaribio, North Central US):** kuunda usambazaji wa embeddings,
hifadhi ya kumbukumbu na wakala; kukumbuka kati ya mazungumzo kwa mtumiaji mmoja na kutenganisha data kwa mwingine;
`search_memories`, `delete_scope`, kufuta hifadhi na wakala; kuunda ujuzi kwa SDK, toleo la pili, kuorodhesha
matoleo, kubadilisha chaguo-msingi, kuunganisha kwenye wakala wa mfumo wa Copilot, `ask`moja, na kufuta; kufuta usambazaji wa embeddings
.

**Haikuthibitishwa moja kwa moja:** amri za `azd ai skill` hizi (uthibitishaji wa azd ulifeli katika mazingira ya jaribio
, kwa hiyo zimekaguliwa nje ya mtandao kwa kutumia msaada wa CLI pekee), `azd ai skill download`, na
kuunganisha ujuzi kwenye kisanduku cha zana.

**Nje ya mtandao:** `tests/test_memory_and_skills.py` hukagua sehemu ya mbele ya ujuzi na matoleo, amri za README
na visaidizi vya mfano, bila mtandao.

## Vyanzo

- [Kumbukumbu katika Huduma ya Wakala ya Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Unda na utumie kumbukumbu](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Ujuzi](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Tumia zana na ujuzi na mfumo wa Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ratiba ya kusitishwa kwa miundo](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Muundo wa Agent Skills](https://agentskills.io)

## Hatua zinazofuata

Rudi kwenye [Somo la 5](../lesson-5-hosted-agents-production/README.md) kwa ajili ya hifadhi ya mazungumzo, au
nenda kwenye [Somo la 6](../lesson-6-toolbox/README.md) ili kusimamia zana na kuunganisha ujuzi kwenye kisanduku cha zana.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->