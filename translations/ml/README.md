# പൂജ്യം മുതൽ പ്രൊഡക്ഷൻ വരെ AI ഏജന്റുകൾ നിർമ്മിക്കൽ

![പൂജ്യം മുതൽ പ്രൊഡക്ഷൻ വരെ AI ഏജന്റുകൾ നിർമ്മിക്കൽ](../../translated_images/ml/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 ബഹുഭാഷാ പിന്തുണ

#### പരിഭാഷകൾ പരിപാലിക്കുന്നത് [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[അറബിക്](../ar/README.md) | [ബംഗാളി](../bn/README.md) | [ബൾഗേറിയൻ](../bg/README.md) | [ബർമീസ് (മ്യാൻമർ)](../my/README.md) | [ചൈനീസ് (ലളിതരൂപം)](../zh-CN/README.md) | [ചൈനീസ് (പരമ്പരാഗതം, ഹോങ്കോങ്)](../zh-HK/README.md) | [ചൈനീസ് (പരമ്പരാഗതം, മക്കാവു)](../zh-MO/README.md) | [ചൈനീസ് (പരമ്പരാഗതം, തായ്‌വാൻ)](../zh-TW/README.md) | [ക്രൊയേഷ്യൻ](../hr/README.md) | [ചെക്ക്](../cs/README.md) | [ഡാനിഷ്](../da/README.md) | [ഡച്ച്](../nl/README.md) | [എസ്റ്റോണിയൻ](../et/README.md) | [ഫിന്നിഷ്](../fi/README.md) | [ഫ്രഞ്ച്](../fr/README.md) | [ജർമ്മൻ](../de/README.md) | [ഗ്രീക്ക്](../el/README.md) | [ഹീബ്രു](../he/README.md) | [ഹിന്ദി](../hi/README.md) | [ഹംഗേറിയൻ](../hu/README.md) | [ഇന്തോനേഷ്യൻ](../id/README.md) | [ഇറ്റാലിയൻ](../it/README.md) | [ജാപ്പനീസ്](../ja/README.md) | [കന്നഡ](../kn/README.md) | [ഖമർ](../km/README.md) | [കൊറിയൻ](../ko/README.md) | [ലിത്വാനിയൻ](../lt/README.md) | [മലായ്](../ms/README.md) | [മലയാളം](./README.md) | [മറാത്തി](../mr/README.md) | [നേപ്പാളി](../ne/README.md) | [നൈജീരിയൻ പിഡ്ജിൻ](../pcm/README.md) | [നോർവീജിയൻ](../no/README.md) | [പേർഷ്യൻ (ഫാർസി)](../fa/README.md) | [പോളിഷ്](../pl/README.md) | [പോർച്ചുഗീസ് (ബ്രസീൽ)](../pt-BR/README.md) | [പോർച്ചുഗീസ് (പോർച്ചുഗൽ)](../pt-PT/README.md) | [പഞ്ചാബി (ഗുരുമുഖി)](../pa/README.md) | [റൊമാനിയൻ](../ro/README.md) | [റഷ്യൻ](../ru/README.md) | [സെർബിയൻ (സിറിലിക്)](../sr/README.md) | [സ്ലോവാക്](../sk/README.md) | [സ്ലോവേനിയൻ](../sl/README.md) | [സ്പാനിഷ്](../es/README.md) | [സ്വാഹിലി](../sw/README.md) | [സ്വീഡിഷ്](../sv/README.md) | [ടഗാലോഗ് (ഫിലിപ്പിനോ)](../tl/README.md) | [തമിഴ്](../ta/README.md) | [തെലുങ്ക്](../te/README.md) | [തായ്](../th/README.md) | [ടർക്കിഷ്](../tr/README.md) | [ഉക്രേനിയൻ](../uk/README.md) | [ഉർദു](../ur/README.md) | [വിയറ്റ്നാമീസ്](../vi/README.md)

> **പ്രാദേശികമായി ക്ലോൺ ചെയ്യുന്നതാണ് അഭികാമ്യം?**
>
> ഈ റിപ്പോസിറ്ററിയിൽ 50-ലധികം ഭാഷകളിലെ പരിഭാഷകൾ ഉൾപ്പെടുന്നതിനാൽ ഡൗൺലോഡ് വലുപ്പം ഗണ്യമായി വർധിക്കുന്നു. പരിഭാഷകളില്ലാതെ ക്ലോൺ ചെയ്യാൻ sparse checkout ഉപയോഗിക്കുക:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> ഇതിലൂടെ വളരെ വേഗത്തിലുള്ള ഡൗൺലോഡോടെ കോഴ്സ് പൂർത്തിയാക്കാൻ ആവശ്യമായതെല്ലാം ലഭിക്കും.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## AI ഏജന്റ് വികസന ജീവിതചക്രത്തിന്റെ അടിസ്ഥാനങ്ങൾ പഠിപ്പിക്കുന്ന കോഴ്സ്

[![GitHub ലൈസൻസ്](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub സംഭാവകർ](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub പ്രശ്നങ്ങൾ](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub പുൾ റിക്വസ്റ്റുകൾ](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PR-കൾ സ്വാഗതം](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 ആരംഭിക്കുക

AI ഏജന്റുകൾ നിർമ്മിക്കുകയും വിന്യസിക്കുകയും ചെയ്യുന്നതിന്റെ അടിസ്ഥാനങ്ങൾ ഉൾക്കൊള്ളുന്ന പാഠങ്ങളാണ് ഈ കോഴ്സിലുള്ളത്.

ഓരോ പാഠവും മുമ്പത്തെ പാഠത്തെ അടിസ്ഥാനമാക്കിയുള്ളതാണ്. അതിനാൽ തുടക്കം മുതൽ ആരംഭിച്ച് അവസാനം വരെ പഠിക്കാൻ ഞങ്ങൾ ശുപാർശ ചെയ്യുന്നു.

AI ഏജന്റ് വിഷയങ്ങളെക്കുറിച്ച് കൂടുതൽ അറിയണമെങ്കിൽ, പരിശോധിക്കാം [തുടക്കക്കാർക്കുള്ള AI ഏജന്റ്സ് കോഴ്സ്](https://aka.ms/ai-agents-beginners).

### മറ്റ് പഠിതാക്കളെ പരിചയപ്പെടുക, നിങ്ങളുടെ ചോദ്യങ്ങൾക്ക് ഉത്തരം നേടുക

പ്രയാസം നേരിടുകയോ AI ഏജന്റുകൾ നിർമ്മിക്കുന്നതിനെക്കുറിച്ച് ചോദ്യങ്ങളുണ്ടാകുകയോ ചെയ്താൽ, ഇവിടെയുള്ള ഞങ്ങളുടെ പ്രത്യേക Discord ചാനലിൽ ചേരുക: [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### നിങ്ങൾക്ക് ആവശ്യമായത്

പാഠങ്ങൾ 1, 5 എന്നിവ രൂപകൽപ്പനയിലും പ്രൊഡക്ഷൻ തീരുമാനങ്ങളിലും ശ്രദ്ധ കേന്ദ്രീകരിക്കുന്നു. മറ്റ് പാഠങ്ങളിൽ പ്രവർത്തിപ്പിക്കാവുന്ന ഉദാഹരണങ്ങളുണ്ട്. നിങ്ങൾക്ക് [ഈ റിപ്പോയുടെ ഫോർക്ക് സൃഷ്ടിച്ച്](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) സ്വന്തം പകർപ്പ് ഉണ്ടാക്കാം.

ഈ കോഴ്സ് ഇപ്പോൾ ഉപയോഗിക്കുന്നത്:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — വിന്യസിച്ച **GPT-5 സീരീസ്** മോഡലുള്ള ഒരു പ്രോജക്റ്റ് (ഉദാഹരണത്തിന് `gpt-5.1`). **ചെയ്യരുത്** കാലാവധി കഴിഞ്ഞ GPT-4o / GPT-4.1 മോഡലുകൾ ഉപയോഗിക്കുക.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — സാമ്പിൾ പ്രവർത്തിപ്പിക്കുന്നതിന് മുമ്പ് `az login` ഉപയോഗിച്ച് സൈൻ ഇൻ ചെയ്യുക
- **Python 3.12 അല്ലെങ്കിൽ അതിനുശേഷമുള്ള പതിപ്പ്**

ആരംഭിക്കുന്നതിന് മുമ്പ് ഈ സേവനങ്ങൾ നിങ്ങൾക്ക് ലഭ്യമാണെന്ന് ഉറപ്പാക്കുക.

**മോഡലിന്റെ ജീവിതചക്രം:** Foundry മോഡലുകൾ പ്രസിദ്ധീകരിച്ച സമയക്രമമനുസരിച്ച് കാലാവധി തീരുന്നു. 2026 ഡിസംബർ 10-നുള്ള നിലയിൽ, Microsoft Learn-ൽ `gpt-5-codex` (കോഡിംഗ് ഏജന്റിന്റെ മോഡൽ) കാലാവധി തീരുന്നത് **2027 മാർച്ച് 17-ന്** കൂടാതെ `gpt-5.1` കാലാവധി തീരുന്നത് **2027 ജൂലൈ 13-ന്**; പുതിയ GPT-5, GPT-6 മോഡലുകൾ പൊതുവായി ലഭ്യമാണ്. മിക്ക ടെക്സ്റ്റ് ഏജന്റ് സാമ്പിളുകളും പരിസ്ഥിതി വേരിയബിളിൽ നിന്ന് വിന്യാസത്തിന്റെ പേര് വായിക്കുന്നു; ഉദാഹരണത്തിന് `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` അല്ലെങ്കിൽ `MODEL_DEPLOYMENT`; ചിലതിന് ഇത് നിർബന്ധമാണ്, മറ്റുചിലതിൽ സ്ഥിരസ്ഥിതി മൂല്യം ലഭ്യമാണ്. പുതിയ മോഡലിലേക്ക് മാറാൻ, അത് വിന്യസിച്ച് സാമ്പിളിലെ വേരിയബിളോ സംരക്ഷിച്ച ഏജന്റ് കോൺഫിഗറേഷനോ മാറ്റുക. Lesson 8-ലേതുൾപ്പെടെ ചില മാനിഫെസ്റ്റുകളിൽ മോഡൽ നേരിട്ട് സജ്ജീകരിച്ചിട്ടുണ്ട് `azure.yaml`. ആരംഭിക്കുന്നതിന് മുമ്പ് [മോഡൽ കാലാവധി തീരുന്ന സമയക്രമം](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) പരിശോധിക്കുക. ഈ കോഴ്സ് പരാമർശിക്കുന്ന ഏതെങ്കിലും മോഡലിന്റെ കാലാവധി അടുത്തിരിക്കുമ്പോൾ പ്രതിവാര CI പരിശോധന മുന്നറിയിപ്പ് നൽകും.

### കണ്ടെയ്‌നറിൽ വികസിപ്പിക്കുക

ഈ [devcontainer കോൺഫിഗറേഷൻ](../../.devcontainer/devcontainer.json) പൊതുവായി ലഭ്യമായ
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` ഇമേജ് ഉപയോഗിക്കുകയും Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI എന്നിവ നൽകുകയും ചെയ്യുന്നു (`azd`), Docker CLI, VS Code-നുള്ള Python, Bicep
എക്സ്റ്റൻഷനുകളും ഇതിലുണ്ട്. GitHub Codespaces-ലും ഇത് പ്രവർത്തിക്കുന്നു. ഇതിലെ `3-` പ്രിഫിക്സ്
ഇമേജിന്റെ പ്രധാന പതിപ്പ് ഉറപ്പിക്കുന്നു; `3.12` കോഴ്സിന്റെ CI-യിൽ ഉപയോഗിക്കുന്ന പതിപ്പിലേക്ക് Python ഉറപ്പിക്കുന്നു.
കണ്ടെയ്‌നർ സജ്ജീകരണത്തിന് സ്വകാര്യ രജിസ്ട്രിയോ Azure-ലേക്ക് സൈൻ ഇൻ ചെയ്യലോ ആവശ്യമില്ല.

1. പ്രാദേശികമായി വികസിപ്പിക്കാൻ Docker Desktop (അല്ലെങ്കിൽ Docker-നോട് പൊരുത്തപ്പെടുന്ന മറ്റൊരു റൺടൈം) കൂടാതെ VS Code-ന്റെ **Dev Containers** എക്സ്റ്റൻഷൻ ഇൻസ്റ്റാൾ ചെയ്ത് Docker ആരംഭിക്കുക.
2. ഈ റിപ്പോസിറ്ററി VS Code-ൽ തുറന്ന് പ്രവർത്തിപ്പിക്കുക **Dev Containers: Reopen in Container** Command Palette-ൽ നിന്ന്, അല്ലെങ്കിൽ റിപ്പോസിറ്ററിക്കായി ഒരു Codespace സൃഷ്ടിക്കുക.
3. സജ്ജീകരണം റൂട്ട് Python ആവശ്യകതകൾ ഇൻസ്റ്റാൾ ചെയ്യുന്നതുവരെ കാത്തിരിക്കുക; അവ `/home/vscode/.venvs/course`-ൽ സ്വയമേവ തിരഞ്ഞെടുക്കപ്പെടും, Python-നും പുതിയ ടെർമിനലുകൾക്കും ഉപയോഗിക്കും. നിങ്ങളുടെ ഹോസ്റ്റ് OS-ൽ സൃഷ്ടിച്ച വിർച്വൽ എൻവയോൺമെന്റ് സജീവമാക്കരുത്.
4. റൂട്ടിൽ ഒരു `.env` സൃഷ്ടിക്കുക [`.env.example`](../../.env.example)-ൽ നിന്ന്, നിലവിലുള്ള മൂല്യങ്ങൾ നിലനിർത്തിക്കൊണ്ട് Microsoft Foundry പ്രോജക്റ്റിന്റെയും മോഡലിന്റെയും ക്രമീകരണങ്ങൾ പൂരിപ്പിക്കുക.
5. കണ്ടെയ്‌നർ ടെർമിനലിൽ `az login --use-device-code`ഉപയോഗിച്ച് സൈൻ ഇൻ ചെയ്യുക. വിന്യാസ പാഠങ്ങൾക്കായി, ഇതും പ്രവർത്തിപ്പിക്കുക `azd auth login --use-device-code`.

സാമ്പിളുകൾ പ്രവർത്തിപ്പിക്കാൻ പാഠത്തിലെ നിർദ്ദേശങ്ങൾ പിന്തുടരുക. DevUI പോർട്ടുകൾ **8090-8096**, A2A
സെർവർ പോർട്ടും **9000**, ChatKit പോർട്ടുകളായ **3000** യും **8001** യും സ്വയമേവ ഫോർവേഡ് ചെയ്യപ്പെടും.
കണ്ടെയ്‌നർ സജ്ജീകരണത്തിനിടെ ഏജന്റുകളൊന്നും ആരംഭിക്കുകയോ Azure വിഭവങ്ങൾ ഒരുക്കുകയോ ചെയ്യില്ല.

Lesson 4-ന് അധിക ബാക്ക്‌എൻഡ്, ഹോസ്റ്റ് ചെയ്ത ഏജന്റ്, ഫ്രണ്ട്‌എൻഡ് ആശ്രിതത്വങ്ങളുണ്ട്. അതിന്റെ
[സജ്ജീകരണ നിർദ്ദേശങ്ങൾ](./lesson-4-agentdeployment/README.md)പിന്തുടരുക; ഓരോ Python ഘടകവും അതിന്റേതായ ആവശ്യകതകൾ ഉപയോഗിക്കുന്നതിനായി അവയ്ക്ക് വേർതിരിച്ച
വിർച്വൽ എൻവയോൺമെന്റുകൾ ഉപയോഗിക്കുക.
ഫ്രണ്ട്‌എൻഡ് പാക്കേജുകൾ ഇൻസ്റ്റാൾ ചെയ്യാൻ `npm ci`
അതിന്റെ ഫ്രണ്ട്‌എൻഡ് ഡയറക്ടറിയിൽ നിന്ന് ഉപയോഗിക്കുക.

ഡെവ് കണ്ടെയ്‌നറിലെ Python 3.12-ന് കോഴ്സ് സാമ്പിളുകളും ChatKit-ഉം പ്രവർത്തിപ്പിക്കാനാകും. എന്നാൽ
ഹോസ്റ്റ് ചെയ്ത റൺടൈമിനായി, അതിന്റെ Python 3.13 Dockerfile അല്ലെങ്കിൽ പാഠത്തിലെ `azd` സോഴ്‌സ്
വിന്യാസം ഉപയോഗിക്കുക; ഇവ രണ്ടും ഡെവ് കണ്ടെയ്‌നറിൽ നിന്ന് സ്വതന്ത്രമായി റൺടൈം തിരഞ്ഞെടുക്കുന്നു.

ബ്രൗസർ അധിഷ്ഠിത GitHub Codespaces ഉപയോഗിക്കുമ്പോൾ, ആ ഡയറക്ടറിയിൽ നിന്ന് ഫ്രണ്ട്‌എൻഡ് ആരംഭിക്കുക
ഫോർവേഡ് ചെയ്ത ഹോസ്റ്റ്‌നാമം വ്യക്തമായി അനുവദിക്കുന്ന രീതിയിൽ പ്രവർത്തിപ്പിച്ച്
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

കണ്ടെയ്‌നറിന് ഹോസ്റ്റ് Docker ഡീമൺ ആക്‌സസ് ചെയ്ത് Lesson 4 ഇമേജുകൾ നിർമ്മിക്കാനാകും. വിശ്വസനീയമായ
റിപ്പോസിറ്ററികൾ മാത്രം ഇതിൽ തുറക്കുക; Docker ആക്‌സസ് ഹോസ്റ്റ് ഡീമണിന്റെ നിയന്ത്രണം നൽകുന്നു.
നിങ്ങളുടെ ഹോസ്റ്റിൽ നിന്നുള്ള Azure ക്രെഡൻഷ്യലുകൾ മൗണ്ട് ചെയ്യില്ല; കണ്ടെയ്‌നർ വീണ്ടും നിർമ്മിച്ച
ശേഷം അതിനുള്ളിൽ വീണ്ടും സൈൻ ഇൻ ചെയ്യുക. നിലവിലുള്ള `.env` ഫയലുകൾ കണ്ടെയ്‌നർ സജ്ജീകരണം ഒരിക്കലും തിരുത്തിയെഴുതില്ല.

> **💰 ചെലവും വൃത്തിയാക്കലും.** പ്രായോഗിക പാഠങ്ങൾ യഥാർത്ഥ Azure വിഭവങ്ങൾ സൃഷ്ടിക്കുന്നു — Microsoft Foundry
> പ്രോജക്റ്റ്, മോഡൽ വിന്യാസം, വെക്റ്റർ സ്റ്റോർ, കൂടാതെ (പാഠങ്ങൾ 4–6-ൽ) ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകളും ടൂൾബോക്സുകളും.
> ഇവ നിലനിൽക്കുന്ന സമയത്ത് ചെലവുണ്ടാകാം. ഒരു പാഠം — അല്ലെങ്കിൽ കോഴ്സ് — പൂർത്തിയാക്കുമ്പോൾ, ഇനി ആവശ്യമില്ലാത്ത
> വിഭവങ്ങൾ ഇല്ലാതാക്കുക. എല്ലാം ഒരു പ്രത്യേക റിസോഴ്‌സ്
> ഗ്രൂപ്പിൽ ചേർത്ത്, പൂർത്തിയാകുമ്പോൾ ആ ഗ്രൂപ്പ് മുഴുവനായി ഇല്ലാതാക്കുന്നതാണ് ഏറ്റവും ലളിതമായ മാർഗം:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Foundry പോർട്ടലിൽ നിന്ന് വ്യക്തിഗത ഏജന്റുകൾ, വെക്റ്റർ സ്റ്റോറുകൾ, ടൂൾബോക്സുകൾ എന്നിവയും ഇല്ലാതാക്കാം.

> **മോഡലുകളെക്കുറിച്ചുള്ള കുറിപ്പ്.** ഈ കോഴ്സിൽ എല്ലാ മോഡലുകളും നൽകുന്നത് **Microsoft Foundry വഴിയാണ്**. ഇത് **ഉപയോഗിക്കുന്നില്ല**
> മുൻപ് ഉപയോഗിച്ചിരുന്ന *GitHub Models-നെ*, ഇത് കാലാവധി തീർന്നത് **2026 ജൂലൈ 30-നാണ്** — ഔദ്യോഗിക മൈഗ്രേഷൻ മാർഗം Microsoft Foundry ആണ്. GitHub Models വിളിക്കുന്ന പഴയ കോഡ് ഉണ്ടെങ്കിൽ, അതിനെ Foundry-യിലെ ഒരു
> മോഡൽ വിന്യാസത്തിലേക്ക് മാറ്റുക
> പകരം.

ഇതിൽ നിന്ന് ആരംഭിക്കുക: [ഒരു ഏജന്റ് തരം തിരഞ്ഞെടുക്കൽ](./lesson-1-agent-design/README.md#choosing-an-agent-type)
Foundry പ്രോംപ്റ്റ്, ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകൾ, Microsoft Copilot ഹാർണസ് എന്നിവ താരതമ്യം ചെയ്യാൻ **(പ്രിവ്യൂ)** യിലെ
Foundry, Microsoft 365 Copilot ഏജന്റുകൾ എന്നിവയും. Developer Onboarding Agent-ന്റെ
ലോജിക് നിങ്ങളുടെ കോഡിൽ നിലനിർത്തുമ്പോൾ, Foundry അതിന്റെ പ്രൊഡക്ഷൻ ഹോസ്റ്റിംഗ് കൈകാര്യം ചെയ്യുന്നു.

കോഡിലെ വ്യത്യാസം കാണാൻ, പ്രവർത്തിപ്പിക്കുക [സംരക്ഷിച്ച പ്രോംപ്റ്റ് ഏജന്റിന്റെയും മാനേജ് ചെയ്ത ഹാർണസിന്റെയും ലാബ്](./lesson-2-agent-development/saved-agents/README.md). സ്ഥിരസ്ഥിതി പ്രോംപ്റ്റ് ഏജന്റ് ഓൺബോർഡിംഗ് ചെക്ക്ലിസ്റ്റ് നൽകുന്നു. ഹാർണസ് ഉദാഹരണം അത് ഒരു സംഭാഷണ വർക്ക്‌സ്‌പെയ്‌സിൽ സംരക്ഷിച്ച് അടുത്ത ഘട്ടത്തിൽ തിരികെ വായിക്കുന്നു. നിങ്ങളുടെ സ്വന്തം Python പ്രോസസ്സ് Foundry പ്രവർത്തിപ്പിക്കണമെന്ന് ആഗ്രഹിക്കുമ്പോൾ [പകരം Lesson 4](./lesson-4-agentdeployment/README.md) ഉപയോഗിക്കുക. മോഡൽ, ടൂൾ, അല്ലെങ്കിൽ പ്രിവ്യൂ റൺടൈം തിരഞ്ഞെടുക്കുന്നതിന് മുമ്പ് പരിശോധിക്കുക [Foundry ലഭ്യതാ പട്ടിക](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) .

## 🗃️ പാഠങ്ങൾ

| **പാഠം**         | **വിവരണം**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [ഏജന്റ് രൂപകൽപ്പന](./lesson-1-agent-design/README.md)       | "Developer Onboarding" ഏജന്റ് ഉപയോഗ സാഹചര്യത്തെക്കുറിച്ചും ഫലപ്രദമായ ഏജന്റുകൾ എങ്ങനെ രൂപകൽപ്പന ചെയ്യാമെന്നതിനെക്കുറിച്ചുമുള്ള ആമുഖം  |
| [ഏജന്റ് വികസനം](./lesson-2-agent-development/README.md)  | Microsoft Agent Framework ഉപയോഗിച്ച് (MAF)ഉപയോഗിച്ച് പുതിയ ഡെവലപ്പർമാരെ ഓൺബോർഡ് ചെയ്യാൻ സഹായിക്കുന്ന പ്രത്യേക ഏജന്റുകളുടെ ഒരു കൂട്ടം നിർമ്മിക്കുക.       |
| [ഏജന്റ് വിലയിരുത്തലുകൾ](./lesson-3-agent-evals/README.md)  | Microsoft Foundry ഉപയോഗിച്ച്, നമ്മുടെ AI ഏജന്റുകൾ എത്രത്തോളം മികച്ച പ്രകടനം കാഴ്ചവയ്ക്കുന്നുവെന്നും അവയെ എങ്ങനെ മെച്ചപ്പെടുത്താമെന്നും കണ്ടെത്തുക. |
| [ഏജന്റ് വിന്യാസം](./lesson-4-agentdeployment/README.md)   | Microsoft Foundry ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകളും OpenAI ChatKit-ഉം ഉപയോഗിച്ച്, ഒരു AI ഏജന്റിനെ പ്രൊഡക്ഷനിൽ എങ്ങനെ വിന്യസിക്കാമെന്ന് കാണുക.       |
| [പ്രൊഡക്ഷൻ ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകൾ](./lesson-5-hosted-agents-production/README.md)   | ഒരു ഹോസ്റ്റ് ചെയ്ത ഏജന്റിനെ എന്റർപ്രൈസ് പ്രൊഡക്ഷനിലേക്ക് കൊണ്ടുപോകുക: ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകളും കപ്പബിലിറ്റി ഹോസ്റ്റുകളും, സ്വന്തം സ്റ്റോറേജ് ഉപയോഗിക്കൽ, മെമ്മറി, ഭരണനിർവഹണം.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | ടൂളുകൾ ഒരിക്കൽ നിർവചിച്ച് കേന്ദ്രമായി നിയന്ത്രിക്കുക: ഒരു ടൂൾബോക്സ് നിർമ്മിക്കുക, ഒറ്റ MCP എൻഡ്‌പോയിന്റ് വഴി ഒരു ഏജന്റിൽ നിന്ന് അത് ഉപയോഗിക്കുക, ടൂളുകൾ സുരക്ഷിതമായി പതിപ്പിടുക.       |
| [മൾട്ടി-ഏജന്റും A2Aയും](./lesson-7-multi-agent-a2a/README.md)   | ഏജന്റുകളെ നെറ്റ്‌വർക്കുചെയ്‌ത സേവനങ്ങളായി സംയോജിപ്പിക്കുക: ഓപ്പൺ Agent-to-Agent (A2A) പ്രോട്ടോക്കോൾ വഴി ഒരു ഏജന്റിനെ ലഭ്യമാക്കി, ഒരു റിമോട്ട് ഏജന്റിനെ സഹപ്രവർത്തകനായി ഉപയോഗിക്കുക.       |
| [നിങ്ങളുടെ സ്വന്തം AKS-ൽ ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകൾ (പ്രിവ്യൂ)](./lesson-8-hosted-agents-on-aks/README.md)   | നിങ്ങൾ പ്രവർത്തിപ്പിക്കുന്ന Kubernetes ക്ലസ്റ്ററിൽ ഹോസ്റ്റ് ചെയ്ത ഏജന്റ് പ്രവർത്തിപ്പിക്കുക: സ്വന്തം AKS ഉപയോഗിക്കുക, പങ്കിട്ട പ്രവർത്തന മാതൃക പിന്തുടരുക, ക്ലസ്റ്ററിന്റെ പ്രീഫ്ലൈറ്റ് പരിശോധന നടത്തുക, വിന്യാസ ഘട്ടങ്ങൾ പിന്തുടരുക.       |
| [Agent Optimizer (പ്രിവ്യൂ)](./lesson-9-agent-optimizer/README.md)   | മൂല്യനിർണയത്തെ അടിസ്ഥാനമാക്കിയുള്ള ചക്രത്തിലൂടെ ഒരു ഏജന്റിനെ മെച്ചപ്പെടുത്തുക: അടിസ്ഥാന സ്കോർ നിശ്ചയിക്കുക, Agent Optimizer സ്ഥാനാർഥികളെ നിർദേശിക്കട്ടെ, തുടർന്ന് ഏറ്റവും മികച്ചത് പരിശോധിച്ച് പ്രയോഗിക്കുക.       |
| [റൂട്ടീനുകൾ (പ്രിവ്യൂ)](./lesson-10-routines/README.md)   | ഒരു ഷെഡ്യൂളനുസരിച്ചോ ഇവന്റിനോടുള്ള പ്രതികരണമായോ ഏജന്റിനെ പ്രവർത്തിപ്പിക്കുക, റൺ ചരിത്രം വായിക്കുക, ടോക്കണുകൾ ചെലവാകുന്നത് നിർത്താൻ റൂട്ടീനുകൾ ഇല്ലാതാക്കുക.       |
| [വോയ്സ് ഏജന്റുകൾ](./lesson-11-voice-agents/README.md)   | ഏജന്റിന് ശബ്ദം നൽകുക: മാനേജ് ചെയ്യുന്ന വോയ്സ് ഏജന്റ് സൃഷ്ടിക്കുക, മൈക്രോഫോൺ ഇല്ലാതെ Python-ൽ നിന്ന് അതുമായി സംസാരിക്കുക, ഇവന്റ് പ്രവാഹം, ലേറ്റൻസി, സുരക്ഷ എന്നിവ കൈകാര്യം ചെയ്യുക.       |
| [പ്രൊഡക്ഷൻ നിരീക്ഷണം](./lesson-12-production-monitoring/README.md)   | ലോഞ്ചിന് ശേഷം ഏജന്റിനെ പ്രവർത്തിപ്പിക്കുക: Application Insights-ലേക്ക് ട്രേസുകൾ അയയ്ക്കുക, KQL ഉപയോഗിച്ച് അവ അന്വേഷിക്കുക, തുടർച്ചയായ മൂല്യനിർണയത്തിലൂടെ തത്സമയ ട്രാഫിക്കിന് സ്കോർ നൽകുക (പ്രിവ്യൂ).       |
| [ഏജന്റുകൾക്കായുള്ള CI/CD](./lesson-13-agent-cicd/README.md)   | ഏജന്റുകളുടെ നിലവാരം കുറയുന്നത് തടയുക: GitHub Actions-ൽ മൂല്യനിർണയങ്ങളും സ്മോക്ക് ടെസ്റ്റുകളും നടത്തുക, പരീക്ഷിച്ച പതിപ്പ് പ്രൊഡക്ഷനിലേക്ക് പ്രമോട്ട് ചെയ്യുക.       |
| [മെമ്മറിയും സ്കില്ലുകളും (പ്രിവ്യൂ)](./lesson-14-memory-and-skills/README.md)   | സംഭാഷണങ്ങൾക്കിടയിലും ഏജന്റിന് ദീർഘകാല മെമ്മറി നൽകുക, ഏജന്റുകളോട് ചേർക്കാവുന്ന പുനരുപയോഗിക്കാവുന്നതും പതിപ്പിട്ടതുമായ സ്കില്ലുകൾ പാക്കേജ് ചെയ്യുക.       |


## സാമ്പിളുകൾ സാധൂകരിക്കുക

ഈ [കോഴ്സ് സാധൂകരണ പ്രവാഹം](../../.github/workflows/smoke-test-hosted-agent.yml) pull request-ുകളിലും, `main`-ലേക്കുള്ള push-ുകളിലും, ആഴ്ചതോറും പ്രവർത്തിക്കുന്നു. ഈ റിപ്പോസിറ്ററിക്ക് പുറത്തുള്ള മാറ്റങ്ങളും—ഡിപെൻഡൻസികൾ, പുതിയ azd അല്ലെങ്കിൽ Foundry എക്സ്റ്റൻഷൻ പതിപ്പുകൾ, മാറിയ ഡോക്യുമെന്റേഷൻ എന്നിവയും—ആഴ്ചതോറുമുള്ള റൺ കണ്ടെത്തുന്നു. പാക്കേജുകൾ ഇൻസ്റ്റാൾ ചെയ്യാൻ ഈ ജോലികൾക്ക് നെറ്റ്‌വർക്ക് ആക്‌സസ് വേണം, എന്നാൽ **Azure അക്കൗണ്ടോ, മോഡൽ വിന്യാസമോ, PAT-ഓ, യഥാർത്ഥ `.env`**.

| പരിശോധന | പ്രാദേശികമായി പുനഃസൃഷ്ടിക്കുക |
| --- | --- |
| Python സാമ്പിളിന്റെ പെരുമാറ്റവും SDK അനുയോജ്യതയും | ഒരു **പ്രത്യേക വെർച്വൽ എൻവയോൺമെന്റ്** റിപ്പോസിറ്ററിയുടെ റൂട്ട് ഫോൾഡറിൽ (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, അതിന്റെ റൺടൈമിനനുസരിച്ച്)എന്നിവ ഉപയോഗിക്കുക. ഓരോന്നിലും, `lesson-4-agentdeployment/chatkit-server` (3.12)പ്രവർത്തിപ്പിക്കുക, തുടർന്ന് `python -m pip install -r requirements.txt`, `python -m pip check`പ്രവർത്തിപ്പിക്കുക `python -m unittest discover -v -s tests`. |
| Dev container | CI പൂർണ്ണമായ `.devcontainer` കോൺഫിഗറേഷൻ, അതിന്റെ ഫീച്ചറുകളും `postCreateCommand`ഉൾപ്പെടെ നിർമ്മിച്ച ശേഷം `python -m pip check` കൂടാതെ റൂട്ട് ടെസ്റ്റ് സ്യൂട്ടും `vscode` കോഴ്സിന്റെ വെർച്വൽ എൻവയോൺമെന്റിൽ പ്രവർത്തിപ്പിക്കുന്നു. ഇത് പുനഃസൃഷ്ടിക്കാൻ, VS Code-ലോ Codespaces-ലോ dev container വീണ്ടും നിർമ്മിച്ച് അതിന്റെ ടെർമിനലിൽ ഈ പരിശോധനകൾ പ്രവർത്തിപ്പിക്കുക. റിപ്പോസിറ്ററിയുടെ കരാർ പരിശോധനകൾക്കും അതിലെ Python പതിപ്പ് കോഴ്സ് CI മാട്രിക്സുമായി പൊരുത്തപ്പെടണം. |
| റിപ്പോസിറ്ററി കരാറുകൾ | റൂട്ട് സ്യൂട്ടിന്റെ ഭാഗം (`tests/test_repository_contracts.py`)ഒരു azd നിർവചനം നിലവിലില്ലാത്ത എൻട്രി പോയിന്റിലേക്കോ Dockerfile-ലേക്കോ പ്രോജക്റ്റ് ഫോൾഡറിലേക്കോ ചൂണ്ടിക്കാണിക്കുമ്പോൾ, രേഖപ്പെടുത്താത്ത വേരിയബിൾ വായിക്കുമ്പോൾ, അല്ലെങ്കിൽ CI പ്രവർത്തിപ്പിക്കാത്ത ടെസ്റ്റ് സ്യൂട്ട് ഉള്ളപ്പോൾ ഇത് പരാജയപ്പെടും. ഒഴിവാക്കിയ മോഡലുകൾ, ലെഗസി ക്ലയന്റുകൾ, തത്സമയ ഐഡന്റിഫയറുകൾ അല്ലെങ്കിൽ രഹസ്യങ്ങൾ എന്നിവയ്ക്കായി സോഴ്‌സുകളും ഇത് പരിശോധിക്കുന്നു. |
| ChatKit ഫ്രണ്ട്‌എൻഡ് | ഇതിൽ നിന്ന് `lesson-4-agentdeployment/chatkit-server/frontend`പ്രവർത്തിപ്പിക്കുക `npm ci` യും `npm run build` Node.js 22 ഉപയോഗിച്ച്. |
| വിന്യാസ പാക്കേജിംഗ് | CI ഓപ്ഷണൽ രജിസ്ട്രി Bicep കംപൈൽ ചെയ്യുന്നു, Lesson 4-ലെ ഹോസ്റ്റ് ചെയ്ത ഏജന്റിന്റെയും Lesson 8-ലെ AKS ഏജന്റിന്റെയും Docker ഇമേജുകൾ അവയ്ക്ക് നിശ്ചയിച്ച requirements ഉപയോഗിച്ച് നിർമ്മിക്കുന്നു, തുടർന്ന് `/readiness` ഓരോന്നിലും പരിശോധിക്കുന്നു. ഇത് `azd ai agent doctor --local-only` എല്ലാ `azure.yaml` കോഴ്സിലെ (ഹോസ്റ്റ് ചെയ്ത, മാനേജ് ചെയ്യുന്ന ഹാർണസും [AKS-ൽ ഹോസ്റ്റ് ചെയ്തതും](./lesson-8-hosted-agents-on-aks/README.md) ഇപ്പോൾ)Pull request-ുകൾ നിശ്ചിത azd, എക്സ്റ്റൻഷൻ പതിപ്പുകളാണ് ഉപയോഗിക്കുന്നത് (`.github/azd-extensions.txt`); ആഴ്ചതോറുമുള്ള റൺ ഏറ്റവും പുതിയ പതിപ്പുകളും ഇൻസ്റ്റാൾ ചെയ്യുന്നു `azd ext install microsoft.foundry`. ഇത് ഏജന്റിനെ വിന്യസിക്കുന്നില്ല. |
| വർക്ക്ഫ്ലോ സിന്റാക്സ് | കോഴ്സ് വർക്ക്ഫ്ലോയിലും Lesson 13-ന്റെ വിന്യാസ, മൂല്യനിർണയ ടെംപ്ലേറ്റുകളിലും CI actionlint പ്രവർത്തിപ്പിക്കുന്നു. പ്രാദേശികമായി, പ്രവർത്തിപ്പിക്കുക `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| രേഖപ്പെടുത്തിയ azd കമാൻഡുകൾ | `python .github/scripts/check_azd_docs.py` Markdown ഉദാഹരണങ്ങളും GitHub Actions `run:` ബ്ലോക്കുകളും പരിശോധിക്കുന്നു; ഇൻസ്റ്റാൾ ചെയ്ത CLI-യിൽ ഇല്ലാത്ത `azd` കമാൻഡോ, സബ്‌കമാൻഡോ, ഫ്ലാഗോ ഉണ്ടെങ്കിൽ പരാജയപ്പെടും. ഇതിൽ പട്ടികപ്പെടുത്തിയ എക്സ്റ്റൻഷനുകൾ ഇൻസ്റ്റാൾ ചെയ്ത ശേഷം ഇത് പ്രവർത്തിപ്പിക്കുക `.github/azd-extensions.txt`; സൈൻ ഇൻ ആവശ്യമില്ല. |
| മോഡൽ ലൈഫ്‌സൈക്കിൾ | ആഴ്ചതോറുമുള്ള റണ്ണിൽ, `python .github/scripts/check_model_lifecycle.py` സോഴ്‌സുകളിൽ പേരെടുത്തിട്ടുള്ള ഓരോ മോഡലും [Learn-ന്റെ വിരമിക്കൽ ഷെഡ്യൂളുമായി](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)താരതമ്യം ചെയ്യുന്നു. വിരമിക്കലിന് 180 ദിവസം മുമ്പ് മുന്നറിയിപ്പ് നൽകുകയും 60 ദിവസം മുമ്പ് പരാജയപ്പെടുകയും ചെയ്യുന്നു. |
| ഡോക്യുമെന്റേഷനും സിന്റാക്സും | CI ട്രാക്ക് ചെയ്ത Python ഫയലുകൾ കംപൈൽ ചെയ്യുകയും സോഴ്‌സ് Markdown-ലെ പ്രാദേശിക പാതകൾ, ആങ്കറുകൾ, പൊതുവായി ലഭ്യമായ ലിങ്കുകൾ എന്നിവ പരിശോധിക്കുകയും ചെയ്യുന്നു. സൃഷ്ടിച്ച വിവർത്തനങ്ങൾ തിരുത്തുന്നില്ല. |

**Azure ആവശ്യമായിടങ്ങൾ:** ഒരു മോഡൽ നിങ്ങളുടെ മേഖലയിലുണ്ടോ, ഒരു ഐഡന്റിറ്റിക്ക് നിങ്ങളുടെ ഡാറ്റ വായിക്കാനാകുമോ, അല്ലെങ്കിൽ ഒരു ഏജന്റ് പ്രയോജനകരമായ മറുപടി നൽകുമോ എന്ന് പ്രാദേശിക പരിശോധനകൾക്ക് ഉറപ്പാക്കാനാവില്ല. നിലവിലുള്ള ഒരു **നിലവിലുള്ള** വിന്യാസം സ്മോക്ക്-ടെസ്റ്റ് ചെയ്യാൻ, പ്രവർത്തിപ്പിക്കുക **Foundry കോഴ്സ് സാധൂകരണം → വർക്ക്ഫ്ലോ പ്രവർത്തിപ്പിക്കുക** ഇതിൽ `main`തിരഞ്ഞെടുക്കുക `hosted`, `prompt`അല്ലെങ്കിൽ `harness` അനുബന്ധ ഏജന്റ് പേര് നൽകുക. പ്രോംപ്റ്റ്/ഹാർണസ് പരിശോധന സംരക്ഷിച്ച റൺടൈം പരിശോധിക്കുകയും ഏജന്റിനായി നിശ്ചയിച്ച Responses എൻഡ്‌പോയിന്റിലൂടെ ഒരു പ്രോംപ്റ്റ് അയയ്ക്കുകയും പൂർത്തിയായ, ശൂന്യമല്ലാത്ത ടെക്സ്റ്റ് ലഭിക്കണമെന്ന് ഉറപ്പാക്കുകയും അതിന്റെ സംഭാഷണം നീക്കം ചെയ്യുകയും ചെയ്യുന്നു. ഹോസ്റ്റ് ചെയ്ത പരിശോധന [Lesson 4-ലെ സ്മോക്ക് കേസുകൾ](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)ഉപയോഗിക്കുന്നു. ഈ ജോലികളിലൊന്നും ഏജന്റിനെ വിന്യസിക്കുന്നില്ല.

റിപ്പോസിറ്ററി വേരിയബിൾ കോൺഫിഗർ ചെയ്യുക `FOUNDRY_PROJECT_ENDPOINT`യും രഹസ്യങ്ങളും `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` കൂടാതെ `AZURE_SUBSCRIPTION_ID` ഇതിനായി [OIDC ഫെഡറേഷൻ ഉപയോഗിക്കുന്ന GitHub ഐഡന്റിറ്റി](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) ക്ക് **Foundry User** ടെസ്റ്റ് പ്രോജക്റ്റിലേക്കുള്ള ആക്‌സസ് നൽകുക. മോഡൽ, ടൂൾ കോളുകൾക്ക് നിരക്കുകൾ ബാധകമായേക്കാം. ഗുണനിലവാര മൂല്യനിർണയത്തിന് [Lesson 3](./lesson-3-agent-evals/README.md) ഉപയോഗിക്കുക; സ്മോക്ക് ടെസ്റ്റ് വിജയിച്ചതുകൊണ്ട് ഗുണനിലവാര സ്കോർ ലഭിക്കുന്നില്ല.

## 🎒 മറ്റ് കോഴ്സുകൾ

ഞങ്ങളുടെ ടീം മറ്റ് കോഴ്സുകളും ഒരുക്കുന്നു! പരിശോധിക്കൂ:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![തുടക്കക്കാർക്കുള്ള LangChain4j](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![തുടക്കക്കാർക്കുള്ള LangChain.js](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![തുടക്കക്കാർക്കുള്ള LangChain](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / ഏജന്റുകൾ
[![തുടക്കക്കാർക്കുള്ള AZD](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![തുടക്കക്കാർക്കുള്ള Edge AI](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![തുടക്കക്കാർക്കുള്ള MCP](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![തുടക്കക്കാർക്കുള്ള AI ഏജന്റുകൾ](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### ജനറേറ്റീവ് AI പരമ്പര
[![തുടക്കക്കാർക്കുള്ള ജനറേറ്റീവ് AI](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![ജനറേറ്റീവ് AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![ജനറേറ്റീവ് AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![ജനറേറ്റീവ് AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### അടിസ്ഥാന പഠനം
[![തുടക്കക്കാർക്കുള്ള ML](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![തുടക്കക്കാർക്കുള്ള ഡാറ്റാ സയൻസ്](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![തുടക്കക്കാർക്കുള്ള AI](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![തുടക്കക്കാർക്കുള്ള സൈബർ സുരക്ഷ](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![തുടക്കക്കാർക്കുള്ള വെബ് ഡെവലപ്‌മെന്റ്](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![തുടക്കക്കാർക്കുള്ള IoT](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![തുടക്കക്കാർക്കുള്ള XR വികസനം](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot പരമ്പര
[![AI സഹിതമുള്ള പ്രോഗ്രാമിംഗിനുള്ള Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![C-ക്കായുള്ള Copilot#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot സാഹസികയാത്ര](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## സംഭാവനകൾ

ഈ പ്രോജക്റ്റ് സംഭാവനകളും നിർദേശങ്ങളും സ്വാഗതം ചെയ്യുന്നു. മിക്ക സംഭാവനകൾക്കും നിങ്ങൾ താഴെപ്പറയുന്നവ അംഗീകരിക്കേണ്ടതുണ്ട്:
സംഭാവക ലൈസൻസ് കരാർ (CLA) നിങ്ങൾക്ക് അവകാശമുണ്ടെന്നും, യഥാർത്ഥത്തിൽ നിങ്ങൾ ഞങ്ങൾക്ക്
നിങ്ങളുടെ സംഭാവന ഉപയോഗിക്കാനുള്ള അവകാശങ്ങൾ നൽകുന്നുവെന്നും വ്യക്തമാക്കുന്നത്. വിശദാംശങ്ങൾക്ക് സന്ദർശിക്കുക <https://cla.opensource.microsoft.com>.

ഒരു pull request സമർപ്പിക്കുമ്പോൾ, നിങ്ങൾ
ഒരു CLA നൽകേണ്ടതുണ്ടോ എന്ന് CLA ബോട്ട് സ്വയമേവ നിർണയിക്കുകയും PR-നെ അതനുസരിച്ച് അടയാളപ്പെടുത്തുകയും ചെയ്യും (ഉദാ., സ്റ്റാറ്റസ് പരിശോധന, കമന്റ്). ബോട്ട് നൽകുന്ന നിർദേശങ്ങൾ
പിന്തുടരുക. ഞങ്ങളുടെ CLA ഉപയോഗിക്കുന്ന എല്ലാ റിപ്പോസിറ്ററികളിലുമായി ഇത് ഒരിക്കൽ മാത്രം ചെയ്യേണ്ടതുണ്ട്.

ഈ പ്രോജക്റ്റ് സ്വീകരിച്ചിരിക്കുന്നത് [Microsoft ഓപ്പൺ സോഴ്‌സ് പെരുമാറ്റച്ചട്ടമാണ്](https://opensource.microsoft.com/codeofconduct/).
കൂടുതൽ വിവരങ്ങൾക്ക് കാണുക [പെരുമാറ്റച്ചട്ടത്തെക്കുറിച്ചുള്ള പതിവുചോദ്യങ്ങൾ](https://opensource.microsoft.com/codeofconduct/faq/) അല്ലെങ്കിൽ
ബന്ധപ്പെടുക [opencode@microsoft.com](mailto:opencode@microsoft.com) കൂടുതൽ ചോദ്യങ്ങളോ അഭിപ്രായങ്ങളോ ഉണ്ടെങ്കിൽ.

## വ്യാപാരമുദ്രകൾ

ഈ പ്രോജക്റ്റിൽ പ്രോജക്റ്റുകൾ, ഉൽപ്പന്നങ്ങൾ, സേവനങ്ങൾ എന്നിവയുടെ വ്യാപാരമുദ്രകളോ ലോഗോകളോ ഉണ്ടായേക്കാം. Microsoft-ന്റെ വ്യാപാരമുദ്രകളോ ലോഗോകളോ അംഗീകൃതമായി ഉപയോഗിക്കുന്നത്
അവയ്ക്ക് വിധേയമായിരിക്കണം, കൂടാതെ
[Microsoft-ന്റെ വ്യാപാരമുദ്ര, ബ്രാൻഡ് മാർഗ്ഗനിർദേശങ്ങൾ](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
ഈ പ്രോജക്റ്റിന്റെ പരിഷ്കരിച്ച പതിപ്പുകളിൽ Microsoft വ്യാപാരമുദ്രകളോ ലോഗോകളോ ഉപയോഗിക്കുന്നത് ആശയക്കുഴപ്പം സൃഷ്ടിക്കുകയോ Microsoft-ന്റെ സ്പോൺസർഷിപ്പ് സൂചിപ്പിക്കുകയോ ചെയ്യരുത്.
മൂന്നാം കക്ഷികളുടെ വ്യാപാരമുദ്രകളോ ലോഗോകളോ ഉപയോഗിക്കുന്നത് അതത് മൂന്നാം കക്ഷികളുടെ നയങ്ങൾക്ക് വിധേയമാണ്.

## സഹായം നേടുക

AI ആപ്പുകൾ നിർമ്മിക്കുമ്പോൾ ബുദ്ധിമുട്ടുണ്ടാകുകയോ എന്തെങ്കിലും ചോദ്യങ്ങളുണ്ടാകുകയോ ചെയ്താൽ, ഇവിടെ ചേരുക:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

ഉൽപ്പന്നത്തെക്കുറിച്ചുള്ള അഭിപ്രായങ്ങളോ നിർമ്മാണത്തിനിടെ പിശകുകളോ ഉണ്ടെങ്കിൽ സന്ദർശിക്കുക:

[![Microsoft Foundry ഡെവലപ്പർ ഫോറം](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**അറിയിപ്പ്**:
ഈ രേഖ AI പരിഭാഷാ സേവനം [Co-op Translator](https://github.com/Azure/co-op-translator) ഉപയോഗിച്ച് പരിഭാഷപ്പെടുത്തിയതാണ്. ഞങ്ങൾ കൃത്യതയ്ക്കായി ശ്രമിക്കുന്നുവെങ്കിലും, ഓട്ടോമേറ്റഡ് പരിഭാഷകളിൽ പിഴവുകൾ അല്ലെങ്കിൽ തെറ്റായ വിവരങ്ങൾ ഉണ്ടാകാൻ സാധ്യതയുണ്ട്. അതിന്റെ സ്വാഭാവിക ഭാഷയിലുള്ള അസൽ രേഖയാണ് പ്രാമാണികമായ ഉറവിടമായി പരിഗണിക്കേണ്ടത്. നിർണായകമായ വിവരങ്ങൾക്ക്, പ്രൊഫഷണൽ മനുഷ്യ പരിഭാഷ ശുപാർശ ചെയ്യുന്നു. ഈ പരിഭാഷ ഉപയോഗിച്ച് ഉണ്ടാകുന്ന തെറ്റിദ്ധാരണകൾ അല്ലെങ്കിൽ തെറ്റായ വ്യാഖ്യാനങ്ങൾക്കായി ഞങ്ങൾ ഉത്തരവാദികളല്ല.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->