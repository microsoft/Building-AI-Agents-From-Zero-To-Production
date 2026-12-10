# บทเรียนที่ 7: การประสานงานหลายเอเจนต์และ Agent-to-Agent (A2A)

เมื่อเรียนถึง [บทเรียนที่ 6](../lesson-6-toolbox/README.md) คุณจะสร้างเครื่องมือที่อยู่ภายใต้การกำกับดูแลและเอเจนต์ที่โฮสต์ไว้ได้
แต่ระบบจริงแทบไม่ใช้เอเจนต์ **เพียงตัวเดียว** เมื่อขยายระบบ คุณจะประกอบ **หลาย** เอเจนต์เข้าด้วยกัน โดยบางตัว
คุณเป็นเจ้าของ บางตัวเป็นของทีมอื่น และบางตัวทำงานอยู่ในองค์กรอื่น บทเรียนนี้ว่าด้วย
วิธีที่เอเจนต์ทำงาน **ร่วมกัน**.

คุณได้พบการออกแบบหลายเอเจนต์รูปแบบหนึ่งแล้วใน
[บทเรียนที่ 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md)ซึ่งเป็นรูปแบบ **handoff**
ที่เอเจนต์คัดแยกส่งงานต่อไปยังเอเจนต์ผู้เชี่ยวชาญ **ภายในโปรเซสเดียว**. บทเรียนนี้จะ
ยกระดับขึ้นไปอีกขั้นสู่ **Agent-to-Agent (A2A)**, โปรโตคอลแบบเปิดสำหรับเอเจนต์ที่ทำงานเป็น
**บริการเครือข่าย** อิสระและเรียกใช้กันข้ามขอบเขตของโปรเซส ทีม และองค์กร

## วัตถุประสงค์การเรียนรู้

เมื่อจบบทเรียนนี้ คุณจะสามารถ:

- อธิบายความแตกต่างระหว่าง **การประสานงานภายในโปรเซส** (handoff/workflow) กับการสื่อสารแบบ
  **Agent-to-Agent (A2A)** และเลือกใช้รูปแบบที่เหมาะสม
- อธิบายองค์ประกอบพื้นฐานของ A2A ได้แก่ **Agent Card**, **ทักษะ**, **งาน**, และ **การค้นพบบริการ**.
- **เปิดให้บริการ** เอเจนต์ Microsoft Agent Framework ในฐานะบริการ A2A ด้วย `A2AExecutor`.
- **เรียกใช้** เอเจนต์ระยะไกลในฐานะเพียร์บนเครือข่ายด้วย `A2AAgent`.
- นำข้อพิจารณาระดับองค์กรมาใช้กับ A2A ได้แก่ **ความปลอดภัย อัตลักษณ์ การกำกับดูแล ความสามารถในการสังเกตการณ์ และค่าใช้จ่าย**.

---

## สิ่งที่ต้องมีก่อน

1. เรียนจบ [บทเรียนที่ 2](../lesson-2-agent-development/README.md) (การพัฒนาและประสานงานเอเจนต์).
2. โปรเจกต์ **Microsoft Foundry** ที่มีการปรับใช้โมเดลซึ่งยังรองรับอยู่ (ตัวอย่างเช่น `gpt-5.1`และ
   `gpt-5-codex` สำหรับตัวอย่างโค้ด)หลีกเลี่ยง GPT-4o ที่เลิกใช้งานแล้ว / GPT-4.1
3. **Azure CLI** ที่ผ่านการยืนยันตัวตนแล้ว: `az login`.
4. **Python 3.12+** พร้อมติดตั้งแพ็กเกจที่หลักสูตรต้องใช้ (`pip install -r ../requirements.txt`).
   บทเรียนที่ 7 เพิ่มแพ็กเกจรุ่นพรีวิว `agent-framework-a2a`, `a2a-sdk`และ `uvicorn` เข้ามา
5. `FOUNDRY_PROJECT_ENDPOINT` และ `FOUNDRY_MODEL` ที่ตั้งค่าไว้ใน `.env` (ดู README ของหลักสูตร).

