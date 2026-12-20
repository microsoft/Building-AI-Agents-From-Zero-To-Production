# Aralin 2: Pagbuo ng Agent

Sa Aralin 1, iniugnay mo ang mga tanong sa onboarding sa mga tool. Dito, iko-configure mo ang una mong lokal na agent, ibe-verify ang isang sagot gamit ang direktoryo ng mga empleyado, at makikita kung paano ipinapasa ng isang coordinator ang kahilingan sa isang espesyalista.

## Mga Tool at Tagubilin sa Pag-setup

### Microsoft Foundry

Tumatakbo ang mga sample sa proseso ng iyong Python at gumagamit ng [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) para sa paghinuha ng modelo at mga naka-host na tool. Hindi nagde-deploy ng agent ang pagbubukas sa DevUI ng mga ito. Maaaring magkaroon ng singil sa pagpapadala ng mga mensahe at pag-iimbak ng mga file.

### Mga Modelo ng OpenAI

Naka-configure ang mga sample ng agent code sa kursong ito para gumamit ng mga modelo ng OpenAI sa pamamagitan ng [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Sundin ang mga tagubilin sa [Pag-set up ng mga resource ng Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) para i-deploy ang `gpt-5.1` para sa chat. Para sa mga coding request, i-deploy din ang `gpt-5-codex` sa parehong proyekto. Itala ang mga **pangalan ng deployment**, na hindi kailangang kapareho ng mga pangalan ng modelo.

### Microsoft Agent Framework

Gaya ng nabanggit kanina, gagamitin natin ang [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) para gumawa at mag-orchestrate ng ating mga AI Agent.

Mula sa root ng repository, gumawa ng virtual environment gamit ang **Python 3.12 o mas bago** at i-activate ito. Pagkatapos, i-install ang mga naka-pin na package ng kurso:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Magpatotoo gamit ang Azure

Nagpapatotoo ang mga agent sa Microsoft Foundry gamit ang mga kredensyal mo sa Azure CLI
(`AzureCliCredential`), kaya dapat kang mag-sign in bago magpatakbo ng anumang sample:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Tiyaking mayroon sa iyong account ang tungkuling **Foundry User** sa proyekto ng Foundry upang makabuo ito ng mga
at masubok ang mga agent. Dating tinatawag na **Azure AI User**; ang tungkuling ito; hindi nagbago ang ID ng tungkulin at ang mga pangunahing
pahintulot. Tingnan ang [Kontrol sa pag-access batay sa tungkulin ng Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
kung lumang pangalan pa rin ang ipinapakita ng portal habang isinasagawa ang pagpapalit ng pangalan.

### I-setup ang mga variable sa .env

Para patakbuhin ang mga sample ng code sa kursong ito, kailangan mong gumawa ng `.env` file sa root na direktoryo ng proyektong ito. 

Para mapadali ito, maaari mong kopyahin ang ibinigay na `.env.example` file:

```bash
cp .env.example .env
``` 

Punan ang mga setting ng deployment na ito:

| Variable | Ano ito | Saan ito mahahanap |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Endpoint ng proyekto mo sa Foundry, **proyekto** na nagtatapos sa `/api/projects/<project>` | Portal ng Foundry → proyekto mo → **Pangkalahatang-ideya** → *Mga endpoint* |
| `FOUNDRY_MODEL` | Pangalan ng deployment ng modelo na ginagamit ng mga agent mo (halimbawa `gpt-5.1`) | Portal ng Foundry → **Mga modelo + endpoint** |
| `FOUNDRY_CODING_MODEL` | Deployment na ginagamit para sa coding (nakatakda bilang default sa `gpt-5-codex`) | Parehong proyekto → **Mga modelo + endpoint** |

### Gumawa ng vector store para sa mga empleyado

Naghahanap sa direktoryo ng mga empleyado ang employee agent, ang handoff workflow, at Aralin 3. Nakaimbak ang direktoryong ito sa isang
Microsoft Foundry **vector store**. Gawin ito nang isang beses at kopyahin ang ID na ipi-print nito papunta sa iyong `.env`
bilang `VECTOR_STORE_ID` (patakbuhin mula sa root ng repository para makuha nito ang iyong `.env`):

```bash
python setup_vector_store.py
```

Ina-upload ng dalawang entry point ng pag-setup ang parehong [`data/employees.md`](../data/employees.md) sa isang bagong store; isa lang ang patakbuhin. Kung sarili mong storage account ang gagamitin mo, tingnan ang mga [pahintulot sa paghahanap ng file](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), kabilang ang **Storage Blob Data Contributor** para sa mga pag-upload.

### Magpatakbo ng sample

May sariling lokal na DevUI ang bawat agent. Halimbawa:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Buksan ang `http://localhost:8090`. Kung humingi ang DevUI ng bearer token, i-paste ang **lokal na DevUI token** mula sa terminal, hindi ang mga kredensyal mo sa Azure o GitHub. Subukan ang “Sino ang namamahala sa AI Engineering Team?” at ihambing ang sagot sa [`data/employees.md`](../data/employees.md). Ihinto ang server gamit ang Ctrl+C. Gamitin muli ang vector store para sa Aralin 3; alisin ito at ang na-upload na file sa proyekto kapag natapos mo na ang kurso.

## Ang mga agent sa araling ito

Bawat sample ay isang standalone na agent na ginawa gamit ang Microsoft Agent Framework. Sama-sama nilang
ipinatutupad ang mga sitwasyong idinisenyo mo sa [Aralin 1](../lesson-1-agent-design/README.md):

| Sample | Sitwasyon sa Aralin 1 | Ginamit na tool | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Sitwasyon 1 — Paghahanap ng Empleyado | Naka-host sa Foundry **paghahanap ng file** sa isang vector store | 8090 |
| `task-recommendation-agent.py` | Sitwasyon 2 — Rekomendasyon ng Gawain | **GitHub MCP** server (naka-host na MCP tool) | 8095 |
| `azure-learning-agent.py` | Sitwasyon 3 — Assistant sa Code (pananaliksik) | **Microsoft Learn MCP** server (naka-host na MCP tool) | 8092 |
| `coding-agent.py` | Sitwasyon 3 — Assistant sa Code (code) | Direktang modelo para sa coding; walang Code Interpreter tool | 8093 |
| `learning-recommendation-agent.py` | Sumusuportang agent | Learn MCP + pangangatwiran | 8091 |
| `agent-orchestration.py` | Nagdidirekta ng mga tanong tungkol sa mga tao, pag-aaral, at coding (hindi tumatawag sa GitHub) | handoff ng maraming agent **handoff** orchestration | 8094 |

Para subukan ang handoff, simulan ang `python lesson-2-agent-development/agent-orchestration.py` at buksan ang port 8094. Itanong ang “Ipakita sa akin ang isang halimbawa sa Python ng Azure Function na na-trigger ng HTTP.” Tingnan kung ipapasa ng triage ang kahilingan sa learning agent para sa dokumentasyon, at pagkatapos ay sa coding agent para sa snippet. Suriin ang nabuong code bago mo ito patakbuhin.

> **Tandaan tungkol sa Task Recommendation Agent.** `task-recommendation-agent.py` nangangailangan ng
> `GITHUB_PERSONAL_ACCESS_TOKEN` sa iyong `.env` (gumawa nito sa
> <https://github.com/settings/personal-access-tokens/new>). Binabasa nito ang mga kamakailang
> commit sa GitHub at mga bukas na issue sa repository na tinukoy mo. Gumamit ng panandaliang
> token na may read-only na **Contents** at **Issues** access sa mga repository lang na gusto mo.
> Ipinapasa ng agent ang token sa GitHub sa pamamagitan ng Foundry. Huwag itong i-paste sa DevUI.

Para maikumpara ang mga agent na ito na tumatakbo sa proseso sa isang resource na may bersyon sa Foundry, magpatuloy sa mga halimbawa ng [naka-save na prompt agent at Microsoft Copilot harness](./saved-agents/README.md). Para makipag-usap ang user sa agent sa halip na mag-type, tingnan ang [Aralin 11: mga voice agent](../lesson-11-voice-agents/README.md).

## Mga Mapagkukunan

- [Pangkalahatang-ideya ng Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mga prompt agent sa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gamitin ang Microsoft Copilot harness kasama ng mga prompt agent (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunsyo ng Microsoft Copilot harness at katatagan ng naka-host na agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mga agent na pinapagana ng Microsoft Copilot harness sa Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Paghambingin ang mga declarative at custom engine agent para sa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Pagsasama ng Microsoft Agent Framework sa Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kontrol sa pag-access batay sa tungkulin sa Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->