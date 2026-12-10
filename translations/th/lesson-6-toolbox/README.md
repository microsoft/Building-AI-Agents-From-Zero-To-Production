# บทที่ 6: Microsoft Toolbox — เครื่องมือสำหรับเอเจนต์ที่มีการกำกับดูแล

เมื่อถึง [บทที่ 5](../lesson-5-hosted-agents-production/README.md) เอเจนต์แบบโฮสต์ของคุณทำงานอยู่ใน
ระบบจริงพร้อมแนวทางการจัดเก็บและการกำกับดูแลที่องค์กรต้องการ แต่ลองย้อนดู
เอเจนต์ในบทที่ 4: เครื่องมือทุกตัวถูก **กำหนดตายตัว** ไว้ใน `main.py` — ทั้ง URL ของ Microsoft Learn MCP,
vector store สำหรับค้นหาไฟล์ และอื่นๆ วิธีนี้ใช้ได้กับเอเจนต์ตัวเดียว แต่ **ไม่** รองรับการขยายไปสู่
องค์กรที่มีเอเจนต์และทีมหลายสิบทีม

บทเรียนนี้แนะนำ **Microsoft Toolbox**: ซึ่งเป็นวิธีที่ Foundry ให้คุณกำหนดชุดเครื่องมือที่คัดสรรไว้
เครื่องมือเหล่านี้ **เพียงครั้งเดียว**, จัดการ **จากส่วนกลาง**, และเปิดให้เอเจนต์ใดก็ได้ใช้งานผ่าน **endpoint เดียวที่
มีการกำกับดูแล**.

## วัตถุประสงค์การเรียนรู้

เมื่อจบบทเรียนนี้ คุณจะสามารถ:

- อธิบายปัญหาการกระจัดกระจายของเครื่องมือที่ Toolbox ช่วยแก้ไข
- อธิบายเสาหลัก **Build** และ **Consume** รวมถึงประเภทเครื่องมือที่ toolbox สามารถบรรจุได้
- **สร้าง** เวอร์ชันของ toolbox ด้วย Foundry SDK
- **ใช้งาน** toolbox จากเอเจนต์แบบโฮสต์ของ Microsoft Agent Framework ผ่าน MCP endpoint เดียว
- ใช้ **การกำหนดเวอร์ชัน** เพื่อเผยแพร่การเปลี่ยนแปลงเครื่องมือโดยไม่ต้องแก้โค้ดหรือปรับใช้เอเจนต์ใหม่
- ใช้ **การกำกับดูแล**: ได้แก่ RBAC การแทรกข้อมูลรับรอง และนโยบาย guardrail (RAI) เพื่อควบคุมการใช้งาน

---

## สิ่งที่ต้องมีก่อน

1. เรียนจบ [บทที่ 4](../lesson-4-agentdeployment/README.md) และควรเรียนจบ
   [บทที่ 5](../lesson-5-hosted-agents-production/README.md).
2. โปรเจกต์ **Microsoft Foundry** ที่มีสิทธิ์สร้างและจัดการทรัพยากร toolbox
3. **Azure CLI** ที่ผ่านการยืนยันตัวตนแล้ว: `az login`โดย Foundry toolbox APIs ต้องใช้
   `https://ai.azure.com/.default` ขอบเขตโทเค็น (แสดงในโค้ดด้านล่าง).
4. **Python 3.12+** ที่ติดตั้ง dependencies ของหลักสูตรแล้ว (`pip install -r ../requirements.txt`).
5. การปรับใช้โมเดลปัจจุบันที่ยังไม่เลิกใช้งาน (ตัวอย่างเช่น `gpt-5.1`)หลีกเลี่ยง GPT-4o / GPT-4.1 ที่เลิกใช้งานแล้ว

---

## 1. ปัญหา: การกระจัดกระจายของเครื่องมือ

เอเจนต์ตัวเดียวอาจพึ่งพาเครื่องมือหลายตัว เช่น REST APIs, MCP servers, connectors และ flows ซึ่งแต่ละตัว
มีรูปแบบการยืนยันตัวตนและทีมผู้รับผิดชอบของตนเอง เมื่อขยายการใช้งานทั่วทั้งองค์กร:

