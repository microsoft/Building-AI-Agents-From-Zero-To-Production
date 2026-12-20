# บทเรียน 10: เรียกใช้เอเจนต์ตามกำหนดเวลาหรือตามเหตุการณ์ด้วยรูทีน (พรีวิว)

> **พรีวิว.** รูทีนและส่วนขยาย `azd ai routine` อยู่ในช่วงพรีวิวและอาจมีการเปลี่ยนแปลง บทเรียนนี้ตรวจสอบเทียบกับ Microsoft Learn และบริการที่ใช้งานจริงเมื่อวันที่ 10 ธันวาคม 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

จนถึงตอนนี้ คุณเป็นผู้เริ่มการทำงานของเอเจนต์แต่ละครั้งเอง **รูทีน** จะสั่งให้ Microsoft Foundry เรียกใช้เอเจนต์แทนคุณเมื่อทริกเกอร์ทำงาน ไม่ว่าจะเป็นตามเวลา ตามกำหนดการ cron หรือเมื่อมีเหตุการณ์เข้ามา ในบทเรียนนี้ คุณจะสร้างเอเจนต์ «สรุปการประชุมสแตนด์อัป» ขนาดเล็ก เรียกใช้ผ่านรูทีนแบบครั้งเดียวและรูทีน cron ตรวจสอบการทำงาน แล้วลบทุกอย่างทิ้ง

## สิ่งที่ตรวจสอบแล้ว

