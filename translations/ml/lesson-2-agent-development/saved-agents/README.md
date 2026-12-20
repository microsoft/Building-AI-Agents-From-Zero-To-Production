# രണ്ട് Foundry prompt runtime-കൾ ഉപയോഗിച്ച് ഒരേ onboarding task പ്രവർത്തിപ്പിക്കുക

ഒരു [സംരക്ഷിച്ച prompt agent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) നിങ്ങളുടെ Foundry പ്രോജക്റ്റിൽ ഒരു പേരും പതിപ്പും ഉണ്ട്. Foundry അതിന്റെ നിർദ്ദേശങ്ങൾ പ്രവർത്തിപ്പിക്കുന്നു. Lesson 2-ലെ DevUI ഉദാഹരണത്തിൽ Python മോഡൽ കോളുകൾ ഓർക്കസ്ട്രേറ്റ് ചെയ്യുന്നതിൽ നിന്നും, കൂടാതെ [Lesson 4-ലെ ഹോസ്റ്റ് ചെയ്ത agent](../../lesson-4-agentdeployment/README.md)ൽ Foundry പ്രവർത്തിപ്പിക്കുന്നതിൽ നിന്നും ഇത് വ്യത്യസ്തമാണ് **നിങ്ങളുടെ കോഡ്**.

