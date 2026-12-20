# Aralin 3: Mga Pagsusuri ng Ahente gamit ang Microsoft Foundry

Maligayang pagdating sa ikatlong aralin ng **"Building AI Agents from Zero to Production"** kurso!

Sa [Aralin 2](../lesson-2-agent-development/README.md) bumuo ka ng mga ahente. Sa araling ito,
matututuhan mo kung paano sagutin ang mas mahirap na tanong: **mahusay ba talaga sila?** Madaling magpadala ng ahenteng
tumatakbo; ngunit ang pag-alam kung tama itong nagruruta, nananatiling nakabatay sa iyong datos, at ginagamit nang
wasto ang mga tool nito ang naghihiwalay sa demo at sa sistemang handa sa produksyon.

Sa araling ito tatalakayin natin ang:

- Bakit mahalaga ang pagsusuri sa mga ahente at paano ito naiiba sa tradisyonal na pagsubok
- Ang pagkakaiba ng **observability**, **mga smoke test**, at **mga pagsusuri**
- Ang daloy ng trabaho na may maraming ahente na susukatin natin
- Ang mga built-in na **evaluator ng Microsoft Foundry** (kaugnayan, pagkakabatay sa datos, katumpakan ng pagtawag sa tool, paggamit sa output ng tool)
- Isang sunud-sunod na gabay sa pipeline ng pagsusuri sa [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Paano ito patakbuhin at basahin ang mga resulta

---

## Bakit susuriin ang mga ahente?

Pinatutunayan ng tradisyonal na unit test na `add(2, 2) == 4`. Hindi ganoon gumagana ang mga ahente — maaaring mag-iba ang pagkakasabi sa parehong
prompt sa bawat pagpapatakbo, maaaring mag-iba ang pagkakasunod-sunod ng pagtawag sa mga tool, at
madalas na antas ang batayan ng pagiging “tama” sa halip na boolean. Hindi ka makapagpapatunay gamit ang eksaktong mga string.

Sa halip, sinusuri mo ang mga ahente batay sa **mga dimensiyon ng kalidad** gamit ang mga *evaluator na nakabatay sa modelo* (na
tinatawag ding “LLM-as-a-judge”) kasama ang mga deterministikong pagsusuri sa paggamit ng tool. Ipinapaalam nito sa iyo ang mga bagay gaya ng:

- Talaga bang sinagot ng sagot ang tanong? (**kaugnayan**)
- Sinusuportahan ba ng nakuhang datos ang sagot, o nag-hallucinate ang ahente? (**pagkakabatay sa datos**)
- Tinawag ba ng ahente ang tamang tool gamit ang tamang mga argumento? (**katumpakan ng pagtawag sa tool**)
- Talaga bang ginamit ng ahente ang ibinalik ng tool? (**paggamit sa output ng tool**)

### Tatlong magkakaugnay na antas ng kalidad

Hindi magkakalabang pamamaraan ang mga ito — ginagamit ng ahenteng handa sa produksyon ang tatlo:

| Antas | Tanong na sinasagot | Gastos | Kailan ito tumatakbo | Saklaw sa |
|-------|--------------------|------|--------------|------------|
| **Observability / pagsubaybay** | *Ano ang ginawa ng ahente, sunod-sunod?* | Maaaring magkaroon ng singil ang pag-ingest at pagpapanatili ng telemetry | Tuloy-tuloy sa produksyon, pagkatapos i-configure | Araling ito |
| **Mga smoke test** | *Maaabot ba ang ahente at sinusunod ba nito ang batayang prompt nito?* | Isa o higit pang live na tawag sa modelo | Manu-mano pagkatapos ng deployment sa kursong ito | [Aralin 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Mga pagsusuri** | *Gaano **kahusay** ang mga tugon?* | Mas mabagal, sinisingil batay sa paggamit ng modelo | Kapag hiniling / gabi-gabi / bago ilabas | Araling ito |

Sinasagot ng mga smoke test ang “nasira ba ito?”; sinasagot naman ng mga pagsusuri ang “mahusay ba ito?”. Kailangan mo ang dalawa.

---

## Mga Kinakailangan

1. Nakumpleto na ang [Aralin 2](../lesson-2-agent-development/README.md) (mga ahente + vector store).
2. Isang **proyektong Microsoft Foundry** na may tungkuling **Foundry User** at deployment ng chat para sa tagahatol. Tingnan ang [mga kinakailangan para sa cloud evaluation](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** na naka-authenticate: `az login`.
4. **Python 3.12+** at naka-activate ang virtual environment mula sa Aralin 2. Mula sa ugat ng repository:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Muling gamitin ang mga variable mula sa ugat ng repository: `.env`:

   | Variable | Layunin |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Endpoint ng iyong Foundry project (`https://<account>.services.ai.azure.com/api/projects/<project>`). Binabasa ito ng mga ahente sa pamamagitan ng `FoundryChatClient` **at** ng helper sa pagsusuri. |
   | `FOUNDRY_MODEL` | Deployment ng modelo na ginagamit ng **mga ahente** para tumakbo (hal. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Deployment para sa mga coding request (default nito ay `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Vector store ng direktoryo ng empleyado na ginawa sa Aralin 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Deployment ng modelong ginagamit **ng mga evaluator** (default nito ay `FOUNDRY_MODEL`, pagkatapos ay `gpt-5.1`) |

> Ang mga evaluator mismo ay pinapagana ng isang modelo, kaya `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> tinutukoy kung aling deployment ang gagawa ng paghatol — hindi kailangang kapareho ito ng modelong ginagamit ng iyong
> mga ahente.

---

## Ang daloy ng trabaho na susuriin natin

Para makapagsuri ng isang bagay, kailangan mo muna itong patakbuhin. Muling ginagamit sa araling ito ang **Developer Onboarding**
na daloy ng trabaho na may maraming ahente: isang **tagapag-uri** na tagapag-ugnay ang naglilipat ng gawain sa tatlong espesyalista.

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

Binubuo ang daloy ng trabaho gamit ang **handoff** orchestration ng Microsoft Agent Framework. Ang pangunahing
ideya sa pagsusuri ay **na sine-save sa server ang bawat pagliko ng ahente** at tinutukoy sa pamamagitan ng isang
`response_id`. Ang mga ID na iyon ang ipinapasa natin sa serbisyo ng pagsusuri.

---

## Ang pipeline ng pagsusuri, sunod-sunod

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) nagpapatupad ng anim na hakbang na pipeline. Narito ang ginagawa ng bawat hakbang
at kung bakit.

### Hakbang 1 — Patakbuhin ang daloy ng trabaho at subaybayan ang mga ID ng tugon

Ipinapasa ng sample ang `store=True` sa mga default na opsyon ng bawat ahente at pinapatakbo ang `workflow.run(query, stream=True)`. Para sa bawat ahente, itinatala nito ang bawat natatanging `AgentResponseUpdate.response_id`. Tinutukoy ng response ID ang isang nakaimbak na tugon ng modelo, hindi ang buong pag-uusap. Ang mga nakaimbak na tugon ang hilaw na
materyal para sa pagsusuri — binibigyan mo ng marka ang mga *tunay na* tugong tulad ng mga nasa produksyon, hindi ang mga muling binuong
tugon.

### Hakbang 2 — Ibuod ang nakuhang datos

Nagpapakita ang mabilisang buod kung ilang tugon ang ginawa ng bawat ahente, para makumpirma mong
talagang ginamit sa pagsubok ang mga ahenteng balak mong bigyan ng marka.

### Hakbang 3 — Kunin ang mga huling tugon

Para sa bawat ahente, kinukuha ang huling `response_id` sa pamamagitan ng client ng proyekto na tugma sa OpenAI
client (`project_client.get_openai_client().responses.retrieve(...)`) para makita mo ang
tekstong hahatulan.

### Hakbang 4 — Gumawa ng pagsusuri

Ginagawa ang pagsusuri gamit ang apat na **built-in na evaluator ng Foundry**:

| Evaluator | `evaluator_name` | Ano ang sinusukat nito |
|-----------|------------------|------------------|
| Kaugnayan | `builtin.relevance` | Sinasagot ba ng tugon ang kahilingan ng user? |
| Pagkakabatay sa datos | `builtin.groundedness` | Sinusuportahan ba ng nakuhang/datos ng tool (ang tugon sa halip na nagmula ito sa hallucination)? |
| Katumpakan ng pagtawag sa tool | `builtin.tool_call_accuracy` | Tinawag ba ang mga tamang tool gamit ang mga tamang argumento? |
| Paggamit sa output ng tool | `builtin.tool_output_utilization` | Talaga bang ginamit ng ahente ang mga resulta ng tool sa sagot nito? |

Sinisimulan ang bawat evaluator gamit ang deployment na pinangalanan ng `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Bakit ang apat na ito?** Sinusukat ng kaugnayan at pagkakabatay sa datos ang *kalidad ng sagot*; samantalang sinusukat ng dalawang evaluator ng tool ang
> pag-uugaling *agentic* — ang bahaging lubusang hindi nasasaklaw ng mga tradisyonal na sukatan ng NLP. Para sa sistemang
> gumagamit ng mga tool at maraming ahente, kadalasan sa mga sukatan ng tool nakatago ang mga tunay na regression.

### Hakbang 5 — Patakbuhin ang pagsusuri

Ipinapasa ang mga nakuhang `response_id`tugon sa `evals.runs.create(...)` bilang pinagmumulan ng datos. Muling pinapatakbo ng
serbisyo ang bawat nakaimbak na tugon sa bawat evaluator.

### Hakbang 6 — Subaybayan at basahin ang mga resulta

Kapag nakumpleto na, inililimbag ng sample ang bilang ng mga resulta at isang
**`report_url`** — malalim na link papunta sa Foundry portal kung saan masisiyasat mo ang mga marka sa bawat sukatan,
mga pumasa/at bumagsak na bilang, pati ang mga indibidwal na hinatulang tugon. Nagdudulot ng error ang nabigo o nakanselang pagpapatakbo. Hihinto ang sample sa pag-poll pagkalipas ng 15 minuto; hindi nito **kinakansela** ang cloud run. Gamitin ang naka-print na ID nito para tingnan sa portal.

---

## Patakbuhin ito

```bash
python lesson-3-agent-evals/agent-evals.py
```

Bilang default, sinusuri nito ang unang halimbawang query
(`"I'm new here! Has anyone worked at Microsoft here?"`). May dalawa pang halimbawang query para sa pag-aaral at coding
na kasama sa `run_evaluation_workflow()` — palitan ang `query` variable para subukan ang mga sitwasyon ng pagruruta
na gumagamit ng mas maraming ahente sa iisang pagpapatakbo.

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

Sinasabi sa iyo ng mga pagsusuri *kung gaano kahusay* ang mga naging tugon; sinasabi naman sa iyo ng **observability** kung *ano ang nangyari*
para malikha ang mga ito. Gumagamit ang script ng pagsusuri ng mga nakaimbak na response ID at hindi nito pinapagana ang tracing ni kailangan ng resource ng Application Insights. Para piliin ito, ikonekta ang Application Insights sa proyekto, i-install ang opsyonal na exporter sa iyong virtual environment, at paganahin ito nang isang beses sa `create_agents`, kaagad pagkatapos gawin ang `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Gumamit ng tracing para siyasatin ang mababang marka: halimbawa, tinawag ba talaga ng ahente ng empleyado ang file search? Iwanang naka-off ang pagrekord ng sensitibong nilalaman kapag totoong datos ng empleyado ang ginagamit. Maaaring magkaroon ng singil ang pag-ingest at pagpapanatili ng telemetry.

---

## Mula sa “tumatakbo” tungo sa “mahusay”: paano ito gamitin sa praktika

- **Pamantayan bago ilabas.** Patakbuhin ang mga pagsusuri gamit ang nakapirming hanay ng mga kinatawang query bago
  ilunsad ang bagong prompt o modelo. Ihambing ang mga marka sa nakaraang bersyon — ituring na
  regression ang pagbaba.
- **Senyas ng kalidad gabi-gabi.** Iiskedyul ang pagsusuri para matukoy ang paglihis dahil sa datos o mga pagbabago sa
  dependency.
- **Ipares sa mga smoke test.** Patakbuhin ang [smoke test ng Aralin 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  sa naka-deploy na endpoint. Gumamit ng mga pagsusuri ayon sa iskedyul o bago ilabas para sa mas masusing pagtiyak ng kalidad; sa kursong ito, walang live na pagsusuri ang awtomatikong tumatakbo sa bawat merge.

---

## Paalala tungkol sa pagiging tugma ng SDK

Ginagamit ng sample ang OpenAI client na nakatali sa proyekto at ang [kontrata ng pagsusuri sa nakaimbak na tugon](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Panatilihin ang mga dependency ng kursong naka-pin kapag sinusundan ang gabay. Kung walang marka ang sukatan para sa isang partikular na tool, tingnan kung talagang may tawag sa tool o output nito ang tugong iyon; hindi kumpletong sagot ang tugong puro handoff lamang.

Maaaring maglabas ang OpenAI client library ng babala tungkol sa paghinto ng suporta para sa OpenAI's Evals API. Tinatawag ng sample na ito ang **endpoint ng iyong Foundry project**, hindi `api.openai.com`; gamitin ang gabay ng Microsoft Foundry sa itaas para sa kontrata ng serbisyo ng Azure.

---

## Ano ang susunod

Hindi nagtatapos sa paglulunsad ang pagsusuri. [Aralin 12](../lesson-12-production-monitoring/README.md) nagbibigay ng marka sa live na trapiko sa pamamagitan ng tuloy-tuloy na pagsusuri, [Aralin 9](../lesson-9-agent-optimizer/README.md) gumagamit ng dataset ng pagsusuri para awtomatikong paghusayin ang ahente (preview), at [Aralin 13](../lesson-13-agent-cicd/README.md) ginagawang mga pamantayan sa pull request ang mga pagsusuri at smoke test.

---

## Mga Mapagkukunan

- [Suriin ang mga generative AI model at application (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Mga built-in na evaluator para sa generative AI](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observability sa Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orchestration ng handoff ng ahente](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Pangkalahatang-ideya ng Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mga prompt agent sa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gamitin ang Microsoft Copilot harness kasama ng mga prompt agent (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunsyo ng Microsoft Copilot harness at katatagan ng naka-host na ahente](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mga ahenteng pinapagana ng Microsoft Copilot harness sa Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Ihambing ang mga declarative agent at custom engine agent para sa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasyon ng Microsoft Agent Framework sa Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Pangkalahatang-ideya ng tracing ng ahente at mga konsiderasyon sa gastos](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->