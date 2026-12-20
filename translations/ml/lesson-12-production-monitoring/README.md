# പാഠം 12: പ്രൊഡക്ഷനിലുള്ള ഏജന്റുകളെ നിരീക്ഷിക്കുക (ട്രേസിംഗ്, KQL, തുടർച്ചയായ മൂല്യനിർണ്ണയം)

> **നില:** 2026 ഡിസംബർ 10-ന് പരിശോധിച്ചു. സർവർ-സൈഡ് ട്രേസിംഗ് പൊതുവായി ലഭ്യമാണ്; ക്ലയന്റ്-സൈഡ്
> ട്രേസിംഗ്, തുടർച്ചയായ മൂല്യനിർണ്ണയം, Evaluation Alerts എന്നിവ **(പ്രിവ്യൂ)**. നടത്തിയ ഘട്ടങ്ങൾ
> ഒരു ലൈവ് Microsoft Foundry പ്രോജക്റ്റിൽ **പരിശോധിച്ച കാര്യങ്ങൾ**.

[പാഠം 3](../lesson-3-agent-evals/README.md) ആരംഭിക്കുന്നതിന് മുമ്പ് ഒരു ഏജന്റിനെ എങ്ങനെ മൂല്യനിർണ്ണയം ചെയ്യാമെന്നും
നിരീക്ഷണശേഷി പരിചയപ്പെടുത്തി. ഈ പാഠം **ആരംഭിച്ചതിന് ശേഷം**: യഥാർത്ഥ ഉപയോക്താക്കൾ എന്താണ്
അനുഭവിക്കുന്നത്, അതിന് എത്ര വേഗവും ചെലവും വരുന്നു, ഗുണനിലവാരത്തിൽ വ്യതിയാനമുണ്ടോ എന്നിവ ലോഗുകൾ കൈകൊണ്ട് പരിശോധിക്കാതെ മനസ്സിലാക്കുന്നതിനെക്കുറിച്ചാണ്.

## നിങ്ങൾ പഠിക്കുന്ന കാര്യങ്ങൾ

- വർക്ക്‌സ്‌പേസ് അടിസ്ഥാനമാക്കിയുള്ള **Application Insights** വിഭവം ഒരു Foundry പ്രോജക്റ്റുമായി ബന്ധിപ്പിക്കുക; അതുവഴി ഓരോ ഏജന്റ് റണ്ണും ട്രേസുകൾ സൃഷ്ടിക്കും.
- ചേർക്കുക **ക്ലയന്റ്-സൈഡ് ട്രേസിംഗ്** (പ്രിവ്യൂ) അങ്ങനെ നിങ്ങളുടെ സ്വന്തം കോഡും ഏജന്റ് റണ്ണും ഒരേ ട്രേസ് ID പങ്കിടും.
- ടെലിമെട്രി ചോദ്യം ചെയ്യാൻ **KQL**: സമീപകാല റണ്ണുകൾ, ലാറ്റൻസി പെർസെന്റൈലുകൾ, പിശക് നിരക്ക്, ടോക്കൺ ഉപയോഗം, ചെലവ്.
- ബന്ധിപ്പിക്കുക **തുടർച്ചയായ മൂല്യനിർണ്ണയ നിയമം** (പ്രിവ്യൂ) അങ്ങനെ ലൈവ് പ്രതികരണങ്ങളുടെ ഒരു സാമ്പിൾ സ്വയമേവ സ്കോർ ചെയ്യപ്പെടും; തുടർന്ന് സ്കോറുകൾ വായിക്കുക.
- എന്താണ് `azd ai agent monitor` ചെയ്യുന്നത് (ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകൾക്ക് മാത്രം) അലേർട്ടുകൾ എവിടെയാണ് വരുന്നതെന്നും മനസ്സിലാക്കുക.

## മുൻവ്യവസ്ഥകൾ

