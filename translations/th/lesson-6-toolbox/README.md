# บทเรียนที่ 6: Microsoft Toolbox — เครื่องมือที่มีการกำกับดูแลสำหรับเอเจนต์

โดย [บทเรียนที่ 5](../lesson-5-hosted-agents-production/README.md) เอเจนต์ที่โฮสต์ของคุณทำงานใน
สภาพแวดล้อมจริงพร้อมแนวทางด้านพื้นที่จัดเก็บและการกำกับดูแลตามที่องค์กรต้องการ แต่ลองย้อนดู
เอเจนต์จากบทเรียนที่ 4: เครื่องมือทุกชิ้นถูก **กำหนดตายตัว** ไว้ใน `main.py` — URL ของ Microsoft Learn MCP, vector store สำหรับค้นหาไฟล์ และอื่น ๆ วิธีนี้ใช้ได้กับเอเจนต์ตัวเดียว แต่
ที่เก็บเวกเตอร์สำหรับค้นหาไฟล์ และอื่น ๆ วิธีนี้ใช้ได้กับเอเจนต์ตัวเดียว แต่ไม่ **ไม่** รองรับการขยายไปยัง
องค์กรที่มีเอเจนต์และทีมหลายสิบทีม

บทเรียนนี้จะแนะนำ **Microsoft Toolbox**: วิธีที่ Foundry ใช้ให้คุณกำหนดชุด
เครื่องมือ **เพียงครั้งเดียว**, จัดการเครื่องมือเหล่านั้น **จากส่วนกลาง**, และเปิดให้เอเจนต์ใดก็ได้ใช้งานผ่าน **ปลายทางเดียวที่
มีการกำกับดูแล**. บริการ [Toolbox พร้อมใช้งานทั่วไปแล้ว](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
เครื่องมือแต่ละรายการและการผสานรวมกับไคลเอ็นต์อาจมีสถานะการเผยแพร่ที่แตกต่างกัน

## วัตถุประสงค์การเรียนรู้

เมื่อจบบทเรียนนี้ คุณจะสามารถทำสิ่งต่อไปนี้ได้:

- อธิบายปัญหาเครื่องมือกระจัดกระจายที่ Toolbox ช่วยแก้ไข
- อธิบายวิธีสร้าง ค้นหา ใช้งาน และกำกับดูแลเครื่องมือใน toolbox
- **สร้าง** เวอร์ชัน toolbox ด้วย Foundry SDK
- **ใช้งาน** toolbox จากเอเจนต์ Microsoft Agent Framework ภายในเครื่องผ่านปลายทาง MCP เดียว
- ใช้ **การกำหนดเวอร์ชัน** เพื่อเผยแพร่การเปลี่ยนแปลงเครื่องมือโดยไม่ต้องแก้โค้ดเอเจนต์หรือนำไปใช้งานใหม่
- ใช้ **การกำกับดูแล**: RBAC การแทรกข้อมูลรับรอง และนโยบายการป้องกัน (RAI) ต่าง ๆ

---

## ข้อกำหนดเบื้องต้น

1. เรียนจบ [บทเรียนที่ 4](../lesson-4-agentdeployment/README.md) และควรเรียนจบ
   [บทเรียนที่ 5](../lesson-5-hosted-agents-production/README.md).
2. โปรเจกต์ **Microsoft Foundry** ที่มีสิทธิ์สร้างและจัดการทรัพยากร toolbox
3. **Azure CLI** ผ่านการยืนยันตัวตนแล้ว: `az login`. ตัวอย่างนี้ขอโทเค็นสำหรับ
   `https://ai.azure.com/.default` โดยใช้ข้อมูลระบุตัวตนของนักพัฒนา
4. **Python 3.12+** พร้อมติดตั้งการขึ้นต่อกันของหลักสูตรแล้ว (`python -m pip install -r requirements.txt`
   จากไดเรกทอรีรากของ repository).
5. การติดตั้งใช้งานโมเดล (ตัวอย่างเช่น `gpt-5.1`). ในไดเรกทอรีราก `.env`ให้ตั้งค่า `FOUNDRY_PROJECT_ENDPOINT`
   เป็นปลายทางของโปรเจกต์ และ `FOUNDRY_MODEL` เป็นชื่อ **การติดตั้งใช้งาน**.

---

## 1. ปัญหา: เครื่องมือกระจัดกระจาย

เอเจนต์เพียงตัวเดียวอาจต้องพึ่งพาเครื่องมือจำนวนมาก ไม่ว่าจะเป็น REST API, เซิร์ฟเวอร์ MCP, ตัวเชื่อมต่อ และโฟลว์ ซึ่งแต่ละรายการ
มีรูปแบบการยืนยันตัวตนและทีมเจ้าของของตนเอง เมื่อขยายการใช้งานทั่วทั้งองค์กร:

- ทีมต่าง ๆ **สร้างเครื่องมือเดิมซ้ำ** แยกกันโดยอิสระ
- **ข้อมูลรับรองถูกทำซ้ำ** ในเอเจนต์และ repository ต่าง ๆ
- **การกำกับดูแลไม่สอดคล้องกัน** — เอเจนต์แต่ละตัวบังคับใช้ (หรือละเลย) นโยบายด้วยตนเอง
- นอกจากนี้ยัง **มองเห็นได้ไม่มาก** ว่าเครื่องมือใดมีอยู่ หรือใครกำลังใช้งาน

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

องค์กรมีโครงสร้างพื้นฐานอยู่แล้ว ทั้งเกตเวย์ ห้องนิรภัยข้อมูลรับรอง นโยบาย และการสังเกตการณ์
สิ่งที่ขาดไปคือประสบการณ์สำหรับนักพัฒนาที่รวบรวมสิ่งเหล่านี้ให้เป็นสิ่งที่ **นำกลับมาใช้ใหม่ได้
ค้นพบได้ และมีการกำกับดูแลมาให้โดยปริยาย**. สิ่งนั้นคือ Toolbox

---

## 2. Toolbox คืออะไร

A **Toolbox** คือ **ทรัพยากร Foundry ที่มีการจัดการ**. คุณกำหนดชุดเครื่องมือที่คัดสรรไว้เพียงครั้งเดียว จัดการ
จากส่วนกลางใน Foundry และเปิดให้ใช้งานผ่าน **ปลายทางเดียวที่รองรับ MCP** ซึ่ง
เอเจนต์ใดก็ใช้งานได้ ขณะทำงาน แพลตฟอร์มจะจัดการ **การแทรกข้อมูลรับรอง การรีเฟรชโทเค็น และ
การบังคับใช้นโยบายระดับองค์กร**.

เนื่องจาก toolbox เป็นทรัพยากรที่มีการจัดการ คุณจึงเพิ่ม ลบ หรือกำหนดค่าเครื่องมือใหม่ได้ **โดยไม่ต้อง
เปลี่ยนโค้ดในเอเจนต์** — เอเจนต์จะเชื่อมต่อกับปลายทางเดิมเสมอ

เอกสาร [ภาพรวม Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
อธิบายวิธีทำงานกับเครื่องมือไว้สี่แบบ:

| หัวข้อหลัก | สิ่งที่ทำได้ |
|--------|-----------------|
| **สร้าง** | เลือกเครื่องมือ กำหนดค่าการเชื่อมต่อ และเผยแพร่เวอร์ชัน |
| **ค้นหา** | ใช้การค้นหาเครื่องมือเพื่อค้นหาเครื่องมือที่เกี่ยวข้อง โดยไม่ต้องแสดงนิยามทั้งหมดในคำขอแต่ละครั้งที่ส่งให้โมเดล |
| **ใช้งาน** | เชื่อมต่อเอเจนต์กับปลายทางเดียวที่รองรับ MCP เพื่อค้นหาและเรียกใช้เครื่องมือ |
| **กำกับดูแล** | จัดการสิทธิ์การเข้าถึง นโยบาย และการเลื่อนระดับเวอร์ชันจากส่วนกลาง |

พื้นผิวการใช้งานเป็นแบบ **เปิด**: รันไทม์หรือไคลเอ็นต์ใดก็ตามที่รองรับ MCP สามารถใช้ toolbox ได้ ไม่ว่าจะเป็น
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio หรือ
โค้ดที่กำหนดเอง

Toolbox ใช้ร่วมกันได้กับเอเจนต์ทุกประเภท ไม่ได้จำกัดไว้เฉพาะเอเจนต์ที่โฮสต์
เอเจนต์แบบพรอมป์ต์ที่ใช้ Microsoft Copilot harness **(รุ่นพรีวิว)** สามารถเรียกใช้ toolbox ได้ แต่
ข้อมูลระบุตัวตนของอินสแตนซ์นั้นต้องมีบทบาท **Foundry User** ในโปรเจกต์ ซึ่งเป็นคนละส่วนกับบทบาทของผู้ใช้คุณ
กำหนดบทบาทดังกล่าวหลังจากสร้างเอเจนต์แล้วเท่านั้น ดู
[ข้อกำหนดเบื้องต้นเกี่ยวกับข้อมูลระบุตัวตนของ harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### ประเภทเครื่องมือที่ toolbox มีได้

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · การอ้างอิง Skill (รุ่นพรีวิว)รวมถึง
**Guardrail (RAI) นโยบาย** ที่ใช้กับระดับ toolbox

> **เคล็ดลับ:** ใช้ชื่อที่แตกต่างกันและคำอธิบายที่ชัดเจน เพื่อให้โมเดลแยกแยะเครื่องมือที่คล้ายกันได้
> ดู [คู่มือ toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> สำหรับข้อมูลการรองรับแยกตามเครื่องมือ ภูมิภาค โมเดล และไคลเอ็นต์

---

## 3. สร้าง toolbox

ใช้ `azure-ai-projects` แพ็กเกจ `project.toolboxes.create_version` ของหลักสูตร และคลาสเครื่องมือเฉพาะของ toolbox
ตัวอย่างต่อไปนี้เผยแพร่เวอร์ชันที่มีการค้นหาเอกสาร Microsoft Learn แบบอ่านอย่างเดียว
การค้นหาเอกสาร Microsoft Learn **การเรียกใช้จะเขียนข้อมูลลงในโปรเจกต์ Foundry ของคุณ**. หากคุณมี
toolbox อยู่แล้ว ให้ข้ามขั้นตอนนี้และใช้ปลายทางสำหรับผู้ใช้งานของ toolbox นั้น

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

เซิร์ฟเวอร์ Learn MCP สาธารณะไม่จำเป็นต้องใช้ข้อมูลรับรองสำหรับบริการปลายทาง หากเป็นเซิร์ฟเวอร์ที่มีการป้องกัน
ให้กำหนดค่า **การเชื่อมต่อ** ของ Foundry แล้วอ้างอิงการเชื่อมต่อนั้นใน `project_connection_id`; อย่าใส่ API
คีย์ไว้ในเอเจนต์ของคุณ นอกจากนี้ คุณยังจัดการ toolbox ด้วย REST API ได้ `azd`หรือใช้ Foundry Toolkit

---

## 4. ใช้ toolbox จากเอเจนต์ของคุณ

Toolbox เปิดเผย **ปลายทาง MCP**. มีรูปแบบการใช้งานสองแบบ:

| บทบาท | ปลายทาง | ใช้เมื่อใด |
|------|----------|-------------|
| **ผู้ใช้ toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | เชื่อมต่อเอเจนต์ โดยจะให้บริการ **เวอร์ชันเริ่มต้น**. |
| **นักพัฒนา toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | ทดสอบเวอร์ชันที่ระบุก่อนเลื่อนระดับ |

> **เชื่อมต่อเอเจนต์กับ *ปลายทางสำหรับผู้ใช้* เนื่องจากปลายทางนี้ให้บริการเวอร์ชันเริ่มต้นเสมอ คุณจึง.** เลื่อนระดับเวอร์ชันใหม่ได้
> โดยไม่ต้องเปลี่ยนโค้ดเอเจนต์หรือนำไปใช้งานใหม่ **เชื่อมต่อเอเจนต์ในเครื่อง**.

### ใช้

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) ซึ่งมาจากแพ็กเกจ `FoundryToolbox`รุ่นก่อนเผยแพร่
ต่างจากเครื่องมือ MCP ที่โฮสต์และเรียกใช้โดยบริการโมเดล `agent-framework-foundry-hosting` อะแดปเตอร์นี้ทำงานในโพรเซสของเอเจนต์คุณ โดยจะยืนยันตัวตนทั้ง
การค้นหาเครื่องมือและการเรียกใช้เครื่องมือ **ทั้งสองอย่าง** และแมปการตั้งค่าการอนุมัติแยกตามเครื่องมือของ toolbox ให้เป็นคำขออนุมัติของ Agent Framework
ตั้งค่าตัวแปรเหล่านี้ในไดเรกทอรีรากของคุณ

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

. ใช้ปลายทาง HTTPS ที่เชื่อถือได้ของ toolbox ของคุณเอง: `.env`อะแดปเตอร์จะส่งโทเค็น bearer ของ Foundry ไปยัง URL นั้น
ยืนยันให้แน่ใจก่อน

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **ใช้ไคลเอ็นต์ MCP ที่ยืนยันตัวตนแล้วร่วมกับปลายทาง.** สำหรับเวอร์ชันที่ระบุ **และ** เพื่อตรวจสอบชื่อเครื่องมือ การแสดงรายการยืนยันได้เพียงว่าค้นพบเครื่องมือแล้ว ไม่ได้ยืนยันการเข้าถึงบริการปลายทาง ให้ทดสอบ
> `tools/list` การเรียกใช้เครื่องมือแบบอ่านอย่างเดียวก่อนเลื่อนระดับเวอร์ชัน
> เรียกใช้ตัวอย่างการใช้งาน

### จากไดเรกทอรีรากของ repository:

เปิด URL ของ DevUI ในเครื่องที่แสดงสำหรับพอร์ต

```bash
python lesson-6-toolbox/toolbox_agent.py
```

หากมีข้อความแจ้ง ให้ใช้โทเค็น DevUI ที่แสดงใน **8096**. เทอร์มินัลของคุณ โทเค็นนี้ใช้ได้เฉพาะเซสชันในเครื่องปัจจุบันเท่านั้น สำหรับตัวอย่างด้านบน ให้ถามว่า “ค้นหาใน Microsoft
Learn เกี่ยวกับข้อกำหนดเบื้องต้นสำหรับ Foundry toolbox” ตรวจสอบชื่อเครื่องมือและอาร์กิวเมนต์ก่อน
อนุมัติการค้นหา หากการค้นหาหรือการเรียกใช้แสดงผลเป็น
หรือ `401` ให้ตรวจสอบว่าข้อมูลระบุตัวตนใด `403`เข้าถึง toolbox และแยกตรวจสอบด้วยว่าการเชื่อมต่อใดเข้าถึงบริการปลายทาง
ตรวจสอบการเชื่อมต่อของตัวอย่าง

โดยไม่ใช้ Azure **ให้เรียกใช้**, โดยใช้เซิร์ฟเวอร์ MCP แบบ loopback และโทเค็นสังเคราะห์ ไม่ใช่โปรเจกต์ Foundry `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
5. การกำหนดเวอร์ชัน: เผยแพร่การเปลี่ยนแปลงเครื่องมืออย่างปลอดภัย

---

## การกำหนดเวอร์ชันของ Toolbox ช่วยให้คุณควบคุมได้อย่างชัดเจนว่าการเปลี่ยนแปลงจะมีผลเมื่อใด:

สร้าง

1. **เวอร์ชัน toolbox ใหม่ที่มีชุดเครื่องมือซึ่งอัปเดตแล้ว** ทดสอบ
2. **กับปลายทาง** สำหรับนักพัฒนา (เฉพาะเวอร์ชัน) เลื่อนระดับ
3. **เป็น** เมื่อคุณพร้อม `default_version` เอเจนต์ทุกตัวที่ชี้ไปยัง

ปลายทางสำหรับผู้ใช้ **จะได้รับเวอร์ชันที่เลื่อนระดับแล้วโดยอัตโนมัติ —** ไม่ต้อง **เปลี่ยนโค้ดและไม่นำไปใช้งานใหม่
เวอร์ชันแรกที่คุณสร้างจะถูกเลื่อนระดับเป็นค่าเริ่มต้นโดยอัตโนมัติ**. (การทำเช่นนี้เทียบได้กับการปรับใช้แบบ blue)

green สำหรับการกำกับดูแลเครื่องมือ: คุณตรวจสอบการเปลี่ยนแปลงแยกต่างหาก/แล้วจึงสลับค่าเริ่มต้นให้ผู้ใช้งานทั้งหมดพร้อมกัน
6. การกำกับดูแล: Toolbox ช่วยเพิ่มการควบคุมอย่างไร

---

## Toolbox มี

การกำกับดูแลมาให้โดยปริยาย **สิ่งที่ควรรู้เกี่ยวกับกลไกการกำกับดูแล:**. RBAC

- **กำหนดบทบาท.** Foundry User **ในโปรเจกต์ของ toolbox ให้กับ** นักพัฒนา **ผู้ที่** จัดการเวอร์ชัน และในกรณีโฟลว์ OAuth ให้กับ
  ผู้ใช้ปลายทางแต่ละคน **ซึ่งมีข้อมูลระบุตัวตนถูกส่งต่อผ่านพร็อกซี** เอเจนต์แบบพรอมป์ต์ยังต้องกำหนดบทบาทนี้ให้กับข้อมูลระบุตัวตนของอินสแตนซ์ด้วย สำหรับเอเจนต์ที่โฮสต์
  ให้ตรวจสอบข้อมูลระบุตัวตนที่ใช้เรียกและข้อกำหนดการยืนยันตัวตนของการเชื่อมต่อ แทนการคิดไปเองว่า
  สิทธิ์ของนักพัฒนาจะถูกส่งต่อไปยังรันไทม์
  ข้อมูลรับรองจากส่วนกลาง
- **ข้อมูลรับรองของเครื่องมือจัดเก็บอยู่ในการ.** เชื่อมต่อ **ของ Foundry ไม่ได้อยู่ในโค้ดเอเจนต์**, หรือ
  ไฟล์ แพลตฟอร์มจะแทรกข้อมูลเหล่านี้และรีเฟรชโทเค็นขณะทำงาน `.env` มาตรการป้องกัน
- **นโยบาย RAI (แนบนโยบาย AI ที่มีความรับผิดชอบซึ่งตั้งชื่อไว้กับเวอร์ชัน toolbox ผ่าน).** . นโยบายนี้ทำงานที่
  `policies.rai_config.rai_policy_name`ระดับ toolbox **แยกจากตัวกรองเนื้อหาระดับโมเดลใด ๆ โดยตรวจคัดกรองอินพุตและเอาต์พุตของเครื่องมือ**, การอนุมัติ MCP
  จะแสดงนโยบายของแต่ละเครื่องมือ ปลายทาง toolbox
- **ไม่ได้.** `tools/list` บล็อก **สำหรับ**
  : รันไทม์ของเอเจนต์ `tools/call` ต้องหยุดรอ `require_approval="always"`การตัดสินใจของผู้ใช้ก่อนเรียกใช้แต่ละครั้ง อย่าเขียนทับนโยบายข้อมูลเมตาของอะแดปเตอร์ด้วยการตั้งค่า **“ไม่ต้องขออนุมัติ” แบบครอบคลุม ดู** บังคับใช้การอนุมัติเครื่องมือ
  เครือข่ายส่วนตัว
  Toolbox รองรับการกำหนดค่าเครือข่ายเสมือนสำหรับองค์กรที่ [ต้องการให้การรับส่งข้อมูลอยู่ภายในเครือข่ายของตน](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **การมองเห็น.** เนื่องจากมีการจัดทำรายการเครื่องมือไว้จากส่วนกลาง ในที่สุดคุณก็จะเห็นรายการทั้งหมดว่าเครื่องมือใด
  มีอยู่และใครใช้งานอยู่
- **แบบฝึกปฏิบัติ.** ปรับโครงสร้างบทเรียนที่ 4
  เอเจนต์ในบทเรียนที่ 4 กำหนดเครื่องมือ Microsoft Learn MCP ไว้ตายตัว ลองร่างแนวทางว่าคุณจะ

---

## ย้ายเครื่องมือนั้นเข้าไปใน

1. **toolbox แล้วเปลี่ยนจุดเชื่อมต่อของ.** ไปยังปลายทางสำหรับผู้ใช้ของ toolbox ได้อย่างไร มีอะไรเปลี่ยนแปลงใน
   บ้าง และอะไรจะไม่อยู่ที่นั่นอีกต่อไป `agent-tools` ออกแบบการเพิ่มเวอร์ชัน `main.py` คุณต้องเพิ่มเครื่องมือ Web Search ลงใน toolbox ที่ใช้งานจริงซึ่งมีเอเจนต์ห้าตัวใช้อยู่ อธิบายลำดับการสร้าง → ทดสอบ → เลื่อนระดับ และอธิบายว่าเหตุใดเอเจนต์ทั้งห้าตัวจึง
   ไม่ต้องนำไปใช้งานใหม่ `main.py`เลือกข้อมูลระบุตัวตนสำหรับการยืนยันตัวตน
2. **สำหรับเอเจนต์ที่โฮสต์ซึ่งเรียกใช้เครื่องมือ MCP ที่ใช้ OAuth ผ่าน.** toolbox ให้ระบุว่าข้อมูลระบุตัวตนใดบ้างที่ต้องมีบทบาท
   Foundry User
   และเพราะเหตุใด
3. **ตำแหน่งของมาตรการป้องกัน.** อธิบายความแตกต่างระหว่างตัวกรองเนื้อหาระดับโมเดลกับ
   มาตรการป้องกันของ toolbox และยกตัวอย่างสถานการณ์หนึ่งกรณีที่จำเป็นต้องใช้มาตรการป้องกันของ toolbox โดยเฉพาะ **เกี่ยวข้องกัน: skills** toolbox ใช้
4. **เครื่องมือร่วมกัน.** ซึ่งเป็นสิ่งที่เอเจนต์เรียกใช้ได้ ส่วน
   skill ใช้

---

## คำสั่งร่วมกัน

ซึ่งเป็นชุดความรู้แบบมีเวอร์ชันที่เอเจนต์ทำตาม **บทเรียนที่ 14** (รุ่นพรีวิว)เปรียบเทียบทั้งสองอย่างและสาธิตวิธีสร้างและกำหนดเวอร์ชันของ skill **แหล่งข้อมูล** สร้าง ทดสอบ และปรับใช้ toolbox ใน Foundry **แค็ตตาล็อกเครื่องมือ — Foundry Agent Service** (Microsoft Agent Framework — ผู้ให้บริการ Microsoft Foundry). [เครื่องมือ](../lesson-14-memory-and-skills/README.md) (ภาพรวม Guardrails) เริ่มต้นใช้งาน Foundry ใน VS Code

---

## Foundry Toolkit

- [Model Context Protocol](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [ภาพรวม Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [เอเจนต์แบบพรอมป์ต์ใน Foundry Agent Service (ใช้ Microsoft Copilot harness กับเอเจนต์แบบพรอมป์ต์)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [รุ่นพรีวิว](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [ประกาศ Microsoft Copilot harness และความยืดหยุ่นของเอเจนต์ที่โฮสต์ (เอเจนต์ที่ขับเคลื่อนโดย Microsoft Copilot harness ใน Copilot Studio)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Microsoft Copilot harness ใน Copilot Studio](https://modelcontextprotocol.io/)
- [เอเจนต์แบบพรอมป์ต์ใน Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [แหล่งข้อมูล](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [เครื่องมือ (ทดสอบโดยไม่ใช้ Azure)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [ปลายทางสำหรับนักพัฒนา](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [ปรับใช้](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [เปรียบเทียบเอเจนต์แบบประกาศและเอเจนต์แบบ Custom Engine สำหรับ Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [การผสานรวม Microsoft Agent Framework กับ Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**ก่อนหน้า:** [บทเรียนที่ 5 — เอเจนต์ที่โฮสต์สำหรับใช้งานจริง](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **ถัดไป:** [บทเรียนที่ 7 — เอเจนต์หลายตัวและ A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->