| ส่วน | สถานะ |
|------|--------|
| การทดสอบออฟไลน์ (`tests/test_routines.py`): สคีมา YAML, ค่าต่ำสุดของ cron, ตรรกะตัวช่วย, คำสั่งใน README และไม่มีตัวระบุ | ผ่านในเครื่อง; CI เรียกใช้การทดสอบทุกครั้งที่มี pull request |
| สร้างเอเจนต์และรูทีนด้วย Python SDK; รูทีนแบบครั้งเดียวและ `*/5` รูทีน cron ต่างก็ทำงานและเสร็จสิ้น `enable`, `disable`, `dispatch`, `list`, `delete` | เรียกใช้จริงเมื่อวันที่ 10 ธันวาคม 2026 |
| `azd ai routine create --file`, `show`, `delete` | เรียกใช้จริง `list` แสดงข้อความ «ไม่พบรูทีน» ทั้งที่มีรูทีนอยู่ ให้ใช้ SDK `list` (ดู [การแก้ไขปัญหา](#troubleshooting)) |
| การอ่านข้อความตอบกลับของเอเจนต์สำหรับการทำงานของรูทีน | **ไม่ได้ตรวจสอบ.** ระเบียนการทำงานมี `response_id`แต่การดึงข้อมูลจาก Responses API ส่งผล 404 ในการทดสอบของเรา |
| ทริกเกอร์ตามเหตุการณ์ (`github_issue`Teams `custom`) | **ไม่ได้เรียกใช้.** ต้องมีการเชื่อมต่อกับ GitHub หรือ Teams; อธิบายไว้โดยอ้างอิงจาก Learn เท่านั้น |
| `azd ai routine update`และ `create` โดยใช้ `--trigger/--at/--time-zone` แฟล็ก | **ไม่ได้เรียกใช้จริง** |

## วัตถุประสงค์การเรียนรู้

- อธิบายว่ารูทีนคืออะไรและไม่ใช่อะไร
- เลือกทริกเกอร์ (แบบครั้งเดียว แบบเกิดซ้ำ หรือแบบเหตุการณ์) และปฏิบัติตามข้อจำกัด
- เขียนรูทีนเป็นไฟล์ YAML หรือสร้างจากบรรทัดคำสั่งหรือ Python
- อ่านประวัติการทำงาน หยุดรูทีนชั่วคราว และ **ลบรูทีนนั้น** เพื่อหยุดการใช้โทเค็น

## ข้อกำหนดเบื้องต้น

- บทเรียน 1-2 (เอเจนต์ที่ใช้พรอมป์ต์) และสำหรับกรณีที่โฮสต์ [บทเรียน 4](../lesson-4-agentdeployment/README.md) และ [บทเรียน 5](../lesson-5-hosted-agents-production/README.md).
- โปรเจกต์ Microsoft Foundry ที่มี `gpt-5.1` การปรับใช้ ใน [ภูมิภาคที่รองรับ](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (ไม่รวม UK West, Switzerland West, Japan West, UAE North หรือ Norway East).
- บทบาท **Foundry User** หรือสูงกว่า (ขึ้นไป) ในโปรเจกต์
- Python 3.12 ขึ้นไป, Azure CLI (`az login`) และ Azure Developer CLI (`azd`) ที่มีส่วนขยาย routines: `azd ext install azure.ai.routines`.

> **ค่าใช้จ่าย.** รูทีนจะทำงานซ้ำต่อไป และทุกครั้งที่ทำงานจะเรียกใช้โมเดล จนกว่าคุณจะลบรูทีนนั้น ให้ลบรูทีนทุกอันที่คุณสร้าง ส่วน [การล้างข้อมูล](#clean-up) ควรนึกถึงตั้งแต่ต้น ไม่ใช่ตอนท้าย

## 1. รูทีนคืออะไร

รูทีนคือกฎที่บันทึกไว้: **หนึ่งทริกเกอร์** บวกกับ **หนึ่งการดำเนินการ**. เมื่อทริกเกอร์ทำงาน Foundry จะเรียกเอเจนต์ของคุณพร้อมอินพุตที่คุณบันทึกไว้ รูทีนไม่ใช่สิ่งต่อไปนี้:

| ไม่ใช่ | เหตุผล |
|-----------|-----|
| การเรียก [A2A](../lesson-7-multi-agent-a2a/README.md) หนึ่งครั้ง | A2A คือเอเจนต์ตัวหนึ่งเรียกอีกตัวขณะที่คุณรอ ส่วนรูทีนไม่มีผู้เรียก แพลตฟอร์มเป็นผู้เรียกในภายหลัง |
| งาน CI หรืองาน cron บนเครื่องของคุณ | รูทีนทำงานใน Foundry โดยใช้ข้อมูลระบุตัวตนของเอเจนต์ แม้แล็ปท็อปของคุณจะปิดอยู่ |
| ลูปของเอเจนต์ที่โฮสต์เอง | เอเจนต์ที่โฮสต์จะเรียกใช้โค้ดของคุณเมื่อมีการเรียก รูทีนเป็นตัวกำหนด *เวลา* ที่จะเรียกใช้ เครื่องมือเตือนความจำที่ใช้ได้เฉพาะกับเอเจนต์ที่โฮสต์จะให้เอเจนต์กำหนดเวลาเรียกใช้ตัวเองแทน |

### ทริกเกอร์

| ทริกเกอร์ `type` | ทำงานเมื่อ | ข้อจำกัด |
|----------------|-------|--------|
| `schedule` | ตามนิพจน์ cron แบบ 5 ฟิลด์ | ต้องเว้นระหว่างการทำงานอย่างน้อย 5 นาที (บริการจะปฏิเสธ `*/2 * * * *`); `time_zone` ต้องระบุ (ชื่อเขตเวลา IANA หรือ Windows) |
| `timer` | ครั้งเดียว ณ เวลา ISO 8601 ที่มีส่วนต่างจาก UTC | ทำงานครั้งเดียว ไม่เกิดซ้ำ |
| `github_issue` | เมื่อมีการเปิดหรือปิด issue | ต้องมีการเชื่อมต่อ GitHub, เจ้าของ, ที่เก็บข้อมูล และ `issue_event` |
| `custom` (Teams) | เมื่อมีข้อความใหม่ในแชนเนล | ต้องมีการเชื่อมต่อ Teams และรายละเอียดแชนเนล |

### การดำเนินการ อินพุต และข้อมูลระบุตัวตน

- การดำเนินการคือ `invoke_agent_responses_api` (โปรโตคอล Responses) หรือ `invoke_agent_invocations_api`. ระบุเป้าหมายด้วยชื่อใดชื่อหนึ่งจากสองชื่อนี้เท่านั้น `agent_name` หรือ `agent_endpoint_id`. เอเจนต์แบบพรอมป์ต์และแบบโฮสต์ใช้ได้ แต่เอเจนต์เวิร์กโฟลว์ใช้ไม่ได้
- `input` คือสิ่งที่เอเจนต์ได้รับ สำหรับทริกเกอร์ตามเหตุการณ์ เพย์โหลดของเหตุการณ์จะแทนที่ค่านี้
- โดยค่าเริ่มต้น รูทีนจะทำงานด้วย **ข้อมูลระบุตัวตนของเอเจนต์**. `authorization.identity: creator` จะทำงานด้วยข้อมูลระบุตัวตนของคุณ แต่คุณตั้งค่านี้ได้เฉพาะตอนสร้างรูทีนเท่านั้น
- การส่งงานที่ล้มเหลวจะลองใหม่ (สูงสุด 5 ครั้ง). การทำงานจะถูกระบุว่าเสร็จสมบูรณ์เมื่อปลายทางของเอเจนต์ยอมรับการเรียกด้วยสถานะ 2xx ไม่ใช่เมื่อเอเจนต์ทำงานเสร็จ

### ไฟล์ YAML หรือบรรทัดคำสั่ง

| ใช้ | เมื่อใด |
|-----|------|
| ไฟล์ YAML (`--file`หรือ `manage_routines.py create FILE`) | ตรวจทานได้ ทำซ้ำได้ และจัดเก็บในระบบควบคุมซอร์สได้ |
| แฟล็ก (`azd ai routine create --trigger ...`) | การทดลองอย่างรวดเร็ว |

**ชื่อฟิลด์แตกต่างกันตามเครื่องมือ.** ไฟล์ใน [`routines/`](../../../lesson-10-routines/routines) ใช้ชื่อแบบ camelCase `azd` ต้องการ (`cronExpression`, `timeZone`, `agentName`). `azd` ถูกปฏิเสธ snake_case ใน `--file` ในการทดสอบของเรา REST API และ Python SDK ใช้ snake_case (`cron_expression`)ดังนั้น `manage_routines.py` จึงแปลงให้คุณ

## 2. สร้างเอเจนต์เป้าหมาย

เอเจนต์ตัวอย่างมีเฉพาะคำสั่ง: เปลี่ยนบันทึกสั้น ๆ ให้เป็นสรุปการประชุมสแตนด์อัปสามหัวข้อ กำหนดปลายทาง แล้วสร้างเอเจนต์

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

## 3. พรีวิวรูทีนโดยไม่ส่งคำขอ

`--dry-run` ตรวจสอบไฟล์ (ค่าต่ำสุดของ cron, เขตเวลา, หนึ่งทริกเกอร์ และหนึ่งฟิลด์เอเจนต์) พร้อมแสดงเนื้อหาคำขอของ SDK โดยไม่มีการสร้างอะไรขึ้น

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. เรียกใช้ครั้งเดียวในอีกห้านาที

`--run-in-minutes` แทนที่วันที่ตัวอย่างในไฟล์ด้วย «เวลาปัจจุบันบวก N นาที» ใน UTC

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

ทันทีหลังสร้าง `runs` จะแสดงการทำงานหนึ่งรายการแล้ว `Running` อยู่ในระยะ `queued`. เรียกดูอีกครั้งหลังเวลาผ่านไป: สถานะจะกลายเป็น `Finished` / `completed`พร้อมกับ `attempt_source` `timer_delivery`และ `response_id` รวมถึง `task_id`. ในการทดสอบของเรา การทำงานสิ้นสุดลงประมาณหนึ่งวินาทีหลังเวลาทริกเกอร์

สั่งให้รูทีนทำงานได้ตามต้องการด้วย `dispatch`; อินพุตมีผลเฉพาะกับการทำงานครั้งนี้:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. เรียกใช้ตามกำหนดเวลา แล้วหยุดชั่วคราว

สร้างรูทีนวันธรรมดา แสดงรายการ แล้วปิดและเปิดใช้งานอีกครั้ง รูทีนที่ปิดใช้งานจะไม่ทำงาน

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

ไฟล์ทั้งสอง `*.disabled.yaml` แสดงรูทีนที่สร้างด้วย `enabled: false`: สรุปส่งท้ายวันศุกร์ และอีกหนึ่งรายการที่ใช้ `authorization.identity: creator`. สร้างโดยปิดใช้งานไว้ อ่านด้วย `show`และเปิดใช้งานเฉพาะเมื่อคุณตั้งใจจะใช้

## 6. ทำแบบเดียวกันด้วย `azd`

`azd` อ่านไฟล์เดียวกัน คำสั่งต้องใช้ปลายทางของโปรเจกต์ (`-p`หรือ `azd ai project set`) และเซสชันที่ลงชื่อเข้าใช้ `az` . ในเครื่องที่ทำงานช้า การเรียกครั้งแรกอาจล้มเหลวด้วยข้อผิดพลาดการลงชื่อเข้าใช้จนกว่าโทเค็น Azure CLI จะถูกแคชไว้ ให้เรียกใช้ `az account get-access-token` หนึ่งครั้งแล้วลองใหม่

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

แฟล็กใช้สำหรับการทดลองอย่างรวดเร็ว เช่น `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. ตั้งค่าประเภททริกเกอร์ ประเภทการดำเนินการ และข้อมูลระบุตัวตนสำหรับการส่งงานได้เฉพาะตอนสร้างเท่านั้น ส่วน `update` ใช้เปลี่ยนค่าอื่น ๆ เรียกใช้ `azd ai routine create --help` เพื่อดูรายการทั้งหมด

## ล้างข้อมูล

ลบ **รูทีนก่อน แล้วจึงลบเอเจนต์**. รูทีนที่ยังเหลืออยู่จะเรียกใช้เอเจนต์ที่ไม่มีอยู่แล้วต่อไป หรือยังใช้โทเค็นต่อไปหากเอเจนต์ยังอยู่ ชื่อที่ไม่เคยสร้างจะแสดงข้อความ «ไม่พบ» เท่านั้น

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

## ทดสอบส่วนที่ทำงานออฟไลน์

จากรูทของที่เก็บข้อมูล: `python -m unittest discover -v -s tests -p test_routines.py`. ไม่จำเป็นต้องเข้าถึง Azure

## การแก้ไขปัญหา

| อาการ | สาเหตุและวิธีแก้ไข |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | ช่วงห่างของ cron ต่ำกว่า 5 นาที ใช้ค่า `*/5` หรือช้ากว่านั้น |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | คุณส่ง `azd` ให้คำสั่ง create เป็น snake_case ไฟล์ ใช้ camelCase หรือสร้างด้วย `manage_routines.py`. |
| `azd` ล้มเหลวพร้อมข้อความ `AzureDeveloperCLICredential: exit status 1` | การดึงโทเค็นช้า `az` . เรียกใช้ `az account get-access-token` หนึ่งครั้ง แล้วลองใหม่ |
| `azd ai routine list` แสดงข้อความ «ไม่พบรูทีน» | พบปัญหานี้ในเวอร์ชัน 1.0.0 ขณะที่บริการยังมีรูทีนอยู่ ให้ใช้ `python manage_routines.py list`. |
| รูทีนแบบครั้งเดียวไม่ทำงาน | `at` เป็นเวลาในอดีต ไม่มีส่วนต่างจาก UTC หรือรูทีนถูกปิดใช้งาน |
| เกิด 404 เมื่อดึงข้อมูล `response_id` | พบในการทดสอบของเรา ให้อ่านระเบียนการทำงานจาก `runs` แทน |
| ข้อผิดพลาดเกี่ยวกับสิทธิ์ | คุณต้องมีบทบาท Foundry User หรือสูงกว่าในโปรเจกต์ |

## ขั้นตอนถัดไป

- ตรวจสอบการทำงานของรูทีน ค่าใช้จ่าย และความล้มเหลวใน [บทเรียน 12: การตรวจสอบระบบในงานจริง](../lesson-12-production-monitoring/README.md).
- เปรียบเทียบกับการเรียกใช้ระหว่างเอเจนต์ใน [บทเรียน 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## แหล่งข้อมูล

- [เรียกใช้เอเจนต์ด้วยรูทีน (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [เครื่องมือเตือนความจำสำหรับเอเจนต์ที่โฮสต์ (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->