# പാഠം 2: ഏജന്റ് വികസനം

പാഠം 1-ൽ, ഓൺബോർഡിംഗ് ചോദ്യങ്ങളെ ഉപകരണങ്ങളുമായി ബന്ധപ്പെടുത്തി. ഇവിടെ നിങ്ങളുടെ ആദ്യത്തെ പ്രാദേശിക ഏജന്റിനെ ക്രമീകരിക്കുകയും ജീവനക്കാരുടെ ഡയറക്ടറിയിലെ വിവരങ്ങളുമായി ഒരു മറുപടി പരിശോധിക്കുകയും ഒരു കോർഡിനേറ്റർ അഭ്യർത്ഥനയെ വിദഗ്ധ ഏജന്റിന് കൈമാറുന്നത് കാണുകയും ചെയ്യും.

## ഉപകരണങ്ങളും സജ്ജീകരണ നിർദ്ദേശങ്ങളും

### Microsoft Foundry

സാമ്പിളുകൾ നിങ്ങളുടെ Python പ്രക്രിയയിൽ പ്രവർത്തിക്കുകയും [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) മോഡൽ ഇൻഫറൻസിനും ഹോസ്റ്റ് ചെയ്ത ഉപകരണങ്ങൾക്കുമായി ഉപയോഗിക്കുകയും ചെയ്യുന്നു. അവയുടെ DevUI തുറക്കുന്നത് ഒരു ഏജന്റിനെ വിന്യസിക്കുന്നില്ല. സന്ദേശങ്ങൾ അയയ്ക്കുന്നതിനും ഫയലുകൾ സംഭരിക്കുന്നതിനും നിരക്കുകൾ ബാധകമായേക്കാം.

### OpenAI മോഡലുകൾ

