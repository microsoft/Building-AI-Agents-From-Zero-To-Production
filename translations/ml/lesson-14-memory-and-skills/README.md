# പാഠം 14: Foundry ഏജന്റുകൾക്കായുള്ള ദീർഘകാല മെമ്മറിയും വീണ്ടും ഉപയോഗിക്കാവുന്ന കഴിവുകളും (പ്രിവ്യൂ)

> **നില: പ്രിവ്യൂ. 2026 ഡിസംബർ 10-ന് പഠന ഉള്ളടക്കം പരിശോധിച്ചു.** മെമ്മറി സ്റ്റോറുകൾ, മെമ്മറി തിരയൽ ഉപകരണം, Foundry
> സ്കില്ലുകളും Microsoft Copilot ഹാർണസും പ്രിവ്യൂ സവിശേഷതകളാണ്. പേരുകൾ, പരിധികൾ, മേഖലകൾ എന്നിവ
> മാറാം. കാണുക: [Microsoft Azure പ്രിവ്യൂകൾക്കായുള്ള അനുബന്ധ ഉപയോഗനിബന്ധനകൾ](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## നിങ്ങൾ പഠിക്കുന്നത്

- ഒരു **മെമ്മറി സ്റ്റോർ** സംഭാഷണങ്ങളിലുടനീളം ഉപയോക്താവിനെക്കുറിച്ചുള്ള വസ്തുതകൾ എങ്ങനെ സൂക്ഷിക്കുന്നു, അതിൽ നിന്ന് എങ്ങനെ വ്യത്യസ്തമാണ്
  ഇതിലെ സംഭാഷണ സംഭരണം [പാഠം 5](../lesson-5-hosted-agents-production/README.md).
- ഓരോ ഉപയോക്താവിനും മെമ്മറി എങ്ങനെ പരിധിനിർണയിക്കാം, മെമ്മറി തിരയൽ ഉപകരണം ഉപയോഗിച്ച് ഏജന്റുമായി ബന്ധിപ്പിക്കാം,
  ഉപയോക്താവിന്റെ മെമ്മറികൾ ഇല്ലാതാക്കാം.
- ഒരു **സ്കിൽ** (പതിപ്പുകളുള്ള ഒരു `SKILL.md` പാക്കേജ്)എങ്ങനെ സൃഷ്ടിച്ച്, പതിപ്പ് 2 പ്രസിദ്ധീകരിച്ച്, ഒരു നിർദ്ദിഷ്ട
  പതിപ്പ് ഏജന്റുമായി ബന്ധിപ്പിക്കാം.
- സ്കില്ലുകൾ നിങ്ങൾ നിയന്ത്രിച്ച ഉപകരണങ്ങളിൽ നിന്നും MCP സെർവറുകളിൽ നിന്നും എങ്ങനെ വ്യത്യസ്തമാണ്: [പാഠം 6](../lesson-6-toolbox/README.md).

## മുൻവ്യവസ്ഥകൾ

| ആവശ്യം | വിശദാംശം |
|------|--------|
| Foundry പ്രോജക്റ്റ് | മെമ്മറിയെ പിന്തുണയ്ക്കുന്ന ഒരു മേഖലയിലെ Microsoft Foundry പ്രോജക്റ്റ് (കൂടാതെ സ്കിൽ ബന്ധിപ്പിക്കുന്ന ഘട്ടത്തിനായുള്ള Copilot ഹാർണസ്)ആവശ്യമാണ്. ഇതിലെ Learn പേജുകൾ പരിശോധിക്കുക: [ഉറവിടങ്ങൾ](#sources). |
| പങ്ക് | പ്രോജക്റ്റിൽ Foundry User |
| ചാറ്റ് മോഡൽ | ഒരു `gpt-5.1` ഡിപ്ലോയ്‌മെന്റ് (`FOUNDRY_MODEL`) |
| എംബെഡ്ഡിങ് മോഡൽ | അതേ പ്രോജക്റ്റിലെ ഒരു എംബെഡ്ഡിങ് ഡിപ്ലോയ്‌മെന്റ് (`MEMORY_EMBEDDING_MODEL`)ആണ് Learn-ന്റെ ഉദാഹരണത്തിലുള്ളത് `text-embedding-3-small`. തിരഞ്ഞെടുക്കുന്നതിന് മുമ്പ് മോഡൽ വിരമിക്കൽ ഷെഡ്യൂൾ പരിശോധിക്കുക. |
| ഉപകരണങ്ങൾ | Python 3.12+, സൈൻ ഇൻ ചെയ്ത Azure CLI (`az login`), `azd` 1.40.2 അല്ലെങ്കിൽ അതിനുശേഷമുള്ള പതിപ്പും `azure.ai.skills` 1.0.1 എക്സ്റ്റൻഷനും |
| പാക്കേജുകൾ | `pip install -r requirements.txt` (ഉപയോഗിക്കുന്നത് `azure-ai-projects` 2.11.0) |
| ചെലവ് | എംബെഡ്ഡിങ് ഡിപ്ലോയ്‌മെന്റ്, മോഡൽ കോളുകൾ, മെമ്മറി എക്സ്ട്രാക്ഷൻ എന്നിവയ്ക്ക് നിരക്ക് ഈടാക്കും. ശേഷി കുറച്ച് വയ്ക്കുക, അവസാനം വിഭവങ്ങൾ നീക്കം ചെയ്യുക. |

## 1. ആശയങ്ങൾ

### മെമ്മറിയും സംഭാഷണ ചരിത്രവും തമ്മിലുള്ള വ്യത്യാസം

| | സംഭാഷണ സംഭരണം (പാഠം 5) | മെമ്മറി സ്റ്റോർ (ഈ പാഠം, പ്രിവ്യൂ) | നിങ്ങൾ സ്വയം സംഭരിക്കുന്ന ചരിത്രം |
|---|---|---|---|
| സൂക്ഷിക്കുന്നത് | ഒരു സംഭാഷണത്തിലെ എല്ലാ ടേണുകളും | സംഗ്രഹിച്ച ഉപയോക്തൃ വസ്തുതകൾ, സംഗ്രഹങ്ങൾ, പഠിച്ച നിർദ്ദേശങ്ങൾ | നിങ്ങൾ രൂപകൽപ്പന ചെയ്യുന്നതെന്തും |
| കാലാവധി | ഒരു സംഭാഷണം | സംഭാഷണങ്ങളിലുടനീളം, ഒരു `scope` | ഉപയോക്താവ് ഇല്ലാതാക്കുന്നതുവരെ |
| എക്സ്ട്രാക്ഷൻ | ഒന്നുമില്ല (വീണ്ടും പ്ലേ ചെയ്യൽ) | ചാറ്റ് മോഡൽ സ്വയം ചെയ്യുന്നു, തുടർന്ന് തിരയലിനായി എംബെഡ് ചെയ്യുന്നു | നിങ്ങൾ എഴുതുന്നു |
| ആവശ്യങ്ങൾ | ഒരു സംഭാഷണ ഐഡി | ചാറ്റ് മോഡൽ, എംബെഡ്ഡിങ് മോഡൽ, ഓരോ ഉപയോക്താവിനുമുള്ള സ്കോപ്പ് | ഒരു ഡാറ്റാബേസും വീണ്ടെടുക്കൽ കോഡും |
| ഇല്ലാതാക്കൽ | സംഭാഷണം ഇല്ലാതാക്കുക | `delete_scope` ഒരു ഉപയോക്താവിനായി, അല്ലെങ്കിൽ സ്റ്റോർ ഇല്ലാതാക്കുക | നിങ്ങളുടെ കോഡ് |

ഏജന്റ് ഒരു വ്യക്തിയെക്കുറിച്ച് *പഠിച്ച* വസ്തുതകൾക്കായി മെമ്മറി ഉപയോഗിക്കുക. ക്രമീകരിച്ച
കമ്പനി അറിവിനും ഉപയോക്താവിന്റെ സ്വന്തം രേഖകൾ തിരയുന്നതിനും Foundry IQ അല്ലെങ്കിൽ AI Search ഉപയോഗിക്കുക.

### സ്കില്ലുകൾ, ഉപകരണങ്ങൾ, MCP എന്നിവ തമ്മിലുള്ള വ്യത്യാസം

| | ഉപകരണം അല്ലെങ്കിൽ MCP സെർവർ ([പാഠം 6](../lesson-6-toolbox/README.md)) | സ്കിൽ (ഈ പാഠം, പ്രിവ്യൂ) |
|---|---|---|
| ഇത് എന്താണ് | വിളിക്കാവുന്ന ഒരു എൻഡ്‌പോയിന്റ്; അത് *ചെയ്യുന്നത്* ഒരു കാര്യം | ഇതുള്ള ഒരു ഫോൾഡർ `SKILL.md` മോഡലിനോട് പറയുന്ന *എങ്ങനെ* ഒരു കാര്യം ചെയ്യണമെന്ന് |
| പതിപ്പുനിയന്ത്രണം | ടൂൾബോക്സ് പതിപ്പുകൾ | മാറ്റാനാകാത്ത സ്കിൽ പതിപ്പുകളും മാറ്റാവുന്ന ഡിഫോൾട്ടും |
| കോഡ് പ്രവർത്തിപ്പിക്കുന്നു | അതെ, സെർവറിൽ | ഇല്ല, ഇത് നിർദ്ദേശങ്ങളാണ് (കൂടാതെ ഐച്ഛികമായ റഫറൻസ് ഫയലുകളും) |

Microsoft Copilot ഹാർണസ് ഉപയോഗിക്കുന്ന പ്രോംപ്റ്റ് ഏജന്റിൽ ഒരു സ്കിൽ നിശ്ചിത പതിപ്പായി ബന്ധിപ്പിക്കാം (പ്രിവ്യൂ)ആയി, അല്ലെങ്കിൽ ഇതുമായി ബന്ധിപ്പിക്കാം:
ഒരു ടൂൾബോക്സിലേക്ക്, അല്ലെങ്കിൽ ഏജന്റ് പ്രോജക്റ്റിലേക്ക് ഡൗൺലോഡ് ചെയ്യാം.

## 2. മെമ്മറി

### എംബെഡ്ഡിങ് ഡിപ്ലോയ്‌മെന്റ് സൃഷ്ടിക്കുക

ഒരു മെമ്മറി സ്റ്റോറിന് എംബെഡ്ഡിങ് ഡിപ്ലോയ്‌മെന്റ് ആവശ്യമാണ്. നിങ്ങളുടെ Foundry അക്കൗണ്ടിൽ ഒന്ന് സൃഷ്ടിക്കുക (ഡിപ്ലോയ്‌മെന്റുകൾ അക്കൗണ്ടിലാണ് ഉള്ളത്
സബ്‌സ്‌ക്രിപ്ഷനിലല്ല). ഈ പാഠത്തിന് ശേഷി 1 മതി. ലഭ്യമല്ലെങ്കിൽ `Standard` ലഭ്യമല്ലെങ്കിൽ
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

പകർത്തുക `.env.example`, വിവരങ്ങൾ പൂരിപ്പിച്ച് എക്സ്പോർട്ട് ചെയ്യുക. ഒരു സെഷനുള്ള ഉദാഹരണം:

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

`setup` മെമ്മറി സ്റ്റോർ സൃഷ്ടിക്കുന്നു (`MemoryStoreDefaultDefinition` നിങ്ങളുടെ ചാറ്റ്, എംബെഡ്ഡിങ് മോഡലുകൾ ഉപയോഗിച്ച്,
ഉപയോക്തൃ പ്രൊഫൈലും ചാറ്റ് സംഗ്രഹവും പ്രവർത്തനക്ഷമമാക്കി) കൂടാതെ ഒരു പ്രോംപ്റ്റ് ഏജന്റും സൃഷ്ടിക്കുന്നു `MemorySearchPreviewTool`. ഉപകരണത്തിന്റെ
സ്കോപ്പ് `{{$userId}}`ആണ്; ഓരോ കോളിലും അയക്കുന്ന `x-memory-user-id` ഹെഡറിൽ നിന്ന് Foundry ഇത് പൂരിപ്പിക്കുന്നു.

`demo` മൂന്ന് സംഭാഷണങ്ങൾ നടത്തുന്നു:

1. താൻ സസ്യാഹാരിയാണെന്നും, ഡാർക്ക് റോസ്റ്റ് കാപ്പി ഇഷ്ടമാണെന്നും, Python-ൽ ജോലി ചെയ്യുന്നുവെന്നും ആലീസ് പറയുന്നു.
2. സ്ക്രിപ്റ്റ് കാത്തിരിക്കുന്നു **ഒരിക്കൽ** (ഡിഫോൾട്ടായി 70 സെക്കൻഡ്) കാരണം എക്സ്ട്രാക്ഷൻ അസമന്വിതമാണ്; ഡീബൗൺസും ചെയ്യുന്നു
   `update_delay`.
3. ആലീസിനായി ഒരു പുതിയ സംഭാഷണം ആരംഭിച്ച് എന്ത് ഓർഡർ ചെയ്യണമെന്ന് ചോദിക്കുന്നു. ഏജന്റ് അവളുടെ വസ്തുതകൾ ഓർത്തെടുക്കുന്നു.
4. ബോബിനായി പുതിയ സംഭാഷണത്തിൽ അതേ ചോദ്യം ചോദിക്കുന്നു. ഏജന്റിന് അവനെക്കുറിച്ച് ഒന്നും അറിയില്ല.

നിരീക്ഷിച്ച ഔട്ട്പുട്ട് (ചുരുക്കിയത്):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### ഉപയോക്താവിന്റെ മെമ്മറികൾ പരിശോധിച്ച് ഇല്ലാതാക്കുക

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

അഞ്ച് ഇനങ്ങളിൽ പ്രൊഫൈൽ വസ്തുതകളും ഒരു ചാറ്റ് സംഗ്രഹവും രണ്ട് *പ്രക്രിയാത്മക* ഇനങ്ങളും (പഠിച്ച
നിർദ്ദേശങ്ങളും)ഉൾപ്പെട്ടിരുന്നു. പ്രക്രിയാത്മക മെമ്മറി ഡിഫോൾട്ടായി പ്രവർത്തനക്ഷമമാണ്; അതിനാൽ നിങ്ങൾ നൽകിയ വസ്തുതകളെക്കാൾ കൂടുതൽ പ്രതീക്ഷിക്കുക.

### സ്വകാര്യതയും സുരക്ഷയും

- മെമ്മറി സ്റ്റോറുകൾ വ്യക്തിഗത ഡാറ്റ സൂക്ഷിക്കുന്നു. എന്താണ് സൂക്ഷിക്കുന്നതെന്ന് ഉപയോക്താക്കളോട് പറയുകയും അത് ഇല്ലാതാക്കാനുള്ള മാർഗം നൽകുകയും ചെയ്യുക
  (`delete_scope` ഓരോ ഉപയോക്താവിനും; സ്റ്റോർ ഇല്ലാതാക്കുന്നത് തിരിച്ചെടുക്കാനാവില്ല).
- ഉപയോഗിക്കുക `user_profile_details` സെൻസിറ്റീവ് ഡാറ്റ ഒഴിവാക്കാൻ, കൂടാതെ `default_ttl_seconds` (സൃഷ്ടിക്കുമ്പോൾ സജ്ജമാക്കുക)
  സ്വയമേവ കാലഹരണപ്പെടുന്നതിനായി.
- പ്രോംപ്റ്റ് ഇൻജക്ഷൻ വഴി മെമ്മറിയിൽ വിഷം കലർത്താം. Content Safety ഉപയോഗിക്കുകയും എതിരാളി-ശൈലിയിലുള്ള പരിശോധന നടത്തുകയും ചെയ്യുക.
- പരിധികൾ: ഓരോ സ്റ്റോറിനും 100 സ്കോപ്പുകളും ഓരോ സ്കോപ്പിനും 10,000 മെമ്മറികളും. VNet-ൽ പിന്തുണയ്ക്കില്ല.

## 3. സ്കില്ലുകൾ

ഈ ഫോൾഡറിലുള്ള രണ്ട് സ്കിൽ പതിപ്പുകൾ `skills/dev-onboarding/v1` ആണ് `v2`. പതിപ്പ് 2 ഒരു
നിർബന്ധിത സുരക്ഷാ പരിശീലന ഘട്ടം ചേർക്കുന്നു. ഓരോ ഫോൾഡറിലും ഒരു `SKILL.md` ഉള്ള `name` ഒപ്പം `description` ഫ്രണ്ട്
മാറ്ററുണ്ട് (ഇരുവരും ഉദ്ധരണികളില്ലാതെ; പേര് ചെറിയക്ഷരങ്ങൾ, അക്കങ്ങൾ, ഹൈഫനുകൾ എന്നിവ മാത്രം ഉൾക്കൊള്ളണം; പരമാവധി 64 അക്ഷരങ്ങൾ).

### azd ഉപയോഗിച്ച്

കമാൻഡ് ഗ്രൂപ്പ് `azd ai skill` (ഏകവചനത്തിലാണ്). ഫ്രണ്ട്-മാറ്ററിലെ `name` സ്കിൽ പേരിനോട് തുല്യമായിരിക്കണം;
അതിനാൽ നിങ്ങൾ സൃഷ്ടിക്കുന്ന സ്കില്ലിനോട് `name` പൊരുത്തപ്പെടുന്ന ഫോൾഡറിന്റെ പകർപ്പ് ഉപയോഗിക്കുക.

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

`update` നിലവിലുള്ള പതിപ്പ് ഒരിക്കലും മാറ്റില്ല; അടുത്ത പതിപ്പ് സൃഷ്ടിക്കുകയാണ് ചെയ്യുന്നത്. `--set-default-version` മാറ്റുന്നത്
റോൾബാക്കിനായുള്ള ഡിഫോൾട്ടാണ്.

### SDK ഉപയോഗിച്ച്

`manage_skill.py` ഉപയോഗിക്കുന്നത് `project.beta.skills`. ഇത് ഫോൾഡർ സിപ്പ് ചെയ്യുന്നു (ഇതോടൊപ്പം `SKILL.md` ആർക്കൈവിന്റെ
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

ഒരു പതിപ്പ് അപ്‌ലോഡ് ചെയ്യുമ്പോൾ അതാണ് ഡിഫോൾട്ടായതും; അതിനാൽ റോൾബാക്ക് ചെയ്യണമെങ്കിൽ പ്രവർത്തിപ്പിക്കുക `default` .

### ഒരു ഏജന്റുമായി ബന്ധിപ്പിച്ച് ചോദിക്കുക

ബന്ധിപ്പിക്കുന്നതിന് Microsoft Copilot ഹാർണസ് പ്രിവ്യൂ പിന്തുണയ്ക്കുന്ന മേഖലയും പ്രോജക്റ്റും ആവശ്യമാണ് (പ്രിവ്യൂ). ഒരു
പതിപ്പ് നിശ്ചയിച്ചാൽ ഡിഫോൾട്ട് മാറുമ്പോഴും ഏജന്റിൽ മാറ്റമുണ്ടാകില്ല:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

പതിപ്പ് 2-ലെ സുരക്ഷാ ഘട്ടം ഉൾപ്പെടെ, സ്കില്ലിന്റെ ചെക്ക്‌ലിസ്റ്റ് അനുസരിച്ചാണ് മറുപടി നൽകിയത്. ഹാർണസ് ഏജന്റുകളിലേക്ക്
അവയുടെ സ്വന്തം ഏജന്റ് എൻഡ്‌പോയിന്റിലൂടെ മാത്രമേ എത്താനാകൂ; ഓരോ കോളിലും ഒരു സംഭാഷണം ആവശ്യമാണ്. അത്
`ask` കൈകാര്യം ചെയ്യുന്നു.

## 4. വൃത്തിയാക്കുക

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API ഉപയോഗിച്ച് സ്കിൽ ഏജന്റിനെ ഇല്ലാതാക്കുക (`force`), തുടർന്ന് എംബെഡ്ഡിങ് ഡിപ്ലോയ്‌മെന്റ് ഇല്ലാതാക്കുക:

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
| ആലീസിന്റെ രണ്ടാമത്തെ സെഷനിൽ ഓർമ്മ വരുന്നില്ല | എക്സ്ട്രാക്ഷൻ അസമന്വിതമാണ്. ഇതിലും കൂടുതൽ കാത്തിരിക്കുക `MEMORY_UPDATE_DELAY`, അല്ലെങ്കിൽ വർധിപ്പിക്കുക `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` പ്രാമാണീകരണ പിശകോടെ പരാജയപ്പെടുന്നു | azd സ്വന്തം സൈൻ-ഇൻ നില സൂക്ഷിക്കുന്നു: ഇത് പ്രവർത്തിപ്പിക്കുക `azd auth login`. SDK സ്ക്രിപ്റ്റ് ഉപയോഗിക്കുന്നത് `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | ഉപയോഗിക്കുക `get_openai_client(agent_name=...)` ആയി `manage_skill.py ask` ചെയ്യുന്നു. |
| `conversation parameter is required` | ആദ്യം ഒരു സംഭാഷണം സൃഷ്ടിച്ച് അതിന്റെ ID നൽകുക. |
| സ്കിൽ അപ്‌ലോഡ് നിരസിച്ചു | ഉദ്ധരണികളില്ലാത്ത `name` ഒപ്പം `description`, പേര് സ്കിൽ പേരിനോട് തുല്യം, പരമാവധി 512 ഫയലുകൾ. |

## പരിശോധിച്ച കാര്യങ്ങൾ

**നേരിട്ട് (2026 ഡിസംബർ 10, താൽക്കാലിക പ്രോജക്റ്റ്, North Central US):** എംബെഡ്ഡിങ് ഡിപ്ലോയ്‌മെന്റ് സൃഷ്ടിക്കൽ,
മെമ്മറി സ്റ്റോറും ഏജന്റും; ഒരേ ഉപയോക്താവിന്റെ സംഭാഷണങ്ങളിലുടനീളം ഓർമ്മിച്ചെടുക്കലും മറ്റൊരു ഉപയോക്താവിൽ നിന്നുള്ള വേർതിരിവും;
`search_memories`, `delete_scope`, സ്റ്റോറും ഏജന്റും ഇല്ലാതാക്കൽ; SDK സ്കിൽ സൃഷ്ടിക്കൽ, രണ്ടാം പതിപ്പ്, പട്ടികപ്പെടുത്തൽ,
പതിപ്പുകൾ, ഡിഫോൾട്ട് മാറ്റൽ, Copilot ഹാർണസ് ഏജന്റുമായി ബന്ധിപ്പിക്കൽ, ഒന്ന് `ask`, ഇല്ലാതാക്കൽ; എംബെഡ്ഡിങ്
ഡിപ്ലോയ്‌മെന്റ് ഇല്ലാതാക്കൽ.

**നേരിട്ട് പരിശോധിച്ചിട്ടില്ല:** ആ `azd ai skill` കമാൻഡുകൾ (പരിശോധനയിൽ azd പ്രാമാണീകരണം പരാജയപ്പെട്ടു
പരിസ്ഥിതി; അതിനാൽ അവ CLI സഹായവുമായി മാത്രം ഓഫ്‌ലൈനിൽ പരിശോധിച്ചിട്ടുണ്ട്), `azd ai skill download`, കൂടാതെ
ഒരു സ്കിൽ ടൂൾബോക്സുമായി ബന്ധിപ്പിക്കലും.

**ഓഫ്‌ലൈനിൽ:** `tests/test_memory_and_skills.py` സ്കിൽ ഫ്രണ്ട് മാറ്ററും പതിപ്പുകളും, README
കമാൻഡുകളും ഉദാഹരണ സഹായികളും പരിശോധിക്കുന്നു; നെറ്റ്‌വർക്ക് ഉപയോഗിക്കുന്നില്ല.

## ഉറവിടങ്ങൾ

- [Foundry Agent Service-ലെ മെമ്മറി](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [മെമ്മറി സൃഷ്ടിക്കുകയും ഉപയോഗിക്കുകയും ചെയ്യുക](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [സ്കില്ലുകൾ](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot ഹാർണസിനൊപ്പം ഉപകരണങ്ങളും സ്കില്ലുകളും ഉപയോഗിക്കുക](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [മോഡൽ വിരമിക്കൽ ഷെഡ്യൂൾ](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills ഫോർമാറ്റ്](https://agentskills.io)

## അടുത്ത ഘട്ടങ്ങൾ

തിരികെ പോകുക [പാഠം 5-ലേക്ക്](../lesson-5-hosted-agents-production/README.md) സംഭാഷണ സംഭരണത്തിനായി, അല്ലെങ്കിൽ
പോകുക [പാഠം 6-ലേക്ക്](../lesson-6-toolbox/README.md) ഉപകരണങ്ങൾ നിയന്ത്രിക്കാനും സ്കില്ലുകൾ ഒരു ടൂൾബോക്സുമായി ബന്ധിപ്പിക്കാനും.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**അറിയിപ്പ്**:
ഈ രേഖ AI പരിഭാഷാ സേവനം [Co-op Translator](https://github.com/Azure/co-op-translator) ഉപയോഗിച്ച് പരിഭാഷപ്പെടുത്തിയതാണ്. ഞങ്ങൾ കൃത്യതയ്ക്കായി ശ്രമിക്കുന്നുവെങ്കിലും, ഓട്ടോമേറ്റഡ് പരിഭാഷകളിൽ പിഴവുകൾ അല്ലെങ്കിൽ തെറ്റായ വിവരങ്ങൾ ഉണ്ടാകാൻ സാധ്യതയുണ്ട്. അതിന്റെ സ്വാഭാവിക ഭാഷയിലുള്ള അസൽ രേഖയാണ് പ്രാമാണികമായ ഉറവിടമായി പരിഗണിക്കേണ്ടത്. നിർണായകമായ വിവരങ്ങൾക്ക്, പ്രൊഫഷണൽ മനുഷ്യ പരിഭാഷ ശുപാർശ ചെയ്യുന്നു. ഈ പരിഭാഷ ഉപയോഗിച്ച് ഉണ്ടാകുന്ന തെറ്റിദ്ധാരണകൾ അല്ലെങ്കിൽ തെറ്റായ വ്യാഖ്യാനങ്ങൾക്കായി ഞങ്ങൾ ഉത്തരവാദികളല്ല.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->