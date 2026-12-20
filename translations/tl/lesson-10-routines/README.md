# Aralin 10: Magpatakbo ng mga agent ayon sa iskedyul o kapag may kaganapan gamit ang mga routine (paunang bersyon)

> **Paunang bersyon.** Ang Routines at ang `azd ai routine` extension ay nasa paunang bersyon at maaaring magbago. Sinuri ang araling ito batay sa Microsoft Learn at sa live na serbisyo noong 10 Disyembre 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Sa ngayon, ikaw mismo ang nagpasimula sa bawat pagpapatakbo ng agent. Ang **routine** ay nagtuturo sa Microsoft Foundry na tawagin ang isang agent para sa iyo kapag nag-trigger ang isang trigger: sa isang partikular na oras, ayon sa cron schedule, o kapag may dumating na kaganapan. Sa araling ito, bubuo ka ng isang maliit na agent na "standup digest", patatakbuhin ito mula sa isang routine na minsanang tatakbo at isang cron routine, susuriin ang mga pagpapatakbo, at buburahin ang lahat.

## Ano ang napatunayan

| Bahagi | Katayuan |
|------|--------|
| Mga offline na test (`tests/test_routines.py`): YAML schema, minimum na cron interval, helper logic, mga command sa README, walang identifier | Pumasa nang lokal; pinapatakbo ng CI ang mga ito sa bawat pull request |
| Paglikha ng agent at mga routine gamit ang Python SDK; matagumpay na nag-trigger at natapos ang isang minsanang routine at isang `*/5` cron routine; `enable`, `disable`, `dispatch`, `list`, `delete` | Live na pinatakbo noong 10 Disyembre 2026 |
| `azd ai routine create --file`, `show`, `delete` | Live na pagpapatakbo. `list` nagbalik ng "No routines found" kahit may mga routine; gamitin ang SDK `list` (tingnan ang [Pag-troubleshoot](#troubleshooting)) |
| Pagbasa sa tugon ng agent para sa isang routine run | **Hindi napatunayan.** Nagbibigay ang run record ng `response_id`, pero nagbalik ng 404 ang pagkuha nito mula sa Responses API sa aming test |
| Mga event trigger (`github_issue`Teams `custom`) | **Hindi pinatakbo.** Kailangan ng mga ito ng koneksyon sa GitHub o Teams; inilalarawan lamang ang mga ito batay sa Learn |
| `azd ai routine update`, at `create` na may `--trigger/--at/--time-zone` mga flag | **Hindi live na pinatakbo** |

## Mga layunin sa pagkatuto

- Ipaliwanag kung ano ang routine, at kung ano ang hindi nito.
- Pumili ng trigger (minsanan, paulit-ulit, kaganapan) at sundin ang mga limitasyon nito.
- Sumulat ng routine bilang YAML file o likhain ito mula sa command line o Python.
- Basahin ang kasaysayan ng mga pagpapatakbo, i-pause ang isang routine, at **burahin ito** para huminto ito sa paggastos ng mga token.

## Mga kinakailangan

- Mga Aralin 1-2 (isang prompt agent) at, para sa naka-host na sitwasyon, [Aralin 4](../lesson-4-agentdeployment/README.md) at [Aralin 5](../lesson-5-hosted-agents-production/README.md).
- Isang Microsoft Foundry project na may `gpt-5.1` deployment, sa isang [suportadong rehiyon](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (hindi UK West, Switzerland West, Japan West, UAE North o Norway East).
- Ang **Foundry User** role (o mas mataas) sa project.
- Python 3.12+, ang Azure CLI (`az login`) at ang Azure Developer CLI (`azd`) na may routines extension: `azd ext install azure.ai.routines`.

> **Gastos.** Patuloy na magti-trigger ang isang routine, at patuloy na patatakbuhin ng bawat pag-trigger ang modelo, hanggang sa burahin mo ito. Burahin ang bawat routine na gagawin mo. Dapat mauna sa isip mo ang seksyong [Paglilinis](#clean-up) , hindi ito dapat huling maisip.

## 1. Ano ang routine

Ang routine ay isang nakaimbak na tuntunin: **isang trigger** kasama ang **isang aksyon**. Kapag nag-trigger ang trigger, tatawagin ng Foundry ang agent mo gamit ang input na inimbak mo. Hindi ito:

| Hindi ito | Bakit |
|-----------|-----|
| Isang [A2A](../lesson-7-multi-agent-a2a/README.md) na tawag | Sa A2A, tumatawag ang isang agent sa isa pa habang naghihintay ka. Walang tumatawag sa isang routine: ang platform ang tumatawag, sa ibang pagkakataon. |
| Isang CI job o cron sa makina mo | Tumatakbo ito sa Foundry, gamit ang pagkakakilanlan ng agent, kahit naka-off ang laptop mo. |
| Sariling loop ng naka-host na agent | Pinapatakbo ng naka-host na agent ang code mo kapag tinawag ito. Ang routine ang nagpapasya *kung kailan* ito tatawagin. Sa halip, hinahayaan ng reminder tool na para lang sa naka-host na agent na mag-iskedyul ang agent ng sarili nito. |

### Mga trigger

| Trigger `type` | Kailan nagti-trigger | Mga limitasyon |
|----------------|-------|--------|
| `schedule` | Sa isang 5-field na cron expression | Hindi bababa sa 5 minuto ang pagitan ng mga pagpapatakbo (tinatanggihan ng serbisyo `*/2 * * * *`); `time_zone` kinakailangan (na pangalan ng IANA o Windows) |
| `timer` | Minsan, sa oras na ISO 8601 na may UTC offset | Isang beses lang; hindi ito nauulit |
| `github_issue` | Kapag binuksan o isinara ang isang issue | Kailangan ng koneksyon sa GitHub, may-ari, repository at `issue_event` |
| `custom` (Teams) | Sa isang bagong mensahe sa channel | Kailangan ng koneksyon sa Teams at mga detalye ng channel |

### Aksyon, input at pagkakakilanlan

- Ang aksyon ay `invoke_agent_responses_api` (Responses protocol) o `invoke_agent_invocations_api`. Tukuyin ang target gamit ang eksaktong isa sa `agent_name` o `agent_endpoint_id`. Gumagana ang mga prompt at hosted agent; hindi gumagana ang mga workflow agent.
- `input` ang natatanggap ng agent. Para sa mga event trigger, pinapalitan ito ng payload ng kaganapan.
- Bilang default, tumatakbo ang routine gamit ang **pagkakakilanlan ng agent**. `authorization.identity: creator` pinapatakbo ito gamit ang pagkakakilanlan mo, pero maaari mo lang itong itakda kapag ginawa mo ang routine.
- Umuulit ang mga nabigong dispatch (hanggang 5 pagtatangka). Minamarkahang kumpleto ang isang run kapag tinanggap ng endpoint ng agent ang tawag na may 2xx status, hindi kapag natapos ng agent ang gawain nito.

### YAML file o command line?

| Gamitin ang | Kailan |
|-----|------|
| Isang YAML file (`--file`, o `manage_routines.py create FILE`) | Nasusuri, nauulit, at nailalagay sa source control |
| Mga flag (`azd ai routine create --trigger ...`) | Isang mabilisang pagsubok |

**Nagkakaiba ang mga pangalan ng field depende sa tool.** Ang mga file sa [`routines/`](../../../lesson-10-routines/routines) ay gumagamit ng mga pangalang camelCase `azd` inaasahan ang (`cronExpression`, `timeZone`, `agentName`). `azd` tinanggihan snake_case sa `--file` sa aming test. Ginagamit ng REST API at Python SDK ang snake_case (`cron_expression`), kaya `manage_routines.py` ang nagko-convert para sa iyo.

## 2. Likhain ang target na agent

Mga instruction lang ang nasa sample agent: ginagawa nitong buod ng standup na may tatlong bullet ang ilang tala. Itakda ang endpoint, saka likhain ito.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. I-preview ang isang routine nang hindi ito ipinapadala

`--dry-run` bine-validate ang file (minimum na cron interval, time zone, isang trigger, isang agent field) at inililimbag ang SDK body. Walang nalilikha.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Patakbuhin nang isang beses, limang minuto mula ngayon

`--run-in-minutes` pinapalitan ang placeholder na petsa sa file ng "ngayon dagdag N minuto" sa UTC.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Kaagad pagkatapos likhain, `runs` may ipinapakita nang isang run, `Running` na nasa yugtong `queued`. Patakbuhin itong muli pagkatapos lumipas ang oras: magiging `Finished` / `completed`, na may `attempt_source` `timer_delivery`, isang `response_id` at isang `task_id`. Sa aming test, natapos ang run mga isang segundo pagkatapos ng oras ng trigger nito.

Mag-trigger ng routine kapag hiniling gamit ang `dispatch`; para lang sa run na ito ang input:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Patakbuhin ayon sa iskedyul, saka i-pause ito

Likhain ang routine para sa mga araw ng linggo, ilista ito, saka i-disable at muling i-enable. Hindi kailanman magti-trigger ang naka-disable na routine.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

Ipinapakita ng dalawang `*.disabled.yaml` file ang mga routine na nilikha gamit ang `enabled: false`: isang pangwakas na buod para sa Biyernes, at isa na gumagamit ng `authorization.identity: creator`. Likhain ang mga ito nang naka-disable, basahin ang mga ito gamit ang `show`, at i-enable lang kapag talagang kailangan.

## 6. Gayundin gamit ang `azd`

`azd` binabasa ang parehong mga file. Kailangan ng mga command ng project endpoint (`-p`, o `azd ai project set`) at naka-sign in na `az` session. Sa mabagal na makina, maaaring mabigo ang unang tawag dahil sa error sa pag-sign in hanggang ma-cache ang Azure CLI token; patakbuhin ang `az account get-access-token` nang isang beses at subukang muli.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Para sa mabilisang pagsubok ang mga flag, halimbawa `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Sa paggawa lang maaaring itakda ang uri ng trigger, uri ng aksyon at pagkakakilanlan para sa dispatch; `update` binabago ang iba pa. Patakbuhin ang `azd ai routine create --help` para sa buong listahan.

## Paglilinis

Burahin muna ang mga **routine, saka ang agent**. Patuloy na magti-trigger ang naiwang routine para sa agent na wala na, o patuloy itong gagastos ng mga token kung naroon pa ang agent. Ang mga pangalang hindi nagawa ay mag-uulat lang ng "not found".

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` dapat walang ipakita na pag-aari mo bago mo burahin ang agent.

## Subukan ang mga offline na bahagi

Mula sa root ng repository: `python -m unittest discover -v -s tests -p test_routines.py`. Hindi nito kailangan ng Azure access.

## Pag-troubleshoot

| Sintomas | Sanhi at solusyon |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Mas mababa sa 5 minuto ang pagitan ng cron. Gamitin ang `*/5` o mas matagal. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Ibinigay mo sa `azd` command na create ang isang snake_case file. Gumamit ng camelCase, o likhain ito gamit ang `manage_routines.py`. |
| `azd` nabibigo sa `AzureDeveloperCLICredential: exit status 1` | Mabagal ang `az` pagkuha ng token. Patakbuhin ang `az account get-access-token` nang isang beses, saka subukang muli. |
| `azd ai routine list` nagpapakita ng "No routines found" | Nakita ito sa 1.0.0 kahit may mga routine sa serbisyo. Gamitin ang `python manage_routines.py list`. |
| Hindi nagti-trigger kailanman ang minsanang routine | `at` ay nakatakda sa nakalipas na oras, walang UTC offset, o naka-disable ang routine. |
| 404 kapag kinukuha ang `response_id` | ng isang run `runs` Nakita ito sa aming test; basahin na lang ang run record mula sa |
| sa halip. | Error sa pahintulot |

## Kailangan mo ng Foundry User o mas mataas na role sa project.

- Subaybayan ang mga run ng routine, gastos at pagkabigo sa [Aralin 12: pagsubaybay sa produksyon](../lesson-12-production-monitoring/README.md).
- Ihambing ito sa mga tawag sa pagitan ng mga agent sa [Aralin 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Mga pinagmulan

- [Magpatakbo ng mga agent gamit ang routines (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Reminder tool para sa mga naka-host na agent (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->