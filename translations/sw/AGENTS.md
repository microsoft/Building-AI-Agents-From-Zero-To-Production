# AGENTS.md

Mwongozo kwa mawakala wa usimbaji wa AI (na wachangiaji binadamu) wanaofanya kazi katika hazina hii. Ikiwa wewe ni
wakala wa kiotomatiki unayefanya mabadiliko hapa, soma faili hii kwanza na ufuate maelekezo yake.

## Kuhusu hazina hii

**Kujenga Mawakala wa AI kuanzia Sifuri hadi Uzalishaji** ni kozi ya mafunzo ya Microsoft. Inawafundisha wasanidi programu
kubuni, kujenga, kutathmini, kusambaza na kuendesha mawakala wa AI kwenye **Microsoft Foundry** kwa kutumia
**Microsoft Agent Framework (MAF)**. Maudhui yamepangwa kama mfululizo wa masomo, kila moja likiwa na
`README.md` na mifano ya Python inayoweza kuendeshwa.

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

Nyaraka za mzizi: `README.md` (anzia hapa), `MIGRATION-GUIDE.md` (maelezo ya uhamishaji wa SDK), `CHANGELOG.md`.

## Kanuni kuu

1. **Usiwahi kuwasilisha siri kwenye commit.** Ni `*.env.example` ndizo zinazofuatiliwa; `.env` halisi zinapuuzwa na
   git. Usiweke endpoints, funguo, tokeni au mifuatano ya muunganisho moja kwa moja kwenye mifano au nyaraka.
2. **Usiguse `translations/` au `translated_images/`.** Hizi huzalishwa kiotomatiki na
   GitHub Action ya tafsiri. Usizihariri wewe mwenyewe; fanya mabadiliko ya chanzo kwenye faili za somo za kiwango cha juu pekee.
   faili
