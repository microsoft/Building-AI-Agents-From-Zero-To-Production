# പാഠം 14: Foundry ഏജന്റുകൾക്കായുള്ള ദീർഘകാല മെമ്മറിയും പുനരുപയോഗിക്കാവുന്ന കഴിവുകളും (പ്രിവ്യൂ)

> **നില: പ്രിവ്യൂ. 2026 ഡിസംബർ 10-ന് Learn പരിശോധിച്ചു.** മെമ്മറി സ്റ്റോറുകൾ, മെമ്മറി തിരയൽ ടൂൾ, Foundry
> കഴിവുകളും Microsoft Copilot ഹാർണസും എല്ലാം പ്രിവ്യൂ സവിശേഷതകളാണ്. പേരുകളും പരിധികളും മേഖലകളും
> മാറാം. കാണുക [Microsoft Azure പ്രിവ്യൂകൾക്കായുള്ള അനുബന്ധ ഉപയോഗ നിബന്ധനകൾ](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## നിങ്ങൾ പഠിക്കുന്നത്

- ഒരു **മെമ്മറി സ്റ്റോർ** സംഭാഷണങ്ങൾക്കിടയിൽ ഉപയോക്താവിനെക്കുറിച്ചുള്ള വസ്തുതകൾ എങ്ങനെ സൂക്ഷിക്കുന്നു, അത്
  ലെ സംഭാഷണ സംഭരണത്തിൽ നിന്ന് എങ്ങനെ വ്യത്യസ്തമാണ് [പാഠം 5](../lesson-5-hosted-agents-production/README.md).
- ഓരോ ഉപയോക്താവിനും മെമ്മറി എങ്ങനെ പരിധിനിർണയിക്കാം, മെമ്മറി തിരയൽ ടൂൾ ഉപയോഗിച്ച് ഒരു ഏജന്റുമായി എങ്ങനെ ബന്ധിപ്പിക്കാം, ഒരു
  ഉപയോക്താവിന്റെ മെമ്മറികൾ എങ്ങനെ ഇല്ലാതാക്കാം.
- എങ്ങനെ സൃഷ്ടിക്കാം **ഒരു സ്കിൽ** (പതിപ്പുകളുള്ള ഒരു `SKILL.md` പാക്കേജ്), പതിപ്പ് 2 പ്രസിദ്ധീകരിച്ച് പിൻ ചെയ്ത ഒരു
  പതിപ്പ് ഏജന്റുമായി ബന്ധിപ്പിക്കുക.
- നിങ്ങൾ നിയന്ത്രിച്ച ടൂളുകളിൽനിന്നും MCP സെർവറുകളിൽനിന്നും സ്കില്ലുകൾ എങ്ങനെ വ്യത്യസ്തമാണെന്ന് [പാഠം 6](../lesson-6-toolbox/README.md).

## മുൻവ്യവസ്ഥകൾ

| ആവശ്യം | വിശദാംശം |
|------|--------|
| Foundry പ്രോജക്റ്റ് | മെമ്മറിയെ പിന്തുണയ്ക്കുന്ന മേഖലയിൽ Microsoft Foundry പ്രോജക്റ്റ് (സ്കിൽ ബന്ധിപ്പിക്കുന്ന ഘട്ടത്തിലെ Copilot ഹാർണസും). ഇതിലെ Learn പേജുകൾ പരിശോധിക്കുക [ഉറവിടങ്ങൾ](#sources). |
| പങ്ക് | പ്രോജക്റ്റിലെ Foundry User |
| ചാറ്റ് മോഡൽ | ഒരു `gpt-5.1` ഡിപ്ലോയ്‌മെന്റ് (`FOUNDRY_MODEL`) |
| എംബെഡിങ് മോഡൽ | അതേ പ്രോജക്റ്റിലുള്ള ഒരു എംബെഡിങ് ഡിപ്ലോയ്‌മെന്റ് (`MEMORY_EMBEDDING_MODEL`). Learn-ലെ ഉദാഹരണം `text-embedding-3-small`ആണ്. തിരഞ്ഞെടുക്കുന്നതിന് മുമ്പ് മോഡൽ വിരമിക്കൽ ഷെഡ്യൂൾ പരിശോധിക്കുക. |
| ടൂളുകൾ | Python 3.12+, Azure CLI-യിൽ സൈൻ ഇൻ ചെയ്തിരിക്കണം (`az login`), `azd` 1.40.2 അല്ലെങ്കിൽ അതിനുശേഷമുള്ള പതിപ്പ്, കൂടാതെ `azure.ai.skills` 1.0.1 എക്സ്റ്റൻഷൻ |
| പാക്കേജുകൾ | `pip install -r requirements.txt` (ഉപയോഗിക്കുന്നത് `azure-ai-projects` 2.11.0) |
| ചെലവ് | എംബെഡിങ് ഡിപ്ലോയ്‌മെന്റ്, മോഡൽ കോളുകൾ, മെമ്മറി എക്സ്ട്രാക്ഷൻ എന്നിവയ്ക്ക് നിരക്ക് ഈടാക്കും. ശേഷി കുറവായി നിലനിർത്തി അവസാനം ഉറവിടങ്ങൾ വൃത്തിയാക്കുക. |

## 1. ആശയങ്ങൾ

### മെമ്മറിയും സംഭാഷണ ചരിത്രവും

| | സംഭാഷണ സംഭരണം (പാഠം 5) | മെമ്മറി സ്റ്റോർ (ഈ പാഠം, പ്രിവ്യൂ) | നിങ്ങൾ സ്വയം സംഭരിക്കുന്ന ചരിത്രം |
|---|---|---|---|
| സൂക്ഷിക്കുന്നത് | ഒരു സംഭാഷണത്തിലെ ഓരോ ചാറ്റ് ടേണും | സംക്ഷേപിച്ച ഉപയോക്തൃ വസ്തുതകൾ, സംഗ്രഹങ്ങൾ, പഠിച്ച നിർദ്ദേശങ്ങൾ | നിങ്ങൾ രൂപകൽപ്പന ചെയ്യുന്നതെന്തും |
| കാലാവധി | ഒരു സംഭാഷണം | സംഭാഷണങ്ങൾക്കിടയിൽ, ഒരു `scope` | ഉപയോഗിച്ച് തിരിച്ചറിയുന്നത് |
| നിങ്ങൾ അത് ഇല്ലാതാക്കുന്നതുവരെ | എക്സ്ട്രാക്ഷൻ (ഒന്നുമില്ല) | ചാറ്റ് മോഡൽ സ്വയം നിർവഹിച്ച്, തുടർന്ന് തിരയലിനായി എംബെഡ് ചെയ്യുന്നു | നിങ്ങൾ എഴുതുന്നു |
| ആവശ്യമായത് | ഒരു സംഭാഷണ ID | ചാറ്റ് മോഡൽ, എംബെഡിങ് മോഡൽ, ഓരോ ഉപയോക്താവിനുമുള്ള സ്കോപ്പ് | ഒരു ഡാറ്റാബേസും വീണ്ടെടുക്കൽ കോഡും |
| ഇല്ലാതാക്കൽ | സംഭാഷണം ഇല്ലാതാക്കുക | `delete_scope` ഒരു ഉപയോക്താവിനായി, അല്ലെങ്കിൽ സ്റ്റോർ ഇല്ലാതാക്കുക | നിങ്ങളുടെ കോഡ് |

ഏജന്റ് *പഠിച്ച* ഒരു വ്യക്തിയെക്കുറിച്ചുള്ള വസ്തുതകൾക്കായി മെമ്മറി ഉപയോഗിക്കുക. ക്രമീകരിച്ച
കമ്പനി അറിവിനായി Foundry IQ അല്ലെങ്കിൽ AI Search-ഉം ഉപയോക്താവിന്റെ സ്വന്തം രേഖകൾക്കായി ഫയൽ തിരയലും ഉപയോഗിക്കുക.

### സ്കില്ലുകളും ടൂളുകളും MCP-യും

| | ടൂൾ അല്ലെങ്കിൽ MCP സെർവർ ([പാഠം 6](../lesson-6-toolbox/README.md)) | സ്കിൽ (ഈ പാഠം, പ്രിവ്യൂ) |
|---|---|---|
| എന്താണത് | വിളിക്കാവുന്ന ഒരു എൻഡ്‌പോയിന്റ്; അത് *ചെയ്യുന്നത്* എന്തെങ്കിലും | ഒരു `SKILL.md` ഉള്ള ഫോൾഡർ; അത് മോഡലിനോട് *എങ്ങനെ* എന്തെങ്കിലും ചെയ്യണമെന്ന് പറയുന്നു |
| പതിപ്പുനിർണ്ണയം | ടൂൾബോക്സ് പതിപ്പുകൾ | മാറ്റാനാകുന്ന ഡിഫോൾട്ടിനൊപ്പം മാറ്റമില്ലാത്ത സ്കിൽ പതിപ്പുകൾ |
| കോഡ് പ്രവർത്തിപ്പിക്കുമോ | അതെ, സെർവറിൽ | ഇല്ല, ഇത് നിർദ്ദേശങ്ങളാണ് (കൂടാതെ ഐച്ഛിക റഫറൻസ് ഫയലുകളും) |

Microsoft Copilot ഹാർണസ് ഉപയോഗിക്കുന്ന പ്രോംപ്റ്റ് ഏജന്റിൽ ഒരു സ്കിൽ പിൻ ചെയ്യാം (പ്രിവ്യൂ), ഇതുമായി ബന്ധിപ്പിക്കാം
ഒരു ടൂൾബോക്സിലേക്ക്, അല്ലെങ്കിൽ ഏജന്റ് പ്രോജക്റ്റിലേക്ക് ഡൗൺലോഡ് ചെയ്യാം.

## 2. മെമ്മറി

### എംബെഡിങ് ഡിപ്ലോയ്‌മെന്റ് സൃഷ്ടിക്കുക

ഒരു മെമ്മറി സ്റ്റോറിന് എംബെഡിങ് ഡിപ്ലോയ്‌മെന്റ് ആവശ്യമാണ്. നിങ്ങളുടെ Foundry അക്കൗണ്ടിൽ ഒന്ന് സൃഷ്ടിക്കുക (ഡിപ്ലോയ്‌മെന്റുകൾ സ്ഥിതിചെയ്യുന്നത്
അക്കൗണ്ടിലാണ്, സബ്സ്ക്രിപ്ഷനിലല്ല). ഈ പാഠത്തിന് ശേഷി 1 മതിയാകും. എങ്കിൽ `Standard` ലഭ്യമല്ല
നിങ്ങളുടെ മേഖലയിൽ, ഉപയോഗിക്കുക `GlobalStandard`.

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

### പരിസ്ഥിതി സജ്ജമാക്കുക

പകർത്തി `.env.example`, ആവശ്യമായ വിവരങ്ങൾ പൂരിപ്പിച്ച് എക്സ്പോർട്ട് ചെയ്യുക. ഒരു സെഷനുള്ള ഉദാഹരണം:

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

### സ്റ്റോറും ഏജന്റും സൃഷ്ടിച്ച് ഡെമോ പ്രവർത്തിപ്പിക്കുക

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` മെമ്മറി സ്റ്റോർ സൃഷ്ടിക്കുന്നു (`MemoryStoreDefaultDefinition` നിങ്ങളുടെ ചാറ്റ്, എംബെഡിങ് മോഡലുകൾ ഉപയോഗിച്ച്,
ഉപയോക്തൃ പ്രൊഫൈലും ചാറ്റ് സംഗ്രഹവും പ്രവർത്തനക്ഷമമാക്കി) കൂടാതെ പ്രോംപ്റ്റ് ഏജന്റിനെയും `MemorySearchPreviewTool`ഉപയോഗിച്ച്. ടൂളിന്റെ
സ്കോപ്പ് `{{$userId}}`ആണ്; ഇത് നിങ്ങൾ ഓരോ കോളിലും അയക്കുന്ന `x-memory-user-id` ഹെഡറിൽനിന്ന് Foundry പൂരിപ്പിക്കുന്നു.

`demo` മൂന്ന് സംഭാഷണങ്ങൾ പ്രവർത്തിപ്പിക്കുന്നു:

1. താൻ വെജിറ്റേറിയനാണെന്നും ഡാർക്ക് റോസ്റ്റ് കോഫി ഇഷ്ടമാണെന്നും Python-ൽ ജോലി ചെയ്യുന്നുവെന്നും ആലീസ് പറയുന്നു.
2. സ്ക്രിപ്റ്റ് കാത്തിരിക്കുന്നു **ഒരിക്കൽ** (ഡിഫോൾട്ടായി 70 സെക്കൻഡ്) കാരണം എക്സ്ട്രാക്ഷൻ അസിങ്ക്രണസും ഇടവേള നിയന്ത്രിതവുമാണ്
   `update_delay`.
3. ആലീസിനായി ഒരു പുതിയ സംഭാഷണത്തിൽ എന്ത് ഓർഡർ ചെയ്യണമെന്ന് ചോദിക്കുന്നു. ഏജന്റ് അവളുടെ വസ്തുതകൾ ഓർക്കുന്നു.
4. ബോബിനായി ഒരു പുതിയ സംഭാഷണത്തിൽ അതേ ചോദ്യം ചോദിക്കുന്നു. ഏജന്റിന് അവനെക്കുറിച്ച് ഒന്നും അറിയില്ല.

നിരീക്ഷിച്ച ഔട്ട്പുട്ട് (ചുരുക്കിയത്):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### ഒരു ഉപയോക്താവിന്റെ മെമ്മറികൾ പരിശോധിച്ച് ഇല്ലാതാക്കുക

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

അഞ്ച് ഇനങ്ങളിൽ പ്രൊഫൈൽ വസ്തുതകളും, ഒരു ചാറ്റ് സംഗ്രഹവും, രണ്ട് *നടപടിക്രമപരമായ* ഇനങ്ങളും (പഠിച്ച
നിർദ്ദേശങ്ങളും)ഉൾപ്പെടുന്നു. നടപടിക്രമപരമായ മെമ്മറി ഡിഫോൾട്ടായി പ്രവർത്തനക്ഷമമാണ്; അതിനാൽ നിങ്ങൾ നൽകിയ വസ്തുതകളിൽ കൂടുതൽ പ്രതീക്ഷിക്കുക.

### സ്വകാര്യതയും സുരക്ഷയും

- മെമ്മറി സ്റ്റോറുകൾ വ്യക്തിഗത ഡാറ്റ സൂക്ഷിക്കുന്നു. എന്താണ് സൂക്ഷിക്കുന്നതെന്ന് ഉപയോക്താക്കളോട് പറയുകയും അത് ഇല്ലാതാക്കാനുള്ള മാർഗം നൽകുകയും ചെയ്യുക
  (`delete_scope` ഓരോ ഉപയോക്താവിനും; സ്റ്റോർ ഇല്ലാതാക്കുന്നത് തിരിച്ചെടുക്കാനാവില്ല).
- ഉപയോഗിക്കുക `user_profile_details` സെൻസിറ്റീവ് ഡാറ്റ ഒഴിവാക്കാൻ, കൂടാതെ `default_ttl_seconds` (സൃഷ്ടിക്കുമ്പോൾ സജ്ജീകരിക്കുന്ന)
  ഓട്ടോമാറ്റിക് കാലഹരണത്തിനായി.
- പ്രോംപ്റ്റ് ഇൻജക്ഷൻ വഴി മെമ്മറിയിൽ വിഷം കലർത്താം. Content Safety ഉപയോഗിച്ച് പ്രതികൂല സാഹചര്യങ്ങളിൽ പരീക്ഷിക്കുക.
- പരിധികൾ: ഓരോ സ്റ്റോറിലും 100 സ്കോപ്പുകളും ഓരോ സ്കോപ്പിലും 10,000 മെമ്മറികളും. VNet-ൽ പിന്തുണയ്ക്കുന്നില്ല.

## 3. സ്കില്ലുകൾ

ഈ ഫോൾഡറിലെ രണ്ട് സ്കിൽ പതിപ്പുകൾ `skills/dev-onboarding/v1` ആണ് `v2`. പതിപ്പ് 2 ഒരു
നിർബന്ധിത സുരക്ഷാ പരിശീലന ഘട്ടം ചേർക്കുന്നു. ഓരോ ഫോൾഡറിലും ഒരു `SKILL.md` ഉണ്ട് `name` കൂടാതെ `description` ഫ്രണ്ട്
മാറ്ററും (ഉദ്ധരണിയില്ലാത്തവയായിരിക്കണം; പേര് ചെറിയ അക്ഷരങ്ങൾ, അക്കങ്ങൾ, ഹൈഫനുകൾ എന്നിവ മാത്രം, പരമാവധി 64 അക്ഷരങ്ങൾ).

### azd ഉപയോഗിച്ച്

കമാൻഡ് ഗ്രൂപ്പ് `azd ai skill` (ഏകവചനമാണ്). ഫ്രണ്ട്-മാറ്ററിലെ `name` സ്കിൽ പേരിനോട് തുല്യമായിരിക്കണം;
അതിനാൽ നിങ്ങൾ സൃഷ്ടിക്കുന്ന സ്കില്ലിനോട് പൊരുത്തപ്പെടുന്ന `name` പേരുള്ള ഫോൾഡറിന്റെ പകർപ്പ് ഉപയോഗിക്കുക.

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

`update` നിലവിലുള്ള ഒരു പതിപ്പും ഒരിക്കലും മാറ്റില്ല; പകരം അടുത്ത പതിപ്പ് സൃഷ്ടിക്കുന്നു. `--set-default-version` ഇത് മാറ്റുന്നത്
റോൾബാക്കിനായുള്ള ഡിഫോൾട്ടാണ്.

### SDK ഉപയോഗിച്ച്

`manage_skill.py` ഉപയോഗിക്കുന്നത് `project.beta.skills`ആണ്. ഇത് ഫോൾഡർ സിപ്പ് ചെയ്യുന്നു (ഇതോടൊപ്പം `SKILL.md` ആർക്കൈവ്
റൂട്ടിൽ), പേര് പരിശോധിച്ച് അപ്‌ലോഡ് ചെയ്യുന്നു.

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

ഒരു പതിപ്പ് അപ്‌ലോഡ് ചെയ്താൽ അതും ഡിഫോൾട്ടായി മാറും; അതിനാൽ റോൾബാക്ക് ചെയ്യാൻ ആഗ്രഹിക്കുമ്പോൾ `default` പ്രവർത്തിപ്പിക്കുക.

### ഒരു ഏജന്റുമായി ബന്ധിപ്പിച്ച് ചോദിക്കുക

ബന്ധിപ്പിക്കുന്നതിന് Microsoft Copilot ഹാർണസിന്റെ പ്രിവ്യൂവിനെ പിന്തുണയ്ക്കുന്ന ഒരു മേഖലയും പ്രോജക്റ്റും ആവശ്യമാണ് (പ്രിവ്യൂ). ഒരു
പതിപ്പ് പിൻ ചെയ്യുക, അങ്ങനെ ഡിഫോൾട്ട് മാറുമ്പോൾ ഏജന്റിന് മാറ്റമുണ്ടാകില്ല:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

പതിപ്പ് 2-ലെ സുരക്ഷാ ഘട്ടം ഉൾപ്പെടെ, സ്കില്ലിന്റെ ചെക്ക്‌ലിസ്റ്റ് അനുസരിച്ചായിരുന്നു മറുപടി. ഹാർണസ് ഏജന്റുകളിലേക്ക്
അവരുടെ സ്വന്തം ഏജന്റ് എൻഡ്‌പോയിന്റിലൂടെ മാത്രമേ എത്താനാകൂ; ഓരോ കോളിലും ഒരു സംഭാഷണം ആവശ്യമാണ്, അത്
`ask` കൈകാര്യം ചെയ്യുന്നു.

## 4. വൃത്തിയാക്കുക

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API ഉപയോഗിച്ച് സ്കിൽ ഏജന്റിനെ ഇല്ലാതാക്കുക (`force`), തുടർന്ന് എംബെഡിങ് ഡിപ്ലോയ്‌മെന്റ് ഇല്ലാതാക്കുക:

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

## പ്രശ്നപരിഹാരം

| ലക്ഷണം | പരിഹാരം |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | ഉപയോഗിക്കുക `--sku-name GlobalStandard`. |
| ആലീസിന്റെ രണ്ടാമത്തെ സെഷനിൽ ഓർമ്മ വരുന്നില്ല | എക്സ്ട്രാക്ഷൻ അസിങ്ക്രണസാണ്. ഇതിലും കൂടുതൽ സമയം കാത്തിരിക്കുക `MEMORY_UPDATE_DELAY`, അല്ലെങ്കിൽ വർധിപ്പിക്കുക `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` പ്രാമാണീകരണ പിശകോടെ പരാജയപ്പെടുന്നു | azd സ്വന്തമായി സൈൻ-ഇൻ നില സൂക്ഷിക്കുന്നു: പ്രവർത്തിപ്പിക്കുക `azd auth login`. SDK സ്ക്രിപ്റ്റ് ഉപയോഗിക്കുന്നത് `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | ഉപയോഗിക്കുക `get_openai_client(agent_name=...)` ഇങ്ങനെ `manage_skill.py ask` ചെയ്യുന്നു. |
| `conversation parameter is required` | ആദ്യം ഒരു സംഭാഷണം സൃഷ്ടിച്ച് അതിന്റെ ID നൽകുക. |
| സ്കിൽ അപ്‌ലോഡ് നിരസിച്ചു | ഉദ്ധരണികളില്ലാത്ത `name` കൂടാതെ `description`, പേര് സ്കിൽ പേരിന് തുല്യമാണ്, പരമാവധി 512 ഫയലുകൾ. |

## എന്താണ് പരിശോധിച്ചുറപ്പിച്ചത്

**നേരിട്ട് (2026 ഡിസംബർ 10, താൽക്കാലിക പ്രോജക്റ്റ്, North Central US):** എംബെഡിങ് ഡിപ്ലോയ്‌മെന്റ് സൃഷ്ടിക്കൽ,
മെമ്മറി സ്റ്റോറും ഏജന്റും; ഒരു ഉപയോക്താവിനായി സംഭാഷണങ്ങൾക്കിടയിലെ ഓർമ്മയും മറ്റൊരാൾക്കുള്ള വേർതിരിവും;
`search_memories`, `delete_scope`, സ്റ്റോറും ഏജന്റും ഇല്ലാതാക്കൽ; SDK സ്കിൽ സൃഷ്ടിക്കൽ, രണ്ടാം പതിപ്പ്, ലിസ്റ്റ്,
പതിപ്പുകൾ, ഡിഫോൾട്ട് മാറ്റൽ, Copilot ഹാർണസ് ഏജന്റുമായി ബന്ധിപ്പിക്കൽ, ഒരു `ask`, എംബെഡിങ് ഡിപ്ലോയ്‌മെന്റ് ഇല്ലാതാക്കൽ
.

**നേരിട്ട് പരിശോധിച്ചിട്ടില്ല:** the `azd ai skill` കമാൻഡുകൾ (പരിശോധനാ
പരിതസ്ഥിതിയിൽ azd പ്രാമാണീകരണം പരാജയപ്പെട്ടു; അതിനാൽ അവ CLI സഹായവുമായി ഓഫ്‌ലൈനിൽ മാത്രം പരിശോധിച്ചു), `azd ai skill download`, കൂടാതെ
ഒരു സ്കിൽ ടൂൾബോക്സുമായി ബന്ധിപ്പിക്കലും.

**ഓഫ്‌ലൈൻ:** `tests/test_memory_and_skills.py` സ്കിൽ ഫ്രണ്ട് മാറ്ററും പതിപ്പുകളും README
കമാൻഡുകളും മാതൃകാ സഹായികളും നെറ്റ്‌വർക്ക് ഉപയോഗിക്കാതെ പരിശോധിക്കുന്നു.

## ഉറവിടങ്ങൾ

- [Foundry Agent Service-ലെ മെമ്മറി](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [മെമ്മറി സൃഷ്ടിക്കുകയും ഉപയോഗിക്കുകയും ചെയ്യുക](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [സ്കില്ലുകൾ](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot ഹാർണസിൽ ടൂളുകളും സ്കില്ലുകളും ഉപയോഗിക്കുക](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [മോഡൽ വിരമിക്കൽ ഷെഡ്യൂൾ](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills ഫോർമാറ്റ്](https://agentskills.io)

## അടുത്ത ഘട്ടങ്ങൾ

തിരികെ പോകുക [പാഠം 5](../lesson-5-hosted-agents-production/README.md) സംഭാഷണ സംഭരണത്തിനായി, അല്ലെങ്കിൽ
പോകുക [പാഠം 6](../lesson-6-toolbox/README.md) ടൂളുകൾ നിയന്ത്രിക്കാനും സ്കില്ലുകൾ ടൂൾബോക്സുമായി ബന്ധിപ്പിക്കാനും.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**അറിയിപ്പ്**:
ഈ രേഖ AI പരിഭാഷാ സേവനം [Co-op Translator](https://github.com/Azure/co-op-translator) ഉപയോഗിച്ച് പരിഭാഷപ്പെടുത്തിയതാണ്. ഞങ്ങൾ കൃത്യതയ്ക്കായി ശ്രമിക്കുന്നുവെങ്കിലും, ഓട്ടോമേറ്റഡ് പരിഭാഷകളിൽ പിഴവുകൾ അല്ലെങ്കിൽ തെറ്റായ വിവരങ്ങൾ ഉണ്ടാകാൻ സാധ്യതയുണ്ട്. അതിന്റെ സ്വാഭാവിക ഭാഷയിലുള്ള അസൽ രേഖയാണ് പ്രാമാണികമായ ഉറവിടമായി പരിഗണിക്കേണ്ടത്. നിർണായകമായ വിവരങ്ങൾക്ക്, പ്രൊഫഷണൽ മനുഷ്യ പരിഭാഷ ശുപാർശ ചെയ്യുന്നു. ഈ പരിഭാഷ ഉപയോഗിച്ച് ഉണ്ടാകുന്ന തെറ്റിദ്ധാരണകൾ അല്ലെങ്കിൽ തെറ്റായ വ്യാഖ്യാനങ്ങൾക്കായി ഞങ്ങൾ ഉത്തരവാദികളല്ല.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->