# บทเรียนที่ 7: การประสานงานแบบหลายเอเจนต์และ Agent-to-Agent (A2A)

โดย [บทเรียนที่ 6](../lesson-6-toolbox/README.md) คุณสามารถสร้างเครื่องมือที่อยู่ภายใต้การกำกับดูแลและเอเจนต์ที่โฮสต์ได้
แต่ระบบจริงแทบไม่เคยใช้เอเจนต์เพียง **หนึ่ง** ตัว เมื่อขยายระบบ คุณจะประกอบ **หลาย** เอเจนต์เข้าด้วยกัน โดยบางตัวคุณ
เป็นเจ้าของ บางตัวเป็นของทีมอื่น และบางตัวทำงานอยู่ในองค์กรอื่นโดยสิ้นเชิง บทเรียนนี้กล่าวถึง
วิธีที่เอเจนต์ทำงาน **ร่วมกัน**.

คุณได้พบรูปแบบหนึ่งของการออกแบบแบบหลายเอเจนต์แล้วใน
[บทเรียนที่ 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): รูปแบบ **การส่งต่องาน**
ซึ่งเอเจนต์คัดกรองจะส่งต่อไปยังผู้เชี่ยวชาญ **ภายในโพรเซสเดียว**. บทเรียนนี้จะขยับ
ขึ้นไปอีกระดับ — สู่ **Agent-to-Agent (A2A)**, ซึ่งเป็นโปรโตคอลเปิดสำหรับเอเจนต์ที่ทำงานเป็น
**บริการเครือข่าย** และเรียกใช้กันข้ามขอบเขตของโพรเซส ทีม และองค์กร

## วัตถุประสงค์การเรียนรู้

เมื่อจบบทเรียนนี้ คุณจะสามารถ:

- อธิบายความแตกต่างระหว่าง **การประสานงานภายในโพรเซส** (การส่งต่องาน/เวิร์กโฟลว์) กับการสื่อสารแบบ
  **Agent-to-Agent (A2A)** และเลือกใช้รูปแบบที่เหมาะสมได้
- อธิบายองค์ประกอบพื้นฐานของ A2A ได้แก่ **Agent Card**, **ทักษะ**, **งาน**, และ **การค้นหา**.
- **เปิดให้บริการ** เอเจนต์ Microsoft Agent Framework เป็นบริการ A2A ด้วย `A2AExecutor`.
- **ใช้** เอเจนต์ระยะไกลเป็นเพื่อนร่วมงานผ่านเครือข่ายด้วย `A2AAgent`.
- ประยุกต์ใช้ข้อพิจารณาสำหรับองค์กรกับ A2A ได้แก่ **ความปลอดภัย อัตลักษณ์ การกำกับดูแล การสังเกตการณ์ และค่าใช้จ่าย**.

---

## ข้อกำหนดเบื้องต้น

1. เรียนจบ [บทเรียนที่ 2](../lesson-2-agent-development/README.md) (การพัฒนาและการประสานงานเอเจนต์).
2. สำหรับ **เซิร์ฟเวอร์**, ให้มี **โปรเจ็กต์ Microsoft Foundry** พร้อม `gpt-5-codex` การนำไปใช้งาน และ
   **Azure CLI** ที่ผ่านการยืนยันตัวตนแล้ว `az login`. ไคลเอนต์ภายในเครื่องไม่จำเป็นต้องมีข้อมูลประจำตัว Azure
3. **Python 3.12+** พร้อมติดตั้ง dependencies ของหลักสูตรแล้ว (`python -m pip install -r requirements.txt`
   จากไดเรกทอรีรากของ repository). `agent-framework-a2a` **อะแดปเตอร์** ยังอยู่ในสถานะ prerelease; ตัวอย่างนี้ใช้
   A2A Python SDK รุ่น 1.x พร้อม `http-server` extra และ Uvicorn เพื่อให้บริการ HTTP
4. กำหนด `FOUNDRY_PROJECT_ENDPOINT` ในไดเรกทอรีราก `.env`. หาก deployment สำหรับเขียนโค้ดของคุณมี
   ชื่อที่กำหนดเอง ให้ตั้งค่า `FOUNDRY_CODING_MODEL` เป็นชื่อนั้น ค่าเริ่มต้นคือ `gpt-5-codex`.

