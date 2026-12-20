# บทเรียน 6: Microsoft Toolbox — เครื่องมือที่มีการกำกับดูแลสำหรับเอเจนต์

โดย [บทเรียน 5](../lesson-5-hosted-agents-production/README.md) เอเจนต์ที่โฮสต์ของคุณทำงานใน
สภาพแวดล้อมการใช้งานจริงพร้อมแนวทางด้านพื้นที่จัดเก็บและการกำกับดูแลที่องค์กรของคุณต้องการ แต่ลองย้อนดู
เอเจนต์จากบทเรียน 4: เครื่องมือทุกชิ้นถูก **เขียนกำหนดไว้ตายตัว** ใน `main.py` — URL ของ Microsoft Learn MCP, vector store สำหรับ file-search และอื่น ๆ วิธีนี้ใช้ได้กับเอเจนต์หนึ่งตัว แต่
ไม่ **ได้** ขยายขนาดไปยัง
องค์กรที่มีเอเจนต์และทีมหลายสิบทีมได้

บทเรียนนี้จะแนะนำ **Microsoft Toolbox**: วิธีที่ Foundry ให้คุณกำหนดชุด
เครื่องมือ **เพียงครั้งเดียว**, จัดการเครื่องมือเหล่านั้น **จากส่วนกลาง**, และเปิดให้เอเจนต์ทุกตัวใช้งานผ่าน **ปลายทางเดียวที่
มีการกำกับดูแล**. บริการ [Toolbox พร้อมใช้งานทั่วไปแล้ว](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
เครื่องมือแต่ละรายการและการผสานรวมกับไคลเอ็นต์อาจมีสถานะการเผยแพร่ที่แตกต่างกัน

## วัตถุประสงค์การเรียนรู้

เมื่อจบบทเรียนนี้ คุณจะสามารถทำสิ่งต่อไปนี้ได้:

- อธิบายปัญหาเครื่องมือกระจัดกระจายที่ Toolbox ช่วยแก้ไข
- อธิบายวิธีสร้าง ค้นหา ใช้งาน และกำกับดูแลเครื่องมือใน toolbox
- **สร้าง** เวอร์ชันของ toolbox ด้วย Foundry SDK
- **ใช้งาน** toolbox จากเอเจนต์ Microsoft Agent Framework ในเครื่องผ่าน MCP endpoint เดียว
- ใช้ **การกำหนดเวอร์ชัน** เพื่อเผยแพร่การเปลี่ยนแปลงเครื่องมือโดยไม่ต้องเปลี่ยนโค้ดหรือปรับใช้เอเจนต์ใหม่
- ใช้ **การกำกับดูแล**: RBAC การแทรกข้อมูลประจำตัว และนโยบายควบคุม (RAI) นโยบาย

---

## ข้อกำหนดเบื้องต้น

1. ทำ [บทเรียน 4](../lesson-4-agentdeployment/README.md) และควรทำ
   [บทเรียน 5](../lesson-5-hosted-agents-production/README.md).
2. โปรเจกต์ **Microsoft Foundry** ที่มีสิทธิ์สร้างและจัดการทรัพยากร toolbox
3. **Azure CLI** ผ่านการยืนยันตัวตนแล้ว: `az login`. ตัวอย่างนี้ขอโทเค็นสำหรับ
   `https://ai.azure.com/.default` โดยใช้ข้อมูลประจำตัวนักพัฒนาของคุณ
4. **Python 3.12+** พร้อมติดตั้ง dependencies ของหลักสูตรแล้ว (`python -m pip install -r requirements.txt`
   จากไดเรกทอรีรากของ repository).
5. การปรับใช้โมเดล (ตัวอย่างเช่น `gpt-5.1`). ในไดเรกทอรีราก `.env`ให้ตั้งค่า `FOUNDRY_PROJECT_ENDPOINT`
   เป็น project endpoint ของคุณ และ `FOUNDRY_MODEL` เป็น **ชื่อการปรับใช้**.

---

## 1. ปัญหา: เครื่องมือกระจัดกระจาย

เอเจนต์ตัวเดียวอาจพึ่งพาเครื่องมือจำนวนมาก ไม่ว่าจะเป็น REST API, MCP server, connector และ flow ซึ่งแต่ละรายการ
มีรูปแบบการตรวจสอบสิทธิ์และทีมเจ้าของของตนเอง เมื่อขยายการใช้งานทั่วทั้งองค์กร:

- ทีมต่าง ๆ **สร้างเครื่องมือเดียวกันขึ้นมาใหม่** แยกกันเอง
- **ข้อมูลประจำตัวซ้ำซ้อน** อยู่ในเอเจนต์และ repository ต่าง ๆ
- **การกำกับดูแลไม่สม่ำเสมอ** — เอเจนต์แต่ละตัวบังคับใช้ (หรือละเลย) นโยบายด้วยตนเอง
- นักพัฒนา **มองเห็นได้น้อยมาก** ว่าเครื่องมือใดมีอยู่หรือใครกำลังใช้งาน

นักพัฒนาติดขัด ไม่ใช่เพราะโมเดลไม่มีความสามารถ แต่เพราะ **การผสานรวมเครื่องมือกลายเป็น
คอขวด**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

องค์กรมีโครงสร้างพื้นฐานอยู่แล้ว ทั้ง gateway, คลังข้อมูลประจำตัว, นโยบาย และการสังเกตการณ์ระบบ
สิ่งที่ขาดไปคือประสบการณ์สำหรับนักพัฒนาที่รวบรวมสิ่งเหล่านี้ให้เป็นสิ่งที่ **นำกลับมาใช้ซ้ำได้
ค้นพบได้ และมีการกำกับดูแลเป็นค่าเริ่มต้น**. นั่นคือ Toolbox

---

## 2. Toolbox คืออะไร

A **Toolbox** คือ **ทรัพยากร Foundry ที่มีการจัดการ**. คุณกำหนดชุดเครื่องมือที่คัดสรรแล้วเพียงครั้งเดียว จัดการ
เครื่องมือเหล่านั้นจากส่วนกลางใน Foundry และเปิดให้ใช้งานผ่าน **MCP endpoint เดียวที่เข้ากันได้** ซึ่งเอเจนต์ทุกตัว
สามารถใช้งานได้ ขณะทำงาน แพลตฟอร์มจะจัดการ **การแทรกข้อมูลประจำตัว การรีเฟรชโทเค็น และ
การบังคับใช้นโยบายระดับองค์กร**.

เนื่องจาก toolbox เป็นทรัพยากรที่มีการจัดการ คุณจึงเพิ่ม ลบ หรือกำหนดค่าเครื่องมือใหม่ได้ **โดยไม่ต้อง
เปลี่ยนโค้ดในเอเจนต์** — เอเจนต์จะเชื่อมต่อกับ endpoint เดิมเสมอ

เอกสาร [ภาพรวมของ Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
อธิบายวิธีทำงานกับเครื่องมือไว้สี่แบบ:

| หลักการ | สิ่งที่ทำได้ |
|--------|-----------------|
| **สร้าง** | เลือกเครื่องมือ กำหนดค่าการเชื่อมต่อ แล้วเผยแพร่เวอร์ชัน |
| **ค้นหา** | ใช้การค้นหาเครื่องมือเพื่อหาเครื่องมือที่เกี่ยวข้อง โดยไม่ต้องแสดงรายการคำจำกัดความทุกชุดในคำขอแต่ละครั้งไปยังโมเดล |
| **ใช้งาน** | เชื่อมต่อเอเจนต์กับ MCP endpoint เดียวเพื่อค้นหาและเรียกใช้เครื่องมือ |
| **กำกับดูแล** | จัดการการเข้าถึง นโยบาย และการเลื่อนระดับเวอร์ชันจากส่วนกลาง |

ช่องทางการใช้งาน **เปิดกว้าง**: รันไทม์หรือไคลเอ็นต์ที่เข้ากันได้กับ MCP ทุกชนิดสามารถใช้ toolbox ได้ เช่น
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio หรือ
โค้ดที่กำหนดเอง

Toolbox ใช้ร่วมกันได้กับเอเจนต์ทุกประเภท ไม่ได้จำกัดไว้สำหรับเอเจนต์ที่โฮสต์เท่านั้น
เอเจนต์แบบ prompt ที่ใช้ Microsoft Copilot harness **(รุ่นพรีวิว)** สามารถเรียกใช้ toolbox ได้ แต่
ข้อมูลประจำตัวของอินสแตนซ์ต้องมีบทบาท **Foundry User** ในโปรเจกต์ โดยแยกจากบทบาทของผู้ใช้ของคุณ
กำหนดบทบาทนี้หลังจากสร้างเอเจนต์แล้วเท่านั้น ดู
[ข้อกำหนดเบื้องต้นด้านข้อมูลประจำตัวของ harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### ประเภทเครื่องมือที่ toolbox สามารถมีได้

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · การอ้างอิง Skill (รุ่นพรีวิว)รวมถึง
**Guardrail (RAI) นโยบาย** ที่นำไปใช้ในระดับ toolbox

> **เคล็ดลับ:** ใช้ชื่อที่แตกต่างกันและคำอธิบายที่ชัดเจน เพื่อให้โมเดลแยกแยะเครื่องมือที่คล้ายกันได้
> ดู [คู่มือ toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> เพื่อดูการรองรับตามเครื่องมือ ภูมิภาค โมเดล และไคลเอ็นต์

---

## 3. สร้าง toolbox

ใช้ `azure-ai-projects` แพ็กเกจของหลักสูตร แล้วใช้ `project.toolboxes.create_version` และคลาสเครื่องมือเฉพาะสำหรับ toolbox ตัวอย่างต่อไปนี้จะเผยแพร่เวอร์ชันที่มีการค้นหาเอกสาร
Microsoft Learn แบบอ่านอย่างเดียว
การค้นหาเอกสาร Microsoft Learn **การเรียกใช้ตัวอย่างนี้จะเขียนข้อมูลลงในโปรเจกต์ Foundry ของคุณ**. หากคุณมี
toolbox อยู่แล้ว ให้ข้ามขั้นตอนนี้แล้วใช้ consumer endpoint ของ toolbox นั้น

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

เซิร์ฟเวอร์ Learn MCP สาธารณะไม่จำเป็นต้องใช้ข้อมูลประจำตัวสำหรับบริการปลายทาง หากเป็นเซิร์ฟเวอร์ที่มีการป้องกัน
ให้กำหนดค่า **การเชื่อมต่อ** ของ Foundry และอ้างอิง `project_connection_id`ของการเชื่อมต่อนั้น อย่าใส่ API
key ไว้ในเอเจนต์ คุณยังจัดการ toolbox ผ่าน REST API ได้ด้วย `azd`หรือ Foundry Toolkit

---

## 4. ใช้ toolbox จากเอเจนต์ของคุณ

Toolbox เปิดเผย **MCP endpoint**. มีรูปแบบการใช้งานสองแบบ:

| บทบาท | Endpoint | ใช้เมื่อใด |
|------|----------|-------------|
| **ผู้ใช้ toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | เชื่อมต่อเอเจนต์ โดยจะแสดง **เวอร์ชันเริ่มต้น**. |
| **นักพัฒนา toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | ทดสอบเวอร์ชันที่ระบุ ก่อนเลื่อนระดับ |

> **เชื่อมต่อเอเจนต์กับ *consumer* endpoint.** เนื่องจากจะแสดงเวอร์ชันเริ่มต้นเสมอ คุณจึง
> สามารถเลื่อนระดับเวอร์ชันใหม่ได้ **โดยไม่ต้องเปลี่ยนโค้ดเอเจนต์หรือปรับใช้ใหม่**.

### เชื่อมต่อเอเจนต์ในเครื่องโดยใช้

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) ซึ่งใช้ `FoundryToolbox`ที่มาจากแพ็กเกจ
รุ่นก่อนเผยแพร่ `agent-framework-foundry-hosting` ซึ่งแตกต่างจาก MCP tool ที่โฮสต์และเรียกใช้โดยบริการโมเดล
อะแดปเตอร์นี้ทำงานในกระบวนการของเอเจนต์ โดยจะตรวจสอบสิทธิ์ทั้ง **การ** ค้นหาเครื่องมือและการเรียกใช้เครื่องมือ
และแมปการตั้งค่าการอนุมัติรายเครื่องมือของ toolbox ไปเป็นคำขออนุมัติของ Agent Framework

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

ตั้งค่าตัวแปรเหล่านี้ในไดเรกทอรีราก `.env`. ใช้ HTTPS endpoint ที่เชื่อถือได้ของ toolbox ของคุณเอง:
อะแดปเตอร์จะส่งโทเค็น bearer ของ Foundry ไปยัง URL นั้น

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **ตรวจสอบก่อน.** ใช้ไคลเอ็นต์ MCP ที่ผ่านการยืนยันตัวตน พร้อม **เวอร์ชันที่ระบุ** endpoint และ
> `tools/list` เพื่อตรวจสอบชื่อเครื่องมือ การแสดงรายการเป็นการยืนยันว่าค้นพบได้ ไม่ได้ยืนยันการเข้าถึงบริการปลายทาง: ให้ทดสอบการเรียกใช้เครื่องมือ
> แบบอ่านอย่างเดียวก่อนเลื่อนระดับเวอร์ชัน

### เรียกใช้ตัวอย่างการใช้งาน

จากไดเรกทอรีรากของ repository:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

เปิด URL ของ DevUI ในเครื่องที่แสดงสำหรับพอร์ต **8096**. หากระบบถาม ให้ใช้โทเค็น DevUI ที่แสดงใน
เทอร์มินัลของคุณ ซึ่งใช้ได้เฉพาะเซสชันในเครื่องนี้เท่านั้น สำหรับตัวอย่างข้างต้น ให้ถามว่า “ค้นหาใน Microsoft
Learn เกี่ยวกับข้อกำหนดเบื้องต้นสำหรับ Foundry toolbox” ตรวจสอบชื่อเครื่องมือและอาร์กิวเมนต์ก่อน
อนุมัติการค้นหา หากการค้นพบหรือการเรียกใช้แสดงผลเป็น `401` หรือ `403`ให้ตรวจสอบว่าข้อมูลประจำตัวใด
เข้าถึง toolbox และแยกตรวจสอบว่าการเชื่อมต่อใดเข้าถึงบริการปลายทางของ toolbox

หากต้องการตรวจสอบการเชื่อมต่อของตัวอย่าง **โดยไม่ใช้ Azure**, ให้เรียกใช้ `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
โดยใช้ MCP server แบบ loopback และโทเค็นจำลอง ไม่ใช่โปรเจกต์ Foundry

---

## 5. การกำหนดเวอร์ชัน: เผยแพร่การเปลี่ยนแปลงเครื่องมืออย่างปลอดภัย

การกำหนดเวอร์ชันของ Toolbox ช่วยให้คุณควบคุมได้อย่างชัดเจนว่าการเปลี่ยนแปลงจะมีผลเมื่อใด:

1. **สร้าง** เวอร์ชัน toolbox ใหม่ที่มีชุดเครื่องมือซึ่งอัปเดตแล้ว
2. **ทดสอบ** กับ (นักพัฒนา) endpoint เฉพาะเวอร์ชัน
3. **เลื่อนระดับ** ไปยัง `default_version` เมื่อพร้อมแล้ว

เอเจนต์ทุกตัวที่ชี้ไปยัง **consumer** endpoint จะใช้เวอร์ชันที่เลื่อนระดับแล้วโดยอัตโนมัติ — **ไม่ต้อง
เปลี่ยนโค้ดและไม่ต้องปรับใช้ใหม่**. (เวอร์ชันแรกที่คุณสร้างจะถูกเลื่อนระดับเป็นค่าเริ่มต้นโดยอัตโนมัติ)

นี่คือรูปแบบการกำกับดูแลเครื่องมือที่เทียบเท่ากับการปรับใช้แบบ blue/green: คุณตรวจสอบการเปลี่ยนแปลงแยกต่างหากก่อน
จากนั้นเปลี่ยนค่าเริ่มต้นให้ผู้ใช้ทั้งหมดพร้อมกัน

---

## 6. การกำกับดูแล: Toolbox ช่วยเพิ่มการควบคุมอย่างไร

Toolbox มี **การกำกับดูแลเป็นค่าเริ่มต้น**. กลไกการกำกับดูแลที่ควรรู้มีดังนี้:

- **RBAC.** กำหนดบทบาท **Foundry User** ในโปรเจกต์ของ toolbox ให้กับ **นักพัฒนา** ที่
  จัดการเวอร์ชัน และในกรณีของโฟลว์ OAuth ให้กับ **ผู้ใช้ปลายทาง** ที่มีการพร็อกซีข้อมูลประจำตัว
  เอเจนต์แบบ prompt ต้องกำหนดบทบาทนี้ให้กับข้อมูลประจำตัวของอินสแตนซ์ด้วย สำหรับเอเจนต์ที่โฮสต์
  ให้ตรวจสอบข้อมูลประจำตัวที่เรียกใช้และข้อกำหนดการตรวจสอบสิทธิ์ของการเชื่อมต่อ อย่าคิดเอาเองว่า
  สิทธิ์ของนักพัฒนาจะถูกส่งต่อไปยังรันไทม์
- **ข้อมูลประจำตัวจากส่วนกลาง.** ข้อมูลประจำตัวของเครื่องมือจะอยู่ใน **การเชื่อมต่อ**, ของ Foundry ไม่ใช่ในโค้ดเอเจนต์
  หรือ `.env` ไฟล์ แพลตฟอร์มจะแทรกข้อมูลเหล่านี้และรีเฟรชโทเค็นขณะรันไทม์
- **Guardrails (นโยบาย RAI).** แนบนโยบาย AI ที่มีความรับผิดชอบซึ่งระบุชื่อไว้กับเวอร์ชัน toolbox ผ่าน
  `policies.rai_config.rai_policy_name`. นโยบายนี้ทำงานใน **ระดับ toolbox**, แยกจากตัวกรองเนื้อหาระดับโมเดลหรือ
  โดยตรวจคัดกรองอินพุตและเอาต์พุตของเครื่องมือ
- **การอนุมัติ MCP.** `tools/list` รายงานนโยบายรายเครื่องมือ โดย endpoint ของ toolbox **ไม่ได้**
  บล็อกการเรียกใช้ `tools/call` สำหรับ `require_approval="always"`: รันไทม์ของ **เอเจนต์** ต้องหยุดรอ
  การตัดสินใจของผู้ใช้ก่อนการเรียกใช้แต่ละครั้ง อย่าแทนที่นโยบาย metadata ของอะแดปเตอร์ด้วยตัวเลือก “ไม่ต้องขออนุมัติ” สำหรับทุกกรณี ดู
  รายละเอียดได้ที่ [บังคับใช้การอนุมัติเครื่องมือ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **เครือข่ายส่วนตัว.** Toolbox รองรับการกำหนดค่าเครือข่ายเสมือนสำหรับองค์กรที่ต้องการ
  ให้การรับส่งข้อมูลอยู่ภายในเครือข่ายของตน
- **การมองเห็น.** เนื่องจากมีการจัดทำแค็ตตาล็อกเครื่องมือจากส่วนกลาง ในที่สุดคุณก็จะมีรายการที่ชัดเจนว่าเครื่องมือใด
  มีอยู่และมีใครใช้งานบ้าง

---

## แบบฝึกปฏิบัติ

1. **ปรับโครงสร้างบทเรียน 4.** เอเจนต์ในบทเรียน 4 เขียนเครื่องมือ Microsoft Learn MCP ไว้ตายตัว ลองร่างวิธีที่คุณจะ
   ย้ายเครื่องมือนั้นไปไว้ใน `agent-tools` toolbox แล้วเปลี่ยนปลายทางที่ `main.py` ให้ชี้ไปยัง consumer
   endpoint ของ toolbox มีอะไรเปลี่ยนแปลงใน `main.py`? แล้วอะไรจะไม่อยู่ที่นั่นอีกต่อไป
2. **ออกแบบการเพิ่มเวอร์ชัน.** คุณต้องเพิ่ม Web Search tool ลงใน toolbox ที่ใช้งานจริงโดยมีเอเจนต์ห้าตัวใช้อยู่ อธิบายลำดับการสร้าง → ทดสอบ → เลื่อนระดับ และอธิบายว่าเหตุใดเอเจนต์ทั้งห้าตัว
   จึงไม่จำเป็นต้องปรับใช้ใหม่
   เอเจนต์ทั้งห้าไม่ต้องปรับใช้ใหม่
3. **เลือกข้อมูลประจำตัวสำหรับการตรวจสอบสิทธิ์.** สำหรับเอเจนต์ที่โฮสต์ซึ่งเรียกใช้ MCP tool ที่ใช้ OAuth ผ่าน
   toolbox ให้ระบุว่าข้อมูลประจำตัวใดต้องมีบทบาท **Foundry User** และเพราะเหตุใด
4. **ตำแหน่งของ Guardrail.** อธิบายความแตกต่างระหว่างตัวกรองเนื้อหาระดับโมเดลกับ
   guardrail ของ toolbox และยกตัวอย่างสถานการณ์หนึ่งกรณีที่จำเป็นต้องใช้ guardrail ของ toolbox โดยเฉพาะ

---

## เกี่ยวข้องกัน: skills

toolbox ใช้สำหรับแชร์ **เครื่องมือ** (สิ่งที่เอเจนต์เรียกใช้ได้)ส่วน **skill** ใช้แชร์ **คำแนะนำ** (แพ็กเกจความรู้ที่มีเวอร์ชันและเอเจนต์ทำตาม). [บทเรียน 14](../lesson-14-memory-and-skills/README.md) (รุ่นพรีวิว) เปรียบเทียบทั้งสองอย่างและแสดงวิธีสร้างและกำหนดเวอร์ชันของ skill

---

## แหล่งข้อมูล

- [สร้าง ทดสอบ และปรับใช้ toolbox ใน Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [แค็ตตาล็อกเครื่องมือ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — ผู้ให้บริการ Microsoft Foundry (tools)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [ภาพรวม Guardrails](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [เริ่มต้นใช้งาน Foundry ใน VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [ภาพรวม Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [เอเจนต์แบบ prompt ใน Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ใช้ Microsoft Copilot harness กับเอเจนต์แบบ prompt (รุ่นพรีวิว)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [ประกาศ Microsoft Copilot harness และความทนทานของเอเจนต์ที่โฮสต์](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [เอเจนต์ที่ขับเคลื่อนโดย Microsoft Copilot harness ใน Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [เปรียบเทียบเอเจนต์แบบประกาศและเอเจนต์เอนจินแบบกำหนดเองสำหรับ Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [การผสานรวม Microsoft Agent Framework กับ Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**ก่อนหน้า:** [บทเรียนที่ 5 — เอเจนต์ที่โฮสต์ในสภาพแวดล้อมการใช้งานจริง](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **ถัดไป:** [บทเรียนที่ 7 — เอเจนต์หลายตัวและ A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->