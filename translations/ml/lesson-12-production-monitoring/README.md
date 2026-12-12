# പാഠം 12: പ്രൊഡക്ഷനിലെ ഏജന്റുകളെ നിരീക്ഷിക്കുക (ട്രേസിംഗ്, KQL, തുടർച്ചയായ മൂല്യനിർണ്ണയം)

> **നില:** 2026 ഡിസംബർ 10-ന് പരിശോധിച്ചു. സെർവർ-സൈഡ് ട്രേസിംഗ് പൊതുവായി ലഭ്യമാണ്; ക്ലയന്റ്-സൈഡ്
> ട്രേസിംഗ്, തുടർച്ചയായ മൂല്യനിർണ്ണയം, മൂല്യനിർണ്ണയ അലേർട്ടുകൾ എന്നിവ **(പ്രിവ്യൂ)**. നടപ്പാക്കിയ ഘട്ടങ്ങൾ
> സജീവമായ Microsoft Foundry പ്രോജക്റ്റിനെതിരെ പ്രവർത്തിപ്പിച്ചവ **പരിശോധിച്ച കാര്യങ്ങൾ**.

[പാഠം 3](../lesson-3-agent-evals/README.md) ലോഞ്ചിന് മുമ്പ് ഒരു ഏജന്റിനെ എങ്ങനെ മൂല്യനിർണ്ണയം ചെയ്യാമെന്നും
നിരീക്ഷണക്ഷമത അവതരിപ്പിക്കുകയും ചെയ്തു. ഈ പാഠം **ലോഞ്ചിന് ശേഷം**: യഥാർത്ഥ ഉപയോക്താക്കൾ എന്താണ്
അനുഭവിക്കുന്നതെന്നും, അത് എത്ര വേഗത്തിലും എത്ര ചെലവിലുമാണെന്നും, ലോഗുകൾ കൈകൊണ്ട് വായിക്കാതെ ഗുണനിലവാരം മാറുന്നുണ്ടോയെന്നും കണ്ടെത്തുന്നതിനെക്കുറിച്ചാണ്.

## നിങ്ങൾ പഠിക്കുന്നത്

- പ്രോജക്റ്റിലേക്ക് ഒരു വർക്ക്‌സ്‌പേസ്-അധിഷ്ഠിത **Application Insights** വിഭവം ബന്ധിപ്പിക്കുക; അങ്ങനെ ഓരോ ഏജന്റ് റണ്ണും ട്രേസുകൾ സൃഷ്ടിക്കും.
- ചേർക്കുക **ക്ലയന്റ്-സൈഡ് ട്രേസിംഗ്** (പ്രിവ്യൂ) അങ്ങനെ നിങ്ങളുടെ സ്വന്തം കോഡും ഏജന്റ് റണ്ണും ഒരേ ട്രേസ് ഐഡി പങ്കിടും.
- ടെലിമെട്രി അന്വേഷിക്കാൻ **KQL**: സമീപകാല റണ്ണുകൾ, ലേറ്റൻസി പെർസെന്റൈലുകൾ, പിശക് നിരക്ക്, ടോക്കൺ ഉപയോഗം, ചെലവ് എന്നിവ.
- ഒരു **തുടർച്ചയായ മൂല്യനിർണ്ണയ നിയമം** (പ്രിവ്യൂ) ചേർക്കുക; അങ്ങനെ തത്സമയ പ്രതികരണങ്ങളുടെ ഒരു സാമ്പിൾ സ്വയമേവ സ്കോർ ചെയ്യപ്പെടും; തുടർന്ന് സ്കോറുകൾ വായിക്കുക.
- എന്താണ് `azd ai agent monitor` ചെയ്യുന്നതെന്നും (ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകൾക്ക് മാത്രം) അലേർട്ടുകൾ എവിടെയാണ് വരുന്നതെന്നും അറിയുക.

## മുൻവ്യവസ്ഥകൾ

