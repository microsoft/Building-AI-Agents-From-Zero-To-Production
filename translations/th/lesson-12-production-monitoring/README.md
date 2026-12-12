# บทเรียน 12: ตรวจสอบเอเจนต์ในสภาพแวดล้อมจริง (การติดตาม, KQL, การประเมินอย่างต่อเนื่อง)

> **สถานะ:** ตรวจสอบเมื่อวันที่ 10 ธันวาคม 2026 การติดตามฝั่งเซิร์ฟเวอร์พร้อมใช้งานทั่วไปแล้ว ส่วนการติดตามฝั่งไคลเอ็นต์
> การติดตาม, การประเมินอย่างต่อเนื่อง และ Evaluation Alerts อยู่ใน **(พรีวิว)**. ขั้นตอนที่ดำเนินการ
> กับโปรเจกต์ Microsoft Foundry จริงแสดงไว้ใน **สิ่งที่ตรวจสอบแล้ว**.

[บทเรียน 3](../lesson-3-agent-evals/README.md) สอนให้คุณประเมินเอเจนต์ก่อนเปิดใช้งาน และ
แนะนำการสังเกตการณ์ บทเรียนนี้เกี่ยวกับ **หลังเปิดใช้งาน**: คุณจะได้ทราบว่าผู้ใช้จริง
ได้รับประสบการณ์อย่างไร ใช้เวลานานและมีค่าใช้จ่ายเท่าใด รวมถึงคุณภาพลดลงหรือไม่ โดยไม่ต้องอ่านบันทึกด้วยตนเอง

## สิ่งที่คุณจะได้เรียนรู้

- เชื่อมต่อทรัพยากร **Application Insights** แบบใช้พื้นที่ทำงานเข้ากับโปรเจกต์ Foundry เพื่อให้ทุกการทำงานของเอเจนต์สร้างร่องรอยการติดตาม
- เพิ่ม **การติดตามฝั่งไคลเอ็นต์** (พรีวิว) เพื่อให้โค้ดของคุณและการทำงานของเอเจนต์ใช้ ID การติดตามเดียวกัน
- สืบค้นข้อมูลการวัดและส่งข้อมูลทางไกลด้วย **KQL**: การทำงานล่าสุด เปอร์เซ็นไทล์ของเวลาแฝง อัตราข้อผิดพลาด การใช้โทเค็น และค่าใช้จ่าย
- แนบ **กฎการประเมินอย่างต่อเนื่อง** (พรีวิว) เพื่อให้ระบบให้คะแนนตัวอย่างคำตอบจริงโดยอัตโนมัติ แล้วอ่านคะแนนเหล่านั้น
- ทำความเข้าใจว่า `azd ai agent monitor` ทำอะไร (เฉพาะเอเจนต์ที่โฮสต์เท่านั้น) และการแจ้งเตือนมีบทบาทอย่างไร

## ข้อกำหนดเบื้องต้น