- แต่ละทีม **พัฒนาเครื่องมือเดียวกันซ้ำ** แยกจากกัน
- **ข้อมูลรับรองถูกทำซ้ำ** ในเอเจนต์และ repo ต่างๆ
- **การกำกับดูแลไม่สอดคล้องกัน** — เอเจนต์แต่ละตัวบังคับใช้ (หรือหลงลืม) นโยบายด้วยตนเอง
- มี **การมองเห็นน้อย** ว่าเครื่องมือใดมีอยู่หรือใครกำลังใช้งาน

นักพัฒนาทำงานติดขัด ไม่ใช่เพราะโมเดลไม่มีความสามารถ แต่เพราะ **การผสานรวมเครื่องมือกลายเป็น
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

องค์กรมีโครงสร้างพื้นฐานอยู่แล้ว ทั้ง gateway, credential vault, นโยบาย และระบบสังเกตการณ์
สิ่งที่ขาดไปคือประสบการณ์สำหรับนักพัฒนาที่รวมสิ่งเหล่านี้เป็นระบบที่ **นำกลับมาใช้ซ้ำได้
ค้นพบได้ และมีการกำกับดูแลเป็นค่าเริ่มต้น**. นั่นคือ Toolbox

---

## 2. Toolbox คืออะไร

โดย **Toolbox** คือ **ทรัพยากร Foundry ที่มีการจัดการ**. คุณกำหนดชุดเครื่องมือที่คัดสรรไว้เพียงครั้งเดียว แล้วจัดการ
จากส่วนกลางใน Foundry และเปิดให้ใช้งานผ่าน **endpoint เดียวที่เข้ากันได้กับ MCP** ซึ่ง
เอเจนต์ใดก็ใช้งานได้ ขณะรัน แพลตฟอร์มจะจัดการ **การแทรกข้อมูลรับรอง การรีเฟรชโทเค็น และ
การบังคับใช้นโยบายระดับองค์กร**.

เนื่องจาก toolbox เป็นทรัพยากรที่มีการจัดการ คุณจึงเพิ่ม ลบ หรือกำหนดค่าเครื่องมือใหม่ได้ **โดยไม่ต้อง
แก้โค้ดในเอเจนต์** — เอเจนต์จะเชื่อมต่อกับ endpoint เดิมเสมอ

Toolbox ครอบคลุมวงจรชีวิตเครื่องมือผ่านเสาหลักสี่ด้าน โดย **Build** และ **Consume** พร้อมใช้งาน
แล้วในปัจจุบัน:

| เสาหลัก | สถานะ | สิ่งที่ทำได้ |
|--------|--------|-----------------|
| **Build** | พร้อมใช้งานแล้ว | เลือกเครื่องมือ กำหนดค่าการยืนยันตัวตนจากส่วนกลาง และเผยแพร่ toolbox ที่ทีมใดก็นำไปใช้ซ้ำได้ |
| **Consume** | พร้อมใช้งานแล้ว | เชื่อมต่อเอเจนต์ใดก็ได้กับ endpoint เดียวที่เข้ากันได้กับ MCP เพื่อค้นหาและเรียกใช้เครื่องมือทั้งหมดใน toolbox แบบไดนามิก |

ช่องทางการใช้งานเป็นแบบ **เปิด**: runtime หรือไคลเอนต์ใดๆ ที่เข้ากันได้กับ MCP สามารถใช้ toolbox ได้ —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio หรือ
โค้ดที่พัฒนาขึ้นเอง

### ประเภทเครื่องมือที่ toolbox สามารถบรรจุได้

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · การอ้างอิง Skill รวมถึง
**นโยบาย Guardrail (RAI) สำหรับกำกับดูแล** ที่ใช้ในระดับ toolbox

