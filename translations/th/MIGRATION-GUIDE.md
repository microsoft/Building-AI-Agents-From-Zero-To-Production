# คู่มือการย้าย — Microsoft Foundry Agent Framework (กรกฎาคม 2026)

คู่มือนี้จับคู่พื้นผิว API ของ SDK ที่ตัวอย่างในหลักสูตรเขียนขึ้นเพื่อใช้งานแต่เดิม
กับแพ็กเกจ Microsoft Agent Framework ที่ใช้สำหรับการย้ายใน **กรกฎาคม 2026**. การจับคู่และ
ลายเซ็นด้านล่างได้รับการตรวจสอบในเวลานั้นโดยตรวจสอบแพ็กเกจที่ติดตั้งไว้
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **ภาพรวม SDK ไม่ใช่เอกสารอ้างอิง API ปัจจุบัน.** รูท `requirements.txt` ตอนนี้เลือกใช้เวอร์ชันแพ็กเกจที่ใหม่กว่า
> แพ็กเกจของการย้ายครั้งนี้ ใช้ข้อมูลนี้สำหรับสภาพแวดล้อมของหลักสูตร และดู
> เอกสาร [อ้างอิงการผสานรวม Foundry ปัจจุบัน](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> และ [เอกสารอ้างอิงผู้ให้บริการโมเดล](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> ก่อนอัปเดตการเรียกใช้ SDK ตัวอย่างก่อนและหลังด้านล่างเป็นตัวอย่างการย้ายในอดีต/ก่อนและหลังด้านล่างเป็นตัวอย่างการย้ายในอดีต

สำหรับหลักสูตรปัจจุบัน ให้ติดตั้งแพ็กเกจคอมโพเนนต์ในไฟล์ [requirements.txt](../../requirements.txt).
โดยเฉพาะอย่างยิ่ง อย่าย้ายการเรียกใช้แบบเก่า `client.get_toolbox()` จากตารางด้านล่างมาใช้:
ให้ใช้ [ตัวอย่างผู้ใช้ Toolbox ที่เรียกใช้งานได้](../../lesson-6-toolbox/toolbox_agent.py).
หากต้องการทรัพยากรเอเจนต์ที่มีเวอร์ชัน แทนเอเจนต์เฟรมเวิร์กในเครื่อง ให้เปรียบเทียบตัวอย่าง
[พรอมป์ต์ที่บันทึกไว้และ harness ที่มีการจัดการ](./lesson-2-agent-development/saved-agents/README.md)
กับ [รันไทม์ที่โฮสต์](./lesson-4-agentdeployment/README.md).

> **เหตุผลที่เรื่องนี้สำคัญ:** เมื่อเปลี่ยนแบรนด์เป็น **Microsoft Foundry**, พื้นผิว API ของไคลเอ็นต์จึงเปลี่ยนไป
> จาก `agent_framework.azure` (คลาส `AzureAI*` แบบเดิม) เป็น **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). คลาสเครื่องมือที่โฮสต์ระดับบนสุดแบบเดิม
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) ถูกนำออกแล้ว ส่วนเครื่องมือที่โฮสต์
> ตอนนี้สร้างขึ้น **จากไคลเอ็นต์** ผ่าน `get_*_tool(...)` เมธอดจากโรงงาน

---

## 1. การจับคู่การนำเข้าและไคลเอ็นต์

| แบบเก่า (ตัวอย่างในหลักสูตร) | แบบใหม่ (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → ส่งคืน `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP ฝั่งไคลเอ็นต์) | ไม่เปลี่ยนแปลง — ยังคง `from agent_framework import MCPStreamableHTTPTool` |

**เปลี่ยนชื่อพารามิเตอร์ข้อมูลประจำตัว:** ไคลเอ็นต์แบบเก่ารับค่า `async_credential=...`;
`FoundryChatClient` รับค่า `credential=...`.

---

## 2. ลายเซ็นที่ตรวจสอบแล้ว

```python
FoundryChatClient(
    *, project_endpoint: str | None = None,   # or set AZURE_AI_PROJECT_ENDPOINT
    project_client: AIProjectClient | None = None,
    model: str | None = None,                 # or set the model env var
    credential=None, ...
)

client.as_agent(*, id=None, name=None, description=None, instructions=None,
                tools=None, context_providers=None, middleware=None, ...) -> Agent

client.get_file_search_tool(*, vector_store_ids: list[str],
                            max_num_results: int | None = None, ...)

client.get_mcp_tool(*, name: str, url: str | None = None,
                    approval_mode: "always_require" | "never_require" | dict | None = None,
                    allowed_tools: list[str] | None = None, ...)

client.get_toolbox(name: str, *, version: str | None = None)   # Microsoft Toolbox
client.configure_azure_monitor(enable_sensitive_data: bool = False)  # Observability
```

---

## 3. ก่อน / หลัง — เอเจนต์เดี่ยวที่มีเครื่องมือ MCP แบบโฮสต์

**ก่อน** (`azure-learning-agent.py`):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework import HostedMCPTool
from agent_framework.azure import AzureAIClient

client = AzureAIClient(async_credential=AzureCliCredential())
agent = client.create_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=HostedMCPTool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

**หลัง** (Microsoft Foundry):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=client.get_mcp_tool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

---

## 4. ก่อน / หลัง — การค้นหาไฟล์แบบโฮสต์ (ที่เก็บเวกเตอร์)

**ก่อน** (`employee-search-agent.py`):

```python
from agent_framework import ChatAgent, HostedFileSearchTool, HostedVectorStoreContent
from agent_framework.azure import AzureAIAgentClient

file_search_tool = HostedFileSearchTool(
    inputs=[HostedVectorStoreContent(vector_store_id=os.environ["VECTOR_STORE_ID"])]
)
agent = ChatAgent(
    chat_client=AzureAIAgentClient(async_credential=AzureCliCredential()),
    instructions="...",
    tools=[file_search_tool],
)
```

**หลัง**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. รูปแบบ async ที่เลิกใช้แล้ว

**ก่อน** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` เลิกใช้แล้ว ควรเลือกใช้แบบโฮสต์ `client.get_mcp_tool(...)`
(โดยไม่ต้องเชื่อมต่อด้วยตนเอง), หรือหากจำเป็นต้องใช้ฝั่งไคลเอ็นต์ `MCPStreamableHTTPTool`, ให้ครอบไว้
ใน `asyncio.run(...)` หรือ `async with` บริบท

---

## 6. พื้นผิว API ขั้นสูง ณ เวลาที่ย้าย

| ความสามารถ | การนำเข้า |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **การสังเกตการณ์ / การประเมิน** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **รันไทม์เอเจนต์แบบโฮสต์** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **หมายเหตุ.** ตัวอย่างเหล่านี้ได้รับการตรวจสอบการนำเข้าและลายเซ็นกับแพ็กเกจเดือนกรกฎาคม 2026 ที่ระบุไว้ข้างต้น
> การเรียกใช้งานตั้งแต่ต้นจนจบยังต้องมีโปรเจ็กต์ Microsoft Foundry และแชตที่ติดตั้งใช้งานแล้ว
> โมเดล และ (สำหรับการค้นหาไฟล์) ที่เก็บเวกเตอร์ซึ่งมีข้อมูลแล้ว

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->