- പാഠങ്ങൾ 1–3 പൂർത്തിയായി; ഒരു Microsoft Foundry പ്രോജക്റ്റും ഒരു `gpt-5.1` ഡിപ്ലോയ്‌മെന്റും; `az login` പൂർത്തിയായി.
- Python 3.12+ ഉം `pip install -r requirements.txt` റിപ്പോസിറ്ററിയുടെ റൂട്ട് ഡയറക്ടറിയിൽ, കൂടാതെ
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights വിഭവവും Log Analytics വർക്ക്‌സ്‌പെയ്‌സും സൃഷ്ടിക്കാനുള്ള അനുമതികൾ, **Log Analytics Reader**
  അവയിൽ അന്വേഷണങ്ങൾ നടത്താൻ, കൂടാതെ **Foundry User** പ്രോജക്റ്റിന്റെ മാനേജ്ഡ് ഐഡന്റിറ്റിക്ക് (മൂല്യനിർണ്ണയ നിയമങ്ങൾക്ക് ആവശ്യമുള്ളത്).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` പ്ലെയ്‌സ്‌ഹോൾഡറുകൾ പൂരിപ്പിക്കുക.

## 1. Application Insights പ്രോജക്റ്റുമായി ബന്ധിപ്പിക്കുക

ഒരു Log Analytics വർക്ക്‌സ്‌പെയ്‌സും വർക്ക്‌സ്‌പെയ്‌സ്-അധിഷ്ഠിത Application Insights വിഭവവും സൃഷ്ടിച്ച്, തുടർന്ന് അവ ബന്ധിപ്പിക്കുക:
Foundry പോർട്ടലിൽ തിരഞ്ഞെടുക്കുക **പ്രവർത്തനം > അഡ്മിൻ** (അല്ലെങ്കിൽ **നിർമ്മിക്കുക > ഏജന്റുകൾ > ട്രേസുകൾ**) എന്നിവിടങ്ങളിൽ **ബന്ധിപ്പിക്കുക** ഒരു
Application Insights വിഭവം. തുടർന്ന് പ്രോംപ്റ്റ് ഏജന്റുകളുടെയും ഹോസ്റ്റ് ചെയ്ത ഏജന്റുകളുടെയും സെർവർ-സൈഡ് ട്രേസുകൾ സ്വയമേവ അതിലേക്ക് ഒഴുകും;
നിങ്ങൾ കോഡ് ചേർക്കേണ്ടതില്ല.

പോർട്ടലിൽ ഇത് ഒറ്റ ക്ലിക്കിൽ ചെയ്യാം. സ്ക്രിപ്റ്റ് ഉപയോഗിച്ച് ചെയ്യാൻ, വിഭവങ്ങൾ സൃഷ്ടിക്കാൻ `az`ഉപയോഗിക്കുക; തുടർന്ന് ഒരു പ്രോജക്റ്റ്
വിഭാഗത്തിലുള്ള കണക്ഷൻ `AppInsights` (കണക്ഷൻ ARM-ൽ പ്രോജക്റ്റിന്റെ ചൈൽഡാണ്):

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

കണക്ഷൻ സ്ട്രിംഗ് ഇവിടെ നൽകുക `.env` ഇതുപോലെ `APPLICATIONINSIGHTS_CONNECTION_STRING` ഘടകത്തിന്റെ ARM ഐഡി ഇതുപോലെയും
`APPINSIGHTS_RESOURCE_ID`ആയും നൽകുക. App Insights വിഭവം സൃഷ്ടിക്കുമ്പോൾ നിങ്ങളുടെ റിസോഴ്‌സ് ഗ്രൂപ്പിൽ ഒരു *Failure Anomalies* സ്മാർട്ട്-ഡിറ്റക്ടർ
അലേർട്ട് നിയമവും സൃഷ്ടിക്കപ്പെടും; അത് ഇവിടെ [വൃത്തിയാക്കുക](#clean-up).

## 2. ഏജന്റ് സൃഷ്ടിച്ച് ട്രേസുകൾ പുറത്തുവിടുക

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (ക്ലയന്റ്-സൈഡ് ട്രേസിംഗ്, **പ്രിവ്യൂ**) Azure Monitor എക്സ്പോർട്ടർ ക്രമീകരിക്കുകയും, മൂന്ന്
ചോദ്യങ്ങൾ പ്രോജക്റ്റിന്റെ Responses എൻഡ്‌പോയിന്റ് വഴി ചോദിക്കുകയും ഒരു **ട്രേസ് ഐഡി**. അച്ചടിക്കുകയും ചെയ്യുന്നു. അഭ്യർത്ഥനകൾ
ഒരു `agent_reference`ഉള്ള പ്രോജക്റ്റ് എൻഡ്‌പോയിന്റ് വഴിയായിരിക്കണം; അല്ലെങ്കിൽ തുടർച്ചയായ മൂല്യനിർണ്ണയത്തിന് അവ കാണാനാകില്ല.
പ്രോംപ്റ്റുകളും ഉത്തരങ്ങളും **ഇല്ല** നിങ്ങൾ `--record-content`നൽകാത്തപക്ഷം രേഖപ്പെടുത്തില്ല; വികസന ഘട്ടത്തിൽ മാത്രം അത് ഉപയോഗിക്കുക.
`--entra-auth` കണക്ഷൻ സ്ട്രിംഗ് കീയ്ക്ക് പകരം നിങ്ങളുടെ Entra ഐഡന്റിറ്റി ഉപയോഗിച്ച് എക്സ്പോർട്ട് ചെയ്യുന്നു (തത്സമയം പരിശോധിച്ചിട്ടില്ല).

ടെലിമെട്രി Application Insights-ൽ പ്രത്യക്ഷപ്പെടാൻ കുറച്ച് മിനിറ്റെടുക്കും. ഒരിക്കൽ കാത്തിരുന്ന ശേഷം അന്വേഷണം നടത്തുക. Application Insights
ബന്ധിപ്പിച്ച ഉടൻ, സെർവർ-സൈഡ് സ്പാനുകൾ അതിലേക്ക് റൂട്ട് ചെയ്യാൻ സേവനത്തിന് കുറച്ച് മിനിറ്റുകൾ എടുത്തേക്കാം:
തത്സമയ പരിശോധനയിൽ, ബന്ധിപ്പിച്ച ഉടൻ അയച്ച ആദ്യ മൂന്ന് റണ്ണുകളിൽ ക്ലയന്റ്-സൈഡ് സ്പാനുകൾ മാത്രമാണ് ഉണ്ടായിരുന്നത്;
പിന്നീട് അയച്ച റണ്ണുകളിൽ രണ്ടുതരവും ഉണ്ടായിരുന്നു. സെർവർ-സൈഡ് സ്പാനുകൾ ഇല്ലെങ്കിൽ, അൽപ്പസമയം കാത്തിരുന്ന് കൂടുതൽ ചോദ്യങ്ങൾ അയയ്ക്കുക.

## 3. KQL ഉപയോഗിച്ച് ടെലിമെട്രി അന്വേഷിക്കുക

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

മുകളിലെ വിലകൾ മാതൃകയ്ക്കുള്ളവയാണ്; നിലവിലെ കണക്കുകൾ Foundry വിലനിർണ്ണയ പേജിൽ നിന്ന് ഉപയോഗിക്കുക.
ഏജന്റ് സ്പാനുകൾ `dependencies` പട്ടികയിൽ എത്തുന്നു. അന്വേഷണങ്ങൾ ഉപയോഗിക്കുന്ന ഫീൽഡുകൾ തത്സമയ റണ്ണിൽ നിരീക്ഷിച്ചതാണ്:

| ഫീൽഡ് `customDimensions` | അർത്ഥം |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | ഏത് ഏജന്റും പതിപ്പുമാണ് സ്പാൻ സൃഷ്ടിച്ചതെന്ന് |
| `gen_ai.request.model`, `gen_ai.response.model` | അഭ്യർത്ഥിച്ച മോഡലും മറുപടി നൽകിയ മോഡലും (പ്രതികരണത്തിൽ തീയതി സൂചികയുണ്ട്) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | ഓരോ മോഡൽ കോളിലുമുള്ള ടോക്കണുകൾ, `chat` സ്പാനുകളിൽ |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ഒരു ട്രേസ് ഒരു സംഭാഷണത്തിലേക്കോ പ്രതികരണത്തിലേക്കോ ബന്ധിപ്പിക്കുക |

ആളുകളെ അമ്പരപ്പിക്കുന്ന രണ്ട് കാര്യങ്ങൾ:

- **ഓരോ റണ്ണും രണ്ടുതവണ പ്രത്യക്ഷപ്പെടുന്നു..** സേവനം പുറപ്പെടുവിക്കുന്നത് `invoke_agent <name>:<version>` ക്ലയന്റ്-സൈഡ് ട്രേസിംഗ് ഉപയോഗിക്കുമ്പോൾ
  നിങ്ങളുടെ പ്രോസസും പുറപ്പെടുവിക്കുന്നത് `invoke_agent <name>`ആണ്. സേവന സ്പാനിൽ `gen_ai.agent.version`ഉണ്ട്; ഓരോ റണ്ണും ഒരിക്കൽ മാത്രം എണ്ണുന്നതിനായി റൺ, വോള്യം,
  പിശക് അന്വേഷണങ്ങൾ എന്നിവ അതിൽ മാത്രം ഉൾക്കൊള്ളുന്നു.
- **മോഡൽ പേരുകളിൽ തീയതി സൂചികയുണ്ട്** (ഉദാഹരണത്തിന് `gpt-5.1-2025-11-13`); അതിനാൽ ഡിപ്ലോയ്‌മെന്റ് പേരിനുപകരം മോഡൽ പ്രകാരം ഗ്രൂപ്പുചെയ്യുക.

തത്സമയ റണ്ണിൽ നിരീക്ഷിച്ചത് (3 ചോദ്യങ്ങൾ): `chat` p50 ഏകദേശം 1.7 സെ., സേവനത്തിന്റെ `invoke_agent` p50 ഏകദേശം 2.5 സെ., കൂടാതെ
266 ഇൻപുട്ട് ടോക്കണുകളും 505 ഔട്ട്പുട്ട് ടോക്കണുകളും. ഒന്നും പരാജയപ്പെടാത്തതിനാൽ പിശക് അന്വേഷണത്തിൽ വരികളൊന്നും ലഭിച്ചില്ല. ടൂൾ-കോൾ
പരാജയ അന്വേഷണങ്ങൾ (`execute_tool`) ഇതേ രീതിയിലാണ് എഴുതിയിരിക്കുന്നത്, പക്ഷേ **തത്സമയം പരിശോധിച്ചിട്ടില്ല**: ഡെമോ ഏജന്റിന് ടൂളുകളില്ല.

## 4. തുടർച്ചയായ മൂല്യനിർണ്ണയം ഉപയോഗിച്ച് തത്സമയ ട്രാഫിക്കിന് സ്കോർ നൽകുക (പ്രിവ്യൂ)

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

നിയമം പ്രവർത്തിക്കുന്നത് `responseCompleted`സാമ്പിൾ എടുക്കുന്നത് പ്രതികരണങ്ങളുടെ ഒരു ശതമാനമാണ് (`--sampling-rate`) കൂടാതെ ചെലവ് നിയന്ത്രിക്കുന്നത്
`--max-hourly-runs` (സേവനത്തിന്റെ ഡിഫോൾട്ട് ഒരു മണിക്കൂറിൽ 100 റണ്ണുകളാണ്). ഓരോ സാമ്പിൾ പ്രതികരണവും ഒരു മൂല്യനിർണ്ണയ
റണ്ണായി മാറുന്നു; മൂല്യനിർണ്ണയക്കാർ അതിന് സ്കോർ നൽകുന്നു (ഡിഫോൾട്ട്: പ്രസക്തി, ടാസ്‌ക് പാലനം, അക്രമം). യഥാർത്ഥ
ട്രാഫിക്കിൽ കുറഞ്ഞ സാമ്പിൾ നിരക്ക് ഉപയോഗിക്കുക. ഒരു `scheduled` വേരിയന്റ് (`--interval-hours`, `--max-traces`) സമീപകാല ട്രേസുകൾ നിശ്ചിത ഇടവേളയിൽ സ്കോർ ചെയ്യുന്നു; ഇത്
**പ്രിവ്യൂവിലാണ്** കൂടാതെ **തത്സമയം പരിശോധിച്ചിട്ടില്ല**.

തത്സമയ ഫലം: മൂന്ന് പ്രതികരണങ്ങൾ മൂന്ന് പൂർത്തിയായ റണ്ണുകൾ സൃഷ്ടിച്ചു. ഏജന്റ് ശരിയായി
നിരസിച്ച വിഷയാതീത അഭ്യർത്ഥനയ്ക്ക് പ്രസക്തിയിൽ 1.0 സ്കോർ ലഭിക്കുകയും ആ പരിധിയിൽ പരാജയപ്പെടുകയും ചെയ്തു. പരാജയങ്ങളിൽ പ്രവർത്തിക്കുന്നതിന് മുമ്പ് അവ വായിക്കണമെന്ന ഓർമ്മപ്പെടുത്തലാണിത്:
നിരസിക്കുന്നത് ശരിയായ പെരുമാറ്റമായിരിക്കാം.

**ഏത് API??** കോഴ്‌സ് ഉപയോഗിക്കുന്നത് `openai_client.evals.create` കൂടാതെ `project_client.evaluation_rules.create_or_update`
ആണ്; കാരണം ഇന്ന് Learn-ന്റെ തുടർച്ചയായ മൂല്യനിർണ്ണയ പേജ് രേഖപ്പെടുത്തുന്നത് അതാണ്. OpenAI SDK, Evals API ഒഴിവാക്കിയതായി ഒരു
`DeprecationWarning` സന്ദേശം കാണിക്കുന്നു; Learn അതിനെക്കുറിച്ച് പറയുന്നുമില്ല. ഈ പാഠം പകരം എന്ത് ഉപയോഗിക്കണമെന്ന് ഊഹിക്കുന്നില്ല; അതിനാൽ ഇതിനെ അടിസ്ഥാനമാക്കി നിർമ്മിക്കുന്നതിന്
മുമ്പ് പേജ് വീണ്ടും പരിശോധിക്കുക.

## 5. തത്സമയ ലോഗുകൾ നിരീക്ഷിക്കുക `azd ai agent monitor`

ഒരു **ഹോസ്റ്റ് ചെയ്ത** ഏജന്റിനായി (പാഠങ്ങൾ 4, 5, 8) കണ്ടെയ്‌നർ ലോഗുകൾ സ്ട്രീം ചെയ്യാം:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

ഈ പാഠത്തിലെ പ്രോംപ്റ്റ് ഏജന്റിന് ഇത് പ്രവർത്തിക്കില്ല. ഫ്ലാഗുകൾ `azd ai agent monitor
--help` (azd agents 1.3.1) ഉപയോഗിച്ച് പരിശോധിച്ചെങ്കിലും കമാൻഡ് **тэсвэл?**.

## 6. അലേർട്ടുകളും ഡാഷ്‌ബോർഡും (അടുത്തതായി എവിടേക്ക്)

തത്സമയം പരിശോധിച്ചിട്ടില്ല; Application Insights സൃഷ്ടിക്കുമ്പോൾ ഒരു *Failure Anomalies* അലേർട്ട് നിയമവും സൃഷ്ടിക്കപ്പെടുന്നു എന്നത് ഒഴികെ.
Foundry-യിലെ **നിർമ്മിക്കുക > ഏജന്റുകൾ > നിരീക്ഷണം** ടാബിൽ ആവർത്തിച്ചുള്ള മൂല്യനിർണ്ണയങ്ങളും ഷെഡ്യൂൾ ചെയ്ത റെഡ് ടീമ്മിംഗും കാണാം (പ്രിവ്യൂ)
കൂടാതെ മൂല്യനിർണ്ണയ അലേർട്ടുകളും (പ്രിവ്യൂ). നിങ്ങളുടെ സ്വന്തം KQL അടിസ്ഥാനമാക്കിയുള്ള Azure Monitor അലേർട്ട് നിയമങ്ങൾ (ഉദാഹരണത്തിന്, പിശക് നിരക്ക്
ഒരു പരിധിക്ക് മുകളിൽ) എന്നത് അടുത്ത ഘട്ടമാണ്; അവ നിർമ്മിക്കാൻ `kql_queries.py`.

## പരിശോധിച്ച കാര്യങ്ങൾ

2026 ഡിസംബർ 10-ന് azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0, openai 3.63.0 എന്നിവ ഉപയോഗിച്ച് ഒരു സജീവ പ്രോജക്റ്റിൽ സാധൂകരിച്ചത്:
വിഭവങ്ങൾ സൃഷ്ടിക്കൽ, പ്രോജക്റ്റ് കണക്ഷൻ, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` എന്നിവയും `errors` അവസാന ഫിൽട്ടർ `gen_ai.agent.version`ൽ, പരിശോധിച്ചത്
രണ്ട് സ്പാൻ തരങ്ങളുടെയും അസംസ്‌കൃത എണ്ണവുമായി താരതമ്യം ചെയ്ത്; `trace`, `latency` കൂടാതെ `tokens` മുൻ റണ്ണിൽ),
`create_evaluation_rule.py` (മൂല്യനിർണ്ണയക്കാർ, തുടർച്ചയായത്, ലിസ്റ്റ്, ഫലങ്ങൾ, താൽക്കാലികമായി നിർത്തുക, പുനരാരംഭിക്കുക, ഇല്ലാതാക്കുക) എന്നിവയും ക്ലീൻഅപ്പും.
ആ `errors` അന്വേഷണം ഒന്നും പരാജയപ്പെടാത്തതിനാൽ വരികളൊന്നും നൽകിയില്ല; അതിനാൽ അതിന്റെ പരാജയ പാത തത്സമയം പരീക്ഷിച്ചിട്ടില്ല.
**തത്സമയം പരിശോധിച്ചിട്ടില്ല:** ഷെഡ്യൂൾ ചെയ്ത നിയമം, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
ടൂൾ-കോൾ പരാജയ അന്വേഷണങ്ങൾ, അലേർട്ട് നിയമങ്ങൾ, പോർട്ടൽ കാഴ്ചകൾ എന്നിവ. ഇതിലെ ഓഫ്‌ലൈൻ പരിശോധനകൾക്ക്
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

