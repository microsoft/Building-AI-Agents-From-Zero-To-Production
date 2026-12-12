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

1. **Huwag kailanman mag-commit ng mga lihim.** Tanging `*.env.example` na file lang ang sinusubaybayan; ang mga aktuwal na `.env` file ay
   hindi isinasama sa Git. Huwag mag-hardcode ng mga endpoint, key, token, o connection string sa mga sample o dokumentasyon.
2. **Huwag galawin ang `translations/` o `translated_images/`.** Awtomatikong ginagawa ang mga ito ng isang
   GitHub Action para sa pagsasalin. Huwag kailanman i-edit nang mano-mano ang mga ito; sa mga lesson
   file lamang sa pinakamataas na antas gumawa ng mga pagbabago sa source.
3. **Walang mga hindi na ginagamit na modelo.** Gamitin ang **`gpt-5.1`** para sa chat/eval at **`gpt-5-codex`** para sa coding.
   Huwag **na** magpakilala ng `gpt-4o`, `gpt-4.1`, o anumang hindi na ginagamit na modelo, at huwag gamitin ang *GitHub Models*
   (na itinigil noong Hulyo 30, 2026) — inihahatid ang lahat ng modelo sa pamamagitan ng Microsoft Foundry. Itinatakda ang pagreretiro ng mga modelo ayon sa
   [iskedyul na inilathala ng Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   batay sa petsang Disyembre 10, 2026, `gpt-5-codex` ay magre-retire sa Marso 17, 2027 at `gpt-5.1` sa Hulyo 13, 2027. Ang lingguhang
   `check_model_lifecycle.py` takbo ay nagbibigay ng babala 180 araw bago ito at nabibigo 60 araw bago ito. Kapag nangyari iyon, i-deploy ang
   kapalit, baguhin nang sabay ang mga default, `.env.example` file, `azure.yaml` at dokumentasyon, at ulitin ang
   mga live na pagsusuri ng mga lesson bago mag-merge.
4. **Gamitin ang kasalukuyang SDK surface.** Itinatakda ng mga sample bilang target ang mga component package ng Agent Framework na naka-pin sa `requirements.txt`
   kasama ang `FoundryChatClient` at ang **Responses API**. Huwag ibalik ang mas lumang
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mga pattern.
5. **Panatilihing napapanahon ang mga termino**: *Microsoft Foundry* (hindi "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *hosted agent sa sarili mong AKS cluster (BYO AKS, preview)*.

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
Patakbuhin ang bawat Python contract suite sa environment para sa sarili nitong `requirements.txt`.

- **Static na pagsusuri (dapat pumasa bago mag-commit):** i-byte-compile ang bawat sample.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Sa Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Mga link sa Markdown:** Sinusuri ng CI ang lahat ng source Markdown gamit ang lychee. Suriin offline ang mga lokal na anchor
  at mga pampublikong link gamit ang `.github/lychee.toml`.
- **Mga offline contract test:** `tests/test_repository_contracts.py` nagpapabagsak sa build kapag ang isang azd
  `azure.yaml` ay tumutukoy sa nawawalang proyekto, entry point o Dockerfile, nagbabasa ng variable na hindi nakatala sa README o
  `.env.example` mga dokumento, o kapag nawawala ang test suite sa CI matrix. Sinusuri rin nito ang mga source para sa
  mga retiradong modelo, legacy client, endpoint ng GitHub Models at mga live identifier o secret. Ang mga
  mensahe nito ay tumutukoy sa file at tuntunin, hindi kailanman sa tumugmang value.
- **Mga definition ng azd at mga dokumentadong command:** ang `manifests` ini-install ng CI job ang mga extension ng azd na nakalista
  sa `.github/azd-extensions.txt`, pinapatakbo ang `azd ai agent doctor --local-only` sa bawat `azure.yaml` na
  matagpuan nito, at pinapatakbo ang `python .github/scripts/check_azd_docs.py`na sumusuri sa mga halimbawa ng Markdown at
  GitHub Actions `run:` mga block para sa `azd` mga command, subcommand at flag na wala sa naka-install na
  CLI. Ginagamit ng mga pull request ang naka-pin na azd at
  mga bersyon ng extension; pinapatakbo rin ng lingguhang iskedyul ang pinakabagong release (`azd ext install
  microsoft.foundry`), kaya lumilitaw doon ang pagbabago mula sa upstream bago ito makarating sa mga mag-aaral. Ilagay ang
  `docs-check: skip` sa linya bago ang code block para hindi isama ang sinadyang halimbawa ng retiradong command.
  Sa lokal na environment, i-install ang parehong extension, pagkatapos ay patakbuhin ang script mula sa root ng repository.
- **Siklo ng buhay ng modelo:** sa lingguhang iskedyul at mga manual na run (hindi sa mga pull request, dahil binabasa nito ang
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` hinahanap ang bawat pangalan ng modelo na ginagamit sa mga
  source at inihahambing ito sa iskedyul ng pagreretiro sa Learn. Nagbibigay ito ng babala 180 araw bago ang pagreretiro at nagpapabagsak
  60 araw bago nito, o kapag nagretiro na ang modelo. Hindi isinasama ang mga modelong ipinagbabawal ng kurso.
- **Smoke test:** `.github/workflows/smoke-test-hosted-agent.yml` maaaring tumawag sa isang umiiral na naka-host na,
  default na prompt, o managed harness deployment (`workflow_dispatch` sa `main`, OIDC).
  Hindi kailangan ng mga kredensyal o deployment sa Azure para sa mga pagsusuri ng PR. Ang aralin tungkol sa pagho-host ng AKS
  (Aralin 8) ay saklaw lamang offline: mga unit test at `azd ai agent doctor --local-only`.

Awtomatikong natutuklasan ng CI `.py` mga file at `azure.yaml` mga depinisyon, kaya nasasaklaw ang mga bagong sample nang hindi ine-edit
ang workflow. Isang bagong test suite (isang `tests/` folder na katabi ng isang `requirements.txt`) ay nangangailangan ng isang entry sa
`python-samples` matrix; mabibigo ang contract test hangga't hindi ito naidaragdag. Huwag mag-commit ng code na pumapalya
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
| salaysay ng kurso / teksto ng aralin | `lesson-*/README.md` (sa source lamang—huwag kailanman `translations/`) |
| Maisasagawang code | `lesson-*/**.py`, `setup_vector_store.py` |
| Mga dependency | `requirements.txt` mga file (panatilihing naka-pin ang mga bersyon). Nagbubukas ang Dependabot ng mga pinagsama-samang lingguhang update; pagsamahin lang ang mga ito kapag pumasa ang workflow ng pagpapatunay ng kurso |
| Dokumentasyon ng mga environment variable | `.env.example`, sa antas ng aralin `.env.example` |
| CI / static na pagsusuri | `.github/workflows/` |
| Mga kasanayan sa kurso para sa mga AI assistant | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->