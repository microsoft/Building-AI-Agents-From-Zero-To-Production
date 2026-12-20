# AGENTS.md

Gabay para sa mga AI coding agent (at mga taong nag-aambag) na nagtatrabaho sa repositoryong ito. Kung ikaw ay isang
awtomatikong agent na gumagawa ng mga pagbabago dito, basahin muna ang file na ito at sundin ito.

## Ano ang repositoryong ito

**Pagtatayo ng AI Agents mula Zero hanggang Production** ay isang kurso sa pag-aaral ng Microsoft. Itinuturo nito sa mga developer
kung paano magdisenyo, bumuo, mag-evaluate, mag-deploy at mag-operate ng mga AI agent sa **Microsoft Foundry** gamit ang
**Microsoft Agent Framework (MAF)**. Ang nilalaman ay nakaayos bilang isang sunod-sunod na mga leksyon, bawat isa ay may
`README.md` at mga maaring patakbuhin na Python sample.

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

Mga root docs: `README.md` (simulan dito), `MIGRATION-GUIDE.md` (detalye sa SDK migration), `CHANGELOG.md`.

## Mga gintong patakaran

1. **Huwag kailanman mag-commit ng mga lihim.** Tanging `*.env.example` mga file ang sinusubaybayan; ang mga tunay na `.env` file ay
   binabalewala ng git. Huwag mag-hardcode ng mga endpoint, key, token, o connection string sa mga sample o dokumentasyon.
2. **Huwag galawin `translations/` o `translated_images/`.** Awtomatikong binubuo ang mga ito ng isang
   translation GitHub Action. Huwag kailanman i-edit ang mga ito nang manu-mano; sa mga file ng aralin sa pinakamataas na antas lamang gumawa ng mga pagbabago sa source
   na mga file.
