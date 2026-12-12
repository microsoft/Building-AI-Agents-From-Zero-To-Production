# Tekeleza kazi ileile ya kuanza kutumia kwa kutumia runtimes mbili za vidokezo za Foundry

Wakala wa [kidokezo uliohifadhiwa](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) una jina na toleo katika mradi wako wa Foundry. Foundry hutekeleza maagizo yake. Hii ni tofauti na sampuli ya DevUI ya Somo la 2, ambapo Python huratibu miito ya modeli, na tofauti na [wakala mwenyeji wa Somo la 4](../../lesson-4-agentdeployment/README.md), ambapo Foundry hutekeleza **msimbo wako**.

| Jaribu hili | Mambo ya kuangalia |
| --- | --- |
| [Runtime ya vidokezo chaguomsingi](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Wakala wenye toleo hujibu swali la orodha hakiki. Hakuna kontena, uratibu maalum au zana za harness. |
| [Harness ya Microsoft Copilot (hakikisho)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Bado ni wakala wa vidokezo. Anaweza kuandika orodha hakiki kwenye nafasi yake ya kazi inayosimamiwa na kuisoma kwenye zamu inayofuata. Hakuna picha ya Docker wala harness ya ndani ya kuendesha. |

## 1. Unda wakala wa vidokezo chaguomsingi

Sakinisha [mahitaji ya msingi](../../../../requirements.txt), ingia `az login`, na unakili [`.env.example`](../../../../.env.example) kwenye `.env` katika saraka ya msingi ya hazina. Weka `FOUNDRY_PROJECT_ENDPOINT` na `FOUNDRY_MODEL` ziwe za **mradi wako** endpoint na **jina la deployment**. Utambulisho wako unahitaji ruhusa ya **Foundry User** kwa mradi huo.

Kutoka kwenye saraka ya msingi ya hazina:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Tafuta `Created onboarding-…, version …` ikifuatiwa na orodha hakiki isiyo tupu. Hati huunda wakala mwenye jina la kipekee, huanzisha mazungumzo, huita Responses endpoint ya wakala, na hufuta mazungumzo na wakala wa sampuli inapoisha. SDK ya `allow_preview=True` huwezesha **mteja anayehusishwa na wakala**; lakini haiwezeshi harness ya Copilot. Mteja hutozwa matumizi ya modeli. Ukikatiza mchakato kabla ya usafishaji, futa tu wakala wa sampuli aliyechapishwa katika Foundry.

## 2. Jaribu harness ya Copilot inayosimamiwa (hakikisho la umma)

Tumia **jina jipya la wakala**: huwezi kuongeza wala kuondoa harness kwa kubadilisha toleo lililopo la wakala wakati wa hakikisho hili. Kagua [maeneo na modeli zinazotumika](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) kwanza. Deployment lazima iauni hoja na utumiaji wa zana; deployment za bring-your-own-model hazitumiki. Hakikisho hili halina SLA ya uzalishaji.

Tumia **mradi uliopo wa kujifunzia** na deployment ya modeli. Sakinisha [azd na viendelezi vya Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), ingia `azd auth login`, na ufungue `managed-harness` kwenye terminal. Washa hakikisho kwa ganda hilo:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Katika Bash, tumia `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Weka mazingira ya azd waziwazi: ni tofauti na mazingira ya Python ya hazina `.env`. Badilisha nafasi za vishikiliaji zilizo hapa chini kwa thamani zako zilizopo. Ikiwa `onboarding-checklist` tayari inatumika, badilisha `name` ya huduma katika `azure.yaml` kuwa jina jipya kabla ya deployment.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Kagua toleo lililochapishwa: ufafanuzi wake unapaswa kuwa na `kind: prompt`, `harness.type: microsoft_copilot_preview`, na ruhusa ya kusoma faili pekee/imewezeshwa katika seti ya zana za harness. Mfano huu hauhitaji shell, ufikiaji wa wavuti, subagents wala muunganisho wa zana.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Tafuta shughuli za faili katika ufuatiliaji wa majibu, si madai tu kwamba faili iliandikwa. Katika matokeo ya SDK, ni `function_call` vipengee kama `create` na `view`, kila kimoja kikifuatiwa na `function_call_output`. Zamu ya pili lazima itumie **mazungumzo yale yale**. Mazungumzo mapya hupata nafasi tofauti ya kazi na hayawezi kuona faili; hii si hifadhi ya kudumu ya hati. Katika msimbo wa SDK, tumia **ya wakala** Responses endpoint na mazungumzo maalum katika kila ombi. Responses endpoint ya kiwango cha mradi haiwezi kutumika badala yake katika hali hii.

Kusoma orodha hakiki kama maandishi ni tofauti na kurudisha faili inayoweza kupakuliwa. Ili kurudisha faili zilizotengenezwa au kutumia Toolbox, **utambulisho wa wakala** pia unahitaji ruhusa ya Foundry User kwenye mradi; kumpa msanidi ruhusa hiyo pekee hakutoshi. Maabara hii haihitaji uwezo wowote kati ya huo.

Ukimaliza, endesha `azd ai agent delete` katika saraka ya mfano huu. Kagua jina lengwa kwenye kidokezo cha uthibitishaji; **usifute** mradi au kikundi cha rasilimali kinachotumiwa pamoja. Katika hati, `--no-prompt` pia inahitaji `--force` kama idhini iliyo wazi. Tazama [Tumia harness ya Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) kwa vikomo vya sasa vya zana, faili, utambulisho na hakikisho.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->