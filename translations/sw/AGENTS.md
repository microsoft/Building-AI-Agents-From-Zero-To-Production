# AGENTS.md

Mwongozo kwa mawakala wa usimbaji wa AI (na wachangiaji binadamu) wanaofanya kazi katika hazina hii. Ikiwa wewe ni
wakala wa kiotomatiki unayefanya mabadiliko hapa, soma faili hii kwanza na ufuate maelekezo yake.

## Hazina hii ni ya nini

**Kujenga Mawakala wa AI kuanzia Sifuri hadi Uzalishaji** ni kozi ya mafunzo ya Microsoft. Inawafundisha wasanidi programu
kubuni, kujenga, kutathmini, kusambaza na kuendesha mawakala wa AI kwenye **Microsoft Foundry** kwa kutumia
**Microsoft Agent Framework (MAF)**. Maudhui yamepangwa kama mfululizo wa masomo, kila moja likiwa na
`README.md` na sampuli za Python zinazoweza kuendeshwa.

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

Nyaraka za mzizi: `README.md` (anza hapa), `MIGRATION-GUIDE.md` (maelezo ya kina kuhusu uhamishaji wa SDK), `CHANGELOG.md`.

## Kanuni muhimu

1. **Usiwahi kuweka siri kwenye commit.** Ni `*.env.example` faili pekee zinazofuatiliwa; faili halisi za `.env` hazifuatiliwi na git. Usibandike moja kwa moja ncha za huduma, funguo, tokeni au mifuatano ya muunganisho kwenye sampuli au nyaraka.
   Hupaswi kubandika moja kwa moja ncha za huduma, funguo, tokeni au mifuatano ya muunganisho kwenye sampuli au nyaraka.
2. **Usiguse `translations/` au `translated_images/`.** Hizi huzalishwa kiotomatiki na
   GitHub Action ya tafsiri. Usizihariri wewe mwenyewe kamwe; fanya mabadiliko ya chanzo kwenye faili za masomo za kiwango cha juu
   pekee.