3. **Walang mga deprecated na modelo.** Gamitin ang **`gpt-5.1`** para sa chat/eval at **`gpt-5-codex`** para sa coding.
   Huwag **mag** pakilala ng `gpt-4o`, `gpt-4.1`, o anumang retiradong modelo, at huwag gamitin ang *GitHub Models*
   (na itinigil noong 30 Hulyo 2026) — inihahatid ang lahat ng modelo sa pamamagitan ng Microsoft Foundry. Nagreretiro ang mga modelo ayon sa
   [iskedyul na inilathala ng Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   noong 10 Disyembre 2026, `gpt-5-codex` ay magreretiro sa 17 Marso 2027 at `gpt-5.1` sa 13 Hulyo 2027. Nagbibigay ng babala ang lingguhang
   `check_model_lifecycle.py` pagpapatakbo 180 araw bago ito at pumapalya 60 araw bago ito. Kapag nangyari iyon, i-deploy ang
   kapalit, baguhin nang sabay-sabay ang mga default, `.env.example` file, `azure.yaml` at dokumentasyon, at ulitin ang
   mga live check ng mga aralin bago pagsamahin.
4. **Gamitin ang kasalukuyang surface ng SDK.** Itinatarget ng mga sample ang mga package ng component ng Agent Framework na naka-pin sa `requirements.txt`
   na may `FoundryChatClient` at ang **Responses API**. Huwag ibalik ang mas lumang
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mga pattern.
5. **Panatilihing napapanahon ang mga termino**: *Microsoft Foundry* (hindi “Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *naka-host na ahente sa sarili mong AKS cluster (BYO AKS, preview)*.

## Setup

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # mga sample ay magpapatunay gamit ang iyong pagkakakilanlang developer
cp .env.example .env         # pagkatapos ay punan ang endpoint ng iyong proyekto sa Foundry + modelo
```

Mga kinakailangan: **Python 3.12+**, ang **Azure CLI**, at access sa isang **Microsoft Foundry** na proyekto
na may naka-deploy na GPT-5-series na modelo. Bawat lesson README ay naglilista ng sarili nitong mga prerequisites at ang mga env var na
kinakailangan nito (tingnan ang lesson-level `.env.example` kung meron).

## Pagpapatakbo ng mga sample

Karamihan sa mga sample sa lesson-2 ay nagpapaandar ng lokal na **DevUI** sa isang nakalaang port (halimbawa 8090–8096); ang A2A
server sa lesson 7 ay nakikinig sa port 9000. Suriin ang docstring/README ng bawat sample para sa eksaktong utos
at port. Dahil ang mga sample ay tumatawag sa mga live Foundry endpoints, kailangan nila ng valid na `.env` at `az login`.

## Pagpapatunay ng mga pagbabago

Gamitin ang [mga validation command sa README](./README.md#validate-the-samples).
Patakbuhin ang bawat Python contract suite sa environment na nakalaan para sa sarili nitong `requirements.txt`.

- **Static na pagsusuri (kailangang pumasa bago mag-commit):** i-byte-compile ang bawat sample.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Sa Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Mga link sa Markdown:** Sinusuri ng CI ang lahat ng source Markdown gamit ang lychee. Suriin offline ang mga lokal na anchor
  at mga pampublikong link gamit ang `.github/lychee.toml`.
- **Mga offline na contract test:** `tests/test_repository_contracts.py` nabibigo ang build kapag ang isang azd
  `azure.yaml` ay tumuturo sa nawawalang proyekto, entry point o Dockerfile, nagbabasa ng variable na hindi nakatala sa README o
  `.env.example` mga dokumento, o kapag nawawala ang isang test suite sa CI matrix. Ini-scan din nito ang mga source para sa
  mga retiradong modelo, legacy client, endpoint ng GitHub Models, at live na identifier o secret. Tinutukoy ng mga
  mensahe nito ang file at tuntunin, hindi ang katugmang value.
- **Mga kahulugan ng azd at dokumentadong command:** ang `manifests` ini-install ng CI job ang mga azd extension na nakalista
  sa `.github/azd-extensions.txt`, pinapatakbo ang `azd ai agent doctor --local-only` sa bawat `azure.yaml` na
  matuklasan nito, at pinapatakbo ang `python .github/scripts/check_azd_docs.py`, na sumusuri sa mga halimbawa ng Markdown at
  GitHub Actions `run:` na block para sa `azd` mga command, subcommand at flag na wala sa naka-install na
  CLI. Ginagamit ng mga pull request ang naka-pin na azd at
  mga bersyon ng extension; pinapatakbo rin ng lingguhang iskedyul ang pinakabagong release (`azd ext install
  microsoft.foundry`), kaya lumilitaw doon ang pagbabago mula sa upstream bago ito makarating sa mga mag-aaral. Ilagay ang
  `docs-check: skip` sa linya bago ang code block upang hindi isama ang sinadyang halimbawa ng retiradong command.
  Sa lokal na kapaligiran, i-install ang parehong mga extension, pagkatapos ay patakbuhin ang script mula sa root ng repository.
- **Siklo ng buhay ng modelo:** sa lingguhang iskedyul at sa mga manu-manong pagpapatakbo (hindi sa mga pull request, dahil binabasa nito ang
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` hinahanap nito ang bawat pangalan ng modelong ginagamit sa mga
  source at inihahambing ang mga ito sa iskedyul ng pagreretiro ng Learn. Nagbibigay ito ng babala 180 araw bago ang pagreretiro at nabibigo
  60 araw bago ito, o kapag nagretiro na ang isang modelo. Hindi isinasama ang mga modelong ipinagbabawal ng kurso.
- **Smoke test:** `.github/workflows/smoke-test-hosted-agent.yml` maaaring mag-invoke ng umiiral na naka-host na,
  default na prompt, o pinamamahalaang deployment ng harness (`workflow_dispatch` sa `main`, OIDC).
  Hindi kailangan ng mga kredensyal o deployment sa Azure para sa mga pagsusuri ng pull request. Ang aralin tungkol sa AKS hosting
  (Aralin 8) ay saklaw offline lamang: mga unit test at `azd ai agent doctor --local-only`.

Awtomatikong natutuklasan ng CI ang `.py` mga file at `azure.yaml` mga kahulugan, kaya nasasaklaw ang mga bagong sample nang hindi ine-edit ang
workflow. Ang bagong test suite (isang `tests/` folder sa tabi ng isang `requirements.txt`) ay nangangailangan ng isang entry sa
`python-samples` matrix; hindi papasa ang contract test hangga't hindi ito naidaragdag. Huwag mag-commit ng code na hindi pumapasa
`py_compile`.

## Mga konbensiyon sa pag-commit

- Magsulat ng mga nakatutok na commit na may malinaw, utos na mensahe.
- Isama ang co-author trailer sa mga commit na tulong ng agent:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Huwag mag-commit ng mga generated cache, virtual environment, o `.env` na mga file (lahat ay git-ignored).

## Saan gumawa ng mga partikular na pagbabago

| Pagbabago | Lokasyon |
|--------|----------|
| Salaysay ng kurso / teksto ng aralin | `lesson-*/README.md` (sa source lang—huwag kailanman `translations/`) |
| Code na maaaring patakbuhin | `lesson-*/**.py`, `setup_vector_store.py` |
| Mga dependency | `requirements.txt` file (panatilihing naka-pin ang mga bersyon). Nagbubukas ang Dependabot ng mga pinagsama-samang lingguhang update; pagsamahin lang ang mga ito kapag pumasa ang workflow ng validation ng kurso |
| Dokumentasyon ng env var | `.env.example`, sa antas ng aralin `.env.example` |
| CI / static na gate | `.github/workflows/` |
| Mga kasanayan sa kurso para sa mga AI assistant | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->