# பாடம் 2: முகவர் மேம்பாடு

பாடம் 1-ல், அறிமுகக் கேள்விகளை கருவிகளுடன் இணைத்தீர்கள். இங்கே உங்கள் முதல் உள்ளக முகவரை அமைத்து, பணியாளர் கோப்பகத்திலுள்ள தகவலுடன் பதிலைச் சரிபார்த்து, ஒருங்கிணைப்பாளர் எவ்வாறு கோரிக்கையை ஒரு சிறப்பு முகவரிடம் ஒப்படைக்கிறார் என்பதையும் காண்பீர்கள்.

## கருவிகளும் அமைவு வழிமுறைகளும்

### Microsoft Foundry

மாதிரிகள் உங்கள் Python செயல்முறையில் இயங்கி, ஊகத்திற்கும் ஹோஸ்ட் செய்யப்பட்ட கருவிகளுக்கும் [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) ஐப் பயன்படுத்துகின்றன. அவற்றின் DevUI-ஐத் திறப்பதால் முகவர் வரிசைப்படுத்தப்படாது. செய்திகளை அனுப்புவதற்கும் கோப்புகளைச் சேமிப்பதற்கும் கட்டணம் விதிக்கப்படலாம்.

### OpenAI மாதிரிகள்

இந்தப் பாடத்திட்டத்தில் உள்ள முகவர் குறியீட்டு மாதிரிகள், [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

பின்பற்றி [Microsoft Foundry வளங்களை அமைக்கவும்](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) ஐ வரிசைப்படுத்தி, உரையாடலுக்கு `gpt-5.1` ஐ வரிசைப்படுத்தவும். குறியீட்டுக் கோரிக்கைகளுக்கு, அதே திட்டத்தில் `gpt-5-codex` ஐயும் வரிசைப்படுத்தவும். வரிசைப்படுத்தல் **பெயர்களைக்**, குறித்துக் கொள்ளுங்கள்; அவை மாதிரிப் பெயர்களாக இருக்க வேண்டிய அவசியமில்லை.

### Microsoft Agent Framework

முன்னர் குறிப்பிட்டபடி, எங்கள் AI முகவர்களை உருவாக்கவும் ஒருங்கிணைக்கவும் [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) ஐப் பயன்படுத்துவோம்.

களஞ்சியத்தின் மூலக் கோப்பகத்திலிருந்து, **Python 3.12 அல்லது அதற்குப் பிந்தைய பதிப்பைக் கொண்ட** மெய்நிகர் சூழலை உருவாக்கி அதைச் செயல்படுத்தவும். பின்னர், பாடத்திட்டத்திற்கென நிர்ணயிக்கப்பட்ட தொகுப்புகளை நிறுவவும்:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure-இல் அங்கீகரிக்கவும்

Azure CLI சான்றுகளைப் பயன்படுத்தி, முகவர்கள் Microsoft Foundry-இல் அங்கீகரிக்கப்படுகின்றனர்
(`AzureCliCredential`); எனவே, எந்த மாதிரியையும் இயக்குவதற்கு முன் உள்நுழைய வேண்டும்:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

உங்கள் கணக்கிற்கு Foundry திட்டத்தில் **Foundry User** பங்கு இருப்பதை உறுதிசெய்யவும்; அப்போதுதான் அதனால் முகவர்களை உருவாக்கவும்
சோதிக்கவும் முடியும். இந்தப் பங்கு முன்பு **Azure AI User**; என அழைக்கப்பட்டது; அதன் பங்கு ID-யும் அடிப்படை
அனுமதிகளும் மாறவில்லை. மறுபெயரிடும் செயல்முறையின்போது போர்டலில் பழைய பெயர் காட்டப்பட்டால், [Foundry பங்கு-அடிப்படையிலான அணுகல் கட்டுப்பாட்டைப்](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
பார்க்கவும்.

### .env மாறிகளை அமைத்தல்

இந்தப் பாடத்திட்டத்தின் குறியீட்டு மாதிரிகளை இயக்க, இந்தத் திட்டத்தின் மூலக் கோப்பகத்தில் ஒரு `.env` கோப்பை 

உருவாக்க வேண்டும். இதை எளிதாக்க, வழங்கப்பட்ட `.env.example` கோப்பை நகலெடுக்கலாம்:

```bash
cp .env.example .env
``` 

இந்த வரிசைப்படுத்தல் அமைப்புகளை நிரப்பவும்:

| மாறி | அது என்ன | எங்கே கண்டறிவது |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | உங்கள் Foundry **திட்டத்தின்** endpoint; இதன் முடிவு `/api/projects/<project>` | Foundry போர்டல் → உங்கள் திட்டம் → **மேலோட்டம்** → *Endpoints* |
| `FOUNDRY_MODEL` | உங்கள் முகவர்கள் இயங்கும் மாதிரி வரிசைப்படுத்தலின் பெயர் (எடுத்துக்காட்டாக `gpt-5.1`) | Foundry போர்டல் → **மாதிரிகள் + endpoints** |
| `FOUNDRY_CODING_MODEL` | குறியீட்டுப் பணிகளுக்குப் பயன்படுத்தப்படும் வரிசைப்படுத்தல் (இயல்புநிலையாக `gpt-5-codex`) | அதே திட்டம் → **மாதிரிகள் + endpoints** |

### பணியாளர் வெக்டர் ஸ்டோரை உருவாக்கவும்

பணியாளர் முகவரும், ஒப்படைப்பு பணிப்பாய்வும், பாடம் 3-இன் தேடலும்,
Microsoft Foundry **வெக்டர் ஸ்டோரில்**. வைக்கப்பட்டுள்ள பணியாளர் கோப்பகத்தைத் தேடுகின்றன. இதை ஒருமுறை உருவாக்கி, அது அச்சிடும் ID-ஐ உங்கள் `.env`
இல் `VECTOR_STORE_ID` (எனக் குறிப்பிடவும். களஞ்சியத்தின் மூலக் கோப்பகத்திலிருந்து இயக்கினால், அது உங்கள் `.env`):

```bash
python setup_vector_store.py
```

இரண்டு அமைவு வழிகளும் ஒரே [`data/employees.md`](../data/employees.md) கோப்பை புதிய ஸ்டோரில் பதிவேற்றுகின்றன; அவற்றில் ஒன்றை மட்டும் இயக்கவும். உங்கள் சொந்த சேமிப்பகக் கணக்கைப் பயன்படுத்தினால், பதிவேற்றங்களுக்கான [கோப்புத் தேடல் அனுமதிகள்](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)உட்பட, **Storage Blob Data Contributor** பங்கு உள்ளதா எனச் சரிபார்க்கவும்.

### ஒரு மாதிரியை இயக்கவும்

ஒவ்வொரு முகவரும் தனக்கென உள்ளக DevUI-ஐ இயக்கும். எடுத்துக்காட்டாக:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

திறக்கவும் `http://localhost:8090`. DevUI கேட்கும்போது, உங்கள் Azure அல்லது GitHub சான்றுகளை அல்லாமல், முனையத்தில் காட்டப்படும் **உள்ளக DevUI டோக்கனை** ஒட்டவும். “AI Engineering Team-ஐ நிர்வகிப்பவர் யார்?” என்று கேட்டு, பதிலை [`data/employees.md`](../data/employees.md)உடன் சரிபார்க்கவும். Ctrl+C அழுத்தி சேவையகத்தை நிறுத்தவும். பாடம் 3-க்கும் இதே வெக்டர் ஸ்டோரைப் பயன்படுத்துங்கள்; பாடத்திட்டத்தை முடித்ததும், திட்டத்திலிருந்து அதையும் பதிவேற்றிய கோப்பையும் நீக்கவும்.

## இந்தப் பாடத்தில் உள்ள முகவர்கள்

ஒவ்வொரு மாதிரியும் Microsoft Agent Framework-ஐப் பயன்படுத்தி உருவாக்கப்பட்ட தனித்த முகவர். இவை ஒன்றாக
பாடம் 1-ல் நீங்கள் வடிவமைத்த சூழல்களை [செயல்படுத்துகின்றன](../lesson-1-agent-design/README.md):

| மாதிரி | பாடம் 1 சூழல் | பயன்படுத்தப்படும் கருவி | போர்ட் |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | சூழல் 1 — பணியாளர் தேடல் | Foundry-யில் ஹோஸ்ட் செய்யப்பட்ட **கோப்புத் தேடல்** வெக்டர் ஸ்டோரில் | 8090 |
| `task-recommendation-agent.py` | சூழல் 2 — பணிப் பரிந்துரை | **GitHub MCP** சேவையகம் (ஹோஸ்ட் செய்யப்பட்ட MCP கருவி) | 8095 |
| `azure-learning-agent.py` | சூழல் 3 — குறியீட்டு உதவியாளர் (ஆய்வு) | **Microsoft Learn MCP** சேவையகம் (ஹோஸ்ட் செய்யப்பட்ட MCP கருவி) | 8092 |
| `coding-agent.py` | சூழல் 3 — குறியீட்டு உதவியாளர் (குறியீடு) | நேரடியாகக் குறியீட்டு மாதிரி; Code Interpreter கருவி இல்லை | 8093 |
| `learning-recommendation-agent.py` | துணை முகவர் | Learn MCP + பகுத்தறிதல் | 8091 |
| `agent-orchestration.py` | மக்கள், கற்றல், குறியீடு பற்றிய கேள்விகளை வழிமாற்றுகிறது (GitHub-ஐ அழைப்பதில்லை) | பல முகவர் **ஒப்படைப்பு** ஒருங்கிணைப்பு | 8094 |

ஒப்படைப்பை முயற்சிக்க, `python lesson-2-agent-development/agent-orchestration.py` ஐத் தொடங்கி, போர்ட் 8094-ஐத் திறக்கவும். “HTTP-ஆல் தூண்டப்படும் Azure Function-க்கான Python எடுத்துக்காட்டைக் காட்டு” என்று கேளுங்கள். ஆவணங்களுக்காகக் கற்றல் முகவரிடமும், பின்னர் குறியீட்டுத் துணுக்கிற்காகக் குறியீட்டு முகவரிடமும் பணி ஒப்படைக்கப்படுவதைப் பாருங்கள். உருவாக்கப்பட்ட குறியீட்டை நீங்களே இயக்குவதற்கு முன் சரிபார்க்கவும்.

> **பணிப் பரிந்துரை முகவர் குறித்த குறிப்பு.** `task-recommendation-agent.py` இதற்கு ஒரு
> `GITHUB_PERSONAL_ACCESS_TOKEN` உங்கள் `.env` (இல் தேவைப்படும் (ஒன்றை இங்கே உருவாக்கவும்
> <https://github.com/settings/personal-access-tokens/new>)). இது நீங்கள் குறிப்பிடும் களஞ்சியத்தில் உள்ள டெவலப்பரின் சமீபத்திய
> GitHub commit-களையும் திறந்த சிக்கல்களையும் படிக்கும். குறுகிய காலத்திற்கு மட்டுமே செல்லுபடியாகும், நுணுக்கமான அனுமதிகளைக் கொண்ட
> படிக்க மட்டும் அனுமதியுள்ள டோக்கனைப் பயன்படுத்தவும்; **Contents** மற்றும் **Issues** அணுகலை, தேவையான களஞ்சியங்களுக்கு மட்டும் வழங்கவும்.
> முகவர் டோக்கனை Foundry வழியாக GitHub-க்கு அனுப்புகிறது. அதை DevUI-யில் ஒட்ட வேண்டாம்.

இந்தச் செயல்முறைக்குள் இயங்கும் முகவர்களை Foundry-யில் பதிப்பிடப்பட்ட வளத்துடன் ஒப்பிட்டுப் பார்க்க, [சேமிக்கப்பட்ட prompt முகவர் மற்றும் Microsoft Copilot harness எடுத்துக்காட்டுகளுக்குத்](./saved-agents/README.md)தொடரவும். தட்டச்சு செய்வதற்குப் பதிலாக, ஒரு பயனர் முகவருடன் பேச அனுமதிக்க, [பாடம் 11: குரல் முகவர்கள்](../lesson-11-voice-agents/README.md).

## ஆதாரங்கள்

- [Foundry Agent Service மேலோட்டம்](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service-இல் உள்ள prompt முகவர்கள்](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [prompt முகவர்களுடன் Microsoft Copilot harness-ஐப் பயன்படுத்துதல் (முன்னோட்டம்)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness அறிவிப்பும் ஹோஸ்ட் செய்யப்பட்ட முகவர் மீள்திறனும்](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio-வில் Microsoft Copilot harness மூலம் இயக்கப்படும் முகவர்கள்](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot-க்கான அறிவிப்புசார் மற்றும் தனிப்பயன் இயந்திர முகவர்களை ஒப்பிடுதல்](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service-உடனான Microsoft Agent Framework ஒருங்கிணைப்பு](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry-இல் பங்கு-அடிப்படையிலான அணுகல் கட்டுப்பாடு](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**மறுப்பு**:
இந்த ஆவணம் AI மொழிபெயர்ப்பு சேவை [Co-op Translator](https://github.com/Azure/co-op-translator) பயன்படுத்தி மொழிபெயர்க்கப்பட்டுள்ளது. நாங்கள் துல்லியத்திற்காக முயற்சி செய்துள்ளோம், ஆனால் தானாக செய்யப்படும் மொழிபெயர்ப்புகளில் பிழைகள் அல்லது தவறுகள் இருக்கலாம் என்பதை கவனத்தில் கொள்ளவும். அசல் ஆவணம் அதன் தாய்மொழியில் அதிகாரப்பூர்வ ஆதாரமாக கருதப்பட வேண்டும். முக்கியமான தகவல்களுக்கு, தொழில்நுட்பமான மனித மொழிபெயர்ப்பு பரிந்துரைக்கப்படுகிறது. இந்த மொழிபெயர்ப்பைப் பயன்படுத்துவதால் ஏற்படும் எந்த தவறான புரிதல்கள் அல்லது தவறான விளக்கத்திற்கும் நாங்கள் பொறுப்பில்வில்லை.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->