## പ്രശ്നപരിഹാരം

| ലക്ഷണം | പരിഹാരം |
|---|---|
| അന്വേഷണങ്ങളിൽ വരികളൊന്നുമില്ല | റണ്ണിന് ശേഷം കുറച്ച് മിനിറ്റ് കാത്തിരിക്കുക; സമയ പരിധിയും `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | ഉറപ്പാക്കുക. മെഷീൻ മന്ദഗതിയിലാണെങ്കിൽ, സജ്ജമാക്കുക `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| മൂല്യനിർണ്ണയ റണ്ണുകൾ പരാജയപ്പെടുന്നു | ഒരു `agent_reference`. |
| ഉള്ള പ്രോജക്റ്റ് Responses എൻഡ്‌പോയിന്റ് വഴി ഏജന്റിനെ വിളിക്കുക. | മൂല്യനിർണ്ണയ നിയമം നിരസിക്കപ്പെടുന്നു **പ്രോജക്റ്റ് മാനേജ്ഡ് ഐഡന്റിറ്റിക്ക്** Foundry വിഭവത്തിൽ Foundry User റോൾ നൽകുക. |
| അന്വേഷണത്തിന് അനുമതിയില്ല | ചേർക്കുക **Log Analytics Reader** (കൂടാതെ സംരക്ഷിത പട്ടികകൾക്കായി Privileged Monitoring Data Reader നൽകുക). |
| അന്വേഷണ API-യിൽ നിന്ന് HTTP 429 | ഹെൽപ്പർ കാത്തിരുന്ന് വീണ്ടും ശ്രമിക്കുന്നു; സമയ പരിധി കുറയ്ക്കുക. |
| എണ്ണങ്ങൾ ഇരട്ടിയായി കാണുന്നു | നിങ്ങൾ ക്ലയന്റ്, സേവന സ്പാനുകൾ രണ്ടും എണ്ണുകയാണ്; ഫിൽട്ടർ ചെയ്യുക `gen_ai.agent.version`. |

