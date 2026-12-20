# AGENTS.md

AI కోడింగ్ ఏజెంట్ల కోసం మార్గదర్శకం (మరియు మానవ సహకారుల కోసం) ఈ రిపాజిటరీలో పనిచేస్తున్నారు. మీరు ఇక్కడ మార్పులు చేస్తున్న
ఆటోమేటెడ్ ఏజెంట్ అయితే, ముందుగా ఈ ఫైల్‌ను చదివి, అందులోని సూచనలను పాటించండి.

## ఈ రిపాజిటరీ గురించి

**సున్నా నుంచి ఉత్పత్తి స్థాయి వరకు AI ఏజెంట్ల నిర్మాణం** Microsoft అభ్యాస కోర్సు. ఇది డెవలపర్‌లకు
AI ఏజెంట్లను రూపొందించడం, నిర్మించడం, మూల్యాంకనం చేయడం, అమలు చేయడం, నిర్వహించడం నేర్పుతుంది; వీటిని **Microsoft Foundry** ను ఉపయోగించి
**Microsoft Agent Framework (MAF)**. కంటెంట్ పాఠాల క్రమంగా అమర్చబడింది; ప్రతి పాఠంలో ఒక
`README.md` మరియు అమలు చేయగల Python నమూనాలు ఉన్నాయి.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

రూట్ డాక్యుమెంట్లు: `README.md` (ఇక్కడ ప్రారంభించండి), `MIGRATION-GUIDE.md` (SDK మైగ్రేషన్ వివరాలు), `CHANGELOG.md`.

## ముఖ్య నియమాలు

1. **రహస్యాలను ఎప్పుడూ కమిట్ చేయవద్దు.** కేవలం `*.env.example` ఫైళ్లు మాత్రమే ట్రాక్ చేయబడతాయి; నిజమైన `.env` ఫైళ్లు
   git ద్వారా మినహాయించబడతాయి. నమూనాలు లేదా డాక్యుమెంట్లలో ఎండ్‌పాయింట్లు, కీలు, టోకెన్‌లు లేదా కనెక్షన్ స్ట్రింగ్‌లను హార్డ్‌కోడ్ చేయవద్దు.
2. **వీటిని మార్చవద్దు `translations/` లేదా `translated_images/`.** ఇవి ఆటోమేటిక్‌గా రూపొందించబడతాయి
   అనువాద GitHub Action ద్వారా. వీటిని చేతితో ఎప్పుడూ సవరించవద్దు; మూల మార్పులను ఉన్నత స్థాయి పాఠంలోని
   ఫైళ్లలో మాత్రమే చేయండి.