- ทำบทเรียน 1-3 เสร็จแล้ว มีโปรเจกต์ Microsoft Foundry ที่มี `gpt-5.1` การปรับใช้ และ `az login` ทำเสร็จแล้ว
- Python 3.12 ขึ้นไป และ `pip install -r requirements.txt` ที่รากของที่เก็บ พร้อมทั้ง
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- สิทธิ์ในการสร้างทรัพยากร Application Insights และพื้นที่ทำงาน Log Analytics, **Log Analytics Reader**
  บนทรัพยากรเหล่านั้นเพื่อเรียกใช้คิวรี และ **Foundry User** สำหรับข้อมูลระบุตัวตนที่มีการจัดการของโปรเจกต์ (ซึ่งกฎการประเมินจำเป็นต้องใช้).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` และกรอกค่าตัวยึดตำแหน่ง

## 1. เชื่อมต่อ Application Insights กับโปรเจกต์

สร้างพื้นที่ทำงาน Log Analytics และทรัพยากร Application Insights แบบใช้พื้นที่ทำงาน จากนั้นเชื่อมต่อเข้าด้วยกัน:
ในพอร์ทัล Foundry ให้เลือก **Operate > Admin** (หรือ **Build > Agents > Traces**) แล้วเลือก **Connect** ทรัพยากร
Application Insights จากนั้นร่องรอยฝั่งเซิร์ฟเวอร์สำหรับเอเจนต์พรอมป์ต์และเอเจนต์ที่โฮสต์จะถูกส่งไปโดยอัตโนมัติ
คุณไม่ต้องเพิ่มโค้ด

พอร์ทัลทำขั้นตอนนี้ให้ได้ด้วยคลิกเดียว หากต้องการเขียนสคริปต์ ให้สร้างทรัพยากรด้วย `az`แล้วเพิ่ม
การเชื่อมต่อประเภท `AppInsights` (การเชื่อมต่อเป็นทรัพยากรลูกของโปรเจกต์ใน ARM):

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

ใส่สตริงการเชื่อมต่อใน `.env` เป็นค่า `APPLICATIONINSIGHTS_CONNECTION_STRING` และใส่ ID ARM ของคอมโพเนนต์เป็นค่า
`APPINSIGHTS_RESOURCE_ID`การสร้างทรัพยากร App Insights ยังสร้างกฎการแจ้งเตือน *Failure Anomalies* แบบตัวตรวจจับอัจฉริยะ
ในกลุ่มทรัพยากรของคุณด้วย อย่าลืมลบกฎนี้ใน [ล้างข้อมูล](#clean-up).

## 2. สร้างเอเจนต์และส่งร่องรอยการติดตาม

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (การติดตามฝั่งไคลเอ็นต์ **พรีวิว**) กำหนดค่า Azure Monitor exporter ถามคำถามสามข้อผ่านปลายทาง Responses ของโปรเจกต์ และพิมพ์
ถามคำถามผ่านปลายทาง Responses ของโปรเจกต์และพิมพ์ **ID การติดตาม**. คำขอต้องส่งผ่าน
ปลายทางของโปรเจกต์พร้อมกับ `agent_reference`มิฉะนั้นการประเมินอย่างต่อเนื่องจะมองไม่เห็นคำขอเหล่านั้น
พรอมป์ต์และคำตอบจะ **ไม่** ถูกบันทึก เว้นแต่คุณจะส่ง `--record-content`ให้ใช้ตัวเลือกนี้เฉพาะระหว่างการพัฒนา
`--entra-auth` ส่งออกโดยใช้ข้อมูลระบุตัวตน Entra ของคุณแทนคีย์สตริงการเชื่อมต่อ (ไม่ได้ตรวจสอบกับการทำงานจริง).

ข้อมูลการวัดและส่งข้อมูลทางไกลจะปรากฏใน Application Insights หลังผ่านไปไม่กี่นาที รอสักครู่แล้วจึงเรียกคิวรี หลังจากที่คุณ
เชื่อมต่อ Application Insights บริการอาจใช้เวลาหลายนาทีจึงจะเริ่มส่งช่วงการติดตามฝั่งเซิร์ฟเวอร์ไปยังบริการดังกล่าว:
ในการตรวจสอบกับระบบจริง การทำงานสามครั้งแรกที่ส่งทันทีหลังเชื่อมต่อมีเฉพาะช่วงการติดตามฝั่งไคลเอ็นต์ และ
การทำงานที่ส่งภายหลังมีทั้งสองแบบ หากไม่พบช่วงการติดตามฝั่งเซิร์ฟเวอร์ ให้รอสักครู่แล้วส่งคำถามเพิ่มเติม

## 3. สืบค้นข้อมูลการวัดและส่งข้อมูลทางไกลด้วย KQL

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

ราคาด้านบนเป็นเพียงค่าตัวยึดตำแหน่ง ให้ใช้ตัวเลขปัจจุบันจากหน้าราคาของ Foundry
ช่วงการติดตามของเอเจนต์จะอยู่ในตาราง `dependencies` ฟิลด์ที่คิวรีใช้ ซึ่งสังเกตพบทั้งหมดในการทำงานจริง:

| ฟิลด์ใน `customDimensions` | ความหมาย |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | เอเจนต์และเวอร์ชันที่สร้างช่วงการติดตาม |
| `gen_ai.request.model`, `gen_ai.response.model` | โมเดลที่ร้องขอและโมเดลที่ตอบกลับ (คำตอบมีคำต่อท้ายที่เป็นวันที่) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | โทเค็นต่อการเรียกโมเดลหนึ่งครั้ง บน `chat` ช่วงการติดตาม |
| `gen_ai.conversation.id`, `gen_ai.response.id` | เชื่อมโยงการติดตามเข้ากับการสนทนาหรือคำตอบ |

มีสองอย่างที่มักทำให้คนแปลกใจ:

- **การทำงานแต่ละครั้งปรากฏสองครั้ง.** บริการสร้าง `invoke_agent <name>:<version>` และเมื่อใช้การติดตามฝั่งไคลเอ็นต์
  โปรเซสของคุณจะสร้าง `invoke_agent <name>`ช่วงการติดตาม บนช่วงของบริการจะมี `gen_ai.agent.version`ส่วนคิวรีการทำงาน ปริมาณ และ
  ข้อผิดพลาดจะเลือกเฉพาะรายการนั้น เพื่อให้นับการทำงานแต่ละครั้งเพียงครั้งเดียว
- **ชื่อโมเดลมีคำต่อท้ายที่เป็นวันที่** (เช่น `gpt-5.1-2025-11-13`)ดังนั้นให้จัดกลุ่มตามโมเดล ไม่ใช่ตามชื่อการปรับใช้

ผลที่สังเกตได้จากการทำงานจริง (คำถาม 3 ข้อ): `chat` p50 ประมาณ 1.7 วินาที ช่วงการติดตามของบริการ `invoke_agent` p50 ประมาณ 2.5 วินาที และ
โทเค็นอินพุต 266 รายการ บวกโทเค็นเอาต์พุต 505 รายการ คิวรีข้อผิดพลาดไม่พบแถวใด เพราะไม่มีอะไรล้มเหลว คิวรีความล้มเหลวของการเรียกใช้เครื่องมือ
คิวรีความล้มเหลว (`execute_tool`) เขียนในลักษณะเดียวกัน แต่ **ไม่ได้ตรวจสอบกับการทำงานจริง**: เอเจนต์ตัวอย่างไม่มีเครื่องมือ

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

กฎจะทำงานเมื่อมี `responseCompleted`สุ่มตัวอย่างคำตอบตามเปอร์เซ็นต์ที่กำหนด (`--sampling-rate`) และจำกัดค่าใช้จ่ายด้วย
`--max-hourly-runs` (ค่าเริ่มต้นของบริการคือ 100 การทำงานต่อชั่วโมง)คำตอบที่สุ่มตัวอย่างแต่ละรายการจะกลายเป็นการประเมินหนึ่ง
ครั้ง ซึ่งผู้ประเมินจะให้คะแนน (ค่าเริ่มต้น: ความเกี่ยวข้อง การปฏิบัติตามงาน และความรุนแรง)ในการรับส่งข้อมูลจริง ให้ใช้อัตราการสุ่มตัวอย่างต่ำ ส่วน
รูปแบบ `scheduled` จะ (`--interval-hours`, `--max-traces`) ให้คะแนนร่องรอยล่าสุดตามตัวจับเวลา โดย
**เป็นพรีวิว** และ **ไม่ได้ตรวจสอบกับการทำงานจริง**.

ผลจริง: คำตอบสามรายการสร้างการทำงานที่เสร็จสมบูรณ์สามครั้ง คำขอที่นอกประเด็นซึ่งเอเจนต์ปฏิเสธอย่างถูกต้อง
ได้คะแนนความเกี่ยวข้อง 1.0 และไม่ผ่านเกณฑ์ดังกล่าว เรื่องนี้เตือนให้ตรวจสอบความล้มเหลวก่อน
ดำเนินการ เพราะการปฏิเสธอาจเป็นพฤติกรรมที่เหมาะสม

**API ใด?** หลักสูตรนี้ใช้ `openai_client.evals.create` ร่วมกับ `project_client.evaluation_rules.create_or_update`
เพราะเป็นวิธีที่หน้า Learn เกี่ยวกับการประเมินอย่างต่อเนื่องอธิบายไว้ในปัจจุบัน SDK ของ OpenAI พิมพ์ข้อความ
`DeprecationWarning` แจ้งว่า Evals API เลิกใช้งานแล้ว และ Learn ก็ไม่ได้กล่าวถึง API นี้ ตรวจสอบหน้าเว็บอีกครั้ง
ก่อนนำไปใช้ต่อ บทเรียนนี้จะไม่คาดเดาว่าควรใช้สิ่งใดแทน

## 5. ดูบันทึกแบบเรียลไทม์ด้วย `azd ai agent monitor`

สำหรับเอเจนต์ **ที่โฮสต์** ใน (บทเรียน 4, 5 และ 8) คุณสามารถสตรีมบันทึกคอนเทนเนอร์ได้:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

วิธีนี้ใช้ไม่ได้กับเอเจนต์พรอมป์ต์ในบทเรียนนี้ มีการตรวจสอบแฟล็กกับ `azd ai agent monitor
--help` (azd agents 1.3.1) แต่ **ไม่ได้ตรวจสอบกับการทำงานจริง**.

## 6. การแจ้งเตือนและแดชบอร์ด (ขั้นต่อไป)

ไม่ได้ตรวจสอบกับการทำงานจริง ยกเว้นการสร้าง Application Insights ซึ่งจะสร้างกฎการแจ้งเตือน *Failure Anomalies* ด้วย
แท็บ **Build > Agents > Monitor** ใน Foundry แสดงการประเมินที่เกิดซ้ำ การทดสอบทีมสีแดงตามกำหนดเวลา (พรีวิว)
และ Evaluation Alerts (พรีวิว)กฎการแจ้งเตือนของ Azure Monitor ที่ใช้ KQL ของคุณเอง (เช่น อัตราข้อผิดพลาดสูงกว่า
ค่าเกณฑ์) เป็นขั้นตอนถัดไป โดยสร้างกฎจากคิวรีใน `kql_queries.py`.

## สิ่งที่ตรวจสอบแล้ว

ตรวจสอบเมื่อวันที่ 10 ธันวาคม 2026 ด้วย azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 และ openai 3.63.0 กับโปรเจกต์จริง:
การสร้างทรัพยากร การเชื่อมต่อโปรเจกต์ `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` และ `errors` โดยใช้ตัวกรองสุดท้ายบน `gen_ai.agent.version`ตรวจสอบกับจำนวนดิบของช่วงการติดตามทั้งสองชนิดแล้ว
ตรวจสอบ `trace`, `latency` และ `tokens` จากการทำงานก่อนหน้า),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) และการล้างข้อมูล
คิวรี `errors` ไม่พบแถวใด เพราะไม่มีอะไรล้มเหลว จึงไม่ได้ทดสอบกรณีความล้มเหลวกับระบบจริง
**ไม่ได้ตรวจสอบกับการทำงานจริง:** กฎตามกำหนดเวลา `--entra-auth`, `--record-content`, `azd ai agent monitor`,
คิวรีความล้มเหลวของการเรียกใช้เครื่องมือ กฎการแจ้งเตือน และมุมมองในพอร์ทัล การทดสอบแบบออฟไลน์ใน
`tests/test_production_monitoring.py` ไม่จำเป็นต้องเชื่อมต่อเครือข่าย

## ล้างข้อมูล

ลบตามลำดับนี้ เริ่มจากกฎตามกำหนดเวลาเพื่อหยุดการคิดค่าบริการ:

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
| คิวรีไม่พบแถวใด | รอสักครู่หลังการทำงาน แล้วตรวจสอบช่วงเวลาและ `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | เครื่องทำงานช้า ให้ตั้งค่า `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| การประเมินสิ้นสุดด้วยสถานะล้มเหลว | เรียกใช้เอเจนต์ผ่านปลายทาง Responses ของโปรเจกต์พร้อมกับ `agent_reference`. |
| การปฏิเสธกฎการประเมิน | กำหนดบทบาทให้ข้อมูลระบุตัวตนที่มีการจัดการของโปรเจกต์เป็น **Foundry User** บนทรัพยากร Foundry |
| คิวรีถูกปฏิเสธ | เพิ่มบทบาท **Log Analytics Reader** (และ Privileged Monitoring Data Reader สำหรับตารางที่มีการป้องกัน). |
| API คิวรีส่ง HTTP 429 | ตัวช่วยจะรอแล้วลองใหม่ ลดช่วงเวลาที่เลือก |
| จำนวนดูเหมือนเพิ่มเป็นสองเท่า | คุณกำลังนับทั้งช่วงการติดตามฝั่งไคลเอ็นต์และฝั่งบริการ ให้กรองที่ `gen_ai.agent.version`. |

## แหล่งข้อมูล

- [ตั้งค่าการติดตามสำหรับเอเจนต์ Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [การติดตามฝั่งไคลเอ็นต์ (พรีวิว)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [การประเมินอย่างต่อเนื่องและตามกำหนดเวลา (พรีวิว)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [แดชบอร์ดตรวจสอบเอเจนต์](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## ขั้นตอนถัดไป

- ใช้สัญญาณเหล่านี้เพื่อปรับปรุงเอเจนต์ใน [บทเรียน 9](../../../lesson-9-agent-optimizer).
- กำหนดให้การประเมินเป็นเกณฑ์ก่อนเผยแพร่ และปรับใช้อย่างปลอดภัยใน [บทเรียน 13](../../../lesson-13-agent-cicd).
- กำหนดเวลาการทำงานซ้ำหรือทำงานเมื่อเกิดเหตุการณ์ด้วย [บทเรียน 10: กิจวัตร](../lesson-10-routines/README.md) (พรีวิว).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->