ഈ കോഴ്‌സിലെ ഏജന്റ് കോഡ് സാമ്പിളുകൾ OpenAI മോഡലുകൾ ഉപയോഗിക്കുന്നതിനായി ക്രമീകരിച്ചിരിക്കുന്നത് [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

പിന്തുടരുക [Microsoft Foundry ഉറവിടങ്ങൾ സജ്ജീകരിക്കുക](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) വിന്യസിക്കാൻ `gpt-5.1` ചാറ്റിനായി. കോഡിങ് അഭ്യർത്ഥനകൾക്കായി, ഇതും വിന്യസിക്കുക `gpt-5-codex` അതേ പ്രോജക്റ്റിൽ. രേഖപ്പെടുത്തുക **വിന്യാസ പേരുകൾ**, മോഡൽ പേരുകളുമായി ഇവ പൊരുത്തപ്പെടണമെന്നില്ല.

### Microsoft Agent Framework

നേരത്തെ പറഞ്ഞതുപോലെ, ഞങ്ങൾ ഉപയോഗിക്കുന്നത് [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) ഞങ്ങളുടെ AI ഏജന്റുകൾ സൃഷ്ടിക്കാനും ക്രമീകരിക്കാനും.

റിപ്പോസിറ്ററിയുടെ റൂട്ടിൽ നിന്ന്, ഇതുപയോഗിച്ച് ഒരു വെർച്വൽ എൻവയോൺമെന്റ് സൃഷ്ടിക്കുക **Python 3.12 അല്ലെങ്കിൽ അതിനുശേഷമുള്ള പതിപ്പ്** അത് സജീവമാക്കുക. തുടർന്ന് കോഴ്‌സിനായി നിശ്ചയിച്ച പാക്കേജുകൾ ഇൻസ്റ്റാൾ ചെയ്യുക:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure-ൽ പ്രാമാണീകരിക്കുക

Azure CLI ക്രെഡൻഷ്യലുകൾ ഉപയോഗിച്ചാണ് ഏജന്റുകൾ Microsoft Foundry-യിൽ പ്രാമാണീകരിക്കുന്നത്
(`AzureCliCredential`)അതിനാൽ ഏതെങ്കിലും സാമ്പിൾ പ്രവർത്തിപ്പിക്കുന്നതിന് മുമ്പ് സൈൻ ഇൻ ചെയ്യണം:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

നിങ്ങളുടെ അക്കൗണ്ടിന് **Foundry User** പങ്ക് Foundry പ്രോജക്റ്റിൽ നൽകിയിട്ടുണ്ടെന്ന് ഉറപ്പാക്കുക; ഇതുവഴി അതിന് ഏജന്റുകൾ നിർമ്മിക്കാനും
പരിശോധിക്കാനും കഴിയും. ഈ പങ്കിനെ മുമ്പ് **Azure AI User**; എന്നാണ് വിളിച്ചിരുന്നത്; അതിന്റെ റോൾ ഐഡിയും പ്രധാന
അനുമതികളും മാറ്റമില്ലാതെ തുടരുന്നു. കാണുക [Foundry-യിലെ റോൾ അടിസ്ഥാനമാക്കിയുള്ള ആക്സസ് നിയന്ത്രണം](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
പേരുമാറ്റം നടപ്പാക്കുന്ന കാലയളവിൽ പോർട്ടൽ പഴയ പേര് കാണിക്കുന്നുണ്ടെങ്കിൽ.

### .env വേരിയബിളുകൾ സജ്ജീകരിക്കുക

ഈ കോഴ്‌സിലെ കോഡ് സാമ്പിളുകൾ പ്രവർത്തിപ്പിക്കാൻ, ഈ പ്രോജക്റ്റിന്റെ റൂട്ട് ഡയറക്ടറിയിൽ ഒരു `.env` ഫയൽ സൃഷ്ടിക്കേണ്ടതുണ്ട്. 

എളുപ്പത്തിനായി, നൽകിയിരിക്കുന്ന `.env.example` ഫയൽ പകർത്താം:

```bash
cp .env.example .env
``` 

ഈ വിന്യാസ ക്രമീകരണങ്ങൾ പൂരിപ്പിക്കുക:

| വേരിയബിൾ | അതിന്റെ അർത്ഥം | എവിടെ കണ്ടെത്താം |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | നിങ്ങളുടെ Foundry **പ്രോജക്റ്റിന്റെ** അവസാനം endpoint ഉള്ള `/api/projects/<project>` | Foundry പോർട്ടൽ → നിങ്ങളുടെ പ്രോജക്റ്റ് → **അവലോകനം** → *Endpoints* |
| `FOUNDRY_MODEL` | നിങ്ങളുടെ ഏജന്റുകൾ പ്രവർത്തിക്കുന്ന മോഡൽ വിന്യാസത്തിന്റെ പേര് (ഉദാഹരണത്തിന് `gpt-5.1`) | Foundry പോർട്ടൽ → **Models + endpoints** |
| `FOUNDRY_CODING_MODEL` | കോഡിങ്ങിനായി ഉപയോഗിക്കുന്ന വിന്യാസം (സ്വതവേ `gpt-5-codex`) | അതേ പ്രോജക്റ്റ് → **Models + endpoints** |

### ജീവനക്കാരുടെ വെക്റ്റർ സ്റ്റോർ സൃഷ്ടിക്കുക

ജീവനക്കാരുടെ ഏജന്റും കൈമാറ്റ പ്രവർത്തനക്രമവും പാഠം 3-ഉം, ഒരു
Microsoft Foundry **വെക്റ്റർ സ്റ്റോറിൽ സൂക്ഷിച്ചിരിക്കുന്ന**. ജീവനക്കാരുടെ ഡയറക്ടറി തിരയുന്നു. ഇത് ഒരിക്കൽ സൃഷ്ടിച്ച് അതിൽ കാണിക്കുന്ന ഐഡി നിങ്ങളുടെ `.env`
ഇതിലേക്ക് `VECTOR_STORE_ID` (റിപ്പോസിറ്ററിയുടെ റൂട്ടിൽ നിന്ന് പ്രവർത്തിപ്പിക്കുക; അങ്ങനെ അതിന് നിങ്ങളുടെ `.env`):

```bash
python setup_vector_store.py
```

രണ്ട് സജ്ജീകരണ എൻട്രി പോയിന്റുകളും ഒരേ [`data/employees.md`](../data/employees.md) ഒരു പുതിയ സ്റ്റോറിലേക്ക് അപ്‌ലോഡ് ചെയ്യുന്നു; ഇവയിൽ ഒന്ന് മാത്രം പ്രവർത്തിപ്പിക്കുക. നിങ്ങളുടെ സ്വന്തം സ്റ്റോറേജ് അക്കൗണ്ട് ഉപയോഗിക്കുന്നുവെങ്കിൽ, പരിശോധിക്കുക [ഫയൽ തിരയലിനുള്ള അനുമതികൾ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)ഇവയും ഉൾപ്പെടെ **Storage Blob Data Contributor** അപ്‌ലോഡുകൾക്കായി.

### ഒരു സാമ്പിൾ പ്രവർത്തിപ്പിക്കുക

ഓരോ ഏജന്റും അതിന്റേതായ പ്രാദേശിക DevUI പ്രവർത്തിപ്പിക്കുന്നു. ഉദാഹരണത്തിന്:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

തുറക്കുക `http://localhost:8090`. DevUI ഒരു bearer token ചോദിച്ചാൽ, ടെർമിനലിൽ നിന്നുള്ള **പ്രാദേശിക DevUI token** പേസ്റ്റ് ചെയ്യുക; നിങ്ങളുടെ Azure അല്ലെങ്കിൽ GitHub ക്രെഡൻഷ്യലുകൾ ഉപയോഗിക്കരുത്. “ആരാണ് AI Engineering Team-നെ നിയന്ത്രിക്കുന്നത്?” എന്ന് ചോദിച്ച് മറുപടി [`data/employees.md`](../data/employees.md)യുമായി താരതമ്യം ചെയ്ത് പരിശോധിക്കുക. Ctrl+C ഉപയോഗിച്ച് സെർവർ നിർത്തുക. പാഠം 3-ന് ഈ വെക്റ്റർ സ്റ്റോർ വീണ്ടും ഉപയോഗിക്കുക; കോഴ്‌സ് പൂർത്തിയാകുമ്പോൾ അത് നീക്കം ചെയ്യുകയും പ്രോജക്റ്റിൽ നിന്ന് അപ്‌ലോഡ് ചെയ്ത ഫയൽ നീക്കം ചെയ്യുകയും ചെയ്യുക.

## ഈ പാഠത്തിലെ ഏജന്റുകൾ

ഓരോ സാമ്പിളും Microsoft Agent Framework ഉപയോഗിച്ച് നിർമ്മിച്ച സ്വതന്ത്ര ഏജന്റാണ്. ഇവ ഒരുമിച്ച്
നിങ്ങൾ രൂപകൽപ്പന ചെയ്ത സാഹചര്യങ്ങൾ [പാഠം 1-ൽ](../lesson-1-agent-design/README.md):

| സാമ്പിൾ | പാഠം 1-ലെ സാഹചര്യം | ഉപയോഗിച്ച ഉപകരണം | പോർട്ട് |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | സാഹചര്യം 1 — ജീവനക്കാരെ തിരയൽ | Foundry-യിൽ ഹോസ്റ്റ് ചെയ്ത **ഫയൽ തിരയൽ** ഒരു വെക്റ്റർ സ്റ്റോറിൽ | 8090 |
| `task-recommendation-agent.py` | സാഹചര്യം 2 — ടാസ്‌ക് ശുപാർശ | **GitHub MCP** സെർവർ (ഹോസ്റ്റ് ചെയ്ത MCP ഉപകരണം) | 8095 |
| `azure-learning-agent.py` | സാഹചര്യം 3 — കോഡ് അസിസ്റ്റന്റ് (ഗവേഷണം) | **Microsoft Learn MCP** സെർവർ (ഹോസ്റ്റ് ചെയ്ത MCP ഉപകരണം) | 8092 |
| `coding-agent.py` | സാഹചര്യം 3 — കോഡ് അസിസ്റ്റന്റ് (കോഡ്) | കോഡിങ് മോഡൽ നേരിട്ട്; Code Interpreter ഉപകരണം ഇല്ല | 8093 |
| `learning-recommendation-agent.py` | പിന്തുണയ്ക്കുന്ന ഏജന്റ് | Learn MCP + യുക്തിവിചാരം | 8091 |
| `agent-orchestration.py` | ആളുകളെക്കുറിച്ചും പഠനത്തെക്കുറിച്ചും കോഡിങ്ങിനെക്കുറിച്ചുമുള്ള ചോദ്യങ്ങൾ വഴിതിരിച്ചുവിടുന്നു (GitHub-നെ വിളിക്കുന്നില്ല) | മൾട്ടി-ഏജന്റ് **കൈമാറ്റ** ക്രമീകരണം | 8094 |

കൈമാറ്റം പരീക്ഷിക്കാൻ, ആരംഭിക്കുക `python lesson-2-agent-development/agent-orchestration.py` 8094-ാം പോർട്ട് തുറക്കുക. “HTTP-ട്രിഗർ ചെയ്യുന്ന Azure Function-ന്റെ ഒരു Python ഉദാഹരണം കാണിക്കൂ” എന്ന് ചോദിക്കുക. ഡോക്യുമെന്റേഷനായി അഭ്യർത്ഥന പഠന ഏജന്റിന് കൈമാറുന്നതും തുടർന്ന് ഒരു കോഡ് ഭാഗത്തിനായി കോഡിങ് ഏജന്റിന് കൈമാറുന്നതും ശ്രദ്ധിക്കുക. സൃഷ്ടിച്ച കോഡ് സ്വയം പ്രവർത്തിപ്പിക്കുന്നതിന് മുമ്പ് പരിശോധിക്കുക.

> **ടാസ്‌ക് ശുപാർശ ഏജന്റിനെക്കുറിച്ചുള്ള കുറിപ്പ്.** `task-recommendation-agent.py` ആവശ്യമാണ്
> `GITHUB_PERSONAL_ACCESS_TOKEN` നിങ്ങളുടെ `.env` (ഇവിടെ ഒന്ന് സൃഷ്ടിക്കുക
> <https://github.com/settings/personal-access-tokens/new>). ഇത് ഒരു ഡെവലപ്പറുടെ സമീപകാല
> കമ്മിറ്റുകളും നിങ്ങൾ വ്യക്തമാക്കുന്ന റിപ്പോസിറ്ററിയിലെ തുറന്ന ഇഷ്യൂകളും വായിക്കുന്നു. വായിക്കാൻ മാത്രമുള്ള അനുമതികളുള്ള, കാലാവധി കുറവുള്ള ഒരു
> ടോക്കൺ ഉപയോഗിക്കുക **ഉള്ളടക്കങ്ങൾ** കൂടാതെ **ഇഷ്യൂകൾ** ആവശ്യമുള്ള റിപ്പോസിറ്ററികൾക്ക് മാത്രം ആക്സസ് നൽകുക.
> ഏജന്റ് ടോക്കൺ Foundry വഴി GitHub-ലേക്ക് കൈമാറുന്നു. അത് DevUI-യിൽ പേസ്റ്റ് ചെയ്യരുത്.

ഈ ഇൻ-പ്രോസസ് ഏജന്റുകളെ Foundry-യിലെ പതിപ്പുള്ള ഉറവിടവുമായി താരതമ്യം ചെയ്യാൻ, തുടരുക [സംരക്ഷിച്ച പ്രോംപ്റ്റ് ഏജന്റിന്റെയും Microsoft Copilot harness-ന്റെയും ഉദാഹരണങ്ങളിലേക്ക്](./saved-agents/README.md). ടൈപ്പ് ചെയ്യുന്നതിനുപകരം ഒരു ഉപയോക്താവിന് ഏജന്റിനോട് സംസാരിക്കാനാകാൻ, കാണുക [പാഠം 11: ശബ്ദ ഏജന്റുകൾ](../lesson-11-voice-agents/README.md).

## വിഭവങ്ങൾ

- [Foundry Agent Service അവലോകനം](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service-ലെ പ്രോംപ്റ്റ് ഏജന്റുകൾ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [പ്രോംപ്റ്റ് ഏജന്റുകൾക്കൊപ്പം Microsoft Copilot harness ഉപയോഗിക്കുക (പ്രിവ്യൂ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness അറിയിപ്പും ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകളുടെ പ്രതിരോധശേഷിയും](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio-യിൽ Microsoft Copilot harness ഉപയോഗിച്ച് പ്രവർത്തിക്കുന്ന ഏജന്റുകൾ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot-നുള്ള ഡിക്ലറേറ്റീവ്, കസ്റ്റം എഞ്ചിൻ ഏജന്റുകളെ താരതമ്യം ചെയ്യുക](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service-ുമായുള്ള Microsoft Agent Framework സംയോജനം](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry-യിലെ റോൾ അടിസ്ഥാനമാക്കിയുള്ള ആക്സസ് നിയന്ത്രണം](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**അറിയിപ്പ്**:
ഈ രേഖ AI പരിഭാഷാ സേവനം [Co-op Translator](https://github.com/Azure/co-op-translator) ഉപയോഗിച്ച് പരിഭാഷപ്പെടുത്തിയതാണ്. ഞങ്ങൾ കൃത്യതയ്ക്കായി ശ്രമിക്കുന്നുവെങ്കിലും, ഓട്ടോമേറ്റഡ് പരിഭാഷകളിൽ പിഴവുകൾ അല്ലെങ്കിൽ തെറ്റായ വിവരങ്ങൾ ഉണ്ടാകാൻ സാധ്യതയുണ്ട്. അതിന്റെ സ്വാഭാവിക ഭാഷയിലുള്ള അസൽ രേഖയാണ് പ്രാമാണികമായ ഉറവിടമായി പരിഗണിക്കേണ്ടത്. നിർണായകമായ വിവരങ്ങൾക്ക്, പ്രൊഫഷണൽ മനുഷ്യ പരിഭാഷ ശുപാർശ ചെയ്യുന്നു. ഈ പരിഭാഷ ഉപയോഗിച്ച് ഉണ്ടാകുന്ന തെറ്റിദ്ധാരണകൾ അല്ലെങ്കിൽ തെറ്റായ വ്യാഖ്യാനങ്ങൾക്കായി ഞങ്ങൾ ഉത്തരവാദികളല്ല.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->