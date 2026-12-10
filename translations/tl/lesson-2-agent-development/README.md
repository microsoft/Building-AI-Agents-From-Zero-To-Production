# Pagbuo ng Ahente ng AI, Aralin 2

Maligayang pagdating sa ikalawang aralin ng “Kurso sa Pagbuo ng mga Ahente ng AI mula Simula hanggang Produksyon”!

Sa araling ito, tatalakayin natin ang:

- Mga tool para gumawa ng mga ahente ng AI
  
- Mga tagubilin sa pag-set up ng mga mapagkukunan para sa pagbuo

- Mga pinakamahuhusay na kasanayan sa pagbuo ng mga ahente ng AI
  
- Sunod-sunod na pagtalakay sa code para gumawa ng mga ahente ng AI
  
Magsimula tayo sa pagtingin sa mga tool na gagamitin natin para gumawa ng mga ahente ng AI.

## Mga tool at tagubilin sa pag-set up

### Microsoft Foundry

Para sa pag-access sa mga Large Language Model (LLM) gagamitin natin ang [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry). May mga gastos sa paggamit ng Foundry, kaya tiyaking sundin ang mga tagubilin sa pag-set up ng account kung wala ka pang access.

### Mga modelo ng OpenAI

Naka-configure ang mga sample ng code ng ahente sa kursong ito para gumamit ng mga modelo ng OpenAI sa pamamagitan ng [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry).

Gamitin ang gabay na ito para matutunan kung paano mag-deploy ng modelo gamit ang Foundry: [Mag-deploy ng mga modelo ng Microsoft Foundry sa portal ng Foundry](https://learn.microsoft.com/azure/ai-foundry/foundry-models/how-to/deploy-foundry-models?view=foundry-classic)

Pumili ng isang modelo mula sa seryeng GPT-5 (halimbawa `gpt-5.1`) para sa kursong ito. Iwasan ang mga retiradong modelo gaya ng GPT-4o at GPT-4.1, na aabot sa katapusan ng buhay ng serbisyo sa 2026.

### Microsoft Agent Framework

Gaya ng nabanggit kanina, gagamitin natin ang [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) para gumawa at mag-orkestra ng ating mga ahente ng AI.

Kakailanganin mo ang **Python 3.12 o mas bago**. Para i-install ang Microsoft Agent Framework at iba pang kinakailangang package, patakbuhin ang sumusunod na command habang nasa root directory ng proyektong ito:

```bash
pip install -r requirements.txt
```

### Mag-authenticate gamit ang Azure

Nag-a-authenticate ang mga ahente sa Microsoft Foundry gamit ang iyong mga kredensyal sa Azure CLI
(`AzureCliCredential`), kaya dapat kang mag-sign in bago magpatakbo ng anumang sample:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Tiyaking may account mo ang tungkuling **Azure AI User** o katumbas nito (o katumbas) sa proyekto ng Foundry
para matawag nito ang mga API ng modelo at ahente.

### I-set up ang mga variable na .env

Para patakbuhin ang mga sample ng code sa kursong ito, kakailanganin mong gumawa ng `.env` file sa root directory ng proyektong ito. 

Para mapadali ito, maaari mong kopyahin ang ibinigay na `.env.example` file:

```bash
cp .env.example .env
``` 

Pagkatapos, punan ang dalawang variable na binabasa ng mga ahente (ang `FoundryChatClient` kinukuha ang mga ito
nang kusa):

| Variable | Ano ito | Saan ito makikita |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Ang iyong proyekto sa Foundry **proyekto** endpoint, na nagtatapos sa `/api/projects/<project>` | Portal ng Foundry → ang iyong proyekto → **Pangkalahatang-ideya** → *Mga endpoint* |
| `FOUNDRY_MODEL` | Ang pangalan ng deployment ng modelo na ginagamit ng iyong mga ahente (halimbawa `gpt-5.1`) | Portal ng Foundry → **Mga modelo + endpoint** |

### Gumawa ng vector store ng mga empleyado

Isang sample — ang **Employee Search Agent** — ay naghahanap sa direktoryo ng mga empleyado na nakaimbak sa isang
Microsoft Foundry **vector store**. Gawin ito nang isang beses at kopyahin ang ID na ilalabas nito papunta sa iyong `.env`
bilang `VECTOR_STORE_ID` (patakbuhin mula sa root ng repository para makuha nito ang iyong `.env`):

```bash
python lesson-2-agent-development/setup_vector_store.py
```

### Magpatakbo ng sample

May sarili at lokal na DevUI ang bawat ahente. Halimbawa:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Pagkatapos, buksan ang inilabas na `http://localhost:<port>` URL sa iyong browser para makipag-chat sa ahente.

## Ang mga ahente sa araling ito

Ang bawat sample ay isang standalone na ahente na ginawa gamit ang Microsoft Agent Framework. Sama-sama nilang
ipinatutupad ang mga senaryong idinisenyo mo sa [Aralin 1](../lesson-1-agent-design/README.md):

| Sample | Senaryo sa Aralin 1 | Ginamit na tool | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Senaryo 1 — Paghahanap ng Empleyado | Naka-host sa Foundry **paghahanap ng file** sa isang vector store | 8090 |
| `task-recommendation-agent.py` | Senaryo 2 — Rekomendasyon ng Gawain | **GitHub MCP** server (naka-host na MCP tool) | 8095 |
| `azure-learning-agent.py` | Senaryo 3 — Katulong sa Code (pananaliksik) | **Microsoft Learn MCP** server (naka-host na MCP tool) | 8092 |
| `coding-agent.py` | Senaryo 3 — Katulong sa Code (code) | **Code Interpreter** | 8093 |
| `learning-recommendation-agent.py` | Pantulong na ahente | Learn MCP + pangangatwiran | 8091 |
| `agent-orchestration.py` | Pinag-uugnay ang mga senaryo | Maraming ahente **paglilipat ng kontrol** orkestrasyon | 8094 |

> **Paalala tungkol sa Task Recommendation Agent.** `task-recommendation-agent.py` nangangailangan ng
> `GITHUB_PERSONAL_ACCESS_TOKEN` sa iyong `.env` (gumawa nito sa
> <https://github.com/settings/personal-access-tokens/new>). Binabasa nito ang kamakailang aktibidad ng isang developer sa
> GitHub at nagrerekomenda ng 1–3 bukas na isyu na tumutugma — eksaktong gaya ng disenyo sa Senaryo 2.
> Ito lang ang sample na tumatawag sa GitHub; kailangan lang ng iyong proyekto sa Foundry ang iba pa.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->