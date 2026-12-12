# பாடம் 14: Foundry முகவர்களுக்கான நீண்டகால நினைவகம் மற்றும் மீண்டும் பயன்படுத்தக்கூடிய திறன்கள் (முன்னோட்டம்)

> **நிலை: முன்னோட்டம். கற்றல் பக்கம் 10 டிசம்பர் 2026 அன்று சரிபார்க்கப்பட்டது.** நினைவகச் சேமிப்பகங்கள், நினைவகத் தேடல் கருவி, Foundry
> திறன்கள் மற்றும் Microsoft Copilot harness ஆகியவை அனைத்தும் முன்னோட்ட அம்சங்கள். பெயர்கள், வரம்புகள் மற்றும் பிராந்தியங்கள்
> மாறக்கூடும். பார்க்கவும் [Microsoft Azure முன்னோட்டங்களுக்கான கூடுதல் பயன்பாட்டு விதிமுறைகள்](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## நீங்கள் கற்றுக்கொள்வது

- ஒரு **நினைவகச் சேமிப்பகம்** உரையாடல்களுக்கு இடையிலும் பயனரைப் பற்றிய தகவல்களை எவ்வாறு வைத்திருக்கிறது, மேலும் அது
  உரையாடல் சேமிப்பகத்திலிருந்து எவ்வாறு வேறுபடுகிறது என்பதை [பாடம் 5](../lesson-5-hosted-agents-production/README.md).
- ஒரு பயனருக்கு நினைவகத்தை எவ்வாறு வரையறுப்பது, நினைவகத் தேடல் கருவி மூலம் அதை முகவருடன் இணைப்பது, மேலும்
  பயனரின் நினைவகங்களை நீக்குவது.
- ஒரு **திறன் தொகுப்பை** (பதிப்பிடப்பட்ட `SKILL.md` தொகுப்பாக)எவ்வாறு உருவாக்குவது, பதிப்பு 2-ஐ வெளியிடுவது, மேலும் ஒரு குறிப்பிட்ட
  பதிப்பை முகவருடன் இணைப்பது.
- திறன் தொகுப்புகள், நீங்கள் நிர்வகித்த கருவிகள் மற்றும் MCP சேவையகங்களிலிருந்து எவ்வாறு வேறுபடுகின்றன என்பதை [பாடம் 6](../lesson-6-toolbox/README.md).

## முன்நிபந்தனைகள்

| தேவை | விவரம் |
|------|--------|
| Foundry திட்டம் | நினைவகத்தை ஆதரிக்கும் பிராந்தியத்தில் உள்ள Microsoft Foundry திட்டம் (மேலும் திறன் தொகுப்பை இணைக்கும் படிக்கு Copilot harness)ஆகியவை தேவை. இவற்றைப் பார்க்கவும் [ஆதாரங்கள்](#sources). |
| பங்கு | திட்டத்தில் Foundry User |
| அரட்டை மாதிரி | ஒரு `gpt-5.1` வரிசைப்படுத்தல் (`FOUNDRY_MODEL`) |
| உட்பொதிவு மாதிரி | அதே திட்டத்தில் உள்ள உட்பதிவு வரிசைப்படுத்தல் (`MEMORY_EMBEDDING_MODEL`)ஆகும். Learn எடுத்துக்காட்டில் பயன்படுத்தப்படுவது `text-embedding-3-small`ஆகும். தேர்வு செய்வதற்கு முன் மாதிரி நீக்க அட்டவணையைப் பார்க்கவும். |
| கருவிகள் | Python 3.12+, Azure CLI-இல் உள்நுழைந்திருக்க வேண்டும் (`az login`), `azd` 1.40.2 அல்லது அதற்குப் பிந்தைய பதிப்பு; மேலும் `azure.ai.skills` 1.0.1 நீட்டிப்பு |
| தொகுப்புகள் | `pip install -r requirements.txt` (பயன்படுத்துகிறது `azure-ai-projects` 2.11.0) |
| செலவு | உட்பதிவு வரிசைப்படுத்தல், மாதிரி அழைப்புகள் மற்றும் நினைவகப் பிரித்தெடுத்தல் ஆகியவற்றுக்குக் கட்டணம் விதிக்கப்படும். திறனைச் சிறியதாக வைத்திருந்து, முடிவில் வளங்களைச் சுத்தம் செய்யவும். |

## 1. கருத்துகள்

### நினைவகம் மற்றும் உரையாடல் வரலாறு

| | உரையாடல் சேமிப்பகம் (பாடம் 5) | நினைவகச் சேமிப்பகம் (இந்தப் பாடம், முன்னோட்டம்) | நீங்களே சேமிக்கும் வரலாறு |
|---|---|---|---|
| இதில் இருப்பவை | ஒரு உரையாடலின் ஒவ்வொரு திருப்பமும் | சுருக்கப்பட்ட பயனர் உண்மைகள், சுருக்கங்கள் மற்றும் கற்றுக்கொண்ட வழிமுறைகள் | நீங்கள் வடிவமைப்பது எதுவாயினும் |
| கால அளவு | ஒரு உரையாடல் | உரையாடல்களுக்கு இடையே, ஒரு விசையால் அடையாளப்படுத்தப்படும் `scope` | நீங்கள் நீக்கும் வரை |
| பிரித்தெடுத்தல் | எதுவுமில்லை (மீள்பதிவு) | அரட்டை மாதிரியால் தானாகச் செய்யப்படுகிறது; பின்னர் தேடலுக்காக உட்பதிக்கப்படுகிறது | நீங்களே எழுதுகிறீர்கள் |
| தேவைகள் | உரையாடல் ID | அரட்டை மாதிரி, உட்பதிவு மாதிரி, ஒவ்வொரு பயனருக்கும் ஒரு வரம்பு | தரவுத்தளமும் மீட்டெடுப்புக் குறியீடும் |
| நீக்குதல் | உரையாடலை நீக்குங்கள் | `delete_scope` ஒரு பயனருக்கானதை, அல்லது சேமிப்பகத்தை நீக்குங்கள் | உங்கள் குறியீடு |

முகவர் ஒரு நபரைப் பற்றி *கற்றுக்கொண்ட* உண்மைகளுக்கு நினைவகத்தைப் பயன்படுத்துங்கள். தொகுக்கப்பட்ட
நிறுவன அறிவுக்கு Foundry IQ அல்லது AI Search-ஐயும், பயனரின் சொந்த ஆவணங்களுக்குக் கோப்புத் தேடலையும் பயன்படுத்துங்கள்.

### திறன் தொகுப்புகள், கருவிகள் மற்றும் MCP

| | கருவி அல்லது MCP சேவையகம் ([பாடம் 6](../lesson-6-toolbox/README.md)) | திறன் தொகுப்பு (இந்தப் பாடம், முன்னோட்டம்) |
|---|---|---|
| இது என்ன | அழைக்கக்கூடிய ஒரு முடிவுப்புள்ளி; அது *செய்யும்* ஏதோ ஒன்றை | ஒரு கோப்புறை; அதில் `SKILL.md` மாதிரியிடம் *எப்படி* ஏதோ ஒன்றைச் செய்ய வேண்டும் என்று கூறும் |
| பதிப்பாக்கம் | கருவிப்பெட்டிப் பதிப்புகள் | மாற்றமுடியாத திறன் தொகுப்புப் பதிப்புகள் மற்றும் நகர்த்தக்கூடிய இயல்புநிலைப் பதிப்பு |
| குறியீட்டை இயக்குமா | ஆம், சேவையகத்தில் | இல்லை, இதில் இருப்பவை வழிமுறைகள் (மேலும் விருப்பத்தேர்வு குறிப்பு கோப்புகள்) |

Microsoft Copilot harness-ஐப் பயன்படுத்தும் prompt முகவரில் ஒரு திறன் தொகுப்பைக் குறிப்பிட்ட பதிப்பாகப் பொருத்தலாம் (முன்னோட்டம்), இணைக்கலாம்
ஒரு கருவிப்பெட்டியில், அல்லது முகவர் திட்டத்தில் பதிவிறக்கலாம்.

## 2. நினைவகம்

### உட்பதிவு வரிசைப்படுத்தலை உருவாக்குதல்

நினைவகச் சேமிப்பகத்துக்கு உட்பதிவு வரிசைப்படுத்தல் தேவை. உங்கள் Foundry கணக்கில் ஒன்றை உருவாக்கவும் (வரிசைப்படுத்தல்கள் இருப்பது
சந்தாவில் அல்ல, கணக்கில்)ஆகும். இந்தப் பாடத்துக்கு திறன் 1 போதுமானது. உங்கள் பிராந்தியத்தில் `Standard` வழங்கப்படவில்லை என்றால்
பயன்படுத்தவும் `GlobalStandard`.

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

### சுற்றுச்சூழலை அமைத்தல்

நகலெடுத்து `.env.example`அதில் மதிப்புகளை நிரப்பி, ஏற்றுமதி செய்யவும். ஒரு அமர்வுக்கான எடுத்துக்காட்டு:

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

### சேமிப்பகத்தையும் முகவரையும் உருவாக்கி, பிறகு செயல்விளக்கத்தை இயக்கவும்

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` நினைவகச் சேமிப்பகத்தை உருவாக்குகிறது (`MemoryStoreDefaultDefinition` உங்கள் அரட்டை மற்றும் உட்பதிவு மாதிரிகளுடன்,
பயனர் சுயவிவரமும் அரட்டைச் சுருக்கமும் இயக்கப்பட்ட நிலையில்) மேலும் prompt முகவரையும் `MemorySearchPreviewTool`உருவாக்குகிறது. கருவியின்
வரம்பு `{{$userId}}`ஆகும்; ஒவ்வொரு அழைப்பிலும் நீங்கள் அனுப்பும் `x-memory-user-id` தலைப்பிலிருந்து Foundry இதை நிரப்புகிறது.

`demo` மூன்று உரையாடல்களை இயக்குகிறது:

1. ஆலிஸ், தான் சைவ உணவு உண்பவர், டார்க் ரோஸ்ட் காபியை விரும்புபவர், மேலும் Python-இல் பணிபுரிபவர் என்று கூறுகிறார்.
2. ஸ்கிரிப்ட் காத்திருக்கிறது **ஒருமுறை** (இயல்பாக 70 வினாடிகள்) ஏனெனில் பிரித்தெடுத்தல் ஒத்திசைவற்றது, மேலும்
   `update_delay`.
3. ஆலிஸுக்கான முற்றிலும் புதிய உரையாடலில் என்ன ஆர்டர் செய்யலாம் என்று கேட்கப்படுகிறது. முகவர் அவரது தகவல்களை நினைவுகூருகிறது.
4. பாப்புக்கான புதிய உரையாடலில் அதே கேள்வி கேட்கப்படுகிறது. அவரைப் பற்றி முகவருக்கு எதுவும் தெரியாது.

கவனிக்கப்பட்ட வெளியீடு (சுருக்கப்பட்டது):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### பயனரின் நினைவகங்களை ஆய்வு செய்து நீக்குதல்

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

ஐந்து உருப்படிகளில் சுயவிவர உண்மைகள், அரட்டைச் சுருக்கம் மற்றும் இரண்டு *செயல்முறை சார்ந்த* உருப்படிகள் (கற்றுக்கொண்ட
வழிமுறைகள்)இயல்பாகவே செயல்முறை நினைவகம் இயக்கப்பட்டிருப்பதால், நீங்கள் உள்ளிட்ட உண்மைகளைவிட அதிகமானவற்றை எதிர்பார்க்கவும்.

### தனியுரிமை மற்றும் பாதுகாப்பு

- நினைவகச் சேமிப்பகங்களில் தனிப்பட்ட தரவு இருக்கும். என்ன சேமிக்கப்படுகிறது என்பதைப் பயனர்களிடம் தெரிவித்து, அதை நீக்குவதற்கான வழியையும் வழங்குங்கள்
  (`delete_scope` ஒவ்வொரு பயனருக்கும்; சேமிப்பகத்தை நீக்கினால் அதை மீட்டெடுக்க முடியாது).
- பயன்படுத்தவும் `user_profile_details` முக்கியமான தரவைத் தவிர்க்கவும்; மேலும் `default_ttl_seconds` (உருவாக்கும்போது அமைக்கப்படும்)
  தானியங்கி காலாவதிக்காக.
- prompt injection மூலம் நினைவகத்தில் தவறான தகவல்கள் புகுத்தப்படலாம். Content Safety-ஐப் பயன்படுத்தி, எதிர்மறைச் சூழல்களிலும் சோதிக்கவும்.
- வரம்புகள்: ஒரு சேமிப்பகத்துக்கு 100 வரம்புகள், ஒவ்வொரு வரம்புக்கும் 10,000 நினைவுகள். VNet-இல் ஆதரிக்கப்படாது.

## 3. திறன் தொகுப்புகள்

இந்தக் கோப்புறையில் உள்ள இரண்டு திறன் தொகுப்புப் பதிப்புகள் `skills/dev-onboarding/v1` மற்றும் `v2`ஆகும். பதிப்பு 2,
கட்டாயமான பாதுகாப்புப் பயிற்சிப் படியைச் சேர்க்கிறது. ஒவ்வொரு கோப்புறையிலும் ஒரு `SKILL.md` உள்ளது; அதில் `name` மற்றும் `description` முன்
உரை (இரண்டும் மேற்கோள் குறியில்லாமல் இருக்க வேண்டும்; பெயரில் சிற்றெழுத்துகள், இலக்கங்கள் மற்றும் ஹைபன்கள் மட்டும் இருக்க வேண்டும்; அதிகபட்சம் 64 எழுத்துகள்).

### azd மூலம்

கட்டளைக் குழு `azd ai skill` (ஒருமை வடிவில்)இருக்கும். முன்-உரையில் உள்ள `name` திறன் தொகுப்பின் பெயருடன் பொருந்த வேண்டும்;
எனவே நீங்கள் உருவாக்கும் திறன் தொகுப்புக்குப் பொருந்தும் `name` கொண்ட கோப்புறையின் நகலைப் பயன்படுத்தவும்.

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

`update` ஏற்கெனவே உள்ள பதிப்பை ஒருபோதும் மாற்றாது; அடுத்த பதிப்பை உருவாக்கும். `--set-default-version` மீட்டெடுப்புக்காக
இயல்புநிலைப் பதிப்பை மாற்றுகிறது.

### SDK மூலம்

`manage_skill.py` பயன்படுத்துகிறது `project.beta.skills`. இது கோப்புறையைச் சுருக்கி (உடன் `SKILL.md` காப்பகத்தின்
மூலத்தில்)பெயரைச் சரிபார்த்து, பதிவேற்றுகிறது.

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

ஒரு பதிப்பைப் பதிவேற்றுவதும் அதை இயல்புநிலையாக மாற்றியது; எனவே மீண்டும் பழைய பதிப்புக்குச் செல்ல விரும்பினால் `default` இயக்கவும்.

### முகவருடன் இணைத்து கேள்வி கேட்பது

இணைப்பதற்கு Microsoft Copilot harness-ஐ ஆதரிக்கும் பிராந்தியமும் திட்டமும் தேவை (முன்னோட்டத்தை)உள்ளடக்கியது. ஒரு குறிப்பிட்ட
பதிப்பைப் பொருத்துங்கள்; இயல்புநிலை மாறும்போது முகவரும் மாறாமல் இருக்க:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

பதிலில் திறன் தொகுப்பின் சரிபார்ப்புப் பட்டியல் பின்பற்றப்பட்டது; அதில் பதிப்பு 2-இன் பாதுகாப்புப் படியும் அடங்கும். Harness முகவர்களை
அவற்றுக்கென உள்ள முகவர் முடிவுப்புள்ளி மூலமாக மட்டுமே அணுக முடியும்; ஒவ்வொரு அழைப்பிலும் உரையாடல் தேவைப்படுகிறது. இதை
`ask` நிர்வகிக்கிறது.

## 4. சுத்தம் செய்தல்

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API மூலம் திறன் தொகுப்பு முகவரை நீக்கி (`force`), பின்னர் உட்பதிவு வரிசைப்படுத்தலை நீக்கவும்:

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
| ஆலிஸின் இரண்டாவது அமர்வில் தகவல்கள் நினைவுகூரப்படவில்லை | பிரித்தெடுத்தல் ஒத்திசைவற்றது. இதைவிட அதிக நேரம் காத்திருக்கவும் `MEMORY_UPDATE_DELAY`, அல்லது அதிகரிக்கவும் `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` அங்கீகாரப் பிழையுடன் தோல்வியடைகிறது | azd தனியாக உள்நுழைவை நிர்வகிக்கிறது: இயக்கவும் `azd auth login`. SDK ஸ்கிரிப்ட் பயன்படுத்துவது `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | பயன்படுத்தவும் `get_openai_client(agent_name=...)` என `manage_skill.py ask` செய்கிறது. |
| `conversation parameter is required` | முதலில் உரையாடலை உருவாக்கி அதன் ID-ஐ வழங்கவும். |
| திறன் தொகுப்பு பதிவேற்றம் நிராகரிக்கப்பட்டது | மேற்கோள் குறியில்லாத `name` மற்றும் `description`பெயர் திறன் தொகுப்பின் பெயருடன் பொருந்த வேண்டும்; அதிகபட்சம் 512 கோப்புகள். |

## சரிபார்க்கப்பட்டது என்ன

**நேரடியாக (10 டிசம்பர் 2026, தற்காலிகத் திட்டம், North Central US):** உட்பதிவு வரிசைப்படுத்தலை உருவாக்குதல்,
நினைவகச் சேமிப்பகம் மற்றும் முகவர்; ஒரு பயனருக்கான உரையாடல்களுக்கு இடையே நினைவுகூர்தல், மற்றொரு பயனருக்கான தனிமைப்படுத்தல்;
`search_memories`, `delete_scope`, சேமிப்பகம் மற்றும் முகவர் நீக்கம்; SDK மூலம் திறன் தொகுப்பு உருவாக்கம், இரண்டாவது பதிப்பு, பட்டியல்,
பதிப்புகள், இயல்புநிலை மாற்றம், Copilot harness முகவருடன் இணைத்தல், ஒரு `ask`, மற்றும் நீக்கம்; உட்பதிவு
வரிசைப்படுத்தல் நீக்கம்.

**நேரடியாகச் சரிபார்க்கப்படவில்லை:** இதை `azd ai skill` கட்டளைகள் (சோதனைச் சூழலில் azd அங்கீகாரம் தோல்வியடைந்தது
எனவே அவை CLI உதவிக் குறிப்புகளுடன் ஒப்பிட்டு மட்டும் ஆஃப்லைனில் சரிபார்க்கப்பட்டன), `azd ai skill download`, மேலும்
ஒரு திறன் தொகுப்பை கருவிப்பெட்டியுடன் இணைத்தல்.

**ஆஃப்லைனில்:** `tests/test_memory_and_skills.py` திறன் தொகுப்பின் முன்-உரை மற்றும் பதிப்புகள், README
கட்டளைகள் மற்றும் மாதிரி உதவிக் கருவிகள் ஆகியவற்றை நெட்வொர்க் இல்லாமல் சரிபார்க்கிறது.

## ஆதாரங்கள்

- [Foundry Agent Service-இல் நினைவகம்](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [நினைவகத்தை உருவாக்கி பயன்படுத்துதல்](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [திறன் தொகுப்புகள்](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot harness உடன் கருவிகள் மற்றும் திறன் தொகுப்புகளைப் பயன்படுத்துதல்](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [மாதிரி நீக்க அட்டவணை](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills வடிவம்](https://agentskills.io)

## அடுத்த படிகள்

மீண்டும் செல்லவும் [பாடம் 5](../lesson-5-hosted-agents-production/README.md) உரையாடல் சேமிப்பகத்திற்காக, அல்லது
செல்லவும் [பாடம் 6](../lesson-6-toolbox/README.md) கருவிகளை நிர்வகித்து, திறன் தொகுப்புகளை ஒரு கருவிப்பெட்டியுடன் இணைக்க.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**மறுப்பு**:
இந்த ஆவணம் AI மொழிபெயர்ப்பு சேவை [Co-op Translator](https://github.com/Azure/co-op-translator) பயன்படுத்தி மொழிபெயர்க்கப்பட்டுள்ளது. நாங்கள் துல்லியத்திற்காக முயற்சி செய்துள்ளோம், ஆனால் தானாக செய்யப்படும் மொழிபெயர்ப்புகளில் பிழைகள் அல்லது தவறுகள் இருக்கலாம் என்பதை கவனத்தில் கொள்ளவும். அசல் ஆவணம் அதன் தாய்மொழியில் அதிகாரப்பூர்வ ஆதாரமாக கருதப்பட வேண்டும். முக்கியமான தகவல்களுக்கு, தொழில்நுட்பமான மனித மொழிபெயர்ப்பு பரிந்துரைக்கப்படுகிறது. இந்த மொழிபெயர்ப்பைப் பயன்படுத்துவதால் ஏற்படும் எந்த தவறான புரிதல்கள் அல்லது தவறான விளக்கத்திற்கும் நாங்கள் பொறுப்பில்வில்லை.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->