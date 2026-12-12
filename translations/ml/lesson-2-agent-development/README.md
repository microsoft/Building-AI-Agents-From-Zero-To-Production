# പാഠം 2: ഏജന്റ് വികസനം

പാഠം 1-ൽ നിങ്ങൾ ഓൺബോർഡിംഗ് ചോദ്യങ്ങളെ ടൂളുകളുമായി ബന്ധപ്പെടുത്തി. ഇവിടെ നിങ്ങൾ ആദ്യത്തെ ലോക്കൽ ഏജന്റ് കോൺഫിഗർ ചെയ്യുകയും, ജീവനക്കാരുടെ ഡയറക്ടറിയിലെ വിവരങ്ങളുമായി ഒരു ഉത്തരം പരിശോധിക്കുകയും, ഒരു കോഓർഡിനേറ്റർ അഭ്യർത്ഥന ഒരു സ്പെഷ്യലിസ്റ്റിന് കൈമാറുന്നത് കാണുകയും ചെയ്യും.

## ടൂളുകളും സജ്ജീകരണ നിർദ്ദേശങ്ങളും

### Microsoft Foundry

സാമ്പിളുകൾ നിങ്ങളുടെ Python പ്രോസസിൽ പ്രവർത്തിക്കുകയും [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) മോഡൽ ഇൻഫറൻസിനും ഹോസ്റ്റ് ചെയ്ത ടൂളുകൾക്കും ഉപയോഗിക്കുകയും ചെയ്യുന്നു. അവയുടെ DevUI തുറക്കുന്നത് ഒരു ഏജന്റിനെ ഡിപ്ലോയ് ചെയ്യുന്നില്ല. സന്ദേശങ്ങൾ അയയ്ക്കുന്നതിനും ഫയലുകൾ സൂക്ഷിക്കുന്നതിനും നിരക്കുകൾ ഈടാക്കിയേക്കാം.

### OpenAI മോഡലുകൾ

