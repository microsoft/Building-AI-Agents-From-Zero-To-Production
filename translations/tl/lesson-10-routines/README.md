# Aralin 10: Magpatakbo ng mga ahente ayon sa iskedyul o kapag may kaganapan gamit ang mga routine (preview)

> **Preview.** Nasa preview ang mga routine at ang `azd ai routine` extension, at maaari pang magbago. Sinuri ang araling ito batay sa Microsoft Learn at sa live na serbisyo noong 10 Disyembre 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Sa ngayon, ikaw mismo ang nagsisimula sa bawat pagpapatakbo ng ahente. Ang isang **routine** ay nagsasabi sa Microsoft Foundry na tawagin ang isang ahente para sa iyo kapag na-trigger ang isang trigger: sa isang takdang oras, ayon sa iskedyul na cron, o kapag may dumating na kaganapan. Sa araling ito, gagawa ka ng maliit na ahenteng “standup digest,” patatakbuhin ito gamit ang isang minsanang routine at isang cron routine, susuriin ang mga pagpapatakbo, at buburahin ang lahat.

## Mga napatunayan

| Bahagi | Katayuan |
|------|--------|
| Mga offline na pagsubok (`tests/test_routines.py`): YAML schema, minimum na cron, lohika ng helper, mga command sa README, walang mga identifier | Pumasa nang lokal; pinapatakbo ng CI ang mga ito sa bawat pull request |
| Paggawa ng ahente at mga routine gamit ang Python SDK; na-trigger at natapos ang isang minsanang routine at isang `*/5` cron routine; `enable`, `disable`, `dispatch`, `list`, `delete` | Live na pinatakbo noong 10 Disyembre 2026 |
| `azd ai routine create --file`, `show`, `delete` | Live na pinatakbo. `list` nagbalik ng “No routines found” kahit may mga routine; gamitin ang SDK `list` (tingnan ang [Pag-troubleshoot](#troubleshooting)) |
| Pagbasa sa tugon ng ahente para sa isang pagpapatakbo ng routine | **Hindi napatunayan.** May ibinibigay na `response_id`ang talaan ng pagpapatakbo, pero nagbalik ng 404 ang pagkuha nito mula sa Responses API sa aming pagsubok |
| Mga trigger ng kaganapan (`github_issue`, Teams `custom`) | **Hindi pinatakbo.** Nangangailangan ang mga ito ng koneksyon sa GitHub o Teams; mula lamang sa Learn inilalarawan ang mga ito |
| `azd ai routine update`, at `create` na may `--trigger/--at/--time-zone` mga flag | **Hindi live na pinatakbo** |

## Mga layunin sa pagkatuto

- Ipaliwanag kung ano ang routine at kung ano ang hindi nito.
- Pumili ng trigger (minsan lang, paulit-ulit, o kaganapan) at sundin ang mga limitasyon nito.
- Sumulat ng routine bilang YAML file o gawin ito mula sa command line o Python.
- Basahin ang kasaysayan ng pagpapatakbo, i-pause ang isang routine, at **burahin ito** para tumigil ito sa paggastos ng mga token.

## Mga kinakailangan

- Mga Aralin 1–2 (isang prompt agent) at, para sa naka-host na kaso, [Aralin 4](../lesson-4-agentdeployment/README.md) at [Aralin 5](../lesson-5-hosted-agents-production/README.md).
- Isang proyekto sa Microsoft Foundry na may `gpt-5.1` deployment, sa isang [sinusuportahang rehiyon](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (hindi UK West, Switzerland West, Japan West, UAE North o Norway East).
- Ang **Foundry User** na tungkulin (o mas mataas) sa proyekto.
- Python 3.12+, ang Azure CLI (`az login`) at ang Azure Developer CLI (`azd`) na may extension para sa routines: `azd ext install azure.ai.routines`.

> **Gastos.** Patuloy na nati-trigger ang isang routine, at pinapatakbo nito ang modelo sa bawat trigger, hanggang sa burahin mo ito. Burahin ang bawat routine na gagawin mo. Ang [Paglilinis](#clean-up) dapat mong unahin sa isip, hindi ipagpaliban hanggang huli.

## 1. Ano ang routine

Ang routine ay isang nakaimbak na tuntunin: **isang trigger** kasama ang **isang aksyon**. Kapag na-trigger ito, tatawagin ng Foundry ang iyong ahente gamit ang input na inimbak mo. Hindi ito:

| Hindi ito | Bakit |
|-----------|-----|
| Isang [A2A](../lesson-7-multi-agent-a2a/README.md) na tawag | Ang A2A ay isang ahenteng tumatawag sa isa pa habang naghihintay ka. Walang tumatawag sa routine: ang platform ang tumatawag, sa ibang pagkakataon. |
| Isang CI job o cron sa iyong makina | Tumatakbo ito sa Foundry gamit ang pagkakakilanlan ng ahente, kahit nakapatay ang laptop mo. |
| Sariling loop ng naka-host na ahente | Pinapatakbo ng naka-host na ahente ang iyong code kapag tinawag. Ang routine ang nagpapasya *kung kailan* ito tatawagin. Sa halip, hinahayaan ng tool na paalala na para lamang sa naka-host na ahente ang isang ahente na mag-iskedyul para sa sarili nito. |

### Mga trigger

| Trigger `type` | Kailan ito nagti-trigger | Mga limitasyon |
|----------------|-------|--------|
| `schedule` | Sa isang 5-field na cron expression | Hindi bababa sa 5 minuto sa pagitan ng mga pagpapatakbo (tinatanggihan ng serbisyo `*/2 * * * *`); `time_zone` kinakailangan (na IANA o Windows na pangalan) |
| `timer` | Minsan lang, sa oras na ISO 8601 na may UTC offset | Isang beses lang; hindi ito inuulit |
| `github_issue` | Kapag binuksan o isinara ang isang isyu | Nangangailangan ng koneksyon sa GitHub, may-ari, repository at `issue_event` |
| `custom` (Teams) | Kapag may bagong mensahe sa channel | Nangangailangan ng koneksyon sa Teams at mga detalye ng channel |

### Aksyon, input at pagkakakilanlan

- Ang aksyon ay `invoke_agent_responses_api` (protocol ng Responses) o `invoke_agent_invocations_api`. Tukuyin ang target gamit ang eksaktong isa sa `agent_name` o `agent_endpoint_id`. Gumagana ang mga prompt agent at hosted agent; hindi gumagana ang mga workflow agent.
- `input` ang natatanggap ng ahente. Para sa mga trigger ng kaganapan, pinapalitan ito ng payload ng kaganapan.
- Bilang default, tumatakbo ang routine gamit ang **pagkakakilanlan ng ahente**. `authorization.identity: creator` pinapatakbo ito bilang ikaw, pero maitatakda mo lang ito kapag ginagawa ang routine.
- Muling sinusubukan ang mga nabigong pagpapadala (nang hanggang 5 pagtatangka). Namarkahang kumpleto ang isang pagpapatakbo kapag tinanggap ng endpoint ng ahente ang tawag na may 2xx na status, hindi kapag natapos ng ahente ang gawain nito.

### YAML file o command line?

| Gamitin ang | Kapag |
|-----|------|
| Isang YAML file (`--file`, o `manage_routines.py create FILE`) | Nasusuri, nauulit, at naitatabi sa source control |
| Mga flag (`azd ai routine create --trigger ...`) | Isang mabilis na eksperimento |

**Nagkakaiba ang mga pangalan ng field depende sa tool.** Ang mga file sa [`routines/`](../../../lesson-10-routines/routines) ay gumagamit ng mga pangalang camelCase `azd` inaasahan (`cronExpression`, `timeZone`, `agentName`). `azd` tinanggihan snake_case sa `--file` sa aming pagsubok. Ginagamit ng REST API at Python SDK ang snake_case (`cron_expression`), kaya `manage_routines.py` ang nagko-convert para sa iyo.

## 2. Gumawa ng target na ahente

Mga instruction lang ang nasa halimbawang ahente: ginagawa nitong digest na may tatlong bullet ang ilang tala. Itakda ang endpoint, saka ito gawin.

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

## 3. I-preview ang routine nang hindi ito ipinapadala

`--dry-run` nagpapatunay sa file (minimum na cron, time zone, isang trigger, isang field ng ahente) at inililimbag ang SDK body. Walang ginagawa o nililikha.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Patakbuhin nang isang beses, limang minuto mula ngayon

`--run-in-minutes` pinapalitan ang placeholder na petsa sa file ng “ngayon dagdag N minuto” sa UTC.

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

Kaagad pagkatapos gawin ito, `runs` may ipinapakita nang isang pagpapatakbo ang `Running` na nasa yugtong `queued`. Patakbuhin itong muli kapag lumipas na ang oras: magiging `Finished` / `completed`, na may `attempt_source` `timer_delivery`, isang `response_id` at isang `task_id`. Sa aming pagsubok, natapos ang pagpapatakbo mga isang segundo pagkatapos ng oras ng trigger nito.

Manu-manong i-trigger ang isang routine gamit ang `dispatch`; para lang sa pagpapatakbong ito ang input:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Patakbuhin ayon sa iskedyul, saka i-pause ito

Gawin ang routine para sa mga araw ng trabaho, ilista ito, saka i-disable at muling i-enable. Hindi kailanman nagti-trigger ang naka-disable na routine.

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

Ipinapakita ng dalawang `*.disabled.yaml` file ang mga routine na ginawa gamit ang `enabled: false`: isang Friday wrap-up, at isa na gumagamit ng `authorization.identity: creator`. Gawin ang mga ito nang naka-disable, basahin gamit ang `show`, at i-enable lamang kapag talagang kailangan.

## 6. Ganoon din gamit ang `azd`

`azd` binabasa ang parehong mga file. Nangangailangan ang mga command ng endpoint ng proyekto (`-p`, o `azd ai project set`) at naka-sign in na `az` session. Sa mabagal na makina, maaaring mabigo ang unang tawag dahil sa error sa pag-sign in hanggang ma-cache ang Azure CLI token; patakbuhin nang `az account get-access-token` isang beses at subukang muli.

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

Para sa mabilisang eksperimento ang mga flag, halimbawa `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Sa paggawa lang maaaring itakda ang uri ng trigger, uri ng aksyon at pagkakakilanlan sa pagpapadala; `update` ang nagbabago sa iba pa. Patakbuhin ang `azd ai routine create --help` para sa buong listahan.

## Paglilinis

Burahin muna ang mga **routine, saka ang ahente**. Patuloy na magti-trigger ang naiwan na routine para sa ahenteng wala na, o patuloy itong gagastos ng mga token kung naroon pa ang ahente. Ang mga pangalang hindi naman nagawa ay mag-uulat lang ng “not found.”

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

`list` dapat walang ipakita na pag-aari mo bago mo burahin ang ahente.

## Subukan ang mga offline na bahagi

Mula sa ugat ng repository: `python -m unittest discover -v -s tests -p test_routines.py`. Hindi nito kailangan ng Azure access.

## Pag-troubleshoot

| Sintomas | Sanhi at solusyon |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Mas mababa sa 5 minuto ang pagitan ng cron. Gamitin ang `*/5` o mas mabagal na pagitan. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Ibinigay mo sa `azd` command na create ang isang snake_case file. Gumamit ng camelCase, o gawin ito gamit ang `manage_routines.py`. |
| `azd` nabigo sa pamamagitan ng `AzureDeveloperCLICredential: exit status 1` | Mabagal na pagkuha ng `az` token. Patakbuhin nang `az account get-access-token` isang beses, saka subukang muli. |
| `azd ai routine list` nagsasabing “No routines found” | Nakita ito sa 1.0.0 habang may mga routine ang serbisyo. Gamitin ang `python manage_routines.py list`. |
| Hindi kailanman nagti-trigger ang minsanang routine | `at` ay nasa nakalipas na oras, walang UTC offset, o naka-disable ang routine. |
| 404 kapag kinukuha ang `response_id` | ng isang pagpapatakbo. Nangyari ito sa aming pagsubok; basahin na lang ang talaan ng pagpapatakbo mula sa `runs` . |
| Error sa pahintulot | Kailangan mo ng Foundry User o mas mataas na tungkulin sa proyekto. |

## Mga susunod na hakbang

- Subaybayan ang mga pagpapatakbo ng routine, gastos at pagkabigo sa [Aralin 12: pagsubaybay sa production](../lesson-12-production-monitoring/README.md).
- Ihambing ito sa mga tawag ng ahente sa kapwa ahente sa [Aralin 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Mga mapagkukunan

- [Magpatakbo ng mga ahente gamit ang routines (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Tool na paalala para sa mga naka-host na ahente (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->