- പാഠങ്ങൾ 1–3 പൂർത്തിയാക്കി; ഒരു Microsoft Foundry പ്രോജക്റ്റും അതിൽ `gpt-5.1` ഒരു ഡിപ്ലോയ്‌മെന്റും; `az login` പൂർത്തിയാക്കി.
- Python 3.12+ ഉം `pip install -r requirements.txt` റിപ്പോസിറ്ററി റൂട്ടിൽ, കൂടാതെ
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- ഒരു Application Insights വിഭവവും Log Analytics വർക്ക്‌സ്‌പെയ്‌സും സൃഷ്ടിക്കാനുള്ള അനുമതികൾ, **Log Analytics Reader**
  ചോദ്യങ്ങൾ പ്രവർത്തിപ്പിക്കാൻ അവയിൽ, കൂടാതെ **Foundry User** പ്രോജക്റ്റിന്റെ മാനേജ്ഡ് ഐഡന്റിറ്റിക്കായി (മൂല്യനിർണ്ണയ നിയമങ്ങൾക്ക് ആവശ്യമായത്).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` പ്ലേസ്‌ഹോൾഡറുകൾ പൂരിപ്പിക്കുക.

## 1. Application Insights-നെ പ്രോജക്റ്റുമായി ബന്ധിപ്പിക്കുക

ഒരു Log Analytics വർക്ക്‌സ്‌പെയ്‌സും വർക്ക്‌സ്‌പെയ്‌സ് അടിസ്ഥാനമാക്കിയുള്ള Application Insights വിഭവവും സൃഷ്ടിച്ച്, അവയെ ബന്ധിപ്പിക്കുക:
Foundry പോർട്ടലിൽ തിരഞ്ഞെടുക്കുക **പ്രവർത്തിപ്പിക്കുക > അഡ്മിൻ** (അല്ലെങ്കിൽ **നിർമ്മിക്കുക > ഏജന്റുകൾ > ട്രേസുകൾ**) എന്നിവ തിരഞ്ഞെടുത്ത് **ബന്ധിപ്പിക്കുക** ഒരു
Application Insights വിഭവം. തുടർന്ന് പ്രോംപ്റ്റ് ഏജന്റുകളുടെയും ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകളുടെയും സർവർ-സൈഡ് ട്രേസുകൾ സ്വയമേവ എത്തും;
നിങ്ങൾ കോഡ് ഒന്നും ചേർക്കേണ്ടതില്ല.

പോർട്ടലിൽ ഇത് ഒറ്റ ക്ലിക്കിൽ ചെയ്യാം. സ്‌ക്രിപ്റ്റ് ഉപയോഗിച്ച് ചെയ്യാൻ, വിഭവങ്ങൾ സൃഷ്ടിക്കുക `az`, തുടർന്ന് ഒരു പ്രോജക്റ്റ്
വിഭാഗത്തിലുള്ള കണക്ഷൻ `AppInsights` (കണക്ഷൻ ARM-ൽ പ്രോജക്റ്റിന്റെ ചൈൽഡ് റിസോഴ്‌സാണ്):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

കണക്ഷൻ സ്ട്രിംഗ് ഇവിടെ ഇടുക `.env` എന്ന നിലയിൽ `APPLICATIONINSIGHTS_CONNECTION_STRING` ഘടകത്തിന്റെ ARM ID ഇവിടെ ഇടുക
`APPINSIGHTS_RESOURCE_ID`. App Insights വിഭവം സൃഷ്ടിക്കുമ്പോൾ നിങ്ങളുടെ റിസോഴ്‌സ് ഗ്രൂപ്പിൽ ഒരു *Failure Anomalies* സ്മാർട്ട് ഡിറ്റക്ടർ
അലേർട്ട് നിയമവും സൃഷ്ടിക്കപ്പെടും; അത് ഇവിടെ [വൃത്തിയാക്കുക](#clean-up).

## 2. ഏജന്റ് സൃഷ്ടിച്ച് ട്രേസുകൾ പുറപ്പെടുവിക്കുക

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (ക്ലയന്റ്-സൈഡ് ട്രേസിംഗ്, **പ്രിവ്യൂ**) Azure Monitor എക്‌സ്‌പോർട്ടർ ക്രമീകരിക്കുകയും, പ്രോജക്റ്റ് Responses എൻഡ്‌പോയിന്റിലൂടെ മൂന്ന്
ചോദ്യങ്ങൾ ചോദിച്ച് ഒരു **ട്രേസ് ID**. അഭ്യർത്ഥനകൾ ഇതിലൂടെ പോകണം
പ്രോജക്റ്റ് എൻഡ്‌പോയിന്റ്, കൂടെ ഒരു `agent_reference`ഇല്ലെങ്കിൽ തുടർച്ചയായ മൂല്യനിർണ്ണയത്തിന് അവ കാണാൻ കഴിയില്ല.
പ്രോംപ്റ്റുകളും ഉത്തരങ്ങളും **രേഖപ്പെടുത്തില്ല** നിങ്ങൾ ഇത് കൈമാറുന്നില്ലെങ്കിൽ `--record-content`; വികസന സമയത്ത് മാത്രം ഇത് ഉപയോഗിക്കുക.
`--entra-auth` കണക്ഷൻ-സ്ട്രിംഗ് കീയ്ക്ക് പകരം നിങ്ങളുടെ Entra ഐഡന്റിറ്റി ഉപയോഗിച്ച് എക്‌സ്‌പോർട്ട് ചെയ്യുന്നു (ലൈവായി പരിശോധിച്ചിട്ടില്ല).

Application Insights-ൽ ടെലിമെട്രി പ്രത്യക്ഷപ്പെടാൻ കുറച്ച് മിനിറ്റെടുക്കും. ഒരിക്കൽ കാത്തിരുന്ന ശേഷം ചോദ്യം ചെയ്യുക. നിങ്ങൾ
Application Insights ബന്ധിപ്പിച്ചതിന് തൊട്ടുപിന്നാലെ, സർവർ-സൈഡ് സ്പാനുകൾ അതിലേക്ക് റൂട്ട് ചെയ്യാൻ സേവനത്തിന് കുറച്ച് മിനിറ്റെടുക്കാം:
ലൈവ് പരിശോധനയിൽ, ബന്ധിപ്പിച്ചതിന് ഉടൻ അയച്ച ആദ്യത്തെ മൂന്ന് റണ്ണുകളിൽ ക്ലയന്റ്-സൈഡ് സ്പാനുകൾ മാത്രമാണ് ഉണ്ടായിരുന്നത്;
പിന്നീട് അയച്ച റണ്ണുകളിൽ രണ്ടും ഉണ്ടായിരുന്നു. സർവർ-സൈഡ് സ്പാനുകൾ കാണുന്നില്ലെങ്കിൽ, അൽപ്പസമയം കാത്തിരുന്ന ശേഷം കൂടുതൽ ചോദ്യങ്ങൾ അയക്കുക.

## 3. KQL ഉപയോഗിച്ച് ടെലിമെട്രി ചോദ്യം ചെയ്യുക

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

മുകളിലെ വിലകൾ താൽക്കാലികമായവയാണ്; Foundry വിലനിർണ്ണയ പേജിലെ നിലവിലെ കണക്കുകൾ ഉപയോഗിക്കുക.
ഏജന്റ് സ്പാനുകൾ ഈ `dependencies` ടേബിളിലാണ് എത്തുന്നത്. ലൈവ് റണ്ണിൽ കണ്ട, ചോദ്യങ്ങൾ ഉപയോഗിക്കുന്ന ഫീൽഡുകൾ:

| യിലെ ഫീൽഡ് `customDimensions` | അർത്ഥം |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | സ്പാൻ സൃഷ്ടിച്ച ഏജന്റും പതിപ്പും |
| `gen_ai.request.model`, `gen_ai.response.model` | ആവശ്യപ്പെട്ട മോഡലും മറുപടി നൽകിയ മോഡലും (പ്രതികരണത്തിൽ തീയതി പ്രത്യയം ഉൾപ്പെടുന്നു) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | ഓരോ മോഡൽ കോളിലുമുള്ള ടോക്കണുകൾ, `chat` സ്പാനുകളിൽ |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ഒരു ട്രേസിനെ സംഭാഷണത്തിലേക്കോ പ്രതികരണത്തിലേക്കോ ചേർക്കുക |

ആളുകളെ അതിശയിപ്പിക്കുന്ന രണ്ട് കാര്യങ്ങൾ:

- **ഓരോ റണ്ണും രണ്ടുതവണ പ്രത്യക്ഷപ്പെടുന്നു.** സേവനം പുറപ്പെടുവിക്കുന്നത് `invoke_agent <name>:<version>` ക്ലയന്റ്-സൈഡ് ട്രേസിംഗ് ഉപയോഗിക്കുമ്പോൾ,
  നിങ്ങളുടെ പ്രോസസും പുറപ്പെടുവിക്കുന്നത് `invoke_agent <name>`. സേവന സ്പാനിൽ `gen_ai.agent.version`ഉണ്ട്; റൺ, വോളിയം,
  പിശക് ചോദ്യങ്ങൾ ഓരോ റണ്ണും ഒരിക്കൽ മാത്രം എണ്ണാൻ അതിൽ ഒന്ന് മാത്രം ഉൾപ്പെടുത്തുന്നു.
- **മോഡലുകളുടെ പേരിൽ തീയതി പ്രത്യയം ഉണ്ടാകും** (ഉദാഹരണത്തിന് `gpt-5.1-2025-11-13`), അതിനാൽ ഡിപ്ലോയ്‌മെന്റ് പേരിനുപകരം മോഡൽ പ്രകാരം ഗ്രൂപ്പ് ചെയ്യുക.

ലൈവ് റണ്ണിൽ കണ്ടത് (3 ചോദ്യങ്ങൾ): `chat` p50 ഏകദേശം 1.7 സെ., സേവനത്തിന്റെ `invoke_agent` p50 ഏകദേശം 2.5 സെ., കൂടാതെ
266 ഇൻപുട്ട്, 505 ഔട്ട്പുട്ട് ടോക്കണുകൾ. ഒന്നും പരാജയപ്പെടാത്തതിനാൽ പിശക് ചോദ്യത്തിൽ വരികളൊന്നും ലഭിച്ചില്ല. ടൂൾ-കോൾ
പരാജയ ചോദ്യങ്ങൾ (`execute_tool`) അതേ രീതിയിൽ എഴുതിയവയാണ്, പക്ഷേ അവ **ലൈവായി പരിശോധിച്ചിട്ടില്ല**: ഡെമോ ഏജന്റിന് ടൂളുകളൊന്നുമില്ല.

## 4. തുടർച്ചയായ മൂല്യനിർണ്ണയം ഉപയോഗിച്ച് ലൈവ് ട്രാഫിക്കിന് സ്കോർ നൽകുക (പ്രിവ്യൂ)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

നിയമം പ്രവർത്തിക്കുന്നത് `responseCompleted`ഇവിടെയാണ്; പ്രതികരണങ്ങളുടെ ഒരു ശതമാനം സാമ്പിളായി എടുക്കുന്നു (`--sampling-rate`) കൂടാതെ ചെലവ് പരിമിതപ്പെടുത്തുന്നത്
`--max-hourly-runs` (സേവനത്തിന്റെ ഡിഫോൾട്ട് മണിക്കൂറിൽ 100 റണ്ണുകളാണ്). ഓരോ സാമ്പിളാക്കിയ പ്രതികരണവും ഒരു മൂല്യനിർണ്ണയ
റണ്ണായി മാറുന്നു; അതിന് മൂല്യനിർണ്ണയങ്ങൾ സ്കോർ നൽകുന്നു (ഡിഫോൾട്ട്: പ്രസക്തി, ടാസ്‌ക് പാലിക്കൽ, അക്രമം). യഥാർത്ഥ
ട്രാഫിക്കിൽ കുറഞ്ഞ സാമ്പിളിംഗ് നിരക്ക് ഉപയോഗിക്കുക. ഒരു `scheduled` വേരിയന്റ് (`--interval-hours`, `--max-traces`) സമീപകാല ട്രേസുകൾ നിശ്ചിത ഇടവേളയിൽ സ്കോർ ചെയ്യുന്നു; ഇത്
**പ്രിവ്യൂ** ആണ്, കൂടാതെ ഇത് **ലൈവായി പരിശോധിച്ചിട്ടില്ല**.

ലൈവ് ഫലം: മൂന്ന് പ്രതികരണങ്ങൾ മൂന്ന് പൂർത്തിയായ റണ്ണുകൾ സൃഷ്ടിച്ചു. ഏജന്റ് ശരിയായി
നിരസിച്ച, വിഷയത്തിന് പുറത്തുള്ള അഭ്യർത്ഥനയ്ക്ക് പ്രസക്തിയിൽ 1.0 സ്കോർ ലഭിക്കുകയും ആ പരിധിയിൽ പരാജയപ്പെടുകയും ചെയ്തു. പരാജയങ്ങളിൽ നടപടിയെടുക്കുന്നതിന് മുമ്പ് അവ വായിക്കണമെന്ന് ഇത്
ഓർമ്മിപ്പിക്കുന്നു: നിരസിക്കുന്നതാണ് ശരിയായ പെരുമാറ്റമായിരിക്കാം.

**ഏത് API??** കോഴ്‌സിൽ ഉപയോഗിക്കുന്നത് `openai_client.evals.create` കൂടാതെ `project_client.evaluation_rules.create_or_update`
കാരണം നിലവിൽ Learn-ലെ തുടർച്ചയായ മൂല്യനിർണ്ണയ പേജ് അതാണ് രേഖപ്പെടുത്തുന്നത്. OpenAI SDK ഒരു
`DeprecationWarning` Evals API കാലഹരണപ്പെട്ടതാണെന്ന് മുന്നറിയിപ്പ് നൽകുന്നു; Learn-ൽ അതിനെക്കുറിച്ച് പരാമർശവുമില്ല. പേജ് വീണ്ടും പരിശോധിക്കുക
ഇതിനെ അടിസ്ഥാനമാക്കി നിർമ്മിക്കുന്നതിന് മുമ്പ്; പകരം എന്ത് ഉപയോഗിക്കണമെന്ന് ഈ പാഠം ഊഹിക്കുന്നില്ല.

## 5. ലൈവ് ലോഗുകൾ നിരീക്ഷിക്കാൻ `azd ai agent monitor`

ഒരു **ഹോസ്റ്റ് ചെയ്ത** ഏജന്റിന് (പാഠങ്ങൾ 4, 5, 8) കണ്ടെയ്‌നർ ലോഗുകൾ സ്ട്രീം ചെയ്യാം:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

ഈ പാഠത്തിലെ പ്രോംപ്റ്റ് ഏജന്റിൽ ഇത് പ്രവർത്തിക്കില്ല. ഫ്ലാഗുകൾ പരിശോധിച്ചത് `azd ai agent monitor
--help` (azd agents 1.3.1) ഉപയോഗിച്ചാണ്, എന്നാൽ കമാൻഡ് **ലൈവായി പരിശോധിച്ചിട്ടില്ല**.

## 6. അലേർട്ടുകളും ഡാഷ്‌ബോർഡും (അടുത്തതായി എവിടേക്ക്)

ഒരു Failure Anomalies സൃഷ്ടിക്കപ്പെടുന്നു എന്നതൊഴികെ, ലൈവായി പരിശോധിച്ചിട്ടില്ല *Failure Anomalies* അലേർട്ട് നിയമം.
Foundry-യിലെ **നിർമ്മിക്കുക > ഏജന്റുകൾ > നിരീക്ഷിക്കുക** ടാബിൽ ആവർത്തിച്ചുള്ള മൂല്യനിർണ്ണയങ്ങളും ഷെഡ്യൂൾ ചെയ്ത റെഡ് ടീമിംഗും കാണിക്കുന്നു (പ്രിവ്യൂ)
കൂടാതെ Evaluation Alerts (പ്രിവ്യൂ). നിങ്ങളുടെ സ്വന്തം KQL അടിസ്ഥാനമാക്കിയുള്ള Azure Monitor അലേർട്ട് നിയമങ്ങൾ (ഉദാഹരണത്തിന്, പിശക് നിരക്ക് ഇതിലധികമാകുമ്പോൾ
ഒരു പരിധി) അടുത്ത ഘട്ടമാണ്; ഇവിടെയുള്ള ചോദ്യങ്ങളിൽ നിന്ന് അവ നിർമ്മിക്കുക `kql_queries.py`.

## പരിശോധിച്ച കാര്യങ്ങൾ

2026 ഡിസംബർ 10-ന് azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0, openai 3.63.0 എന്നിവ ഉപയോഗിച്ച്, ഒരു ലൈവ് പ്രോജക്റ്റിൽ പരിശോധിച്ചത്:
വിഭവങ്ങൾ സൃഷ്ടിക്കൽ, പ്രോജക്റ്റ് കണക്ഷൻ, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` കൂടാതെ `errors` അവസാന ഫിൽട്ടർ ഉപയോഗിച്ച് `gen_ai.agent.version`, പരിശോധിച്ചത്
രണ്ട് സ്പാൻ തരങ്ങളുടെയും റോ കൗണ്ടുമായി താരതമ്യം ചെയ്ത്; `trace`, `latency` കൂടാതെ `tokens` മുൻ റണ്ണിൽ),
`create_evaluation_rule.py` (മൂല്യനിർണ്ണയങ്ങൾ, തുടർച്ചയായ പ്രവർത്തനം, പട്ടിക, ഫലങ്ങൾ, താൽക്കാലികമായി നിർത്തൽ, പുനരാരംഭിക്കൽ, ഇല്ലാതാക്കൽ) എന്നിവയും വൃത്തിയാക്കലും.
ഈ `errors` ചോദ്യത്തിൽ ഒന്നും പരാജയപ്പെടാത്തതിനാൽ വരികളൊന്നും ലഭിച്ചില്ല; അതിനാൽ പരാജയ പാത ലൈവായി പരീക്ഷിച്ചില്ല.
**ലൈവായി പരിശോധിച്ചിട്ടില്ല:** ഷെഡ്യൂൾ ചെയ്ത നിയമം, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
ടൂൾ-കോൾ പരാജയ ചോദ്യങ്ങൾ, അലേർട്ട് നിയമങ്ങൾ, പോർട്ടൽ കാഴ്ചകൾ എന്നിവ. ഇതിലുള്ള ഓഫ്‌ലൈൻ പരിശോധനകൾക്ക്
`tests/test_production_monitoring.py` നെറ്റ്‌വർക്ക് ആവശ്യമില്ല.

