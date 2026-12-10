# AGENTS.md

AI కోడింగ్ ఏజెంట్లకు మార్గదర్శకం (మరియు మానవ సహకారులకు) ఈ రిపాజిటరీలో పనిచేస్తున్న
ఇక్కడ మార్పులు చేస్తున్న స్వయంచాలక ఏజెంట్ అయితే, ముందుగా ఈ ఫైల్‌ను చదివి, ఇందులోని సూచనలను పాటించండి.

## ఈ రిపాజిటరీ గురించి

**Building AI Agents from Zero to Production** అనేది Microsoft అభ్యాస కోర్సు. ఇది డెవలపర్‌లకు బోధించేది
AI ఏజెంట్లను రూపొందించడం, నిర్మించడం, మూల్యాంకనం చేయడం, అమలు చేయడం మరియు నిర్వహించడం **Microsoft Foundry** ను ఉపయోగించి
**Microsoft Agent Framework (MAF)**. కంటెంట్ పాఠాల క్రమంగా అమర్చబడింది; ప్రతి పాఠంలో
`README.md` మరియు అమలు చేయగల Python నమూనాలు ఉంటాయి.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

రూట్ డాక్యుమెంట్లు: `README.md` (ఇక్కడ ప్రారంభించండి), `MIGRATION-GUIDE.md` (SDK మైగ్రేషన్ వివరాలు), `CHANGELOG.md`.

## ప్రధాన నియమాలు

1. **రహస్య సమాచారాన్ని ఎప్పుడూ కమిట్ చేయవద్దు.** కేవలం `*.env.example` ఫైళ్లను మాత్రమే ట్రాక్ చేస్తారు; నిజమైన `.env` ఫైళ్లు
   Git‌లో ట్రాక్ చేయబడవు. నమూనాల్లో లేదా డాక్యుమెంట్లలో ఎండ్‌పాయింట్లు, కీలు, టోకెన్‌లు లేదా కనెక్షన్ స్ట్రింగ్‌లను హార్డ్‌కోడ్ చేయవద్దు.
2. **వీటిని మార్చవద్దు `translations/` లేదా `translated_images/`.** ఇవి ఒక
   అనువాద GitHub Action ద్వారా స్వయంచాలకంగా రూపొందించబడతాయి. వీటిని చేతితో ఎప్పుడూ సవరించవద్దు; సోర్స్ మార్పులను పైస్థాయి పాఠంలోని
   ఫైళ్లలో మాత్రమే చేయండి.
3. **వాడుకలో లేని మోడళ్లను ఉపయోగించవద్దు.** చాట్ కోసం **`gpt-5.1`** ను ఉపయోగించండి/మూల్యాంకనం కోసం, **`gpt-5-codex`** కోడింగ్ కోసం ఉపయోగించండి.
   చేయవద్దు **వాటిని** పరిచయం `gpt-4o`, `gpt-4.1`, లేదా రిటైర్ చేసిన మరే మోడల్‌నూ ఉపయోగించవద్దు; *GitHub Models*
   (జూలై 30, 2026న రిటైర్ అవుతుంది) — అన్ని మోడళ్లూ Microsoft Foundry ద్వారా అందించబడతాయి.