---

## 1. สองวิธีที่เอเจนต์ทำงานร่วมกัน

ไม่มีรูปแบบ "หลายเอเจนต์" แบบเดียวที่ใช้ได้กับทุกกรณี เลือกรูปแบบให้ตรงกับ **ขอบเขต**:

| รูปแบบ | ตำแหน่งที่เอเจนต์ทำงาน | วิธีเชื่อมต่อ | ใช้เมื่อ |
|---------|------------------|------------------|----------|
| **การส่งต่องาน / เวิร์กโฟลว์** (บทเรียนที่ 2) | โพรเซสเดียว โค้ดเบสเดียว | กราฟในหน่วยความจำ (`HandoffBuilder`, `WorkflowBuilder`) | คุณเป็นเจ้าของเอเจนต์ทั้งหมดและนำไปใช้งานร่วมกัน |
| **Agent-to-Agent (A2A)** (บทเรียนนี้) | บริการแยกกัน วงจรชีวิตแยกกัน | โปรโตคอล **A2A แบบเปิด** ผ่าน HTTP โดยค้นหาผ่าน **Agent Card** | เอเจนต์เป็นของทีมต่าง ๆ/หรือองค์กรต่าง ๆ ปรับขนาดได้อย่างอิสระ หรือเขียนด้วยเฟรมเวิร์กคนละแบบ |

การส่งต่องานเกี่ยวกับ **การกำหนดเส้นทางภายในแอปพลิเคชัน**. ส่วน A2A เกี่ยวกับ **การประกอบเอเจนต์เป็น
บริการอิสระ** — เทียบได้กับการเปลี่ยนจากการเรียกใช้ฟังก์ชันไปเป็นไมโครเซอร์วิสในโลกของเอเจนต์

