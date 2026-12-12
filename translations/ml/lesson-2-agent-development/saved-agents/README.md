# രണ്ട് Foundry prompt runtime-ുകൾ ഉപയോഗിച്ച് ഒരേ onboarding task നടത്തുക

ഒരു [സംരക്ഷിച്ച prompt agent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) നിങ്ങളുടെ Foundry പ്രോജക്റ്റിൽ ഒരു പേരും പതിപ്പും ഉണ്ട്. Foundry അതിന്റെ നിർദ്ദേശങ്ങൾ പ്രവർത്തിപ്പിക്കുന്നു. ഇത് Lesson 2-ലെ DevUI ഉദാഹരണത്തിൽ നിന്ന് വ്യത്യസ്തമാണ്; അവിടെ Python മോഡൽ കോളുകൾ നിയന്ത്രിക്കുന്നു. അതുപോലെ [Lesson 4-ലെ hosted agent](../../lesson-4-agentdeployment/README.md), അവിടെ Foundry പ്രവർത്തിപ്പിക്കുന്നത് **നിങ്ങളുടെ കോഡ്**.

| ഇത് പരീക്ഷിക്കുക | ശ്രദ്ധിക്കേണ്ടത് |
| --- | --- |
| [ഡീഫോൾട്ട് prompt runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | പതിപ്പുള്ള agent ഒരു checklist ചോദ്യത്തിന് ഉത്തരം നൽകുന്നു. കണ്ടെയ്‌നറോ custom orchestration-ഓ harness tools-ഓ ഇല്ല. |
| [Microsoft Copilot harness (പ്രിവ്യൂ)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | ഇപ്പോഴും ഒരു prompt agent തന്നെയാണ്. ഇതിന് checklist അതിന്റെ നിയന്ത്രിത workspace-ൽ എഴുതുകയും അടുത്ത turn-ൽ അത് വായിക്കുകയും ചെയ്യാം. പ്രവർത്തിപ്പിക്കേണ്ട Docker image-ഓ local harness-ഓ ഇല്ല. |

## 1. ഡീഫോൾട്ട് prompt agent സൃഷ്ടിക്കുക

ഇൻസ്റ്റാൾ ചെയ്യുക [root requirements](../../../../requirements.txt), സൈൻ ഇൻ ചെയ്യുക `az login`, പകർത്തുക [`.env.example`](../../../../.env.example) ലേക്ക് `.env` repository root-ൽ. സജ്ജമാക്കുക `FOUNDRY_PROJECT_ENDPOINT` കൂടാതെ `FOUNDRY_MODEL` നിങ്ങളുടെ **പ്രോജക്റ്റ്** endpoint-ഉം **deployment name-ഉം**. നിങ്ങളുടെ identity-ക്ക് **Foundry User** ആ പ്രോജക്റ്റിലേക്കുള്ള access ആവശ്യമാണ്.

Repository root-ൽ നിന്ന്:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

നോക്കുക `Created onboarding-…, version …` തുടർന്ന് ശൂന്യമല്ലാത്ത checklist വരണം. ഈ script ഒരു തനതായ പേരുള്ള agent സൃഷ്ടിക്കുകയും, ഒരു സംഭാഷണം ആരംഭിക്കുകയും, agent-ന്റെ Responses endpoint വിളിക്കുകയും, പുറത്തുകടക്കുമ്പോൾ സംഭാഷണവും sample agent-ഉം ഇല്ലാതാക്കുകയും ചെയ്യുന്നു. SDK-യിലെ `allow_preview=True` ഇത് പ്രാപ്തമാക്കുന്നു **agent-നു മാത്രമായുള്ള client**; എന്നാൽ ഇത് Copilot harness പ്രാപ്തമാക്കുന്നില്ല. ഈ കോൾ മോഡൽ ഉപയോഗത്തിന് നിരക്ക് വരുത്തും. cleanup നടക്കുന്നതിന് മുമ്പ് process നിർത്തിയാൽ, Foundry-യിൽ അച്ചടിച്ചിരിക്കുന്ന sample agent മാത്രം ഇല്ലാതാക്കുക.

## 2. നിയന്ത്രിത Copilot harness പരീക്ഷിക്കുക (പൊതു പ്രിവ്യൂ)

ഒരു **പുതിയ agent പേര്**: ഈ പ്രിവ്യൂക്കിടെ നിലവിലുള്ള agent പതിപ്പ് മാറ്റി harness ചേർക്കാനോ നീക്കാനോ കഴിയില്ല. ആദ്യം പരിശോധിക്കുക [പിന്തുണയ്ക്കുന്ന regions-ഉം models-ഉം](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . deployment reasoning-ഉം tool calling-ഉം പിന്തുണയ്ക്കണം; സ്വന്തം മോഡൽ ഉപയോഗിക്കുന്ന deployments പിന്തുണയ്ക്കില്ല. ഈ പ്രിവ്യൂവിന് production SLA ഇല്ല.

ഒരു **നിലവിലുള്ള learning project** കൂടാതെ model deployment ഉപയോഗിക്കുക. ഇൻസ്റ്റാൾ ചെയ്യുക [azd-യും Foundry extensions-ഉം](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), സൈൻ ഇൻ ചെയ്യുക `azd auth login`, തുറക്കുക `managed-harness` ഒരു terminal-ൽ. ആ shell-നായി preview പ്രാപ്തമാക്കുക:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash-ൽ, ഉപയോഗിക്കുക `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. azd environment വ്യക്തമായി സജ്ജമാക്കുക: ഇത് repository-യിലെ Python-ിൽ നിന്ന് വേറിട്ടതാണ് `.env`. താഴെയുള്ള placeholders-ന് പകരം നിങ്ങളുടെ നിലവിലുള്ള മൂല്യങ്ങൾ നൽകുക. എങ്കിൽ `onboarding-checklist` ഇതിനകം ഉപയോഗത്തിലാണെങ്കിൽ, service-ന്റെ `name` യിലെ `azure.yaml` deployment-നു മുമ്പ് പുതുതായി ഒരു പേര് നൽകുക.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

പ്രസിദ്ധീകരിച്ച പതിപ്പ് പരിശോധിക്കുക: അതിന്റെ നിർവചനത്തിൽ ഉണ്ടായിരിക്കേണ്ടത് `kind: prompt`, `harness.type: microsoft_copilot_preview`, കൂടാതെ harness toolset-ൽ file read,/write എന്നിവ മാത്രം പ്രാപ്തമാക്കിയിരിക്കുക. ഈ ഉദാഹരണത്തിന് shell, web access, subagents, അല്ലെങ്കിൽ tool connection ആവശ്യമില്ല.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

ഫയൽ എഴുതിയെന്ന അവകാശവാദം മാത്രം നോക്കാതെ response trace-ലെ file operations പരിശോധിക്കുക. SDK output-ൽ, അവ `function_call` പോലുള്ള items ആണ് `create` ഒപ്പം `view`, ഓരോന്നിനും പിന്നാലെ ഒരു `function_call_output`. രണ്ടാമത്തെ turn-ൽ ഉപയോഗിക്കേണ്ടത് **അതേ conversation**. ആണ്. പുതിയ conversation-ന് വേറിട്ട workspace ലഭിക്കും; അതിന് ഫയൽ കാണാനാവില്ല. ഇത് സ്ഥിരമായ document storage അല്ല. SDK code-ൽ, ഓരോ request-ലും **agent-ന്റെ** Responses endpoint-ഉം വ്യക്തമായി നിർവചിച്ച conversation-ഉം ഉപയോഗിക്കുക. ഇവിടെ project-level Responses endpoint പകരം ഉപയോഗിക്കാനാവില്ല.

checklist-നെ text ആയി തിരികെ വായിക്കുന്നത് ഡൗൺലോഡ് ചെയ്യാവുന്ന ഫയൽ തിരികെ നൽകുന്നതിൽ നിന്ന് വ്യത്യസ്തമാണ്. സൃഷ്ടിച്ച ഫയലുകൾ തിരികെ നൽകാനോ Toolbox ഉപയോഗിക്കാനോ, **agent identity-ക്ക്** project-ൽ Foundry User അനുമതിയും വേണം; developer-ന് മാത്രം അത് അനുവദിച്ചാൽ മതിയാകില്ല. ഈ lab-ന് ഈ രണ്ട് കഴിവുകളിലൊന്നും ആവശ്യമില്ല.

പൂർത്തിയായാൽ, ഈ ഉദാഹരണത്തിന്റെ directory-യിൽ `azd ai agent delete` പ്രവർത്തിപ്പിക്കുക. confirmation prompt-ൽ target name പരിശോധിക്കുക; ചെയ്യരുത് **ഇല്ലാതാക്കുക** shared project അല്ലെങ്കിൽ resource group. ഒരു script-ൽ, `--no-prompt` ഇതും ആവശ്യമാണ് `--force` വ്യക്തമായ consent ആയി. കാണുക [Copilot harness ഉപയോഗിക്കുക](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) നിലവിലെ tool, file, identity, preview പരിമിതികൾക്കായി.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**അറിയിപ്പ്**:
ഈ രേഖ AI പരിഭാഷാ സേവനം [Co-op Translator](https://github.com/Azure/co-op-translator) ഉപയോഗിച്ച് പരിഭാഷപ്പെടുത്തിയതാണ്. ഞങ്ങൾ കൃത്യതയ്ക്കായി ശ്രമിക്കുന്നുവെങ്കിലും, ഓട്ടോമേറ്റഡ് പരിഭാഷകളിൽ പിഴവുകൾ അല്ലെങ്കിൽ തെറ്റായ വിവരങ്ങൾ ഉണ്ടാകാൻ സാധ്യതയുണ്ട്. അതിന്റെ സ്വാഭാവിക ഭാഷയിലുള്ള അസൽ രേഖയാണ് പ്രാമാണികമായ ഉറവിടമായി പരിഗണിക്കേണ്ടത്. നിർണായകമായ വിവരങ്ങൾക്ക്, പ്രൊഫഷണൽ മനുഷ്യ പരിഭാഷ ശുപാർശ ചെയ്യുന്നു. ഈ പരിഭാഷ ഉപയോഗിച്ച് ഉണ്ടാകുന്ന തെറ്റിദ്ധാരണകൾ അല്ലെങ്കിൽ തെറ്റായ വ്യാഖ്യാനങ്ങൾക്കായി ഞങ്ങൾ ഉത്തരവാദികളല്ല.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->