3. **నిలిపివేసిన మోడళ్లను ఉపయోగించవద్దు.** ప్రస్తుత SDK ఇంటర్‌ఫేస్‌ను ఉపయోగించండి **`gpt-5.1`** చాట్ కోసం/మూల్యాంకనం కోసం, అలాగే **`gpt-5-codex`** కోడింగ్ కోసం
   పరిచయం **చేయవద్దు** ఉపయోగించవద్దు `gpt-4o`, `gpt-4.1`, లేదా నిలిపివేసిన మరే మోడల్‌నైనా; అలాగే ఉపయోగించవద్దు *GitHub Models*
   (జూలై 30, 2026న నిలిపివేయబడింది) — అన్ని మోడళ్లను Microsoft Foundry ద్వారా అందిస్తున్నారు. మోడళ్లను ఈ షెడ్యూల్ ప్రకారం నిలిపివేస్తారు
   [Learn‌లో ప్రచురించిన షెడ్యూల్](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   2026 డిసెంబర్ 10 నాటికి, `gpt-5-codex` 2027 మార్చి 17న నిలిపివేయబడుతుంది; అలాగే `gpt-5.1` 2027 జూలై 13న నిలిపివేయబడుతుంది. వారపు
   `check_model_lifecycle.py` రన్ 180 రోజుల ముందుగా హెచ్చరిస్తుంది; 60 రోజుల ముందుగా విఫలమవుతుంది. అలా జరిగినప్పుడు,
   ప్రత్యామ్నాయాన్ని అమలు చేసి, డిఫాల్ట్‌లను మార్చండి; `.env.example` ఫైళ్లను, `azure.yaml` డాక్యుమెంట్లను కూడా కలిపి మార్చి, విలీనం చేయడానికి ముందు
   పాఠాల లైవ్ తనిఖీలను మళ్లీ నిర్వహించండి.
4. **ప్రస్తుత SDK ఇంటర్‌ఫేస్‌ను ఉపయోగించండి.** నమూనాలు, ఇక్కడ స్థిరపరిచిన Agent Framework కాంపోనెంట్ ప్యాకేజీలను లక్ష్యంగా చేసుకుంటాయి `requirements.txt`
   తో `FoundryChatClient` మరియు **Responses API**. పాత
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` పద్ధతులను మళ్లీ ప్రవేశపెట్టవద్దు.
5. **ప్రస్తుత పరిభాషను ఉపయోగించండి**: *Microsoft Foundry* ("Azure AI Foundry" కాదు), *Microsoft Agent
   Framework*, *హోస్ట్ చేసిన ఏజెంట్లు*, *సామర్థ్య హోస్ట్‌లు*, *Microsoft Toolbox*, *MCP / హోస్ట్ చేసిన MCP*, *A2A*,
   *మీ స్వంత AKS క్లస్టర్‌లో హోస్ట్ చేసిన ఏజెంట్ (మీ స్వంత AKS, ప్రివ్యూ)*.

## సెటప్

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

అవసరాలు: **Python 3.12+**, ది **Azure CLI**, మరియు దీనికి యాక్సెస్ **Microsoft Foundry** ప్రాజెక్ట్
అమలు చేసిన GPT-5-సిరీస్ మోడల్‌తో. ప్రతి పాఠం READMEలో దానికి సంబంధించిన అవసరాలు, అలాగే అవసరమైన ఎన్విరాన్‌మెంట్ వేరియబుల్స్ జాబితా చేయబడ్డాయి
దానికి అవసరమైనవి (పాఠం స్థాయి `.env.example` ఉన్న చోట).

## నమూనాలను అమలు చేయడం

పాఠం 2లోని చాలా నమూనాలు స్థానిక **DevUI** ప్రత్యేక పోర్ట్‌లో ప్రారంభిస్తాయి (ఉదాహరణకు 8090–8096); A2A
పాఠం 7లోని సర్వర్ 9000 పోర్ట్‌లో వినుతుంది. ఖచ్చితమైన ఆదేశం కోసం ప్రతి నమూనా డాక్‌స్ట్రింగ్‌ను తనిఖీ చేయండి/READMEలో ఖచ్చితమైన ఆదేశం
మరియు పోర్ట్. నమూనాలు లైవ్ Foundry ఎండ్‌పాయింట్‌లను పిలుస్తాయి కాబట్టి, వాటికి చెల్లుబాటు అయ్యే `.env` మరియు `az login`.

## మార్పులను ధృవీకరించడం

ఉపయోగించండి [READMEలోని ధృవీకరణ ఆదేశాలు](./README.md#validate-the-samples).
ప్రతి Python కాంట్రాక్ట్ టెస్ట్ సూట్‌ను దానికి సంబంధించిన ఎన్విరాన్‌మెంట్‌లో అమలు చేయండి `requirements.txt`.

- **స్టాటిక్ తనిఖీ (కమిట్ చేయడానికి ముందు తప్పనిసరిగా పాస్ కావాలి):** ప్రతి నమూనాను బైట్-కంపైల్ చేయండి.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShellలో:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown లింకులు:** CI, అన్ని మూల Markdown ఫైళ్లను lycheeతో తనిఖీ చేస్తుంది. స్థానిక యాంకర్‌లను ఆఫ్‌లైన్‌లో తనిఖీ చేయండి
  మరియు పబ్లిక్ లింకులను దీనితో తనిఖీ చేయండి `.github/lychee.toml`.
- **ఆఫ్‌లైన్ కాంట్రాక్ట్ పరీక్షలు:** `tests/test_repository_contracts.py` azd
  `azure.yaml` లేని ప్రాజెక్ట్, ఎంట్రీ పాయింట్ లేదా Dockerfileను సూచించినప్పుడు, README లేదా
  `.env.example` లో డాక్యుమెంట్ చేయని వేరియబుల్‌ను చదివినప్పుడు, లేదా CI మ్యాట్రిక్స్‌లో టెస్ట్ సూట్ లేనప్పుడు బిల్డ్‌ను విఫలం చేస్తాయి. ఇవి మూల ఫైళ్లలో
  నిలిపివేసిన మోడళ్లు, పాత క్లయింట్లు, GitHub Models ఎండ్‌పాయింట్‌లు, లైవ్ ఐడెంటిఫయర్‌లు లేదా రహస్యాల కోసం కూడా వెతుకుతాయి. వాటి
  సందేశాల్లో సరిపోలిన విలువను కాకుండా, ఫైల్ మరియు నియమాన్ని పేర్కొంటాయి.
- **azd నిర్వచనాలు మరియు డాక్యుమెంట్ చేసిన ఆదేశాలు:** ది `manifests` CI జాబ్, జాబితా చేసిన azd ఎక్స్‌టెన్షన్‌లను ఇన్‌స్టాల్ చేస్తుంది
  లో `.github/azd-extensions.txt`, అమలు చేస్తుంది `azd ai agent doctor --local-only` ప్రతి దానిపై `azure.yaml` అది
  కనుగొన్న వాటిని, అలాగే అమలు చేస్తుంది `python .github/scripts/check_azd_docs.py`, ఇది Markdown ఉదాహరణలు మరియు
  GitHub Actions `run:` కమాండ్ బ్లాక్‌లలోని `azd` ఇన్‌స్టాల్ చేసిన CLIలో లేని ఆదేశాలు, ఉపఆదేశాలు, ఫ్లాగ్‌లను తనిఖీ చేస్తుంది. పుల్ రిక్వెస్ట్‌లు స్థిరపరిచిన azd మరియు
  తో అమలు చేస్తాయి
  ఎక్స్‌టెన్షన్ వెర్షన్‌లను; వారపు షెడ్యూల్ తాజా విడుదలనూ అమలు చేస్తుంది (`azd ext install
  microsoft.foundry`), కాబట్టి అప్‌స్ట్రీమ్‌లో వచ్చే మార్పు అభ్యాసకులకు చేరకముందే అక్కడ కనిపిస్తుంది. నిలిపివేసిన ఆదేశానికి సంబంధించిన ఉద్దేశపూర్వక ఉదాహరణను మినహాయించడానికి, కోడ్ బ్లాక్‌కు ముందు లైన్‌లో
  `docs-check: skip` ఉంచండి.
  స్థానికంగా, అదే ఎక్స్‌టెన్షన్‌లను ఇన్‌స్టాల్ చేసి, ఆపై రిపాజిటరీ రూట్ నుంచి స్క్రిప్ట్‌ను అమలు చేయండి.
- **మోడల్ జీవితచక్రం:** వారపు షెడ్యూల్‌లో మరియు మాన్యువల్ రన్‌లలో (పుల్ రిక్వెస్ట్‌లలో కాదు, ఎందుకంటే ఇది చదివేది
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` మూల ఫైళ్లలో ఉపయోగించిన ప్రతి మోడల్ పేరును కనుగొని, Learnలోని నిలిపివేత షెడ్యూల్‌తో పోలుస్తుంది. ఇది నిలిపివేతకు 180 రోజుల ముందు హెచ్చరిస్తుంది;
  60 రోజుల ముందు లేదా మోడల్ నిలిపివేయబడిన తర్వాత విఫలమవుతుంది. కోర్సు నిషేధించిన మోడళ్లను పట్టించుకోదు.
  కోర్సు నిషేధించిన మోడళ్లను పట్టించుకోదు.
- **స్మోక్ టెస్ట్:** `.github/workflows/smoke-test-hosted-agent.yml` ఇప్పటికే ఉన్న హోస్ట్ చేసిన,
  డిఫాల్ట్ ప్రాంప్ట్ లేదా నిర్వహిత హార్నెస్ డిప్లాయ్‌మెంట్‌ను పిలవవచ్చు (`workflow_dispatch` పై `main`, OIDC).
  పుల్ రిక్వెస్ట్ తనిఖీలకు Azure ఆధారాలు లేదా డిప్లాయ్‌మెంట్‌లు అవసరం లేదు. AKS హోస్టింగ్ పాఠం
  (పాఠం 8) ఆఫ్‌లైన్‌లో మాత్రమే కవర్ చేయబడుతుంది: యూనిట్ టెస్ట్‌లు మరియు `azd ai agent doctor --local-only`.

CI ఆటోమేటిక్‌గా కనుగొంటుంది `.py` ఫైళ్లను మరియు `azure.yaml` నిర్వచనాలను; అందువల్ల కొత్త నమూనాలను చేర్చడానికి వర్క్‌ఫ్లోను సవరించాల్సిన అవసరం ఉండదు. కొత్త టెస్ట్ సూట్
వర్క్‌ఫ్లోలో (ఒక `tests/` ఫోల్డర్‌లో, ఒక `requirements.txt`) పక్కన ఒక ఎంట్రీ అవసరం
`python-samples` మ్యాట్రిక్స్‌లో; ఆ ఎంట్రీని చేర్చే వరకు కాంట్రాక్ట్ టెస్ట్ విఫలమవుతుంది. విఫలమయ్యే కోడ్‌ను కమిట్ చేయవద్దు
`py_compile`.

## కమిట్ పద్ధతులు

- స్పష్టమైన, ఆదేశాత్మక సందేశాలతో నిర్దిష్టమైన కమిట్‌లు చేయండి.
- ఏజెంట్ సహాయంతో చేసిన కమిట్‌లలో సహ-రచయిత ట్రైలర్‌ను చేర్చండి:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
రూపొందించిన క్యాష్‌లు, వర్చువల్ ఎన్విరాన్‌మెంట్‌లు లేదా `.env` ఫైళ్లను కమిట్ చేయవద్దు (ఇవన్నీ git ద్వారా మినహాయించబడ్డాయి).

## నిర్దిష్ట మార్పులు ఎక్కడ చేయాలి

| మార్పు | స్థానం |
|--------|----------|
| కోర్సు వివరణ / పాఠం పాఠ్యం | `lesson-*/README.md` (మూలంలో మాత్రమే — ఎప్పుడూ కాదు `translations/`) |
| అమలు చేయగల కోడ్ | `lesson-*/**.py`, `setup_vector_store.py` |
| డిపెండెన్సీలు | `requirements.txt` ఫైళ్లు (వెర్షన్‌లను స్థిరంగా ఉంచండి). Dependabot ప్రతి వారం సమూహ అప్‌డేట్‌లను తెరుస్తుంది; కోర్సు ధృవీకరణ వర్క్‌ఫ్లో పాస్ అయినప్పుడే వాటిని విలీనం చేయండి |
| ఎన్విరాన్‌మెంట్ వేరియబుల్ డాక్యుమెంటేషన్ | `.env.example`, పాఠం-స్థాయి `.env.example` |
| CI / స్టాటిక్ తనిఖీ | `.github/workflows/` |
| AI సహాయకుల కోసం కోర్సు నైపుణ్యాలు | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->