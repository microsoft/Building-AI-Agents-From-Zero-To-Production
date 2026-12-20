# പാഠം 10: റൂട്ടീനുകൾ ഉപയോഗിച്ച് ഷെഡ്യൂളിലോ ഒരു ഇവന്റിലോ ഏജന്റുകളെ പ്രവർത്തിപ്പിക്കുക (പ്രിവ്യൂ)

> **പ്രിവ്യൂ.** റൂട്ടീനുകളും `azd ai routine` എക്സ്റ്റൻഷനും പ്രിവ്യൂ ഘട്ടത്തിലാണ്; ഇവ മാറിയേക്കാം. Microsoft Learn-ഉം തത്സമയ സേവനവും പരിശോധിച്ച് ഈ പാഠം സ്ഥിരീകരിച്ചത് 2026 ഡിസംബർ 10-നാണ് (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

ഇതുവരെ ഓരോ ഏജന്റ് പ്രവർത്തനവും നിങ്ങൾ തന്നെയാണ് ആരംഭിച്ചത്. ഒരു **റൂട്ടീൻ** ഒരു ട്രിഗർ പ്രവർത്തിക്കുമ്പോൾ നിങ്ങൾക്കുവേണ്ടി ഏജന്റിനെ വിളിക്കാൻ Microsoft Foundry-യോട് നിർദേശിക്കുന്നു: നിശ്ചിത സമയത്ത്, cron ഷെഡ്യൂൾ പ്രകാരം, അല്ലെങ്കിൽ ഒരു ഇവന്റ് വരുമ്പോൾ. ഈ പാഠത്തിൽ നിങ്ങൾ ഒരു ചെറിയ "സ്റ്റാൻഡ്‌അപ്പ് ഡൈജസ്റ്റ്" ഏജന്റ് നിർമ്മിച്ച്, ഒറ്റത്തവണ റൂട്ടീനിലും cron റൂട്ടീനിലും പ്രവർത്തിപ്പിച്ച്, പ്രവർത്തനങ്ങൾ പരിശോധിച്ച് എല്ലാം ഇല്ലാതാക്കും.

## പരിശോധിച്ച് സ്ഥിരീകരിച്ചത്

| ഭാഗം | നില |
|------|--------|
| ഓഫ്‌ലൈൻ പരിശോധനകൾ (`tests/test_routines.py`): YAML സ്കീമ, കുറഞ്ഞ cron ഇടവേള, സഹായക ലോജിക്, README കമാൻഡുകൾ, ഐഡന്റിഫയറുകളൊന്നുമില്ല | പ്രാദേശികമായി വിജയിച്ചു; ഓരോ pull request-ലും CI ഇവ പ്രവർത്തിപ്പിക്കുന്നു |
| Python SDK ഉപയോഗിച്ച് ഏജന്റും റൂട്ടീനുകളും സൃഷ്ടിച്ചു; ഒറ്റത്തവണ റൂട്ടീനും ഒരു `*/5` cron റൂട്ടീനും പ്രവർത്തിച്ച് പൂർത്തിയായി; `enable`, `disable`, `dispatch`, `list`, `delete` | 2026 ഡിസംബർ 10-ന് തത്സമയം പ്രവർത്തിപ്പിച്ചു |
| `azd ai routine create --file`, `show`, `delete` | തത്സമയ പ്രവർത്തനം. `list` റൂട്ടീനുകൾ നിലവിലുണ്ടായിരിക്കെ "No routines found" എന്ന് ലഭിച്ചു; SDK ഉപയോഗിക്കുക `list` (കാണുക [ട്രബിൾഷൂട്ടിംഗ്](#troubleshooting)) |
| റൂട്ടീൻ പ്രവർത്തനത്തിനുള്ള ഏജന്റിന്റെ മറുപടി വായിക്കുന്നു | **പരിശോധിച്ചിട്ടില്ല.** പ്രവർത്തന രേഖയിൽ `response_id`ഉണ്ട്, എന്നാൽ ഞങ്ങളുടെ പരിശോധനയിൽ Responses API-യിൽ നിന്ന് അത് എടുക്കുമ്പോൾ 404 ലഭിച്ചു |
| ഇവന്റ് ട്രിഗറുകൾ (`github_issue`Teams `custom`) | **പ്രവർത്തിപ്പിച്ചിട്ടില്ല.** ഇവയ്ക്ക് GitHub അല്ലെങ്കിൽ Teams കണക്ഷൻ വേണം; Learn-ൽ നിന്നുള്ള വിവരങ്ങൾ മാത്രമാണ് ഇവിടെ നൽകുന്നത് |
| `azd ai routine update`, കൂടാതെ `create` ഉപയോഗിച്ച് `--trigger/--at/--time-zone` ഫ്ലാഗുകൾ | **തത്സമയം പ്രവർത്തിപ്പിച്ചിട്ടില്ല** |

## പഠനലക്ഷ്യങ്ങൾ

- റൂട്ടീൻ എന്താണെന്നും എന്തല്ലെന്നും വിശദീകരിക്കുക.
- ഒരു ട്രിഗർ തിരഞ്ഞെടുക്കുക (ഒറ്റത്തവണ, ആവർത്തിക്കുന്ന, ഇവന്റ്) എന്നിവ തിരഞ്ഞെടുത്ത് അതിന്റെ പരിധികൾ പാലിക്കുക.
- ഒരു റൂട്ടീൻ YAML ഫയലായി എഴുതുക, അല്ലെങ്കിൽ കമാൻഡ് ലൈനിൽ നിന്നോ Python-ൽ നിന്നോ സൃഷ്ടിക്കുക.
- പ്രവർത്തന ചരിത്രം വായിക്കുക, റൂട്ടീൻ താൽക്കാലികമായി നിർത്തുക, അത് **ഇല്ലാതാക്കുക** അങ്ങനെ അത് ടോക്കണുകൾ ചെലവഴിക്കുന്നത് നിർത്തുക.

## മുൻവ്യവസ്ഥകൾ

- പാഠങ്ങൾ 1-2 (ഒരു prompt ഏജന്റ്) ഹോസ്റ്റ് ചെയ്ത സാഹചര്യത്തിന്, [പാഠം 4](../lesson-4-agentdeployment/README.md) കൂടാതെ [പാഠം 5](../lesson-5-hosted-agents-production/README.md).
- ഒരു Microsoft Foundry പ്രോജക്റ്റ്, കൂടാതെ ഒരു `gpt-5.1` ഡിപ്ലോയ്‌മെന്റ്, ഒരു [പിന്തുണയ്ക്കുന്ന മേഖലയിൽ](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West, Switzerland West, Japan West, UAE North, Norway East എന്നിവയൊഴികെ).
- പ്രോജക്റ്റിൽ **Foundry User** റോൾ (അല്ലെങ്കിൽ അതിനുമുകളിലുള്ളത്) .
- Python 3.12+, Azure CLI (`az login`) കൂടാതെ Azure Developer CLI (`azd`) റൂട്ടീൻസ് എക്സ്റ്റൻഷനോടൊപ്പം: `azd ext install azure.ai.routines`.

> **ചെലവ്.** നിങ്ങൾ ഇല്ലാതാക്കുന്നതുവരെ ഒരു റൂട്ടീൻ തുടർച്ചയായി പ്രവർത്തിക്കുകയും ഓരോ തവണയും മോഡൽ പ്രവർത്തിപ്പിക്കുകയും ചെയ്യും. നിങ്ങൾ സൃഷ്ടിക്കുന്ന എല്ലാ റൂട്ടീനുകളും ഇല്ലാതാക്കുക. നിങ്ങളുടെ മനസ്സിൽ ആദ്യം വരേണ്ടത് [വൃത്തിയാക്കൽ](#clean-up) വിഭാഗമാണ്; അവസാനം വരേണ്ടതല്ല.

## 1. റൂട്ടീൻ എന്താണ്

റൂട്ടീൻ എന്നത് സൂക്ഷിച്ചുവെച്ച ഒരു നിയമമാണ്: **ഒരു ട്രിഗർ** കൂടാതെ **ഒരു പ്രവർത്തനം**. ട്രിഗർ പ്രവർത്തിക്കുമ്പോൾ, നിങ്ങൾ നൽകിയ ഇൻപുട്ടുമായി Foundry നിങ്ങളുടെ ഏജന്റിനെ വിളിക്കുന്നു. റൂട്ടീൻ എന്നത് ഇവയല്ല:

| ഇതല്ല | കാരണം |
|-----------|-----|
| ഒരു [A2A](../lesson-7-multi-agent-a2a/README.md) വിളി | നിങ്ങൾ കാത്തിരിക്കുമ്പോൾ ഒരു ഏജന്റ് മറ്റൊന്നിനെ വിളിക്കുന്നതാണ് A2A. റൂട്ടീനിൽ വിളിക്കുന്നയാളില്ല: പിന്നീട് പ്ലാറ്റ്‌ഫോമാണ് വിളിക്കുന്നത്. |
| നിങ്ങളുടെ മെഷീനിലെ CI ജോലിയോ cron-ഓ | നിങ്ങളുടെ ലാപ്‌ടോപ്പ് ഓഫ് ആയിരിക്കുമ്പോഴും ഏജന്റിന്റെ ഐഡന്റിറ്റി ഉപയോഗിച്ച് ഇത് Foundry-യിൽ പ്രവർത്തിക്കുന്നു. |
| ഹോസ്റ്റ് ചെയ്ത ഏജന്റിന്റെ സ്വന്തം ലൂപ്പ് | ഹോസ്റ്റ് ചെയ്ത ഏജന്റ് വിളിക്കുമ്പോൾ നിങ്ങളുടെ കോഡ് പ്രവർത്തിപ്പിക്കുന്നു. അതിനെ വിളിക്കേണ്ടത് *എപ്പോൾ* എന്ന് തീരുമാനിക്കുന്നത് റൂട്ടീനാണ്. ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകൾക്കു മാത്രമുള്ള reminder tool-ആണ് പകരം ഏജന്റിനെ സ്വയം ഷെഡ്യൂൾ ചെയ്യാൻ അനുവദിക്കുന്നത്. |

### ട്രിഗറുകൾ

| ട്രിഗർ `type` | പ്രവർത്തിക്കുന്നത് | പരിധികൾ |
|----------------|-------|--------|
| `schedule` | 5 ഫീൽഡുകളുള്ള cron എക്സ്പ്രഷനിൽ | പ്രവർത്തനങ്ങൾക്കിടയിൽ കുറഞ്ഞത് 5 മിനിറ്റ് (സേവനം നിരസിക്കുന്നു `*/2 * * * *`); `time_zone` ആവശ്യമാണ് (IANA അല്ലെങ്കിൽ Windows നാമം) |
| `timer` | UTC ഓഫ്സെറ്റുള്ള ISO 8601 സമയത്ത് ഒരിക്കൽ | ഒറ്റത്തവണ മാത്രം; ആവർത്തിക്കില്ല |
| `github_issue` | ഒരു issue തുറക്കുമ്പോഴോ അടയ്ക്കുമ്പോഴോ | GitHub കണക്ഷൻ, ഉടമ, റിപ്പോസിറ്ററി എന്നിവ ആവശ്യമാണ്; കൂടാതെ `issue_event` |
| `custom` (Teams) | പുതിയ ചാനൽ സന്ദേശം വന്നാൽ | Teams കണക്ഷനും ചാനൽ വിശദാംശങ്ങളും ആവശ്യമാണ് |

### പ്രവർത്തനം, ഇൻപുട്ട്, ഐഡന്റിറ്റി

- പ്രവർത്തനം `invoke_agent_responses_api` (Responses പ്രോട്ടോക്കോൾ) അല്ലെങ്കിൽ `invoke_agent_invocations_api`എന്നാണ്. താഴെപ്പറയുന്നവയിൽ കൃത്യമായി ഒന്ന് ഉപയോഗിച്ച് ലക്ഷ്യം നിശ്ചയിക്കുക: `agent_name` അല്ലെങ്കിൽ `agent_endpoint_id`. Prompt, ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകൾ എന്നിവ പ്രവർത്തിക്കും; workflow ഏജന്റുകൾ പ്രവർത്തിക്കില്ല.
- `input` ഏജന്റിന് ലഭിക്കുന്നതാണ്. ഇവന്റ് ട്രിഗറുകൾക്ക് ഇവന്റ് പേലോഡ് ഇതിന് പകരമാകും.
- സ്ഥിരസ്ഥിതിയായി റൂട്ടീൻ പ്രവർത്തിക്കുന്നത് **ഏജന്റിന്റെ ഐഡന്റിറ്റി**. `authorization.identity: creator` ഇത് നിങ്ങളെന്ന നിലയിൽ പ്രവർത്തിപ്പിക്കും; എന്നാൽ റൂട്ടീൻ സൃഷ്ടിക്കുമ്പോൾ മാത്രമേ ഇത് സജ്ജമാക്കാനാകൂ.
- പരാജയപ്പെട്ട dispatch-കൾ വീണ്ടും ശ്രമിക്കും (പരമാവധി 5 ശ്രമങ്ങൾ). ഏജന്റ് ജോലി പൂർത്തിയാക്കുമ്പോഴല്ല, 2xx നിലയോടെ ഏജന്റ് എൻഡ്‌പോയിന്റ് കോൾ സ്വീകരിക്കുമ്പോഴാണ് പ്രവർത്തനം പൂർത്തിയായതായി രേഖപ്പെടുത്തുന്നത്.

### YAML ഫയലോ കമാൻഡ് ലൈനോ?

| ഉപയോഗിക്കുക | എപ്പോൾ |
|-----|------|
| ഒരു YAML ഫയൽ (`--file`, അല്ലെങ്കിൽ `manage_routines.py create FILE`) | പരിശോധിക്കാവുന്നത്, ആവർത്തിച്ച് ഉപയോഗിക്കാവുന്നത്, സോഴ്‌സ് കൺട്രോളിൽ സൂക്ഷിക്കാവുന്നത് |
| ഫ്ലാഗുകൾ (`azd ai routine create --trigger ...`) | ഒരു പെട്ടെന്നുള്ള പരീക്ഷണം |

**ഫീൽഡുകളുടെ പേരുകൾ ടൂളുകൾക്കനുസരിച്ച് വ്യത്യാസപ്പെടും.** ഫയലുകൾ [`routines/`](../../../lesson-10-routines/routines) camelCase പേരുകളാണ് ഉപയോഗിക്കുന്നത് `azd` ആവശ്യപ്പെടുന്നത് (`cronExpression`, `timeZone`, `agentName`). `azd` നിരസിച്ചു snake_case ഇതിൽ `--file` ഞങ്ങളുടെ പരിശോധനയിൽ. REST API-യും Python SDK-യും snake_case (`cron_expression`)ഉപയോഗിക്കുന്നതിനാൽ `manage_routines.py` നിങ്ങൾക്കുവേണ്ടി പരിവർത്തനം ചെയ്യുന്നു.

## 2. ലക്ഷ്യ ഏജന്റിനെ സൃഷ്ടിക്കുക

സാമ്പിൾ ഏജന്റിൽ നിർദേശങ്ങൾ മാത്രമേയുള്ളൂ: കുറച്ച് കുറിപ്പുകളെ മൂന്ന് ബുള്ളറ്റുകളുള്ള സ്റ്റാൻഡ്‌അപ്പ് ഡൈജസ്റ്റാക്കി മാറ്റുന്നു. എൻഡ്‌പോയിന്റ് സജ്ജമാക്കിയ ശേഷം അത് സൃഷ്ടിക്കുക.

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

## 3. അയയ്ക്കാതെ റൂട്ടീൻ പ്രിവ്യൂ ചെയ്യുക

`--dry-run` ഫയൽ സാധുത പരിശോധിക്കുന്നു (കുറഞ്ഞ cron ഇടവേള, സമയമേഖല, ഒരു ട്രിഗർ, ഒരു ഏജന്റ് ഫീൽഡ്) കൂടാതെ SDK ബോഡി പ്രിന്റ് ചെയ്യുന്നു. ഒന്നും സൃഷ്ടിക്കപ്പെടുന്നില്ല.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. ഇപ്പോൾ മുതൽ അഞ്ച് മിനിറ്റിനുശേഷം ഒരിക്കൽ പ്രവർത്തിപ്പിക്കുക

`--run-in-minutes` ഫയലിലെ പ്ലേസ്‌ഹോൾഡർ തീയതിക്ക് പകരം UTC-യിൽ "ഇപ്പോൾ മുതൽ N മിനിറ്റിനുശേഷം" എന്ന സമയം നൽകുന്നു.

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

സൃഷ്ടിച്ചതിന് തൊട്ടുപിന്നാലെ, `runs` ഒരു പ്രവർത്തനം ഇതിനകം കാണിക്കുന്നു, `Running` ഘട്ടത്തിൽ `queued`. സമയം കഴിഞ്ഞ ശേഷം വീണ്ടും പ്രവർത്തിപ്പിക്കുക: അപ്പോൾ അത് `Finished` / `completed`ആകും, കൂടെ `attempt_source` `timer_delivery`, ഒരു `response_id` കൂടാതെ ഒരു `task_id`. ഞങ്ങളുടെ പരിശോധനയിൽ പ്രവർത്തനം ട്രിഗർ സമയത്തിന് ഏകദേശം ഒരു സെക്കൻഡിനുശേഷം അവസാനിച്ചു.

ആവശ്യാനുസരണം ഒരു റൂട്ടീൻ പ്രവർത്തിപ്പിക്കുക `dispatch`ഉപയോഗിച്ച്; ഇൻപുട്ട് ഈ പ്രവർത്തനത്തിന് മാത്രം ബാധകമാണ്:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. ഷെഡ്യൂളിൽ പ്രവർത്തിപ്പിച്ച ശേഷം താൽക്കാലികമായി നിർത്തുക

പ്രവൃത്തിദിവസങ്ങളിലെ റൂട്ടീൻ സൃഷ്ടിച്ച്, പട്ടികയിലാക്കി, തുടർന്ന് പ്രവർത്തനരഹിതമാക്കുകയും വീണ്ടും പ്രവർത്തനക്ഷമമാക്കുകയും ചെയ്യുക. പ്രവർത്തനരഹിതമാക്കിയ റൂട്ടീൻ ഒരിക്കലും പ്രവർത്തിക്കില്ല.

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

രണ്ട് `*.disabled.yaml` ഫയലുകൾ ഉപയോഗിച്ച് സൃഷ്ടിച്ച റൂട്ടീനുകൾ കാണിക്കുന്നു `enabled: false`: വെള്ളിയാഴ്ചത്തെ ആഴ്ചാവസാന സംഗ്രഹവും, ഉപയോഗിക്കുന്ന മറ്റൊന്നും `authorization.identity: creator`. അവ പ്രവർത്തനരഹിതമാക്കി സൃഷ്ടിക്കുക, അവ വായിക്കുക `show`, നിങ്ങൾ ഉദ്ദേശിക്കുമ്പോൾ മാത്രം പ്രവർത്തനക്ഷമമാക്കുക.

## 6. ഇതേ കാര്യം `azd`

`azd` അതേ ഫയലുകൾ വായിക്കുന്നു. കമാൻഡുകൾക്ക് ഒരു പ്രോജക്റ്റ് എൻഡ്‌പോയിന്റ് വേണം (`-p`, അല്ലെങ്കിൽ `azd ai project set`) സൈൻ ഇൻ ചെയ്ത `az` സെഷനും. വേഗത കുറഞ്ഞ മെഷീനിൽ, Azure CLI ടോക്കൺ കാഷെ ചെയ്യുന്നതുവരെ ആദ്യ കോൾ സൈൻ-ഇൻ പിശകോടെ പരാജയപ്പെടാം; ഒരിക്കൽ പ്രവർത്തിപ്പിച്ച് വീണ്ടും ശ്രമിക്കുക `az account get-access-token` .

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

പെട്ടെന്നുള്ള പരീക്ഷണങ്ങൾക്കുള്ളതാണ് ഫ്ലാഗുകൾ; ഉദാഹരണത്തിന് `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. ട്രിഗർ തരം, പ്രവർത്തന തരം, dispatch ഐഡന്റിറ്റി എന്നിവ സൃഷ്ടിക്കുമ്പോൾ മാത്രമേ സജ്ജമാക്കാനാകൂ; `update` ബാക്കിയുള്ളവ മാറ്റുന്നു. പൂർണ്ണ പട്ടികയ്ക്കായി പ്രവർത്തിപ്പിക്കുക `azd ai routine create --help` .

## വൃത്തിയാക്കൽ

ആദ്യം **റൂട്ടീനുകളും പിന്നീട് ഏജന്റും**. ബാക്കിവെച്ച ഒരു റൂട്ടീൻ നിലവിലില്ലാത്ത ഏജന്റിനെ തുടർന്നും വിളിക്കുകയോ, ഏജന്റ് നിലവിലുണ്ടെങ്കിൽ ടോക്കണുകൾ ചെലവഴിച്ചുകൊണ്ടിരിക്കുകയോ ചെയ്യും. സൃഷ്ടിക്കപ്പെടാത്ത പേരുകൾക്ക് "not found" എന്നാണ് കാണിക്കുക.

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

`list` ഏജന്റിനെ ഇല്ലാതാക്കുന്നതിനുമുമ്പ് നിങ്ങളുടേതായ ഒന്നും കാണിക്കുന്നില്ലെന്ന് ഉറപ്പാക്കണം.

## ഓഫ്‌ലൈൻ ഭാഗങ്ങൾ പരിശോധിക്കുക

റിപ്പോസിറ്ററിയുടെ റൂട്ടിൽ നിന്ന്: `python -m unittest discover -v -s tests -p test_routines.py`. ഇതിന് Azure ആക്‌സസ് ആവശ്യമില്ല.

## ട്രബിൾഷൂട്ടിംഗ്

| ലക്ഷണം | കാരണം, പരിഹാരം |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | 5 മിനിറ്റിൽ താഴെയുള്ള cron ഇടവേള. ഇത് ഉപയോഗിക്കുക `*/5` അല്ലെങ്കിൽ അതിൽ കൂടുതലുള്ള ഇടവേള. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | നിങ്ങൾ `azd` create കമാൻഡിന് ഒരു snake_case ഫയൽ നൽകി. camelCase ഉപയോഗിക്കുക, അല്ലെങ്കിൽ ഇത് ഉപയോഗിച്ച് സൃഷ്ടിക്കുക `manage_routines.py`. |
| `azd` ഇങ്ങനെ പരാജയപ്പെടുന്നു `AzureDeveloperCLICredential: exit status 1` | വേഗത കുറഞ്ഞ `az` ടോക്കൺ ലഭ്യമാക്കൽ. ഒരിക്കൽ പ്രവർത്തിപ്പിച്ച് `az account get-access-token` വീണ്ടും ശ്രമിക്കുക. |
| `azd ai routine list` "No routines found" എന്ന് പറയുന്നു | സേവനത്തിൽ റൂട്ടീനുകൾ ഉണ്ടായിരുന്നപ്പോൾ 1.0.0-ൽ കണ്ടു. ഇത് ഉപയോഗിക്കുക `python manage_routines.py list`. |
| ഒറ്റത്തവണ റൂട്ടീൻ ഒരിക്കലും പ്രവർത്തിക്കുന്നില്ല | `at` കഴിഞ്ഞ സമയത്താണ്, UTC ഓഫ്സെറ്റില്ല, അല്ലെങ്കിൽ റൂട്ടീൻ പ്രവർത്തനരഹിതമാണ്. |
| ഒരു പ്രവർത്തനത്തിന്റെ `response_id` | എടുക്കുമ്പോൾ 404 ലഭിച്ചു `runs` പകരം. |
| അനുമതി പിശക് | പ്രോജക്റ്റിൽ Foundry User റോൾ അല്ലെങ്കിൽ അതിനുമുകളിലുള്ളത് വേണം. |

## അടുത്ത ഘട്ടങ്ങൾ

- റൂട്ടീൻ പ്രവർത്തനങ്ങൾ, ചെലവ്, പരാജയങ്ങൾ എന്നിവ നിരീക്ഷിക്കുക [പാഠം 12: പ്രൊഡക്ഷൻ നിരീക്ഷണം](../lesson-12-production-monitoring/README.md).
- ഏജന്റ്-ടു-ഏജന്റ് കോളുകളുമായി താരതമ്യം ചെയ്യുക [പാഠം 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## ഉറവിടങ്ങൾ

- [റൂട്ടീനുകൾ ഉപയോഗിച്ച് ഏജന്റുകൾ പ്രവർത്തിപ്പിക്കുക (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകൾക്കുള്ള Reminder tool (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**അറിയിപ്പ്**:
ഈ രേഖ AI പരിഭാഷാ സേവനം [Co-op Translator](https://github.com/Azure/co-op-translator) ഉപയോഗിച്ച് പരിഭാഷപ്പെടുത്തിയതാണ്. ഞങ്ങൾ കൃത്യതയ്ക്കായി ശ്രമിക്കുന്നുവെങ്കിലും, ഓട്ടോമേറ്റഡ് പരിഭാഷകളിൽ പിഴവുകൾ അല്ലെങ്കിൽ തെറ്റായ വിവരങ്ങൾ ഉണ്ടാകാൻ സാധ്യതയുണ്ട്. അതിന്റെ സ്വാഭാവിക ഭാഷയിലുള്ള അസൽ രേഖയാണ് പ്രാമാണികമായ ഉറവിടമായി പരിഗണിക്കേണ്ടത്. നിർണായകമായ വിവരങ്ങൾക്ക്, പ്രൊഫഷണൽ മനുഷ്യ പരിഭാഷ ശുപാർശ ചെയ്യുന്നു. ഈ പരിഭാഷ ഉപയോഗിച്ച് ഉണ്ടാകുന്ന തെറ്റിദ്ധാരണകൾ അല്ലെങ്കിൽ തെറ്റായ വ്യാഖ്യാനങ്ങൾക്കായി ഞങ്ങൾ ഉത്തരവാദികളല്ല.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->