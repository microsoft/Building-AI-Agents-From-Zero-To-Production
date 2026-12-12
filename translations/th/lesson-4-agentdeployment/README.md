# บทเรียน 4: การปรับใช้เอเจนต์ด้วย Microsoft Foundry Hosted Agents + ChatKit

บทเรียนนี้สาธิตวิธีปรับใช้เอเจนต์ที่ใช้เครื่องมือไปยัง Microsoft Foundry ในรูปแบบเอเจนต์ที่โฮสต์ และสร้างส่วนหน้าแบบ ChatKit เพื่อโต้ตอบกับเอเจนต์

## สถาปัตยกรรม

เอเจนต์ที่โฮสต์เป็น **เอเจนต์เดี่ยว `DevOnboardingAgent`** (ที่ทำงานบน `gpt-5.1`) ซึ่งตอบคำถามเกี่ยวกับการเริ่มงานของนักพัฒนาโดยใช้เครื่องมือที่โฮสต์สองรายการ ได้แก่ เครื่องมือ **File Search** ที่ค้นหาใน vector store ของ employee-directory และเครื่องมือ **Microsoft Learn MCP** ส่วนหน้า React ของ ChatKit ติดต่อกับแบ็กเอนด์ FastAPI ซึ่งเรียกใช้เอเจนต์ผ่าน **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## ข้อกำหนดเบื้องต้น

