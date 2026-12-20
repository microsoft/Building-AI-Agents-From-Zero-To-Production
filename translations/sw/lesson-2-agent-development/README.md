# Somo la 2: Uundaji wa Mawakala

Katika Somo la 1, ulilinganisha maswali ya kuanza kazi na zana. Hapa utasanidi wakala wako wa kwanza wa ndani, kuthibitisha jibu kwa kutumia saraka ya wafanyakazi, na kuona jinsi mratibu anavyokabidhi ombi kwa mtaalamu.

## Zana na Maelekezo ya Usanidi

### Microsoft Foundry

Sampuli huendeshwa katika mchakato wako wa Python na hutumia [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) kwa ajili ya uelekezaji wa modeli na zana zilizopangishwa. Kufungua DevUI yake hakusambazi wakala. Kutuma ujumbe na kuhifadhi faili kunaweza kutozwa ada.

### Miundo ya OpenAI

Mifano ya msimbo wa mawakala katika kozi hii imesanidiwa kutumia miundo ya OpenAI kupitia [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Fuata [Sanidi rasilimali za Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) ili kusambaza `gpt-5.1` kwa ajili ya gumzo. Kwa maombi ya kuweka msimbo, sambaza pia `gpt-5-codex` katika mradi huohuo. Rekodi **majina ya deployment**, ambayo si lazima yawe majina ya modeli.

### Microsoft Agent Framework

Kama ilivyotajwa awali, tutatumia [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) kuunda na kuratibu Mawakala wetu wa AI.

Ukiwa kwenye mzizi wa hazina, unda mazingira pepe kwa kutumia **Python 3.12 au toleo la baadaye** na uyaamilishe. Kisha sakinisha vifurushi vya kozi vilivyobainishwa:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Thibitisha utambulisho wako kwa Azure

Mawakala huthibitisha utambulisho wao katika Microsoft Foundry kwa kutumia vitambulisho vyako vya Azure CLI
(`AzureCliCredential`), kwa hivyo lazima uingie kabla ya kuendesha sampuli yoyote:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Hakikisha akaunti yako ina jukumu la **Foundry User** kwenye mradi wa Foundry ili iweze kuunda
na kujaribu mawakala. Jukumu hili hapo awali liliitwa **Azure AI User**; Kitambulisho chake cha jukumu na
ruhusa zake hazijabadilika. Tazama [Udhibiti wa ufikiaji unaotegemea majukumu wa Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ikiwa tovuti bado inaonyesha jina la zamani wakati wa kubadilisha jina.

### Sanidi Vigezo vya .env

Ili kuendesha sampuli za msimbo katika kozi hii, utahitaji kuunda `.env` faili katika saraka ya mzizi ya mradi huu. 

Ili kurahisisha, unaweza kunakili `.env.example` faili iliyotolewa:

```bash
cp .env.example .env
``` 

Jaza mipangilio hii ya deployment:

| Kigezo | Maelezo yake | Mahali pa kukipata |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | endpoint ya mradi wako wa **Foundry** inayoishia kwa `/api/projects/<project>` | Tovuti ya Foundry → mradi wako → **Muhtasari** → *Endpoints* |
| `FOUNDRY_MODEL` | Jina la deployment ya modeli ambayo mawakala wako hutumia (kwa mfano `gpt-5.1`) | Tovuti ya Foundry → **Models + endpoints** |
| `FOUNDRY_CODING_MODEL` | Deployment inayotumika kwa uandishi wa msimbo (kwa chaguomsingi ni `gpt-5-codex`) | Mradi huohuo → **Models + endpoints** |

### Unda hifadhi ya vekta ya wafanyakazi

Wakala wa wafanyakazi, mtiririko wa kazi wa kukabidhi na Somo la 3 hutafuta katika saraka ya wafanyakazi iliyo kwenye
Microsoft Foundry **hifadhi ya vekta**. Iunde mara moja na unakili kitambulisho kinachoonyeshwa ndani ya `.env`
kama `VECTOR_STORE_ID` (endesha kutoka kwenye mzizi wa hazina ili ipate `.env`):

```bash
python setup_vector_store.py
```

Njia zote mbili za usanidi hupakia [`data/employees.md`](../data/employees.md) faili ileile kwenye hifadhi mpya; endesha moja tu. Ukitumia akaunti yako mwenyewe ya hifadhi, kagua [ruhusa za utafutaji wa faili](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), ikiwemo ruhusa ya **Storage Blob Data Contributor** ya kupakia faili.

### Endesha sampuli

Kila wakala huendesha DevUI yake ya ndani. Kwa mfano:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Fungua `http://localhost:8090`. DevUI ikiomba bearer token, bandika **tokeni ya DevUI ya ndani** kutoka kwenye terminal, si vitambulisho vyako vya Azure au GitHub. Jaribu “Nani anayesimamia Timu ya Uhandisi wa AI?” na uhakiki jibu kwa kulinganisha na [`data/employees.md`](../data/employees.md). Simamisha seva kwa Ctrl+C. Tumia tena hifadhi ya vekta katika Somo la 3; ukimaliza kozi, iondoe pamoja na faili iliyopakiwa kutoka kwenye mradi.

## Mawakala katika somo hili

Kila sampuli ni wakala wa kujitegemea aliyejengwa kwa Microsoft Agent Framework. Kwa pamoja, wanatekeleza
hali ulizobuni katika [Somo la 1](../lesson-1-agent-design/README.md):

| Sampuli | Hali ya Somo la 1 | Zana iliyotumika | Lango |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Hali ya 1 — Utafutaji wa Wafanyakazi | ya Foundry iliyopangishwa **utafutaji wa faili** kupitia hifadhi ya vekta | 8090 |
| `task-recommendation-agent.py` | Hali ya 2 — Pendekezo la Kazi | **GitHub MCP** seva (zana ya MCP iliyopangishwa) | 8095 |
| `azure-learning-agent.py` | Hali ya 3 — Msaidizi wa Msimbo (utafiti) | **Microsoft Learn MCP** seva (zana ya MCP iliyopangishwa) | 8092 |
| `coding-agent.py` | Hali ya 3 — Msaidizi wa Msimbo (msimbo) | Modeli ya kuweka msimbo moja kwa moja; hakuna zana ya Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Wakala msaidizi | Learn MCP + hoja | 8091 |
| `agent-orchestration.py` | Huelekeza maswali kuhusu watu, mafunzo na uandishi wa msimbo (haiiti GitHub) | uratibu wa **kukabidhi** wa mawakala wengi | 8094 |

Ili kujaribu kukabidhi, anza `python lesson-2-agent-development/agent-orchestration.py` na ufungue lango la 8094. Uliza “Nionyeshe mfano wa Python wa Azure Function inayotumia HTTP.” Tazama jinsi triage inavyokabidhi ombi kwa wakala wa mafunzo ili atafute nyaraka, kisha kwa wakala wa uandishi wa msimbo ili atoe kipande cha msimbo. Kagua msimbo uliotengenezwa kabla ya kuuendesha mwenyewe.

> **Dokezo kuhusu Wakala wa Pendekezo la Kazi.** `task-recommendation-agent.py` unahitaji
> `GITHUB_PERSONAL_ACCESS_TOKEN` katika akaunti yako ya `.env` (unda moja katika
> <https://github.com/settings/personal-access-tokens/new>). Husoma
> commit za hivi karibuni za GitHub za msanidi programu na masuala yaliyo wazi katika hazina utakayotaja. Tumia tokeni ya muda mfupi yenye ruhusa zilizobainishwa kwa kina
> yenye ufikiaji wa kusoma pekee wa **Contents** na **Issues** katika hazina unazotaka pekee.
> Wakala hutuma tokeni kupitia Foundry hadi GitHub. Usiibandike kwenye DevUI.

Ili kulinganisha mawakala hawa wanaoendeshwa ndani ya mchakato na rasilimali yenye matoleo katika Foundry, endelea kwenye mifano ya [wakala wa prompt uliohifadhiwa na harness ya Microsoft Copilot](./saved-agents/README.md). Ili kumwezesha mtumiaji kuzungumza na wakala badala ya kuandika, tazama [Somo la 11: mawakala wa sauti](../lesson-11-voice-agents/README.md).

## Rasilimali

- [Muhtasari wa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mawakala wa prompt katika Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Tumia harness ya Microsoft Copilot pamoja na mawakala wa prompt (hakikisho)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tangazo la harness ya Microsoft Copilot na ustahimilivu wa wakala aliyepangishwa](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mawakala wanaotumia harness ya Microsoft Copilot katika Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Linganisha mawakala declarative na custom engine kwa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Ujumuishaji wa Microsoft Agent Framework na Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Udhibiti wa ufikiaji unaotegemea majukumu katika Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->