> **เคล็ดลับ:** เพิ่ม `description` ให้กับ **ทุก** เครื่องมือ เพื่อให้โมเดลเลือกเครื่องมือที่ถูกต้องได้ โดย toolbox
> อนุญาตให้มี **เครื่องมือที่ไม่มีชื่อได้ไม่เกินหนึ่งตัวต่อประเภท** — กำหนด
> ที่ไม่ซ้ำกันให้แต่ละตัวเพิ่มเติมในประเภทเดียวกัน `name`มิฉะนั้นจะเกิดข้อผิดพลาด `invalid_payload` ขึ้น

---

## 3. สร้าง toolbox

จัดการ toolbox ได้ด้วย Foundry SDKs (Python/.NET/JavaScript)รวมถึง REST API, `azd`และ
**Microsoft Foundry Toolkit for VS Code**. ต่อไปนี้คือรูปแบบการใช้งาน Python (`azure-ai-projects`) ดังนี้:

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

สังเกตสิ่งที่คุณ **ไม่ต้อง** ทำ: ไม่มีข้อมูลลับอยู่ในเอเจนต์ ข้อมูลรับรองจะถูกเก็บไว้ใน
**connection** (`project_connection_id`) ของ Foundry และแพลตฟอร์มจะแทรกให้เมื่อมีการเรียกใช้

> **หมายเหตุเกี่ยวกับรุ่นพรีวิว.** การ **จัดการ** (การสร้าง/การอัปเดตเวอร์ชัน) ของ Toolbox เป็นความสามารถรุ่นพรีวิว
> การดำเนินการ `project.toolboxes.*` ที่แสดงข้างต้นมีอยู่ใน SDK รุ่นพรีวิว, REST API, `azd`,
> และ **Foundry Toolkit for VS Code** — แต่ **ไม่มี** ในเวอร์ชันที่ตรึงไว้ของ `azure-ai-projects` ซึ่งใช้
> ในส่วนอื่นของหลักสูตรนี้ ให้ถือว่าตัวอย่างข้างต้นแสดงรูปแบบของขั้นตอน Build; หากต้องการ
> ทำผ่านหน้าจอ ให้สร้าง toolbox ใน **Foundry portal** หรือ **Foundry Toolkit**. สำหรับขั้นตอน
> **Consume** ด้านล่างสามารถใช้งานกับ SDK เวอร์ชันที่หลักสูตรตรึงไว้ได้แล้ว

---

## 4. ใช้งาน toolbox จากเอเจนต์ของคุณ

toolbox เปิดให้ใช้งานผ่าน **MCP endpoint**. โดยมีสองรูปแบบ:

| บทบาท | Endpoint | กรณีใช้งาน |
|------|----------|-------------|
| **ผู้ใช้ toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | เชื่อมต่อเอเจนต์ โดยให้บริการ **เวอร์ชันเริ่มต้น**. |
| **นักพัฒนา toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | ทดสอบเวอร์ชันเฉพาะก่อนเลื่อนขึ้นใช้งาน |

> **เชื่อมต่อเอเจนต์กับ endpoint สำหรับ *ผู้ใช้* toolbox.** เนื่องจาก endpoint นี้ให้บริการเวอร์ชันเริ่มต้นเสมอ คุณจึง
> เลื่อนเวอร์ชันใหม่ขึ้นใช้งานได้ **โดยไม่ต้องแก้โค้ดเอเจนต์หรือปรับใช้ใหม่**.

### การผสานรวมกับเอเจนต์แบบโฮสต์ของ Microsoft Agent Framework

ย้อนนึกถึงเอเจนต์ในบทที่ 4 ซึ่งเพิ่มเครื่องมือ MCP ที่กำหนดตายตัวหนึ่งตัวด้วย `client.get_mcp_tool(...)`แต่เมื่อใช้
Toolbox คุณจะชี้ **หนึ่ง** `MCPStreamableHTTPTool` ไปยัง endpoint ของ toolbox แทน และเอเจนต์
จะได้รับ **ทุก** เครื่องมือใน toolbox ซึ่งมีการกำกับดูแลจากส่วนกลาง:

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