1. **โปรเจกต์ Microsoft Foundry** ในรีเจียนที่รองรับ hosted agents และเครื่องมือที่คุณใช้
   (ตัวอย่างของหลักสูตรนี้ใช้ North Central US โปรดตรวจสอบ [ความพร้อมให้บริการในปัจจุบัน](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** ที่ผ่านการยืนยันตัวตนแล้ว (`az login`)
3. **Azure Developer CLI** (`azd`) พร้อมส่วนขยาย Microsoft Foundry สำหรับการปรับใช้ที่แนะนำ
4. **Python 3.13** สำหรับ runtime ที่โฮสต์ (ChatKit รองรับ Python 3.12 ด้วย)และ **Node.js 22.12+** สำหรับ Vite
5. มี `gpt-5.1` การปรับใช้และ vector store ของ employee-directory **ในโปรเจกต์เดียวกัน**. หากจำเป็น ให้ใช้ [สคริปต์ตั้งค่า vector store ของหลักสูตร](../../../setup_vector_store.py) หากจำเป็น
6. มี **บทบาท Foundry Project Manager** สำหรับปรับใช้ และสิทธิ์เข้าถึงโมเดลและเครื่องมือที่เหมาะสมสำหรับข้อมูลประจำตัวของเอเจนต์ ดู [สิทธิ์ของ hosted agent](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## เริ่มต้นใช้งานด่วน

> **ทำไมจึงใช้ hosted agent?** prompt agent ให้ Foundry เรียกใช้การกำหนดค่าโมเดล คำสั่ง
> และเครื่องมือที่รองรับ ส่วน hosted agent จะเรียกใช้โค้ดและเฟรมเวิร์กของคุณเอง
> หลักสูตรนี้ยังคงเป็นเจ้าของการประสานงานด้วย Microsoft Agent Framework การจัดการการขึ้นต่อกัน และการส่งต่องานในอนาคต
> ขณะที่ Foundry จัดการการโฮสต์
> การปรับใช้ด้านล่างเริ่มจากเอเจนต์เริ่มต้นใช้งานที่ใช้เครื่องมือเพียงตัวเดียว ไม่ใช่เวิร์กโฟลว์หลายเอเจนต์เต็มรูปแบบ
> จากบทเรียน 2–3
> โปรดทบทวน [การเลือกประเภทเอเจนต์ในบทเรียน 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> ก่อนเลือก runtime สำหรับกรณีใช้งานของคุณ

### 1. ตั้งค่าตัวแปรสภาพแวดล้อม

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. ปรับใช้ Hosted Agent

**ตัวเลือก A: ปรับใช้ซอร์สโค้ดด้วย `azd` (แนะนำ ไม่ต้องใช้ Docker หรือ registry).** เริ่มต้นที่
`lesson-4-agentdeployment`. manifest ใช้โปรเจกต์และโมเดลที่มีอยู่ อย่าจัดเตรียม
โปรเจกต์ใหม่เพียงเพื่อเรียกใช้ตัวอย่างนี้ เมื่อใช้ `azd` 1.40.2 และส่วนขยาย `azure.ai.agents` 1.3.1
โครงสร้างโปรเจกต์ Python แบบไม่โต้ตอบจะใช้การปรับใช้โค้ดเป็นค่าเริ่มต้น ในตัวอย่างนี้ เทมเพลต
เลือกตัวเลือกนี้ไว้แล้ว: `codeConfiguration` ระบุ Python 3.13 และ `main.py`. `azd deploy` อัปโหลด
ซอร์สโค้ดเพื่อสร้างจากระยะไกล โดยจะ **ไม่** สร้าง Dockerfile ที่อยู่ข้างเคียง บริการจะ
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) ไม่รวมสภาพแวดล้อมเสมือน `.env` ไฟล์
และอาร์ติแฟกต์ภายในเครื่องอื่น ๆ ในการอัปโหลด การปรับใช้และการเรียกใช้อาจมีค่าใช้จ่าย

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

ใช้ไดเรกทอรีปลายทางใหม่สำหรับ `init`; เรียกใช้คำสั่งถัดไป `azd` และแก้ไขเอเจนต์ในสำเนาที่
เริ่มต้นใช้งานแล้ว ใช้ **รหัสทรัพยากร** ของโปรเจกต์สำหรับ `--project-id`ไม่ใช่ปลายทาง API แบบ HTTPS
การปรับใช้จะอ่านจาก `azd` สภาพแวดล้อม **ไม่ใช่** บทเรียนของคุณ `.env`. Foundry จะแทรกค่าให้ `FOUNDRY_PROJECT_ENDPOINT`;
ส่วน manifest ระบุค่าโมเดลและ vector store รอจนกว่าเวอร์ชันของคุณจะแสดงสถานะ
**active**, จากนั้นตั้งค่า `HOSTED_AGENT_NAME` ในบทเรียน `.env` เป็น **ชื่อเอเจนต์ที่ปรับใช้แล้ว**
จาก `show`. การใช้ชื่อเอเจนต์ของผู้อื่นซ้ำจะสร้างเวอร์ชันของเอเจนต์นั้น
หากต้องการตรวจสอบปลายทาง ไฟล์เซสชัน และบันทึก ให้ดู [การจัดการ hosted agent ที่ปรับใช้แล้ว
เอเจนต์](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
ดู [การโฮสต์ด้วย Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**ตัวเลือก B: ลงทะเบียนคอนเทนเนอร์ Linux ของคุณเอง.** ใช้ registry ที่มีอยู่ คุณต้องมีสิทธิ์ push
และ managed identity ของโปรเจกต์ Foundry ต้องมีบทบาท **AcrPull** (หรือ **Container Registry Repository
Reader** บน registry ที่เปิดใช้ ABAC). ดู [ข้อกำหนดและสิทธิ์ของคอนเทนเนอร์](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
ตั้งค่า `IMAGE_URI` ในบทเรียน `.env` เป็นเซิร์ฟเวอร์ล็อกอินของ registry, repository และแท็กที่ไม่ซ้ำกัน
จาก `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry จะจัดเตรียมแต่ละเวอร์ชันที่ลงทะเบียนโดยอัตโนมัติ ไฟล์ [Bicep สำหรับ registry](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
ที่เป็นตัวเลือกจะสร้างเฉพาะ ACR และกลุ่มทรัพยากรเท่านั้น ไม่ได้กำหนดค่า Foundry หรือกำหนดบทบาทของ registry

### 3. เริ่มแบ็กเอนด์ ChatKit

ใน **เทอร์มินัลใหม่ที่รูทของ repository**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

เซิร์ฟเวอร์จะโหลด `../.env`. ไปที่ `http://127.0.0.1:8001/health` เพื่อตรวจสอบความพร้อมใช้งานในเครื่อง
โดยไม่เรียกใช้ Foundry เมื่อคุณส่งข้อความ ระบบจะใช้ข้อมูลประจำตัวนักพัฒนาของคุณและรีลีสเริ่มต้นของเอเจนต์ที่ระบุชื่อ
ChatKit เก็บบทสนทนาไว้ใน SQLite ภายในเครื่องของตัวเอง และส่งข้อความล่าสุด
ไปพร้อมกับแต่ละรอบการสนทนา

### 4. เริ่มส่วนหน้า ChatKit

ใน **เทอร์มินัลใหม่อีกหน้าต่างที่รูทของ repository**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

เปิด `http://localhost:3000`. Vite จะพร็อกซี `/chatkit` ไปยัง `127.0.0.1:8001`; หากคุณเปลี่ยนพอร์ตของ
แบ็กเอนด์ ให้ตั้งค่า `BACKEND_URL` เมื่อเริ่ม Vite เซิร์ฟเวอร์ทั้งสองเป็น **เดโมภายในเครื่องสำหรับผู้ใช้คนเดียว**.
อย่าเปิดเผยพร็อกซีหรือแบ็กเอนด์ให้ผู้ใช้อื่นเข้าถึง ระบบที่ใช้งานจริงต้องมีการยืนยันตัวตน
บริบท store เฉพาะผู้ใช้ เส้นทาง `/chatkit` ที่มีต้นทางเดียวกัน และ public `VITE_CHATKIT_API_DOMAIN_KEY`
ที่ลงทะเบียนไว้ตอนสร้างส่วนหน้า เบราว์เซอร์ยังต้องเข้าถึง OpenAI ChatKit CDN ด้วย

### 5. ทดสอบแอปพลิเคชัน

เปิด `http://localhost:3000` ในเบราว์เซอร์แล้วลองใช้คำถามเหล่านี้:

**ค้นหาพนักงาน:**
- "ฉันเพิ่งเริ่มงานที่นี่! มีใครเคยทำงานที่ Microsoft บ้างไหม?"
- "ใครมีประสบการณ์กับ Azure Functions บ้าง?"

**แหล่งเรียนรู้:**
- "สร้างเส้นทางการเรียนรู้สำหรับ Kubernetes"
- "ฉันควรสอบใบรับรองอะไรสำหรับสถาปัตยกรรมคลาวด์?"

**ความช่วยเหลือด้านการเขียนโค้ด:**
- "ช่วยเขียนโค้ด Python สำหรับเชื่อมต่อกับ CosmosDB ให้หน่อย"
- "แสดงวิธีสร้าง Azure Function ให้หน่อย"

**คำถามที่ครอบคลุมเครื่องมือสองรายการ:**
- "ฉันกำลังเริ่มงานเป็นวิศวกรคลาวด์ ควรติดต่อใครและควรเรียนรู้อะไรบ้าง?"

## โครงสร้างโปรเจกต์

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## เอเจนต์และเครื่องมือของเอเจนต์

เอเจนต์ที่โฮสต์เป็น **เอเจนต์เดี่ยว** (`DevOnboardingAgent`ซึ่งกำหนดไว้ใน `hosted-agent/main.py`) และจัดการสามด้านของการเริ่มงาน แทนที่จะประสานงานกับเอเจนต์ย่อยแยกกัน ระบบจะแสดงความสามารถแต่ละอย่างเป็นเครื่องมือ (หรืออาศัยโมเดลโดยตรง):

| ความสามารถ | วิธีจัดการ | เครื่องมือ |
|-----------|------------------|------|
| **การค้นหาพนักงานและการสร้างเครือข่าย** | File Search ที่โฮสต์บน Foundry ซึ่งค้นหาใน vector store ของ employee-directory | `client.get_file_search_tool(vector_store_ids=[...])` |
| **การเรียนรู้และการฝึกอบรม** | เซิร์ฟเวอร์ Microsoft Learn MCP (เครื่องมือ MCP ที่โฮสต์) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **ความช่วยเหลือด้านการเขียนโค้ด** | จัดการโดย `gpt-5.1` ตัวโมเดลโดยตรง — ไม่มีเครื่องมือภายนอก | — |

เอเจนต์ถูกสร้างด้วย `Agent(client=client, ...)` และให้บริการที่พอร์ต 8088 ด้วย
`ResponsesHostServer(agent).run()`. host adapter จัดการประวัติ Responses ส่วนโมเดลภายใน
ไคลเอ็นต์จะไม่เก็บสำเนาบทสนทนาซ้ำอีกชุด

> **หมายเหตุด้านการออกแบบ.** ฉบับร่างก่อนหน้าของบทเรียนนี้ใช้ `HandoffBuilder` เวิร์กโฟลว์หลายเอเจนต์ (คัดแยก → ผู้เชี่ยวชาญ). เอเจนต์ที่นำส่งจริงเป็นเอเจนต์เดี่ยวที่ใช้เครื่องมือ ซึ่งปรับใช้และทำความเข้าใจได้ง่ายกว่าสำหรับการถามตอบเกี่ยวกับการเริ่มงาน หากต้องการดูตัวอย่างการประสานงานและส่งต่องานระหว่างหลายเอเจนต์ โปรดดูบทเรียน 2 และบทเรียน 3

## การทดสอบเบื้องต้นของ Hosted Agent (เกณฑ์ตรวจสอบ CI)

การปรับใช้ hosted agent ที่ "สำเร็จ" พิสูจน์ได้เพียงว่า control plane ยอมรับ
ข้อกำหนดเท่านั้น แต่ไม่ได้ **พิสูจน์** ว่าเอเจนต์ตอบคำถามได้จริง การขึ้นต่อกันที่ขาดหายไป
การกำหนดเส้นทางโมเดลที่ผิดพลาด หรือการเชื่อมต่อที่หมดอายุ อาจทำให้เอเจนต์แสดงสถานะผ่านแต่ไม่ตอบสนอง

บทเรียนนี้มี **การทดสอบเบื้องต้น** แบบเบา ซึ่งทำหน้าที่เป็นเกณฑ์ตรวจสอบหลังการปรับใช้ที่รวดเร็วและมีค่าใช้จ่ายต่ำ
โดยใช้ [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action เพื่อส่งคำขอ POST พร้อมพรอมต์ไปยังปลายทาง **Responses** ของ Foundry
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
และตรวจสอบข้อความที่ส่งกลับ การทดสอบนี้ตรวจจับการปรับใช้ที่ผิดพลาด การถดถอยของการยืนยันตัวตน
การเปลี่ยนแปลงของ system prompt และปัญหาการจัดการเธรดได้ภายในไม่กี่วินาที

> การทดสอบเบื้องต้น **ไม่ใช่** สิ่งทดแทนการประเมินผลฉบับเต็มใน
> [บทเรียน 3](../lesson-3-agent-evals/README.md) แต่เป็นส่วนเสริม การทดสอบเบื้องต้น
> ตอบคำถามว่า *"เข้าถึงเอเจนต์ได้หรือไม่ ตอบสนองหรือไม่ และทำตามความคาดหวังพื้นฐานของพรอมต์หรือไม่?"*;
> ส่วนการประเมินผลตอบคำถามว่า *"คำตอบมีคุณภาพดีเพียงใด?"*. เรียกใช้เกณฑ์ตรวจสอบต้นทุนต่ำนี้ในการปรับใช้ทุกครั้ง

### สิ่งที่ได้รับการทดสอบ

แค็ตตาล็อกอยู่ที่ [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
และทดสอบทั้งสามด้านของเอเจนต์ รวมถึงการทำตามพรอมต์และการจัดการเธรดแบบหลายรอบ:

| การทดสอบ | สิ่งที่ตรวจสอบ |
|------|------------------|
| `reachability` | เอเจนต์ตอบกลับด้วยข้อความที่ไม่ว่างเปล่าและตรงประเด็น |
| `employee-search` | การค้นหาไฟล์ส่งคืน `200` (คำตอบที่ขึ้นกับข้อมูล) |
| `learning-path` | ส่วนการเรียนรู้กล่าวถึงหัวข้อและสร้างคำตอบในรูปแบบเส้นทางการเรียนรู้ |
| `coding-assistance` | ส่วนการเขียนโค้ดส่งคืนคำตอบ Python ที่มีรูปแบบเป็นโค้ด |
| `prompt-adherence-offtopic` | คำตอบไม่มีคำเฉพาะเจาะจงเกี่ยวกับสูตรทำเค้ก นี่เป็นเพียงตัวชี้วัดทางอ้อม ไม่ใช่การประเมินคุณภาพ |
| `threading-turn-1/2` | สถานะการสนทนาคงอยู่ข้ามรอบผ่าน `previous_response_id` |

### เรียกใช้ใน CI

เวิร์กโฟลว์ [ตรวจสอบความถูกต้องของหลักสูตร Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
จะตรวจสอบการทำงานของ Python การสร้างส่วนหน้า แพ็กเกจการปรับใช้ และเอกสารประกอบโดยไม่ต้องมีบัญชี Azure
ดู [ตรวจสอบตัวอย่าง](../README.md#validate-the-samples) สำหรับคำสั่งภายในเครื่อง
การทดสอบเบื้องต้นที่เชื่อมต่อกับ Azure แยกต่างหาก: ใน Actions ให้เลือก **การตรวจสอบความถูกต้องของหลักสูตร Foundry → Run
workflow** บน `main`, เลือก `hosted` และระบุเอเจนต์ที่มีอยู่ การทดสอบจะส่งพรอมต์ที่มีค่าใช้จ่าย
แต่จะไม่ปรับใช้ทรัพยากร

กำหนดค่า **ตัวแปร** และ **ข้อมูลลับ** ของ repository เหล่านี้สำหรับงานทดสอบเบื้องต้น:

| ประเภท | ชื่อ | ค่า |
|------|------|-------|
| ตัวแปร | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| ตัวแปร | `HOSTED_AGENT_NAME` | ชื่อเอเจนต์ที่ปรับใช้แล้ว (เช่น `dev-onboarding` — ต้องตรงกับการปรับใช้ของคุณ) |
| ข้อมูลลับ | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | ข้อมูลประจำตัวแบบรวมศูนย์ OIDC สำหรับ `azure/login` |

ข้อมูลประจำตัวของ runner ต้องมีบทบาท **Foundry User** ที่ **ขอบเขตโปรเจกต์ Foundry** สำหรับการดำเนินการ
Responses และ conversation ของตัวอย่างนี้ บทบาทนี้เคยมีชื่อว่า **Azure AI User**;
ID บทบาทยังคงเดิม ใช้ ID บทบาทระหว่างการทยอยเปลี่ยนชื่อ:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### เรียกใช้ในเครื่อง

คุณสามารถเรียกใช้แค็ตตาล็อกเดียวกันก่อน push ได้ รับโทเค็น data-plane ที่กำหนดขอบเขตเป็น
`https://ai.azure.com/` และชี้ runner ไปยังการปรับใช้ของคุณ:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

รหัสออก: `0` ผ่านทั้งหมด `1` มีการยืนยันเงื่อนไขไม่ผ่าน `2` เกิดข้อผิดพลาดกับ runner (แค็ตตาล็อกไม่ถูกต้อง / โทเค็น).

## สิ่งที่ตรวจสอบความถูกต้อง

ตรวจสอบเมื่อวันที่ 10 ธันวาคม 2026 กับโปรเจกต์ Microsoft Foundry ชั่วคราวที่มีการปรับใช้ `gpt-5.1` .

| ขั้นตอน | ผลลัพธ์ |
|------|--------|
| `setup_vector_store.py` รอการทำดัชนี จากนั้นเอเจนต์ตอบคำถามเกี่ยวกับ employee-directory | เรียกใช้จริง |
| เรียกใช้ hosted agent ในเครื่อง: คำตอบจากไดเรกทอรีที่มีข้อมูลรองรับ และคำตอบด้านการเขียนโค้ด | เรียกใช้จริง |
| การปรับใช้ซอร์สโค้ดตัวเลือก A `show`, `doctor`, การเรียกใช้สองครั้งในเซสชันเดียว ซึ่งจดจำข้อความแรกได้ | เรียกใช้จริงด้วย `azure.ai.agents` ส่วนขยาย (เบตา.22) เวอร์ชันก่อนหน้า และอีกครั้งด้วย `azd` 1.40.2 และ `azure.ai.agents` 1.3.1 |
| กรณีทดสอบเบื้องต้นใน `hosted-agent/tests/smoke-tests.json` กับเอเจนต์ที่ปรับใช้แล้ว | การเรียกใช้ครั้งแรกผ่าน 6 จาก 7 กรณี เพราะเอเจนต์ตอบคำขอที่นอกประเด็น จึงปรับคำสั่งกำหนดขอบเขตใน `main.py` ให้เข้มงวดขึ้น จากนั้นเรียกใช้ซ้ำและผ่าน 7 จาก 7 กรณีบน toolchain ทั้งสองชุด |
| แบ็กเอนด์ ChatKit กับเอเจนต์ที่ปรับใช้แล้ว: สตรีมคำตอบและเล่นบทสนทนาซ้ำหลังรีสตาร์ต | เรียกใช้จริงด้วยบิลด์ส่วนขยายรุ่นก่อนหน้าเท่านั้น ส่วนหน้าถูกสร้างแล้ว แต่ไม่ได้ทดสอบผ่านเบราว์เซอร์ |
| `azd ai agent delete --force` | เรียกใช้จริง เอเจนต์และเวอร์ชันต่าง ๆ ถูกลบออกแล้ว |
| การทดสอบออฟไลน์ (`hosted-agent` 2, `chatkit-server` 4), การสร้างคอนเทนเนอร์ และ `/readiness` การตรวจสอบสถานะ | การทดสอบและการสร้างคอนเทนเนอร์ผ่านในเครื่อง `/readiness` ส่งคืน HTTP 200 และการตรวจสอบสถานะของ Docker ผ่าน ทั้งหมดนี้กำหนดให้เป็นการตรวจสอบ CI สำหรับ pull request แล้ว แต่เวิร์กโฟลว์ที่เขียนใหม่ยังไม่ได้ทำงานบน GitHub |

**ยังไม่ได้ดำเนินการ:** ตัวเลือก B (`deploy.py` การพุชไปยังรีจิสทรีของคุณเองและการลงทะเบียนอิมเมจ), งาน
งานทดสอบแบบ smoke test ด้วย GitHub Actions ที่ดำเนินการด้วยตนเอง และการสร้างคอนเทนเนอร์ CI ที่โฮสต์บน GitHub

## การแก้ไขปัญหา

### เอเจนต์ไม่ตอบสนอง
- ตรวจสอบว่าได้ปรับใช้เอเจนต์ที่โฮสต์ไว้และกำลังทำงานใน Microsoft Foundry
- ตรวจสอบว่า `HOSTED_AGENT_NAME` ตรงกับการปรับใช้ของคุณ และมีเวอร์ชันเผยแพร่ที่ **ใช้งานอยู่**

### ข้อผิดพลาดของที่เก็บเวกเตอร์
- ตรวจสอบให้แน่ใจว่า `VECTOR_STORE_ID` ตั้งค่าอย่างถูกต้อง
- ตรวจสอบว่าที่เก็บเวกเตอร์มีข้อมูลพนักงาน

### ข้อผิดพลาดในการรับรองความถูกต้อง
- เรียกใช้ `az login` เพื่อรีเฟรชข้อมูลประจำตัว
- ตรวจสอบว่าคุณมีสิทธิ์เข้าถึงโปรเจ็กต์ Microsoft Foundry

## แหล่งข้อมูล

- [เอเจนต์ที่โฮสต์บน Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [ตัวอย่าง OpenAI ChatKit แบบโฮสต์ด้วยตนเอง](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [การดำเนินการ GitHub สำหรับ AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [ทดสอบ Smoke Test ของ Microsoft Foundry Agents ด้วย GitHub Actions (บล็อก)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [ภาพรวม Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [เอเจนต์แบบพรอมป์ตใน Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ใช้ Microsoft Copilot harness กับเอเจนต์แบบพรอมป์ต (รุ่นพรีวิว)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [ประกาศ Microsoft Copilot harness และความยืดหยุ่นของเอเจนต์ที่โฮสต์](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [เอเจนต์ที่ขับเคลื่อนด้วย Microsoft Copilot harness ใน Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [เปรียบเทียบเอเจนต์แบบประกาศกำหนดกับเอเจนต์กลไกแบบกำหนดเองสำหรับ Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [การผสานรวม Microsoft Agent Framework กับ Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [การควบคุมการเข้าถึงตามบทบาทใน Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## ขั้นตอนถัดไป

สำหรับ **เอเจนต์ทดสอบโดยเฉพาะ**, ให้เรียกใช้ `azd ai agent show --output json` ในสำเนาที่เริ่มต้นใช้งานแล้ว
และยืนยันชื่อก่อนเรียกใช้ `azd ai agent delete --force`. การดำเนินการนี้จะลบ **ทุกเวอร์ชัน**
และยุติเซสชันของเอเจนต์ ลบการสนทนาทดสอบ ที่เก็บเวกเตอร์ของไดเรกทอรีพนักงาน
ที่เก็บเวกเตอร์ **และไฟล์ต้นทางที่อัปโหลดแยกต่างหาก** เฉพาะในกรณีที่คุณสร้างสิ่งเหล่านี้สำหรับแบบฝึกหัดนี้เท่านั้น
ลบอิมเมจที่คุณสร้าง ลบกลุ่มทรัพยากรสำหรับห้องปฏิบัติการโดยเฉพาะ
ก็ต่อเมื่อยืนยันแล้วว่าไม่มีโปรเจ็กต์ โมเดล หรือข้อมูลที่ใช้ร่วมกันอยู่ในนั้น หยุดเซิร์ฟเวอร์
ในเครื่องและลบ `chatkit-server/chatkit_onboarding.db` หากคุณไม่ต้องการบันทึกบทสนทนาของเซิร์ฟเวอร์นั้นอีกต่อไป

เอเจนต์ของคุณทำงานบนโครงสร้างพื้นฐานที่ Microsoft จัดการ หากต้องการนำไปใช้งานจริงในองค์กร —
โดยควบคุมว่าข้อมูลจะถูกจัดเก็บไว้ที่ใด (อธิปไตยทางข้อมูล เครือข่ายส่วนตัว การใช้ Azure ของคุณเอง
Cosmos DB / Storage / AI Search) และการกำกับดูแลเครื่องมือของเอเจนต์ — อ่านต่อที่
**[บทเรียนที่ 5: เอเจนต์ที่โฮสต์สำหรับระบบใช้งานจริง](../lesson-5-hosted-agents-production/README.md)**, ซึ่ง
อธิบายความแตกต่างที่สำคัญระหว่าง **Hosted Agents** กับ **Capability Hosts**.

เมื่อปรับใช้เอเจนต์แล้ว คุณยังสามารถ [เรียกใช้ตามกำหนดเวลาด้วย routines](../lesson-10-routines/README.md)
(รุ่นพรีวิว) และ [ตรวจสอบการทำงานในระบบจริง](../lesson-12-production-monitoring/README.md).
หากต้องการควบคุมการเปลี่ยนแปลงด้วย smoke test และการประเมินผล แล้วจึงโปรโมตเวอร์ชันที่ผ่านการทดสอบ โปรดดู
[บทเรียนที่ 13: CI/CD สำหรับเอเจนต์](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->