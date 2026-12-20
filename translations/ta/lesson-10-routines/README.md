# பாடம் 10: ரூட்டீன்கள் மூலம் அட்டவணைப்படி அல்லது நிகழ்வின்போது ஏஜென்ட்களை இயக்குதல் (முன்னோட்டம்)

> **முன்னோட்டம்.** ரூட்டீன்களும் `azd ai routine` நீட்டிப்பும் முன்னோட்டத்தில் உள்ளன; மாற்றங்கள் ஏற்படலாம். இந்தப் பாடம் 10 டிசம்பர் 2026 அன்று Microsoft Learn மற்றும் நேரடி சேவையுடன் சரிபார்க்கப்பட்டது (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

இதுவரை ஒவ்வொரு ஏஜென்ட் இயக்கத்தையும் நீங்களே தொடங்கினீர்கள். ஒரு **ரூட்டீன்** தூண்டுதல் செயல்படும்போது, நேரத்தில், cron அட்டவணைப்படி அல்லது நிகழ்வு வரும்போது, Microsoft Foundry உங்களுக்காக ஏஜென்டை இயக்கச் செய்கிறது. இந்தப் பாடத்தில் ஒரு சிறிய "நிலை அறிக்கைத் தொகுப்பு" ஏஜென்டை உருவாக்கி, ஒருமுறை இயங்கும் ரூட்டீன் மற்றும் cron ரூட்டீன் மூலம் இயக்கி, இயக்கங்களைப் பரிசோதித்து, அனைத்தையும் நீக்குவீர்கள்.

## சரிபார்க்கப்பட்டவை

| பகுதி | நிலை |
|------|--------|
| ஆஃப்லைன் சோதனைகள் (`tests/test_routines.py`): YAML ஸ்கீமா, குறைந்தபட்ச cron இடைவெளி, உதவி லாஜிக், README கட்டளைகள், அடையாளங்காட்டிகள் இல்லை | உள்ளூரில் வெற்றி; ஒவ்வொரு pull request-இலும் CI இவற்றை இயக்குகிறது |
| Python SDK மூலம் ஏஜென்ட் மற்றும் ரூட்டீன்களை உருவாக்குதல்; ஒருமுறை இயங்கும் ரூட்டீனும் `*/5` cron ரூட்டீனும் ஒவ்வொன்றாகச் செயல்பட்டு முடிந்தன; `enable`, `disable`, `dispatch`, `list`, `delete` | 10 டிசம்பர் 2026 அன்று நேரடியாக இயக்கப்பட்டது |
| `azd ai routine create --file`, `show`, `delete` | நேரடி இயக்கத்தில் `list` ரூட்டீன்கள் இருந்தபோதும் "No routines found" எனத் திருப்பியது; SDK-ஐப் பயன்படுத்தவும் `list` (பார்க்கவும் [சரிசெய்தல்](#troubleshooting)) |
| ரூட்டீன் இயக்கத்திற்கான ஏஜென்டின் பதிலைப் படித்தல் | **சரிபார்க்கப்படவில்லை.** இயக்கப் பதிவு ஒன்றை வழங்குகிறது `response_id`, ஆனால் எங்கள் சோதனையில் Responses API-யிலிருந்து அதைப் பெற முயன்றபோது 404 பிழை வந்தது |
| நிகழ்வு தூண்டுதல்கள் (`github_issue`, Teams `custom`) | **இயக்கப்படவில்லை.** அவற்றுக்கு GitHub அல்லது Teams இணைப்பு தேவை; Learn தகவல்களின் அடிப்படையில் மட்டுமே இங்கு விவரிக்கப்பட்டுள்ளன |
| `azd ai routine update`, மேலும் `create` உடன் `--trigger/--at/--time-zone` கொடிகள் | **நேரடியாக இயக்கப்படவில்லை** |

## கற்றல் நோக்கங்கள்

- ரூட்டீன் என்றால் என்ன, அது எது அல்ல என்பதை விளக்குதல்.
- ஒரு தூண்டுதலைத் தேர்ந்தெடுத்தல் (ஒருமுறை, மீண்டும் மீண்டும், நிகழ்வு) மற்றும் அதன் வரம்புகளைப் பின்பற்றுதல்.
- ரூட்டீனை YAML கோப்பாக எழுதுதல் அல்லது கட்டளை வரி அல்லது Python மூலம் உருவாக்குதல்.
- இயக்க வரலாற்றைப் படித்தல், ரூட்டீனை இடைநிறுத்துதல், மேலும் **அதை நீக்குதல்** இதனால் அது டோக்கன்களைச் செலவழிப்பதை நிறுத்தும்.

## முன்தேவைகள்

- பாடங்கள் 1-2 (ஒரு prompt ஏஜென்ட்) மேலும், ஹோஸ்ட் செய்யப்பட்ட சூழலுக்கு, [பாடம் 4](../lesson-4-agentdeployment/README.md) மற்றும் [பாடம் 5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry திட்டம்; அதில் ஒரு `gpt-5.1` deployment, இவற்றில் ஒன்றில் [ஆதரிக்கப்படும் பகுதி](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West, Switzerland West, Japan West, UAE North அல்லது Norway East அல்ல).
- திட்டத்தில் **Foundry User** பங்கு (அல்லது அதற்கு மேல்) இருக்க வேண்டும்.
- Python 3.12+, Azure CLI (`az login`) மற்றும் Azure Developer CLI (`azd`) ரூட்டீன்கள் நீட்டிப்புடன்: `azd ext install azure.ai.routines`.

> **செலவு.** நீங்கள் அதை நீக்கும் வரை ரூட்டீன் தொடர்ந்து இயங்கும்; ஒவ்வொரு இயக்கமும் மாதிரியை இயக்கும். நீங்கள் உருவாக்கும் ஒவ்வொரு ரூட்டீனையும் நீக்கவும். இதை [சுத்தம் செய்தல்](#clean-up) பகுதி கடைசியில் அல்ல, முதலில் நினைவில் கொள்ளுங்கள்.

## 1. ரூட்டீன் என்றால் என்ன

ரூட்டீன் என்பது சேமிக்கப்பட்ட விதி: **ஒரு தூண்டுதல்** மேலும் **ஒரு செயல்**. தூண்டுதல் செயல்படும்போது, நீங்கள் சேமித்த உள்ளீட்டுடன் Foundry உங்கள் ஏஜென்டை அழைக்கிறது. ரூட்டீன் என்பது இவற்றில் எதுவும் அல்ல:

| இது அல்ல | ஏன் |
|-----------|-----|
| ஒரு [A2A](../lesson-7-multi-agent-a2a/README.md) அழைப்பு | A2A என்பது நீங்கள் காத்திருக்கும்போது ஒரு ஏஜென்ட் மற்றொன்றை அழைப்பது. ரூட்டீனுக்கு அழைப்பவர் இல்லை: பின்னர் தளம் அழைப்பவராக இருக்கும். |
| உங்கள் கணினியில் இயங்கும் CI பணி அல்லது cron | உங்கள் மடிக்கணினி அணைக்கப்பட்டிருந்தாலும், ஏஜென்டின் அடையாளத்தைப் பயன்படுத்தி Foundry-இல் இது இயங்கும். |
| ஹோஸ்ட் செய்யப்பட்ட ஏஜென்டின் சொந்தச் சுழற்சி | ஹோஸ்ட் செய்யப்பட்ட ஏஜென்ட் அழைக்கப்படும்போது உங்கள் குறியீட்டை இயக்கும். ரூட்டீன் முடிவு செய்வது *எப்போது* அதை அழைக்க வேண்டும் என்பதையே. ஹோஸ்ட் செய்யப்பட்ட ஏஜென்ட்களுக்கான நினைவூட்டல் கருவி, அதற்குப் பதிலாக ஏஜென்ட் தன்னைத்தானே திட்டமிட அனுமதிக்கிறது. |

### தூண்டுதல்கள்

| தூண்டுதல் `type` | செயல்படும் நேரம் | வரம்புகள் |
|----------------|-------|--------|
| `schedule` | 5 புலங்கள் கொண்ட cron வெளிப்பாட்டின்படி | இயக்கங்களுக்கு இடையில் குறைந்தது 5 நிமிடங்கள் (சேவை நிராகரிக்கிறது `*/2 * * * *`); `time_zone` தேவை (IANA அல்லது Windows பெயர்) |
| `timer` | UTC நேர விலகலுடன் கூடிய ISO 8601 நேரத்தில் ஒருமுறை | ஒருமுறை மட்டும்; மீண்டும் நிகழாது |
| `github_issue` | ஒரு issue திறக்கப்படும்போது அல்லது மூடப்படும்போது | GitHub இணைப்பு, உரிமையாளர், repository மற்றும் `issue_event` |
| `custom` (Teams) | புதிய channel செய்தி வரும்போது | Teams இணைப்பும் channel விவரங்களும் தேவை |

### செயல், உள்ளீடு மற்றும் அடையாளம்

- செயல் `invoke_agent_responses_api` (Responses protocol) அல்லது `invoke_agent_invocations_api`. இலக்கை இவற்றில் ஒன்றை மட்டும் கொண்டு துல்லியமாகக் குறிப்பிடவும் `agent_name` அல்லது `agent_endpoint_id`. Prompt மற்றும் ஹோஸ்ட் செய்யப்பட்ட ஏஜென்ட்கள் செயல்படும்; workflow ஏஜென்ட்கள் செயல்படாது.
- `input` என்பது ஏஜென்ட் பெறும் உள்ளீடு. நிகழ்வு தூண்டுதல்களில் நிகழ்வுத் தரவு அதற்குப் பதிலாக வரும்.
- இயல்பாக, ரூட்டீன் இயக்கப்படுவது **ஏஜென்டின் அடையாளத்தில்**. `authorization.identity: creator` அதை உங்களைப் பயன்படுத்தி இயக்குகிறது; ஆனால் ரூட்டீனை உருவாக்கும்போது மட்டுமே இதை அமைக்க முடியும்.
- தோல்வியடைந்த dispatch-கள் மீண்டும் முயற்சிக்கப்படும் (அதிகபட்சம் 5 முயற்சிகள்). ஏஜென்ட் தனது பணியை முடிக்கும்போது அல்ல; அதன் endpoint 2xx நிலைக் குறியீட்டுடன் அழைப்பை ஏற்கும்போது இயக்கம் முடிந்ததாகக் குறிக்கப்படும்.

### YAML கோப்பா, கட்டளை வரியா?

| பயன்படுத்தவும் | எப்போது |
|-----|------|
| ஒரு YAML கோப்பு (`--file`, அல்லது `manage_routines.py create FILE`) | மதிப்பாய்வு செய்யக்கூடியது, மீண்டும் பயன்படுத்தக்கூடியது, மூலக் கட்டுப்பாட்டில் வைக்கக்கூடியது |
| கொடிகள் (`azd ai routine create --trigger ...`) | விரைவான சோதனை |

**கருவிகளுக்கு இடையே புலப் பெயர்கள் வேறுபடும்.** உள்ள கோப்புகள் [`routines/`](../../../lesson-10-routines/routines) camelCase பெயர்களைப் பயன்படுத்துகின்றன `azd` எதிர்பார்க்கிறது (`cronExpression`, `timeZone`, `agentName`). `azd` நிராகரிக்கப்பட்டது snake_case இல் `--file` எங்கள் சோதனையில். REST API மற்றும் Python SDK பயன்படுத்துவது snake_case (`cron_expression`), எனவே `manage_routines.py` உங்களுக்காக மாற்றுகிறது.

## 2. இலக்கு ஏஜென்டை உருவாக்குதல்

மாதிரி ஏஜென்டில் வழிமுறைகள் மட்டுமே உள்ளன: அது சில குறிப்புகளை மூன்று புள்ளிகள் கொண்ட நிலை அறிக்கைத் தொகுப்பாக மாற்றுகிறது. endpoint-ஐ அமைத்து, பின்னர் அதை உருவாக்கவும்.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. அனுப்பாமல் ரூட்டீனை முன்னோட்டமிடுதல்

`--dry-run` கோப்பைச் சரிபார்த்து (குறைந்தபட்ச cron இடைவெளி, நேர மண்டலம், ஒரு தூண்டுதல், ஒரு ஏஜென்ட் புலம்) SDK body-ஐ அச்சிடுகிறது. எதுவும் உருவாக்கப்படாது.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. ஐந்து நிமிடங்களுக்குப் பிறகு ஒருமுறை இயக்குதல்

`--run-in-minutes` கோப்பிலுள்ள ஒதுக்கிடத் தேதியை UTC-யில் "இப்போது + N நிமிடங்கள்" என மாற்றுகிறது.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

உருவாக்கிய உடனேயே, `runs` ஏற்கெனவே ஒரு இயக்கத்தைக் காட்டுகிறது; `Running` இந்த நிலையில் `queued`. நேரம் கடந்த பிறகு மீண்டும் இயக்கவும்: அது `Finished` / `completed`என மாறும்; அதில் `attempt_source` `timer_delivery`, ஒரு `response_id` மற்றும் ஒரு `task_id`இருக்கும். எங்கள் சோதனையில், தூண்டுதல் நேரத்திற்கு சுமார் ஒரு வினாடிக்குப் பிறகு இயக்கம் முடிந்தது.

ஒரு ரூட்டீனைத் தேவைக்கேற்ப இயக்கவும் `dispatch`; உள்ளீடு இந்த இயக்கத்திற்கு மட்டுமே பொருந்தும்:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. அட்டவணைப்படி இயக்கி, பின்னர் இடைநிறுத்துதல்

வாரநாள் ரூட்டீனை உருவாக்கி, பட்டியலிட்டு, பின்னர் முடக்கி மீண்டும் இயக்கவும். முடக்கப்பட்ட ரூட்டீன் ஒருபோதும் செயல்படாது.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

இரண்டு `*.disabled.yaml` கோப்புகளும் இதைப் பயன்படுத்தி உருவாக்கப்பட்ட ரூட்டீன்களைக் காட்டுகின்றன `enabled: false`: வெள்ளிக்கிழமை வாரச் சுருக்கம், மேலும் இதைப் பயன்படுத்தும் ஒன்று `authorization.identity: creator`. அவற்றை முடக்கப்பட்ட நிலையில் உருவாக்கி, இதைப் பயன்படுத்திப் படித்து `show`, உண்மையில் வேண்டும்போது மட்டுமே இயக்கவும்.

## 6. இதையே `azd`

`azd` அதே கோப்புகளைப் படிக்கிறது. கட்டளைகளுக்கு திட்ட endpoint தேவை (`-p`, அல்லது `azd ai project set`) மேலும் உள்நுழைந்த `az` அமர்வு. மெதுவான கணினியில், Azure CLI token தற்காலிகமாகச் சேமிக்கப்படும் வரை உள்நுழைவு பிழையால் முதல் அழைப்பு தோல்வியடையலாம்; `az account get-access-token` ஒருமுறை இயக்கி, மீண்டும் முயற்சிக்கவும்.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

விரைவான சோதனைகளுக்கு கொடிகள் பயன்படும்; எடுத்துக்காட்டாக `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. தூண்டுதல் வகை, செயல் வகை மற்றும் dispatch அடையாளத்தை உருவாக்கும்போது மட்டுமே அமைக்க முடியும்; `update` மீதமுள்ளவற்றை மாற்றுகிறது. முழுப் பட்டியலுக்கு இயக்கவும் `azd ai routine create --help` .

## சுத்தம் செய்தல்

முதலில் **ரூட்டீன்களை, அதன் பிறகு ஏஜென்டை நீக்கவும்**. மீதமுள்ள ரூட்டீன் இல்லாத ஏஜென்டைத் தொடர்ந்து அழைத்துக்கொண்டே இருக்கும்; அல்லது ஏஜென்ட் இருந்தால் டோக்கன்களைச் செலவழித்துக்கொண்டே இருக்கும். உருவாக்கப்படாத பெயர்களுக்கு "not found" எனப் பதிலளிக்கப்படும்.

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` ஏஜென்டை நீக்கும் முன், உங்களுக்குச் சொந்தமான எதுவும் அதில் இல்லை என்பதை உறுதிப்படுத்த வேண்டும்.

## ஆஃப்லைன் பகுதிகளைச் சோதித்தல்

repository-யின் மூலக் கோப்பகத்திலிருந்து: `python -m unittest discover -v -s tests -p test_routines.py`. இதற்கு Azure அணுகல் தேவையில்லை.

## சரிசெய்தல்

| அறிகுறி | காரணமும் தீர்வும் |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron இடைவெளி 5 நிமிடங்களுக்கும் குறைவு. இதைப் பயன்படுத்தவும் `*/5` அல்லது அதைவிட நீண்ட இடைவெளி. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | நீங்கள் `azd` உருவாக்கும் கட்டளைக்கு ஒரு snake_case கோப்பைக் கொடுத்துள்ளீர்கள். camelCase பயன்படுத்தவும், அல்லது இதைப் பயன்படுத்தி உருவாக்கவும் `manage_routines.py`. |
| `azd` தோல்வியடைகிறது; பிழை `AzureDeveloperCLICredential: exit status 1` | மெதுவான `az` token பெறுதல். இதை இயக்கவும் `az account get-access-token` ஒருமுறை, பின்னர் மீண்டும் முயற்சிக்கவும். |
| `azd ai routine list` "No routines found" எனக் கூறுகிறது | சேவையில் ரூட்டீன்கள் இருந்தபோதும் 1.0.0-இல் இது காணப்பட்டது. இதைப் பயன்படுத்தவும் `python manage_routines.py list`. |
| ஒருமுறை இயங்கும் ரூட்டீன் செயல்படவே இல்லை | `at` கடந்த காலத்தில் உள்ளது, UTC விலகல் இல்லை, அல்லது ரூட்டீன் முடக்கப்பட்டுள்ளது. |
| இயக்கத்தின் `response_id` | ஐப் பெறும்போது 404 பிழை `runs` எங்கள் சோதனையில் காணப்பட்டது; அதற்குப் பதிலாக இயக்கப் பதிவை இதிலிருந்து படிக்கவும் |
| அனுமதிப் பிழை | திட்டத்தில் உங்களுக்கு Foundry User பங்கு அல்லது அதற்கு மேல் தேவை. |

## அடுத்த படிகள்

- ரூட்டீன் இயக்கங்கள், செலவு மற்றும் தோல்விகளைக் கண்காணிக்கவும் [பாடம் 12: உற்பத்தி கண்காணிப்பு](../lesson-12-production-monitoring/README.md).
- ஏஜென்ட்-டு-ஏஜென்ட் அழைப்புகளுடன் ஒப்பிடவும் [பாடம் 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## ஆதாரங்கள்

- [ரூட்டீன்கள் மூலம் ஏஜென்ட்களை இயக்குதல் (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [ஹோஸ்ட் செய்யப்பட்ட ஏஜென்ட்களுக்கான நினைவூட்டல் கருவி (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**மறுப்பு**:
இந்த ஆவணம் AI மொழிபெயர்ப்பு சேவை [Co-op Translator](https://github.com/Azure/co-op-translator) பயன்படுத்தி மொழிபெயர்க்கப்பட்டுள்ளது. நாங்கள் துல்லியத்திற்காக முயற்சி செய்துள்ளோம், ஆனால் தானாக செய்யப்படும் மொழிபெயர்ப்புகளில் பிழைகள் அல்லது தவறுகள் இருக்கலாம் என்பதை கவனத்தில் கொள்ளவும். அசல் ஆவணம் அதன் தாய்மொழியில் அதிகாரப்பூர்வ ஆதாரமாக கருதப்பட வேண்டும். முக்கியமான தகவல்களுக்கு, தொழில்நுட்பமான மனித மொழிபெயர்ப்பு பரிந்துரைக்கப்படுகிறது. இந்த மொழிபெயர்ப்பைப் பயன்படுத்துவதால் ஏற்படும் எந்த தவறான புரிதல்கள் அல்லது தவறான விளக்கத்திற்கும் நாங்கள் பொறுப்பில்வில்லை.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->