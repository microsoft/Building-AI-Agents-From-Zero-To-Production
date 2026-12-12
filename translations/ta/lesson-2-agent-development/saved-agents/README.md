# இரண்டு Foundry prompt runtime-களுடன் ஒரே onboarding பணியை இயக்கவும்

ஒரு [சேமிக்கப்பட்ட prompt agent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) உங்கள் Foundry திட்டத்தில் ஒரு பெயரும் பதிப்பும் கொண்டுள்ளது. Foundry அதன் வழிமுறைகளை இயக்குகிறது. இது Lesson 2 DevUI மாதிரியிலிருந்து வேறுபட்டது; அதில் Python மாதிரி அழைப்புகளை ஒருங்கிணைக்கிறது. மேலும், [Lesson 4-இன் hosted agent](../../lesson-4-agentdeployment/README.md)உடன் இது வேறுபடுகிறது; அதில் Foundry இயக்குவது **உங்கள் குறியீட்டை**.

| இதை முயற்சிக்கவும் | கவனிக்க வேண்டியவை |
| --- | --- |
| [இயல்புநிலை prompt runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | பதிப்புள்ள agent, சரிபார்ப்புப் பட்டியல் கேள்விக்குப் பதிலளிக்கிறது. Container, தனிப்பயன் ஒருங்கிணைப்பு அல்லது harness கருவிகள் எதுவும் இல்லை. |
| [Microsoft Copilot harness (முன்னோட்டம்)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | இன்னமும் ஒரு prompt agent தான். இது சரிபார்ப்புப் பட்டியலை நிர்வகிக்கப்படும் பணியிடத்தில் எழுதிப், அடுத்த சுற்றில் அதைப் படிக்கலாம். இயக்க Docker image அல்லது உள்ளூர் harness தேவையில்லை. |

## 1. இயல்புநிலை prompt agent-ஐ உருவாக்கவும்

நிறுவவும் [root requirements](../../../../requirements.txt)உள்நுழைந்து, `az login`நகலெடுக்கவும் [`.env.example`](../../../../.env.example) க்கு `.env` மற்றும் `FOUNDRY_PROJECT_ENDPOINT` ஆகியவற்றை அமைக்கவும் `FOUNDRY_MODEL` உங்கள் **திட்ட** endpoint மற்றும் **deployment பெயருக்கு**. உங்கள் அடையாளத்திற்கு **Foundry User** அந்தத் திட்டத்திற்கான அணுகல் தேவை.

களஞ்சியத்தின் root கோப்பகத்திலிருந்து:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

இதைக் கவனிக்கவும் `Created onboarding-…, version …` அதற்குப் பிறகு காலியாக இல்லாத சரிபார்ப்புப் பட்டியல் வரும். இந்த script தனித்துவமான பெயருள்ள agent-ஐ உருவாக்கி, உரையாடலைத் தொடங்கி, agent-இன் Responses endpoint-ஐ அழைத்து, வெளியேறும்போது உரையாடலையும் மாதிரி agent-ஐயும் நீக்குகிறது. SDK-இன் `allow_preview=True` இதனைச் செயல்படுத்துகிறது **agent-வரம்புடைய client**; இது Copilot harness-ஐச் செயல்படுத்தாது. இந்த அழைப்பு மாதிரி பயன்பாட்டுச் செலவை ஏற்படுத்தும். சுத்தப்படுத்துவதற்கு முன் செயல்முறையை இடைநிறுத்தினால், Foundry-யில் அச்சிடப்பட்ட மாதிரி agent-ஐ மட்டும் நீக்கவும்.

## 2. நிர்வகிக்கப்படும் Copilot harness-ஐ முயற்சிக்கவும் (பொது முன்னோட்டம்)

ஒரு **புதிய agent பெயரை**: பயன்படுத்தவும். இந்த முன்னோட்டத்தின் போது, ஏற்கனவே உள்ள agent பதிப்பை மாற்றுவதன் மூலம் harness-ஐச் சேர்க்கவோ நீக்கவோ முடியாது. முதலில் [ஆதரிக்கப்படும் பகுதிகளையும் மாதிரிகளையும்](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) சரிபார்க்கவும். Deployment, reasoning மற்றும் tool calling-ஐ ஆதரிக்க வேண்டும்; உங்கள் சொந்த மாதிரி deployment-கள் ஆதரிக்கப்படாது. இந்த முன்னோட்டத்திற்கு production SLA இல்லை.

பயன்படுத்தவும் **ஏற்கனவே உள்ள learning திட்டத்தையும்** மாதிரி deployment-ஐயும். நிறுவவும் [azd மற்றும் Foundry நீட்டிப்புகளை](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)உள்நுழைந்து, `azd auth login`திறக்கவும் `managed-harness` ஒரு terminal-இல். அந்த shell-க்கு முன்னோட்டத்தைச் செயல்படுத்தவும்:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash-இல், பயன்படுத்தவும் `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. azd சூழலைத் தெளிவாக அமைக்கவும்: இது களஞ்சியத்தின் Python-இலிருந்து `.env`தனியானது. கீழே உள்ள இடம்நிரப்பிகளை உங்கள் ஏற்கனவே உள்ள மதிப்புகளால் மாற்றவும். ஏற்கனவே பயன்படுத்தப்பட்டிருந்தால் `onboarding-checklist` சேவையின் `name` ஐ `azure.yaml` deployment செய்வதற்கு முன் புதிய பெயராக மாற்றவும்.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

வெளியிடப்பட்ட பதிப்பைச் சரிபார்க்கவும்: அதன் வரையறையில் `kind: prompt`, `harness.type: microsoft_copilot_preview`இருக்க வேண்டும்; harness கருவித் தொகுப்பில் கோப்புகளைப் படிக்கவும் எழுதவும் மட்டும் இயக்கப்பட்டிருக்க வேண்டும். இந்த எடுத்துக்காட்டுக்கு shell, இணைய அணுகல், துணை-agent-கள் அல்லது கருவி இணைப்பு தேவையில்லை./கருவித் தொகுப்பு.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

கோப்பு எழுதப்பட்டதாகக் கூறப்படுவதை மட்டும் நம்பாமல், பதிலின் trace-இல் கோப்பு செயல்பாடுகள் உள்ளனவா எனப் பார்க்கவும். SDK வெளியீட்டில், அவை `function_call` போன்ற உருப்படிகளாக இருக்கும்; `create` மற்றும் `view`ஆகியவை ஒவ்வொன்றின் பின்னரும் ஒரு `function_call_output`வரும். இரண்டாவது சுற்றில் அதே **உரையாடலை**. பயன்படுத்த வேண்டும். புதிய உரையாடலுக்கு தனியான பணியிடம் கிடைக்கும்; அதில் கோப்பைப் பார்க்க முடியாது. இது நீடித்த ஆவணச் சேமிப்பிடம் அல்ல. SDK குறியீட்டில், ஒவ்வொரு கோரிக்கையிலும் **agent-இன்** Responses endpoint-ஐயும் வெளிப்படையாகக் குறிப்பிடப்பட்ட உரையாடலையும் பயன்படுத்தவும். இங்கு திட்ட-நிலை Responses endpoint இதற்கு மாற்றாகாது.

சரிபார்ப்புப் பட்டியலை உரையாகத் திரும்பப் படிப்பது, பதிவிறக்கக்கூடிய கோப்பை வழங்குவதிலிருந்து வேறுபட்டது. உருவாக்கப்பட்ட கோப்புகளை வழங்கவோ Toolbox-ஐப் பயன்படுத்தவோ, **agent அடையாளத்திற்கும்** திட்டத்தில் Foundry User அனுமதி தேவை; அதை உருவாக்குநருக்கு மட்டும் வழங்குவது போதாது. இந்த ஆய்வகத்திற்கு அந்தத் திறன்களில் எதுவும் தேவையில்லை.

முடித்ததும், இயக்கவும் `azd ai agent delete` இந்த எடுத்துக்காட்டின் கோப்பகத்தில். உறுதிப்படுத்தல் கேட்கும்போது இலக்கு பெயரைச் சரிபார்க்கவும்; பகிரப்பட்ட திட்டத்தையோ வளக் குழுவையோ **நீக்க** வேண்டாம். Script-இல், `--no-prompt` இதற்கும் `--force` வெளிப்படையான ஒப்புதல் தேவை. காண்க [Copilot harness-ஐப் பயன்படுத்துதல்](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) தற்போதைய கருவி, கோப்பு, அடையாளம் மற்றும் முன்னோட்ட வரம்புகளுக்கு.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**மறுப்பு**:
இந்த ஆவணம் AI மொழிபெயர்ப்பு சேவை [Co-op Translator](https://github.com/Azure/co-op-translator) பயன்படுத்தி மொழிபெயர்க்கப்பட்டுள்ளது. நாங்கள் துல்லியத்திற்காக முயற்சி செய்துள்ளோம், ஆனால் தானாக செய்யப்படும் மொழிபெயர்ப்புகளில் பிழைகள் அல்லது தவறுகள் இருக்கலாம் என்பதை கவனத்தில் கொள்ளவும். அசல் ஆவணம் அதன் தாய்மொழியில் அதிகாரப்பூர்வ ஆதாரமாக கருதப்பட வேண்டும். முக்கியமான தகவல்களுக்கு, தொழில்நுட்பமான மனித மொழிபெயர்ப்பு பரிந்துரைக்கப்படுகிறது. இந்த மொழிபெயர்ப்பைப் பயன்படுத்துவதால் ஏற்படும் எந்த தவறான புரிதல்கள் அல்லது தவறான விளக்கத்திற்கும் நாங்கள் பொறுப்பில்வில்லை.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->