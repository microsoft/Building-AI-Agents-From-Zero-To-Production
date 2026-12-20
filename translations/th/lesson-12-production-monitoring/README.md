# บทเรียน 12: ตรวจสอบเอเจนต์ในสภาพแวดล้อมการใช้งานจริง (การติดตาม, KQL, การประเมินอย่างต่อเนื่อง)

> **สถานะ:** ตรวจสอบเมื่อ 10 ธันวาคม 2026 การติดตามฝั่งเซิร์ฟเวอร์พร้อมใช้งานทั่วไปแล้ว ส่วนการติดตามฝั่งไคลเอ็นต์
> การติดตาม, การประเมินอย่างต่อเนื่อง และ Evaluation Alerts อยู่ใน **(พรีวิว)**. ขั้นตอนที่ดำเนินการ
> กับโปรเจ็กต์ Microsoft Foundry ที่ใช้งานจริงระบุไว้ใน **สิ่งที่ตรวจสอบแล้ว**.

[บทเรียน 3](../lesson-3-agent-evals/README.md) สอนให้คุณประเมินเอเจนต์ก่อนเปิดใช้งาน และ
แนะนำการตรวจสอบการทำงาน บทเรียนนี้เกี่ยวกับ **หลังเปิดใช้งาน**: คุณจะทราบว่าผู้ใช้จริง
ได้รับประสบการณ์อย่างไร รวดเร็วเพียงใด มีค่าใช้จ่ายเท่าใด และคุณภาพเปลี่ยนแปลงไปหรือไม่ โดยไม่ต้องอ่านบันทึกด้วยตนเอง

## สิ่งที่คุณจะได้เรียนรู้

- เชื่อมต่อทรัพยากร **Application Insights** ที่ใช้พื้นที่ทำงานกับโปรเจ็กต์ Foundry เพื่อให้ทุกการเรียกใช้เอเจนต์สร้างการติดตาม
- เพิ่ม **การติดตามฝั่งไคลเอ็นต์** (พรีวิว) เพื่อให้โค้ดของคุณเองและการเรียกใช้เอเจนต์ใช้รหัสการติดตามเดียวกัน
- ค้นหาข้อมูลการวัดและส่งข้อมูลทางไกลด้วย **KQL**: การเรียกใช้ล่าสุด เปอร์เซ็นไทล์เวลาแฝง อัตราข้อผิดพลาด การใช้โทเค็น และค่าใช้จ่าย
- แนบ **กฎการประเมินอย่างต่อเนื่อง** (พรีวิว) เพื่อให้ระบบให้คะแนนตัวอย่างคำตอบจริงโดยอัตโนมัติ แล้วตรวจดูคะแนน
- ทำความเข้าใจว่า `azd ai agent monitor` ทำอะไร (เฉพาะเอเจนต์ที่โฮสต์เท่านั้น) และการแจ้งเตือนเกี่ยวข้องอย่างไร

## ข้อกำหนดเบื้องต้น

