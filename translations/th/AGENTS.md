# AGENTS.md

คำแนะนำสำหรับตัวแทน AI โค้ดดิ้ง (และผู้ร่วมงานมนุษย์) ที่ทำงานในที่เก็บนี้ หากคุณเป็น
ตัวแทนอัตโนมัติที่ทำการเปลี่ยนแปลงที่นี่ โปรดอ่านไฟล์นี้ก่อนและปฏิบัติตาม

## ที่เก็บนี้คืออะไร

**การสร้างเอเย่นต์ AI จากศูนย์สู่การผลิต** เป็นหลักสูตรการเรียนรู้ของ Microsoft ซึ่งสอนนักพัฒนา
ในการออกแบบ สร้าง ประเมินค่า นำไปใช้งาน และดำเนินงานเอเย่นต์ AI บน **Microsoft Foundry** โดยใช้
**Microsoft Agent Framework (MAF)** เนื้อหาจัดเป็นลำดับของบทเรียน แต่ละบทมี
`README.md` และตัวอย่าง Python ที่สามารถรันได้

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

เอกสารหลัก: `README.md` (เริ่มที่นี่), `MIGRATION-GUIDE.md` (รายละเอียดการย้าย SDK), `CHANGELOG.md`

## กฎทองคำ

1. **ห้ามคอมมิตข้อมูลลับ.** มีเพียง `*.env.example` ไฟล์เท่านั้นที่ถูกติดตาม ส่วนไฟล์จริง `.env` ไฟล์จะถูก
   ละเว้นโดย Git ห้ามกำหนด endpoints, keys, tokens หรือ connection strings ไว้ตายตัวในตัวอย่างหรือเอกสาร
2. **ห้ามแก้ไข `translations/` หรือ `translated_images/`.** รายการเหล่านี้สร้างขึ้นโดยอัตโนมัติผ่าน
   GitHub Action สำหรับการแปล ห้ามแก้ไขด้วยตนเอง ให้แก้ไขซอร์สในไฟล์บทเรียนระดับบนสุด
   เท่านั้น
