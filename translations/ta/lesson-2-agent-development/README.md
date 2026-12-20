# பாடம் 2: முகவர் மேம்பாடு

பாடம் 1-ல், தொடக்கச் செயல்முறை தொடர்பான கேள்விகளை கருவிகளுடன் இணைத்தீர்கள். இங்கே உங்கள் முதல் உள்ளக முகவரியை அமைத்து, பணியாளர் கோப்பகத்திலிருந்து பெறப்பட்ட பதிலைச் சரிபார்த்து, ஒரு ஒருங்கிணைப்பாளர் எவ்வாறு கோரிக்கையை ஒரு சிறப்பு முகவரிடம் ஒப்படைக்கிறார் என்பதைக் காண்பீர்கள்.

## கருவிகளும் அமைவு வழிமுறைகளும்

### Microsoft Foundry

மாதிரிகள் உங்கள் Python செயல்முறையிலேயே இயங்கி, [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) ஐ மாதிரி ஊகத்திற்கும் ஹோஸ்ட் செய்யப்பட்ட கருவிகளுக்கும் பயன்படுத்துகின்றன. அவற்றின் DevUI-ஐத் திறப்பதால் முகவர் பயன்படுத்தப்படுவதில்லை. செய்திகளை அனுப்புவதற்கும் கோப்புகளைச் சேமிப்பதற்கும் கட்டணம் விதிக்கப்படலாம்.

### OpenAI மாதிரிகள்

