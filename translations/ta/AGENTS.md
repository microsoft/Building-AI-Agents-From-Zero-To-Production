# AGENTS.md

AI குறியீட்டு முகவர்களுக்கான வழிகாட்டுதல் (மற்றும் மனிதப் பங்களிப்பாளர்களுக்கு) இந்தக் களஞ்சியத்தில் பணிபுரிபவர்கள். நீங்கள் இங்கு மாற்றங்களைச் செய்யும் தானியங்கி முகவராக இருந்தால்,
இந்தக் கோப்பை முதலில் படித்து, அதில் உள்ள வழிமுறைகளைப் பின்பற்றவும்.

## இந்தக் களஞ்சியம் பற்றிய விவரம்

**AI முகவர்களைத் தொடக்கத்திலிருந்து தயாரிப்பு நிலைக்கு உருவாக்குதல்** என்பது Microsoft-இன் ஒரு கற்றல் பாடநெறி. இது உருவாக்குநர்களுக்கு
AI முகவர்களை வடிவமைக்கவும், உருவாக்கவும், மதிப்பிடவும், வரிசைப்படுத்தவும் இயக்கவும் **Microsoft Foundry** ஐப் பயன்படுத்தி
**Microsoft Agent Framework (MAF)**. உள்ளடக்கம் தொடர்ச்சியான பாடங்களாக ஒழுங்கமைக்கப்பட்டுள்ளது; ஒவ்வொன்றிலும் ஒரு
`README.md` மற்றும் இயக்கக்கூடிய Python மாதிரிகள் உள்ளன.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

மூலக் கோப்பக ஆவணங்கள்: `README.md` (இங்கிருந்து தொடங்கவும்), `MIGRATION-GUIDE.md` (SDK இடம்பெயர்வு விவரங்கள்), `CHANGELOG.md`.

## முக்கிய விதிகள்

1. **ரகசியங்களை ஒருபோதும் commit செய்யாதீர்கள்.** இவை மட்டுமே `*.env.example` கோப்புகள் கண்காணிக்கப்படுகின்றன; உண்மையான `.env` கோப்புகள்
   git-ஆல் புறக்கணிக்கப்படுகின்றன. மாதிரிகள் அல்லது ஆவணங்களில் endpoint-கள், key-கள், token-கள் அல்லது இணைப்புச் சரங்களை நேரடியாகக் குறிப்பிடாதீர்கள்.
2. **இவற்றைத் தொடாதீர்கள் `translations/` அல்லது `translated_images/`.** இவை தானாக உருவாக்கப்படுகின்றன
   மொழிபெயர்ப்பு GitHub Action மூலம். இவற்றை ஒருபோதும் கைமுறையாகத் திருத்தாதீர்கள்; மூல மாற்றங்களை மேல்நிலைப் பாட
   கோப்புகளில் மட்டுமே செய்யுங்கள்.
3. **நீக்கப்பட்ட மாதிரிகளைப் பயன்படுத்தாதீர்கள்.** பயன்படுத்தவும் **`gpt-5.1`** உரையாடலுக்கு/மதிப்பீட்டிற்கும் **`gpt-5-codex`** குறியீட்டாக்கத்திற்கும்
   அறிமுகப்படுத்த **வேண்டாம்** பயன்பாட்டிலிருந்து நீக்கப்பட்ட மாதிரிகளை `gpt-4o`, `gpt-4.1`அல்லது வேறு ஏதேனும் ஓய்வுபெற்ற மாதிரியை; மேலும் பயன்படுத்தாதீர்கள் *GitHub Models-ஐ*
   (ஜூலை 30, 2026 அன்று ஓய்வுபெறுகிறது) — எல்லா மாதிரிகளும் Microsoft Foundry மூலம் வழங்கப்படுகின்றன.
