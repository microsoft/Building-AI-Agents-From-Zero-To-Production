# AGENTS.md

AI కోడింగ్ ఏజెంట్ల కోసం మార్గదర్శకం (మరియు మానవ సహకారుల కోసం) ఈ రిపాజిటరీలో పని చేస్తున్నప్పుడు. ఇక్కడ మార్పులు చేస్తున్న
ఆటోమేటెడ్ ఏజెంట్ అయితే, ముందుగా ఈ ఫైల్‌ను చదివి, అందులోని సూచనలను పాటించండి.

## ఈ రిపాజిటరీ ఏమిటి

**Building AI Agents from Zero to Production** అనేది Microsoft అభ్యాస కోర్సు. ఇది డెవలపర్‌లకు
AI ఏజెంట్లను రూపొందించడం, నిర్మించడం, మూల్యాంకనం చేయడం, అమలు చేయడం మరియు నిర్వహించడం నేర్పుతుంది; వీటిని **Microsoft Foundry** ను ఉపయోగించి
**Microsoft Agent Framework (MAF)**. కంటెంట్ పాఠాల వరుసగా అమర్చబడింది; ప్రతి పాఠంలో
`README.md` మరియు అమలు చేయగల Python నమూనాలు ఉంటాయి.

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

రూట్ డాక్యుమెంట్లు: `README.md` (ఇక్కడ ప్రారంభించండి), `MIGRATION-GUIDE.md` (SDK వలస వివరాలు), `CHANGELOG.md`.

## ముఖ్య నియమాలు

1. **రహస్యాలను ఎప్పుడూ కమిట్ చేయవద్దు.** కేవలం `*.env.example` ఫైళ్లే ట్రాక్ చేయబడతాయి; నిజమైన `.env` ఫైళ్లు
   git ద్వారా విస్మరించబడతాయి. నమూనాలు లేదా డాక్యుమెంట్లలో ఎండ్‌పాయింట్లు, కీలకాలు, టోకెన్లు లేదా కనెక్షన్ స్ట్రింగ్‌లను హార్డ్‌కోడ్ చేయవద్దు.
2. **తాకవద్దు `translations/` లేదా `translated_images/`.** ఇవి స్వయంచాలకంగా రూపొందించబడతాయి
   అనువాద GitHub Action ద్వారా. వీటిని ఎప్పుడూ చేతితో సవరించవద్దు; సోర్స్ మార్పులను పైస్థాయి పాఠాల
   ఫైళ్లలో మాత్రమే చేయండి.
