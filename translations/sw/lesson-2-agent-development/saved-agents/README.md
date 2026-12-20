# Tekeleza kazi ileile ya kuanza kutumia kwa kutumia runtime mbili za prompt za Foundry

Wakala wa [prompt aliyehifadhiwa](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) una jina na toleo katika mradi wako wa Foundry. Foundry hutekeleza maagizo yake. Hii ni tofauti na sampuli ya DevUI ya Somo la 2, ambapo Python huratibu miito ya modeli, na tofauti pia na [wakala mwenyeji wa Somo la 4](../../lesson-4-agentdeployment/README.md), ambapo Foundry huendesha **msimbo wako**.

| Jaribu hili | Mambo ya kuangalia |
| --- | --- |
| [Runtime ya kawaida ya prompt](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Wakala mwenye toleo hujibu swali la orodha hakiki. Hakuna kontena, uratibu maalum wala zana za harness. |
| [harness ya Microsoft Copilot (hakikisho)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Bado ni wakala wa prompt. Unaweza kuandika orodha hakiki kwenye nafasi yake ya kazi inayodhibitiwa na kuisoma katika zamu inayofuata. Hakuna picha ya Docker wala harness ya ndani ya kuendesha. |

## 1. Unda wakala wa kawaida wa prompt

Sakinisha [mahitaji ya msingi](../../../../requirements.txt), ingia kwa kutumia `az login`, na unakili [`.env.example`](../../../../.env.example) kwenye `.env` kwenye mzizi wa hazina. Weka `FOUNDRY_PROJECT_ENDPOINT` na `FOUNDRY_MODEL` kuwa **mradi** endpoint na **jina la deployment**. Utambulisho wako unahitaji **Foundry User** ufikiaji wa mradi huo.

Kutoka kwenye mzizi wa hazina:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Tafuta `Created onboarding-…, version …` ikifuatiwa na orodha hakiki isiyo tupu. Hati huunda wakala mwenye jina la kipekee, huanzisha mazungumzo, huita endpoint ya Responses ya wakala, na hufuta mazungumzo na wakala wa sampuli wakati wa kutoka. SDK ya `allow_preview=True` huwezesha **kiteja kinachohusishwa na wakala**; ; haiwezeshi harness ya Copilot. Mwito huu hutumia modeli. Ukikatiza mchakato kabla ya usafishaji kukamilika, futa wakala wa sampuli uliochapishwa pekee katika Foundry.

## 2. Jaribu harness ya Copilot inayodhibitiwa (hakikisho la umma)

Tumia **jina jipya la wakala**: huwezi kuongeza wala kuondoa harness kwa kubadilisha toleo la wakala uliopo wakati wa hakikisho hili. Kagua [maeneo na modeli zinazotumika](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) kwanza. Deployment lazima iunge mkono reasoning na matumizi ya zana; deployment za modeli unazomiliki hazitumiki. Hakikisho hili halina SLA ya uzalishaji.

Tumia **mradi uliopo wa mafunzo** na deployment ya modeli. Sakinisha [azd na viendelezi vya Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), ingia kwa kutumia `azd auth login`, na ufungue `managed-harness` kwenye terminal. Washa hakikisho kwa shell hiyo:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Katika Bash, tumia `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Weka mazingira ya azd waziwazi: ni tofauti na mazingira ya Python ya hazina `.env`. Badilisha nafasi za vishikiliaji hapa chini kwa thamani zako zilizopo. Ikiwa `onboarding-checklist` tayari inatumika, badilisha `name` ya huduma hiyo katika `azure.yaml` kuwa jina jipya kabla ya deployment.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Kagua toleo lililochapishwa: ufafanuzi wake unapaswa kuwa na `kind: prompt`, `harness.type: microsoft_copilot_preview`, na usomaji wa faili pekee/ukiwa umewashwa katika seti ya zana za harness. Mfano huu hauhitaji shell, ufikiaji wa wavuti, mawakala wadogo wala muunganisho wa zana.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Tafuta shughuli za faili kwenye ufuatiliaji wa majibu, wala si madai tu kwamba faili iliandikwa. Katika matokeo ya SDK, shughuli hizo ni `function_call` vipengee kama `create` na `view`, kila kimoja kikifuatiwa na `function_call_output`. Zamu ya pili lazima itumie **mazungumzo yale yale**. Mazungumzo mapya hupata nafasi tofauti ya kazi na hayawezi kuona faili hiyo; hii si hifadhi ya kudumu ya hati. Katika msimbo wa SDK, tumia endpoint ya Responses ya **wakala** na mazungumzo mahususi kwenye kila ombi. Endpoint ya Responses ya kiwango cha mradi haiwezi kutumika badala ya hii.

Kusoma orodha hakiki kama maandishi ni tofauti na kurejesha faili inayoweza kupakuliwa. Ili kurejesha faili zilizozalishwa au kutumia Toolbox, **utambulisho wa wakala** unahitaji pia kuwa na Foundry User kwenye mradi; kumpa msanidi pekee hakutoshi. Maabara hii haihitaji uwezo wowote kati ya hiyo miwili.

Ukimaliza, tekeleza `azd ai agent delete` kwenye saraka ya mfano huu. Kagua jina lengwa kwenye kidokezo cha uthibitisho; hakikisha **usifute** mradi au kikundi cha rasilimali kinachoshirikiwa. Katika hati ya msimbo, `--no-prompt` unahitaji pia `--force` kama idhini ya wazi. Tazama [Tumia harness ya Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) kwa vikomo vya sasa vya zana, faili, utambulisho na hakikisho.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->