4. **தற்போதைய SDK இடைமுகத்தைப் பயன்படுத்தவும்.** மாதிரிகள் இலக்காகக் கொள்கின்றன `agent-framework` (இதில் pin செய்யப்பட்ட `requirements.txt`)
   உடன் `FoundryChatClient` மற்றும் **Responses API-ஐ**. பழையவற்றை மீண்டும் அறிமுகப்படுத்தாதீர்கள்
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` முறைகளை.
5. **சொற்களஞ்சியத்தைப் புதுப்பித்த நிலையில் வைத்திருங்கள்**: *Microsoft Foundry* ("Azure AI Foundry" அல்ல), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## அமைத்தல்

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

தேவைகள்: **Python 3.12+**, இணையும் **Azure CLI**, மற்றும் அணுகல் **Microsoft Foundry** திட்டத்திற்கான
வரிசைப்படுத்தப்பட்ட GPT-5 தொடர் மாதிரியைக் கொண்டிருக்க வேண்டும். ஒவ்வொரு பாடத்தின் README-யிலும் அதற்கான முன்நிபந்தனைகளும் தேவையான சூழல் மாறிகளும் பட்டியலிடப்பட்டுள்ளன
அதற்குத் தேவையானவை (பாடம் சார்ந்தவற்றைப் பார்க்கவும் `.env.example` இருந்தால்).

## மாதிரிகளை இயக்குதல்

பாடம்-2-இன் பெரும்பாலான மாதிரிகள் உள்ளூர் **DevUI** தனியான ஒரு துறைமுகத்தில் (எடுத்துக்காட்டாக, 8090–8096); A2A
சேவையகம் பாடம் 7-இல் 9000 துறைமுகத்தில் கேட்கிறது. ஒவ்வொரு மாதிரியின் docstring-ஐச் சரிபார்க்கவும்/சரியான கட்டளைக்கு README-ஐப் பார்க்கவும்
மற்றும் துறைமுகத்தையும். மாதிரிகள் நேரடி Foundry endpoint-களை அழைப்பதால், அவற்றுக்குச் சரியான `.env` மற்றும் `az login`.

## மாற்றங்களைச் சரிபார்த்தல்

unit test தொகுப்பு இல்லை; சரிபார்ப்பு நிலையான முறையிலும் நேரடி முறையிலும் நடைபெறும்:

- **நிலையான சரிபார்ப்பு (commit செய்வதற்கு முன் வெற்றிபெற வேண்டும்):** ஒவ்வொரு மாதிரியையும் byte-compile செய்யவும்.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell-இல்:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown இணைப்புகள்:** CI `static` பணி இயக்குகிறது `markdown-link-check`
  (அமைப்பு: `.github/workflows/markdown-link-check-config.json`). புதிய வெளிப்புற இணைப்புகள் செயல்படுகிறதா என்பதைச் சரிபார்க்கவும்
  அணுகக்கூடியவையாக உள்ளனவா (HTTP 200).
- **Smoke test:** `.github/workflows/smoke-test-hosted-agent.yml` AI Smoke Test செயலை இயக்குகிறது
  வரிசைப்படுத்தப்பட்ட hosted agent-க்கு எதிராக (`workflow_dispatch`, OIDC). நேரடி முகவர் இயக்கங்களுக்கு Azure அணுகல் தேவை.

CI (`static` பணி) தானாகக் கண்டறிகிறது `.py` கோப்புகளை; எனவே திருத்தாமல் புதிய மாதிரிகளும் சேர்க்கப்படும்
workflow-ஐ. தோல்வியடையும் குறியீட்டை commit செய்யாதீர்கள் `py_compile`.

## commit நடைமுறைகள்

- தெளிவான, கட்டளை வடிவிலான செய்திகளுடன், குறிப்பிட்ட நோக்கமுள்ள commit-களை எழுதுங்கள்.
- முகவரின் உதவியுடன் செய்யப்பட்ட commit-களில் இணை ஆசிரியர் trailer-ஐச் சேர்க்கவும்:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- உருவாக்கப்பட்ட cache-கள், மெய்நிகர் சூழல்கள் அல்லது `.env` கோப்புகளை commit செய்யாதீர்கள் (இவை அனைத்தும் git-ஆல் புறக்கணிக்கப்படுகின்றன).

## குறிப்பிட்ட மாற்றங்களை எங்கு செய்வது

| மாற்றம் | இடம் |
|--------|----------|
| பாடநெறி விவரிப்பு / பாட உரை | `lesson-*/README.md` (மூலத்தில் மட்டும் — ஒருபோதும் `translations/`) |
| இயக்கக்கூடிய குறியீடு | `lesson-*/**.py`, `setup_vector_store.py` |
| சார்புகள் | `requirements.txt` (பதிப்புகளை pin செய்து வைத்திருங்கள்) |
| சூழல் மாறி ஆவணங்கள் | `.env.example`, பாடம் சார்ந்த `.env.example` |
| CI / நிலையான சரிபார்ப்பு | `.github/workflows/` |
| AI உதவியாளர்களுக்கான பாடநெறித் திறன்கள் | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**மறுப்பு**:
இந்த ஆவணம் AI மொழிபெயர்ப்பு சேவை [Co-op Translator](https://github.com/Azure/co-op-translator) பயன்படுத்தி மொழிபெயர்க்கப்பட்டுள்ளது. நாங்கள் துல்லியத்திற்காக முயற்சி செய்துள்ளோம், ஆனால் தானாக செய்யப்படும் மொழிபெயர்ப்புகளில் பிழைகள் அல்லது தவறுகள் இருக்கலாம் என்பதை கவனத்தில் கொள்ளவும். அசல் ஆவணம் அதன் தாய்மொழியில் அதிகாரப்பூர்வ ஆதாரமாக கருதப்பட வேண்டும். முக்கியமான தகவல்களுக்கு, தொழில்நுட்பமான மனித மொழிபெயர்ப்பு பரிந்துரைக்கப்படுகிறது. இந்த மொழிபெயர்ப்பைப் பயன்படுத்துவதால் ஏற்படும் எந்த தவறான புரிதல்கள் அல்லது தவறான விளக்கத்திற்கும் நாங்கள் பொறுப்பில்வில்லை.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->