## ഉറവിടങ്ങൾ

- [Foundry ഏജന്റുകൾക്കായി ട്രേസിംഗ് സജ്ജമാക്കുക](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [ക്ലയന്റ്-സൈഡ് ട്രേസിംഗ് (പ്രിവ്യൂ)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [തുടർച്ചയായതും ഷെഡ്യൂൾ ചെയ്തതുമായ മൂല്യനിർണ്ണയം (പ്രിവ്യൂ)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [ഏജന്റുകൾ നിരീക്ഷിക്കുന്ന ഡാഷ്‌ബോർഡ്](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## അടുത്ത ഘട്ടങ്ങൾ

- ഏജന്റിനെ മെച്ചപ്പെടുത്താൻ ഈ സൂചനകൾ ഉപയോഗിക്കുക [പാഠം 9](../../../lesson-9-agent-optimizer).
- മൂല്യനിർണ്ണയങ്ങളെ അടിസ്ഥാനമാക്കി റിലീസുകൾ നിയന്ത്രിച്ച് സുരക്ഷിതമായി ഷിപ്പ് ചെയ്യുക [പാഠം 13](../../../lesson-13-agent-cicd).
- ആവർത്തിച്ചുള്ളതോ ഇവന്റ്-പ്രേരിതമോ ആയ റണ്ണുകൾ ഷെഡ്യൂൾ ചെയ്യുക [പാഠം 10: റൂട്ടീനുകൾ](../lesson-10-routines/README.md) (പ്രിവ്യൂ).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**അറിയിപ്പ്**:
ഈ രേഖ AI പരിഭാഷാ സേവനം [Co-op Translator](https://github.com/Azure/co-op-translator) ഉപയോഗിച്ച് പരിഭാഷപ്പെടുത്തിയതാണ്. ഞങ്ങൾ കൃത്യതയ്ക്കായി ശ്രമിക്കുന്നുവെങ്കിലും, ഓട്ടോമേറ്റഡ് പരിഭാഷകളിൽ പിഴവുകൾ അല്ലെങ്കിൽ തെറ്റായ വിവരങ്ങൾ ഉണ്ടാകാൻ സാധ്യതയുണ്ട്. അതിന്റെ സ്വാഭാവിക ഭാഷയിലുള്ള അസൽ രേഖയാണ് പ്രാമാണികമായ ഉറവിടമായി പരിഗണിക്കേണ്ടത്. നിർണായകമായ വിവരങ്ങൾക്ക്, പ്രൊഫഷണൽ മനുഷ്യ പരിഭാഷ ശുപാർശ ചെയ്യുന്നു. ഈ പരിഭാഷ ഉപയോഗിച്ച് ഉണ്ടാകുന്ന തെറ്റിദ്ധാരണകൾ അല്ലെങ്കിൽ തെറ്റായ വ്യാഖ്യാനങ്ങൾക്കായി ഞങ്ങൾ ഉത്തരവാദികളല്ല.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->