| ഇത് പരീക്ഷിക്കുക | എന്താണ് ശ്രദ്ധിക്കേണ്ടത് |
| --- | --- |
| [ഡിഫോൾട്ട് prompt runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | പതിപ്പുള്ള ഒരു agent ചെക്ക്‌ലിസ്റ്റ് ചോദ്യത്തിന് ഉത്തരം നൽകുന്നു. കണ്ടെയ്നറോ, കസ്റ്റം ഓർക്കസ്ട്രേഷനോ, harness ടൂളുകളോ ഇല്ല. |
| [Microsoft Copilot harness (പ്രിവ്യൂ)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | ഇത് ഇപ്പോഴും ഒരു prompt agent ആണ്. ഇതിന് ചെക്ക്‌ലിസ്റ്റ് അതിന്റെ നിയന്ത്രിത workspace-ലേക്ക് എഴുതാനും അടുത്ത turn-ൽ അത് വായിക്കാനും കഴിയും. പ്രവർത്തിപ്പിക്കാൻ Docker image-ഓ പ്രാദേശിക harness-ഓ ആവശ്യമില്ല. |

## 1. ഒരു ഡിഫോൾട്ട് prompt agent സൃഷ്ടിക്കുക

ഇൻസ്റ്റാൾ ചെയ്യുക [റൂട്ട് requirements](../../../../requirements.txt)ഉപയോഗിച്ച് സൈൻ ഇൻ ചെയ്യുക `az login`കൂടാതെ പകർത്തുക [`.env.example`](../../../../.env.example) ഇതിലേക്ക് `.env` റിപ്പോസിറ്ററിയുടെ റൂട്ട് ഡയറക്ടറിയിൽ. സജ്ജമാക്കുക `FOUNDRY_PROJECT_ENDPOINT` കൂടാതെ `FOUNDRY_MODEL` നിങ്ങളുടെ **പ്രോജക്റ്റ്** endpoint-ഉം **deployment പേരും**. നിങ്ങളുടെ ഐഡന്റിറ്റിക്ക് ആ പ്രോജക്റ്റിലേക്കുള്ള **Foundry User** അനുമതി ആവശ്യമാണ്.

റിപ്പോസിറ്ററിയുടെ റൂട്ട് ഡയറക്ടറിയിൽ നിന്ന്:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

ഇതിനായി കാത്തിരിക്കുക `Created onboarding-…, version …` ശൂന്യമല്ലാത്ത ഒരു ചെക്ക്‌ലിസ്റ്റ് അതിന് പിന്നാലെ വരും. ഈ സ്ക്രിപ്റ്റ് തനതായ പേരുള്ള ഒരു agent സൃഷ്ടിക്കുകയും, ഒരു സംഭാഷണം ആരംഭിക്കുകയും, agent-ന്റെ Responses endpoint വിളിക്കുകയും, പുറത്തുകടക്കുമ്പോൾ സംഭാഷണവും ഉദാഹരണ agent-ഉം ഇല്ലാതാക്കുകയും ചെയ്യുന്നു. SDK-യിലെ `allow_preview=True` പ്രാപ്തമാക്കുന്നത് **agent-പരിധിയിലുള്ള client-നെ**; ഇത് Copilot harness-നെ പ്രാപ്തമാക്കുന്നില്ല. ഈ കോളിന് മോഡൽ ഉപയോഗച്ചെലവ് വരും. ക്ലീൻഅപ്പ് നടക്കുന്നതിന് മുമ്പ് പ്രക്രിയ തടസ്സപ്പെട്ടാൽ, Foundry-യിൽ പ്രിന്റ് ചെയ്തിരിക്കുന്ന ഉദാഹരണ agent മാത്രം ഇല്ലാതാക്കുക.

## 2. നിയന്ത്രിത Copilot harness പരീക്ഷിക്കുക (പൊതു പ്രിവ്യൂ)

ഒരു **പുതിയ agent പേര്**: ഈ പ്രിവ്യൂ കാലയളവിൽ നിലവിലുള്ള agent പതിപ്പ് മാറ്റി harness ചേർക്കാനോ നീക്കാനോ കഴിയില്ല. ആദ്യം [പിന്തുണയ്ക്കുന്ന മേഖലകളും മോഡലുകളും](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) പരിശോധിക്കുക. deployment reasoning-ഉം tool calling-ഉം പിന്തുണയ്ക്കണം; സ്വന്തം മോഡൽ ഉപയോഗിക്കുന്ന deployment-കൾ പിന്തുണയ്ക്കുന്നില്ല. ഈ പ്രിവ്യൂവിന് production SLA ഇല്ല.

ഒരു **നിലവിലുള്ള learning project** ഉം മോഡൽ deployment-ഉം ഉപയോഗിക്കുക. ഇൻസ്റ്റാൾ ചെയ്യുക [azd-ഉം Foundry extensions-ഉം](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)ഉപയോഗിച്ച് സൈൻ ഇൻ ചെയ്യുക `azd auth login`കൂടാതെ തുറക്കുക `managed-harness` ഒരു terminal-ൽ. ആ shell-നായി പ്രിവ്യൂ പ്രവർത്തനക്ഷമമാക്കുക:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash-ൽ ഇത് ഉപയോഗിക്കുക `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. azd പരിസ്ഥിതി വ്യക്തമായി സജ്ജമാക്കുക: ഇത് റിപ്പോസിറ്ററിയുടെ Python-ിൽ നിന്ന് വേറിട്ടതാണ് `.env`താഴെയുള്ള placeholder-കൾക്ക് പകരം നിങ്ങളുടെ നിലവിലുള്ള മൂല്യങ്ങൾ നൽകുക. എങ്കിൽ `onboarding-checklist` ഇതിനകം ഉപയോഗത്തിലാണെങ്കിൽ, service-ന്റെ `name` ഇതിലെ `azure.yaml` deployment-ന് മുമ്പ് പുതിയൊരു പേരാക്കി മാറ്റുക.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

പ്രസിദ്ധീകരിച്ച പതിപ്പ് പരിശോധിക്കുക: അതിന്റെ നിർവചനത്തിൽ ഉണ്ടായിരിക്കേണ്ടത് `kind: prompt`, `harness.type: microsoft_copilot_preview`കൂടാതെ harness toolset-ൽ ഫയൽ വായിക്കൽ മാത്രം/എഴുത്ത് പ്രവർത്തനക്ഷമമാക്കിയിരിക്കണം. ഈ ഉദാഹരണത്തിന് shell, വെബ് ആക്‌സസ്, subagent-കൾ, അല്ലെങ്കിൽ tool connection എന്നിവ ആവശ്യമില്ല.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

ഫയൽ എഴുതിയെന്ന അവകാശവാദം മാത്രം നോക്കാതെ, response trace-ലെ file operation-കൾ പരിശോധിക്കുക. SDK ഔട്ട്പുട്ടിൽ അവ `function_call` ഇതുപോലുള്ള `create` യും `view`യും ആയിരിക്കും; ഓരോന്നിനും പിന്നാലെ ഒരു `function_call_output`ഉണ്ടായിരിക്കും. രണ്ടാമത്തെ turn-ൽ ഉപയോഗിക്കേണ്ടത് **അതേ സംഭാഷണമാണ്**. പുതിയൊരു സംഭാഷണത്തിന് വേറിട്ട workspace ആയിരിക്കും, അതിനാൽ അതിന് ഫയൽ കാണാൻ കഴിയില്ല; ഇത് ദീർഘകാലത്തേക്ക് നിലനിൽക്കുന്ന document storage അല്ല. SDK code-ൽ ഓരോ request-ലും വ്യക്തമായി ഒരു conversation നൽകി **agent-ന്റെ** Responses endpoint ഉപയോഗിക്കുക. ഇവിടെ project-level Responses endpoint പകരം ഉപയോഗിക്കാനാവില്ല.

ചെക്ക്‌ലിസ്റ്റ് തിരികെ text ആയി വായിക്കുന്നത്, ഡൗൺലോഡ് ചെയ്യാവുന്ന ഫയൽ നൽകുന്നതിൽ നിന്ന് വ്യത്യസ്തമാണ്. സൃഷ്ടിച്ച ഫയലുകൾ തിരികെ നൽകാനോ Toolbox ഉപയോഗിക്കാനോ, **agent ഐഡന്റിറ്റിക്കും** പ്രോജക്റ്റിൽ Foundry User അനുമതി വേണം; അത് developer-ന് മാത്രം നൽകിയാൽ മതിയാകില്ല. ഈ ലാബിന് ഈ കഴിവുകളിൽ ഒന്നും ആവശ്യമില്ല.

പൂർത്തിയാകുമ്പോൾ, ഈ ഉദാഹരണത്തിന്റെ ഡയറക്ടറിയിൽ `azd ai agent delete` പ്രവർത്തിപ്പിക്കുക. സ്ഥിരീകരണ പ്രോംപ്റ്റിൽ ലക്ഷ്യനാമം പരിശോധിക്കുക; **ചെയ്യരുത്** പങ്കിട്ട പ്രോജക്റ്റോ resource group-ഓ ഇല്ലാതാക്കുക. ഒരു സ്ക്രിപ്റ്റിൽ, `--no-prompt` ഇതിനും ആവശ്യമാണ് `--force` വ്യക്തമായ സമ്മതമായി. കാണുക [Copilot harness ഉപയോഗിക്കുക](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) നിലവിലെ tool, ഫയൽ, ഐഡന്റിറ്റി, പ്രിവ്യൂ പരിധികൾക്കായി.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**അറിയിപ്പ്**:
ഈ രേഖ AI പരിഭാഷാ സേവനം [Co-op Translator](https://github.com/Azure/co-op-translator) ഉപയോഗിച്ച് പരിഭാഷപ്പെടുത്തിയതാണ്. ഞങ്ങൾ കൃത്യതയ്ക്കായി ശ്രമിക്കുന്നുവെങ്കിലും, ഓട്ടോമേറ്റഡ് പരിഭാഷകളിൽ പിഴവുകൾ അല്ലെങ്കിൽ തെറ്റായ വിവരങ്ങൾ ഉണ്ടാകാൻ സാധ്യതയുണ്ട്. അതിന്റെ സ്വാഭാവിക ഭാഷയിലുള്ള അസൽ രേഖയാണ് പ്രാമാണികമായ ഉറവിടമായി പരിഗണിക്കേണ്ടത്. നിർണായകമായ വിവരങ്ങൾക്ക്, പ്രൊഫഷണൽ മനുഷ്യ പരിഭാഷ ശുപാർശ ചെയ്യുന്നു. ഈ പരിഭാഷ ഉപയോഗിച്ച് ഉണ്ടാകുന്ന തെറ്റിദ്ധാരണകൾ അല്ലെങ്കിൽ തെറ്റായ വ്യാഖ്യാനങ്ങൾക്കായി ഞങ്ങൾ ഉത്തരവാദികളല്ല.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->