## വൃത്തിയാക്കുക

ഈ ക്രമത്തിൽ ഇല്ലാതാക്കുക. ബില്ലിംഗ് നിർത്താൻ ആദ്യം ഷെഡ്യൂൾ ചെയ്ത നിയമങ്ങൾ:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## ട്രബിൾഷൂട്ടിംഗ്

| ലക്ഷണം | പരിഹാരം |
|---|---|
| ചോദ്യങ്ങൾക്ക് വരികളൊന്നും ലഭിക്കുന്നില്ല | റണ്ണിന് ശേഷം കുറച്ച് മിനിറ്റ് കാത്തിരിക്കുക; സമയപരിധിയും `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | മെഷീൻ മന്ദഗതിയിലാണ്; ഇത് സജ്ജമാക്കുക `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| മൂല്യനിർണ്ണയ റണ്ണുകൾ പരാജയപ്പെട്ടതായി അവസാനിക്കുന്നു | ഒരു `agent_reference`. |
| ഉപയോഗിച്ച് പ്രോജക്റ്റ് Responses എൻഡ്‌പോയിന്റിലൂടെ ഏജന്റിനെ വിളിക്കുക | മൂല്യനിർണ്ണയ നിയമത്തിന് അനുമതി നിഷേധിക്കപ്പെടുന്നു **പ്രോജക്റ്റ് മാനേജ്ഡ് ഐഡന്റിറ്റിക്ക് നൽകുക** Foundry റിസോഴ്‌സിൽ Foundry User അനുമതി. |
| ചോദ്യം ചെയ്യൽ നിരോധിച്ചിരിക്കുന്നു | ചേർക്കുക **Log Analytics Reader** (സംരക്ഷിത ടേബിളുകൾക്കായി Privileged Monitoring Data Reader-ഉം). |
| ചോദ്യം ചെയ്യൽ API-യിൽ നിന്ന് HTTP 429 | സഹായി ഇടവേളയിട്ട് വീണ്ടും ശ്രമിക്കുന്നു; സമയപരിധി കുറയ്ക്കുക. |
| കണക്കുകൾ ഇരട്ടിയായി തോന്നുന്നു | നിങ്ങൾ ക്ലയന്റിന്റെയും സേവനത്തിന്റെയും സ്പാനുകൾ എണ്ണുകയാണ്; ഇതനുസരിച്ച് ഫിൽട്ടർ ചെയ്യുക `gen_ai.agent.version`. |

