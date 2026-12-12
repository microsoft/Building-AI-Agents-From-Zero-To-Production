# Somo la 2 Maendeleo ya Wakala

Katika Somo la 1 ulihusisha maswali ya kuanza kazi na zana. Hapa utasanidi wakala wako wa kwanza wa ndani, kuthibitisha jibu kwa kutumia saraka ya wafanyakazi, na kuona jinsi mratibu anavyokabidhi ombi kwa mtaalamu.

## Zana na Maelekezo ya Usanidi

### Microsoft Foundry

Sampuli huendeshwa katika mchakato wako wa Python na hutumia [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) kwa ajili ya uhitimishaji wa modeli na zana zinazopangishwa. Kufungua DevUI yake hakusambazi wakala. Kutuma ujumbe na kuhifadhi faili kunaweza kusababisha gharama.

### Mifano ya OpenAI

Sampuli za msimbo wa wakala katika kozi hii zimesanidiwa kutumia modeli za OpenAI kupitia [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Fuata [Sanidi rasilimali za Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) ili kupeleka `gpt-5.1` kwa mazungumzo. Kwa maombi ya kuandika msimbo, pia peleka `gpt-5-codex` katika mradi huo huo. Rekodi **majina ya uwekaji**, ambayo si lazima yawe majina ya modeli.

### Mfumo wa Wakala wa Microsoft

Kama ilivyotajwa awali, tutatumia [Mfumo wa Wakala wa Microsoft](https://github.com/microsoft/agent-framework) kuunda na kuratibu Wakala wetu wa AI.

Kutoka kwenye saraka kuu ya hazina, unda mazingira pepe kwa kutumia **Python 3.12 au matoleo mapya zaidi** na uyaamilishe. Kisha sakinisha vifurushi vya kozi vilivyobainishwa:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Thibitisha na Azure

Wakala hujithibitisha kwa Microsoft Foundry kwa kutumia vyeti vyako vya Azure CLI
(`AzureCliCredential`), kwa hivyo lazima uingie kabla ya kuendesha sampuli yoyote:

```bash
az login
# Ikiwa una usajili zaidi ya mmoja, chagua ule ulio na mradi wako wa Foundry:
az account set --subscription "<your-subscription-id>"
```

Hakikisha akaunti yako ina jukumu la **Foundry User** kwenye mradi wa Foundry ili iweze kuunda
na kujaribu mawakala. Jukumu hili hapo awali liliitwa **Azure AI User**; ID yake ya jukumu na ruhusa zake kuu
hazijabadilika. Tazama [udhibiti wa ufikiaji wa Foundry unaotegemea majukumu](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ikiwa lango bado linaonyesha jina la zamani wakati wa utekelezaji wa mabadiliko ya jina.

### Sanidi Vigezo vya .env

Ili kuendesha sampuli za msimbo katika kozi hii, utahitaji kuunda faili `.env` katika saraka kuu ya mradi huu. 

Ili kuwezesha hili, unaweza kunakili faili lililotolewa la `.env.example`:

```bash
cp .env.example .env
``` 

Jaza mipangilio hii ya utumaji:

| Kigezo | Maana yake | Mahali pa kukipata |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Foundry yako **mradi** endpoint, inayoishia kwa `/api/projects/<project>` | Tovuti ya Foundry → mradi wako → **Muhtasari** → *Endpoints* |
| `FOUNDRY_MODEL` | Jina la deployment ya modeli ambayo mawakala wako hutumia (kwa mfano `gpt-5.1`) | Tovuti ya Foundry → **Modeli + endpoints** |
| `FOUNDRY_CODING_MODEL` | Deployment inayotumika kwa ajili ya kuweka msimbo (kwa chaguomsingi ni `gpt-5-codex`) | Mradi huo huo → **Modeli + endpoints** |

### Unda duka la vector la wafanyakazi

Wakala wa wafanyakazi, mtiririko wa kazi wa kukabidhi na Somo la 3 hutafuta saraka ya wafanyakazi iliyohifadhiwa katika
Microsoft Foundry **hifadhi ya vekta**. Iunde mara moja na unakili kitambulisho inachochapisha kwenye `.env`
kama `VECTOR_STORE_ID` (iendeshe kutoka kwenye mzizi wa hazina ili itumie yako `.env`):

```bash
python setup_vector_store.py
```

Njia zote mbili za usanidi hupakia kitu kilekile [`data/employees.md`](../data/employees.md) kwenye hifadhi mpya; endesha moja tu. Ikiwa unatumia akaunti yako mwenyewe ya hifadhi, angalia [ruhusa za utafutaji wa faili](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), ikijumuisha **Storage Blob Data Contributor** kwa ajili ya upakiaji.

### Endesha sampuli

Kila wakala anaendesha DevUI yake ya ndani. Kwa mfano:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Fungua `http://localhost:8090`. Ikiwa DevUI itakuomba tokeni ya bearer, bandika **tokeni ya ndani ya DevUI** kutoka kwenye terminali, si vitambulisho vyako vya Azure au GitHub. Jaribu “Nani anasimamia Timu ya Uhandisi wa AI?” na ulinganishe jibu na [`data/employees.md`](../data/employees.md). Simamisha seva kwa Ctrl+C. Tumia tena hifadhi ya vekta kwa Somo la 3; iondoe pamoja na faili iliyopakiwa kwenye mradi ukimaliza kozi.

## Wakala katika somo hili

Kila sampuli ni wakala huru aliyojengwa na Mfumo wa Wakala wa Microsoft. Pamoja
hutekeleza hali ulizobuni katika [Somo la 1](../lesson-1-agent-design/README.md):

| Sampuli | Hali ya Somo la 1 | Zana iliyotumika | Lango |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Hali ya 1 — Utafutaji wa Wafanyakazi | Iliyopangishwa na Foundry **utafutaji wa faili** juu ya hifadhi ya vekta | 8090 |
| `task-recommendation-agent.py` | Hali ya 2 — Mapendekezo ya Kazi | **GitHub MCP** seva (zana ya MCP iliyopangishwa) | 8095 |
| `azure-learning-agent.py` | Hali ya 3 — Msaidizi wa Usimbaji (utafiti) | **Microsoft Learn MCP** seva (zana ya MCP iliyopangishwa) | 8092 |
| `coding-agent.py` | Hali ya 3 — Msaidizi wa Usimbaji (msimbo) | Muundo wa usimbaji moja kwa moja; hakuna zana ya Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Wakala saidizi | Learn MCP + utoaji hoja | 8091 |
| `agent-orchestration.py` | Huelekeza maswali kuhusu watu, kujifunza na usimbaji (haiiti GitHub) | Mawakala wengi **hufanya makabidhiano** yaliyoratibiwa | 8094 |

Ili kujaribu kukabidhi kazi, anza `python lesson-2-agent-development/agent-orchestration.py` na ufungue port 8094. Uliza “Nionyeshe mfano wa Python wa Azure Function inayoanzishwa na HTTP.” Tazama triage ikikabidhi kazi kwa wakala wa kujifunza ili atoe nyaraka, kisha kwa wakala wa usimbaji ili atoe kijisehemu cha msimbo. Kagua msimbo uliotengenezwa kabla ya kuuendesha mwenyewe.

> **Dokezo kuhusu Wakala wa Mapendekezo ya Kazi.** `task-recommendation-agent.py` inahitaji tokeni
> `GITHUB_PERSONAL_ACCESS_TOKEN` katika akaunti yako `.env` (unda moja hapa
> <https://github.com/settings/personal-access-tokens/new>). Husoma commit za hivi karibuni za msanidi programu kwenye
> GitHub na masuala yaliyo wazi katika hazina unayotaja. Tumia tokeni yenye ruhusa zilizochaguliwa kwa undani na ya muda mfupi
> yenye ufikiaji wa kusoma pekee wa **Contents** na **Issues** kwa hazina unazotaka pekee.
> Wakala hutuma tokeni kupitia Foundry kwa GitHub. Usiibandike kwenye DevUI.

Ili kulinganisha mawakala hawa wanaoendeshwa ndani ya mchakato na rasilimali yenye matoleo katika Foundry, endelea kwenye [mifano ya wakala wa prompt uliohifadhiwa na mfumo wa Microsoft Copilot](./saved-agents/README.md). Ili kumwezesha mtumiaji kuzungumza na wakala badala ya kuandika, tazama [Somo la 11: mawakala wa sauti](../lesson-11-voice-agents/README.md).

## Rasilimali

- [Muhtasari wa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mawakala wa prompt katika Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Tumia mfumo wa Microsoft Copilot pamoja na mawakala wa prompt (hakiki)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tangazo la mfumo wa Microsoft Copilot na uthabiti wa mawakala wanaopangishwa](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mawakala wanaotumia mfumo wa Microsoft Copilot katika Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Linganisha mawakala tangazo na mawakala wa injini maalum wa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Muunganisho wa Microsoft Agent Framework na Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Udhibiti wa ufikiaji kulingana na jukumu katika Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->