---

## 1. สองวิธีที่เอเจนต์ทำงานร่วมกัน

ไม่มีรูปแบบ "หลายเอเจนต์" แบบเดียวที่ใช้ได้ทุกกรณี เลือกรูปแบบที่ตรงกับ **ขอบเขต**:

| รูปแบบ | ตำแหน่งที่เอเจนต์ทำงาน | วิธีเชื่อมต่อ | ใช้เมื่อ |
|---------|------------------|------------------|----------|
| **Handoff / Workflow** (บทเรียนที่ 2) | โปรเซสเดียว ฐานโค้ดเดียว | กราฟในหน่วยความจำ (`HandoffBuilder`, `WorkflowBuilder`) | คุณเป็นเจ้าของเอเจนต์ทั้งหมดและปรับใช้พร้อมกัน |
| **Agent-to-Agent (A2A)** (บทเรียนนี้) | บริการแยกกัน วงจรชีวิตแยกกัน | ใช้ **โปรโตคอล A2A** แบบเปิดผ่าน HTTP และค้นพบผ่าน **Agent Card** | เอเจนต์เป็นของทีม/องค์กรต่างกัน ขยายขนาดแยกกัน หรือเขียนด้วยเฟรมเวิร์กต่างกัน |

Handoff เป็นเรื่องของ **การส่งต่อภายในแอปพลิเคชัน**. ส่วน A2A เป็นเรื่องของ **การประกอบเอเจนต์เป็น
บริการอิสระ** ซึ่งเทียบได้กับการเปลี่ยนจากการเรียกฟังก์ชันมาใช้ไมโครเซอร์วิสในบริบทของเอเจนต์

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **ใช้ร่วมกันได้.** ตัวประสานงานที่คุณสร้างด้วย `HandoffBuilder` สามารถมี **เอเจนต์ A2A ระยะไกล**
> เป็นผู้ร่วมงานได้ โดยส่งต่อภายในโปรเซสไปยังบริการที่ทำงานอยู่ที่ใดก็ได้

---

## 2. องค์ประกอบพื้นฐานของ A2A

A2A เป็น **โปรโตคอลแบบเปิด** (ไม่ได้จำกัดเฉพาะ Microsoft)ดังนั้นเอเจนต์ A2A จึงเรียกใช้ได้จาก Microsoft
Agent Framework, LangGraph, โค้ดที่เขียนเอง หรือสแตกของบริษัทอื่น โดยมีแนวคิดสำคัญสี่ข้อ:

- **Agent Card** — เอกสาร JSON ขนาดเล็กที่เผยแพร่ไว้ที่
  `/.well-known/agent-card.json`ซึ่งระบุ **ชื่อ คำอธิบาย URL เวอร์ชัน
  ทักษะ และความสามารถของเอเจนต์**. นี่คือวิธีที่ไคลเอนต์ **ค้นพบ** ว่าเอเจนต์ระยะไกลทำอะไรได้บ้าง
- **ทักษะ** — สิ่งที่ประกาศว่าเอเจนต์ทำได้ (`id`, `name`, `description`, `tags`,
  `examples`)โดยไคลเอนต์ (และโมเดล) ใช้ข้อมูลเหล่านี้ตัดสินใจว่าจะเรียกใช้เอเจนต์หรือไม่
- **งาน** — การเรียกเอเจนต์ A2A ถือเป็น **งาน** ที่มีวงจรชีวิต (ส่งแล้ว → กำลังทำงาน →
  เสร็จสมบูรณ์/ล้มเหลว)เซิร์ฟเวอร์ติดตามงานใน **ที่เก็บงาน**; และรองรับการอัปเดตแบบสตรีม
- **การค้นพบบริการ** — ไคลเอนต์ที่ได้รับเพียง URL จะดึง Agent Card และรู้วิธีเรียกใช้เอเจนต์

---

## 3. เปิดให้บริการเอเจนต์เป็นบริการ A2A — `a2a_server.py`