3. **పాతబడిన మోడళ్లను ఉపయోగించవద్దు.** ఉపయోగించండి **`gpt-5.1`** చాట్ కోసం/మూల్యాంకనం కోసం, మరియు **`gpt-5-codex`** కోడింగ్ కోసం.
   పరిచయం **చేయవద్దు** వాటిని `gpt-4o`, `gpt-4.1`, లేదా పదవీ విరమణ చేసిన మరే మోడల్‌నైనా; అలాగే *GitHub Models*
   (2026 జూలై 30న పదవీ విరమణ చేసింది) — అన్ని మోడళ్లూ Microsoft Foundry ద్వారా అందించబడతాయి. మోడళ్లు
   [Learn ప్రచురించిన షెడ్యూల్ ప్రకారం](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   2026 డిసెంబర్ 10 నాటికి, `gpt-5-codex` 2027 మార్చి 17న పదవీ విరమణ చేస్తుంది మరియు `gpt-5.1` 2027 జూలై 13న. వారపు
   `check_model_lifecycle.py` పరీక్ష 180 రోజుల ముందుగా హెచ్చరిస్తుంది, 60 రోజుల ముందుగా విఫలమవుతుంది. అలా జరిగినప్పుడు,
   ప్రత్యామ్నాయాన్ని అమలు చేసి, డిఫాల్ట్‌లను మార్చి, `.env.example` ఫైళ్లను, `azure.yaml` డాక్యుమెంట్లను కూడా కలిపి మార్చి,
   విలీనం చేసే ముందు పాఠాల ప్రత్యక్ష తనిఖీలను మళ్లీ చేయండి.
4. **ప్రస్తుత SDK ఉపరితలాన్ని ఉపయోగించండి.** నమూనాలు, ఇక్కడ పిన్ చేసిన Agent Framework కాంపోనెంట్ ప్యాకేజీలను లక్ష్యంగా చేసుకుంటాయి `requirements.txt`
   తో `FoundryChatClient` మరియు **Responses API**. పాత
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` పద్ధతులను మళ్లీ ప్రవేశపెట్టవద్దు.
5. **ప్రస్తుత పరిభాషను కొనసాగించండి**: *Microsoft Foundry* ("Azure AI Foundry" కాదు), *Microsoft Agent
   Framework*, *హోస్ట్ చేసిన ఏజెంట్లు*, *సామర్థ్య హోస్ట్‌లు*, *Microsoft Toolbox*, *MCP / హోస్ట్ చేసిన MCP*, *A2A*,
   *మీ స్వంత AKS క్లస్టర్‌లో హోస్ట్ చేసిన ఏజెంట్ (మీ AKS‌ను మీరే అందించండి, ప్రివ్యూ)*.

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
అమలు చేసిన GPT-5-శ్రేణి మోడల్‌తో ఉండాలి. ప్రతి పాఠం README దానికి సంబంధించిన ముందస్తు అవసరాలు, అవసరమైన env vars జాబితాను అందిస్తుంది
దానికి అవసరమైనవి (పాఠం-స్థాయి `.env.example` ఉన్నచోట చూడండి).

## నమూనాలను అమలు చేయడం

చాలా lesson-2 నమూనాలు స్థానిక **DevUI** ప్రత్యేక పోర్ట్‌లో ప్రారంభమవుతాయి (ఉదాహరణకు 8090–8096); A2A
lesson 7లోని సర్వర్ పోర్ట్ 9000లో వింటుంది. ఖచ్చితమైన కమాండ్ కోసం ప్రతి నమూనా docstring/README, కమాండ్ మరియు పోర్ట్‌ను చూడండి. నమూనాలు ప్రత్యక్ష Foundry ఎండ్‌పాయింట్‌లను పిలుస్తాయి కాబట్టి, వాటికి చెల్లుబాటు అయ్యే
మరియు పోర్ట్. నమూనాలు ప్రత్యక్ష Foundry ఎండ్‌పాయింట్‌లను పిలుస్తాయి కాబట్టి, వాటికి చెల్లుబాటు అయ్యే `.env` మరియు `az login`.

## మార్పులను ధృవీకరించడం

ఉపయోగించండి [READMEలోని ధృవీకరణ కమాండ్‌లను](./README.md#validate-the-samples).
దాని స్వంత వాతావరణంలో ప్రతి Python కాంట్రాక్ట్ సూట్‌ను అమలు చేయండి `requirements.txt`.

- **స్టాటిక్ గేట్ (కమిట్‌కు ముందు తప్పనిసరిగా పాస్ కావాలి):** ప్రతి నమూనాను బైట్-కంపైల్ చేయండి.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShellలో:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown లింకులు:** CI, అన్ని సోర్స్ Markdown ఫైళ్లను lychee ఉపయోగించి తనిఖీ చేస్తుంది. స్థానిక యాంకర్‌లను ఆఫ్‌లైన్‌లో తనిఖీ చేయండి
  మరియు పబ్లిక్ లింకులను దీనితో `.github/lychee.toml`.
- **ఆఫ్‌లైన్ కాంట్రాక్ట్ పరీక్షలు:** `tests/test_repository_contracts.py` ఒక azd
  `azure.yaml` లేని ప్రాజెక్ట్, ఎంట్రీ పాయింట్ లేదా Dockerfileను సూచించినప్పుడు, README లేదా
  `.env.example` లో నమోదు చేయని వేరియబుల్‌ను చదివినప్పుడు, లేదా CI మ్యాట్రిక్స్‌లో పరీక్షా సూట్ లేనప్పుడు బిల్డ్‌ను విఫలం చేస్తాయి. అవి సోర్స్‌లలో
  పదవీ విరమణ చేసిన మోడళ్లు, పాత క్లయింట్లు, GitHub Models ఎండ్‌పాయింట్లు, ప్రత్యక్ష ఐడెంటిఫైయర్లు లేదా రహస్యాల కోసం కూడా శోధిస్తాయి. వాటి
  సందేశాలు ఫైల్ మరియు నియమం పేర్లను పేర్కొంటాయి; సరిపోలిన విలువను ఎప్పుడూ చూపవు.
- **azd నిర్వచనాలు మరియు డాక్యుమెంట్ చేసిన కమాండ్‌లు:** ది `manifests` CI జాబ్‌లో పేర్కొన్న azd ఎక్స్‌టెన్షన్‌లు ఇన్‌స్టాల్ చేయబడతాయి
  లో `.github/azd-extensions.txt`, అమలు చేస్తుంది `azd ai agent doctor --local-only` ప్రతి `azure.yaml` అది
  కనుగొంటుంది, అలాగే అమలు చేస్తుంది `python .github/scripts/check_azd_docs.py`, ఇది Markdown ఉదాహరణలు మరియు
  GitHub Actions `run:` కమాండ్‌లలోని `azd` ఇన్‌స్టాల్ చేసిన CLIలో లేని కమాండ్‌లు, ఉపకమాండ్‌లు, ఫ్లాగ్‌లను తనిఖీ చేస్తుంది. పుల్ రిక్వెస్ట్‌లు పిన్ చేసిన azd మరియు
  పుల్ రిక్వెస్ట్‌లు పిన్ చేసిన azd మరియు
  ఎక్స్‌టెన్షన్ సంస్కరణలను ఉపయోగిస్తాయి; వారపు షెడ్యూల్ తాజా విడుదలను కూడా అమలు చేస్తుంది (`azd ext install
  microsoft.foundry`), తద్వారా అప్‌స్ట్రీమ్ మార్పు అభ్యాసకులకు చేరకముందే అక్కడ కనిపిస్తుంది. పాతబడిన కమాండ్‌కు ఉద్దేశపూర్వక ఉదాహరణను మినహాయించడానికి, కోడ్ బ్లాక్‌కు ముందు వరుసలో
  `docs-check: skip` ను ఉంచండి.
  స్థానికంగా, అదే ఎక్స్‌టెన్షన్‌లను ఇన్‌స్టాల్ చేసి, రిపాజిటరీ రూట్ నుంచి స్క్రిప్ట్‌ను అమలు చేయండి.
- **మోడల్ జీవితచక్రం:** వారపు షెడ్యూల్‌లో మరియు మాన్యువల్ అమలుల్లో (పుల్ రిక్వెస్ట్‌లలో కాదు, ఎందుకంటే ఇది
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ను చదివి, సోర్స్‌లలో ఉపయోగించిన ప్రతి మోడల్ పేరును కనుగొంటుంది
  సోర్స్‌లలోని వాటిని Learn పదవీ విరమణ షెడ్యూల్‌తో పోలుస్తుంది. పదవీ విరమణకు 180 రోజుల ముందు హెచ్చరిస్తుంది, అలాగే
  60 రోజుల ముందు లేదా మోడల్ పదవీ విరమణ చేసిన తర్వాత విఫలమవుతుంది. కోర్సు నిషేధించిన మోడళ్లను పట్టించుకోదు.
- **స్మోక్ టెస్ట్:** `.github/workflows/smoke-test-hosted-agent.yml` ఇప్పటికే ఉన్న హోస్ట్ చేసిన
  డిఫాల్ట్ ప్రాంప్ట్ లేదా నిర్వహిత హార్నెస్ డిప్లాయ్‌మెంట్‌ను పిలవగలదు (`workflow_dispatch` లో `main`, OIDC).
  పుల్ రిక్వెస్ట్ తనిఖీలకు Azure ఆధారాలు లేదా డిప్లాయ్‌మెంట్‌లు అవసరం లేదు. AKS హోస్టింగ్ పాఠం
  (పాఠం 8) ఆఫ్‌లైన్‌లో మాత్రమే కవర్ చేయబడుతుంది: యూనిట్ పరీక్షలు మరియు `azd ai agent doctor --local-only`.

CI స్వయంచాలకంగా కనుగొంటుంది `.py` ఫైళ్లను మరియు `azure.yaml` నిర్వచనాలను; కాబట్టి కొత్త నమూనాలను కవర్ చేయడానికి
వర్క్‌ఫ్లోను సవరించాల్సిన అవసరం లేదు. కొత్త పరీక్షా సూట్‌కు (ఒక `tests/` ఫోల్డర్, దాని పక్కనే ఉన్న `requirements.txt`) లో ఒక ఎంట్రీ అవసరం
`python-samples` మ్యాట్రిక్స్‌లో; కాంట్రాక్ట్ పరీక్ష దాన్ని చేర్చే వరకు విఫలమవుతుంది. విఫలమయ్యే కోడ్‌ను కమిట్ చేయవద్దు
`py_compile`.

## కమిట్ పద్ధతులు

- స్పష్టమైన, ఆదేశాత్మక సందేశాలతో, నిర్దిష్ట మార్పులకే పరిమితమైన కమిట్‌లు రాయండి.
- ఏజెంట్ సహాయంతో చేసిన కమిట్‌లలో సహ-రచయిత ట్రైలర్‌ను చేర్చండి:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- రూపొందించిన క్యాష్‌లు, వర్చువల్ ఎన్విరాన్‌మెంట్‌లు లేదా `.env` ఫైళ్లను కమిట్ చేయవద్దు (ఇవన్నీ git ద్వారా విస్మరించబడతాయి).

## నిర్దిష్ట మార్పులు ఎక్కడ చేయాలి

| మార్పు | స్థానం |
|--------|----------|
| కోర్సు కథనం / పాఠం పాఠ్యం | `lesson-*/README.md` (సోర్స్‌లో మాత్రమే — ఎప్పుడూ `translations/`) |
| అమలు చేయగల కోడ్ | `lesson-*/**.py`, `setup_vector_store.py` |
| డిపెండెన్సీలు | `requirements.txt` ఫైళ్లు (సంస్కరణలను పిన్ చేసి ఉంచండి). Dependabot ప్రతి వారం సమూహంగా అప్‌డేట్‌లను తెరుస్తుంది; కోర్సు ధృవీకరణ వర్క్‌ఫ్లో పాస్ అయినప్పుడే వాటిని విలీనం చేయండి |
| Env var డాక్యుమెంటేషన్ | `.env.example`, పాఠం-స్థాయి `.env.example` |
| CI / స్టాటిక్ గేట్ | `.github/workflows/` |
| AI సహాయకుల కోసం కోర్సు నైపుణ్యాలు | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->