3. **ห้ามใช้โมเดลที่เลิกใช้งานแล้ว.** ใช้ **`gpt-5.1`** สำหรับแชต/สำหรับการประเมินผล และ **`gpt-5-codex`** สำหรับการเขียนโค้ด
   โปรด **อย่า** นำมาใช้ `gpt-4o`, `gpt-4.1`หรือโมเดลที่เลิกใช้งานแล้วใด ๆ และอย่าใช้ *GitHub Models*
   (ซึ่งเลิกให้บริการเมื่อ 30 กรกฎาคม 2026) — โมเดลทั้งหมดให้บริการผ่าน Microsoft Foundry โมเดลจะเลิกให้บริการตาม
   [กำหนดการที่ Learn เผยแพร่](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   ณ วันที่ 10 ธันวาคม 2026 `gpt-5-codex` จะเลิกให้บริการในวันที่ 17 มีนาคม 2027 และ `gpt-5.1` ในวันที่ 13 กรกฎาคม 2027 การรันรายสัปดาห์จะ
   `check_model_lifecycle.py` แจ้งเตือนล่วงหน้า 180 วัน และล้มเหลวเมื่อเหลือ 60 วัน เมื่อเกิดกรณีดังกล่าว ให้ปรับใช้
   สิ่งทดแทน เปลี่ยนค่าเริ่มต้น `.env.example` ไฟล์ `azure.yaml` และเอกสารพร้อมกัน แล้วทำการตรวจสอบการทำงานจริงของ
   บทเรียนซ้ำก่อนรวมการเปลี่ยนแปลง
4. **ใช้ส่วนติดต่อ SDK เวอร์ชันปัจจุบัน.** ตัวอย่างกำหนดเป้าหมายเป็นแพ็กเกจคอมโพเนนต์ของ Agent Framework ที่ระบุเวอร์ชันไว้ใน `requirements.txt`
   โดยใช้ `FoundryChatClient` และ **Responses API**. อย่านำ
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` รูปแบบเดิมกลับมาใช้
5. **ใช้คำศัพท์ให้เป็นปัจจุบัน**: *Microsoft Foundry* (ไม่ใช่ "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *เอเจนต์ที่โฮสต์บนคลัสเตอร์ AKS ของคุณเอง (BYO AKS, preview)*.

## การตั้งค่า

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # ตัวอย่างตรวจสอบตัวตนด้วยตัวตนผู้พัฒนาของคุณ
cp .env.example .env         # จากนั้นกรอก endpoint โครงการ Foundry และรุ่นของคุณ
```

ความต้องการ: **Python 3.12+**, **Azure CLI**, และสิทธิ์เข้าใช้งานโปรเจกต์ **Microsoft Foundry**
ที่มีโมเดลชุด GPT-5 ติดตั้งไว้ แต่ละบทเรียน README จะแสดงรายการสิ่งที่ต้องมีและตัวแปร env
ที่ต้องใช้ (ดู `.env.example` ของแต่ละบทเรียนที่มี)

## การรันตัวอย่าง

ตัวอย่างส่วนใหญ่ของบทเรียน 2 จะเปิด **DevUI** ท้องถิ่นบนพอร์ตเฉพาะ (เช่น 8090–8096); เซิร์ฟเวอร์ A2A
ในบทเรียน 7 จะฟังบนพอร์ต 9000 ตรวจสอบ docstring/README ของแต่ละตัวอย่างสำหรับคำสั่งและพอร์ตที่แน่นอน
เนื่องจากตัวอย่างเรียกใช้จุดสิ้นสุด Foundry จริงจึงต้องมี `.env` ที่ถูกต้องและ `az login`

## การตรวจสอบการเปลี่ยนแปลง

ใช้ [คำสั่งตรวจสอบความถูกต้องใน README](./README.md#validate-the-samples).
เรียกใช้ชุดทดสอบ contract ของ Python แต่ละชุดในสภาพแวดล้อมของตัวเอง `requirements.txt`.

- **ด่านตรวจแบบคงที่ (ต้องผ่านก่อนคอมมิต):** คอมไพล์ไบต์โค้ดตัวอย่างทุกรายการ
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  ใน Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **ลิงก์ Markdown:** CI ตรวจสอบ Markdown ต้นฉบับทั้งหมดโดยใช้ lychee ตรวจสอบแองเคอร์ภายในเครื่องแบบออฟไลน์
  และลิงก์สาธารณะด้วย `.github/lychee.toml`.
- **การทดสอบสัญญาแบบออฟไลน์:** `tests/test_repository_contracts.py` ทำให้บิลด์ล้มเหลวเมื่อ azd
  `azure.yaml` ชี้ไปยังโปรเจ็กต์ จุดเริ่มต้น หรือ Dockerfile ที่ไม่มีอยู่ อ่านตัวแปรที่ไม่มี README หรือ
  `.env.example` เอกสารระบุไว้ หรือเมื่อชุดทดสอบหายไปจากเมทริกซ์ CI นอกจากนี้ยังสแกนซอร์สเพื่อหา
  โมเดลที่เลิกใช้แล้ว ไคลเอนต์รุ่นเก่า เอ็นด์พอยต์ GitHub Models และตัวระบุหรือข้อมูลลับที่ใช้งานจริง ข้อความ
  แจ้งข้อผิดพลาดจะระบุไฟล์และกฎ โดยไม่เปิดเผยค่าที่ตรงกัน
- **นิยาม azd และคำสั่งที่มีเอกสารกำกับ:** งาน `manifests` งาน CI ติดตั้งส่วนขยาย azd ที่ระบุไว้
  ใน `.github/azd-extensions.txt`เรียกใช้ `azd ai agent doctor --local-only` ในทุก `azure.yaml` รายการที่
  พบ และเรียกใช้ `python .github/scripts/check_azd_docs.py`ซึ่งตรวจสอบตัวอย่าง Markdown และ
  GitHub Actions `run:` บล็อกสำหรับ `azd` คำสั่ง คำสั่งย่อย และแฟล็กที่ไม่มีใน
  CLI ที่ติดตั้ง คำขอดึงใช้ azd และ
  เวอร์ชันส่วนขยายที่ตรึงไว้ ส่วนกำหนดการรายสัปดาห์ยังเรียกใช้รุ่นล่าสุด (`azd ext install
  microsoft.foundry`)เพื่อให้การเปลี่ยนแปลงจากต้นทางปรากฏที่นั่นก่อนที่จะไปถึงผู้เรียน วาง
  `docs-check: skip` ในบรรทัดก่อนบล็อกโค้ดเพื่อยกเว้นตัวอย่างคำสั่งที่เลิกใช้แล้วโดยตั้งใจ
  ในเครื่อง ให้ติดตั้งส่วนขยายชุดเดียวกัน แล้วเรียกใช้สคริปต์จากรูทของรีโพซิทอรี
- **วงจรชีวิตของโมเดล:** ตามกำหนดการรายสัปดาห์และการเรียกใช้ด้วยตนเอง (ไม่ใช่ในคำขอดึง เนื่องจากอ่านข้อมูลจาก
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ค้นหาชื่อโมเดลทุกรายการที่ใช้ใน
  ซอร์ส แล้วเปรียบเทียบกับกำหนดการเลิกใช้ของ Learn โดยจะเตือนล่วงหน้า 180 วันก่อนเลิกใช้ และทำให้ล้มเหลว
  ล่วงหน้า 60 วัน หรือเมื่อโมเดลเลิกใช้แล้ว โมเดลที่หลักสูตรห้ามใช้จะถูกละเว้น
- **การทดสอบควัน:** `.github/workflows/smoke-test-hosted-agent.yml` สามารถเรียกใช้การติดตั้งใช้งานที่โฮสต์ซึ่งมีอยู่แล้ว,
  พรอมป์ต์เริ่มต้น หรือการติดตั้งใช้งาน harness แบบจัดการ (`workflow_dispatch` บน `main`, OIDC).
  ไม่จำเป็นต้องใช้ข้อมูลประจำตัว Azure หรือการติดตั้งใช้งานสำหรับการตรวจสอบ PR บทเรียนการโฮสต์ AKS
  (บทเรียนที่ 8) ครอบคลุมแบบออฟไลน์เท่านั้น: การทดสอบหน่วยและ `azd ai agent doctor --local-only`.

CI ค้นพบโดยอัตโนมัติ `.py` ไฟล์และ `azure.yaml` นิยาม ดังนั้นตัวอย่างใหม่จึงถูกรวมไว้โดยไม่ต้องแก้ไข
เวิร์กโฟลว์ ชุดทดสอบใหม่ (หนึ่ง `tests/` โฟลเดอร์ถัดจาก `requirements.txt`) ต้องมีรายการหนึ่งใน
`python-samples` เมทริกซ์; การทดสอบสัญญาจะล้มเหลวจนกว่าจะเพิ่มรายการนี้ อย่าคอมมิตโค้ดที่ไม่ผ่าน
`py_compile`.

## ข้อตกลงการคอมมิต

- เขียนคอมมิตที่มุ่งเน้นด้วยข้อความที่ชัดเจนและเป็นคำสั่ง
- รวมท้ายผู้ร่วมเขียนในการคอมมิตที่ช่วยโดยเอเย่นต์:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- อย่าคอมมิตแคชที่เกิดขึ้น, สภาพแวดล้อมเสมือน หรือไฟล์ `.env` (ทั้งหมดถูก git-ignore)

## ที่ที่จะทำการเปลี่ยนแปลงเฉพาะ

| การเปลี่ยนแปลง | ตำแหน่ง |
|--------|----------|
| เนื้อหาหลักสูตร / ข้อความบทเรียน | `lesson-*/README.md` (ใช้เฉพาะแหล่งต้นทาง — ห้าม `translations/`) |
| โค้ดที่เรียกใช้งานได้ | `lesson-*/**.py`, `setup_vector_store.py` |
| สิ่งที่ต้องพึ่งพา | `requirements.txt` ไฟล์ (ตรึงเวอร์ชันไว้). Dependabot จะเปิดคำขออัปเดตแบบจัดกลุ่มทุกสัปดาห์ ให้รวมการอัปเดตได้ต่อเมื่อเวิร์กโฟลว์ตรวจสอบหลักสูตรผ่านเท่านั้น |
| เอกสารตัวแปรสภาพแวดล้อม | `.env.example`ระดับบทเรียน `.env.example` |
| CI / ด่านตรวจแบบสถิต | `.github/workflows/` |
| ทักษะของหลักสูตรสำหรับผู้ช่วย AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->