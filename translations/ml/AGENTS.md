# AGENTS.md

AI കോഡിംഗ് ഏജന്റുകൾക്കുള്ള മാർഗ്ഗനിർദ്ദേശം (മനുഷ്യ സംഭാവകരും) ഈ repository-യിൽ പ്രവർത്തിക്കുന്നവർ. ഇവിടെ മാറ്റങ്ങൾ വരുത്തുന്ന ഒരു
ഓട്ടോമേറ്റഡ് ഏജന്റാണെങ്കിൽ, ആദ്യം ഈ ഫയൽ വായിച്ച് അതിലെ നിർദ്ദേശങ്ങൾ പാലിക്കുക.

## ഈ repository എന്താണ്

**ആരംഭം മുതൽ പ്രൊഡക്ഷൻ വരെ AI ഏജന്റുകൾ നിർമ്മിക്കൽ** ഒരു Microsoft പഠന കോഴ്സാണ്. ഇത് ഡെവലപ്പർമാരെ
AI ഏജന്റുകൾ രൂപകൽപ്പന ചെയ്യാനും നിർമ്മിക്കാനും വിലയിരുത്താനും വിന്യസിക്കാനും പ്രവർത്തിപ്പിക്കാനും പഠിപ്പിക്കുന്നു: **Microsoft Foundry** ഉപയോഗിച്ച്
**Microsoft Agent Framework (MAF)**. ഓരോന്നിലും ഒരു
`README.md` പ്രവർത്തിപ്പിക്കാവുന്ന Python സാമ്പിളുകളുള്ള പാഠങ്ങളുടെ പരമ്പരയായാണ് ഉള്ളടക്കം ക്രമീകരിച്ചിരിക്കുന്നത്.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

റൂട്ട് ഡോക്യുമെന്റുകൾ: `README.md` (ഇവിടെ നിന്ന് ആരംഭിക്കുക), `MIGRATION-GUIDE.md` (SDK മൈഗ്രേഷൻ വിശദാംശങ്ങൾ), `CHANGELOG.md`.

## പ്രധാന നിയമങ്ങൾ

1. **രഹസ്യവിവരങ്ങൾ ഒരിക്കലും commit ചെയ്യരുത്.** മാത്രം `*.env.example` ഫയലുകളാണ് ട്രാക്ക് ചെയ്യുന്നത്; യഥാർത്ഥ `.env` ഫയലുകൾ
   git-ignored ആണ്. സാമ്പിളുകളിലോ ഡോക്യുമെന്റുകളിലോ endpoints, keys, tokens, അല്ലെങ്കിൽ connection strings നേരിട്ട് ചേർക്കരുത്.
2. **ഇവയിൽ മാറ്റം വരുത്തരുത് `translations/` അല്ലെങ്കിൽ `translated_images/`.** ഇവ ഒരു
   വിവർത്തന GitHub Action സ്വയമേവ സൃഷ്ടിക്കുന്നവയാണ്. ഇവ ഒരിക്കലും കൈകൊണ്ട് തിരുത്തരുത്; ഏറ്റവും മുകളിലെ പാഠ
   ഫയലുകളിൽ മാത്രമേ ഉറവിട മാറ്റങ്ങൾ വരുത്താവൂ.