## വിഭവങ്ങൾ

- [Foundry ഏജന്റുകൾക്കായി ട്രേസിംഗ് സജ്ജീകരിക്കുക](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [ക്ലയന്റ്-സൈഡ് ട്രേസിംഗ് (പ്രിവ്യൂ)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [തുടർച്ചയായതും ഷെഡ്യൂൾ ചെയ്തതുമായ മൂല്യനിർണ്ണയം (പ്രിവ്യൂ)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [ഏജന്റുകളെ നിരീക്ഷിക്കുന്ന ഡാഷ്‌ബോർഡ്](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## അടുത്ത ഘട്ടങ്ങൾ

- ഏജന്റിനെ മെച്ചപ്പെടുത്താൻ ഈ സിഗ്നലുകൾ ഉപയോഗിക്കുക [പാഠം 9](../../../lesson-9-agent-optimizer).
- മൂല്യനിർണ്ണയങ്ങളുടെ അടിസ്ഥാനത്തിൽ റിലീസുകൾ നിയന്ത്രിച്ച് സുരക്ഷിതമായി പുറത്തിറക്കുക [പാഠം 13](../../../lesson-13-agent-cicd).
- ആവർത്തിച്ചുള്ളതോ ഇവന്റ്-പ്രേരിതമോ ആയ റണ്ണുകൾ ഷെഡ്യൂൾ ചെയ്യുക [പാഠം 10: റൂട്ടീനുകൾ](../lesson-10-routines/README.md) (പ്രിവ്യൂ).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**അറിയിപ്പ്**:
ഈ രേഖ AI പരിഭാഷാ സേവനം [Co-op Translator](https://github.com/Azure/co-op-translator) ഉപയോഗിച്ച് പരിഭാഷപ്പെടുത്തിയതാണ്. ഞങ്ങൾ കൃത്യതയ്ക്കായി ശ്രമിക്കുന്നുവെങ്കിലും, ഓട്ടോമേറ്റഡ് പരിഭാഷകളിൽ പിഴവുകൾ അല്ലെങ്കിൽ തെറ്റായ വിവരങ്ങൾ ഉണ്ടാകാൻ സാധ്യതയുണ്ട്. അതിന്റെ സ്വാഭാവിക ഭാഷയിലുള്ള അസൽ രേഖയാണ് പ്രാമാണികമായ ഉറവിടമായി പരിഗണിക്കേണ്ടത്. നിർണായകമായ വിവരങ്ങൾക്ക്, പ്രൊഫഷണൽ മനുഷ്യ പരിഭാഷ ശുപാർശ ചെയ്യുന്നു. ഈ പരിഭാഷ ഉപയോഗിച്ച് ഉണ്ടാകുന്ന തെറ്റിദ്ധാരണകൾ അല്ലെങ്കിൽ തെറ്റായ വ്യാഖ്യാനങ്ങൾക്കായി ഞങ്ങൾ ഉത്തരവാദികളല്ല.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->