การประสานงานแบบหลายเอเจนต์ที่กำหนดเองและเพื่อนร่วมงาน A2A ผ่านเครือข่ายที่คุณสร้างในบทเรียนนี้ สอดคล้องกับเส้นทาง
**เอเจนต์ที่โฮสต์** ใน Foundry; Microsoft 365 Copilot **เอเจนต์ custom engine** ก็รองรับ
สถานการณ์แบบ agent-to-agent ด้วย
ชุดทดสอบ Microsoft Copilot **(เวอร์ชันตัวอย่าง)** ใน Foundry สามารถมอบหมายงานให้ subagent ในตัวได้ แต่
นั่นไม่ใช่ขอบเขตเดียวกับเพื่อนร่วมงาน A2A ที่นำไปใช้งานแยกกันและเชื่อมต่อผ่านเครือข่าย
ของ Foundry [เครื่องมือ A2A ที่มีการจัดการ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
เป็นอีกวิธีหนึ่งในการ **เรียกใช้** เอเจนต์ระยะไกล: `a2a` สำหรับโปรโตคอล 1.0 พร้อมใช้งานทั่วไปแล้ว ส่วน
`a2a_preview` สำหรับโปรโตคอล 0.3 ยังอยู่ในสถานะเวอร์ชันตัวอย่าง ในที่นี้คุณจะเรียกใช้ **เซิร์ฟเวอร์และไคลเอนต์ด้วยตนเอง**;
ทั้งสองอย่างไม่ได้ถูกนำไปใช้งานโดยตัวอย่างนี้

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

> **นำมาประกอบกันได้.** ตัวประสานงานที่คุณสร้างด้วย `HandoffBuilder` สามารถมี **เอเจนต์ A2A ระยะไกล**
> เป็นผู้มีส่วนร่วมได้ — โดยกำหนดเส้นทางภายในโพรเซสไปยังบริการที่ทำงานอยู่ที่ใดก็ได้

---

## 2. องค์ประกอบพื้นฐานของ A2A

A2A เป็น **โปรโตคอลเปิด** (ไม่ใช่โปรโตคอลเฉพาะของ Microsoft), ดังนั้น Microsoft
Agent Framework, LangGraph, โค้ดที่กำหนดเอง หรือสแต็กของบริษัทอื่นก็ใช้เอเจนต์ A2A ได้ แนวคิดสำคัญมีสี่ข้อ:

- **Agent Card** — เอกสาร JSON ขนาดเล็กที่เผยแพร่ที่
  `/.well-known/agent-card.json`ซึ่งประกาศ **ชื่อ คำอธิบาย URL เวอร์ชัน
  ทักษะ และความสามารถของเอเจนต์**. นี่คือวิธีที่ไคลเอนต์ใช้ **ค้นหา** ว่าเอเจนต์ระยะไกลทำอะไรได้บ้าง
- **ทักษะ** — สิ่งที่ระบุว่าเอเจนต์ทำได้ (`id`, `name`, `description`, `tags`,
  `examples`). ไคลเอนต์ (และโมเดล) ใช้ข้อมูลเหล่านี้ตัดสินใจว่าจะเรียกใช้เอเจนต์หรือไม่
- **งาน** — บริการสามารถส่งคืนข้อความโดยตรง หรือติดตามคำขอเป็น **งาน** (ที่ส่งแล้ว →
  กำลังทำงาน → เสร็จสมบูรณ์/ล้มเหลว). เซิร์ฟเวอร์นี้ติดตามงานในหน่วยความจำและเผยแพร่
  ข้อความที่สตรีมมาเป็น **อาร์ติแฟกต์**: ซึ่งเป็นเอาต์พุตที่ไคลเอนต์อ่านจากงานที่เสร็จสมบูรณ์
- **การค้นหา** — ไคลเอนต์ที่ได้รับเพียง URL จะดึงข้อมูล Agent Card และทราบวิธีเรียกใช้เอเจนต์

---

## 3. เปิดให้บริการเอเจนต์เป็นบริการ A2A — `a2a_server.py`

ฝั่ง **การสร้าง/และให้บริการ** จะห่อหุ้มผู้ช่วยเขียนโค้ดด้วย `A2AExecutor`. ใน
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` Agent Card จะทำสองอย่าง อย่างแรกคือ
ประกาศ `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: ไคลเอนต์
จะทราบทั้งว่าจะส่งข้อความไปที่ใดและจะเข้ารหัสข้อความอย่างไร อย่างที่สอง เซิร์ฟเวอร์จะติดตั้งเส้นทางสองเส้นทาง:

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

สังเกตว่าโค้ดของเอเจนต์ **ไม่มีการเปลี่ยนแปลง** — `A2AExecutor` ปรับเอเจนต์ที่มีอยู่ของคุณให้รองรับโปรโตคอล
ของตัวอย่าง `FoundryTextExecutor` รักษารายละเอียดหนึ่งอย่างของสตรีม Responses ไว้ นั่นคือ
สแนปช็อตข้อความสุดท้าย **จะแทนที่** ส่วนย่อยที่สตรีมมา แทนที่จะต่อท้ายคำตอบซ้ำอีกครั้ง
Agent Card ทำให้เอเจนต์ **ค้นพบได้** โดยไคลเอนต์ A2A ทุกตัว

---

## 4. ใช้เอเจนต์ระยะไกล — `a2a_client.py`

ฝั่ง **การใช้งาน** จะเชื่อมต่อกับเอเจนต์ระยะไกล **ผ่าน URL**, ดึงข้อมูล Agent Card และเรียกใช้เอเจนต์
ได้เหมือนกับเอเจนต์ในเครื่อง ดูที่ [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

ตรงนี้ `url` คือ URL ฐานของเซิร์ฟเวอร์ที่เชื่อถือได้ การส่งเพียง `url` ไปยัง `A2AAgent` จะสร้าง
การ์ดขั้นต่ำขึ้นมาแทนที่จะดึงการ์ดที่เผยแพร่ไว้

นี่คือหัวใจของ A2A: จากมุมมองของผู้เรียก เอเจนต์ระยะไกลทำงานเหมือน
`agent_framework` เอเจนต์อื่น ๆ คุณจึงใส่เอเจนต์นี้ลงในเวิร์กโฟลว์หรือส่งต่องานให้ได้ แม้ว่าเอเจนต์จะทำงาน
ในโพรเซสอื่น บนเครื่องอื่น และเป็นของทีมอื่นก็ตาม

### ทดลองทำตั้งแต่ต้นจนจบ

เรียกใช้คำสั่งเหล่านี้จาก **ไดเรกทอรีรากของ repository**, โดยใช้สภาพแวดล้อมของหลักสูตรในเทอร์มินัลทั้งสองหน้าต่าง

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

คุณจะเห็นคำตอบจากผู้ช่วยเขียนโค้ดส่งมาผ่านโปรโตคอล A2A เปิด
`http://localhost:9000/.well-known/agent-card.json` ในเบราว์เซอร์เพื่อดู Agent Card ที่เผยแพร่ไว้
หากพอร์ต 9000 ถูกใช้งานอยู่ ให้เปลี่ยนทั้ง `A2A_PORT` และ `A2A_SERVER_URL` ใน `.env`. ให้คงค่า `A2A_HOST`
เป็น loopback: ตัวอย่างนี้ **ไม่มีการยืนยันตัวตน**. หยุดเซิร์ฟเวอร์ด้วย Ctrl+C

**หากไม่มี Azure:** ให้เรียกใช้ `python -m unittest discover -s tests -p test_toolbox_a2a.py`. การทดสอบ A2A
จะเริ่มเซิร์ฟเวอร์บนพอร์ต loopback ที่ว่าง ค้นหา Agent Card และส่งคำขอ
JSON-RPC จริงผ่าน `A2AAgent`. จะใช้เอเจนต์แบบกำหนดผลลัพธ์แน่นอนแทนเฉพาะเอเจนต์ที่อาศัยโมเดล

---

## 5. ข้อพิจารณาสำหรับองค์กร

การเปลี่ยนเอเจนต์ให้เป็นบริการผ่านเครือข่ายทำให้เกิดข้อพิจารณาเช่นเดียวกับระบบแบบกระจายทั่วไป —
และยังมีประเด็นเฉพาะของ AI เพิ่มเติมอีกเล็กน้อย:

- **อัตลักษณ์และการยืนยันตัวตน.** ส่วน `security_schemes` และ `security_requirements`
  **ของ Agent Card ใช้อธิบาย**, แต่ไม่ได้บังคับใช้การยืนยันตัวตน ก่อนนำไปใช้งานจริง ให้บังคับใช้การยืนยันตัวตนและ
  กำหนดสิทธิ์ผู้เรียกแต่ละรายสำหรับงานและ ID บริบท ไคลเอนต์สามารถแนบข้อมูลประจำตัวด้วย
  `auth_interceptor`; ใช้ HTTPS และ URL ของเอเจนต์ที่เชื่อถือได้สำหรับเพื่อนร่วมงานผ่านเครือข่าย
- **การกำกับดูแล.** ใช้ A2A ร่วมกับ [Toolbox ในบทเรียนที่ 6](../lesson-6-toolbox/README.md): เอเจนต์ระยะไกล
  สามารถเผยแพร่เป็น **เครื่องมือ A2A** ภายใน toolbox ที่มีการกำกับดูแล เพื่อให้ใช้นโยบาย RBAC การแทรกข้อมูลประจำตัว
  และนโยบาย guardrail จากส่วนกลางได้
- **การสังเกตการณ์.** ขณะนี้คำขอข้ามขอบเขตของโพรเซส จึงควรส่งต่อข้อมูล tracing ไปตลอดการเรียกใช้
  เปิดใช้ [การสังเกตการณ์ของ Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) บน **ทั้ง** ตัว
  ประสานงานและเอเจนต์ระยะไกลแต่ละตัว เพื่อให้ได้ trace แบบครบวงจรหนึ่งรายการ
- **การกำหนดเวอร์ชัน.** Agent Card มี `version`. ให้ปฏิบัติต่อสิ่งนี้เหมือน API: การเปลี่ยนแปลงแบบเพิ่มเติมทำได้อย่างปลอดภัย แต่
  หากเปลี่ยนสัญญาของทักษะจนไม่เข้ากัน จะต้องใช้เวอร์ชันใหม่และมีช่วงเวลาเปลี่ยนผ่านสำหรับผู้ใช้
- **ความน่าเชื่อถือ.** เอเจนต์ระยะไกลอาจล้มเหลวแยกจากกันได้ ตั้งค่าการหมดเวลา (`A2AAgent(timeout=...)`) และ
  จัดการกรณีที่ล้มเหลวบางส่วน `InMemoryTaskStore` จะสูญเสียงานเมื่อเริ่มระบบใหม่ ส่วนเรพลิกาสำหรับใช้งานจริงจำเป็นต้องมี
  ที่เก็บข้อมูลแบบใช้ร่วมกันและคงทน พร้อมการตรวจสอบความเป็นเจ้าของ
- **ค่าใช้จ่าย.** เอเจนต์ระยะไกลอาจเรียกใช้โมเดลเป็นศูนย์ครั้ง หนึ่งครั้ง หรือหลายครั้ง การกระจายงานอาจเพิ่มการใช้โทเค็น
  และค่าใช้จ่ายได้ ควรเลือกส่งงานไปยัง **เอเจนต์ที่** เหมาะสมเพียงตัวเดียว แทนการกระจายไปหลายตัว

หากต้องการให้เอเจนต์ทำงานภายหลังตามกำหนดเวลาหรือเหตุการณ์ แทนการเรียกใช้เพื่อนร่วมงานทันที โปรดดู
[บทเรียนที่ 10: รูทีน](../lesson-10-routines/README.md) (เวอร์ชันตัวอย่าง).

---

## แบบฝึกปฏิบัติ

1. **เพิ่มบริการตัวที่สอง.** คัดลอก `a2a_server.py` เพื่อเปิดให้บริการเอเจนต์ **ค้นหาพนักงาน** ที่พอร์ต
   9001 พร้อม Agent Card และทักษะของตัวเอง เรียกใช้ทั้งสองบริการ แล้วให้ไคลเอนต์เรียกใช้แต่ละบริการ
2. **ประสานงานเพื่อนร่วมงานระยะไกล.** สร้าง `HandoffBuilder` (แบบง่ายหรือเราเตอร์ธรรมดา) ขอบเขตที่มีผู้เข้าร่วม
   ประกอบด้วย `A2AAgent`สองตัวที่ชี้ไปยังบริการทั้งสองของคุณ กำหนดเส้นทางคำค้นหาไปยังตัวที่เหมาะสม
3. **เพิ่มการรักษาความปลอดภัย.** เพิ่ม `auth_interceptor` ให้กับไคลเอนต์ และกำหนดให้เซิร์ฟเวอร์ต้องมี bearer token
   จะเกิดอะไรขึ้นหากไม่มีโทเค็น? ในระบบจริง คุณจะจัดเก็บโทเค็นไว้ที่ใด?
4. **การส่งต่องานเทียบกับ A2A.** เขียนย่อหน้าสั้น ๆ สองย่อหน้า: คุณจะใช้
   การส่งต่องานภายในโพรเซสจากบทเรียนที่ 2 ต่อไปเมื่อใด และความซับซ้อนที่เพิ่มขึ้นของ A2A คุ้มค่าเมื่อใด ยกตัวอย่างที่ชัดเจนสำหรับแต่ละกรณี

---

## แหล่งข้อมูล

- [โฮสต์เอเจนต์ A2A ด้วยตนเอง — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [ความสามารถของเวิร์กโฟลว์และการประสานงานแบบหลายเอเจนต์ — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [ข้อกำหนดโปรโตคอล A2A](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [เชื่อมต่อกับปลายทาง A2A จาก Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [ภาพรวม Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [เอเจนต์พรอมป์ตใน Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ใช้ชุดทดสอบ Microsoft Copilot กับเอเจนต์พรอมป์ต (เวอร์ชันตัวอย่าง)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [ประกาศ Microsoft Copilot harness และความทนทานของเอเจนต์ที่โฮสต์](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [เอเจนต์ที่ขับเคลื่อนด้วย Microsoft Copilot harness ใน Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [เปรียบเทียบเอเจนต์แบบ declarative กับ custom engine สำหรับ Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [การผสานรวม Microsoft Agent Framework กับ Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [เชื่อมต่อกับเอเจนต์ A2A ระยะไกลด้วย Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**ก่อนหน้า:** [บทเรียนที่ 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->