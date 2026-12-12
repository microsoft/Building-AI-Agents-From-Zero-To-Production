# പാഠം 10: routines ഉപയോഗിച്ച് ഷെഡ്യൂളിലോ ഇവന്റിലോ ഏജന്റുകൾ പ്രവർത്തിപ്പിക്കുക (പ്രിവ്യൂ)

> **പ്രിവ്യൂ.** Routines-ഉം `azd ai routine` എക്സ്റ്റൻഷനും പ്രിവ്യൂവിലാണ്; അവയിൽ മാറ്റങ്ങൾ വന്നേക്കാം. ഈ പാഠം 2026 ഡിസംബർ 10-ന് Microsoft Learn-നും തത്സമയ സേവനത്തിനുമെതിരെ പരിശോധിച്ചു (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

ഇതുവരെ ഓരോ ഏജന്റ് റണ്ണും നിങ്ങൾ തന്നെയാണ് ആരംഭിച്ചത്. ഒരു **routine** ഒരു ട്രിഗർ സജീവമാകുമ്പോൾ നിങ്ങൾക്കുവേണ്ടി ഏജന്റിനെ വിളിക്കാൻ Microsoft Foundry-യോട് നിർദേശിക്കുന്നു: നിശ്ചിത സമയത്ത്, cron ഷെഡ്യൂൾ അനുസരിച്ച്, അല്ലെങ്കിൽ ഒരു ഇവന്റ് വരുമ്പോൾ. ഈ പാഠത്തിൽ നിങ്ങൾ ഒരു ചെറിയ "സ്റ്റാൻഡപ്പ് ഡൈജസ്റ്റ്" ഏജന്റ് നിർമ്മിച്ച്, ഒറ്റത്തവണത്തെ routine-ലൂടെയും cron routine-ലൂടെയും പ്രവർത്തിപ്പിക്കുകയും, റണ്ണുകൾ പരിശോധിക്കുകയും, എല്ലാം ഇല്ലാതാക്കുകയും ചെയ്യും.

## പരിശോധിച്ച കാര്യങ്ങൾ

| ഭാഗം | നില |
|------|--------|
| ഓഫ്‌ലൈൻ പരിശോധനകൾ (`tests/test_routines.py`): YAML സ്കീമ, cron-ന്റെ കുറഞ്ഞ ഇടവേള, ഹെൽപ്പർ ലോജിക്, README കമാൻഡുകൾ, ഐഡന്റിഫയറുകളില്ല | പ്രാദേശികമായി വിജയിച്ചു; ഓരോ pull request-ലും CI ഇവ പ്രവർത്തിപ്പിക്കുന്നു |
| Python SDK ഉപയോഗിച്ച് ഏജന്റും routines-ഉം സൃഷ്ടിച്ചു; ഒറ്റത്തവണത്തെ routine-ഉം ഒരു `*/5` cron routine-ഉം വീതം പ്രവർത്തിച്ച് പൂർത്തിയായി; `enable`, `disable`, `dispatch`, `list`, `delete` | 2026 ഡിസംബർ 10-ന് തത്സമയം പ്രവർത്തിപ്പിച്ചു |
| `azd ai routine create --file`, `show`, `delete` | തത്സമയ റൺ. `list` routines നിലവിലിരിക്കെ "No routines found" എന്ന് നൽകി; SDK ഉപയോഗിക്കുക `list` (കാണുക [പ്രശ്നപരിഹാരം](#troubleshooting)) |
| ഒരു routine റണ്ണിനുള്ള ഏജന്റിന്റെ മറുപടി വായിക്കൽ | **പരിശോധിച്ചിട്ടില്ല.** റൺ രേഖയിൽ ഒരു `response_id`ഉണ്ട്, എന്നാൽ ഞങ്ങളുടെ പരിശോധനയിൽ Responses API-യിൽ നിന്ന് അത് ലഭ്യമാക്കാൻ ശ്രമിച്ചപ്പോൾ 404 ലഭിച്ചു |
| ഇവന്റ് ട്രിഗറുകൾ (`github_issue`Teams `custom`) | **പ്രവർത്തിപ്പിച്ചിട്ടില്ല.** ഇവയ്ക്ക് GitHub അല്ലെങ്കിൽ Teams കണക്ഷൻ ആവശ്യമാണ്; Learn-ൽ നിന്നുള്ള വിവരണം മാത്രമാണ് ഇവിടെ നൽകിയിരിക്കുന്നത് |
| `azd ai routine update`, കൂടാതെ `create` ഇവയോടൊപ്പം `--trigger/--at/--time-zone` ഫ്ലാഗുകൾ | **തത്സമയം പ്രവർത്തിപ്പിച്ചിട്ടില്ല** |

## പഠന ലക്ഷ്യങ്ങൾ

- ഒരു routine എന്താണെന്നും എന്തല്ലെന്നും വിശദീകരിക്കുക.
- ഒരു ട്രിഗർ തിരഞ്ഞെടുക്കുക (ഒറ്റത്തവണത്തേത്, ആവർത്തിക്കുന്നത്, ഇവന്റ്) അതിന്റെ പരിമിതികൾ പാലിക്കുക.
- ഒരു routine YAML ഫയലായി എഴുതുക, അല്ലെങ്കിൽ കമാൻഡ് ലൈനിൽ നിന്നോ Python-ൽ നിന്നോ സൃഷ്ടിക്കുക.
- റൺ ചരിത്രം വായിക്കുക, ഒരു routine താൽക്കാലികമായി നിർത്തുക, **അത് ഇല്ലാതാക്കുക** അങ്ങനെ ടോക്കണുകൾ ചെലവാകുന്നത് നിർത്തുക.

## മുൻവ്യവസ്ഥകൾ

- പാഠങ്ങൾ 1-2 (ഒരു prompt ഏജന്റ്) കൂടാതെ, ഹോസ്റ്റ് ചെയ്ത സാഹചര്യത്തിന്, [പാഠം 4](../lesson-4-agentdeployment/README.md) യും [പാഠം 5](../lesson-5-hosted-agents-production/README.md).
- ഒരു Microsoft Foundry പ്രോജക്റ്റും `gpt-5.1` ഡിപ്ലോയ്‌മെന്റും, ഒരു [പിന്തുണയ്ക്കുന്ന മേഖലയിലും](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West, Switzerland West, Japan West, UAE North അല്ലെങ്കിൽ Norway East ഒഴികെ).
- പ്രോജക്റ്റിൽ **Foundry User** റോൾ (അല്ലെങ്കിൽ അതിനുമുകളിലുള്ളത്) ആവശ്യമാണ്.
- Python 3.12+, Azure CLI (`az login`) കൂടാതെ Azure Developer CLI (`azd`) routines എക്സ്റ്റൻഷനോടൊപ്പം: `azd ext install azure.ai.routines`.

> **ചെലവ്.** നിങ്ങൾ അത് ഇല്ലാതാക്കുന്നതുവരെ ഒരു routine തുടർച്ചയായി പ്രവർത്തിക്കും; ഓരോ തവണയും മോഡൽ പ്രവർത്തിപ്പിക്കും. നിങ്ങൾ സൃഷ്ടിക്കുന്ന എല്ലാ routines-ഉം ഇല്ലാതാക്കുക. ആദ്യം മനസ്സിൽ വയ്ക്കേണ്ടത് [വൃത്തിയാക്കൽ](#clean-up) വിഭാഗമാണ്; അവസാനം ഓർക്കേണ്ടതല്ല.

## 1. ഒരു routine എന്താണ്

ഒരു routine എന്നത് സംഭരിച്ചുവെച്ച ഒരു നിയമമാണ്: **ഒരു ട്രിഗർ** കൂടാതെ **ഒരു പ്രവർത്തനം**. ട്രിഗർ സജീവമാകുമ്പോൾ, നിങ്ങൾ സംഭരിച്ച ഇൻപുട്ട് ഉപയോഗിച്ച് Foundry നിങ്ങളുടെ ഏജന്റിനെ വിളിക്കുന്നു. ഒരു routine ഇതല്ല:

| ഇതല്ല | കാരണം |
|-----------|-----|
| ഒരു [A2A](../lesson-7-multi-agent-a2a/README.md) വിളി | A2A എന്നത് നിങ്ങൾ കാത്തിരിക്കുമ്പോൾ ഒരു ഏജന്റ് മറ്റൊന്നിനെ വിളിക്കുന്നതാണ്. ഒരു routine-ന് വിളിക്കുന്നയാളില്ല: പിന്നീട് പ്ലാറ്റ്‌ഫോമാണ് വിളിക്കുന്നത്. |
| നിങ്ങളുടെ മെഷീനിലെ CI ജോലിയോ cron-ഓ | ലാപ്‌ടോപ്പ് ഓഫ് ആയിരിക്കുമ്പോഴും, ഏജന്റിന്റെ ഐഡന്റിറ്റി ഉപയോഗിച്ച് അത് Foundry-യിൽ പ്രവർത്തിക്കുന്നു. |
| ഹോസ്റ്റ് ചെയ്ത ഏജന്റിന്റെ സ്വന്തം ലൂപ്പ് | വിളിക്കുമ്പോൾ ഹോസ്റ്റ് ചെയ്ത ഏജന്റ് നിങ്ങളുടെ കോഡ് പ്രവർത്തിപ്പിക്കുന്നു. അതിനെ *എപ്പോൾ* വിളിക്കണമെന്ന് routine തീരുമാനിക്കുന്നു. ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകൾക്കു മാത്രമുള്ള റിമൈൻഡർ ടൂൾ ഏജന്റിനെ സ്വയം ഷെഡ്യൂൾ ചെയ്യാൻ അനുവദിക്കുന്നു. |

### ട്രിഗറുകൾ

| ട്രിഗർ `type` | എപ്പോൾ പ്രവർത്തിക്കുന്നു | പരിമിതികൾ |
|----------------|-------|--------|
| `schedule` | 5 ഫീൽഡുകളുള്ള cron എക്സ്പ്രഷനിൽ | റണ്ണുകൾക്കിടയിൽ കുറഞ്ഞത് 5 മിനിറ്റ് വേണം (സേവനം നിരസിക്കുന്നു `*/2 * * * *`); `time_zone` ആവശ്യമാണ് (IANA അല്ലെങ്കിൽ Windows പേര്) |
| `timer` | UTC ഓഫ്‌സെറ്റുള്ള ISO 8601 സമയത്ത് ഒരിക്കൽ | ഒരിക്കൽ മാത്രം; ആവർത്തിക്കില്ല |
| `github_issue` | ഒരു ഇഷ്യൂ തുറക്കുമ്പോഴോ അടയ്ക്കുമ്പോഴോ | GitHub കണക്ഷൻ, ഉടമ, റിപ്പോസിറ്ററി എന്നിവ ആവശ്യമാണ്; കൂടാതെ `issue_event` |
| `custom` (Teams) | ഒരു പുതിയ ചാനൽ സന്ദേശം വരുമ്പോൾ | Teams കണക്ഷനും ചാനൽ വിശദാംശങ്ങളും ആവശ്യമാണ് |

### പ്രവർത്തനം, ഇൻപുട്ട്, ഐഡന്റിറ്റി

- പ്രവർത്തനം `invoke_agent_responses_api` (Responses പ്രോട്ടോക്കോൾ) അല്ലെങ്കിൽ `invoke_agent_invocations_api`. കൃത്യമായി ഇവയിൽ ഒന്ന് ഉപയോഗിച്ച് ലക്ഷ്യം നാമകരണം ചെയ്യുക: `agent_name` അല്ലെങ്കിൽ `agent_endpoint_id`. Prompt-ഉം ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകളും പ്രവർത്തിക്കും; workflow ഏജന്റുകൾ പ്രവർത്തിക്കില്ല.
- `input` ഏജന്റിന് ലഭിക്കുന്നതാണ്. ഇവന്റ് ട്രിഗറുകൾക്ക് ഇവന്റ് പേലോഡ് അതിന് പകരമാകും.
- സ്ഥിരസ്ഥിതിയായി routine പ്രവർത്തിക്കുന്നത് **ഏജന്റിന്റെ ഐഡന്റിറ്റിയിലാണ്**. `authorization.identity: creator` ഇത് നിങ്ങളായി പ്രവർത്തിപ്പിക്കുന്നു; എന്നാൽ routine സൃഷ്ടിക്കുമ്പോൾ മാത്രമേ ഇത് സജ്ജമാക്കാനാകൂ.
- പരാജയപ്പെട്ട dispatch-ുകൾ വീണ്ടും ശ്രമിക്കുന്നു (പരമാവധി 5 ശ്രമങ്ങൾ). ഏജന്റ് ജോലി പൂർത്തിയാക്കുമ്പോഴല്ല, 2xx സ്റ്റാറ്റസോടെ ഏജന്റ് എൻഡ്‌പോയിന്റ് കോൾ സ്വീകരിക്കുമ്പോഴാണ് റൺ പൂർത്തിയായതായി രേഖപ്പെടുത്തുന്നത്.

### YAML ഫയലോ കമാൻഡ് ലൈനോ?

| ഉപയോഗിക്കുക | എപ്പോൾ |
|-----|------|
| ഒരു YAML ഫയൽ (`--file`, അല്ലെങ്കിൽ `manage_routines.py create FILE`) | പരിശോധിക്കാവുന്നതും ആവർത്തിക്കാവുന്നതും; സോഴ്‌സ് കൺട്രോളിൽ സൂക്ഷിക്കാം |
| ഫ്ലാഗുകൾ (`azd ai routine create --trigger ...`) | പെട്ടെന്നുള്ള പരീക്ഷണം |

**ടൂളുകൾക്കനുസരിച്ച് ഫീൽഡ് പേരുകൾ വ്യത്യാസപ്പെടുന്നു.** ഇതിലെ ഫയലുകൾ [`routines/`](../../../lesson-10-routines/routines) camelCase പേരുകളാണ് ഉപയോഗിക്കുന്നത് `azd` പ്രതീക്ഷിക്കുന്നത് (`cronExpression`, `timeZone`, `agentName`). `azd` നിരസിച്ചു snake_case ൽ `--file` ഞങ്ങളുടെ പരിശോധനയിൽ. REST API-യും Python SDK-യും ഉപയോഗിക്കുന്നത് snake_case (`cron_expression`), അതിനാൽ `manage_routines.py` നിങ്ങൾക്കുവേണ്ടി പരിവർത്തനം ചെയ്യുന്നു.

## 2. ലക്ഷ്യ ഏജന്റ് സൃഷ്ടിക്കുക

സാമ്പിൾ ഏജന്റിൽ നിർദ്ദേശങ്ങൾ മാത്രമാണുള്ളത്: കുറച്ച് കുറിപ്പുകളെ മൂന്ന് ബുള്ളറ്റുകളുള്ള സ്റ്റാൻഡപ്പ് ഡൈജസ്റ്റാക്കി മാറ്റുന്നു. എൻഡ്‌പോയിന്റ് സജ്ജമാക്കിയ ശേഷം അത് സൃഷ്ടിക്കുക.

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

## 3. അയയ്ക്കാതെ ഒരു routine പ്രിവ്യൂ ചെയ്യുക

`--dry-run` ഫയൽ സാധുത പരിശോധിക്കുന്നു (cron-ന്റെ കുറഞ്ഞ ഇടവേള, സമയമേഖല, ഒരു ട്രിഗർ, агентിന്റെ ഒരു ഫീൽഡ്) കൂടാതെ SDK ബോഡി പ്രിന്റ് ചെയ്യുന്നു. ഒന്നും സൃഷ്ടിക്കപ്പെടുന്നില്ല.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. ഇനി അഞ്ച് മിനിറ്റിനുശേഷം ഒരിക്കൽ പ്രവർത്തിപ്പിക്കുക

`--run-in-minutes` ഫയലിലെ പ്ലേസ്‌ഹോൾഡർ തീയതിയെ UTC-യിൽ "ഇപ്പോൾ മുതൽ N മിനിറ്റിന് ശേഷം" എന്നതാക്കി മാറ്റുന്നു.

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

സൃഷ്ടിച്ച ഉടൻ, `runs` ഒരു റൺ ഇതിനകം കാണിക്കുന്നു, `Running` ഘട്ടത്തിൽ `queued`. സമയം കഴിഞ്ഞശേഷം വീണ്ടും പ്രവർത്തിപ്പിക്കുക: അപ്പോൾ അത് `Finished` / `completed`ആകും, അതിൽ `attempt_source` `timer_delivery`ഒരു `response_id` ഒന്നും `task_id`ഉണ്ടാകും. ഞങ്ങളുടെ പരിശോധനയിൽ റൺ ട്രിഗർ സമയത്തിന് ഏകദേശം ഒരു സെക്കൻഡിനുശേഷം അവസാനിച്ചു.

ഒരു routine ആവശ്യാനുസരണം പ്രവർത്തിപ്പിക്കുക `dispatch`ഉപയോഗിച്ച്; ഇൻപുട്ട് ഈ റണ്ണിന് മാത്രം ബാധകമാണ്:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. ഷെഡ്യൂളിൽ പ്രവർത്തിപ്പിച്ച്, തുടർന്ന് താൽക്കാലികമായി നിർത്തുക

പ്രവൃത്തിദിവസങ്ങളിലെ routine സൃഷ്ടിച്ച്, അത് പട്ടികപ്പെടുത്തുക; തുടർന്ന് പ്രവർത്തനരഹിതമാക്കുകയും വീണ്ടും പ്രവർത്തനക്ഷമമാക്കുകയും ചെയ്യുക. പ്രവർത്തനരഹിതമായ routine ഒരിക്കലും പ്രവർത്തിക്കില്ല.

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

രണ്ട് `*.disabled.yaml` ഫയലുകൾ ഉപയോഗിച്ച് സൃഷ്ടിച്ച routines കാണിക്കുന്നു `enabled: false`: വെള്ളിയാഴ്ചത്തെ ആഴ്ചാവസാന സംഗ്രഹവും, ഇത് ഉപയോഗിക്കുന്ന മറ്റൊന്നും `authorization.identity: creator`. അവ പ്രവർത്തനരഹിതമായി സൃഷ്ടിച്ച്, വായിക്കുക `show`, നിങ്ങൾ ഉദ്ദേശിക്കുമ്പോൾ മാത്രം പ്രവർത്തനക്ഷമമാക്കുക.

## 6. ഇതേ കാര്യം `azd`

`azd` അതേ ഫയലുകൾ വായിക്കുന്നു. കമാൻഡുകൾക്ക് ഒരു പ്രോജക്റ്റ് എൻഡ്‌പോയിന്റ് ആവശ്യമാണ് (`-p`, അല്ലെങ്കിൽ `azd ai project set`) കൂടാതെ സൈൻ ഇൻ ചെയ്ത `az` സെഷനും. മെഷീൻ വേഗം കുറഞ്ഞതാണെങ്കിൽ, Azure CLI ടോക്കൺ കാഷെ ചെയ്യുന്നതുവരെ ആദ്യ കോൾ സൈൻ-ഇൻ പിശകോടെ പരാജയപ്പെടാം; ഒരിക്കൽ പ്രവർത്തിപ്പിച്ച ശേഷം `az account get-access-token` വീണ്ടും ശ്രമിക്കുക.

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

ഉദാഹരണത്തിന്, പെട്ടെന്നുള്ള പരീക്ഷണങ്ങൾക്കുള്ളതാണ് ഫ്ലാഗുകൾ `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. ട്രിഗർ തരം, പ്രവർത്തന തരം, dispatch ഐഡന്റിറ്റി എന്നിവ സൃഷ്ടിക്കുമ്പോൾ മാത്രമേ സജ്ജമാക്കാനാകൂ; `update` മറ്റുള്ളവ മാറ്റുന്നു. പൂർണ്ണ പട്ടികയ്ക്കായി പ്രവർത്തിപ്പിക്കുക `azd ai routine create --help` .

## വൃത്തിയാക്കൽ

ആദ്യം **routines ഇല്ലാതാക്കുക, തുടർന്ന് ഏജന്റിനെ**. ശേഷിപ്പിച്ച routine നിലവിലില്ലാത്ത ഏജന്റിനെ വിളിച്ചുകൊണ്ടിരിക്കും; ഏജന്റ് നിലവിലുണ്ടെങ്കിൽ ടോക്കണുകൾ ചെലവാക്കിക്കൊണ്ടുമിരിക്കും. സൃഷ്ടിക്കപ്പെടാതിരുന്ന പേരുകൾക്ക് "not found" എന്ന് മാത്രമേ കാണിക്കൂ.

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

`list` ഏജന്റിനെ ഇല്ലാതാക്കുന്നതിനു മുമ്പ് നിങ്ങളുടേതൊന്നും കാണിക്കുന്നില്ലെന്ന് ഉറപ്പാക്കണം.

## ഓഫ്‌ലൈൻ ഭാഗങ്ങൾ പരിശോധിക്കുക

റിപ്പോസിറ്ററിയുടെ റൂട്ടിൽ നിന്ന്: `python -m unittest discover -v -s tests -p test_routines.py`. Azure ആക്‌സസ് ആവശ്യമില്ല.

## പ്രശ്നപരിഹാരം

| ലക്ഷണം | കാരണം, പരിഹാരം |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron ഇടവേള 5 മിനിറ്റിൽ താഴെയാണ്. ഇതോ `*/5` അതിലധികമോ ഉപയോഗിക്കുക. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | നിങ്ങൾ `azd` create കമാൻഡിന് ഒരു snake_case ഫയൽ നൽകി. camelCase ഉപയോഗിക്കുക, അല്ലെങ്കിൽ ഇത് ഉപയോഗിച്ച് സൃഷ്ടിക്കുക `manage_routines.py`. |
| `azd` പരാജയപ്പെടുന്നു `AzureDeveloperCLICredential: exit status 1` | മന്ദഗതിയിലുള്ള `az` ടോക്കൺ ലഭ്യമാക്കൽ. ഒരിക്കൽ പ്രവർത്തിപ്പിച്ച് `az account get-access-token` ശേഷം വീണ്ടും ശ്രമിക്കുക. |
| `azd ai routine list` "No routines found" എന്ന് പറയുന്നു | സേവനത്തിൽ routines ഉണ്ടായിരുന്നിട്ടും 1.0.0-ൽ ഇത് കണ്ടു. ഉപയോഗിക്കുക `python manage_routines.py list`. |
| ഒറ്റത്തവണത്തെ routine ഒരിക്കലും പ്രവർത്തിക്കുന്നില്ല | `at` കഴിഞ്ഞ സമയത്താണ്, UTC ഓഫ്‌സെറ്റ് ഇല്ല, അല്ലെങ്കിൽ routine പ്രവർത്തനരഹിതമാണ്. |
| ഒരു റണ്ണിന്റെ `response_id` | ലഭ്യമാക്കുമ്പോൾ 404. ഞങ്ങളുടെ പരിശോധനയിൽ കണ്ടത്; റൺ രേഖ ഇവിടെനിന്ന് വായിക്കുക `runs` പകരം. |
| അനുമതി പിശക് | പ്രോജക്റ്റിൽ Foundry User അല്ലെങ്കിൽ അതിനുമുകളിലുള്ള റോൾ നിങ്ങൾക്കുണ്ടായിരിക്കണം. |

## അടുത്ത ഘട്ടങ്ങൾ

- routine റണ്ണുകൾ, ചെലവ്, പരാജയങ്ങൾ എന്നിവ നിരീക്ഷിക്കുക [പാഠം 12: പ്രൊഡക്ഷൻ നിരീക്ഷണം](../lesson-12-production-monitoring/README.md).
- ഏജന്റ്-ടു-ഏജന്റ് കോളുകളുമായി താരതമ്യം ചെയ്യുക [പാഠം 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## ഉറവിടങ്ങൾ

- [routines ഉപയോഗിച്ച് ഏജന്റുകൾ പ്രവർത്തിപ്പിക്കുക (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകൾക്കുള്ള റിമൈൻഡർ ടൂൾ (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**അറിയിപ്പ്**:
ഈ രേഖ AI പരിഭാഷാ സേവനം [Co-op Translator](https://github.com/Azure/co-op-translator) ഉപയോഗിച്ച് പരിഭാഷപ്പെടുത്തിയതാണ്. ഞങ്ങൾ കൃത്യതയ്ക്കായി ശ്രമിക്കുന്നുവെങ്കിലും, ഓട്ടോമേറ്റഡ് പരിഭാഷകളിൽ പിഴവുകൾ അല്ലെങ്കിൽ തെറ്റായ വിവരങ്ങൾ ഉണ്ടാകാൻ സാധ്യതയുണ്ട്. അതിന്റെ സ്വാഭാവിക ഭാഷയിലുള്ള അസൽ രേഖയാണ് പ്രാമാണികമായ ഉറവിടമായി പരിഗണിക്കേണ്ടത്. നിർണായകമായ വിവരങ്ങൾക്ക്, പ്രൊഫഷണൽ മനുഷ്യ പരിഭാഷ ശുപാർശ ചെയ്യുന്നു. ഈ പരിഭാഷ ഉപയോഗിച്ച് ഉണ്ടാകുന്ന തെറ്റിദ്ധാരണകൾ അല്ലെങ്കിൽ തെറ്റായ വ്യാഖ്യാനങ്ങൾക്കായി ഞങ്ങൾ ഉത്തരവാദികളല്ല.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->