ഈ കോഴ്‌സിലെ ഏജന്റ് കോഡ് സാമ്പിളുകൾ OpenAI മോഡലുകൾ ഉപയോഗിക്കുന്നതിനായി സജ്ജമാക്കിയിരിക്കുന്നത് [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

പിന്തുടരുക [Microsoft Foundry റിസോഴ്‌സുകൾ സജ്ജമാക്കുക](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) ഡിപ്ലോയ് ചെയ്യാൻ `gpt-5.1` ചാറ്റിനായി. കോഡിംഗ് അഭ്യർത്ഥനകൾക്കായി, അതേ പ്രോജക്റ്റിൽ `gpt-5-codex` യും ഡിപ്ലോയ് ചെയ്യുക. രേഖപ്പെടുത്തുക **ഡിപ്ലോയ്‌മെന്റ് പേരുകൾ**, അവ മോഡൽ പേരുകളായിരിക്കണമെന്നില്ല.

### Microsoft Agent Framework

നേരത്തെ സൂചിപ്പിച്ചതുപോലെ, ഞങ്ങൾ ഉപയോഗിക്കുന്നത് [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) ഞങ്ങളുടെ AI ഏജന്റുകൾ സൃഷ്ടിക്കാനും ക്രമീകരിക്കാനും ആണ്.

റിപ്പോസിറ്ററിയുടെ റൂട്ട് ഡയറക്ടറിയിൽ നിന്ന്, ഒരു വിർച്വൽ എൻവയൺമെന്റ് സൃഷ്ടിക്കുക; അതിന് **Python 3.12 അല്ലെങ്കിൽ അതിന് ശേഷമുള്ള പതിപ്പ്** ഉണ്ടായിരിക്കണം; തുടർന്ന് അത് സജീവമാക്കുക. പിന്നെ കോഴ്‌സിനായി നിശ്ചയിച്ച പാക്കേജുകൾ ഇൻസ്റ്റാൾ ചെയ്യുക:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure-ൽ പ്രാമാണീകരിക്കുക

ഏജന്റുകൾ Azure CLI ക്രെഡൻഷ്യലുകൾ ഉപയോഗിച്ച് Microsoft Foundry-യിൽ പ്രാമാണീകരിക്കുന്നു
(`AzureCliCredential`)അതിനാൽ ഏതെങ്കിലും സാമ്പിൾ പ്രവർത്തിപ്പിക്കുന്നതിന് മുമ്പ് സൈൻ ഇൻ ചെയ്യണം:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

നിങ്ങളുടെ അക്കൗണ്ടിന് Foundry പ്രോജക്റ്റിൽ **Foundry User** റോൾ ഉണ്ടെന്ന് ഉറപ്പാക്കുക; അപ്പോൾ അതിന് ഏജന്റുകൾ നിർമ്മിക്കാനും
പരിശോധിക്കാനും കഴിയും. ഈ റോളിന്റെ പഴയ പേര് **Azure AI User**; ആയിരുന്നു; അതിന്റെ റോൾ ഐഡിയും അടിസ്ഥാന
അനുമതികളും മാറ്റമില്ല. പേരുമാറ്റം നടപ്പിലാക്കുന്ന ഘട്ടത്തിൽ പോർട്ടൽ ഇപ്പോഴും പഴയ പേര് കാണിക്കുന്നുവെങ്കിൽ കാണുക [Foundry-യിലെ റോൾ അടിസ്ഥാനമാക്കിയുള്ള ആക്സസ് നിയന്ത്രണം](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
അത്.

### .env വേരിയബിളുകൾ സജ്ജമാക്കുക

ഈ കോഴ്‌സിലെ കോഡ് സാമ്പിളുകൾ പ്രവർത്തിപ്പിക്കാൻ, ഈ പ്രോജക്റ്റിന്റെ റൂട്ട് ഡയറക്ടറിയിൽ ഒരു `.env` ഫയൽ 

സൃഷ്ടിക്കേണ്ടതുണ്ട്. ഇത് എളുപ്പമാക്കാൻ, നൽകിയിരിക്കുന്ന `.env.example` ഫയൽ പകർത്താം:

```bash
cp .env.example .env
``` 

ഈ ഡിപ്ലോയ്‌മെന്റ് ക്രമീകരണങ്ങൾ പൂരിപ്പിക്കുക:

| വേരിയബിൾ | ഇത് എന്താണ് | എവിടെ കണ്ടെത്താം |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | നിങ്ങളുടെ Foundry **പ്രോജക്റ്റിന്റെ** എൻഡ്‌പോയിന്റ്; അവസാനം `/api/projects/<project>` | Foundry പോർട്ടൽ → നിങ്ങളുടെ പ്രോജക്റ്റ് → **അവലോകനം** → *എൻഡ്‌പോയിന്റുകൾ* |
| `FOUNDRY_MODEL` | നിങ്ങളുടെ ഏജന്റുകൾ പ്രവർത്തിക്കുന്ന മോഡൽ ഡിപ്ലോയ്‌മെന്റിന്റെ പേര് (ഉദാഹരണത്തിന് `gpt-5.1`) | Foundry പോർട്ടൽ → **മോഡലുകളും എൻഡ്‌പോയിന്റുകളും** |
| `FOUNDRY_CODING_MODEL` | കോഡിംഗിനായി ഉപയോഗിക്കുന്ന ഡിപ്ലോയ്‌മെന്റ് (സ്ഥിരസ്ഥിതിയായി `gpt-5-codex`) | അതേ പ്രോജക്റ്റ് → **മോഡലുകളും എൻഡ്‌പോയിന്റുകളും** |

### ജീവനക്കാരുടെ വെക്ടർ സ്റ്റോർ സൃഷ്ടിക്കുക

ജീവനക്കാരുടെ ഏജന്റും ഹാൻഡ്ഓഫ് വർക്ക്‌ഫ്ലോയും പാഠം 3-ലെ തിരയലും, ഇവിടെ സൂക്ഷിച്ചിരിക്കുന്ന ജീവനക്കാരുടെ ഡയറക്ടറി ഉപയോഗിക്കുന്നു:
Microsoft Foundry **വെക്ടർ സ്റ്റോറിൽ**. ഇത് ഒരിക്കൽ സൃഷ്ടിച്ച്, കാണിക്കുന്ന ഐഡി നിങ്ങളുടെ `.env`
ലേക്ക് പകർത്തുക `VECTOR_STORE_ID` (റിപ്പോസിറ്ററിയുടെ റൂട്ട് ഡയറക്ടറിയിൽ നിന്ന് പ്രവർത്തിപ്പിക്കുക, അങ്ങനെ അതിന് നിങ്ങളുടെ `.env`):

```bash
python setup_vector_store.py
```

രണ്ട് സജ്ജീകരണ എൻട്രി പോയിന്റുകളും ഒരേ [`data/employees.md`](../data/employees.md) പുതിയ സ്റ്റോറിലേക്ക് അപ്‌ലോഡ് ചെയ്യുന്നു; ഒന്ന് മാത്രം പ്രവർത്തിപ്പിക്കുക. സ്വന്തമായ സ്റ്റോറേജ് അക്കൗണ്ട് ഉപയോഗിക്കുന്നുവെങ്കിൽ, പരിശോധിക്കുക [ഫയൽ തിരയൽ അനുമതികൾ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)ഇതിൽ ഉൾപ്പെടെ **Storage Blob Data Contributor** അപ്‌ലോഡുകൾക്കായി.

### ഒരു സാമ്പിൾ പ്രവർത്തിപ്പിക്കുക

ഓരോ ഏജന്റും സ്വന്തമായി ലോക്കൽ DevUI പ്രവർത്തിപ്പിക്കുന്നു. ഉദാഹരണത്തിന്:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

തുറക്കുക `http://localhost:8090`. DevUI ഒരു ബെയറർ ടോക്കൺ ആവശ്യപ്പെട്ടാൽ, നിങ്ങളുടെ Azure അല്ലെങ്കിൽ GitHub ക്രെഡൻഷ്യലുകൾക്കു പകരം ടെർമിനലിൽ നിന്നുള്ള **ലോക്കൽ DevUI ടോക്കൺ** ഒട്ടിക്കുക. “AI Engineering Team-നെ ആര് മാനേജ് ചെയ്യുന്നു?” എന്ന് ചോദിച്ച് ഉത്തരം പരിശോധിക്കുക [`data/employees.md`](../data/employees.md)എന്നതുമായി താരതമ്യം ചെയ്ത്. Ctrl+C ഉപയോഗിച്ച് സെർവർ നിർത്തുക. പാഠം 3-നായി വെക്ടർ സ്റ്റോർ വീണ്ടും ഉപയോഗിക്കുക; കോഴ്‌സ് പൂർത്തിയാകുമ്പോൾ അതും അപ്‌ലോഡ് ചെയ്ത ഫയലും പ്രോജക്റ്റിൽ നിന്ന് നീക്കം ചെയ്യുക.

## ഈ പാഠത്തിലെ ഏജന്റുകൾ

ഓരോ സാമ്പിളും Microsoft Agent Framework ഉപയോഗിച്ച് നിർമ്മിച്ച സ്വതന്ത്ര ഏജന്റാണ്. ഇവ ഒരുമിച്ച്
നിങ്ങൾ രൂപകൽപ്പന ചെയ്ത സാഹചര്യങ്ങൾ നടപ്പിലാക്കുന്നു [പാഠം 1](../lesson-1-agent-design/README.md):

| സാമ്പിൾ | പാഠം 1-ലെ സാഹചര്യം | ഉപയോഗിച്ച ടൂൾ | പോർട്ട് |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | സാഹചര്യം 1 — ജീവനക്കാരെ തിരയൽ | Foundry-യിൽ ഹോസ്റ്റ് ചെയ്ത **ഫയൽ തിരയൽ** വെക്ടർ സ്റ്റോറിലെ | 8090 |
| `task-recommendation-agent.py` | സാഹചര്യം 2 — ചുമതല ശുപാർശ | **GitHub MCP** സെർവർ (ഹോസ്റ്റ് ചെയ്ത MCP ടൂൾ) | 8095 |
| `azure-learning-agent.py` | സാഹചര്യം 3 — കോഡ് അസിസ്റ്റന്റ് (ഗവേഷണം) | **Microsoft Learn MCP** സെർവർ (ഹോസ്റ്റ് ചെയ്ത MCP ടൂൾ) | 8092 |
| `coding-agent.py` | സാഹചര്യം 3 — കോഡ് അസിസ്റ്റന്റ് (കോഡ്) | കോഡിംഗ് മോഡൽ നേരിട്ട്; Code Interpreter ടൂൾ ഇല്ല | 8093 |
| `learning-recommendation-agent.py` | സഹായി ഏജന്റ് | Learn MCP + യുക്തിചിന്ത | 8091 |
| `agent-orchestration.py` | ആളുകൾ, പഠനം, കോഡിംഗ് എന്നിവയെക്കുറിച്ചുള്ള ചോദ്യങ്ങൾ വഴിതിരിച്ചുവിടുന്നു (GitHub-നെ വിളിക്കുന്നില്ല) | മൾട്ടി-ഏജന്റ് **ഹാൻഡ്ഓഫ്** ഓർക്കസ്‌ട്രേഷൻ | 8094 |

ഹാൻഡ്ഓഫ് പരീക്ഷിക്കാൻ, ആരംഭിക്കുക `python lesson-2-agent-development/agent-orchestration.py` പോർട്ട് 8094 തുറക്കുക. “HTTP ട്രിഗർ ഉപയോഗിക്കുന്ന Azure Function-ന്റെ Python ഉദാഹരണം കാണിക്കൂ” എന്ന് ചോദിക്കുക. ഡോക്യുമെന്റേഷനായി പഠന ഏജന്റിലേക്കും തുടർന്ന് കോഡ് സ്നിപ്പറ്റിനായി കോഡിംഗ് ഏജന്റിലേക്കും അഭ്യർത്ഥന കൈമാറുന്നതായി ശ്രദ്ധിക്കുക. സൃഷ്ടിച്ച കോഡ് സ്വയം പ്രവർത്തിപ്പിക്കുന്നതിന് മുമ്പ് പരിശോധിക്കുക.

> **Task Recommendation Agent-നെക്കുറിച്ചുള്ള കുറിപ്പ്.** `task-recommendation-agent.py` ഒരു
> `GITHUB_PERSONAL_ACCESS_TOKEN` നിങ്ങളുടെ `.env` (ഇവിടെ ഒന്ന് സൃഷ്ടിക്കുക
> <https://github.com/settings/personal-access-tokens/new>). ഇത് ഡെവലപ്പറുടെ സമീപകാല
> GitHub കമ്മിറ്റുകളും നിങ്ങൾ വ്യക്തമാക്കുന്ന റിപ്പോസിറ്ററിയിലെ തുറന്ന ഇഷ്യൂകളും വായിക്കുന്നു. സൂക്ഷ്മാനുമതികളുള്ള, ചുരുങ്ങിയ കാലാവധിയുള്ള
> ടോക്കൺ ഉപയോഗിക്കുക; വായനയ്ക്ക് മാത്രം **ഉള്ളടക്കങ്ങൾ** കൂടാതെ **ഇഷ്യൂകൾ** ആവശ്യമായ റിപ്പോസിറ്ററികൾക്ക് മാത്രം ആക്സസ് നൽകുക.
> ഏജന്റ് ടോക്കൺ Foundry വഴി GitHub-ലേക്ക് കൈമാറുന്നു. അത് DevUI-യിൽ ഒട്ടിക്കരുത്.

ഈ ഇൻ-പ്രോസസ് ഏജന്റുകളെ Foundry-യിലെ പതിപ്പുകളുള്ള റിസോഴ്‌സുമായി താരതമ്യം ചെയ്യാൻ, തുടരുക [സംരക്ഷിച്ച പ്രോംപ്റ്റ് ഏജന്റിന്റെയും Microsoft Copilot harness-ന്റെയും ഉദാഹരണങ്ങളിലേക്ക്](./saved-agents/README.md). ടൈപ്പ് ചെയ്യുന്നതിനു പകരം ഉപയോക്താവിന് ഒരു ഏജന്റിനോട് സംസാരിക്കാനാകാൻ, കാണുക [പാഠം 11: വോയ്സ് ഏജന്റുകൾ](../lesson-11-voice-agents/README.md).

## വിഭവങ്ങൾ

- [Foundry Agent Service-ന്റെ അവലോകനം](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service-ലെ പ്രോംപ്റ്റ് ഏജന്റുകൾ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [പ്രോംപ്റ്റ് ഏജന്റുകൾക്കൊപ്പം Microsoft Copilot harness ഉപയോഗിക്കുക (പ്രിവ്യൂ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness പ്രഖ്യാപനവും ഹോസ്റ്റ് ചെയ്ത ഏജന്റിന്റെ പ്രതിരോധശേഷിയും](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio-യിലെ Microsoft Copilot harness നൽകുന്ന ഏജന്റുകൾ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot-നുള്ള ഡിക്ലറേറ്റീവ്, കസ്റ്റം എഞ്ചിൻ ഏജന്റുകൾ താരതമ്യം ചെയ്യുക](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service-ുമായുള്ള Microsoft Agent Framework സംയോജനം](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry-യിലെ റോൾ അടിസ്ഥാനമാക്കിയുള്ള ആക്സസ് നിയന്ത്രണം](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**അറിയിപ്പ്**:
ഈ രേഖ AI പരിഭാഷാ സേവനം [Co-op Translator](https://github.com/Azure/co-op-translator) ഉപയോഗിച്ച് പരിഭാഷപ്പെടുത്തിയതാണ്. ഞങ്ങൾ കൃത്യതയ്ക്കായി ശ്രമിക്കുന്നുവെങ്കിലും, ഓട്ടോമേറ്റഡ് പരിഭാഷകളിൽ പിഴവുകൾ അല്ലെങ്കിൽ തെറ്റായ വിവരങ്ങൾ ഉണ്ടാകാൻ സാധ്യതയുണ്ട്. അതിന്റെ സ്വാഭാവിക ഭാഷയിലുള്ള അസൽ രേഖയാണ് പ്രാമാണികമായ ഉറവിടമായി പരിഗണിക്കേണ്ടത്. നിർണായകമായ വിവരങ്ങൾക്ക്, പ്രൊഫഷണൽ മനുഷ്യ പരിഭാഷ ശുപാർശ ചെയ്യുന്നു. ഈ പരിഭാഷ ഉപയോഗിച്ച് ഉണ്ടാകുന്ന തെറ്റിദ്ധാരണകൾ അല്ലെങ്കിൽ തെറ്റായ വ്യാഖ്യാനങ്ങൾക്കായി ഞങ്ങൾ ഉത്തരവാദികളല്ല.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->