# Patakbuhin ang parehong gawain sa onboarding gamit ang dalawang Foundry prompt runtime

Ang [naka-save na prompt agent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) ay may pangalan at bersyon sa iyong Foundry project. Isinasagawa ng Foundry ang mga tagubilin nito. Naiiba ito sa sample ng Lesson 2 DevUI, kung saan Python ang nag-o-orchestrate ng mga model call, at sa [naka-host na agent ng Lesson 4](../../lesson-4-agentdeployment/README.md), kung saan pinapatakbo ng Foundry ang **iyong code**.

| Subukan ito | Ano ang dapat tingnan |
| --- | --- |
| [Default na prompt runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Sinasagot ng isang may-bersyong agent ang tanong sa checklist. Walang container, custom na orchestration, o mga tool ng harness. |
| [Microsoft Copilot harness (preview)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Prompt agent pa rin ito. Maaari nitong isulat ang checklist sa pinamamahalaang workspace nito at basahin ito sa susunod na turn. Walang Docker image o lokal na harness na kailangang patakbuhin. |

## 1. Gumawa ng default na prompt agent

I-install ang [mga root requirement](../../../../requirements.txt), mag-sign in gamit ang `az login`, at kopyahin ang [`.env.example`](../../../../.env.example) papunta sa `.env` sa root ng repository. Itakda ang `FOUNDRY_PROJECT_ENDPOINT` at `FOUNDRY_MODEL` sa iyong **project** endpoint at **pangalan ng deployment**. Kailangan ng iyong identity ng **Foundry User** access sa project na iyon.

Mula sa root ng repository:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Hanapin ang `Created onboarding-…, version …` na sinusundan ng hindi bakanteng checklist. Gumagawa ang script ng natatanging pangalan para sa agent, nagsisimula ng pag-uusap, tumatawag sa Responses endpoint ng agent, at nagtatanggal ng pag-uusap at sample agent sa paglabas. Ang `allow_preview=True` ng SDK ang nagbibigay-daan sa **client na nakatali sa agent**; hindi nito pinapagana ang Copilot harness. Nagkakaroon ng singil sa paggamit ng modelo para sa tawag na ito. Kung ihihinto mo ang proseso bago ang paglilinis, ang naka-print na sample agent lang ang tanggalin sa Foundry.

## 2. Subukan ang pinamamahalaang Copilot harness (pampublikong preview)

Gumamit ng **bagong pangalan ng agent**: hindi ka maaaring magdagdag o mag-alis ng harness sa pamamagitan ng pagbabago ng kasalukuyang bersyon ng agent habang nasa preview na ito. Tingnan muna ang [mga sinusuportahang rehiyon at modelo](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) dapat suportahan ng deployment ang reasoning at pagtawag ng tool; hindi sinusuportahan ang mga deployment na gumagamit ng sarili mong modelo. Walang production SLA ang preview na ito.

Gumamit ng **kasalukuyang learning project** at deployment ng modelo. I-install ang [azd at mga extension ng Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), mag-sign in gamit ang `azd auth login`, at buksan ang `managed-harness` sa terminal. Paganahin ang preview para sa shell na iyon:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Sa Bash, gamitin ang `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Tahasang itakda ang kapaligiran ng azd: hiwalay ito sa Python ng repository `.env`. Palitan ang mga placeholder sa ibaba ng iyong kasalukuyang mga value. Kung ginagamit na ang `onboarding-checklist` , palitan ang `name` ng serbisyo sa `azure.yaml` ng bagong pangalan bago mag-deploy.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Tingnan ang naka-publish na bersyon: dapat ay mayroon ang depinisyon nito ng `kind: prompt`, `harness.type: microsoft_copilot_preview`, at naka-enable lang ang pagbasa at/pagsulat ng file sa toolset ng harness. Hindi kailangan sa halimbawang ito ang shell, web access, mga subagent, o koneksyon ng tool.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Hanapin ang mga operasyon ng file sa trace ng tugon, hindi lang ang pahayag na naisulat ang isang file. Sa output ng SDK, ang mga ito ay `function_call` mga item gaya ng `create` at `view`, na bawat isa ay sinusundan ng `function_call_output`. Dapat gamitin ng ikalawang turn ang **parehong pag-uusap**. May hiwalay na workspace ang bagong pag-uusap at hindi nito makikita ang file; hindi ito pangmatagalang imbakan ng dokumento. Sa SDK code, gamitin ang **Responses endpoint ng** agent at tahasang tukuyin ang pag-uusap sa bawat kahilingan. Hindi maaaring ipagpalit dito ang Responses endpoint sa antas ng project.

Iba ang pagbabasa muli ng checklist bilang teksto sa pagbabalik ng nada-download na file. Para magbalik ng mga nabuong file o gumamit ng Toolbox, kailangan ding magkaroon ng **identity ng agent** ng Foundry User sa project; hindi sapat na sa developer lang ito ibigay. Hindi kailangan ng lab na ito ang alinman sa mga kakayahang iyon.

Kapag tapos ka na, patakbuhin ang `azd ai agent delete` sa direktoryo ng halimbawang ito. Suriin ang pangalan ng target sa prompt ng kumpirmasyon; **huwag** burahin ang shared project o resource group. Sa isang script, `--no-prompt` nangangailangan din ng `--force` bilang tahasang pahintulot. Tingnan ang [Gamitin ang Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) para sa kasalukuyang mga limitasyon sa tool, file, identity, at preview.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->