இந்தப் பாடத்தின் முகவர் குறியீட்டு மாதிரிகள், [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

பின்வருவனவற்றைப் பின்பற்றவும்: [Microsoft Foundry வளங்களை அமைத்தல்](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) பயன்படுத்துவதற்காகப் பயன்படுத்தவும் `gpt-5.1` அரட்டைக்கு. குறியீட்டு கோரிக்கைகளுக்கு, அதே திட்டத்தில் `gpt-5-codex` பதிவுசெய்யவும் **பயன்படுத்தல் பெயர்களை**, அவை மாதிரிப் பெயர்களாக இருக்க வேண்டிய அவசியமில்லை.

### Microsoft Agent Framework

முன்னர் குறிப்பிட்டபடி, [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) ஐ எங்கள் AI முகவர்களை உருவாக்கவும் ஒருங்கிணைக்கவும் பயன்படுத்துவோம்.

களஞ்சியத்தின் மூலக் கோப்பகத்திலிருந்து, **Python 3.12 அல்லது அதற்குப் பிந்தைய பதிப்பு** பயன்படுத்தி மெய்நிகர் சூழலை உருவாக்கி அதைச் செயல்படுத்தவும். பின்னர், பாடத்திற்காகக் குறிக்கப்பட்ட தொகுப்புகளை நிறுவவும்:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure-இல் அங்கீகரிக்கவும்

முகவர்கள் Microsoft Foundry-இல் அங்கீகரிக்க, உங்கள் Azure CLI சான்றுகளைப் பயன்படுத்துகின்றன
(`AzureCliCredential`); ஆகவே, எந்த மாதிரியையும் இயக்குவதற்கு முன் உள்நுழைய வேண்டும்:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

உங்கள் கணக்கிற்கு Foundry திட்டத்தில் **Foundry User** பங்கு இருப்பதை உறுதிசெய்யவும்; இதன் மூலம் அது முகவர்களை உருவாக்கவும்
சோதிக்கவும் முடியும். முன்பு இந்தப் பங்கு **Azure AI User**; என்று அழைக்கப்பட்டது; அதன் பங்கு ID-யும் அடிப்படை
அனுமதிகளும் மாறவில்லை. மறுபெயரிடல் நடைமுறையின்போது போர்டலில் பழைய பெயர் இன்னும் காட்டப்பட்டால், [Foundry பங்கு-அடிப்படையிலான அணுகல் கட்டுப்பாடு](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
பக்கத்தைப் பார்க்கவும்.

### Setup .env Variables

இந்தப் பாடத்தின் குறியீட்டு மாதிரிகளை இயக்க, இந்தத் திட்டத்தின் மூலக் கோப்பகத்தில் ஒரு `.env` கோப்பை 

உருவாக்க வேண்டும். எளிதாக்க, வழங்கப்பட்ட `.env.example` கோப்பை நகலெடுக்கலாம்:

```bash
cp .env.example .env
``` 

இந்தப் பயன்படுத்தல் அமைப்புகளை நிரப்பவும்:

| மாறி | அது என்ன | எங்கே கண்டறிவது |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | உங்கள் Foundry **திட்டத்தின்** முடிவில் /endpoint என வரும் முடிப்புள்ளி `/api/projects/<project>` | Foundry போர்டல் → உங்கள் திட்டம் → **மேலோட்டம்** → *முடிப்புள்ளிகள்* |
| `FOUNDRY_MODEL` | உங்கள் முகவர்கள் இயங்கும் மாதிரிப் பயன்படுத்தலின் பெயர் (எடுத்துக்காட்டாக `gpt-5.1`) | Foundry போர்டல் → **மாதிரிகள் + முடிப்புள்ளிகள்** |
| `FOUNDRY_CODING_MODEL` | குறியீட்டுக்குப் பயன்படுத்தப்படும் பயன்படுத்தல் (இயல்புநிலையாக இருக்கும் `gpt-5-codex`) | அதே திட்டம் → **மாதிரிகள் + முடிப்புள்ளிகள்** |

### பணியாளர் வெக்டர் ஸ்டோரை உருவாக்கவும்

பணியாளர் முகவரும், ஒப்படைப்பு பணிச்சுற்றும், பாடம் 3-ம், ஒரு
Microsoft Foundry **வெக்டர் ஸ்டோரில்**. அதை ஒருமுறை உருவாக்கி, அது காட்டும் ID-ஐ உங்கள் `.env`
இல் `VECTOR_STORE_ID` (எனப் பதிவு செய்யவும். கட்டளையை களஞ்சியத்தின் மூலக் கோப்பகத்திலிருந்து இயக்கினால், அது உங்கள் `.env`):

```bash
python setup_vector_store.py
```

அமைவு நுழைவுப் புள்ளிகள் இரண்டும் ஒரே [`data/employees.md`](../data/employees.md) ஐ புதிய ஸ்டோரில் பதிவேற்றுகின்றன; அவற்றில் ஒன்றை மட்டும் இயக்கவும். உங்கள் சொந்த சேமிப்பகக் கணக்கைப் பயன்படுத்தினால், [கோப்புத் தேடல் அனுமதிகளைச்](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)சரிபார்க்கவும்; அவற்றில் **Storage Blob Data Contributor** பதிவேற்றங்களுக்கான அனுமதியும் அடங்கும்.

### ஒரு மாதிரியை இயக்கவும்

ஒவ்வொரு முகவரும் தனக்கான உள்ளக DevUI-ஐ இயக்குகிறது. எடுத்துக்காட்டாக:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

திறக்கவும் `http://localhost:8090`. DevUI ஒரு bearer token கேட்டால், Azure அல்லது GitHub சான்றுகளை அல்ல; முனையத்திலிருந்து கிடைக்கும் **உள்ளக DevUI token** ஐ ஒட்டவும். “AI Engineering Team-ஐ நிர்வகிப்பவர் யார்?” என்று கேட்டு, பதிலை [`data/employees.md`](../data/employees.md)உடன் சரிபார்க்கவும். Ctrl+C அழுத்தி சேவையகத்தை நிறுத்தவும். பாடம் 3-க்கு வெக்டர் ஸ்டோரை மீண்டும் பயன்படுத்தவும்; பாடநெறியை முடித்ததும் அதையும் திட்டத்திலிருந்து பதிவேற்றிய கோப்பையும் நீக்கவும்.

## இந்தப் பாடத்திலுள்ள முகவர்கள்

ஒவ்வொரு மாதிரியும் Microsoft Agent Framework மூலம் உருவாக்கப்பட்ட தனித்த முகவர். இவை ஒன்றாகச் சேர்ந்து
நீங்கள் வடிவமைத்த சூழல்களை [பாடம் 1-இல்](../lesson-1-agent-design/README.md):

| மாதிரி | பாடம் 1 சூழல் | பயன்படுத்திய கருவி | போர்ட் |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | சூழல் 1 — பணியாளர் தேடல் | Foundry ஹோஸ்ட் செய்த **கோப்புத் தேடல்** வெக்டர் ஸ்டோரில் | 8090 |
| `task-recommendation-agent.py` | சூழல் 2 — பணி பரிந்துரை | **GitHub MCP** சேவையகம் (ஹோஸ்ட் செய்யப்பட்ட MCP கருவி) | 8095 |
| `azure-learning-agent.py` | சூழல் 3 — குறியீட்டு உதவியாளர் (ஆராய்ச்சி) | **Microsoft Learn MCP** சேவையகம் (ஹோஸ்ட் செய்யப்பட்ட MCP கருவி) | 8092 |
| `coding-agent.py` | சூழல் 3 — குறியீட்டு உதவியாளர் (குறியீடு) | நேரடியாகக் குறியீட்டு மாதிரி; Code Interpreter கருவி இல்லை | 8093 |
| `learning-recommendation-agent.py` | துணை முகவர் | Learn MCP + பகுத்தறிதல் | 8091 |
| `agent-orchestration.py` | நபர்கள், கற்றல் மற்றும் குறியீடு தொடர்பான கேள்விகளை வழிமாற்றுகிறது (GitHub-ஐ அழைப்பதில்லை) | பல முகவர் **ஒப்படைப்பு** ஒருங்கிணைப்பு | 8094 |

ஒப்படைப்பை முயற்சிக்க, `python lesson-2-agent-development/agent-orchestration.py` ஐத் தொடங்கி போர்ட் 8094-ஐத் திறக்கவும். “HTTP-ஆல் தூண்டப்படும் Azure Function-க்கான Python எடுத்துக்காட்டைக் காட்டு” என்று கேளுங்கள். ஆவணங்களுக்காகக் கற்றல் முகவரிடமும், பின்னர் குறியீட்டுத் துணுக்குக்காகக் குறியீட்டு முகவரிடமும் கோரிக்கை ஒப்படைக்கப்படுவதைப் பாருங்கள். உருவாக்கப்பட்ட குறியீட்டை நீங்களே இயக்குவதற்கு முன் மதிப்பாய்வு செய்யவும்.

> **பணி பரிந்துரை முகவர் குறிப்பு.** `task-recommendation-agent.py` இதற்கு
> `GITHUB_PERSONAL_ACCESS_TOKEN` உங்கள் `.env` (இடத்தில் ஒன்றை உருவாக்கவும்
> <https://github.com/settings/personal-access-tokens/new>)அது ஒரு நிரலாளரின் அண்மைய
> GitHub commit-களையும், நீங்கள் குறிப்பிடும் களஞ்சியத்திலுள்ள திறந்துள்ள issue-களையும் வாசிக்கும். படிக்க மட்டும் அனுமதியுள்ள, குறுகிய காலத்திற்கான
> token-ஐப் பயன்படுத்தி, விரும்பிய களஞ்சியங்களுக்கு மட்டும் **Contents** மற்றும் **Issues** அணுகலை வழங்கவும்.
> முகவர் அந்த token-ஐ Foundry வழியாக GitHub-க்கு அனுப்புகிறது. அதை DevUI-யில் ஒட்ட வேண்டாம்.

இந்த உள்ளகச் செயல்முறை முகவர்களை Foundry-இல் பதிப்பு நிர்வகிக்கப்படும் வளத்துடன் ஒப்பிட, தொடர்ந்து [சேமிக்கப்பட்ட prompt முகவர் மற்றும் Microsoft Copilot harness எடுத்துக்காட்டுகளைப் பார்க்கவும்](./saved-agents/README.md). தட்டச்சு செய்வதற்குப் பதிலாக ஒரு பயனர் முகவருடன் பேசச் செய்ய, [பாடம் 11: குரல் முகவர்கள்](../lesson-11-voice-agents/README.md).

## வளங்கள்

- [Foundry Agent Service மேலோட்டம்](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service-இல் Prompt முகவர்கள்](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Prompt முகவர்களுடன் Microsoft Copilot harness-ஐப் பயன்படுத்துதல் (முன்னோட்டம்)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness அறிவிப்பும், ஹோஸ்ட் செய்யப்பட்ட முகவரின் தாங்குதிறனும்](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio-இல் Microsoft Copilot harness மூலம் இயங்கும் முகவர்கள்](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot-க்கான அறிவிப்பு சார்ந்த மற்றும் தனிப்பயன் இயந்திர முகவர்களை ஒப்பிடுதல்](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service உடன் Microsoft Agent Framework ஒருங்கிணைப்பு](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry-இல் பங்கு-அடிப்படையிலான அணுகல் கட்டுப்பாடு](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**மறுப்பு**:
இந்த ஆவணம் AI மொழிபெயர்ப்பு சேவை [Co-op Translator](https://github.com/Azure/co-op-translator) பயன்படுத்தி மொழிபெயர்க்கப்பட்டுள்ளது. நாங்கள் துல்லியத்திற்காக முயற்சி செய்துள்ளோம், ஆனால் தானாக செய்யப்படும் மொழிபெயர்ப்புகளில் பிழைகள் அல்லது தவறுகள் இருக்கலாம் என்பதை கவனத்தில் கொள்ளவும். அசல் ஆவணம் அதன் தாய்மொழியில் அதிகாரப்பூர்வ ஆதாரமாக கருதப்பட வேண்டும். முக்கியமான தகவல்களுக்கு, தொழில்நுட்பமான மனித மொழிபெயர்ப்பு பரிந்துரைக்கப்படுகிறது. இந்த மொழிபெயர்ப்பைப் பயன்படுத்துவதால் ஏற்படும் எந்த தவறான புரிதல்கள் அல்லது தவறான விளக்கத்திற்கும் நாங்கள் பொறுப்பில்வில்லை.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->