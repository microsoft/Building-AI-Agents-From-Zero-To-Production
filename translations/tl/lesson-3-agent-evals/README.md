# Aralin 3: Mga Pagsusuri sa Agent gamit ang Microsoft Foundry

Maligayang pagdating sa ikatlong aralin ng **"Pagbuo ng mga AI Agent mula sa Simula hanggang Produksyon"** kurso!

Sa [Aralin 2](../lesson-2-agent-development/README.md) bumuo ka ng mga agent. Sa araling ito,
matututuhan mo kung paano sagutin ang mas mahirap na tanong: **mahusay ba talaga ang mga ito?** Madaling maglabas ng agent na
tumatakbo; ang malaman kung tama itong nagruruta, nananatiling nakabatay sa iyong data, at ginagamit nang
wasto ang mga tool nito ang nagtatangi sa demo at sa sistemang handa para sa produksyon.

Tatalakayin natin sa araling ito ang:

- Kung bakit mahalaga ang pagsusuri sa mga agent at kung paano ito naiiba sa tradisyonal na pagsubok
- Ang pagkakaiba ng **observability**, **mga smoke test**, at **mga pagsusuri**
- Ang workflow ng maraming agent na susukatin natin
- Ang mga built-in na **evaluator ng Microsoft Foundry** (kaugnayan, pagiging nakabatay sa datos, katumpakan ng pagtawag sa tool, paggamit sa output ng tool)
- Isang sunod-sunod na gabay sa pipeline ng pagsusuri sa [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Paano ito patakbuhin at basahin ang mga resulta

---

## Bakit susuriin ang mga agent?

Tinitiyak ng tradisyonal na unit test na `add(2, 2) == 4`. Hindi ganoon gumagana ang mga agent — maaaring magkaiba ang pagkakabuo ng pananalita sa bawat pagpapatakbo ng parehong
prompt, maaaring magkaiba ang pagkakasunod-sunod ng pagtawag sa mga tool, at ang
“tama” ay kadalasang nasusukat sa antas sa halip na oo o hindi. Hindi mo masusuri ang eksaktong mga string.

Sa halip, sinusuri mo ang mga agent batay sa **mga dimensiyon ng kalidad** gamit ang mga evaluator na *nakabatay sa modelo* (na
tinatawag ding “LLM-as-a-judge”) kasama ng mga deterministikong pagsusuri sa paggamit ng tool. Ipinapaalam nito sa iyo ang mga bagay gaya ng:

- Talaga bang sinagot ng sagot ang tanong? (**kaugnayan**)
- Sinusuportahan ba ng nakuhang data ang sagot, o nag-hallucinate ang agent? (**pagiging nakabatay sa datos**)
- Tinawag ba ng agent ang tamang tool gamit ang mga tamang argumento? (**katumpakan ng pagtawag sa tool**)
- Talaga bang ginamit ng agent ang ibinalik ng tool? (**paggamit sa output ng tool**)

### Tatlong magkakaugnay na antas ng kalidad

Hindi magkakatalo ang mga paraang ito — ginagamit ng isang agent na handa para sa produksyon ang tatlo:

| Antas | Tanong na sinasagot nito | Gastos | Kailan ito pinapatakbo | Tinalakay sa |
|-------|--------------------|------|--------------|------------|
| **Observability / pagsubaybay** | *Ano ang ginawa ng agent, sunod-sunod?* | Maaaring may singil ang pagkuha at pagpapanatili ng telemetry | Tuloy-tuloy sa produksyon, pagkatapos itong i-configure | Araling ito |
| **Mga smoke test** | *Maa-access ba ang agent at sinusunod ba nito ang batayang prompt??* | Isa o higit pang live na tawag sa modelo | Manu-mano pagkatapos ng deployment sa kursong ito | [Aralin 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Mga pagsusuri** | *Gaano **kahusay** ang mga sagot?* | Mas mabagal, at may singil batay sa paggamit ng modelo | Kapag kinakailangan / gabi-gabi / bago ilabas | Araling ito |

Sinasagot ng mga smoke test ang “may nasira ba?”; sinasagot naman ng mga pagsusuri ang “mahusay ba ito?” Kailangan mo ang dalawa.

---

## Mga kinakailangan

1. Nakumpleto na ang [Aralin 2](../lesson-2-agent-development/README.md) (mga agent + vector store).
2. Isang **proyekto ng Microsoft Foundry** na may tungkuling **Foundry User** at isang chat deployment para sa tagahatol. Suriin ang [mga kinakailangan para sa pagsusuri sa cloud](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** na napatotohanan: `az login`.
4. **Python 3.12+** at naka-activate ang virtual environment ng Aralin 2. Mula sa root ng repository:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Gamitin muli ang nasa root ng repository na `.env`:

   | Variable | Layunin |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Endpoint ng iyong Foundry project (`https://<account>.services.ai.azure.com/api/projects/<project>`). Binabasa ito ng mga agent sa `FoundryChatClient` **at** ng helper para sa pagsusuri. |
   | `FOUNDRY_MODEL` | Deployment ng modelo kung saan tumatakbo ang mga **agent** ng (hal. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Deployment para sa mga coding request (ay may default na `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Vector store ng direktoryo ng empleyado na ginawa sa Aralin 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Deployment ng modelong ginagamit **ng mga evaluator** (ay may default na `FOUNDRY_MODEL`, pagkatapos ay `gpt-5.1`) |

> Pinapagana rin ng isang modelo ang mga evaluator, kaya `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> ang nagtatakda kung aling deployment ang gagawa ng paghatol — hindi kailangang ito rin ang modelong ginagamit ng iyong
> mga agent.

---

## Ang workflow na sinusuri natin

Para masuri ang isang bagay, kailangan mo muna itong patakbuhin. Muling ginagamit sa araling ito ang **Developer Onboarding**
na workflow ng maraming agent: ipinapasa ng isang **tagapag-ayos** na coordinator ang gawain sa tatlong espesyalista.

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

Binuo ang workflow gamit ang **handoff** orchestration ng Microsoft Agent Framework. Ang mahalagang
ideya sa pagsusuri ay **nase-save sa server ang bawat pagkakataong sumasagot ang isang agent** at tinutukoy ito ng isang
`response_id`. Ang mga ID na iyon ang ipinapasa natin sa serbisyo ng pagsusuri.

---

## Ang pipeline ng pagsusuri, sunod-sunod

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) ang nagpapatupad ng pipeline na may anim na hakbang. Narito ang ginagawa ng bawat hakbang
at kung bakit.

### Hakbang 1 — Patakbuhin ang workflow at subaybayan ang mga response ID

Ipinapasa ng halimbawa ang `store=True` sa mga default na opsyon ng bawat agent at pinapatakbo ang `workflow.run(query, stream=True)`. Itinatala nito ang bawat natatanging `AgentResponseUpdate.response_id`para sa bawat agent. Tinutukoy ng response ID ang isang nakaimbak na tugon ng modelo, hindi ang buong pag-uusap. Ang mga na-save na tugon ang hilaw na
materyal para sa pagsusuri — hinuhusgahan mo ang mga *totoong* tugon na kahugis ng mga tugon sa produksyon, hindi ang mga muling binuong
tugon.

### Hakbang 2 — Ibuod ang nakuhang datos

Mabilis na ipinapakita ng buod kung ilang tugon ang ginawa ng bawat agent, para makumpirma mong
talagang ginamit sa workflow ang mga agent na balak mong suriin.

### Hakbang 3 — Kunin ang mga huling tugon

Para sa bawat agent, kinukuha ang huling `response_id` sa pamamagitan ng OpenAI-compatible na
client (`project_client.get_openai_client().responses.retrieve(...)`) ng proyekto para masilip mo ang
tekstong huhusgahan.

### Hakbang 4 — Gumawa ng pagsusuri

Ginagawa ang pagsusuri gamit ang apat na **built-in na evaluator ng Foundry**:

| Evaluator | `evaluator_name` | Sinusukat nito |
|-----------|------------------|------------------|
| Kaugnayan | `builtin.relevance` | Sinasagot ba ng tugon ang kahilingan ng user? |
| Pagiging nakabatay sa datos | `builtin.groundedness` | Sinusuportahan ba ng nakuhang/datos ng tool (ang tugon, o nag-hallucinate ito?)? |
| Katumpakan ng pagtawag sa tool | `builtin.tool_call_accuracy` | Tinawag ba ang mga tamang tool gamit ang mga tamang argumento? |
| Paggamit sa output ng tool | `builtin.tool_output_utilization` | Talaga bang ginamit ng agent ang mga resulta ng tool sa sagot nito? |

Sinisimulan ang bawat evaluator gamit ang deployment na tinukoy ng `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Bakit ang apat na ito?** Sinusukat ng kaugnayan at pagiging nakabatay sa datos ang *kalidad ng sagot*; samantalang sinusukat ng dalawang evaluator ng tool ang
> pag-uugali ng agent *— ang aspetong hindi nasasaklaw ng mga tradisyonal na sukatan ng NLP. Para sa sistemang* gumagamit ng mga tool at maraming agent, kadalasan ay sa mga sukatan ng tool nakatago ang mga tunay na regression.
> sa mga sistemang gumagamit ng tool at maraming agent, kadalasan ay sa mga sukatan ng tool nakatago ang mga tunay na regression.

### Hakbang 5 — Patakbuhin ang pagsusuri

Ang mga nakuhang `response_id`ay ipinapasa sa `evals.runs.create(...)` bilang pinagmumulan ng datos. Inuulit ng
serbisyo ang bawat nakaimbak na tugon sa lahat ng evaluator.

### Hakbang 6 — Subaybayan at basahin ang mga resulta

Kapag kumpleto na, ipinapakita ng halimbawa ang bilang ng mga resulta at isang
**`report_url`** — direktang link papunta sa Foundry portal kung saan masusuri mo ang mga marka sa bawat sukatan,
mga pumasa/at nabigong pagsusuri, pati ang mga indibidwal na tugong hinusgahan. Nagdudulot ng error ang nabigo o nakanselang pagpapatakbo. Humihinto ang halimbawa sa paghihintay makalipas ang 15 minuto; hindi nito **ikinakansela** ang pagpapatakbo sa cloud. Gamitin ang ipinakitang ID para tingnan ito sa portal.

---

## Patakbuhin ito

```bash
python lesson-3-agent-evals/agent-evals.py
```

Bilang default, sinusuri nito ang unang halimbawang query
(`"I'm new here! Has anyone worked at Microsoft here?"`). May dalawa pang halimbawang query para sa pag-aaral at coding
na kasama sa `run_evaluation_workflow()` — palitan ang `query` variable para subukan ang mga sitwasyon ng pagruruta
na gumagamit ng mas maraming agent sa iisang pagpapatakbo.

Inaasahang daloy sa console:

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## Observability at pagsubaybay

Sinasabi sa iyo ng mga pagsusuri *kung gaano kahusay* ang mga naging tugon; sinasabi naman ng **observability** sa iyo *kung ano ang nangyari*
para mabuo ang mga ito. Gumagamit ang script ng pagsusuri ng mga nakaimbak na response ID at hindi nito pinapagana ang pagsubaybay o nangangailangan ng Application Insights resource. Para piliin itong gamitin, ikonekta ang Application Insights sa proyekto, i-install ang opsyonal na exporter sa iyong virtual environment, at paganahin ito nang isang beses sa `create_agents`, kaagad pagkatapos buuin ang `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Gamitin ang pagsubaybay para siyasatin ang mababang marka: halimbawa, tinawag ba talaga ng agent ng empleyado ang paghahanap ng file? Huwag paganahin ang pagtatala ng sensitibong nilalaman kapag gumagamit ng totoong datos ng empleyado. Maaaring may singil ang pagkuha at pagpapanatili ng telemetry.

---

## Mula sa “tumatakbo” tungo sa “mahusay”: paano ito gamitin sa pagsasagawa

- **Pamantayan bago ilabas.** Magpatakbo ng mga pagsusuri gamit ang nakapirming hanay ng mga kinatawang query bago
  ilabas ang bagong prompt o modelo. Ihambing ang mga marka sa naunang bersyon — ituring na
  regression ang pagbaba.
- **Senyales ng kalidad gabi-gabi.** Itakda ang iskedyul ng pagsusuri para matukoy ang paglihis dahil sa mga pagbabago sa datos o
  mga dependency.
- **Ipares sa mga smoke test.** Patakbuhin ang [smoke test ng Aralin 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  laban sa naka-deploy na endpoint. Mag-iskedyul ng mga pagsusuri o patakbuhin ang mga ito bago maglabas para sa mas masusing pagsusuri ng kalidad; walang awtomatikong tumatakbo sa bawat merge na live na pagsusuri sa kursong ito.

---

## Paalala tungkol sa pagiging tugma ng SDK

Gumagamit ang halimbawa ng OpenAI client na saklaw ng proyekto at ng [kontrata sa pagsusuri ng nakaimbak na tugon](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Panatilihin ang mga naka-pin na dependency ng kurso habang sinusundan ang gabay. Kung walang marka ang isang sukatan na partikular sa tool, tingnan kung may aktuwal na pagtawag sa tool o output nito sa tugon; hindi kumpletong sagot ang tugong handoff lang ang laman.

Maaaring maglabas ng babala tungkol sa paghinto sa paggamit ng OpenAI Evals API ang OpenAI client library. Tinatawag ng halimbawang ito ang **endpoint ng iyong Foundry project**, hindi `api.openai.com`; gamitin ang gabay ng Microsoft Foundry sa itaas para sa kontrata ng serbisyo ng Azure.

---

## Ano ang susunod na hakbang

Hindi nagtatapos sa paglulunsad ang pagsusuri. [Sinusukat ng Aralin 12](../lesson-12-production-monitoring/README.md) ang live na trapiko sa pamamagitan ng tuloy-tuloy na pagsusuri; [awtomatikong gumagamit ang Aralin 9](../lesson-9-agent-optimizer/README.md) ng dataset para sa pagsusuri upang pahusayin ang isang agent (sa preview), at [ginagawang mga gate para sa pull request ng Aralin 13](../lesson-13-agent-cicd/README.md) ang mga pagsusuri at smoke test.

---

## Mga mapagkukunan

- [Pagsusuri sa mga generative AI model at application (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Mga built-in na evaluator para sa generative AI](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observability sa Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orchestration ng handoff ng agent](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Pangkalahatang-ideya ng Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mga prompt agent sa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Paggamit ng Microsoft Copilot harness kasama ng mga prompt agent (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunsyo ng Microsoft Copilot harness at katatagan ng naka-host na agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mga agent na pinapagana ng Microsoft Copilot harness sa Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Paghahambing sa mga deklaratibo at custom engine na agent para sa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Pagsasama ng Microsoft Agent Framework sa Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Pangkalahatang-ideya ng pagsubaybay sa agent at mga konsiderasyon sa gastos](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->