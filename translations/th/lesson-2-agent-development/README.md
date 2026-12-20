# บทเรียน 2 การพัฒนาเอเจนต์

ในบทเรียนที่ 1 คุณจับคู่คำถามเกี่ยวกับการเริ่มงานกับเครื่องมือ ในบทเรียนนี้ คุณจะกำหนดค่าเอเจนต์ภายในเครื่องตัวแรก ตรวจสอบคำตอบกับไดเรกทอรีพนักงาน และดูวิธีที่ตัวประสานงานส่งต่อคำขอไปยังผู้เชี่ยวชาญเฉพาะด้าน

## เครื่องมือและคำแนะนำในการตั้งค่า

### Microsoft Foundry

ตัวอย่างเหล่านี้ทำงานในกระบวนการ Python ของคุณและใช้ [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) สำหรับการอนุมานโมเดลและเครื่องมือที่โฮสต์ การเปิด DevUI ของตัวอย่างไม่ได้เป็นการปรับใช้เอเจนต์ การส่งข้อความและจัดเก็บไฟล์อาจมีค่าใช้จ่าย

### โมเดล OpenAI

ตัวอย่างโค้ดเอเจนต์ในหลักสูตรนี้ตั้งค่าให้ใช้โมเดล OpenAI ผ่าน [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

ทำตาม [ตั้งค่าทรัพยากร Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) เพื่อปรับใช้ `gpt-5.1` สำหรับการแชต สำหรับคำขอเขียนโค้ด ให้ปรับใช้ `gpt-5-codex` ในโปรเจกต์เดียวกันด้วย บันทึก **ชื่อการปรับใช้**, ซึ่งไม่จำเป็นต้องเหมือนกับชื่อโมเดล

### Microsoft Agent Framework

ตามที่กล่าวไว้ก่อนหน้านี้ เราจะใช้ [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) เพื่อสร้างและจัดการลำดับการทำงานของ AI Agent

จากรูทของที่เก็บ ให้สร้างสภาพแวดล้อมเสมือนด้วย **Python 3.12 ขึ้นไป** แล้วเปิดใช้งาน จากนั้นติดตั้งแพ็กเกจหลักสูตรเวอร์ชันที่กำหนดไว้:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### ยืนยันตัวตนกับ Azure

เอเจนต์จะยืนยันตัวตนกับ Microsoft Foundry โดยใช้ข้อมูลรับรอง Azure CLI ของคุณ
(`AzureCliCredential`)ดังนั้นคุณต้องลงชื่อเข้าใช้ก่อนเรียกใช้ตัวอย่างใดๆ:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

ตรวจสอบให้แน่ใจว่าบัญชีของคุณมีบทบาท **Foundry User** ในโปรเจกต์ Foundry เพื่อให้สามารถสร้าง
และทดสอบเอเจนต์ได้ ก่อนหน้านี้บทบาทนี้เรียกว่า **Azure AI User**; โดย ID บทบาทและ
สิทธิ์หลักยังคงเดิม ดูข้อมูลเพิ่มเติมที่ [การควบคุมการเข้าถึงตามบทบาทของ Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
หากพอร์ทัลยังแสดงชื่อเดิมระหว่างการทยอยเปลี่ยนชื่อ

### ตั้งค่าตัวแปร .env

หากต้องการเรียกใช้ตัวอย่างโค้ดในหลักสูตรนี้ คุณจะต้องสร้าง `.env` ไฟล์ 

เพื่อให้ทำได้ง่ายขึ้น คุณสามารถคัดลอก `.env.example` ไฟล์ที่ให้มาได้:

```bash
cp .env.example .env
``` 

กรอกการตั้งค่าการปรับใช้เหล่านี้:

| ตัวแปร | คืออะไร | ค้นหาได้จากที่ใด |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | ปลายทางของโปรเจกต์ **Foundry** ซึ่งลงท้ายด้วย `/api/projects/<project>` | พอร์ทัล Foundry → โปรเจกต์ของคุณ → **ภาพรวม** → *ปลายทาง* |
| `FOUNDRY_MODEL` | ชื่อการปรับใช้โมเดลที่เอเจนต์ของคุณใช้งาน (ตัวอย่างเช่น `gpt-5.1`) | พอร์ทัล Foundry → **โมเดล + ปลายทาง** |
| `FOUNDRY_CODING_MODEL` | การปรับใช้ที่ใช้สำหรับเขียนโค้ด (ค่าเริ่มต้นคือ `gpt-5-codex`) | โปรเจกต์เดียวกัน → **โมเดล + ปลายทาง** |

### สร้างที่เก็บเวกเตอร์ของพนักงาน

เอเจนต์พนักงาน เวิร์กโฟลว์การส่งต่องาน และบทเรียนที่ 3 ใช้ไดเรกทอรีพนักงานที่จัดเก็บไว้ใน
Microsoft Foundry **ที่เก็บเวกเตอร์**. สร้างเพียงครั้งเดียว แล้วคัดลอก ID ที่แสดงลงใน `.env`
เป็น `VECTOR_STORE_ID` (เรียกใช้จากรูทของที่เก็บเพื่อให้ค้นหา `.env`):

```bash
python setup_vector_store.py
```

จุดเริ่มต้นการตั้งค่าทั้งสองแบบจะอัปโหลด [`data/employees.md`](../data/employees.md) เดียวกันไปยังที่เก็บใหม่ ให้เรียกใช้เพียงแบบเดียว หากใช้บัญชีพื้นที่จัดเก็บข้อมูลของคุณเอง ให้ตรวจสอบ [สิทธิ์การค้นหาไฟล์](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)รวมถึง **Storage Blob Data Contributor** สำหรับการอัปโหลด

### เรียกใช้ตัวอย่าง

เอเจนต์แต่ละตัวจะเรียกใช้ DevUI ภายในเครื่องของตนเอง ตัวอย่างเช่น:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

เปิด `http://localhost:8090`หาก DevUI ขอ bearer token ให้วาง **โทเค็น DevUI ภายในเครื่อง** จากเทอร์มินัล ไม่ใช่ข้อมูลรับรอง Azure หรือ GitHub ของคุณ ลองถามว่า “ใครเป็นผู้จัดการทีม AI Engineering” แล้วตรวจสอบคำตอบกับ หยุดเซิร์ฟเวอร์ด้วย Ctrl+C นำที่เก็บเวกเตอร์กลับมาใช้ในบทเรียนที่ 3 แล้วลบที่เก็บและไฟล์ที่อัปโหลดออกจากโปรเจกต์เมื่อเรียนหลักสูตรจบ [`data/employees.md`](../data/employees.md)หยุดเซิร์ฟเวอร์ด้วย Ctrl+C นำที่เก็บเวกเตอร์กลับมาใช้ในบทเรียนที่ 3 แล้วลบที่เก็บและไฟล์ที่อัปโหลดออกจากโปรเจกต์เมื่อเรียนหลักสูตรจบ

## เอเจนต์ในบทเรียนนี้

ตัวอย่างแต่ละรายการเป็นเอเจนต์แบบสแตนด์อโลนที่สร้างด้วย Microsoft Agent Framework เมื่อนำมารวมกัน จะ
นำสถานการณ์ที่คุณออกแบบไว้ใน [บทเรียนที่ 1](../lesson-1-agent-design/README.md):

| ตัวอย่าง | สถานการณ์ในบทเรียนที่ 1 | เครื่องมือที่ใช้ | พอร์ต |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | สถานการณ์ที่ 1 — ค้นหาพนักงาน | ที่โฮสต์โดย Foundry **การค้นหาไฟล์** บนที่เก็บเวกเตอร์ | 8090 |
| `task-recommendation-agent.py` | สถานการณ์ที่ 2 — คำแนะนำงาน | **GitHub MCP** เซิร์ฟเวอร์ (เครื่องมือ MCP ที่โฮสต์) | 8095 |
| `azure-learning-agent.py` | สถานการณ์ที่ 3 — ผู้ช่วยเขียนโค้ด (การค้นคว้า) | **Microsoft Learn MCP** เซิร์ฟเวอร์ (เครื่องมือ MCP ที่โฮสต์) | 8092 |
| `coding-agent.py` | สถานการณ์ที่ 3 — ผู้ช่วยเขียนโค้ด (เขียนโค้ด) | ใช้โมเดลสำหรับเขียนโค้ดโดยตรง ไม่มีเครื่องมือ Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | เอเจนต์สนับสนุน | Learn MCP + การให้เหตุผล | 8091 |
| `agent-orchestration.py` | จัดเส้นทางคำถามเกี่ยวกับผู้คน การเรียนรู้ และการเขียนโค้ด (ไม่เรียกใช้ GitHub) | การประสานงาน **ส่งต่องาน** แบบหลายเอเจนต์ | 8094 |

หากต้องการลองส่งต่องาน ให้เริ่ม `python lesson-2-agent-development/agent-orchestration.py` แล้วเปิดพอร์ต 8094 ถามว่า “ขอตัวอย่าง Python ของ Azure Function ที่ใช้ HTTP trigger” สังเกตการคัดแยกคำขอและส่งต่อไปยังเอเจนต์การเรียนรู้เพื่อค้นหาเอกสาร แล้วส่งต่อไปยังเอเจนต์เขียนโค้ดเพื่อสร้างโค้ดตัวอย่าง ตรวจทานโค้ดที่สร้างขึ้นก่อนนำไปรันด้วยตนเอง

> **หมายเหตุเกี่ยวกับเอเจนต์แนะนำงาน.** `task-recommendation-agent.py` ต้องมี
> `GITHUB_PERSONAL_ACCESS_TOKEN` ใน `.env` (สร้างได้ที่
> <https://github.com/settings/personal-access-tokens/new>)โดยจะอ่าน
> คอมมิตล่าสุดของ GitHub และปัญหาที่ยังเปิดอยู่ในที่เก็บที่คุณระบุ ใช้โทเค็นแบบละเอียดที่มีอายุสั้น
> ซึ่งมีสิทธิ์อ่านอย่างเดียวสำหรับ **Contents** และ **Issues** โดยจำกัดสิทธิ์ไว้เฉพาะที่เก็บที่ต้องการ
> เอเจนต์จะส่งโทเค็นต่อผ่าน Foundry ไปยัง GitHub อย่าวางโทเค็นนี้ใน DevUI

หากต้องการเปรียบเทียบเอเจนต์ที่ทำงานในกระบวนการเหล่านี้กับทรัพยากรที่มีเวอร์ชันใน Foundry ให้เรียนต่อที่ตัวอย่าง [เอเจนต์พร้อมท์ที่บันทึกไว้และตัวอย่าง harness ของ Microsoft Copilot](./saved-agents/README.md)หากต้องการให้ผู้ใช้พูดคุยกับเอเจนต์แทนการพิมพ์ โปรดดู [บทเรียนที่ 11: เอเจนต์เสียง](../lesson-11-voice-agents/README.md).

## แหล่งข้อมูล

- [ภาพรวม Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [เอเจนต์พร้อมท์ใน Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ใช้ harness ของ Microsoft Copilot กับเอเจนต์พร้อมท์ (พรีวิว)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [ประกาศ harness ของ Microsoft Copilot และความทนทานของเอเจนต์ที่โฮสต์](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [เอเจนต์ที่ขับเคลื่อนด้วย harness ของ Microsoft Copilot ใน Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [เปรียบเทียบเอเจนต์แบบประกาศกับเอเจนต์เอนจินแบบกำหนดเองสำหรับ Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [การผสานรวม Microsoft Agent Framework กับ Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [การควบคุมการเข้าถึงตามบทบาทใน Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->