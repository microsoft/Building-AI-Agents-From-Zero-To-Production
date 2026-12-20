# บทเรียน 14: หน่วยความจำระยะยาวและทักษะที่นำกลับมาใช้ซ้ำได้สำหรับเอเจนต์ Foundry (ตัวอย่าง)

> **สถานะ: ตัวอย่าง เรียนรู้เมื่อ 10 ธันวาคม 2026.** ที่เก็บหน่วยความจำ เครื่องมือค้นหาหน่วยความจำ Foundry
> ทักษะ และ harness ของ Microsoft Copilot เป็นฟีเจอร์ตัวอย่างทั้งหมด ชื่อ ขีดจำกัด และภูมิภาคอาจ
> เปลี่ยนแปลงได้ ดู [ข้อกำหนดการใช้งานเพิ่มเติมสำหรับตัวอย่าง Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## สิ่งที่คุณจะได้เรียนรู้

- วิธีที่ **ที่เก็บหน่วยความจำ** เก็บข้อเท็จจริงเกี่ยวกับผู้ใช้ไว้ข้ามการสนทนา และแตกต่างจากที่เก็บการสนทนาใน
  การจัดเก็บการสนทนาใน [บทเรียน 5](../lesson-5-hosted-agents-production/README.md).
- วิธีกำหนดขอบเขตหน่วยความจำต่อผู้ใช้ แนบหน่วยความจำกับเอเจนต์ด้วยเครื่องมือค้นหาหน่วยความจำ และลบ
  หน่วยความจำของผู้ใช้
- วิธีสร้าง **ทักษะ** (แพ็กเกจที่มีเวอร์ชัน `SKILL.md` แพ็กเกจ)เผยแพร่เวอร์ชัน 2 และแนบ
  เวอร์ชันที่ตรึงไว้กับเอเจนต์
- ทักษะแตกต่างจากเครื่องมือและเซิร์ฟเวอร์ MCP ที่คุณกำกับดูแลใน [บทเรียน 6](../lesson-6-toolbox/README.md).

## ข้อกำหนดเบื้องต้น

| สิ่งที่ต้องมี | รายละเอียด |
|------|--------|
| โปรเจกต์ Foundry | โปรเจกต์ Microsoft Foundry ในภูมิภาคที่รองรับหน่วยความจำ (และ harness ของ Copilot สำหรับขั้นตอนแนบทักษะ)ตรวจสอบหน้า Learn ใน [แหล่งข้อมูล](#sources). |
| บทบาท | Foundry User ในโปรเจกต์ |
| โมเดลแชท | การปรับใช้ `gpt-5.1` การปรับใช้ (`FOUNDRY_MODEL`) |
| โมเดลการฝังเวกเตอร์ | การปรับใช้โมเดลการฝังเวกเตอร์ในโปรเจกต์เดียวกัน (`MEMORY_EMBEDDING_MODEL`)ตัวอย่างของ Learn ใช้ `text-embedding-3-small`ตรวจสอบกำหนดการเลิกใช้งานโมเดลก่อนเลือก |
| เครื่องมือ | Python 3.12 ขึ้นไป และลงชื่อเข้าใช้ Azure CLI แล้ว (`az login`), `azd` เวอร์ชัน 1.40.2 ขึ้นไป พร้อมส่วนขยาย `azure.ai.skills` ส่วนขยายเวอร์ชัน 1.0.1 |
| แพ็กเกจ | `pip install -r requirements.txt` (ใช้ `azure-ai-projects` 2.11.0) |
| ค่าใช้จ่าย | มีการเรียกเก็บค่าบริการสำหรับการปรับใช้โมเดลการฝังเวกเตอร์ การเรียกใช้โมเดล และการดึงข้อมูลหน่วยความจำ ควรใช้ความจุน้อยและล้างข้อมูลเมื่อเสร็จสิ้น |

## 1. แนวคิด

### หน่วยความจำเทียบกับประวัติการสนทนา

| | ที่เก็บการสนทนา (บทเรียน 5) | ที่เก็บหน่วยความจำ (บทเรียนนี้ ตัวอย่าง) | ประวัติที่คุณจัดเก็บเอง |
|---|---|---|---|
| เก็บ | ทุกข้อความในบทสนทนาหนึ่งรายการ | ข้อเท็จจริงเกี่ยวกับผู้ใช้ บทสรุป และคำแนะนำที่เรียนรู้ซึ่งผ่านการสรุปย่อ | ตามที่คุณออกแบบ |
| อายุการใช้งาน | หนึ่งบทสนทนา | ข้ามบทสนทนา โดยใช้ `scope` | จนกว่าคุณจะลบ |
| การดึงข้อมูล | ไม่มี (เล่นซ้ำ) | โมเดลแชททำให้โดยอัตโนมัติ แล้วฝังเวกเตอร์เพื่อใช้ค้นหา | คุณเขียนเอง |
| สิ่งที่จำเป็น | ID การสนทนา | โมเดลแชท โมเดลการฝังเวกเตอร์ และขอบเขตต่อผู้ใช้ | ฐานข้อมูลและโค้ดสำหรับดึงข้อมูล |
| ลบ | ลบบทสนทนา | `delete_scope` สำหรับผู้ใช้รายหนึ่ง หรือลบที่เก็บ | โค้ดของคุณ |

ใช้หน่วยความจำสำหรับข้อเท็จจริงที่เอเจนต์ *เรียนรู้* เกี่ยวกับบุคคล ใช้ Foundry IQ หรือ AI Search สำหรับข้อมูลบริษัทที่คัดสรรไว้
และใช้การค้นหาไฟล์สำหรับเอกสารของผู้ใช้เอง

### ทักษะเทียบกับเครื่องมือเทียบกับ MCP

| | เครื่องมือหรือเซิร์ฟเวอร์ MCP ([บทเรียน 6](../lesson-6-toolbox/README.md)) | ทักษะ (บทเรียนนี้ ตัวอย่าง) |
|---|---|---|
| คืออะไร | ปลายทางที่เรียกใช้ได้ซึ่ง *ทำ* บางอย่าง | โฟลเดอร์ที่มีไฟล์ `SKILL.md` ซึ่งบอกโมเดล *วิธี* ทำบางอย่าง |
| การกำหนดเวอร์ชัน | เวอร์ชันของชุดเครื่องมือ | เวอร์ชันทักษะที่แก้ไขไม่ได้ พร้อมค่าเริ่มต้นที่เปลี่ยนได้ |
| เรียกใช้โค้ด | ได้ บนเซิร์ฟเวอร์ | ไม่ได้ เป็นเพียงคำแนะนำ (และไฟล์อ้างอิงที่ไม่บังคับ) |

สามารถตรึงทักษะไว้กับเอเจนต์พรอมต์ที่ใช้ harness ของ Microsoft Copilot ได้ (ตัวอย่าง)แนบกับ
ชุดเครื่องมือ หรือดาวน์โหลดไปยังโปรเจกต์เอเจนต์

## 2. หน่วยความจำ

### สร้างการปรับใช้โมเดลการฝังเวกเตอร์

ที่เก็บหน่วยความจำต้องมีการปรับใช้โมเดลการฝังเวกเตอร์ สร้างรายการหนึ่งในบัญชี Foundry ของคุณ (การปรับใช้จะอยู่ใน
บัญชี ไม่ใช่การสมัครใช้งาน)ความจุระดับ 1 ก็เพียงพอสำหรับบทเรียนนี้ หาก `Standard` ไม่มีให้เลือก
ในภูมิภาคของคุณ ให้ใช้ `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### ตั้งค่าสภาพแวดล้อม

คัดลอก `.env.example`กรอกข้อมูล แล้วส่งออก ตัวอย่างสำหรับเซสชันเดียว:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### สร้างที่เก็บและเอเจนต์ แล้วเรียกใช้การสาธิต

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` สร้างที่เก็บหน่วยความจำ (`MemoryStoreDefaultDefinition` โดยใช้โมเดลแชทและโมเดลการฝังเวกเตอร์ของคุณ
เปิดใช้โปรไฟล์ผู้ใช้และสรุปแชท) และเอเจนต์พรอมต์ที่มี `MemorySearchPreviewTool`ขอบเขตของเครื่องมือ
คือ `{{$userId}}`ซึ่ง Foundry จะกำหนดค่าจาก `x-memory-user-id` ส่วนหัวที่คุณส่งไปกับการเรียกใช้แต่ละครั้ง

`demo` เรียกใช้บทสนทนาสามรายการ:

1. Alice บอกว่าเธอเป็นมังสวิรัติ ชอบกาแฟคั่วเข้ม และทำงานด้วย Python
2. สคริปต์จะรอ **หนึ่งครั้ง** (ค่าเริ่มต้น 70 วินาที) เนื่องจากการดึงข้อมูลทำงานแบบไม่พร้อมกันและมีการหน่วงเวลาเพื่อรวมคำขอโดย
   `update_delay`.
3. บทสนทนาใหม่เอี่ยมของ Alice ถามว่าควรสั่งอะไร เอเจนต์จดจำข้อเท็จจริงเกี่ยวกับเธอได้
4. บทสนทนาใหม่ของ Bob ถามคำถามเดียวกัน เอเจนต์ไม่รู้อะไรเกี่ยวกับเขาเลย

ผลลัพธ์ที่สังเกตได้ (ฉบับย่อ):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### ตรวจสอบและลบหน่วยความจำของผู้ใช้

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

รายการทั้งห้ารายการมีทั้งข้อเท็จจริงจากโปรไฟล์ สรุปแชท และรายการ *เชิงกระบวนการ* สองรายการ (ที่เรียนรู้มา
คำแนะนำ)หน่วยความจำเชิงกระบวนการเปิดใช้งานไว้โดยค่าเริ่มต้น ดังนั้นจึงคาดว่าจะมีมากกว่าข้อเท็จจริงที่คุณพิมพ์

### ความเป็นส่วนตัวและความปลอดภัย

- ที่เก็บหน่วยความจำมีข้อมูลส่วนบุคคล แจ้งผู้ใช้ว่ามีการเก็บข้อมูลใดไว้ และจัดให้มีวิธีลบข้อมูล
  (`delete_scope` ต่อผู้ใช้แต่ละราย การลบที่เก็บเป็นการดำเนินการที่ย้อนกลับไม่ได้).
- ใช้ `user_profile_details` เพื่อยกเว้นข้อมูลที่ละเอียดอ่อน และ `default_ttl_seconds` (กำหนดเมื่อตอนสร้าง)
  สำหรับการหมดอายุอัตโนมัติ
- หน่วยความจำอาจถูกวางยาพิษด้วยการแทรกพรอมต์ ใช้ Content Safety และทดสอบด้วยสถานการณ์โจมตี
- ข้อจำกัด: 100 ขอบเขตต่อที่เก็บ และ 10,000 หน่วยความจำต่อขอบเขต ไม่รองรับ VNet

## 3. ทักษะ

ทักษะสองเวอร์ชันในโฟลเดอร์นี้คือ `skills/dev-onboarding/v1` และ `v2`เวอร์ชัน 2 เพิ่มขั้นตอนการฝึกอบรมด้านความปลอดภัยที่ต้องทำ โฟลเดอร์แต่ละรายการมี
พร้อม `SKILL.md` และ `name` ส่วนหน้า `description` ส่วนหน้า
เมตาดาต้า (ทั้งสองค่าไม่ต้องใส่เครื่องหมายอัญประกาศ ชื่อต้องประกอบด้วยอักษรตัวพิมพ์เล็ก ตัวเลข และขีดกลาง และยาวไม่เกิน 64 อักขระ).

### ใช้ azd

กลุ่มคำสั่งเป็นรูป `azd ai skill` (เอกพจน์)เมตาดาต้าส่วนหน้า `name` ต้องตรงกับชื่อทักษะ
ดังนั้นให้ใช้สำเนาโฟลเดอร์ที่ `name` ตรงกับทักษะที่คุณสร้าง

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` จะไม่เปลี่ยนเวอร์ชันที่มีอยู่ แต่จะสร้างเวอร์ชันถัดไป `--set-default-version` เปลี่ยน
ค่าเริ่มต้นสำหรับการย้อนกลับ

### ใช้ SDK

`manage_skill.py` ใช้ `project.beta.skills`โดยจะบีบอัดโฟลเดอร์เป็นไฟล์ zip (โดยมี `SKILL.md` ที่รากของไฟล์เก็บถาวร
ราก)ตรวจสอบชื่อ แล้วอัปโหลด

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

การอัปโหลดเวอร์ชันจะกำหนดให้เป็นค่าเริ่มต้นด้วย ดังนั้นให้เรียกใช้ `default` เมื่อต้องการย้อนกลับ

### แนบกับเอเจนต์แล้วถามคำถาม

การแนบต้องใช้ภูมิภาคและโปรเจกต์ที่รองรับ harness ของ Microsoft Copilot (ตัวอย่าง)ตรึง
เวอร์ชันไว้ เพื่อไม่ให้เอเจนต์เปลี่ยนตามค่าเริ่มต้น:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

คำตอบทำตามรายการตรวจสอบของทักษะ รวมถึงขั้นตอนด้านความปลอดภัยในเวอร์ชัน 2 เอเจนต์ Harness
เข้าถึงได้ผ่านปลายทางเอเจนต์ของตนเองเท่านั้น และต้องมีการสนทนาในการเรียกใช้ทุกครั้ง ซึ่ง
`ask` จัดการให้

## 4. ล้างข้อมูล

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

ลบเอเจนต์ทักษะด้วย API ของ agents (`force`)แล้วลบการปรับใช้โมเดลการฝังเวกเตอร์:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## การแก้ไขปัญหา

| อาการ | วิธีแก้ไข |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | ใช้ `--sku-name GlobalStandard`. |
| เซสชันที่สองของ Alice จำข้อมูลไม่ได้ | การดึงข้อมูลทำงานแบบไม่พร้อมกัน ให้รอนานกว่า `MEMORY_UPDATE_DELAY`หรือเพิ่ม `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` ล้มเหลวพร้อมข้อผิดพลาดการรับรองความถูกต้อง | azd มีการลงชื่อเข้าใช้แยกต่างหาก ให้เรียกใช้ `azd auth login`สคริปต์ SDK ใช้ `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | ใช้ `get_openai_client(agent_name=...)` เป็น `manage_skill.py ask` เช่นกัน |
| `conversation parameter is required` | สร้างการสนทนาก่อน แล้วส่ง ID ของการสนทนานั้น |
| การอัปโหลดทักษะถูกปฏิเสธ | ไม่มีเครื่องหมายอัญประกาศ `name` และ `description`ชื่อเท่ากับชื่อทักษะ และมีไฟล์ได้ไม่เกิน 512 ไฟล์ |

## สิ่งที่ตรวจสอบแล้ว

**ทดสอบจริง (10 ธันวาคม 2026 โปรเจกต์ใช้แล้วทิ้งใน North Central US):** การสร้างการปรับใช้โมเดลการฝังเวกเตอร์
ที่เก็บหน่วยความจำและเอเจนต์ การเรียกคืนข้อมูลข้ามบทสนทนาสำหรับผู้ใช้หนึ่งราย และการแยกข้อมูลของผู้ใช้อีกรายออกจากกัน
`search_memories`, `delete_scope`การลบที่เก็บและเอเจนต์ การสร้างทักษะด้วย SDK เวอร์ชันที่สอง การแสดงรายการ
เวอร์ชัน การสลับค่าเริ่มต้น การแนบกับเอเจนต์ harness ของ Copilot การ `ask`หนึ่งรายการ และการลบการปรับใช้โมเดลการฝังเวกเตอร์
การลบการปรับใช้

**ยังไม่ได้ตรวจสอบด้วยการทดสอบจริง:** คำสั่ง `azd ai skill` คำสั่ง (การรับรองความถูกต้องของ azd ล้มเหลวใน
สภาพแวดล้อมทดสอบ จึงตรวจสอบแบบออฟไลน์โดยอ้างอิงเฉพาะวิธีใช้ CLI), `azd ai skill download`และ
การแนบทักษะกับชุดเครื่องมือ

**ตรวจสอบแบบออฟไลน์:** `tests/test_memory_and_skills.py` ตรวจสอบเมตาดาต้าส่วนหน้าของทักษะและเวอร์ชัน คำสั่งใน README
และตัวช่วยตัวอย่าง โดยไม่เชื่อมต่อเครือข่าย

## แหล่งข้อมูล

- [หน่วยความจำใน Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [สร้างและใช้หน่วยความจำ](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [ทักษะ](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [ใช้เครื่องมือและทักษะกับ harness ของ Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [กำหนดการเลิกใช้งานโมเดล](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [รูปแบบ Agent Skills](https://agentskills.io)

## ขั้นตอนถัดไป

กลับไปที่ [บทเรียน 5](../lesson-5-hosted-agents-production/README.md) สำหรับการจัดเก็บการสนทนา หรือ
ไปที่ [บทเรียน 6](../lesson-6-toolbox/README.md) เพื่อกำกับดูแลเครื่องมือและแนบทักษะกับชุดเครื่องมือ

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->