3. **Usitumie modeli zilizopitwa na wakati.** Tumia **`gpt-5.1`** kwa mazungumzo/kwa tathmini na **`gpt-5-codex`** kwa uandishi wa msimbo.
   Usifanye **hivyo** kwa kuanzisha `gpt-4o`, `gpt-4.1`, au modeli nyingine yoyote iliyostaafishwa, na usitumie *GitHub Models*
   (ilistaafishwa tarehe 30 Julai 2026) — modeli zote hutolewa kupitia Microsoft Foundry. Modeli hustaafishwa kulingana na
   [ratiba iliyochapishwa ya Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   hadi tarehe 10 Desemba 2026, `gpt-5-codex` itastaafishwa tarehe 17 Machi 2027 na `gpt-5.1` tarehe 13 Julai 2027. Ukaguzi wa kila wiki wa
   `check_model_lifecycle.py` huonya siku 180 kabla na hushindwa siku 60 kabla. Hilo linapotokea, sambaza
   badala yake, badilisha chaguomsingi, `.env.example` faili `azure.yaml` na nyaraka kwa pamoja, kisha rudia
   ukaguzi wa moja kwa moja wa masomo kabla ya kuunganisha mabadiliko.
4. **Tumia kiolesura cha sasa cha SDK.** Mifano hutumia vifurushi vya vipengele vya Agent Framework vilivyobainishwa kwenye `requirements.txt`
   pamoja na `FoundryChatClient` na **Responses API**. Usirudishe
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` miundo ya zamani.
5. **Tumia istilahi za sasa**: *Microsoft Foundry* (si “Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *wakala mwenyeji kwenye klasta yako binafsi ya AKS (AKS yako mwenyewe, toleo la onyesho)*.

## Usanidi

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Mahitaji: **Python 3.12+**, na **Azure CLI**, pamoja na ufikiaji wa **mradi wa** Microsoft Foundry
wenye modeli ya mfululizo wa GPT-5 iliyosambazwa. README ya kila somo inaorodhesha mahitaji yake na vigezo vya mazingira
inavyohitaji (tazama `.env.example` ya kiwango cha somo, inapopatikana).

## Kuendesha mifano

Mifano mingi ya somo la 2 huzindua **DevUI** ya ndani kwenye lango maalumu (kwa mfano 8090–8096); seva ya A2A
ya somo la 7 husikiliza kwenye lango la 9000. Angalia docstring ya kila mfano/na README ili upate amri halisi
pamoja na lango. Kwa kuwa mifano hupiga endpoints za Foundry za moja kwa moja, inahitaji `.env` halali na `az login`.

## Kuthibitisha mabadiliko

Tumia [amri za uthibitishaji zilizo kwenye README](./README.md#validate-the-samples).
Endesha kila seti ya majaribio ya mkataba wa Python kwenye mazingira yake `requirements.txt`.

- **Kizuizi tuli (lazima kipite kabla ya kuwasilisha commit):** kusanya kila mfano wa Python kwa bytecode.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Kwenye Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Viungo vya Markdown:** CI hukagua Markdown yote ya chanzo kwa kutumia lychee. Kagua viungo vya ndani bila mtandao
  na viungo vya umma kwa kutumia `.github/lychee.toml`.
- **Majaribio ya mkataba bila mtandao:** `tests/test_repository_contracts.py` hushindwa kujenga mradi ikiwa azd
  `azure.yaml` inaelekeza kwenye mradi, sehemu ya kuingilia au Dockerfile ambayo haipo, inasoma kigezo ambacho README yoyote au
  `.env.example` haijaandika, au ikiwa seti ya majaribio haipo kwenye jedwali la CI. Pia hukagua vyanzo kutafuta
  modeli zilizostaafishwa, wateja wa zamani, endpoints za GitHub Models na vitambulishi au siri halisi. Ujumbe wake
  hutaja faili na kanuni, kamwe thamani iliyolingana.
- **Ufafanuzi wa azd na amri zilizoandikwa:** Kazi ya `manifests` CI husakinisha viendelezi vya azd vilivyoorodheshwa
  kwenye `.github/azd-extensions.txt`, huendesha `azd ai agent doctor --local-only` kwenye kila `azure.yaml` inayopatikana
  na huendesha `python .github/scripts/check_azd_docs.py`, ambayo hukagua mifano ya Markdown na
  GitHub Actions `run:` ili kuzuia `azd` amri, amri ndogo na bendera ambazo hazipo kwenye
  CLI iliyosakinishwa. Maombi ya kuvuta hutumia matoleo yaliyobainishwa ya azd na
  viendelezi; ratiba ya kila wiki pia huendesha toleo jipya zaidi (`azd ext install
  microsoft.foundry`), kwa hivyo mabadiliko ya chanzo huonekana hapo kabla hayajawafikia wanafunzi. Weka
  `docs-check: skip` kwenye mstari kabla ya kizuizi cha msimbo ili kuondoa kwenye ukaguzi mfano wa makusudi wa amri iliyostaafishwa.
  Ukiwa kwenye mashine yako, sakinisha viendelezi vilevile, kisha endesha hati kutoka kwenye mzizi wa hazina.
- **Mzunguko wa maisha ya modeli:** kulingana na ratiba ya kila wiki na uendeshaji wa mikono (si kwenye maombi ya kuvuta, kwa sababu husoma
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` hupata kila jina la modeli linalotumika kwenye
  vyanzo na kulilinganisha na ratiba ya Learn ya kustaafisha modeli. Huonya siku 180 kabla ya kustaafishwa na hushindwa
  siku 60 kabla, au modeli inapokuwa imestaafishwa. Modeli ambazo kozi inakataza hupuuzwa.
- **Jaribio la haraka:** `.github/workflows/smoke-test-hosted-agent.yml` linaweza kuita huduma iliyopo ya mwenyeji,
  kidokezo chaguomsingi au usambazaji wa harness inayodhibitiwa (`workflow_dispatch` kwenye `main`, OIDC).
  Ukaguzi wa PR hauhitaji vitambulisho vya Azure wala usambazaji. Somo la upangishaji wa AKS
  (Somo la 8) hukaguliwa bila mtandao pekee: majaribio ya kitengo na `azd ai agent doctor --local-only`.

CI hugundua kiotomatiki `.py` faili na `azure.yaml` ufafanuzi, kwa hivyo mifano mipya hukaguliwa bila kuhariri
mtiririko wa kazi. Seti mpya ya majaribio (kwenye `tests/` folda iliyo karibu na `requirements.txt`) inahitajika iwe na ingizo moja kwenye
`python-samples` jedwali; jaribio la mkataba hushindwa hadi iongezwe. Usiwasilishe commit yenye msimbo unaoshindwa
`py_compile`.

## Kanuni za kuwasilisha commit

- Andika commit zinazolenga jambo moja, zenye ujumbe wazi na wa kuelekeza hatua.
- Jumuisha mstari wa sifa ya mwandishi mwenza kwenye commit zilizosaidiwa na wakala:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Usiwasilishe akiba zilizozalishwa, mazingira pepe au `.env` faili (zote zinazopuuzwa na git).

## Mahali pa kufanya mabadiliko mahususi

| Mabadiliko | Mahali |
|--------|----------|
| Maelezo ya kozi / maandishi ya somo | `lesson-*/README.md` (chanzo pekee — kamwe usibadilishe `translations/`) |
| Msimbo unaoweza kuendeshwa | `lesson-*/**.py`, `setup_vector_store.py` |
| Vitegemezi | `requirements.txt` faili (weka matoleo yakiwa yamebainishwa). Dependabot hufungua masasisho ya kila wiki yaliyowekwa pamoja; yaunganishe tu mtiririko wa kazi wa uthibitishaji wa kozi unapopita |
| Nyaraka za vigezo vya mazingira | `.env.example`, za kiwango cha somo `.env.example` |
| CI / kizuizi tuli | `.github/workflows/` |
| Ujuzi wa kozi kwa wasaidizi wa AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->