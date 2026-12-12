# บทเรียน 10: เรียกใช้เอเจนต์ตามกำหนดเวลาหรือเมื่อเกิดเหตุการณ์ด้วย routines (พรีวิว)

> **พรีวิว.** Routines และส่วนขยาย `azd ai routine` อยู่ในช่วงพรีวิวและอาจเปลี่ยนแปลงได้ บทเรียนนี้ตรวจสอบกับ Microsoft Learn และบริการจริงเมื่อ 10 ธันวาคม 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

จนถึงตอนนี้ คุณเริ่มการทำงานของเอเจนต์ทุกครั้งด้วยตนเอง **รูทีน** บอก Microsoft Foundry ให้เรียกใช้เอเจนต์แทนคุณเมื่อทริกเกอร์ทำงาน: ตามเวลาที่กำหนด ตามกำหนดเวลา cron หรือเมื่อมีเหตุการณ์เข้ามา ในบทเรียนนี้คุณจะสร้างเอเจนต์ “สรุปการประชุมสแตนด์อัป” ขนาดเล็ก เรียกใช้จากรูทีนแบบครั้งเดียวและรูทีน cron ตรวจสอบการเรียกใช้ และลบทุกอย่าง

## สิ่งที่ตรวจสอบแล้ว

| ส่วน | สถานะ |
|------|--------|
| การทดสอบแบบออฟไลน์ (`tests/test_routines.py`): สคีมา YAML, ขั้นต่ำของ cron, ตรรกะตัวช่วย, คำสั่ง README, ไม่มีตัวระบุ | ผ่านในเครื่อง; CI เรียกใช้ทุก pull request |
| การสร้างเอเจนต์และรูทีนด้วย Python SDK; รูทีนแบบครั้งเดียวและ `*/5` รูทีน cron ทำงานและเสร็จสิ้นทั้งคู่; `enable`, `disable`, `dispatch`, `list`, `delete` | เรียกใช้จริงเมื่อ 10 ธันวาคม 2026 |
| `azd ai routine create --file`, `show`, `delete` | เรียกใช้จริง. `list` ส่งกลับ “No routines found” ทั้งที่มีรูทีนอยู่; ใช้ SDK `list` (ดู [การแก้ไขปัญหา](#troubleshooting)) |
| การอ่านคำตอบของเอเจนต์สำหรับการเรียกใช้รูทีน | **ไม่ได้ตรวจสอบ.** บันทึกการเรียกใช้มี `response_id`, แต่การดึงข้อมูลจาก Responses API ส่งกลับ 404 ในการทดสอบของเรา |
| ทริกเกอร์เหตุการณ์ (`github_issue`Teams `custom`) | **ไม่ได้เรียกใช้.** ต้องมีการเชื่อมต่อ GitHub หรือ Teams; อธิบายไว้โดยอ้างอิง Learn เท่านั้น |
| `azd ai routine update`, และ `create` ด้วย `--trigger/--at/--time-zone` แฟล็ก | **ไม่ได้เรียกใช้จริง** |

## วัตถุประสงค์การเรียนรู้

- อธิบายว่ารูทีนคืออะไร และไม่ใช่อะไร
- เลือกทริกเกอร์ (ครั้งเดียว, แบบเกิดซ้ำ, เหตุการณ์) และคำนึงถึงข้อจำกัด
- เขียนรูทีนเป็นไฟล์ YAML หรือสร้างจากบรรทัดคำสั่งหรือ Python
- อ่านประวัติการเรียกใช้ หยุดรูทีนชั่วคราว และ **ลบ** เพื่อหยุดการใช้โทเค็น

## ข้อกำหนดเบื้องต้น

- บทเรียน 1-2 (เอเจนต์พรอมป์ต์) และสำหรับกรณีโฮสต์ [บทเรียน 4](../lesson-4-agentdeployment/README.md) และ [บทเรียน 5](../lesson-5-hosted-agents-production/README.md).
- โปรเจ็กต์ Microsoft Foundry ที่มี `gpt-5.1` การปรับใช้ ใน [ภูมิภาคที่รองรับ](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (ไม่ใช่ UK West, Switzerland West, Japan West, UAE North หรือ Norway East).
- บทบาท **Foundry User** ระดับ (หรือสูงกว่า) ในโปรเจ็กต์
- Python 3.12+, Azure CLI (`az login`) และ Azure Developer CLI (`azd`) พร้อมส่วนขยาย routines: `azd ext install azure.ai.routines`.

> **ค่าใช้จ่าย.** รูทีนจะทำงานซ้ำ และแต่ละครั้งจะเรียกใช้โมเดล จนกว่าคุณจะลบรูทีนนั้น ลบรูทีนทุกตัวที่สร้าง ส่วน [ล้างข้อมูล](#clean-up) ควรอยู่ในใจเป็นอันดับแรก ไม่ใช่ท้ายสุด

## 1. รูทีนคืออะไร

รูทีนคือกฎที่บันทึกไว้: **ทริกเกอร์หนึ่งรายการ** บวกกับ **การดำเนินการหนึ่งรายการ**. เมื่อทริกเกอร์ทำงาน Foundry จะเรียกเอเจนต์ของคุณด้วยอินพุตที่คุณบันทึกไว้ รูทีนไม่ใช่:

| ไม่ใช่ | เหตุผล |
|-----------|-----|
| การ [A2A](../lesson-7-multi-agent-a2a/README.md) เรียกใช้ | A2A คือเอเจนต์หนึ่งเรียกใช้อีกเอเจนต์หนึ่งระหว่างที่คุณรอ รูทีนไม่มีผู้เรียก: แพลตฟอร์มเป็นผู้เรียกในภายหลัง |
| งาน CI หรือ cron บนเครื่องของคุณ | ทำงานใน Foundry โดยใช้ข้อมูลประจำตัวของเอเจนต์ แม้แล็ปท็อปของคุณจะปิดอยู่ |
| ลูปของเอเจนต์ที่โฮสต์ | เอเจนต์ที่โฮสต์จะเรียกใช้โค้ดของคุณเมื่อถูกเรียก รูทีนเป็นตัวตัดสินใจว่า *เมื่อใด* ที่จะเรียกใช้แทน เครื่องมือเตือนความจำที่มีเฉพาะเอเจนต์ที่โฮสต์จะให้เอเจนต์กำหนดเวลาการทำงานให้ตัวเองได้ |

### ทริกเกอร์

| ทริกเกอร์ `type` | ทำงานเมื่อ | ข้อจำกัด |
|----------------|-------|--------|
| `schedule` | ตามนิพจน์ cron 5 ฟิลด์ | ต้องห่างกันอย่างน้อย 5 นาทีระหว่างการทำงาน (บริการจะปฏิเสธ `*/2 * * * *`); `time_zone` ที่จำเป็น (ชื่อ IANA หรือ Windows) |
| `timer` | ครั้งเดียว ณ เวลา ISO 8601 ที่มีออฟเซ็ต UTC | ทำงานครั้งเดียว; ไม่เกิดซ้ำ |
| `github_issue` | เมื่อ issue ถูกเปิดหรือปิด | ต้องมีการเชื่อมต่อ GitHub, เจ้าของ, repository และ `issue_event` |
| `custom` (Teams) | เมื่อมีข้อความใหม่ในแชนเนล | ต้องมีการเชื่อมต่อ Teams และรายละเอียดแชนเนล |

### การดำเนินการ อินพุต และข้อมูลประจำตัว

- การดำเนินการคือ `invoke_agent_responses_api` (โปรโตคอล Responses) หรือ `invoke_agent_invocations_api`. ระบุเป้าหมายด้วยเพียงหนึ่งใน `agent_name` หรือ `agent_endpoint_id`. เอเจนต์พรอมป์ต์และเอเจนต์ที่โฮสต์ใช้งานได้; เอเจนต์เวิร์กโฟลว์ใช้ไม่ได้
- `input` คือสิ่งที่เอเจนต์ได้รับ สำหรับทริกเกอร์เหตุการณ์ เพย์โหลดเหตุการณ์จะใช้แทน
- โดยค่าเริ่มต้น รูทีนจะทำงานด้วย **ข้อมูลประจำตัวของเอเจนต์**. `authorization.identity: creator` จะเรียกใช้ในนามคุณ แต่คุณตั้งค่านี้ได้เฉพาะตอนสร้างรูทีน
- การส่งคำสั่งที่ล้มเหลวจะลองใหม่ (สูงสุด 5 ครั้ง). การเรียกใช้จะถูกทำเครื่องหมายว่าเสร็จสมบูรณ์เมื่อปลายทางเอเจนต์ยอมรับการเรียกด้วยสถานะ 2xx ไม่ใช่เมื่อเอเจนต์ทำงานเสร็จ

### ไฟล์ YAML หรือบรรทัดคำสั่ง?

| ใช้ | เมื่อ |
|-----|------|
| ไฟล์ YAML (`--file`, หรือ `manage_routines.py create FILE`) | ตรวจทานได้ ทำซ้ำได้ และเก็บไว้ใน source control |
| แฟล็ก (`azd ai routine create --trigger ...`) | การทดลองอย่างรวดเร็ว |

**ชื่อฟิลด์แตกต่างกันตามเครื่องมือ.** ไฟล์ใน [`routines/`](../../../lesson-10-routines/routines) ใช้ชื่อแบบ camelCase `azd` ต้องการ (`cronExpression`, `timeZone`, `agentName`). `azd` ถูกปฏิเสธ snake_case ใน `--file` ในการทดสอบของเรา REST API และ Python SDK ใช้ snake_case (`cron_expression`), ดังนั้น `manage_routines.py` จะแปลงให้คุณ

## 2. สร้างเอเจนต์เป้าหมาย

เอเจนต์ตัวอย่างมีเฉพาะคำแนะนำ: เปลี่ยนบันทึกไม่กี่ข้อให้เป็นสรุปการประชุมสแตนด์อัปแบบสามหัวข้อ ตั้งค่าปลายทาง แล้วสร้างเอเจนต์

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

## 3. พรีวิวรูทีนโดยไม่ส่ง

`--dry-run` ตรวจสอบไฟล์ (ขั้นต่ำ cron, เขตเวลา, ทริกเกอร์หนึ่งรายการ, ฟิลด์เอเจนต์หนึ่งรายการ) และพิมพ์เนื้อหาคำขอ SDK โดยไม่มีการสร้างอะไร

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. เรียกใช้ครั้งเดียวในอีกห้านาที

`--run-in-minutes` แทนที่วันที่ตัวอย่างในไฟล์ด้วย “เวลาปัจจุบันบวก N นาที” ใน UTC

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

ทันทีหลังการสร้าง `runs` แสดงการเรียกใช้หนึ่งรายการแล้ว `Running` ในสถานะ `queued`. เรียกใช้อีกครั้งหลังเวลาผ่านไป: สถานะจะเปลี่ยนเป็น `Finished` / `completed`, โดยมี `attempt_source` `timer_delivery`, มี `response_id` และมี `task_id`. ในการทดสอบของเรา การเรียกใช้สิ้นสุดประมาณหนึ่งวินาทีหลังเวลาทริกเกอร์

สั่งให้รูทีนทำงานตามต้องการด้วย `dispatch`; อินพุตนี้ใช้กับการเรียกใช้นี้เท่านั้น:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. เรียกใช้ตามกำหนดเวลา แล้วหยุดชั่วคราว

สร้างรูทีนวันธรรมดา แสดงรายการ จากนั้นปิดใช้งานและเปิดใช้งานอีกครั้ง รูทีนที่ปิดใช้งานจะไม่ทำงาน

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

ไฟล์ทั้งสอง `*.disabled.yaml` แสดงรูทีนที่สร้างด้วย `enabled: false`: สรุปท้ายวันศุกร์ และอีกรายการที่ใช้ `authorization.identity: creator`. สร้างโดยปิดใช้งาน อ่านด้วย `show`, และเปิดใช้งานเฉพาะเมื่อคุณตั้งใจ

## 6. แบบเดียวกันด้วย `azd`

`azd` อ่านไฟล์เดียวกัน คำสั่งต้องมีปลายทางโปรเจ็กต์ (`-p`, หรือ `azd ai project set`) และเซสชันที่ลงชื่อเข้าใช้ `az` . ในเครื่องที่ทำงานช้า การเรียกครั้งแรกอาจล้มเหลวพร้อมข้อผิดพลาดการลงชื่อเข้าใช้จนกว่าโทเค็น Azure CLI จะถูกแคช; เรียกใช้ `az account get-access-token` หนึ่งครั้งแล้วลองใหม่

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

แฟล็กใช้สำหรับการทดลองอย่างรวดเร็ว เช่น `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. ตั้งค่าชนิดทริกเกอร์ ชนิดการดำเนินการ และข้อมูลประจำตัวการส่งคำสั่งได้เฉพาะตอนสร้างเท่านั้น; `update` ใช้เปลี่ยนแปลงส่วนที่เหลือ เรียกใช้ `azd ai routine create --help` เพื่อดูรายการทั้งหมด

## ล้างข้อมูล

ลบ **รูทีนก่อน แล้วจึงลบเอเจนต์**. รูทีนที่ยังเหลือจะเรียกใช้เอเจนต์ที่ไม่มีอยู่อีกต่อไป หรือยังคงใช้โทเค็นหากเอเจนต์ยังอยู่ ชื่อที่ไม่ได้ถูกสร้างจะรายงานเพียง “not found”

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

`list` ควรแสดงว่าไม่มีรายการของคุณเหลืออยู่ก่อนที่คุณจะลบเอเจนต์

## ทดสอบส่วนออฟไลน์

จากรูทของ repository: `python -m unittest discover -v -s tests -p test_routines.py`. ไม่ต้องใช้สิทธิ์เข้าถึง Azure

## การแก้ไขปัญหา

| อาการ | สาเหตุและวิธีแก้ไข |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | ช่วงเวลา cron ต่ำกว่า 5 นาที ใช้ `*/5` หรือช้ากว่านั้น |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | คุณให้คำสั่ง `azd` create เป็น snake_case ไฟล์ ใช้ camelCase หรือสร้างด้วย `manage_routines.py`. |
| `azd` ล้มเหลวด้วย `AzureDeveloperCLICredential: exit status 1` | การดึงข้อมูล `az` โทเค็นช้า เรียกใช้ `az account get-access-token` หนึ่งครั้ง แล้วลองใหม่ |
| `azd ai routine list` แสดงข้อความ “No routines found” | พบใน 1.0.0 ขณะที่บริการมีรูทีนอยู่ ใช้ `python manage_routines.py list`. |
| รูทีนแบบครั้งเดียวไม่ทำงาน | `at` อยู่ในอดีต ไม่มีออฟเซ็ต UTC หรือรูทีนถูกปิดใช้งาน |
| 404 เมื่อดึงข้อมูล `response_id` | ของการเรียกใช้ พบในการทดสอบของเรา; อ่านบันทึกการเรียกใช้จาก `runs` แทน |
| ข้อผิดพลาดสิทธิ์ | คุณต้องมีบทบาท Foundry User หรือสูงกว่าในโปรเจ็กต์ |

## ขั้นตอนถัดไป

- ดูการเรียกใช้รูทีน ค่าใช้จ่าย และความล้มเหลวใน [บทเรียน 12: การตรวจสอบระบบใน production](../lesson-12-production-monitoring/README.md).
- เปรียบเทียบกับการเรียกใช้ระหว่างเอเจนต์ใน [บทเรียน 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## แหล่งข้อมูล

- [เรียกใช้เอเจนต์ด้วย routines (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [เครื่องมือเตือนความจำสำหรับเอเจนต์ที่โฮสต์ (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->