ฝั่ง **สร้าง/ให้บริการ** ห่อหุ้มเอเจนต์ Microsoft Agent Framework ใดก็ได้ด้วย `A2AExecutor` และติดตั้ง
บนแอปพลิเคชัน A2A HTTP ดู [`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py)การเชื่อมต่อสำคัญมีดังนี้:

```python
from agent_framework.a2a import A2AExecutor
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill

agent = client.as_agent(name="coding-assistant", instructions="...")

agent_card = AgentCard(
    name="Coding Assistant",
    description="Generates runnable code samples...",
    url="http://localhost:9000/",
    version="1.0.0",
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=["text"],
    default_output_modes=["text"],
    skills=[AgentSkill(id="generate-code", name="Generate code",
                       description="Write a runnable code snippet.", tags=["code"])],
)

request_handler = DefaultRequestHandler(
    agent_executor=A2AExecutor(agent),
    task_store=InMemoryTaskStore(),
)
app = A2AStarletteApplication(agent_card=agent_card, http_handler=request_handler).build()
# served with uvicorn on port 9000
```

สังเกตว่าโค้ดของเอเจนต์ **ไม่เปลี่ยนแปลง** — `A2AExecutor` ปรับเอเจนต์ที่มีอยู่ให้เข้ากับโปรโตคอล
Agent Card ทำให้ **ค้นพบเอเจนต์ได้** จากไคลเอนต์ A2A ใดก็ได้

---

## 4. เรียกใช้เอเจนต์ระยะไกล — `a2a_client.py`

ฝั่ง **เรียกใช้** เชื่อมต่อกับเอเจนต์ระยะไกล **ผ่าน URL**, ดึง Agent Card และเรียกใช้
เหมือนเอเจนต์ในเครื่องทุกประการ ดู [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
from agent_framework.a2a import A2AAgent

remote_agent = A2AAgent(name="remote-coding-assistant", url="http://localhost:9000")
result = await remote_agent.run("Write a Python function that reverses a string.")
print(result.text)
```

นี่คือจุดประสงค์หลักของ A2A: จากฝั่งผู้เรียก เอเจนต์ระยะไกลทำงานเหมือนเอเจนต์
`agent_framework` อื่น คุณจึงใส่ลงใน workflow หรือส่งงานต่อให้ได้ แม้ว่าจะทำงาน
ในคนละโปรเซส บนคนละเครื่อง และเป็นของคนละทีม

### เรียกใช้ตั้งแต่ต้นจนจบ

```bash
# Terminal 1 — start the A2A service
python a2a_server.py

# Terminal 2 — call it
python a2a_client.py "Write a Python function that reverses a string."
```

คุณจะเห็นคำตอบของผู้ช่วยเขียนโค้ดส่งมาผ่านโปรโตคอล A2A เปิด
`http://localhost:9000/.well-known/agent-card.json` ในเบราว์เซอร์เพื่อดู Agent Card ที่เผยแพร่ไว้

---

## 5. ข้อพิจารณาระดับองค์กร

การเปลี่ยนเอเจนต์ให้เป็นบริการเครือข่ายนำมาซึ่งข้อพิจารณาเช่นเดียวกับระบบกระจายทั่วไป
รวมถึงข้อพิจารณาเฉพาะด้าน AI อีกบางประการ:

- **อัตลักษณ์และการยืนยันตัวตน.** อย่าเปิดให้ใช้เอเจนต์ A2A โดยไม่มีการยืนยันตัวตน Agent Card มี
  `security` / `security_schemes`และ `A2AAgent` รับ `auth_interceptor` เพื่อให้ผู้เรียกแนบ
  ข้อมูลรับรอง (OAuth bearer token, API key)ใช้ Entra ID / managed identity สำหรับ
  การยืนยันตัวตนระหว่างบริการในระบบใช้งานจริง และวางบริการไว้หลังเกตเวย์
- **การกำกับดูแล.** ใช้ A2A ร่วมกับ [Toolbox ในบทเรียนที่ 6](../lesson-6-toolbox/README.md)โดยสามารถเผยแพร่
  เอเจนต์ระยะไกลเป็น **เครื่องมือ A2A** ภายใน toolbox ที่อยู่ภายใต้การกำกับดูแล เพื่อให้ใช้นโยบาย RBAC การแทรกข้อมูลรับรอง
  และนโยบาย guardrail จากส่วนกลาง
- **ความสามารถในการสังเกตการณ์.** ขณะนี้คำขอข้ามขอบเขตโปรเซสแล้ว จึงต้องส่งต่อข้อมูลการติดตามข้ามการเรียก
  เปิดใช้ [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) บน **ทั้ง** ตัว
  ประสานงานและเอเจนต์ระยะไกลแต่ละตัว เพื่อให้ได้ข้อมูลติดตามตั้งแต่ต้นจนจบในชุดเดียว
- **การกำหนดเวอร์ชัน.** Agent Card มี `version`ให้จัดการเหมือน API โดยการเปลี่ยนแปลงแบบเพิ่มส่วนใหม่ทำได้อย่างปลอดภัย
  ส่วนการเปลี่ยนแปลงที่ทำให้ข้อตกลงของทักษะใช้ร่วมกับของเดิมไม่ได้ ต้องมีเวอร์ชันใหม่และช่วงเวลาให้ผู้ใช้ย้ายไปใช้
- **ความน่าเชื่อถือ.** เอเจนต์ระยะไกลอาจล้มเหลวแยกจากกันได้ ตั้งค่า timeout (`A2AAgent(timeout=...)`)จัดการ
  ความล้มเหลวบางส่วน และอย่าให้เพียร์ตัวเดียวที่ทำงานช้าขัดขวางการประสานงานทั้งหมด
- **ค่าใช้จ่าย.** การเรียกเอเจนต์ระยะไกลแต่ละครั้งเป็นการเรียกใช้โมเดลแยกกัน การกระจายคำขอทำให้ค่าโทเคนเพิ่มขึ้น
  จึงควรจัดงบประมาณไว้ และเลือกส่งต่อไปยังเอเจนต์ที่ดีที่สุด **ตัวเดียว** แทนการกระจายคำขอไปหลายตัว

---

## แบบฝึกหัดลงมือปฏิบัติ

1. **เพิ่มบริการที่สอง.** คัดลอก `a2a_server.py` เพื่อเปิดให้บริการเอเจนต์ **employee-search** บนพอร์ต
   9001 โดยมี Agent Card และทักษะเป็นของตัวเอง เรียกใช้ทั้งสองบริการและให้ไคลเอนต์เรียกแต่ละบริการ
2. **ประสานงานเพียร์ระยะไกล.** สร้าง `HandoffBuilder` (หรือตัวส่งต่อแบบธรรมดา) ขนาดเล็กที่มีผู้ร่วมงาน
   รวมถึง `A2AAgent`สองตัวที่ชี้ไปยังบริการทั้งสองของคุณ ส่งคำถามไปยังตัวที่เหมาะสม
3. **รักษาความปลอดภัย.** เพิ่ม `auth_interceptor` ให้ไคลเอนต์และกำหนดให้เซิร์ฟเวอร์ต้องใช้ bearer token
   หากไม่มีโทเคน อะไรจะทำงานไม่ได้ คุณจะเก็บโทเคนไว้ที่ใดในระบบใช้งานจริง
4. **Handoff เทียบกับ A2A.** เขียนสองย่อหน้าสั้น ๆ ว่าเมื่อใดควรใช้
   handoff ภายในโปรเซสจากบทเรียนที่ 2 ต่อไป และเมื่อใดความซับซ้อนที่เพิ่มขึ้นของ A2A จึงคุ้มค่า พร้อมยกตัวอย่างที่เป็นรูปธรรมอย่างละหนึ่งตัวอย่าง

---

## แหล่งข้อมูล

- [Agent-to-Agent (A2A) — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/a2a)
- [การประสานงานหลายเอเจนต์ — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/)
- [ข้อกำหนดโปรโตคอล A2A](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service — รูปแบบหลายเอเจนต์](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/connected-agents)

---

**ก่อนหน้า:** [บทเรียนที่ 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->