ส่วนที่สอดคล้องกันของ `.env` (หมายเหตุ: ใช้โมเดล **ปัจจุบัน** เช่น `gpt-5.1`, **ไม่ใช่** โมเดลที่เลิกใช้งานแล้วอย่าง
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **ตรวจสอบก่อน.** ก่อนเชื่อมต่อเอเจนต์เต็มรูปแบบ ให้เชื่อมต่อ MCP client SDK (`pip install mcp`) กับ
> endpoint **เฉพาะเวอร์ชัน** และแสดงรายการเครื่องมือเพื่อยืนยันว่าโหลดได้ตามคาด

### เรียกใช้ตัวอย่างการใช้งาน

บทเรียนนี้มีตัวอย่างฝั่งผู้ใช้ที่เรียกใช้ได้คือ [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py)โดยใช้
รูปแบบ `FoundryChatClient.get_mcp_tool(...)` เดียวกับที่เรียนในบทที่ 2 แต่ชี้เครื่องมือ
MCP ตัวเดียวไปยัง endpoint ของ **toolbox** — เพื่อให้เอเจนต์ได้รับเครื่องมือที่มีการกำกับดูแลทั้งหมดใน toolbox:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

เปิด URL ของ `http://localhost:8096` ที่แสดงออกมา แล้วถามคำถามที่ใช้เครื่องมือหนึ่งตัวใน
toolbox ของคุณ เพิ่มหรืออัปเกรดเครื่องมือใน toolbox แล้วถามอีกครั้ง — **โดยไม่ต้องแก้
โค้ดนี้** — เพื่อดูการกำกับดูแลจากส่วนกลางและการกำหนดเวอร์ชันขณะทำงาน

---

## 5. การกำหนดเวอร์ชัน: เผยแพร่การเปลี่ยนแปลงเครื่องมืออย่างปลอดภัย

การกำหนดเวอร์ชันของ Toolbox ช่วยให้คุณควบคุมได้อย่างชัดเจนว่าการเปลี่ยนแปลงจะมีผลเมื่อใด:

1. **สร้าง** toolbox เวอร์ชันใหม่พร้อมชุดเครื่องมือที่อัปเดตแล้ว
2. **ทดสอบ** เวอร์ชันนั้นกับ endpoint (สำหรับนักพัฒนา) ที่ระบุเวอร์ชันเฉพาะ
3. **เลื่อน** เวอร์ชันนั้นขึ้นเป็น `default_version` เมื่อคุณพร้อม

เอเจนต์ทุกตัวที่ชี้ไปยัง endpoint สำหรับ **ผู้ใช้** จะรับเวอร์ชันที่เลื่อนขึ้นใช้งานโดยอัตโนมัติ — **ไม่ต้อง
แก้โค้ดหรือปรับใช้ใหม่**. (เวอร์ชันแรกที่คุณสร้างจะถูกเลื่อนเป็นเวอร์ชันเริ่มต้นโดยอัตโนมัติ)

นี่เทียบเท่ากับการปรับใช้แบบ blue/green สำหรับการกำกับดูแลเครื่องมือ: คุณตรวจสอบการเปลี่ยนแปลงแยกต่างหาก
แล้วสลับเวอร์ชันเริ่มต้นสำหรับผู้ใช้ทุกคนพร้อมกัน

---

## 6. การกำกับดูแล: Toolbox ช่วยเพิ่มการควบคุมอย่างไร

Toolbox **มีการกำกับดูแลเป็นค่าเริ่มต้น**. กลไกการกำกับดูแลที่คุณควรรู้มีดังนี้:

- **RBAC.** มอบบทบาท **Foundry User** ในโปรเจกต์ให้กับแต่ละตัวตน ได้แก่ **นักพัฒนา** ที่
  จัดการเวอร์ชัน toolbox, **managed identity ของเอเจนต์** (สำหรับเอเจนต์แบบโฮสต์ที่เรียกใช้เครื่องมือ
  ขณะรัน)และสำหรับ OAuth flow ให้มอบแก่ **ผู้ใช้ปลายทาง** ที่มีการส่งต่อตัวตนผ่านพร็อกซี
- **ข้อมูลรับรองแบบรวมศูนย์.** ข้อมูลรับรองของเครื่องมืออยู่ใน **connections**, ของ Foundry ไม่ใช่ในโค้ดเอเจนต์
  หรือไฟล์ `.env` แพลตฟอร์มจะแทรกข้อมูลรับรองและรีเฟรชโทเค็นขณะรัน
- **Guardrails (นโยบาย RAI).** แนบนโยบาย AI อย่างรับผิดชอบที่มีชื่อให้กับเวอร์ชัน toolbox ผ่าน
  `policies.rai_config.rai_policy_name`โดยนโยบายทำงานที่ **ระดับ toolbox**, แยกจาก
  ตัวกรองเนื้อหาระดับโมเดล และตรวจสอบอินพุตและเอาต์พุตของเครื่องมือ
- **การอนุมัติ MCP.** ค่า `require_approval` รายเครื่องมือควบคุมว่าการเรียกใช้เครื่องมือ MCP ต้องได้รับอนุมัติหรือไม่ —
  เป็นแนวคิดเวิร์กโฟลว์การอนุมัติเดียวกับที่พบใน [บทที่ 5 §7](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **เครือข่ายส่วนตัว.** Toolbox รองรับการกำหนดค่าเครือข่ายเสมือนสำหรับองค์กรที่
  ต้องการให้ทราฟฟิกอยู่ภายในเครือข่ายของตน
- **การมองเห็น.** เนื่องจากเครื่องมือถูกจัดทำเป็นแค็ตตาล็อกจากส่วนกลาง คุณจึงมีบัญชีรายการว่า
  มีเครื่องมือใดอยู่และใครใช้งาน

---

## แบบฝึกหัดลงมือปฏิบัติ

1. **ปรับโครงสร้างบทที่ 4.** เอเจนต์ในบทที่ 4 กำหนดเครื่องมือ Microsoft Learn MCP แบบตายตัว ลองร่างว่าคุณ
   จะย้ายเครื่องมือนั้นไปยัง toolbox `agent-tools` และชี้ `main.py` ไปยัง endpoint สำหรับผู้ใช้ toolbox
   ใหม่อย่างไร มีอะไรเปลี่ยนไปใน `main.py`? อะไรไม่ต้องอยู่ที่นั่นอีกต่อไป?
2. **ออกแบบการเพิ่มเวอร์ชัน.** คุณต้องเพิ่มเครื่องมือ Web Search ลงใน toolbox ที่ใช้งานจริงและมีเอเจนต์ห้าตัว
   ใช้อยู่ ให้อธิบายลำดับ สร้าง → ทดสอบ → เลื่อนขึ้นใช้งาน และเหตุผลที่เอเจนต์ทั้งห้าตัว
   ไม่ต้องปรับใช้ใหม่
3. **เลือกตัวตนสำหรับการยืนยันตัวตน.** สำหรับเอเจนต์แบบโฮสต์ที่เรียกใช้เครื่องมือ MCP ซึ่งใช้ OAuth ผ่าน
   toolbox ให้ระบุว่าตัวตนใดบ้างที่ต้องมีบทบาท **Foundry User** และเพราะเหตุใด
4. **ตำแหน่งของ Guardrail.** อธิบายความแตกต่างระหว่างตัวกรองเนื้อหาระดับโมเดลกับ
   guardrail ของ toolbox และยกตัวอย่างหนึ่งสถานการณ์ที่ต้องใช้ guardrail ของ toolbox โดยเฉพาะ

---

## แหล่งข้อมูล

- [สร้าง ทดสอบ และปรับใช้ toolbox ใน Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [แค็ตตาล็อกเครื่องมือ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — ผู้ให้บริการ Microsoft Foundry (เครื่องมือ)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [ภาพรวม Guardrails](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [เริ่มต้นใช้งาน Foundry ใน VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**ก่อนหน้า:** [บทที่ 5 — เอเจนต์แบบโฮสต์ในระบบจริง](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **ถัดไป:** [บทที่ 7 — หลายเอเจนต์และ A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->