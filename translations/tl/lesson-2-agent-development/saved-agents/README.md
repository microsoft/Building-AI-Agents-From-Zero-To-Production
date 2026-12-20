# Patakbuhin ang parehong onboarding task gamit ang dalawang Foundry prompt runtime

Ang [naka-save na prompt agent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) ay may pangalan at bersyon sa iyong Foundry project. Pinapatakbo ng Foundry ang mga tagubilin nito. Naiiba ito sa sample ng Lesson 2 DevUI, kung saan inoorkestra ng Python ang mga model call, at sa [naka-host na agent ng Lesson 4](../../lesson-4-agentdeployment/README.md), kung saan pinapatakbo ng Foundry ang **iyong code**.

| Subukan ito | Ano ang dapat tingnan |
| --- | --- |
| [Default na prompt runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Sumasagot ang isang agent na may bersyon sa isang tanong tungkol sa checklist. Walang container, custom na orchestration, o mga tool ng harness. |
| [Microsoft Copilot harness (preview)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Prompt agent pa rin ito. Maaari nitong isulat ang checklist sa pinamamahalaang workspace nito at basahin iyon sa susunod na turn. Hindi kailangan ng Docker image o lokal na harness para patakbuhin ito. |

## 1. Gumawa ng default na prompt agent

I-install ang [mga kinakailangan sa root](../../../../requirements.txt), mag-sign in gamit ang `az login`, at kopyahin ang [`.env.example`](../../../../.env.example) papunta sa `.env` sa root ng repository. Itakda ang `FOUNDRY_PROJECT_ENDPOINT` at `FOUNDRY_MODEL` sa iyong **project** endpoint at **pangalan ng deployment**. Kailangan ng iyong identity ang access na **Foundry User** sa project na iyon.

Mula sa root ng repository:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Hanapin ang `Created onboarding-…, version …` na susundan ng hindi bakanteng checklist. Gumagawa ang script ng agent na may natatanging pangalan, nagsisimula ng pag-uusap, tumatawag sa Responses endpoint ng agent, at nagtatanggal ng pag-uusap at sample agent sa pagtatapos. Ang `allow_preview=True` ng SDK ay nagbibigay-daan sa **client na nakasaklaw sa agent**; hindi nito pinapagana ang Copilot harness. Nagkakaroon ng paggamit ng modelo sa tawag na ito. Kung ihihinto mo ang proseso bago maglinis, ang naka-print na sample agent lang ang tanggalin sa Foundry.

## 2. Subukan ang pinamamahalaang Copilot harness (pampublikong preview)

Gumamit ng **bagong pangalan ng agent**: hindi mo maaaring idagdag o alisin ang harness sa pamamagitan ng pagbabago sa umiiral na bersyon ng agent habang nasa preview na ito. Tingnan muna ang [mga sinusuportahang rehiyon at modelo](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) dapat suportado ng deployment ang reasoning at pagtawag sa tool; hindi suportado ang mga deployment ng sarili mong modelo. Walang production SLA ang preview na ito.

Gumamit ng **umiiral na learning project** at deployment ng modelo. I-install ang [azd at ang mga extension ng Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), mag-sign in gamit ang `azd auth login`, at buksan ang `managed-harness` sa isang terminal. Paganahin ang preview para sa shell na iyon:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Sa Bash, gamitin ang `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Tahasang itakda ang azd environment: hiwalay ito sa Python ng repository `.env`. Palitan ang mga placeholder sa ibaba ng mga umiiral mong value. Kung ginagamit na ang `onboarding-checklist` , palitan ang `name` ng serbisyo sa `azure.yaml` ng bagong pangalan bago mag-deploy.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Tingnan ang naka-publish na bersyon: dapat taglay ng depinisyon nito ang `kind: prompt`, `harness.type: microsoft_copilot_preview`, at ang pagbasa at/pagsulat lang ng file ang pinagana sa toolset ng harness. Hindi kailangan ng halimbawa ang shell, access sa web, mga subagent, o koneksyon sa tool.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Hanapin ang mga operasyon sa file sa trace ng tugon, hindi lang ang pahayag na naisulat ang isang file. Sa output ng SDK, ang mga ito ay `function_call` mga item gaya ng `create` at `view`, na bawat isa ay sinusundan ng `function_call_output`. Dapat gamitin ng ikalawang turn ang **parehong pag-uusap**. May hiwalay na workspace ang bagong pag-uusap at hindi nito makikita ang file; hindi ito pangmatagalang imbakan ng dokumento. Sa SDK code, gamitin ang **ng agent na** Responses endpoint at tahasang conversation sa bawat request. Hindi maaaring ipagpalit dito ang Responses endpoint sa antas ng project.

Iba ang pagbasa muli sa checklist bilang text sa pagbabalik ng nada-download na file. Para magbalik ng mga nabuong file o gumamit ng Toolbox, kailangan din ng **identity ng agent** ang Foundry User sa project; hindi sapat na bigyan lang nito ang developer. Hindi kailangan ng lab na ito ang alinman sa mga kakayahang iyon.

Kapag tapos na, patakbuhin ang `azd ai agent delete` sa direktoryo ng halimbawang ito. Suriin ang pangalan ng target sa prompt ng kumpirmasyon; **huwag** tanggalin ang pinaghahatiang project o resource group. Sa isang script, kailangan din ng `--no-prompt` ang `--force` bilang tahasang pahintulot. Tingnan ang [Gamitin ang Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) para sa kasalukuyang mga limitasyon sa tool, file, identity, at preview.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->