- ทำบทเรียน 1-3 เสร็จแล้ว และมีโปรเจ็กต์ Microsoft Foundry ที่มี `gpt-5.1` การปรับใช้; `az login` เสร็จแล้ว
- Python 3.12+ และ `pip install -r requirements.txt` ที่รากของที่เก็บโค้ด พร้อมทั้ง
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- สิทธิ์สร้างทรัพยากร Application Insights และพื้นที่ทำงาน Log Analytics, **Log Analytics Reader**
  สำหรับเรียกใช้คิวรี และ **Foundry User** สำหรับข้อมูลระบุตัวตนที่มีการจัดการของโปรเจ็กต์ (ซึ่งกฎการประเมินจำเป็นต้องใช้).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` และกรอกค่าตัวแทน

## 1. เชื่อมต่อ Application Insights กับโปรเจ็กต์

สร้างพื้นที่ทำงาน Log Analytics และทรัพยากร Application Insights ที่ใช้พื้นที่ทำงาน แล้วเชื่อมต่อเข้าด้วยกัน:
ในพอร์ทัล Foundry ให้เลือก **ดำเนินงาน > ผู้ดูแลระบบ** (หรือ **สร้าง > เอเจนต์ > การติดตาม**) และ **เชื่อมต่อ** ทรัพยากร
Application Insights จากนั้นการติดตามฝั่งเซิร์ฟเวอร์สำหรับเอเจนต์พรอมต์และเอเจนต์ที่โฮสต์จะไหลเข้ามาโดยอัตโนมัติ;
คุณไม่ต้องเพิ่มโค้ด

พอร์ทัลดำเนินการนี้ได้ด้วยการคลิกเพียงครั้งเดียว หากต้องการเขียนสคริปต์ ให้สร้างทรัพยากรด้วย `az`แล้วเพิ่มการเชื่อมต่อของโปรเจ็กต์
ประเภท `AppInsights` (การเชื่อมต่อนี้เป็นทรัพยากรลูกของโปรเจ็กต์ใน ARM):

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

ใส่สตริงการเชื่อมต่อใน `.env` เป็น `APPLICATIONINSIGHTS_CONNECTION_STRING` และใส่ ARM id ของคอมโพเนนต์เป็น
`APPINSIGHTS_RESOURCE_ID`การสร้างทรัพยากร App Insights ยังสร้างกฎการแจ้งเตือน *Failure Anomalies* smart-detector
ในกลุ่มทรัพยากรของคุณด้วย อย่าลืมกฎนี้ใน [ล้างข้อมูล](#clean-up).

## 2. สร้างเอเจนต์และส่งการติดตาม

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (การติดตามฝั่งไคลเอ็นต์, **พรีวิว**) กำหนดค่า Azure Monitor exporter ส่งคำถามสามข้อ
ผ่าน Responses endpoint ของโปรเจ็กต์ และพิมพ์ **รหัสการติดตาม**. คำขอต้องส่งผ่าน
endpoint ของโปรเจ็กต์พร้อมกับ `agent_reference`มิฉะนั้นการประเมินอย่างต่อเนื่องจะมองไม่เห็นคำขอเหล่านั้น
พรอมต์และคำตอบจะ **ไม่** ถูกบันทึก เว้นแต่คุณจะส่ง `--record-content`; ใช้ตัวเลือกนี้เฉพาะในระหว่างการพัฒนา
`--entra-auth` ส่งออกโดยใช้ข้อมูลระบุตัวตน Entra ของคุณแทนคีย์สตริงการเชื่อมต่อ (ไม่ได้ตรวจสอบในการใช้งานจริง).

ข้อมูลการวัดและส่งข้อมูลทางไกลจะปรากฏใน Application Insights หลังจากผ่านไปไม่กี่นาที รอสักครู่แล้วจึงเรียกใช้คิวรี ทันทีหลังจากที่คุณ
เชื่อมต่อ Application Insights บริการอาจใช้เวลาหลายนาทีก่อนเริ่มส่ง span ฝั่งเซิร์ฟเวอร์ไปที่นั่น:
ในการตรวจสอบกับระบบจริง การเรียกใช้สามครั้งแรกที่ส่งทันทีหลังเชื่อมต่อมีเพียง span ฝั่งไคลเอ็นต์ และ
การเรียกใช้ที่ส่งภายหลังมีทั้งสองแบบ หากไม่มี span ฝั่งเซิร์ฟเวอร์ ให้ส่งคำถามเพิ่มหลังจากรอสักครู่

## 3. ค้นหาข้อมูลการวัดและส่งข้อมูลทางไกลด้วย KQL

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

ราคาข้างต้นเป็นเพียงค่าตัวอย่าง ให้ใช้ตัวเลขปัจจุบันจากหน้าราคา Foundry
span ของเอเจนต์จะอยู่ในตาราง `dependencies` ฟิลด์ที่คิวรีใช้ ซึ่งพบทั้งหมดในการเรียกใช้จริง:

| ฟิลด์ใน `customDimensions` | ความหมาย |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | เอเจนต์และเวอร์ชันที่สร้าง span |
| `gen_ai.request.model`, `gen_ai.response.model` | โมเดลที่ร้องขอและโมเดลที่ตอบกลับ (คำตอบมีคำต่อท้ายเป็นวันที่) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | โทเค็นต่อการเรียกโมเดล ใน `chat` span |
| `gen_ai.conversation.id`, `gen_ai.response.id` | เชื่อมโยงการติดตามกับบทสนทนาหรือคำตอบ |

มีสองเรื่องที่อาจทำให้ประหลาดใจ:

- **การเรียกใช้แต่ละครั้งปรากฏสองครั้ง.** บริการสร้าง `invoke_agent <name>:<version>` และเมื่อใช้การติดตามฝั่งไคลเอ็นต์
  โปรเซสของคุณจะสร้าง `invoke_agent <name>`span ของบริการมี `gen_ai.agent.version`; ส่วนคิวรีการเรียกใช้ ปริมาณ และ
  ข้อผิดพลาดจะเลือกเฉพาะรายการนั้น เพื่อให้นับการเรียกใช้แต่ละครั้งเพียงครั้งเดียว
- **ชื่อโมเดลมีคำต่อท้ายเป็นวันที่** (ตัวอย่างเช่น `gpt-5.1-2025-11-13`)ดังนั้นให้จัดกลุ่มตามโมเดล ไม่ใช่ตามชื่อการปรับใช้

ผลที่สังเกตได้จากการเรียกใช้จริง (คำถาม 3 ข้อ): `chat` p50 ประมาณ 1.7 วินาที, บริการ `invoke_agent` p50 ประมาณ 2.5 วินาที และ
โทเค็นอินพุต 266 รายการ บวกเอาต์พุต 505 รายการ คิวรีข้อผิดพลาดไม่แสดงแถวใด เพราะไม่มีสิ่งใดล้มเหลว คิวรีข้อผิดพลาดจากการเรียกใช้เครื่องมือ
คิวรีข้อผิดพลาด (`execute_tool`) เขียนในลักษณะเดียวกัน แต่ **ไม่ได้ตรวจสอบในการใช้งานจริง**: เอเจนต์ตัวอย่างไม่มีเครื่องมือ

## 4. ให้คะแนนการรับส่งข้อมูลจริงด้วยการประเมินอย่างต่อเนื่อง (พรีวิว)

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

กฎจะทำงานกับ `responseCompleted`สุ่มตัวอย่างคำตอบเป็นเปอร์เซ็นต์ (`--sampling-rate`) และจำกัดค่าใช้จ่ายด้วย
`--max-hourly-runs` (ค่าเริ่มต้นของบริการคือ 100 การเรียกใช้ต่อชั่วโมง)คำตอบที่สุ่มตัวอย่างแต่ละรายการจะกลายเป็นการประเมินหนึ่ง
ครั้ง ซึ่งผู้ประเมินจะให้คะแนน (ค่าเริ่มต้น: ความเกี่ยวข้อง การทำตามงาน และความรุนแรง)ใช้สัดส่วนการสุ่มตัวอย่างต่ำกับ
การรับส่งข้อมูลจริง ส่วน `scheduled` ตัวแปร (`--interval-hours`, `--max-traces`) จะให้คะแนนการติดตามล่าสุดตามกำหนดเวลา โดยเป็น
**พรีวิว** และ **ไม่ได้ตรวจสอบในการใช้งานจริง**.

ผลจากระบบจริง: คำตอบสามรายการสร้างการประเมินที่เสร็จสมบูรณ์สามครั้ง คำขอที่ไม่เกี่ยวข้องกับหัวข้อซึ่งเอเจนต์ปฏิเสธอย่างถูกต้อง
ได้คะแนนความเกี่ยวข้อง 1.0 และไม่ผ่านเกณฑ์ นี่เป็นเครื่องเตือนใจให้อ่านข้อผิดพลาดก่อน
ลงมือแก้ไข เพราะการปฏิเสธอาจเป็นพฤติกรรมที่ถูกต้อง

**API ใด?** หลักสูตรนี้ใช้ `openai_client.evals.create` ร่วมกับ `project_client.evaluation_rules.create_or_update`
เพราะเป็นวิธีที่หน้า Learn เรื่องการประเมินอย่างต่อเนื่องระบุไว้ในปัจจุบัน OpenAI SDK แสดงข้อความ
`DeprecationWarning` ว่า Evals API เลิกใช้งานแล้ว และ Learn ไม่ได้กล่าวถึง API ดังกล่าว โปรดตรวจสอบหน้าเอกสารอีกครั้ง
ก่อนนำไปสร้างระบบ บทเรียนนี้จะไม่คาดเดาสิ่งที่จะมาแทน

## 5. ดูบันทึกการทำงานจริงด้วย `azd ai agent monitor`

สำหรับ **เอเจนต์ที่โฮสต์** เอเจนต์ (บทเรียน 4, 5 และ 8) คุณสามารถสตรีมบันทึกคอนเทนเนอร์ได้:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

วิธีนี้ใช้ไม่ได้กับเอเจนต์พรอมต์ในบทเรียนนี้ ตรวจสอบแฟล็กกับ `azd ai agent monitor
--help` (azd agents 1.3.1) แต่คำสั่งนี้ **ไม่ได้ตรวจสอบในการใช้งานจริง**.

## 6. การแจ้งเตือนและแดชบอร์ด (ขั้นตอนถัดไป)

ไม่ได้ตรวจสอบในการใช้งานจริง ยกเว้นการสร้าง Application Insights ซึ่งจะสร้างกฎการแจ้งเตือน *Failure Anomalies* ด้วย
แท็บ **สร้าง > เอเจนต์ > ตรวจสอบ** ใน Foundry แสดงการประเมินที่เกิดซ้ำ การทดสอบเจาะระบบตามกำหนดเวลา (พรีวิว)
และ Evaluation Alerts (พรีวิว)กฎการแจ้งเตือน Azure Monitor ที่ใช้ KQL ของคุณเอง (เช่น อัตราข้อผิดพลาดสูงกว่า
เกณฑ์ที่กำหนด) เป็นขั้นตอนถัดไป โดยสร้างจากคิวรีใน `kql_queries.py`.

## สิ่งที่ตรวจสอบแล้ว

ตรวจสอบเมื่อ 10 ธันวาคม 2026 ด้วย azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 และ openai 3.63.0 กับโปรเจ็กต์ที่ใช้งานจริง:
การสร้างทรัพยากร การเชื่อมต่อโปรเจ็กต์ `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` และ `errors` โดยใช้ตัวกรองสุดท้ายบน `gen_ai.agent.version`ตรวจสอบ
เทียบกับจำนวนดิบของ span ทั้งสองประเภท; `trace`, `latency` และ `tokens` ในการเรียกใช้ก่อนหน้านี้),
`create_evaluation_rule.py` (ตัวประเมิน, continuous, list, results, pause, resume, delete) และการล้างข้อมูล
คิวรี `errors` ไม่แสดงแถวใดเพราะไม่มีสิ่งใดล้มเหลว จึงไม่ได้ทดสอบเส้นทางข้อผิดพลาดในการใช้งานจริง
**ไม่ได้ตรวจสอบในการใช้งานจริง:** กฎตามกำหนดเวลา, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
คิวรีข้อผิดพลาดจากการเรียกใช้เครื่องมือ กฎการแจ้งเตือน และมุมมองในพอร์ทัล การทดสอบออฟไลน์ใน
`tests/test_production_monitoring.py` ไม่ต้องใช้เครือข่าย

## ล้างข้อมูล

ลบตามลำดับนี้ ลบกฎตามกำหนดเวลาก่อนเพื่อหยุดการเรียกเก็บเงิน:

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

## การแก้ไขปัญหา

| อาการ | วิธีแก้ไข |
|---|---|
| คิวรีไม่แสดงแถวใด | รอสักครู่หลังการเรียกใช้ ตรวจสอบช่วงเวลาและ `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | เครื่องทำงานช้า; ตั้งค่า `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| การประเมินสิ้นสุดลงโดยล้มเหลว | เรียกใช้เอเจนต์ผ่าน Responses endpoint ของโปรเจ็กต์พร้อมกับ `agent_reference`. |
| ถูกปฏิเสธกฎการประเมิน | มอบสิทธิ์ให้ข้อมูลระบุตัวตนที่มีการจัดการของโปรเจ็กต์เป็น **Foundry User** บนทรัพยากร Foundry |
| ไม่ได้รับอนุญาตให้เรียกใช้คิวรี | เพิ่ม **Log Analytics Reader** (และ Privileged Monitoring Data Reader สำหรับตารางที่มีการป้องกัน). |
| ได้รับ HTTP 429 จาก API คิวรี | ตัวช่วยจะรอแล้วลองใหม่ ลดช่วงเวลาลง |
| จำนวนดูเหมือนเพิ่มเป็นสองเท่า | คุณกำลังนับทั้ง span ฝั่งไคลเอ็นต์และฝั่งเซิร์ฟเวอร์ ให้กรองด้วย `gen_ai.agent.version`. |

## แหล่งข้อมูล

- [ตั้งค่าการติดตามสำหรับเอเจนต์ Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [การติดตามฝั่งไคลเอ็นต์ (พรีวิว)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [การประเมินอย่างต่อเนื่องและตามกำหนดเวลา (พรีวิว)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [แดชบอร์ดตรวจสอบเอเจนต์](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## ขั้นตอนถัดไป

- ใช้สัญญาณเหล่านี้เพื่อปรับปรุงเอเจนต์ใน [บทเรียน 9](../../../lesson-9-agent-optimizer).
- กำหนดเงื่อนไขการเผยแพร่ด้วยการประเมิน และเผยแพร่อย่างปลอดภัยใน [บทเรียน 13](../../../lesson-13-agent-cicd).
- กำหนดเวลาการเรียกใช้ซ้ำหรือเรียกใช้ตามเหตุการณ์ด้วย [บทเรียน 10: กิจวัตร](../lesson-10-routines/README.md) (พรีวิว).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->