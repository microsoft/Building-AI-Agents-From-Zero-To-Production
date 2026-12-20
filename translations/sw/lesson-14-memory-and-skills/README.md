# Somo la 14: Kumbukumbu za muda mrefu na ujuzi unaoweza kutumika tena kwa mawakala wa Foundry (hakikisho)

> **Hali: hakikisho. Taarifa za Learn zilihakikiwa tarehe 10 Desemba 2026.** Hifadhi za kumbukumbu, zana ya kutafuta kumbukumbu, Foundry
> ujuzi na harness ya Microsoft Copilot zote ni vipengele vya hakikisho. Majina, vikomo na maeneo yanaweza
> kubadilika. Tazama [Masharti ya Ziada ya Matumizi ya Hakikisho la Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Mambo utakayojifunza

- Jinsi **hifadhi ya kumbukumbu** inavyohifadhi ukweli kuhusu mtumiaji katika mazungumzo mbalimbali, na jinsi hiyo inavyotofautiana na
  hifadhi ya mazungumzo katika [Somo la 5](../lesson-5-hosted-agents-production/README.md).
- Jinsi ya kuweka wigo wa kumbukumbu kwa kila mtumiaji, kuiambatisha kwa wakala kwa kutumia zana ya kutafuta kumbukumbu, na kufuta
  kumbukumbu za mtumiaji.
- Jinsi ya kuunda **ujuzi** (kifurushi chenye matoleo `SKILL.md` cha), kuchapisha toleo la 2, na kuambatisha toleo lililobainishwa
  kwa wakala.
- Jinsi ujuzi unavyotofautiana na zana na seva za MCP ulizosimamia katika [Somo la 6](../lesson-6-toolbox/README.md).

## Mahitaji ya awali

| Kinachohitajika | Maelezo |
|------|--------|
| Mradi wa Foundry | Mradi wa Microsoft Foundry katika eneo linalotumia kumbukumbu (na harness ya Copilot kwa hatua ya kuambatisha ujuzi). Angalia kurasa za Learn katika [Vyanzo](#sources). |
| Jukumu | Mtumiaji wa Foundry kwenye mradi |
| Modeli ya mazungumzo | A `gpt-5.1` deployment (`FOUNDRY_MODEL`) |
| Modeli ya embedding | Deployment ya embedding katika mradi huo huo (`MEMORY_EMBEDDING_MODEL`). Mfano wa Learn unatumia `text-embedding-3-small`. Angalia ratiba ya kusitishwa kwa modeli kabla ya kuchagua. |
| Zana | Python 3.12+, Azure CLI ikiwa umeingia (`az login`), `azd` 1.40.2 au toleo jipya zaidi pamoja na kiendelezi cha `azure.ai.skills` 1.0.1 |
| Vifurushi | `pip install -r requirements.txt` (hutumia `azure-ai-projects` 2.11.0) |
| Gharama | Deployment ya embedding, miito ya modeli na utoaji wa kumbukumbu hutozwa. Weka uwezo mdogo na usafishe mwishoni. |

## 1. Dhana

### Kumbukumbu dhidi ya historia ya mazungumzo

| | Hifadhi ya mazungumzo (Somo la 5) | Hifadhi ya kumbukumbu (somo hili, hakikisho) | Historia unayohifadhi mwenyewe |
|---|---|---|---|
| Huhifadhi | Kila zamu ya mazungumzo moja | Ukweli kuhusu mtumiaji uliobainishwa, muhtasari na maagizo yaliyojifunzwa | Chochote unachobuni |
| Muda wa kuhifadhi | Mazungumzo moja | Katika mazungumzo mbalimbali, kwa kutumia ufunguo wa `scope` | Hadi utakapoifuta |
| Utoaji | Hakuna (kucheza tena) | Hufanywa kiotomatiki na modeli ya mazungumzo, kisha huwekwa kwenye embedding kwa ajili ya utafutaji | Unaandika wewe |
| Kinachohitajika | Kitambulisho cha mazungumzo | Modeli ya mazungumzo, modeli ya embedding, wigo kwa kila mtumiaji | Hifadhidata na msimbo wa urejeshaji |
| Kufuta | Futa mazungumzo | `delete_scope` ya mtumiaji mmoja, au futa hifadhi | Msimbo wako |

Tumia kumbukumbu kwa ukweli ambao wakala *umejifunza* kuhusu mtu. Tumia Foundry IQ au AI Search kwa taarifa za kampuni zilizoratibiwa
na utafutaji wa faili kwa hati za mtumiaji mwenyewe.

### Ujuzi dhidi ya zana dhidi ya MCP

| | Zana au seva ya MCP ([Somo la 6](../lesson-6-toolbox/README.md)) | Ujuzi (somo hili, hakikisho) |
|---|---|---|
| Ni nini | Mwisho wa huduma unaoweza kuitwa ambao *hutekeleza* jambo fulani | Folda yenye `SKILL.md` inayoiambia modeli *jinsi* ya kufanya jambo fulani |
| Udhibiti wa matoleo | Matoleo ya kisanduku cha zana | Matoleo ya ujuzi yasiyobadilika pamoja na toleo chaguomsingi linaloweza kubadilishwa |
| Huendesha msimbo | Ndiyo, kwenye seva | Hapana, ni maagizo (pamoja na faili za marejeleo za hiari) |

Ujuzi unaweza kubainishwa kwenye wakala wa prompt unaotumia harness ya Microsoft Copilot (ya hakikisho), kuambatishwa kwa
kisanduku cha zana, au kupakuliwa kwenye mradi wa wakala.

## 2. Kumbukumbu

### Unda deployment ya embedding

Hifadhi ya kumbukumbu inahitaji deployment ya embedding. Unda moja katika akaunti yako ya Foundry (deployments ziko kwenye
akaunti, si usajili). Uwezo wa 1 unatosha kwa somo hili. Ikiwa `Standard` haipatikani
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

Nakili `.env.example`, ijaze, kisha uihamishe nje. Mfano wa kipindi kimoja:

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

`setup` huunda hifadhi ya kumbukumbu (`MemoryStoreDefaultDefinition` kwa modeli zako za mazungumzo na embedding,
wasifu wa mtumiaji na muhtasari wa mazungumzo vikiwa vimewezeshwa) na wakala wa prompt wenye `MemorySearchPreviewTool`. Wigo wa zana ni
ambao ni `{{$userId}}`, ambao Foundry hujaza kutoka kwenye `x-memory-user-id` kichwa unachotuma kwa kila ombi.

`demo` huendesha mazungumzo matatu:

1. Alice anasema yeye ni mlaji mboga, anapenda kahawa iliyokaangwa kwa kiwango cha kati na anafanya kazi na Python.
2. Hati husubiri **mara moja** (sekunde 70 chaguomsingi) kwa sababu utoaji hufanyika kwa njia isiyolingana na maombi na hucheleweshwa kwa muda mfupi
   `update_delay`.
3. Mazungumzo mapya kabisa ya Alice yanauliza cha kuagiza. Wakala anakumbuka ukweli kumhusu.
4. Mazungumzo mapya ya Bob yanauliza swali hilo hilo. Wakala hajui chochote kumhusu.

Matokeo yaliyoonekana (yaliyofupishwa):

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

Vipengee vitano vilijumuisha ukweli wa wasifu, muhtasari wa mazungumzo na vipengee viwili vya *kiutaratibu* vya kumbukumbu (vilivyojifunza
maagizo). Kumbukumbu za kiutaratibu huwashwa kwa chaguomsingi, kwa hivyo tarajia zaidi ya ukweli ulioandika.

### Faragha na usalama

- Hifadhi za kumbukumbu huhifadhi data binafsi. Waambie watumiaji kinachohifadhiwa na uwape njia ya kukifuta
  (`delete_scope` kwa kila mtumiaji; kufuta hifadhi hakuwezi kutenduliwa).
- Tumia `user_profile_details` kuondoa data nyeti, na `default_ttl_seconds` (iliyowekwa wakati wa kuunda)
  kwa ajili ya kuisha kiotomatiki kwa muda.
- Kumbukumbu zinaweza kuwekewa maudhui hasidi kupitia udanganyifu wa prompt. Tumia Content Safety na ujaribu kwa njia pinzani.
- Vikomo: wigo 100 kwa kila hifadhi na kumbukumbu 10,000 kwa kila wigo. Haitumiki pamoja na VNet.

## 3. Ujuzi

Matoleo mawili ya ujuzi katika folda hii ni `skills/dev-onboarding/v1` na `v2`. Toleo la 2 linaongeza hatua ya
lazima ya mafunzo ya usalama. Kila folda ina `SKILL.md` yenye `name` na `description` maelezo
ya mwanzo (zote bila alama za kunukuu; jina lina herufi ndogo, tarakimu na vistari, lisizidi vibambo 64).

### Kwa kutumia azd

Kundi la amri liko katika umoja `azd ai skill` (umoja). Maelezo ya mwanzo `name` lazima yalingane na jina la ujuzi,
kwa hivyo tumia nakala ya folda ambayo `name` inalingana na ujuzi unaounda.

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
chaguomsingi kwa ajili ya kurejesha toleo la awali.

### Kwa kutumia SDK

`manage_skill.py` hutumia `project.beta.skills`. Hubana folda hiyo (pamoja na `SKILL.md` kwenye
mzizi)wa hifadhi ya kumbukumbu, hukagua jina na kuipakia.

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

Kupakia toleo pia hulifanya kuwa chaguomsingi, kwa hivyo endesha `default` unapotaka kurejesha toleo la awali.

### Ambatisha kwa wakala na uulize

Kuambatisha kunahitaji eneo na mradi unaotumia harness ya Microsoft Copilot (ya hakikisho). Bainisha
toleo ili wakala lisibadilike toleo chaguomsingi linapobadilika:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Jibu lilifuata orodha hakiki ya ujuzi, ikijumuisha hatua ya usalama ya toleo la 2. Mawakala wa harness
wanaweza kufikiwa tu kupitia mwisho wao wenyewe wa wakala na wanahitaji mazungumzo katika kila ombi, jambo ambalo
`ask` hushughulikia.

## 4. Safisha

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Futa wakala wa ujuzi kwa kutumia API ya mawakala (`force`), kisha ufute deployment ya embedding:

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
| Kumbukumbu hazikumbuki katika kipindi cha pili cha Alice | Utoaji hufanyika kwa njia isiyolingana na maombi. Subiri zaidi ya `MEMORY_UPDATE_DELAY`, au ongeza `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` inashindwa kwa hitilafu ya uthibitishaji | azd ina utaratibu wake wa kuingia: endesha `azd auth login`. Hati ya SDK hutumia `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Tumia `get_openai_client(agent_name=...)` kama `manage_skill.py ask` inavyofanya. |
| `conversation parameter is required` | Unda mazungumzo kwanza na upitishe kitambulisho chake. |
| Upakiaji wa ujuzi umekataliwa | Bila alama za kunukuu `name` na `description`, jina lilingane na jina la ujuzi, faili zisizozidi 512. |

## Kilichothibitishwa

**Moja kwa moja (10 Desemba 2026, mradi wa muda, North Central US):** kuunda deployment ya embedding,
hifadhi ya kumbukumbu na wakala; kukumbuka kati ya mazungumzo kwa mtumiaji mmoja na kutenga kumbukumbu za mtumiaji mwingine;
`search_memories`, `delete_scope`, kufuta hifadhi na wakala; kuunda ujuzi kwa SDK, toleo la pili, kuorodhesha
matoleo, kubadilisha toleo chaguomsingi, kuambatisha kwa wakala wa Copilot harness, `ask`moja, na kufuta deployment ya embedding
.

**Haikuthibitishwa moja kwa moja:** amri za `azd ai skill` azd (uthibitishaji ulishindwa katika mazingira ya jaribio
, kwa hivyo zilihakikiwa nje ya mtandao kwa kutumia msaada wa CLI pekee), `azd ai skill download`, na
kuambatisha ujuzi kwenye kisanduku cha zana.

**Nje ya mtandao:** `tests/test_memory_and_skills.py` hukagua maelezo ya mwanzo ya ujuzi na matoleo, amri za README
na visaidizi vya mfano, bila muunganisho wa mtandao.

## Vyanzo

- [Kumbukumbu katika Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Unda na utumie kumbukumbu](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Ujuzi](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Tumia zana na ujuzi pamoja na Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ratiba ya kusitishwa kwa modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Muundo wa Agent Skills](https://agentskills.io)

## Hatua zinazofuata

Rudi kwenye [Somo la 5](../lesson-5-hosted-agents-production/README.md) kwa ajili ya hifadhi ya mazungumzo, au
nenda kwenye [Somo la 6](../lesson-6-toolbox/README.md) ili kusimamia zana na kuambatisha ujuzi kwenye kisanduku cha zana.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->