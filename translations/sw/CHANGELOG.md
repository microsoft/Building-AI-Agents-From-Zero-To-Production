# Kumbukumbu ya mabadiliko

Mabadiliko yote muhimu ya **Kujenga Mawakala wa AI kutoka Mwanzo hadi Uzalishaji** yameandikwa hapa.

Muundo huu unategemea [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Kozi hii ni mtaala unaoendelea kubadilika badala ya kifurushi cha programu chenye matoleo, hivyo taarifa zimepangwa
kwa tarehe ambayo kundi la mabadiliko lilitekelezwa badala ya nambari ya toleo la kisemantiki.

## 13 Julai 2026

### Vilivyoongezwa
- **Usafi wa hazina kwa kushiriki hadharani** — imeimarishwa `.gitignore` kwa sehemu maalum za
  Python / notebook / siri / OS (aina mbalimbali za faili za mazingira, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), huku kila `*.env.example`
  ikiendelea kufuatiliwa. Imeongezwa hii `CHANGELOG.md`, mwongozo wa `AGENTS.md` mchangiaji/wakala, na ujuzi wa kozi
  katika faili.

### Vilivyobadilishwa
- Hazina imetayarishwa kwa kushiriki hadharani: vitambulisho vya kibinafsi na vya mazingira halisi vimeondolewa
  (majina ya akaunti, miradi, vikundi vya rasilimali na utambulisho) kutoka kwenye nyaraka zilizochapishwa, na ripoti ya ndani ya
  kisasaishaji/uchambuzi wa mapengo imeondolewa kwenye hazina (muhtasari wake kwa wanafunzi unapatikana katika
  kumbukumbu hii ya mabadiliko).

## [2026 Foundry modernisation]

Usasishaji kamili wa kiufundi, istilahi na mtaala unaoifanya kozi iendane na jukwaa la
**Microsoft Foundry 2026** . Tazama `MIGRATION-GUIDE.md` kwa maelezo ya uhamishaji wa kiwango cha msimbo.

### Vilivyoongezwa
- **Somo la 5 – Mawakala Wapangishiwa wa Uzalishaji** (`lesson-5-hosted-agents-production/`): Hosted Agents dhidi ya
  Capability Hosts, Cosmos DB yako mwenyewe / Storage / AI Search, uhifadhi wa kumbukumbu na thread,
  michakato ya uidhinishaji wa Hosted MCP, na orodha ya ukaguzi wa utawala.
- **Somo la 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): fafanua zana mara moja na uzisimamie
  katika sehemu moja, pamoja na sampuli inayoweza kuendeshwa (`toolbox_agent.py`) inayofikia toolbox kupitia
  endpoint moja ya MCP.
- **Somo la 7 – Mawakala Wengi na A2A** (`lesson-7-multi-agent-a2a/`): fanya wakala apatikane kupitia
  itifaki wazi ya Agent-to-Agent (A2A) ya (`a2a_server.py`) na utumie wakala wa mbali kama mshirika
  (`a2a_client.py`). Imethibitishwa katika mazingira halisi kuanzia mwanzo hadi mwisho.
- **Wakala wa Kupendekeza Kazi** (`lesson-2-agent-development/task-recommendation-agent.py`):
  unatekeleza Somo la 1, Tukio la 2 kwa kutumia seva ya mbali ya GitHub MCP kama zana.
- **Skripti ya kusanidi hifadhi ya vekta** (`setup_vector_store.py`): huunda na kujaza hifadhi ya vekta
  ambayo wakala wa kutafuta wafanyakazi hutegemea (ilitajwa awali lakini haikuwepo).
- **Jaribio la awali la CI na kizuizi cha ukaguzi tuli** (`.github/workflows/smoke-test-hosted-agent.yml`): kazi ya `static` huendesha
  `py_compile` na markdown-link-check kwa kila PR/push; kazi ya `smoke` huendesha hatua ya AI Smoke Test
  dhidi ya wakala pangishiwa aliyesambazwa (OIDC, `workflow_dispatch`).
- **Mahitaji ya awali na mwongozo wa usanidi** vimeongezwa kwa kila somo na kwenye README ya msingi
  (Python 3.12+, `az login`, mwongozo wa modeli, gharama na usafishaji).
- **Nyaraka mpya kuu**: `MIGRATION-GUIDE.md`.

### Vilivyobadilishwa
- **Kubadilisha jina**: *Azure AI Foundry* → **Microsoft Foundry** katika kozi nzima.
- **Uhamishaji wa SDK** kwenda kwenye API ya sasa ya Microsoft Agent Framework — sampuli sasa zinatumia
  `agent-framework` `1.2.0` pamoja na `FoundryChatClient` na **Responses API**, zikichukua nafasi ya
  mifumo ya awali ya `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` .
- **Vitegemezi vilivyofungiwa matoleo**: `requirements.txt` sasa inafungia matoleo ya `agent-framework`, `agent-framework-foundry`
  na vifurushi vinavyohusiana badala ya kusakinisha matoleo ya awali yasiyofungiwa, na hivyo kufanya sampuli ziweze kuzalishwa tena.
- **Vigeu vya mazingira** vimesawazishwa katika `deploy.py`, `agent.yaml`, `main.py` na faili za
  `.env.example` .
- Michoro ya usanifu ya README na katalogi ya/matukio ya mawakala imeandikwa upya ili ilingane na msimbo uliotolewa.

### Vilivyorekebishwa
- Kiungo kisichofanya kazi kutoka README ya msingi kwenda Somo la 4 kimerekebishwa (`lesson-4-agentdeployment`).
- README ya Somo la 3 ambayo awali ilikuwa tupu imeandikwa (tathmini na ufuatiliaji wa mfumo).
- Mfumo uliopitwa na wakati wa `asyncio.get_event_loop().run_until_complete` umebadilishwa katika
  wakala wa kupendekeza mafunzo.

### Vilivyopitwa na wakati / Vilivyoondolewa
- Matumizi yote ya modeli zilizostaafishwa za **GPT-4o / GPT-4.1** yameondolewa. Sampuli za mazungumzo na tathmini sasa zinatumia
  **gpt-5.1**; sampuli za uandishi wa msimbo zinatumia **gpt-5-codex**.
- Imeandikwa kuwa **GitHub Models** inastaafishwa (30 Julai 2026); kozi inatoa modeli zote
  kupitia Microsoft Foundry na haitegemei GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->