3. **Usitumie modeli zilizopitwa na wakati.** Tumia **`gpt-5.1`** kwa mazungumzo/kwa tathmini na **`gpt-5-codex`** kwa uandishi wa msimbo.
   Usi **tambulisha** aina ya `gpt-4o`, `gpt-4.1`, au modeli nyingine yoyote iliyositishwa, na usitumie *GitHub Models*
   (ilisimamishwa tarehe 30 Julai 2026) — modeli zote zinatolewa kupitia Microsoft Foundry. Modeli husitishwa kulingana na
   [ratiba iliyochapishwa na Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   kuanzia tarehe 10 Desemba 2026, `gpt-5-codex` itasitishwa tarehe 17 Machi 2027 na `gpt-5.1` tarehe 13 Julai 2027. Uendeshaji wa kila wiki wa
   `check_model_lifecycle.py` hutoa onyo siku 180 mapema na hushindwa siku 60 kabla. Hilo linapotokea, sambaza
   mbadala, badilisha chaguomsingi, `.env.example` faili, `azure.yaml` na nyaraka kwa pamoja, kisha rudia
   ukaguzi wa moja kwa moja wa masomo kabla ya kuunganisha mabadiliko.
4. **Tumia kiolesura cha sasa cha SDK.** Sampuli hulenga vifurushi vya vipengele vya Agent Framework vilivyowekwa katika `requirements.txt`
   pamoja na `FoundryChatClient` na **Responses API**. Usirudishe tena
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mifumo ya zamani.
5. **Tumia istilahi za sasa**: *Microsoft Foundry* (si “Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *wakala mwenyejiwa kwenye klasta yako mwenyewe ya AKS (BYO AKS, toleo la onyesho)*.

## Usanidi

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Mahitaji: **Python 3.12+**, ya **Azure CLI**, na ufikiaji wa **Microsoft Foundry** mradi
wenye modeli ya mfululizo wa GPT-5 iliyosambazwa. README ya kila somo huorodhesha mahitaji yake ya awali na vigeu vya mazingira
inavyohitaji (tazama kiwango cha somo `.env.example` panapopatikana).

## Kuendesha sampuli

Sampuli nyingi za somo la 2 huanzisha **DevUI** ya ndani kwenye mlango maalumu (kwa mfano 8090–8096); seva ya A2A ya
somo la 7 husikiliza kwenye mlango wa 9000. Angalia docstring ya kila sampuli/README ili kupata amri na mlango halisi
Kwa kuwa sampuli hupiga ncha za huduma za Foundry za moja kwa moja, zinahitaji `.env` halali na `az login`.

## Kuthibitisha mabadiliko

Tumia [amri za uthibitishaji zilizo katika README](./README.md#validate-the-samples).
Endesha kila kundi la majaribio ya mkataba wa Python katika mazingira yake `requirements.txt`.

- **Kizuizi tuli (lazima kipite kabla ya kufanya commit):** kusanya byte-code ya kila sampuli.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Kwenye Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Viungo vya Markdown:** CI hukagua Markdown yote ya chanzo kwa kutumia lychee. Kagua viungo vya ndani bila mtandao
  na viungo vya umma kwa kutumia `.github/lychee.toml`.
- **Majaribio ya mkataba yasiyotumia mtandao:** `tests/test_repository_contracts.py` hushindwa kujenga mradi ikiwa azd
  `azure.yaml` inaelekeza kwenye mradi, sehemu ya kuingilia au Dockerfile isiyopo, inasoma kigeu ambacho hakuna README au
  `.env.example` inachokieleza, au ikiwa kundi la majaribio halipo kwenye matriki ya CI. Pia huchanganua vyanzo kutafuta
  modeli zilizosimamishwa, wateja wa zamani, ncha za GitHub Models na vitambulishi au siri za moja kwa moja. Ujumbe wake
  hutaja faili na kanuni, kamwe si thamani iliyolingana.
- **Ufafanuzi wa azd na amri zilizoandikwa kwenye nyaraka:** Kazi ya `manifests` CI husakinisha viendelezi vya azd vilivyoorodheshwa
  katika `.github/azd-extensions.txt`, huendesha `azd ai agent doctor --local-only` kwenye kila `azure.yaml` inayopatikana, na huendesha
  , inayokagua mifano ya Markdown na `python .github/scripts/check_azd_docs.py`vizuizi vya GitHub Actions kwa
  amri, amri ndogo na bendera ambazo hazipo kwenye `run:` CLI iliyosakinishwa. Maombi ya kuvuta hutumia matoleo yaliyofungwa ya azd na `azd` amri, amri ndogo na bendera ambazo hazipo kwenye CLI iliyosakinishwa
  matoleo ya viendelezi; ratiba ya kila wiki pia huendesha toleo jipya zaidi
  , ili mabadiliko ya upande wa juu yaonekane hapo kabla hayajawafikia wanafunzi. Weka (`azd ext install
  microsoft.foundry`)kwenye mstari kabla ya kizuizi cha msimbo ili kutenga mfano wa makusudi wa amri iliyositishwa.
  `docs-check: skip` Ukiwa ndani ya kompyuta yako, sakinisha viendelezi vilevile kisha endesha hati kutoka kwenye mzizi wa hazina.
  Ukiwa ndani ya kompyuta yako, sakinisha viendelezi vilevile kisha endesha hati kutoka kwenye mzizi wa hazina.
- **Mzunguko wa maisha wa modeli:** kwenye ratiba ya kila wiki na uendeshaji wa mikono (si kwenye maombi ya kuvuta, kwa sababu husoma
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` hupata kila jina la modeli linalotumika katika
  vyanzo na kulinganisha na ratiba ya usitishaji ya Learn. Hutoa onyo siku 180 kabla ya kusitishwa na hushindwa
  siku 60 kabla, au modeli inapokuwa tayari imesitishwa. Modeli ambazo kozi inakataza hazijumuishwi.
- **Jaribio la haraka:** `.github/workflows/smoke-test-hosted-agent.yml` linaweza kutumia uwekaji uliopo wa mwenyejiwa,
  kidokezo chaguomsingi au uwekaji wa harness inayosimamiwa (`workflow_dispatch` kwenye `main`, OIDC).
  Ukaguzi wa PR hauhitaji vitambulisho vya Azure wala uwekaji. Somo la upangishaji wa AKS
  (Somo la 8) hukaguliwa tu bila mtandao: majaribio ya kitengo na `azd ai agent doctor --local-only`.

CI hutambua kiotomatiki `.py` faili na `azure.yaml` ufafanuzi, kwa hiyo sampuli mpya hujumuishwa bila kuhariri
mtiririko wa kazi. Kundi jipya la majaribio (kwenye `tests/` folda iliyo kando ya `requirements.txt`) linahitaji ingizo moja katika
`python-samples` matriki; jaribio la mkataba hushindwa hadi liongezwe. Usifanye commit ya msimbo unaoshindwa
`py_compile`.

## Mikataba ya commit

- Andika commit zenye wigo mahususi na ujumbe ulio wazi unaoeleza kitendo.
- Jumuisha mstari wa mwandishi mwenza kwenye commit zilizosaidiwa na wakala:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Usifanye commit ya akiba zilizozalishwa, mazingira pepe au `.env` faili (zote ambazo git hupuuza).

## Mahali pa kufanya mabadiliko mahususi

| Mabadiliko | Mahali |
|--------|----------|
| Maelezo ya kozi / maandishi ya somo | `lesson-*/README.md` (chanzo pekee — usiwahi `translations/`) |
| Msimbo unaoweza kuendeshwa | `lesson-*/**.py`, `setup_vector_store.py` |
| Vitegemezi | `requirements.txt` faili (weka matoleo yakiwa yamefungwa). Dependabot hufungua masasisho ya kila wiki yaliyowekwa katika makundi; yaunganishe tu pale mtiririko wa uthibitishaji wa kozi unapofaulu |
| Nyaraka za vigeu vya mazingira | `.env.example`, kiwango cha somo `.env.example` |
| CI / kizuizi tuli | `.github/workflows/` |
| Ujuzi wa kozi kwa wasaidizi wa AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->