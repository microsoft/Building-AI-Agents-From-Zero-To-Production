# Somo la 10: Endesha mawakala kwa ratiba au tukio kwa kutumia taratibu (hakikisho la awali)

> **Hakikisho la awali.** Taratibu na kiendelezi cha `azd ai routine` zipo katika hakikisho la awali na zinaweza kubadilika. Somo hili lilikaguliwa kwa kutumia Microsoft Learn na huduma inayotumika tarehe 10 Desemba 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Kufikia sasa, umeanzisha mwenyewe kila uendeshaji wa wakala. A **utaratibu** huiambia Microsoft Foundry kumwita wakala kwa niaba yako kichochezi kinapowashwa: kwa wakati maalum, kwa ratiba ya cron, au tukio linapowasili. Katika somo hili utaunda wakala mdogo wa "muhtasari wa mkutano wa kila siku", utauendesha kupitia utaratibu wa mara moja na utaratibu wa cron, utakagua uendeshaji, na kufuta kila kitu.

## Yaliyothibitishwa

| Sehemu | Hali |
|------|--------|
| Majaribio ya nje ya mtandao (`tests/test_routines.py`): taratibu za YAML, kiwango cha chini cha cron, mantiki ya visaidizi, amri za README, hakuna vitambulishi | Yamefaulu ndani ya mashine; CI huyatekeleza kwenye kila ombi la kuvuta |
| Kuunda wakala na taratibu kwa kutumia Python SDK; utaratibu wa mara moja na utaratibu wa `*/5` cron kila moja iliwashwa na kukamilika; `enable`, `disable`, `dispatch`, `list`, `delete` | Uendeshaji wa moja kwa moja tarehe 10 Desemba 2026 |
| `azd ai routine create --file`, `show`, `delete` | Uendeshaji wa moja kwa moja. `list` ilirudisha "Hakuna taratibu zilizopatikana" huku taratibu zikiwepo; tumia SDK `list` (tazama [Utatuzi wa matatizo](#troubleshooting)) |
| Kusoma jibu la wakala kwa ajili ya uendeshaji wa utaratibu | **Haijathibitishwa.** Rekodi ya uendeshaji hutoa `response_id`, lakini kulipata kutoka Responses API kulirudisha 404 katika jaribio letu |
| Vichochezi vya tukio (`github_issue`, Teams `custom`) | **Haijaendeshwa.** Vinahitaji muunganisho wa GitHub au Teams; vimeelezwa kwa kutumia Learn pekee |
| `azd ai routine update`, na `create` pamoja na `--trigger/--at/--time-zone` bendera | **Haijaendeshwa moja kwa moja** |

## Malengo ya kujifunza

- Eleza utaratibu ni nini, na si nini.
- Chagua kichochezi (cha mara moja, kinachojirudia, au cha tukio) na uzingatie mipaka yake.
- Andika utaratibu kama faili ya YAML au uunde kupitia mstari wa amri au Python.
- Soma historia ya uendeshaji, sitisha utaratibu, na **uufute** ili uache kutumia tokeni.

## Masharti ya awali

- Masomo ya 1-2 (wakala wa kidokezo) na, kwa hali inayopangishwa, [Somo la 4](../lesson-4-agentdeployment/README.md) na [Somo la 5](../lesson-5-hosted-agents-production/README.md).
- Mradi wa Microsoft Foundry wenye `gpt-5.1` uchapishaji, katika [eneo linalotumika](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (si UK West, Switzerland West, Japan West, UAE North au Norway East).
- Jukumu la **Mtumiaji wa Foundry** au la juu zaidi (au la juu zaidi) kwenye mradi.
- Python 3.12+, Azure CLI (`az login`) na Azure Developer CLI (`azd`) pamoja na kiendelezi cha taratibu: `azd ext install azure.ai.routines`.

> **Gharama.** Utaratibu huendelea kuwashwa, na kila kuwashwa huendesha modeli, hadi uufute. Futa kila utaratibu unaounda. Sehemu ya [Kusafisha](#clean-up) iwe jambo la kwanza kukumbuka, si la mwisho.

## 1. Utaratibu ni nini

Utaratibu ni kanuni iliyohifadhiwa: **kichochezi kimoja** pamoja na **kitendo kimoja**. Kichochezi kinapowashwa, Foundry humwita wakala wako kwa kutumia ingizo ulilohifadhi. Utaratibu si:

| Si | Sababu |
|-----------|-----|
| mwito wa [A2A](../lesson-7-multi-agent-a2a/README.md) wa | A2A ni wakala mmoja kumwita mwingine huku ukisubiri. Utaratibu hauna mpigaji: jukwaa ndilo mpigaji, baadaye. |
| kazi ya CI au cron kwenye mashine yako | Huendeshwa katika Foundry, kwa utambulisho wa wakala, hata kompyuta yako ya mkononi ikiwa imezimwa. |
| mzunguko wake wa ndani wa wakala anayepangishwa | Wakala anayepangishwa huendesha msimbo wako anapoitwa. Utaratibu huamua *lini* utamwita. Zana ya ukumbusho inayopatikana kwa wakala wanaopangishwa pekee huwezesha wakala kujipangia ratiba badala yake. |

### Vichochezi

| Kichochezi `type` | Huwashwa | Vikomo |
|----------------|-------|--------|
| `schedule` | Kwa usemi wa cron wenye sehemu 5 | Angalau dakika 5 kati ya uendeshaji (huduma hukataa `*/2 * * * *`); `time_zone` inahitajika (jina la IANA au Windows) |
| `timer` | Mara moja, kwa wakati wa ISO 8601 wenye tofauti ya UTC | Hutokea mara moja; hairudii |
| `github_issue` | Tatizo linapofunguliwa au kufungwa | Huhitaji muunganisho wa GitHub, mmiliki, hazina na `issue_event` |
| `custom` (Teams) | Ujumbe mpya wa kituo unapowasili | Huhitaji muunganisho wa Teams na maelezo ya kituo |

### Kitendo, ingizo na utambulisho

- Kitendo ni `invoke_agent_responses_api` (itifaki ya Responses) au `invoke_agent_invocations_api`. Taja lengo kwa kutumia mojawapo tu ya `agent_name` au `agent_endpoint_id`. Mawakala wa kidokezo na wanaopangishwa hufanya kazi; mawakala wa mtiririko wa kazi hawafanyi kazi.
- `input` ndilo wakala hupokea. Kwa vichochezi vya tukio, mzigo wa data wa tukio huchukua nafasi yake.
- Kwa chaguomsingi, utaratibu huendeshwa kwa kutumia **utambulisho wa wakala**. `authorization.identity: creator` huendesha kwa kutumia utambulisho wako, lakini unaweza kuweka hivyo tu unapounda utaratibu.
- Uwasilishaji ulioshindwa hujaribiwa tena (hadi mara 5). Uendeshaji huwekewa alama ya kukamilika wakati sehemu ya mwisho ya wakala inapokubali mwito kwa hali ya 2xx, si wakati wakala anapomaliza kazi yake.

### Faili ya YAML au mstari wa amri?

| Tumia | Wakati |
|-----|------|
| Faili ya YAML (`--file`, au `manage_routines.py create FILE`) | Inaweza kukaguliwa, inaweza kurudiwa, na huwekwa katika udhibiti wa msimbo |
| Bendera (`azd ai routine create --trigger ...`) | Jaribio la haraka |

**Majina ya sehemu hutofautiana kulingana na zana.** Faili zilizo katika [`routines/`](../../../lesson-10-routines/routines) hutumia majina ya camelCase `azd` hutarajia (`cronExpression`, `timeZone`, `agentName`). `azd` ilikataliwa snake_case katika `--file` katika jaribio letu. REST API na Python SDK hutumia snake_case (`cron_expression`), kwa hiyo `manage_routines.py` hukugeuzia.

## 2. Unda wakala lengwa

Wakala wa mfano una maagizo pekee: hubadilisha dondoo chache kuwa muhtasari wa mkutano wa kila siku wenye vidokezo vitatu. Weka sehemu ya mwisho, kisha uunde wakala.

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

## 3. Hakiki utaratibu bila kuutuma

`--dry-run` huthibitisha faili (kiwango cha chini cha cron, saa za eneo, kichochezi kimoja, sehemu moja ya wakala) na huchapisha mwili wa SDK. Hakuna kinachoundwa.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Endesha mara moja, dakika tano kutoka sasa

`--run-in-minutes` hubadilisha tarehe ya kishikilia nafasi kwenye faili na "sasa pamoja na N dakika" katika UTC.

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

Mara tu baada ya kuunda, `runs` tayari huonyesha uendeshaji mmoja, `Running` katika awamu ya `queued`. Iendeshe tena baada ya muda kupita: inakuwa `Finished` / `completed`, ikiwa na `attempt_source` `timer_delivery`, `response_id` na `task_id`. Katika jaribio letu, uendeshaji uliisha takriban sekunde moja baada ya muda wake wa kichochezi.

Washa utaratibu unapohitaji kwa kutumia `dispatch`; ingizo linatumika kwa uendeshaji huu pekee:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Endesha kwa ratiba, kisha usitishe

Unda utaratibu wa siku za kazi, uorodheshe, kisha uzime na uwashe tena. Utaratibu uliozimwa hauwashwi kamwe.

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

Faili hizo mbili za `*.disabled.yaml` zinaonyesha taratibu zilizoundwa kwa kutumia `enabled: false`: muhtasari wa mwisho wa wiki wa Ijumaa, na mmoja unaotumia `authorization.identity: creator`. Ziunde zikiwa zimezimwa, zisome kwa kutumia `show`, na uwashe tu unapokusudia.

## 6. Jambo lilelile kwa kutumia `azd`

`azd` husoma faili hizohizo. Amri zinahitaji sehemu ya mwisho ya mradi (`-p`, au `azd ai project set`) na kipindi kilichoingia kwa akaunti `az` . Kwenye mashine ya polepole, mwito wa kwanza unaweza kushindwa kwa hitilafu ya kuingia hadi tokeni ya Azure CLI ihifadhiwe kwenye akiba; endesha `az account get-access-token` mara moja kisha ujaribu tena.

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

Bendera ni za majaribio ya haraka, kwa mfano `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Aina ya kichochezi, aina ya kitendo na utambulisho wa uwasilishaji vinaweza kuwekwa wakati wa kuunda pekee; `update` hubadilisha mengine. Endesha `azd ai routine create --help` ili kuona orodha kamili.

## Kusafisha

Futa **taratibu kwanza, kisha wakala**. Utaratibu unaoachwa unaendelea kumwita wakala ambaye hayupo tena, au unaendelea kutumia tokeni ikiwa wakala huyo bado yupo. Majina ambayo hayakuundwa huonyesha tu "hayakupatikana".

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

`list` inapaswa kuonyesha kuwa hakuna chako kabla hujafuta wakala.

## Jaribu sehemu za nje ya mtandao

Kutoka kwenye mzizi wa hazina: `python -m unittest discover -v -s tests -p test_routines.py`. Haihitaji ufikiaji wa Azure.

## Utatuzi wa matatizo

| Dalili | Sababu na suluhisho |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Muda wa cron chini ya dakika 5. Tumia `*/5` au muda mrefu zaidi. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Uliipa amri ya `azd` kuunda snake_case faili. Tumia camelCase, au uunde kwa kutumia `manage_routines.py`. |
| `azd` inashindwa kwa `AzureDeveloperCLICredential: exit status 1` | tokeni ya `az` kupata. Endesha `az account get-access-token` mara moja, kisha ujaribu tena. |
| `azd ai routine list` inasema "Hakuna taratibu zilizopatikana" | Ilionekana katika 1.0.0 wakati huduma ilikuwa na taratibu. Tumia `python manage_routines.py list`. |
| Utaratibu wa mara moja hauwashi kamwe | `at` iko katika wakati uliopita, haina tofauti ya UTC, au utaratibu umezimwa. |
| 404 wakati wa kupata `response_id` | ya uendeshaji. Ilionekana katika jaribio letu; soma rekodi ya uendeshaji kutoka `runs` badala yake. |
| Hitilafu ya ruhusa | Unahitaji jukumu la Mtumiaji wa Foundry au la juu zaidi kwenye mradi. |

## Hatua zinazofuata

- Fuatilia uendeshaji wa taratibu, gharama na hitilafu katika [Somo la 12: ufuatiliaji wa uzalishaji](../lesson-12-production-monitoring/README.md).
- Linganisha na miito ya wakala-kwa-wakala katika [Somo la 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Vyanzo

- [Endesha mawakala kwa kutumia taratibu (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Zana ya ukumbusho kwa mawakala wanaopangishwa (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->