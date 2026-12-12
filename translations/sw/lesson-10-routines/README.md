# Somo la 10: Endesha mawakala kwa ratiba au tukio ukitumia routines (hakikisho la awali)

> **Onyesho la hakikisho.** Routines na kiendelezi cha `azd ai routine` viko katika hakikisho la awali na vinaweza kubadilika. Somo hili lilihakikiwa kwa kutumia Microsoft Learn na huduma inayotumika tarehe 10 Desemba 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Hadi sasa umeanzisha kila uendeshaji wa wakala mwenyewe. A **routine** huiambia Microsoft Foundry kumwita wakala kwa niaba yako kichochezi kinapowashwa: kwa wakati fulani, kwa ratiba ya cron, au tukio linapowasili. Katika somo hili utaunda wakala mdogo wa "muhtasari wa mkutano wa kila siku", umendeshe kwa routine ya mara moja na routine ya cron, ukague uendeshaji, kisha ufute kila kitu.

## Kilichothibitishwa

| Sehemu | Hali |
|------|--------|
| Majaribio ya nje ya mtandao (`tests/test_routines.py`): skima ya YAML, kiwango cha chini cha cron, mantiki ya visaidizi, amri za README, hakuna vitambulishi | Yamefaulu ndani ya kifaa; CI huyatekeleza kwa kila ombi la kuvuta mabadiliko |
| Kuunda wakala na routines kwa kutumia Python SDK; routine ya mara moja na routine ya `*/5` cron kila moja iliwashwa na kukamilika; `enable`, `disable`, `dispatch`, `list`, `delete` | Uendeshaji wa moja kwa moja tarehe 10 Desemba 2026 |
| `azd ai routine create --file`, `show`, `delete` | Uendeshaji wa moja kwa moja. `list` ilirudisha "No routines found" ingawa routines zilikuwepo; tumia SDK `list` (tazama [Utatuzi wa matatizo](#troubleshooting)) |
| Kusoma jibu la wakala kwa uendeshaji wa routine | **Haijathibitishwa.** Rekodi ya uendeshaji hutoa `response_id`, lakini kuipata kutoka Responses API kulirudisha 404 katika jaribio letu |
| Vichochezi vya matukio (`github_issue`, Teams `custom`) | **Haijaendeshwa.** Vinahitaji muunganisho wa GitHub au Teams; vimeelezwa kwa kutumia Learn pekee |
| `azd ai routine update`, na `create` pamoja na `--trigger/--at/--time-zone` bendera | **Haijaendeshwa moja kwa moja** |

## Malengo ya kujifunza

- Eleza routine ni nini, na si nini.
- Chagua kichochezi (cha mara moja, kinachojirudia, cha tukio) na uzingatie mipaka yake.
- Andika routine kama faili la YAML au liunde kupitia mstari wa amri au Python.
- Soma historia ya uendeshaji, sitisha routine, na **ulifute** ili ikome kutumia tokeni.

## Mahitaji ya awali

- Masomo ya 1-2 (wakala wa prompt) na, kwa hali inayopangishwa, [Somo la 4](../lesson-4-agentdeployment/README.md) na [Somo la 5](../lesson-5-hosted-agents-production/README.md).
- Mradi wa Microsoft Foundry wenye `gpt-5.1` deployment, katika [eneo linalotumika](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (si UK West, Switzerland West, Japan West, UAE North au Norway East).
- Jukumu la **Mtumiaji wa Foundry** au la juu zaidi (au la juu zaidi) kwenye mradi.
- Python 3.12+, Azure CLI (`az login`) na Azure Developer CLI (`azd`) pamoja na kiendelezi cha routines: `azd ext install azure.ai.routines`.

> **Gharama.** Routine itaendelea kuwashwa, na kila kuwashwa kutaendesha modeli, hadi uifute. Futa kila routine utakayounda. Sehemu ya [Usafishaji](#clean-up) iwe ya kwanza akilini mwako, si ya mwisho.

## 1. Routine ni nini

Routine ni kanuni iliyohifadhiwa: **kichochezi kimoja** pamoja na **kitendo kimoja**. Kichochezi kinapowashwa, Foundry humwita wakala wako kwa kutumia ingizo ulilohifadhi. Routine si:

| Si | Sababu |
|-----------|-----|
| simu ya [A2A](../lesson-7-multi-agent-a2a/README.md) ya | A2A ni wakala mmoja kumwita mwingine huku ukisubiri. Routine haina mpigaji: jukwaa ndilo mpigaji, baadaye. |
| Kazi ya CI au cron kwenye mashine yako | Huendeshwa katika Foundry, kwa utambulisho wa wakala, hata kompyuta yako mpakato ikiwa imezimwa. |
| Mzunguko wa wakala anayepangishwa | Wakala anayepangishwa huendesha msimbo wako anapoitwa. Routine huamua *wakati* wa kumwita. Zana ya vikumbusho inayopatikana kwa wakala anayepangishwa pekee huruhusu wakala kujipangia ratiba badala yake. |

### Vichochezi

| Kichochezi `type` | Huwashwa | Vikomo |
|----------------|-------|--------|
| `schedule` | Kwa usemi wa cron wenye sehemu 5 | Angalau dakika 5 kati ya uendeshaji (huduma hukataa `*/2 * * * *`); `time_zone` inayohitajika (jina la IANA au Windows) |
| `timer` | Mara moja, kwa wakati wa ISO 8601 wenye tofauti ya UTC | Hutekelezwa mara moja; haijirudii |
| `github_issue` | Shida inapofunguliwa au kufungwa | Inahitaji muunganisho wa GitHub, mmiliki, hazina na `issue_event` |
| `custom` (Teams) | Ujumbe mpya wa kituo unapowasili | Inahitaji muunganisho wa Teams na maelezo ya kituo |

### Kitendo, ingizo na utambulisho

- Kitendo ni `invoke_agent_responses_api` (itifaki ya Responses) au `invoke_agent_invocations_api`. Taja lengwa kwa kutumia mojawapo tu ya `agent_name` au `agent_endpoint_id`. Mawakala wa prompt na wanaopangishwa hufanya kazi; mawakala wa workflow hawafanyi kazi.
- `input` ndilo wakala hupokea. Kwa vichochezi vya matukio, data ya tukio huchukua nafasi yake.
- Kwa chaguomsingi routine huendeshwa kwa kutumia **utambulisho wa wakala**. `authorization.identity: creator` huendesha kwa kutumia utambulisho wako, lakini unaweza kuiweka tu unapounda routine.
- Usambazaji uliofeli hujaribiwa tena (hadi mara 5). Uendeshaji huwekwa kuwa umekamilika endpoint ya wakala inapokubali simu kwa hali ya 2xx, si wakala anapomaliza kazi yake.

### Faili la YAML au mstari wa amri?

| Tumia | Wakati |
|-----|------|
| Faili la YAML (`--file`, au `manage_routines.py create FILE`) | Rahisi kukaguliwa, linaweza kurudiwa, huwekwa kwenye udhibiti wa msimbo |
| Bendera (`azd ai routine create --trigger ...`) | Jaribio la haraka |

**Majina ya sehemu hutofautiana kulingana na zana.** Faili zilizo katika [`routines/`](../../../lesson-10-routines/routines) hutumia majina ya camelCase `azd` hutarajia (`cronExpression`, `timeZone`, `agentName`). `azd` zilikataliwa snake_case katika `--file` katika jaribio letu. REST API na Python SDK hutumia snake_case (`cron_expression`), kwa hiyo `manage_routines.py` hukugeuzia.

## 2. Unda wakala lengwa

Wakala wa mfano una maagizo pekee: hubadilisha dondoo chache kuwa muhtasari wa mkutano wa kila siku wenye vitone vitatu. Weka endpoint, kisha umuunde.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Hakiki routine bila kuituma

`--dry-run` hukagua faili (kiwango cha chini cha cron, eneo la saa, kichochezi kimoja, sehemu moja ya wakala) na kuchapisha sehemu kuu za SDK. Hakuna kinachoundwa.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Endesha mara moja, dakika tano kuanzia sasa

`--run-in-minutes` hubadilisha tarehe ya kishikilia nafasi ya faili kuwa "sasa pamoja na dakika N" kwa UTC.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Mara tu baada ya kuundwa, `runs` tayari huonyesha uendeshaji mmoja, `Running` katika awamu ya `queued`. Iendeshe tena baada ya muda kupita: inakuwa `Finished` / `completed`, ikiwa na `attempt_source` `timer_delivery`, `response_id` na `task_id`. Katika jaribio letu uendeshaji uliisha takriban sekunde moja baada ya muda wake wa kichochezi.

Washa routine unapohitaji kwa kutumia `dispatch`; ingizo hili linatumika kwa uendeshaji huu pekee:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Endesha kwa ratiba, kisha lisitisha

Unda routine ya siku za kazi, iorodheshe, kisha izime na kuiwasha tena. Routine iliyozimwa haiwaki kamwe.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

Faili mbili za `*.disabled.yaml` zinaonyesha routines zilizoundwa kwa kutumia `enabled: false`: muhtasari wa Ijumaa, na moja inayotumia `authorization.identity: creator`. Ziunde zikiwa zimezimwa, zisome kwa kutumia `show`, na uziwashe pale tu unapokusudia.

## 6. Vivyo hivyo kwa `azd`

`azd` husoma faili zilezile. Amri zinahitaji endpoint ya mradi (`-p`, au `azd ai project set`) na kipindi cha `az` kilichoingia. Kwenye mashine ya polepole simu ya kwanza inaweza kushindwa kwa hitilafu ya kuingia hadi tokeni ya Azure CLI ihifadhiwe kwenye akiba; endesha `az account get-access-token` mara moja kisha ujaribu tena.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Bendera ni za majaribio ya haraka, kwa mfano `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Aina ya kichochezi, aina ya kitendo na utambulisho wa usambazaji vinaweza kuwekwa wakati wa kuunda pekee; `update` hubadilisha vingine. Endesha `azd ai routine create --help` ili kuona orodha kamili.

## Usafishaji

Futa **routines kwanza, kisha wakala**. Routine iliyoachwa itaendelea kumwita wakala ambaye hayupo tena, au itaendelea kutumia tokeni ikiwa bado yupo. Majina ambayo hayakuwahi kuundwa huripoti tu "not found".

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` inapaswa kuonyesha kuwa hakuna kilicho chako kabla hujamfuta wakala.

## Jaribu sehemu za nje ya mtandao

Kutoka kwenye mzizi wa hazina: `python -m unittest discover -v -s tests -p test_routines.py`. Haihitaji ufikiaji wa Azure.

## Utatuzi wa matatizo

| Dalili | Sababu na suluhisho |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Muda wa cron ni chini ya dakika 5. Tumia `*/5` au muda mrefu zaidi. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Umeipa amri ya `azd` kuunda snake_case faili. Tumia camelCase, au liunde kwa kutumia `manage_routines.py`. |
| `azd` inashindwa kwa `AzureDeveloperCLICredential: exit status 1` | Upataji wa tokeni ni `az` wa polepole. Endesha `az account get-access-token` mara moja, kisha ujaribu tena. |
| `azd ai routine list` inasema "No routines found" | Ilionekana katika toleo la 1.0.0 wakati huduma ilikuwa na routines. Tumia `python manage_routines.py list`. |
| Routine ya mara moja haiwaki | `at` iko katika wakati uliopita, haina tofauti ya UTC, au routine imezimwa. |
| 404 wakati wa kupata `response_id` | Ilionekana katika jaribio letu; soma rekodi ya uendeshaji kutoka `runs` badala yake. |
| Hitilafu ya ruhusa | Unahitaji jukumu la Mtumiaji wa Foundry au la juu zaidi kwenye mradi. |

## Hatua zinazofuata

- Fuatilia uendeshaji wa routines, gharama na hitilafu katika [Somo la 12: ufuatiliaji wa uzalishaji](../lesson-12-production-monitoring/README.md).
- Linganisha na simu za wakala-kwa-wakala katika [Somo la 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Vyanzo

- [Endesha mawakala kwa kutumia routines (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Zana ya vikumbusho kwa mawakala wanaopangishwa (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->