4. **ప్రస్తుత SDK ఇంటర్‌ఫేస్‌ను ఉపయోగించండి.** నమూనాలు లక్ష్యంగా చేసుకునేది `agent-framework` (లో పిన్ చేయబడిన `requirements.txt`)
   తో `FoundryChatClient` మరియు **Responses API**. పాత
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` పద్ధతులను మళ్లీ ప్రవేశపెట్టవద్దు.
5. **పదజాలాన్ని ప్రస్తుతానికి అనుగుణంగా ఉంచండి**: *Microsoft Foundry* ("Azure AI Foundry" కాదు), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## సెటప్

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

అవసరాలు: **Python 3.12+**, ది **Azure CLI**, మరియు యాక్సెస్ **Microsoft Foundry** ప్రాజెక్ట్‌కు
అమలు చేసిన GPT-5-శ్రేణి మోడల్‌తో. ప్రతి పాఠం READMEలో దానికి అవసరమైన ముందస్తు అవసరాలు, ఎన్విరాన్‌మెంట్ వేరియబుల్స్ జాబితా చేయబడ్డాయి
దానికి అవసరమైనవి (పాఠం-స్థాయి `.env.example` ఉన్నచోట చూడండి).

## నమూనాలను అమలు చేయడం

చాలా lesson-2 నమూనాలు స్థానిక **DevUI** ని ప్రత్యేక పోర్ట్‌లో ప్రారంభిస్తాయి (ఉదాహరణకు 8090–8096); A2A
lesson 7లోని సర్వర్ పోర్ట్ 9000లో వినుతుంది. ఖచ్చితమైన ఆదేశం కోసం ప్రతి నమూనా డాక్‌స్ట్రింగ్‌ను పరిశీలించండి/READMEలో ఖచ్చితమైన ఆదేశాన్ని చూడండి
మరియు పోర్ట్. నమూనాలు ప్రత్యక్ష Foundry ఎండ్‌పాయింట్‌లను పిలుస్తాయి కాబట్టి, వాటికి చెల్లుబాటు అయ్యే `.env` మరియు `az login`.

## మార్పులను ధృవీకరించడం

యూనిట్-టెస్ట్ సూట్ లేదు; ధృవీకరణ స్టాటిక్ మరియు లైవ్ పరీక్షల ద్వారా జరుగుతుంది:

- **స్టాటిక్ గేట్ (కమిట్ చేయడానికి ముందు తప్పనిసరిగా పాస్ కావాలి):** ప్రతి నమూనాను బైట్-కంపైల్ చేయండి.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShellలో:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown లింకులు:** CI `static` జాబ్ ఈ `markdown-link-check`
  (కాన్ఫిగరేషన్‌ను నడుపుతుంది: `.github/workflows/markdown-link-check-config.json`). కొత్త బాహ్య లింకులన్నీ
  పనిచేస్తున్నాయని నిర్ధారించండి (HTTP 200).
- **స్మోక్ టెస్ట్:** `.github/workflows/smoke-test-hosted-agent.yml` AI Smoke Test చర్యను నడుపుతుంది
  అమలు చేసిన హోస్ట్ చేయబడిన ఏజెంట్‌పై (`workflow_dispatch`, OIDC). లైవ్ ఏజెంట్ రన్‌లకు Azure యాక్సెస్ అవసరం.

CI (`static` జాబ్) స్వయంచాలకంగా కనుగొంటుంది `.py` ఫైళ్లను; అందువల్ల కొత్త నమూనాలు సవరించకుండానే కవర్ అవుతాయి
వర్క్‌ఫ్లో. విఫలమయ్యే కోడ్‌ను కమిట్ చేయవద్దు `py_compile`.

## కమిట్ విధానాలు

- స్పష్టమైన, ఆదేశాత్మక సందేశాలతో, నిర్దిష్టమైన కమిట్‌లు చేయండి.
- ఏజెంట్ సహాయంతో చేసిన కమిట్‌లలో సహరచయిత ట్రైలర్‌ను చేర్చండి:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- రూపొందించిన కాష్‌లు, వర్చువల్ ఎన్విరాన్‌మెంట్‌లు లేదా `.env` ఫైళ్లను కమిట్ చేయవద్దు (ఇవన్నీ Git‌లో ట్రాక్ చేయబడవు.).

## నిర్దిష్ట మార్పులను ఎక్కడ చేయాలి

| మార్పు | స్థానం |
|--------|----------|
| కోర్సు వివరణ / పాఠ పాఠ్యం | `lesson-*/README.md` (సోర్స్‌లో మాత్రమే — ఎప్పుడూ `translations/`) |
| అమలు చేయగల కోడ్ | `lesson-*/**.py`, `setup_vector_store.py` |
| డిపెండెన్సీలు | `requirements.txt` (వెర్షన్‌లను పిన్ చేసి ఉంచండి) |
| ఎన్విరాన్‌మెంట్ వేరియబుల్ డాక్యుమెంటేషన్ | `.env.example`, పాఠం-స్థాయి `.env.example` |
| CI / స్టాటిక్ గేట్ | `.github/workflows/` |
| AI సహాయకుల కోసం కోర్సు నైపుణ్యాలు | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->