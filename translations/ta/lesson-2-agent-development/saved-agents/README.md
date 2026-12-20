# இரண்டு Foundry prompt runtime-களுடன் அதே onboarding பணியை இயக்கவும்

ஒரு [சேமிக்கப்பட்ட prompt agent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) உங்கள் Foundry திட்டத்தில் ஒரு பெயரும் பதிப்பும் கொண்டுள்ளது. Foundry அதன் வழிமுறைகளை இயக்குகிறது. இது Lesson 2 DevUI மாதிரியிலிருந்து வேறுபட்டது; அதில் Python மாடல் அழைப்புகளை ஒருங்கிணைக்கிறது. மேலும், [Lesson 4-இன் hosted agent](../../lesson-4-agentdeployment/README.md)இலிருந்து வேறுபட்டது; அதில் Foundry இயக்குவது **உங்கள் குறியீட்டை**.

| இதை முயற்சிக்கவும் | கவனிக்க வேண்டியவை |
| --- | --- |
| [இயல்புநிலை prompt runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | பதிப்பு கொண்ட agent, சரிபார்ப்புப் பட்டியல் கேள்விக்குப் பதிலளிக்கிறது. கொள்கலன், தனிப்பயன் ஒருங்கிணைப்பு அல்லது harness கருவிகள் எதுவும் இல்லை. |
| [Microsoft Copilot harness (முன்னோட்டம்)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | இன்னும் ஒரு prompt agent தான். இது சரிபார்ப்புப் பட்டியலைத் தனது நிர்வகிக்கப்படும் பணியிடத்தில் எழுதிவைத்து, அடுத்த உரையாடல் முறையில் அதைப் படிக்க முடியும். இயக்க Docker image அல்லது உள்ளூர் harness எதுவும் தேவையில்லை. |

## 1. இயல்புநிலை prompt agent-ஐ உருவாக்கவும்

நிறுவவும் [மூல requirements](../../../../requirements.txt)உள்நுழைந்து `az login`நகலெடுக்கவும் [`.env.example`](../../../../.env.example) க்கு `.env` களஞ்சியத்தின் மூலக் கோப்பகத்தில் `FOUNDRY_PROJECT_ENDPOINT` மற்றும் `FOUNDRY_MODEL` உங்கள் **திட்ட** endpoint மற்றும் **deployment பெயர்**. உங்கள் அடையாளத்திற்குத் தேவை **Foundry User** அந்தத் திட்டத்திற்கான அணுகல்.

களஞ்சியத்தின் மூலக் கோப்பகத்திலிருந்து:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

இதைக் காணவும் `Created onboarding-…, version …` அதைத் தொடர்ந்து காலியாக இல்லாத சரிபார்ப்புப் பட்டியல் வர வேண்டும். இந்த script தனித்துவமான பெயருடைய agent-ஐ உருவாக்கி, உரையாடலைத் தொடங்கி, agent-இன் Responses endpoint-ஐ அழைத்து, வெளியேறும்போது உரையாடலையும் மாதிரி agent-ஐயும் நீக்குகிறது. SDK-இன் `allow_preview=True` இதன் மூலம் **agent-க்கென வரையறுக்கப்பட்ட client**; Copilot harness-ஐ இயக்காது. இந்த அழைப்பால் மாடல் பயன்பாட்டுக் கட்டணம் ஏற்படும். சுத்தம் செய்வதற்கு முன் செயல்முறையை இடைநிறுத்தினால், Foundry-இல் அச்சிடப்பட்ட மாதிரி agent-ஐ மட்டும் நீக்கவும்.

## 2. நிர்வகிக்கப்படும் Copilot harness-ஐ முயற்சிக்கவும் (பொது முன்னோட்டம்)

பயன்படுத்தவும் **புதிய agent பெயர்**: இந்த முன்னோட்டக் காலத்தில், ஏற்கெனவே உள்ள agent பதிப்பை மாற்றுவதன் மூலம் harness-ஐச் சேர்க்கவோ அகற்றவோ முடியாது. முதலில் [ஆதரிக்கப்படும் பிராந்தியங்களையும் மாடல்களையும்](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) சரிபார்க்கவும். Deployment, reasoning மற்றும் tool calling-ஐ ஆதரிக்க வேண்டும்; சொந்த மாடலைக் கொண்டுவரும் deployments ஆதரிக்கப்படுவதில்லை. இந்த முன்னோட்டத்திற்கு production SLA இல்லை.

பயன்படுத்தவும் **ஏற்கெனவே உள்ள கற்றல் திட்டத்தையும்** மாடல் deployment-ஐயும். நிறுவவும் [azd மற்றும் Foundry extensions](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)உள்நுழைந்து `azd auth login`திறக்கவும் `managed-harness` ஒரு terminal-இல். அந்த shell-க்கு முன்னோட்டத்தை இயக்கவும்:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash-இல், இதைப் பயன்படுத்தவும் `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. azd சூழலைத் தெளிவாக அமைக்கவும்: இது களஞ்சியத்தின் Python சூழலிலிருந்து `.env`தனியானது. கீழே உள்ள placeholder-களை உங்களிடம் ஏற்கெனவே உள்ள மதிப்புகளால் மாற்றவும். ஏற்கெனவே `onboarding-checklist` பயன்பாட்டில் இருந்தால், deployment செய்வதற்கு முன் service-இன் `name` ஐ `azure.yaml` புதிய பெயராக மாற்றவும்.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

வெளியிடப்பட்ட பதிப்பைச் சரிபார்க்கவும்: அதன் வரையறையில் `kind: prompt`, `harness.type: microsoft_copilot_preview`இருக்க வேண்டும்; harness toolset-இல் கோப்பைப் படிப்பதும்/எழுதுவதும் மட்டுமே இயக்கப்பட்டிருக்க வேண்டும். இந்த எடுத்துக்காட்டுக்கு shell, இணைய அணுகல், துணை முகவர்கள் அல்லது கருவி இணைப்பு தேவையில்லை.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

கோப்பு எழுதப்பட்டதாகக் கூறப்படுவதை மட்டும் நம்பாமல், பதிலின் trace-இல் கோப்புச் செயல்பாடுகளைத் தேடவும். SDK வெளியீட்டில், அவை `function_call` போன்ற உருப்படிகளாக இருக்கும்; `create` மற்றும் `view`ஆகியவை ஒவ்வொன்றையும் தொடர்ந்து ஒரு `function_call_output`வரும். இரண்டாவது உரையாடல் முறையும் **அதே உரையாடலைப்**. பயன்படுத்த வேண்டும். புதிய உரையாடலுக்குத் தனியான பணியிடம் கிடைக்கும்; அதனால் அதற்கு அந்தக் கோப்பைப் பார்க்க முடியாது. இது நீடித்த ஆவணச் சேமிப்பிடம் அல்ல. SDK குறியீட்டில், ஒவ்வொரு கோரிக்கையிலும் **agent-இன்** Responses endpoint-ஐயும் வெளிப்படையாகக் குறிப்பிடப்பட்ட உரையாடலையும் பயன்படுத்தவும். திட்ட-நிலை Responses endpoint-ஐ இங்கு அதற்குப் பதிலாகப் பயன்படுத்த முடியாது.

சரிபார்ப்புப் பட்டியலை உரையாகத் திரும்பப் படிப்பது, பதிவிறக்கக்கூடிய கோப்பை வழங்குவதிலிருந்து வேறுபட்டது. உருவாக்கப்பட்ட கோப்புகளை வழங்க அல்லது Toolbox-ஐப் பயன்படுத்த, **agent அடையாளத்திற்கும்** திட்டத்தில் Foundry User அனுமதி தேவை; அதை உருவாக்குநருக்கு மட்டும் வழங்குவது போதாது. இந்த ஆய்வகத்திற்கு அந்தத் திறன்களில் எதுவும் தேவையில்லை.

முடித்ததும், இந்த எடுத்துக்காட்டின் கோப்பகத்தில் `azd ai agent delete` இயக்கவும். உறுதிப்படுத்தல் கேட்கும்போது இலக்கு பெயரைச் சரிபார்க்கவும்; **வேண்டாம்** பகிரப்பட்ட திட்டத்தையோ வளக் குழுவையோ நீக்கிவிடாதீர்கள். script-இல், `--no-prompt` வெளிப்படையான ஒப்புதலாக `--force` கூட தேவை. தற்போதைய கருவி, கோப்பு, அடையாளம் மற்றும் முன்னோட்ட வரம்புகளுக்கு [Copilot harness-ஐப் பயன்படுத்துதல்](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) பார்க்கவும்.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**மறுப்பு**:
இந்த ஆவணம் AI மொழிபெயர்ப்பு சேவை [Co-op Translator](https://github.com/Azure/co-op-translator) பயன்படுத்தி மொழிபெயர்க்கப்பட்டுள்ளது. நாங்கள் துல்லியத்திற்காக முயற்சி செய்துள்ளோம், ஆனால் தானாக செய்யப்படும் மொழிபெயர்ப்புகளில் பிழைகள் அல்லது தவறுகள் இருக்கலாம் என்பதை கவனத்தில் கொள்ளவும். அசல் ஆவணம் அதன் தாய்மொழியில் அதிகாரப்பூர்வ ஆதாரமாக கருதப்பட வேண்டும். முக்கியமான தகவல்களுக்கு, தொழில்நுட்பமான மனித மொழிபெயர்ப்பு பரிந்துரைக்கப்படுகிறது. இந்த மொழிபெயர்ப்பைப் பயன்படுத்துவதால் ஏற்படும் எந்த தவறான புரிதல்கள் அல்லது தவறான விளக்கத்திற்கும் நாங்கள் பொறுப்பில்வில்லை.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->