# பாடம் 14: Foundry முகவர்களுக்கான நீண்டகால நினைவகம் மற்றும் மீண்டும் பயன்படுத்தக்கூடிய திறன்கள் (முன்னோட்டம்)

> **நிலை: முன்னோட்டம். கற்றல் பக்கம் கடைசியாகச் சரிபார்க்கப்பட்டது: 10 டிசம்பர் 2026.** நினைவகச் சேமிப்பகங்கள், நினைவகத் தேடல் கருவி, Foundry
> திறன்கள் மற்றும் Microsoft Copilot harness ஆகியவை அனைத்தும் முன்னோட்ட அம்சங்கள். பெயர்கள், வரம்புகள் மற்றும் பிராந்தியங்கள்
> மாறக்கூடும். பார்க்கவும்: [Microsoft Azure முன்னோட்டங்களுக்கான கூடுதல் பயன்பாட்டு விதிமுறைகள்](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## நீங்கள் கற்றுக்கொள்வது

- ஒரு **நினைவகச் சேமிப்பகம்** உரையாடல்களுக்கு இடையிலும் பயனரைப் பற்றிய தகவல்களை எவ்வாறு வைத்திருக்கிறது, மேலும் அது
  உரையாடல் சேமிப்பகத்திலிருந்து எவ்வாறு வேறுபடுகிறது என்பதை [பாடம் 5](../lesson-5-hosted-agents-production/README.md).
- பயனருக்கு ஏற்ப நினைவகத்தை எவ்வாறு வரையறுப்பது, நினைவகத் தேடல் கருவியைப் பயன்படுத்தி அதை முகவருடன் இணைப்பது, மேலும்
  பயனரின் நினைவகங்களை நீக்குவது எப்படி என்பதைக் கற்றுக்கொள்வீர்கள்.
- எவ்வாறு உருவாக்குவது என்பதைக் கற்றுக்கொள்வீர்கள்: **திறன்** (பதிப்பிடப்பட்ட `SKILL.md` தொகுப்பு), பதிப்பு 2-ஐ வெளியிட்டு, குறிப்பிட்ட
  பதிப்பை முகவருடன் இணைப்பது.
- திறன்கள், நீங்கள் நிர்வகித்த கருவிகள் மற்றும் MCP சேவையகங்களிலிருந்து எவ்வாறு வேறுபடுகின்றன என்பதை [பாடம் 6](../lesson-6-toolbox/README.md).

## முன்தேவைகள்

| தேவை | விவரம் |
|------|--------|
| Foundry திட்டம் | நினைவகத்தை ஆதரிக்கும் பிராந்தியத்தில் உள்ள Microsoft Foundry திட்டம் (மற்றும் திறனை இணைக்கும் படிக்கான Copilot harness). இவற்றைச் சரிபார்க்கவும்: [ஆதாரங்கள்](#sources). |
| பங்கு | திட்டத்தில் Foundry User |
| அரட்டை மாதிரி | ஒரு `gpt-5.1` பணியமர்த்தல் (`FOUNDRY_MODEL`) |
| உட்பொதிப்பு மாதிரி | அதே திட்டத்தில் ஓர் உட்பொதிப்பு பணியமர்த்தல் (`MEMORY_EMBEDDING_MODEL`). Learn எடுத்துக்காட்டில் பயன்படுத்தப்படுவது `text-embedding-3-small`. தேர்வு செய்வதற்கு முன், மாதிரி ஓய்வுபெறும் அட்டவணையைச் சரிபார்க்கவும். |
| கருவிகள் | Python 3.12+, Azure CLI-இல் உள்நுழைந்திருக்க வேண்டும் (`az login`), `azd` 1.40.2 அல்லது அதற்குப் பிந்தைய பதிப்பு; மேலும் `azure.ai.skills` 1.0.1 நீட்டிப்பு |
| தொகுப்புகள் | `pip install -r requirements.txt` (பயன்படுத்துகிறது `azure-ai-projects` 2.11.0) |
| செலவு | உட்பொதிப்பு பணியமர்த்தல், மாதிரி அழைப்புகள் மற்றும் நினைவகப் பிரித்தெடுத்தலுக்கு கட்டணம் விதிக்கப்படும். கொள்ளளவைக் குறைவாக வைத்திருந்து, முடிவில் சுத்தம் செய்யவும். |

## 1. கருத்துகள்

### நினைவகம் மற்றும் உரையாடல் வரலாறு

| | உரையாடல் சேமிப்பகம் (பாடம் 5) | நினைவகச் சேமிப்பகம் (இந்தப் பாடம், முன்னோட்டம்) | நீங்களே சேமிக்கும் வரலாறு |
|---|---|---|---|
| இதில் இருக்கும் | ஒரு உரையாடலின் ஒவ்வொரு பரிமாற்றமும் | சுருக்கப்பட்ட பயனர் தகவல்கள், சுருக்கங்கள் மற்றும் கற்றுக்கொண்ட வழிமுறைகள் | நீங்கள் வடிவமைப்பது எதுவோ அதுவே |
| கால அளவு | ஒரு உரையாடல் | உரையாடல்களைக் கடந்து, இதைப் பயன்படுத்தி அடையாளப்படுத்தப்படும் `scope` | நீங்கள் அதை நீக்கும் வரை |
| பிரித்தெடுத்தல் | எதுவுமில்லை (மீள்பார்வை) | அரட்டை மாதிரியால் தானாகவே செய்யப்படும்; பின்னர் தேடலுக்காக உட்பொதிக்கப்படும் | நீங்கள் எழுதுவது |
| தேவையானவை | உரையாடல் ID | அரட்டை மாதிரி, உட்பொதிப்பு மாதிரி, ஒவ்வொரு பயனருக்குமான வரம்பு | தரவுத்தளமும் மீட்டெடுப்புக் குறியீடும் |
| நீக்கு | உரையாடலை நீக்கவும் | `delete_scope` ஒரு பயனருக்கானதை நீக்கவும் அல்லது சேமிப்பகத்தை நீக்கவும் | உங்கள் குறியீடு |

முகவர் ஒருவரைப் பற்றி *கற்றுக்கொண்ட* தகவல்களுக்கு நினைவகத்தைப் பயன்படுத்தவும். தேர்ந்தெடுக்கப்பட்ட
நிறுவன அறிவுக்காக Foundry IQ அல்லது AI Search-ஐயும், பயனரின் சொந்த ஆவணத் தேடலுக்காக கோப்பு தேடலையும் பயன்படுத்தவும்.

### திறன்கள், கருவிகள் மற்றும் MCP

| | கருவி அல்லது MCP சேவையகம் ([பாடம் 6](../lesson-6-toolbox/README.md)) | திறன் (இந்தப் பாடம், முன்னோட்டம்) |
|---|---|---|
| இது என்ன | அழைக்கக்கூடிய முடிவுப்புள்ளி; அது *செய்யும்* ஏதோ ஒன்றை | ஒரு கோப்புறை; அதில் `SKILL.md` மாதிரியிடம் கூறும் *எப்படி* ஏதாவது ஒன்றைச் செய்வது என்று |
| பதிப்பாக்கம் | கருவிப்பெட்டிப் பதிப்புகள் | மாறாத திறன் பதிப்புகள் மற்றும் மாற்றக்கூடிய இயல்புநிலை |
| குறியீட்டை இயக்குமா | ஆம், சேவையகத்தில் | இல்லை, இது வழிமுறைகள் (மேலும் விருப்பத் தேர்வான குறிப்புக் கோப்புகள்) |

Microsoft Copilot harness-ஐப் பயன்படுத்தும் prompt முகவரில் ஒரு திறனைப் பதிப்பிட்டு இணைக்கலாம் (முன்னோட்டம்), அல்லது இதனுடன் இணைக்கலாம்:
ஒரு கருவிப்பெட்டி, அல்லது முகவர் திட்டத்தில் பதிவிறக்கலாம்.

## 2. நினைவகம்

### உட்பொதிப்பு பணியமர்த்தலை உருவாக்குதல்

நினைவகச் சேமிப்பகத்திற்கு ஓர் உட்பொதிப்பு பணியமர்த்தல் தேவை. உங்கள் Foundry கணக்கில் ஒன்றை உருவாக்கவும் (பணியமர்த்தல்கள் அமைந்திருப்பது
கணக்கில்; சந்தாவில் அல்ல). இந்தப் பாடத்திற்கு கொள்ளளவு 1 போதுமானது. உங்கள் பிராந்தியத்தில் `Standard` கிடைக்கவில்லை என்றால்
பயன்படுத்தவும்: `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### சூழலை அமைத்தல்

நகலெடுத்து `.env.example`விவரங்களை நிரப்பி ஏற்றுமதி செய்யவும். ஒரு அமர்வுக்கான எடுத்துக்காட்டு:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### சேமிப்பகத்தையும் முகவரையும் உருவாக்கி, பின்னர் செயல்விளக்கத்தை இயக்கவும்

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` நினைவகச் சேமிப்பகத்தை உருவாக்குகிறது (`MemoryStoreDefaultDefinition` உங்கள் அரட்டை மற்றும் உட்பொதிப்பு மாதிரிகளுடன்,
பயனர் சுயவிவரமும் அரட்டைச் சுருக்கமும் இயக்கப்பட்ட நிலையில்) மேலும் ஒரு prompt முகவரை `MemorySearchPreviewTool`உருவாக்குகிறது. கருவியின்
வரம்பு `{{$userId}}`ஆகும்; இதை ஒவ்வொரு அழைப்பிலும் நீங்கள் அனுப்பும் `x-memory-user-id` தலைப்பிலிருந்து Foundry நிரப்புகிறது.

`demo` மூன்று உரையாடல்களை இயக்குகிறது:

1. ஆலிஸ் தான் சைவ உணவாளர் என்றும், கருமையாக வறுத்த காபியை விரும்புவதாகவும், Python-இல் வேலை செய்வதாகவும் கூறுகிறார்.
2. ஸ்கிரிப்ட் காத்திருக்கிறது **ஒருமுறை** (இயல்புநிலை 70 வினாடிகள்) ஏனெனில் பிரித்தெடுத்தல் ஒத்திசைவற்றது; மேலும் தாமதப்படுத்தப்பட்டு ஒருங்கிணைக்கப்படுகிறது.
   `update_delay`.
3. ஆலிஸுக்கான முற்றிலும் புதிய உரையாடலில் என்ன ஆர்டர் செய்யலாம் எனக் கேட்கப்படுகிறது. முகவர் அவரைப் பற்றிய தகவல்களை நினைவுகூருகிறது.
4. பாபுக்கான புதிய உரையாடலில் அதே கேள்வி கேட்கப்படுகிறது. அவரைப் பற்றி முகவருக்கு எதுவும் தெரியாது.

காணப்பட்ட வெளியீடு (சுருக்கப்பட்டது):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### பயனரின் நினைவுகளைப் பார்வையிட்டு நீக்குதல்

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

ஐந்து உருப்படிகளில் சுயவிவரத் தகவல்கள், அரட்டைச் சுருக்கம் மற்றும் இரண்டு *செயல்முறை சார்ந்த* உருப்படிகள் (கற்றுக்கொண்ட
வழிமுறைகள்). செயல்முறை நினைவகம் இயல்பாகவே இயக்கப்பட்டிருக்கும்; எனவே நீங்கள் உள்ளிட்ட தகவல்களைவிட அதிகமாக எதிர்பார்க்கவும்.

### தனியுரிமையும் பாதுகாப்பும்

- நினைவகச் சேமிப்பகங்களில் தனிப்பட்ட தரவு இருக்கும். எவை சேமிக்கப்படுகின்றன என்பதைப் பயனர்களுக்குத் தெரிவித்து, அவற்றை நீக்குவதற்கான வழியையும் வழங்கவும்
  (`delete_scope` ஒவ்வொரு பயனருக்கும்; சேமிப்பகத்தை நீக்கிய பிறகு மீட்டெடுக்க முடியாது).
- பயன்படுத்தவும் `user_profile_details` முக்கியமான தரவைத் தவிர்க்க, மேலும் `default_ttl_seconds` (உருவாக்கும்போதே அமைக்கவும்)
  தானியங்கி காலாவதிக்காக.
- prompt injection மூலம் நினைவகத்தில் தவறான தகவல்களைச் சேர்க்கலாம். Content Safety-ஐப் பயன்படுத்தி, எதிர்மறைச் சூழல்களிலும் சோதிக்கவும்.
- வரம்புகள்: ஒரு சேமிப்பகத்திற்கு 100 வரம்புகள், ஒவ்வொரு வரம்பிற்கும் 10,000 நினைவுகள். VNet-இல் ஆதரிக்கப்படாது.

## 3. திறன்கள்

இந்தக் கோப்புறையில் உள்ள இரண்டு திறன் பதிப்புகள் `skills/dev-onboarding/v1` மற்றும் `v2`ஆகும். பதிப்பு 2-இல்
கட்டாயப் பாதுகாப்புப் பயிற்சிப் படி சேர்க்கப்பட்டுள்ளது. ஒவ்வொரு கோப்புறையிலும் `SKILL.md` இருக்க வேண்டும்; அதில் `name` மற்றும் `description` முன்
தகவல்கள் (இரண்டும் மேற்கோளின்றி இருக்க வேண்டும்; பெயரில் சிற்றெழுத்துகள், இலக்கங்கள் மற்றும் ஹைபன்கள் மட்டுமே இருக்கலாம்; அதிகபட்சம் 64 எழுத்துகள்).

### azd மூலம்

கட்டளைக் குழுவின் பெயர் `azd ai skill` (ஒருமை)ஆகும். முன்தகவல் `name` திறனின் பெயருடன் பொருந்த வேண்டும்;
எனவே நீங்கள் உருவாக்கும் திறனுக்குப் பொருந்தும் `name` கொண்ட கோப்புறையின் நகலைப் பயன்படுத்தவும்.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` ஏற்கெனவே உள்ள பதிப்பை ஒருபோதும் மாற்றாது; அடுத்த பதிப்பை உருவாக்கும். `--set-default-version` இதை மாற்றுகிறது:
பின்வாங்குவதற்கான இயல்புநிலை.

### SDK மூலம்

`manage_skill.py` பயன்படுத்துவது `project.beta.skills`ஆகும். இது கோப்புறையை ZIP கோப்பாக்குகிறது (இதனுடன் `SKILL.md` காப்பகத்தின்
மூலக் கோப்புறையில்), பெயரைச் சரிபார்த்து பதிவேற்றுகிறது.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

ஒரு பதிப்பைப் பதிவேற்றுவது அதையே இயல்புநிலையாகவும் அமைத்தது; எனவே பின்வாங்க விரும்பும்போது இயக்கவும்: `default` பின்வாங்க விரும்பும்போது.

### முகவருடன் இணைத்து கேள்வி கேட்பது

Microsoft Copilot harness-ஐ ஆதரிக்கும் பிராந்தியமும் திட்டமும் இணைப்புக்குத் தேவை (முன்னோட்டம்). இயல்புநிலை மாறும்போது முகவரும் மாறாமல் இருக்க, ஒரு
பதிப்பை நிலைநிறுத்தவும்:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

பதிப்பு 2-இன் பாதுகாப்புப் படி உட்பட, திறனின் சரிபார்ப்புப் பட்டியலைப் பதில் பின்பற்றியது. Harness முகவர்களை
அவற்றின் சொந்த முகவர் முடிவுப்புள்ளி வழியாக மட்டுமே அணுகலாம்; ஒவ்வொரு அழைப்பிலும் உரையாடல் தேவை. இதை
`ask` கையாளுகிறது.

## 4. சுத்தம் செய்தல்

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API-ஐப் பயன்படுத்தி திறன் முகவரை நீக்கவும் (`force`), பின்னர் உட்பொதிப்பு பணியமர்த்தலை நீக்கவும்:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## சிக்கல் தீர்த்தல்

| அறிகுறி | தீர்வு |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | பயன்படுத்தவும் `--sku-name GlobalStandard`. |
| ஆலிஸின் இரண்டாவது அமர்வில் நினைவுகூரப்படவில்லை | பிரித்தெடுத்தல் ஒத்திசைவற்றது. இதைவிட அதிக நேரம் காத்திருக்கவும்: `MEMORY_UPDATE_DELAY`, அல்லது இதை அதிகரிக்கவும்: `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` அங்கீகாரப் பிழையுடன் தோல்வியடைகிறது | azd தனியாகவே உள்நுழைவைப் பராமரிக்கிறது: இதை இயக்கவும்: `azd auth login`. SDK ஸ்கிரிப்ட் பயன்படுத்துவது `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | பயன்படுத்தவும் `get_openai_client(agent_name=...)` இதற்குப் பதிலாக `manage_skill.py ask` அதையே செய்கிறது. |
| `conversation parameter is required` | முதலில் உரையாடலை உருவாக்கி, அதன் ID-ஐ வழங்கவும். |
| திறன் பதிவேற்றம் நிராகரிக்கப்பட்டது | மேற்கோள்களின்றி இருக்க வேண்டும் `name` மற்றும் `description`, பெயர் திறனின் பெயருடன் பொருந்த வேண்டும்; அதிகபட்சம் 512 கோப்புகள். |

## எது சரிபார்க்கப்பட்டது

**நேரடியாகச் சரிபார்க்கப்பட்டது (10 டிசம்பர் 2026, தற்காலிகத் திட்டம், North Central US):** உட்பொதிப்பு பணியமர்த்தலை உருவாக்குதல்,
நினைவகச் சேமிப்பகம் மற்றும் முகவரை உருவாக்குதல்; ஒரு பயனருக்கான உரையாடல்களுக்கிடையே நினைவுகூரப்படுவதையும், மற்றொரு பயனரிடமிருந்து தனிமைப்படுத்தப்படுவதையும் சோதித்தல்;
`search_memories`, `delete_scope`சேமிப்பகத்தையும் முகவரையும் நீக்குதல்; SDK திறனை உருவாக்குதல், இரண்டாவது பதிப்பை உருவாக்குதல், பட்டியலிடுதல்,
பதிப்புகள், இயல்புநிலையை மாற்றுதல், Copilot harness முகவருடன் இணைத்தல், ஒரு `ask`மேலும் நீக்குதல்; உட்பொதிப்பு
பணியமர்த்தலை நீக்குதல்.

**நேரடியாகச் சரிபார்க்கப்படவில்லை:** இவற்றை `azd ai skill` கட்டளைகள் (சோதனை
சூழலில் azd அங்கீகாரம் தோல்வியடைந்ததால், CLI உதவியை மட்டும் கொண்டு ஆஃப்லைனில் சரிபார்க்கப்பட்டன), `azd ai skill download`, மேலும்
கருவிப்பெட்டியுடன் திறனை இணைத்தல்.

**ஆஃப்லைன்:** `tests/test_memory_and_skills.py` திறனின் முன்தகவல்களையும் பதிப்புகளையும், README
கட்டளைகளையும் மாதிரி உதவிக் கருவிகளையும் நெட்வொர்க் இல்லாமல் சரிபார்க்கிறது.

## ஆதாரங்கள்

- [Foundry Agent Service-இல் நினைவகம்](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [நினைவகத்தை உருவாக்கிப் பயன்படுத்துதல்](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [திறன்கள்](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot harness-உடன் கருவிகளையும் திறன்களையும் பயன்படுத்துதல்](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [மாதிரி ஓய்வுபெறும் அட்டவணை](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills வடிவம்](https://agentskills.io)

## அடுத்த படிகள்

மீண்டும் செல்லவும்: [பாடம் 5](../lesson-5-hosted-agents-production/README.md) உரையாடல் சேமிப்பகத்தைப் பற்றி அறிய, அல்லது
செல்லவும்: [பாடம் 6](../lesson-6-toolbox/README.md) கருவிகளை நிர்வகித்து, திறன்களை கருவிப்பெட்டியுடன் இணைப்பது பற்றி அறிய.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**மறுப்பு**:
இந்த ஆவணம் AI மொழிபெயர்ப்பு சேவை [Co-op Translator](https://github.com/Azure/co-op-translator) பயன்படுத்தி மொழிபெயர்க்கப்பட்டுள்ளது. நாங்கள் துல்லியத்திற்காக முயற்சி செய்துள்ளோம், ஆனால் தானாக செய்யப்படும் மொழிபெயர்ப்புகளில் பிழைகள் அல்லது தவறுகள் இருக்கலாம் என்பதை கவனத்தில் கொள்ளவும். அசல் ஆவணம் அதன் தாய்மொழியில் அதிகாரப்பூர்வ ஆதாரமாக கருதப்பட வேண்டும். முக்கியமான தகவல்களுக்கு, தொழில்நுட்பமான மனித மொழிபெயர்ப்பு பரிந்துரைக்கப்படுகிறது. இந்த மொழிபெயர்ப்பைப் பயன்படுத்துவதால் ஏற்படும் எந்த தவறான புரிதல்கள் அல்லது தவறான விளக்கத்திற்கும் நாங்கள் பொறுப்பில்வில்லை.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->