3. **പഴക്കംചെന്ന മോഡലുകൾ ഉപയോഗിക്കരുത്.** ഉപയോഗിക്കുക **`gpt-5.1`** ചാറ്റിനായി/മൂല്യനിർണ്ണയത്തിനും **`gpt-5-codex`** കോഡിംഗിനും.
   ഒട്ടും **അരുത്** പരിചയപ്പെടുത്തുക `gpt-4o`, `gpt-4.1`, അല്ലെങ്കിൽ വിരമിച്ച മറ്റേതെങ്കിലും മോഡൽ; കൂടാതെ *GitHub Models*
   (2026 ജൂലൈ 30-ന് വിരമിച്ചു) — എല്ലാ മോഡലുകളും Microsoft Foundry വഴിയാണ് ലഭ്യമാക്കുന്നത്. മോഡലുകൾ വിരമിക്കുന്നത്
   [Learn പ്രസിദ്ധീകരിച്ച സമയക്രമം അനുസരിച്ചാണ്](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   2026 ഡിസംബർ 10-ലെ നിലയിൽ, `gpt-5-codex` 2027 മാർച്ച് 17-ന് വിരമിക്കും; `gpt-5.1` 2027 ജൂലൈ 13-ന്. ആഴ്ചതോറുമുള്ള
   `check_model_lifecycle.py` പ്രവർത്തനം 180 ദിവസം മുമ്പ് മുന്നറിയിപ്പ് നൽകുകയും 60 ദിവസം മുമ്പ് പരാജയപ്പെടുകയും ചെയ്യുന്നു. അങ്ങനെ സംഭവിക്കുമ്പോൾ, പകരം വരുന്ന മോഡൽ വിന്യസിച്ച്, സ്ഥിരസ്ഥിതി ക്രമീകരണങ്ങളും
   ഫയലുകളും `.env.example` ഡോക്യുമെന്റുകളും ഒരുമിച്ച് മാറ്റി, ലയിപ്പിക്കുന്നതിന് മുമ്പ് `azure.yaml` പാഠങ്ങളിലെ തത്സമയ പരിശോധനകൾ വീണ്ടും നടത്തുക.
   നിലവിലെ SDK ഉപരിതലം ഉപയോഗിക്കുക
4. **സാമ്പിളുകൾ Agent Framework ഘടക പാക്കേജുകൾ ലക്ഷ്യമിടുന്നു; അവ പിൻ ചെയ്തിരിക്കുന്നത്.** ൽ ആണ് `requirements.txt`
   ഉപയോഗിച്ച് `FoundryChatClient` ഒപ്പം **Responses API**. പഴയ
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` രീതികൾ വീണ്ടും കൊണ്ടുവരരുത്.
5. **നിലവിലെ പദാവലി നിലനിർത്തുക**: *Microsoft Foundry* ("Azure AI Foundry" എന്നല്ല), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *നിങ്ങളുടെ സ്വന്തം AKS ക്ലസ്റ്ററിലെ hosted agent (BYO AKS, പ്രിവ്യൂ)*.

## സജ്ജീകരണം

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

ആവശ്യകതകൾ: **Python 3.12+**, യും **Azure CLI**, കൂടാതെ ഒരു **Microsoft Foundry** പ്രോജക്റ്റിലേക്കുള്ള ആക്‌സസും
വിന്യസിച്ച GPT-5 സീരീസ് മോഡലുള്ള പ്രോജക്റ്റ്. ഓരോ പാഠത്തിന്റെയും README അതതിന്റേതായ മുൻവ്യവസ്ഥകളും ആവശ്യമായ env vars-ഉം പട്ടികപ്പെടുത്തുന്നു
അത് ആവശ്യപ്പെടുന്ന (പാഠതലത്തിലുള്ളത് കാണുക `.env.example` ഉണ്ടെങ്കിൽ).

## സാമ്പിളുകൾ പ്രവർത്തിപ്പിക്കൽ

പാഠം 2-ലെ മിക്ക സാമ്പിളുകളും ഒരു പ്രാദേശിക **DevUI** പ്രത്യേക പോർട്ടിൽ (ഉദാഹരണത്തിന് 8090–8096); പാഠം 7-ലെ A2A
സെർവർ പോർട്ട് 9000-ൽ കേൾക്കുന്നു. കൃത്യമായ കമാൻഡിനായി ഓരോ സാമ്പിളിന്റെയും docstring/README-യും പോർട്ടും പരിശോധിക്കുക
സാമ്പിളുകൾ തത്സമയ Foundry endpoints-ലേക്ക് വിളിക്കുന്നതിനാൽ, അവയ്ക്ക് സാധുവായ `.env` യും `az login`.

## മാറ്റങ്ങൾ സാധൂകരിക്കൽ

ഉപയോഗിക്കുക [README-യിലെ സാധൂകരണ കമാൻഡുകൾ](./README.md#validate-the-samples).
ഓരോ Python കരാർ ടെസ്റ്റ് സ്യൂട്ടും അതിന്റേതായ പരിതസ്ഥിതിയിൽ പ്രവർത്തിപ്പിക്കുക `requirements.txt`.

- **സ്റ്റാറ്റിക് ഗേറ്റ് (commit ചെയ്യുന്നതിന് മുമ്പ് വിജയിച്ചിരിക്കണം):** ഓരോ സാമ്പിളും byte-compile ചെയ്യുക.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell-ൽ:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown ലിങ്കുകൾ:** CI, lychee ഉപയോഗിച്ച് എല്ലാ ഉറവിട Markdown ഫയലുകളും പരിശോധിക്കുന്നു. പ്രാദേശിക ആങ്കറുകൾ ഓഫ്‌ലൈനായും
  പൊതു ലിങ്കുകൾ `.github/lychee.toml`.
- **ഓഫ്‌ലൈൻ കരാർ പരിശോധനകൾ:** `tests/test_repository_contracts.py` ഒരു azd
  `azure.yaml` നിലവിലില്ലാത്ത പ്രോജക്റ്റിലേക്കോ എൻട്രി പോയിന്റിലേക്കോ Dockerfile-ലേക്കോ ചൂണ്ടിക്കാണിക്കുമ്പോഴോ, README-യിലോ
  `.env.example` യിൽ രേഖപ്പെടുത്തിയിട്ടില്ലാത്ത ഒരു വേരിയബിൾ വായിക്കുമ്പോഴോ, CI മാട്രിക്സിൽ ഒരു ടെസ്റ്റ് സ്യൂട്ട് ഇല്ലാതിരിക്കുമ്പോഴോ ബിൽഡ് പരാജയപ്പെടുത്തുന്നു. കൂടാതെ, ഉറവിടങ്ങളിൽ
  വിരമിച്ച മോഡലുകൾ, ലെഗസി ക്ലയന്റുകൾ, GitHub Models endpoints, തത്സമയ ഐഡന്റിഫയറുകൾ, രഹസ്യവിവരങ്ങൾ എന്നിവയും തിരയുന്നു. അതിലെ
  സന്ദേശങ്ങൾ പൊരുത്തപ്പെട്ട മൂല്യം ഒരിക്കലും വെളിപ്പെടുത്താതെ, ഫയലിന്റെയും നിയമത്തിന്റെയും പേര് വ്യക്തമാക്കുന്നു.
- **azd നിർവചനങ്ങളും ഡോക്യുമെന്റുചെയ്ത കമാൻഡുകളും:** ആ `manifests` CI ജോലി, പട്ടികപ്പെടുത്തിയിട്ടുള്ള azd extensions ഇൻസ്റ്റാൾ ചെയ്യുന്നു
  ൽ `.github/azd-extensions.txt`പ്രവർത്തിപ്പിക്കുന്നു `azd ai agent doctor --local-only` ഓരോ `azure.yaml` യിലും അത്
  കണ്ടെത്തുന്നു; തുടർന്ന് `python .github/scripts/check_azd_docs.py`പ്രവർത്തിപ്പിക്കുന്നു. ഇത് Markdown ഉദാഹരണങ്ങളും പരിശോധിക്കുന്നു;
  GitHub Actions `run:` ൽ നിന്ന് കാണാതായ `azd` കമാൻഡുകൾ, ഉപകമാൻഡുകൾ, ഫ്ലാഗുകൾ എന്നിവ ഇൻസ്റ്റാൾ ചെയ്ത
  CLI-യിൽ ഉണ്ടോയെന്ന് പരിശോധിക്കുന്നു. Pull request-ുകൾ പിൻ ചെയ്ത azd-യും
  extension പതിപ്പുകളും ഉപയോഗിക്കുന്നു; ആഴ്ചതോറുമുള്ള ഷെഡ്യൂൾ ഏറ്റവും പുതിയ പതിപ്പും പ്രവർത്തിപ്പിക്കുന്നു (`azd ext install
  microsoft.foundry`)അതിനാൽ, upstream-ലുള്ള മാറ്റം പഠിതാക്കളിലേക്ക് എത്തുന്നതിന് മുമ്പ് അവിടെ കണ്ടെത്താനാകും. വിരമിച്ച ഒരു കമാൻഡിന്റെ ഉദ്ദേശ്യപൂർവമായ ഉദാഹരണം ഒഴിവാക്കാൻ, കോഡ് ബ്ലോക്കിന് തൊട്ടുമുമ്പുള്ള വരിയിൽ
  `docs-check: skip` ചേർക്കുക
  പ്രാദേശികമായി, അതേ extensions ഇൻസ്റ്റാൾ ചെയ്ത ശേഷം repository റൂട്ടിൽ നിന്ന് script പ്രവർത്തിപ്പിക്കുക.
- **മോഡലിന്റെ ജീവിതചക്രം:** ആഴ്ചതോറുമുള്ള ഷെഡ്യൂളിലും കൈകൊണ്ടുള്ള പ്രവർത്തനങ്ങളിലും (pull request-ുകളിൽ അല്ല, കാരണം ഇത് വായിക്കുന്നത്
  Microsoft Learn ആണ്), `python .github/scripts/check_model_lifecycle.py` ഉറവിടങ്ങളിൽ ഉപയോഗിച്ചിരിക്കുന്ന എല്ലാ മോഡൽ പേരുകളും കണ്ടെത്തി, അവയെ Learn-ന്റെ വിരമിക്കൽ സമയക്രമവുമായി താരതമ്യം ചെയ്യുന്നു. വിരമിക്കുന്നതിന് 180 ദിവസം മുമ്പ് ഇത് മുന്നറിയിപ്പ് നൽകുകയും
  60 ദിവസം മുമ്പ്, അല്ലെങ്കിൽ മോഡൽ വിരമിച്ചുകഴിഞ്ഞാൽ, പരാജയപ്പെടുകയും ചെയ്യുന്നു. കോഴ്സ് നിരോധിച്ചിട്ടുള്ള മോഡലുകൾ അവഗണിക്കും.
  സ്മോക്ക് ടെസ്റ്റ്
- **നിലവിലുള്ള hosted,:** `.github/workflows/smoke-test-hosted-agent.yml` സ്ഥിരസ്ഥിതി prompt, അല്ലെങ്കിൽ നിയന്ത്രിത harness deployment പ്രവർത്തിപ്പിക്കാം
  ൽ (`workflow_dispatch` ൽ, OIDC `main`ആവശ്യമാണ്).
  PR പരിശോധനകൾക്ക് Azure ക്രെഡൻഷ്യലുകളോ വിന്യാസങ്ങളോ ആവശ്യമില്ല. AKS hosting പാഠം
  (പാഠം 8) ഓഫ്‌ലൈനായി മാത്രമാണ് പരിശോധിക്കുന്നത്: യൂണിറ്റ് ടെസ്റ്റുകളും `azd ai agent doctor --local-only`.

CI സ്വയമേവ കണ്ടെത്തുന്നു `.py` ഫയലുകളും `azure.yaml` നിർവചനങ്ങളും; അതിനാൽ പുതിയ സാമ്പിളുകൾ ഉൾപ്പെടുത്താൻ workflow തിരുത്തേണ്ടതില്ല. പുതിയൊരു ടെസ്റ്റ് സ്യൂട്ട്
ഒരു (ഫോൾഡറിൽ `tests/` അടുത്തായി ഉണ്ടെങ്കിൽ, `requirements.txt`) മാട്രിക്സിൽ ഒരു എൻട്രി ചേർക്കണം
`python-samples` ; അത് ചേർക്കുന്നതുവരെ കരാർ പരിശോധന പരാജയപ്പെടും. പരാജയപ്പെടുന്ന കോഡ് commit ചെയ്യരുത്
`py_compile`.

## Commit രീതികൾ

- വ്യക്തവും ആജ്ഞാരൂപത്തിലുള്ളതുമായ സന്ദേശങ്ങളോടെ, ഒരു വിഷയത്തിൽ കേന്ദ്രീകരിച്ച commits എഴുതുക.
- ഏജന്റിന്റെ സഹായത്തോടെ ചെയ്ത commits-ൽ സഹരചയിതാവിനുള്ള trailer ഉൾപ്പെടുത്തുക:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
സൃഷ്ടിക്കപ്പെട്ട caches, virtual environments, അല്ലെങ്കിൽ `.env` ഫയലുകൾ commit ചെയ്യരുത് (ഇവയെല്ലാം git-ignored ആണ്).

## നിർദ്ദിഷ്ട മാറ്റങ്ങൾ എവിടെ വരുത്തണം

| മാറ്റം | സ്ഥലം |
|--------|----------|
| കോഴ്സിന്റെ വിവരണം / പാഠത്തിലെ വാചകം | `lesson-*/README.md` (ഉറവിടം മാത്രം — ഒരിക്കലും `translations/`) |
| പ്രവർത്തിപ്പിക്കാവുന്ന കോഡ് | `lesson-*/**.py`, `setup_vector_store.py` |
| Dependencies | `requirements.txt` ഫയലുകൾ (പതിപ്പുകൾ പിൻ ചെയ്ത നിലയിൽ സൂക്ഷിക്കുക). Dependabot ആഴ്ചതോറും കൂട്ടമായ അപ്‌ഡേറ്റുകൾ തുറക്കുന്നു; കോഴ്സിന്റെ സാധൂകരണ workflow വിജയിക്കുമ്പോൾ മാത്രം അവ ലയിപ്പിക്കുക |
| Env var ഡോക്യുമെന്റേഷൻ | `.env.example`, പാഠതലത്തിലുള്ളത് `.env.example` |
| CI / സ്റ്റാറ്റിക് ഗേറ്റ് | `.github/workflows/` |
| AI സഹായികൾക്കായുള്ള കോഴ്സ് നൈപുണ്യങ്ങൾ | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**അറിയിപ്പ്**:
ഈ രേഖ AI പരിഭാഷാ സേവനം [Co-op Translator](https://github.com/Azure/co-op-translator) ഉപയോഗിച്ച് പരിഭാഷപ്പെടുത്തിയതാണ്. ഞങ്ങൾ കൃത്യതയ്ക്കായി ശ്രമിക്കുന്നുവെങ്കിലും, ഓട്ടോമേറ്റഡ് പരിഭാഷകളിൽ പിഴവുകൾ അല്ലെങ്കിൽ തെറ്റായ വിവരങ്ങൾ ഉണ്ടാകാൻ സാധ്യതയുണ്ട്. അതിന്റെ സ്വാഭാവിക ഭാഷയിലുള്ള അസൽ രേഖയാണ് പ്രാമാണികമായ ഉറവിടമായി പരിഗണിക്കേണ്ടത്. നിർണായകമായ വിവരങ്ങൾക്ക്, പ്രൊഫഷണൽ മനുഷ്യ പരിഭാഷ ശുപാർശ ചെയ്യുന്നു. ഈ പരിഭാഷ ഉപയോഗിച്ച് ഉണ്ടാകുന്ന തെറ്റിദ്ധാരണകൾ അല്ലെങ്കിൽ തെറ്റായ വ്യാഖ്യാനങ്ങൾക്കായി ഞങ്ങൾ ഉത്തരവാദികളല്ല.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->