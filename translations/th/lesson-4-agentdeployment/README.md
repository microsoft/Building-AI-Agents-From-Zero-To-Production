# บทเรียน 4: การปรับใช้เอเจนต์บน Microsoft Foundry Hosted Agents + ChatKit

บทเรียนนี้สาธิตวิธีปรับใช้เอเจนต์ที่ใช้เครื่องมือกับ Microsoft Foundry ในรูปแบบ hosted agent และสร้างฟรอนต์เอนด์ที่ใช้ ChatKit เพื่อโต้ตอบกับเอเจนต์

## สถาปัตยกรรม

hosted agent เป็น **ตัวเดียว `DevOnboardingAgent`** (ที่ทำงานบน `gpt-5.1`) ซึ่งตอบคำถามเกี่ยวกับการเริ่มงานของนักพัฒนาด้วยเครื่องมือที่โฮสต์ไว้สองรายการ ได้แก่ **File Search** ซึ่งค้นหาจากเวกเตอร์สโตร์ไดเรกทอรีพนักงาน และเครื่องมือ **Microsoft Learn MCP** ฟรอนต์เอนด์ React ของ ChatKit ติดต่อกับแบ็กเอนด์ FastAPI ซึ่งเรียกใช้เอเจนต์ผ่าน Foundry **Responses API**.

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
   (ตัวอย่างในหลักสูตรใช้ North Central US โปรดตรวจสอบ [ความพร้อมให้บริการปัจจุบัน](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** ที่ผ่านการยืนยันตัวตนแล้ว (`az login`)
3. **Azure Developer CLI** (`azd`) พร้อมส่วนขยาย Microsoft Foundry สำหรับการปรับใช้ที่แนะนำ
4. **Python 3.13** สำหรับ runtime ที่โฮสต์ (ChatKit รองรับ Python 3.12 ด้วย)และ **Node.js 22.12+** สำหรับ Vite
5. การ `gpt-5.1` ปรับใช้และเวกเตอร์สโตร์ไดเรกทอรีพนักงาน **ในโปรเจกต์เดียวกัน**. ใช้ [สคริปต์ตั้งค่าเวกเตอร์สโตร์ของหลักสูตร](../../../setup_vector_store.py) หากจำเป็น
6. บทบาท **Foundry Project Manager** สำหรับปรับใช้ และสิทธิ์เข้าถึงโมเดลและเครื่องมือที่เหมาะสมสำหรับข้อมูลประจำตัวของเอเจนต์ ดูที่ [สิทธิ์ของ hosted agent](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## เริ่มต้นอย่างรวดเร็ว

> **เหตุใดจึงใช้ hosted agent?** prompt agent ให้ Foundry เรียกใช้การกำหนดค่าโมเดล คำสั่ง
> และเครื่องมือที่รองรับ ส่วน hosted agent จะเรียกใช้โค้ดและเฟรมเวิร์กของคุณเอง
> หลักสูตรนี้ยังคงให้คุณเป็นเจ้าของการประสานงานด้วย Microsoft Agent Framework การจัดการ dependencies และการส่งต่องานในอนาคต
> ขณะที่ Foundry จัดการการโฮสต์
> การปรับใช้ด้านล่างเริ่มจากเอเจนต์เริ่มงานที่ใช้เครื่องมือเพียงตัวเดียว ไม่ใช่เวิร์กโฟลว์หลายเอเจนต์แบบเต็มจากบทเรียน 2–3
> โปรดกลับไปดู
> การเลือกประเภทเอเจนต์ในบทเรียน 1 [ก่อนเลือก runtime สำหรับสถานการณ์ของคุณ](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> ก่อนเลือก runtime สำหรับสถานการณ์ของคุณ

### 1. ตั้งค่าตัวแปรสภาพแวดล้อม

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. ปรับใช้ Hosted Agent

**ตัวเลือก A: ปรับใช้ซอร์สโค้ดด้วย `azd` (แนะนำ ไม่จำเป็นต้องใช้ Docker หรือ registry).** เริ่มต้นที่
`lesson-4-agentdeployment`. manifest ใช้โปรเจกต์และโมเดลที่มีอยู่แล้ว อย่าจัดเตรียมโปรเจกต์ใหม่เพียงเพื่อเรียกใช้ตัวอย่างนี้ เมื่อใช้
1.40.2 และส่วนขยาย `azd` ส่วนขยาย `azure.ai.agents` 1.3.1
scaffold Python แบบไม่โต้ตอบจะตั้งค่าเริ่มต้นเป็นการปรับใช้โค้ด เทมเพลตนี้เลือกตัวเลือกดังกล่าวไว้แล้ว:
ระบุ Python 3.13 และ `codeConfiguration` อัปโหลด `main.py`. `azd deploy` ซอร์สโค้ดเพื่อสร้างจากระยะไกล โดยจะ
ไม่ **สร้าง Dockerfile ที่อยู่ข้างเคียง บริการจะ** ตัด
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) สภาพแวดล้อมเสมือน `.env` ไฟล์
และไฟล์อื่น ๆ ในเครื่องออกจากการอัปโหลด การปรับใช้และการเรียกใช้อาจมีค่าใช้จ่าย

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

ใช้ไดเรกทอรีปลายทางใหม่สำหรับ `init`; เรียกใช้ `azd` คำสั่งถัดไปและแก้ไขเอเจนต์ในสำเนา
ที่เริ่มต้นใช้งานแล้ว ใช้ **รหัสทรัพยากร** ของโปรเจกต์สำหรับ `--project-id`ไม่ใช่ปลายทาง API แบบ HTTPS ของโปรเจกต์
การปรับใช้จะอ่าน `azd` สภาพแวดล้อม **ไม่ใช่** บทเรียนของคุณ `.env`. Foundry จะใส่ `FOUNDRY_PROJECT_ENDPOINT`;
ส่วน manifest ระบุค่าโมเดลและเวกเตอร์สโตร์ รอจนเวอร์ชันของคุณแสดงสถานะ
**ทำงานอยู่**, จากนั้นตั้งค่า `HOSTED_AGENT_NAME` ในบทเรียน `.env` เป็น **ชื่อเอเจนต์ที่ปรับใช้แล้ว**
จาก `show`. การใช้ชื่อเอเจนต์ของผู้อื่นซ้ำจะสร้างเวอร์ชันหนึ่งของเอเจนต์นั้น
ดูวิธีตรวจสอบปลายทาง ไฟล์เซสชัน และบันทึกได้ที่ [การจัดการ hosted
agent ที่ปรับใช้แล้ว](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
ดู [การโฮสต์ด้วย Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**ตัวเลือก B: ลงทะเบียนคอนเทนเนอร์ Linux ของคุณเอง.** ใช้ registry ที่มีอยู่ คุณต้องมีสิทธิ์ push
และ managed identity ของโปรเจกต์ Foundry ต้องมีบทบาท **AcrPull** (หรือ **Container Registry Repository
Reader** บน registry ที่เปิดใช้งาน ABAC). ดูที่ [ข้อกำหนดและสิทธิ์ของคอนเทนเนอร์](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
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

Foundry จะจัดเตรียมแต่ละเวอร์ชันที่ลงทะเบียนโดยอัตโนมัติ ส่วน [Bicep สำหรับ registry](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
ที่เป็นทางเลือกจะสร้างเฉพาะ ACR และ resource group เท่านั้น ไม่ได้กำหนดค่า Foundry หรือมอบหมายบทบาทให้ registry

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
โดยไม่เรียกใช้ Foundry เมื่อส่งข้อความ ระบบจะใช้ข้อมูลประจำตัวนักพัฒนาของคุณและรีลีสเริ่มต้นของเอเจนต์ที่ระบุชื่อ
ChatKit เก็บบันทึกการสนทนา SQLite ในเครื่องของตัวเอง และส่งข้อความล่าสุดไปพร้อมกับแต่ละรอบ
ของการสนทนา

### 4. เริ่มฟรอนต์เอนด์ ChatKit

ใน **เทอร์มินัลใหม่อีกหน้าต่างที่รูทของ repository**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

เปิด `http://localhost:3000`. Vite ทำ proxy `/chatkit` ไปยัง `127.0.0.1:8001`; หากเปลี่ยนพอร์ตของ
แบ็กเอนด์ ให้ตั้งค่า `BACKEND_URL` เมื่อเริ่ม Vite เซิร์ฟเวอร์ทั้งสองเป็น **เดโมในเครื่องสำหรับผู้ใช้คนเดียว**.
แบ็กเอนด์รับ `/chatkit` คำขอจากต้นทางของเบราว์เซอร์ที่ตรงกันทุกประการเท่านั้น
`http://localhost:3000` และมี `application/json` ชนิดเนื้อหา คำขอที่ไม่มี
`null`หรือมี Origin ต่างกันจะถูกปฏิเสธ รวมถึงการเรียก API จากบรรทัดคำสั่งที่ไม่มี origin ด้วย
การตรวจสอบคำขอจากเบราว์เซอร์เหล่านี้ไม่ใช่การยืนยันตัวตน
อย่าเปิดเผย proxy หรือแบ็กเอนด์ให้ผู้ใช้อื่นเข้าถึง ระบบใช้งานจริงต้องมีการยืนยันตัวตน บริบทสโตร์เฉพาะผู้ใช้
เส้นทาง `/chatkit` แบบ same-origin และต้องลงทะเบียน `VITE_CHATKIT_API_DOMAIN_KEY`
ในเวลาสร้างฟรอนต์เอนด์ เบราว์เซอร์ยังต้องเข้าถึง OpenAI ChatKit CDN ได้ด้วย

### 5. ทดสอบแอปพลิเคชัน

เปิด `http://localhost:3000` ในเบราว์เซอร์แล้วลองใช้คำถามเหล่านี้:

**ค้นหาพนักงาน:**
- “ฉันเพิ่งเริ่มงานที่นี่! มีใครเคยทำงานที่ Microsoft บ้างไหม?”
- “ใครมีประสบการณ์กับ Azure Functions บ้าง?”

**แหล่งเรียนรู้:**
- “สร้างเส้นทางการเรียนรู้สำหรับ Kubernetes”
- “ฉันควรสอบใบรับรองอะไรสำหรับสถาปัตยกรรมคลาวด์?”

**ความช่วยเหลือด้านการเขียนโค้ด:**
- “ช่วยเขียนโค้ด Python สำหรับเชื่อมต่อกับ CosmosDB ให้หน่อย”
- “แสดงวิธีสร้าง Azure Function ให้หน่อย”

**คำถามที่ครอบคลุมเครื่องมือสองรายการ:**
- “ฉันกำลังเริ่มงานเป็นวิศวกรคลาวด์ ควรติดต่อใครและควรเรียนรู้อะไรบ้าง?”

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

## เอเจนต์และเครื่องมือ

hosted agent เป็น **เอเจนต์ตัวเดียว** (`DevOnboardingAgent`ซึ่งกำหนดไว้ใน `hosted-agent/main.py`) และจัดการงานเริ่มต้นสามด้าน แทนที่จะประสานงานกับเอเจนต์ย่อยแยกกัน เอเจนต์จะเปิดให้ใช้ความสามารถแต่ละอย่างเป็นเครื่องมือ (หรือให้โมเดลจัดการโดยตรง):

| ความสามารถ | วิธีจัดการ | เครื่องมือ |
|-----------|------------------|------|
| **ค้นหาและเชื่อมต่อกับพนักงาน** | File Search ที่โฮสต์บน Foundry ซึ่งค้นหาจากเวกเตอร์สโตร์ไดเรกทอรีพนักงาน | `client.get_file_search_tool(vector_store_ids=[...])` |
| **การเรียนรู้และการฝึกอบรม** | เซิร์ฟเวอร์ Microsoft Learn MCP (เครื่องมือ MCP ที่โฮสต์) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **ความช่วยเหลือด้านการเขียนโค้ด** | จัดการโดย `gpt-5.1` โมเดลโดยตรง — ไม่มีเครื่องมือภายนอก | — |

เอเจนต์สร้างขึ้นด้วย `Agent(client=client, ...)` และให้บริการบนพอร์ต 8088 ด้วย
`ResponsesHostServer(agent).run()`. โฮสต์อะแดปเตอร์จัดการประวัติ Responses ส่วนไคลเอ็นต์โมเดลภายใน
จะไม่เก็บบันทึกการสนทนาซ้ำอีกชุด

> **หมายเหตุการออกแบบ.** ร่างก่อนหน้าของบทเรียนนี้ใช้ `HandoffBuilder` เวิร์กโฟลว์หลายเอเจนต์ (คัดแยก → ผู้เชี่ยวชาญเฉพาะด้าน). เอเจนต์ที่เผยแพร่เป็นเอเจนต์ตัวเดียวที่ใช้เครื่องมือ ซึ่งปรับใช้และทำความเข้าใจได้ง่ายกว่าสำหรับการถามตอบเกี่ยวกับการเริ่มงาน หากต้องการดูตัวอย่างการประสานงานและส่งต่องานระหว่างหลายเอเจนต์ โปรดดูบทเรียน 2 และบทเรียน 3

## ทดสอบการทำงานของ Hosted Agent (เกณฑ์ CI)

การปรับใช้ hosted agent “สำเร็จ” เป็นเพียงหลักฐานว่า control plane ยอมรับ
คำจำกัดความแล้ว แต่ไม่ได้ **พิสูจน์** ว่าเอเจนต์ตอบได้จริง การขาด dependency
การกำหนดเส้นทางโมเดลผิด หรือการเชื่อมต่อหมดอายุ อาจทำให้เอเจนต์แสดงสถานะผ่านแต่ไม่ตอบสนอง

บทเรียนนี้มี **การทดสอบเบื้องต้น** แบบเบา ๆ ซึ่งเป็นเกณฑ์ตรวจสอบหลังปรับใช้ที่รวดเร็วและมีค่าใช้จ่ายต่ำ
โดยใช้ [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action เพื่อส่งคำขอ POST พร้อมพรอมป์ต์ไปยังปลายทาง Foundry **Responses** ของเอเจนต์
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
และตรวจสอบข้อความที่ได้รับกลับมา ช่วยตรวจจับการปรับใช้ที่เสียหาย ปัญหาการยืนยันตัวตนที่ถดถอย
การเปลี่ยนแปลง system prompt และปัญหาการจัดการเธรดได้ภายในไม่กี่วินาที

> การทดสอบเบื้องต้น **ไม่ใช่** สิ่งที่ใช้แทนการประเมินผลแบบเต็มรูปแบบใน
> [บทเรียน 3](../lesson-3-agent-evals/README.md) — แต่เป็นสิ่งที่เสริมกัน การทดสอบเบื้องต้น
> ตอบคำถามว่า *"เอเจนต์เข้าถึงได้ ตอบสนอง และทำตามความคาดหวังพื้นฐานของพรอมป์ต์หรือไม่?"*;
> ส่วนการประเมินผลตอบคำถามว่า *"คำตอบมีคุณภาพดีแค่ไหน?"*. เรียกใช้เกณฑ์ตรวจสอบที่มีค่าใช้จ่ายต่ำนี้ทุกครั้งที่ปรับใช้

### สิ่งที่ทดสอบ

แค็ตตาล็อกอยู่ที่ [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
และทดสอบงานทั้งสามด้านของเอเจนต์ รวมถึงการทำตามพรอมป์ต์และการจัดการบทสนทนาหลายรอบ:

| การทดสอบ | สิ่งที่ตรวจสอบ |
|------|------------------|
| `reachability` | เอเจนต์ตอบด้วยข้อความที่ไม่ว่างและตรงประเด็น |
| `employee-search` | โดเมนการค้นหาไฟล์ส่งกลับ `200` (คำตอบที่ถูกต้องและขึ้นอยู่กับข้อมูล) |
| `learning-path` | โดเมนการเรียนรู้กล่าวถึงหัวข้อและสร้างคำตอบในรูปแบบเส้นทางการเรียนรู้ |
| `coding-assistance` | โดเมนการเขียนโค้ดส่งกลับคำตอบ Python ที่มีรูปแบบเป็นโค้ด |
| `prompt-adherence-offtopic` | คำตอบหลีกเลี่ยงคำเฉพาะเกี่ยวกับสูตรเค้ก ซึ่งเป็นเพียงตัวชี้วัดแทน ไม่ใช่การประเมินคุณภาพ |
| `threading-turn-1/2` | สถานะบทสนทนาถูกเก็บไว้ระหว่างแต่ละรอบผ่าน `previous_response_id` |

### เรียกใช้ใน CI

เวิร์กโฟลว์ [ตรวจสอบความถูกต้องของหลักสูตร Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
ตรวจสอบการทำงานของ Python การสร้างฟรอนต์เอนด์ แพ็กเกจการปรับใช้ และเอกสาร โดยไม่ต้องมีบัญชี Azure
ดูที่ [ตรวจสอบตัวอย่าง](../README.md#validate-the-samples) สำหรับคำสั่งในเครื่อง
การทดสอบเบื้องต้นที่เชื่อมต่อกับ Azure แยกต่างหาก ใน Actions ให้เลือก **Foundry course validation → Run
workflow** ที่ `main`เลือก `hosted` และระบุเอเจนต์ที่มีอยู่ การส่งพรอมป์ต์มีค่าใช้จ่าย
แต่จะไม่ปรับใช้ทรัพยากร

กำหนดค่า **ตัวแปร** และ **ข้อมูลลับ** เหล่านี้ใน repository สำหรับงานทดสอบเบื้องต้น:

| ประเภท | ชื่อ | ค่า |
|------|------|-------|
| ตัวแปร | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| ตัวแปร | `HOSTED_AGENT_NAME` | ชื่อเอเจนต์ที่ปรับใช้แล้ว (เช่น `dev-onboarding` — ต้องตรงกับการปรับใช้ของคุณ) |
| ข้อมูลลับ | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | ข้อมูลประจำตัวแบบ federated ของ OIDC สำหรับ `azure/login` |

ข้อมูลประจำตัวของ runner ต้องมีบทบาท **Foundry User** ที่ขอบเขต **ของโปรเจกต์ Foundry** สำหรับ
การดำเนินการ Responses และ conversation ของตัวอย่างนี้ บทบาทนี้เคยมีชื่อว่า **Azure AI User**;
โดย ID ของบทบาทยังคงเดิม ใช้ ID ของบทบาทระหว่างการเปลี่ยนชื่อ:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### เรียกใช้ในเครื่อง

คุณเรียกใช้แค็ตตาล็อกเดียวกันก่อน push ได้ รับโทเค็น data-plane ที่กำหนดขอบเขตเป็น
`https://ai.azure.com/` แล้วชี้ runner ไปยังการปรับใช้ของคุณ:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

รหัสออก: `0` ผ่านทั้งหมด `1` มี assertion ที่ไม่ผ่าน `2` เกิดข้อผิดพลาดกับ runner (แค็ตตาล็อกไม่ถูกต้อง / โทเค็น).

## สิ่งที่ผ่านการตรวจสอบ

ตรวจสอบเมื่อวันที่ 10 ธันวาคม 2026 กับโปรเจกต์ Microsoft Foundry ชั่วคราวที่มีการปรับใช้ `gpt-5.1` หนึ่งรายการ

| ขั้นตอน | ผลลัพธ์ |
|------|--------|
| `setup_vector_store.py` รอให้การทำดัชนีเสร็จสิ้น จากนั้นเอเจนต์จะตอบคำถามเกี่ยวกับไดเรกทอรีพนักงาน | เรียกใช้จริง |
| เรียกใช้ hosted agent ในเครื่อง: ได้คำตอบเกี่ยวกับไดเรกทอรีที่มีข้อมูลรองรับและคำตอบด้านการเขียนโค้ด | เรียกใช้จริง |
| การปรับใช้ซอร์สโค้ดตัวเลือก A `show`, `doctor`สองครั้งในเซสชันเดียว และเรียกคืนข้อมูลจากรอบแรก | เรียกใช้จริงด้วยส่วนขยาย `azure.ai.agents` รุ่นก่อนหน้า (เบต้า.22) และอีกครั้งด้วย `azd` 1.40.2 และ `azure.ai.agents` 1.3.1 |
| กรณีทดสอบเบื้องต้นใน `hosted-agent/tests/smoke-tests.json` กับเอเจนต์ที่ปรับใช้แล้ว | การเรียกใช้ครั้งแรกผ่าน 6 จาก 7 รายการ เพราะเอเจนต์ตอบคำขอที่ไม่เกี่ยวข้อง คำสั่งกำหนดขอบเขตใน `main.py` ได้รับการปรับให้เข้มงวดขึ้น และเมื่อนำมาทดสอบซ้ำก็ผ่าน 7 จาก 7 รายการบนชุดเครื่องมือทั้งสอง |
| แบ็กเอนด์ ChatKit กับเอเจนต์ที่ติดตั้งใช้งานแล้ว: การตอบกลับแบบสตรีมและการเล่นบทสนทนาซ้ำหลังรีสตาร์ต | ทดสอบการทำงานจริงด้วยบิลด์ส่วนขยายรุ่นก่อนหน้าเท่านั้น ส่วนฟรอนต์เอนด์สร้างบิลด์แล้ว แต่ไม่ได้ทดสอบผ่านเบราว์เซอร์ |
| `azd ai agent delete --force` | ทดสอบการทำงานจริงแล้ว โดยนำเอเจนต์และเวอร์ชันต่าง ๆ ออกแล้ว |
| การทดสอบแบบออฟไลน์ (`hosted-agent` 2, `chatkit-server` 4), การสร้างคอนเทนเนอร์ และ `/readiness` โพรบ | การทดสอบและการสร้างคอนเทนเนอร์ผ่านบนเครื่องแล้ว ส่วน `/readiness` ส่งคืน HTTP 200 และการตรวจสอบสถานะของ Docker ผ่าน ทั้งหมดนี้ตั้งค่าไว้เป็นการตรวจสอบ CI สำหรับ pull request แต่เวิร์กโฟลว์ที่เขียนใหม่ยังไม่ได้ทำงานบน GitHub |

**ไม่ได้ดำเนินการ:** ตัวเลือก B (`deploy.py` การพุชไปยังรีจิสทรีของคุณเองและการลงทะเบียนอิมเมจ), งาน
งาน smoke test ด้วยตนเองของ GitHub Actions และการสร้างคอนเทนเนอร์ CI ที่โฮสต์บน GitHub

## การแก้ไขปัญหา

### เอเจนต์ไม่ตอบสนอง
- ตรวจสอบว่าได้ติดตั้งใช้งานเอเจนต์ที่โฮสต์ไว้และกำลังทำงานใน Microsoft Foundry
- ตรวจสอบว่า `HOSTED_AGENT_NAME` ตรงกับการติดตั้งใช้งานของคุณ และเวอร์ชันรีลีส **กำลังใช้งานอยู่**

### ข้อผิดพลาดของ vector store
- ตรวจสอบให้แน่ใจว่า `VECTOR_STORE_ID` ตั้งค่าไว้อย่างถูกต้อง
- ตรวจสอบว่า vector store มีข้อมูลพนักงานอยู่

### ข้อผิดพลาดในการรับรองความถูกต้อง
- เรียกใช้ `az login` เพื่อรีเฟรชข้อมูลรับรอง
- ตรวจสอบให้แน่ใจว่าคุณมีสิทธิ์เข้าถึงโปรเจกต์ Microsoft Foundry

## แหล่งข้อมูล

- [เอเจนต์ที่โฮสต์บน Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [ตัวอย่าง OpenAI ChatKit แบบโฮสต์ด้วยตนเอง](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [GitHub Action สำหรับ Smoke Test ของ AI](https://github.com/marketplace/actions/ai-smoke-test)
- [ทดสอบ Smoke Test ของเอเจนต์ Microsoft Foundry ด้วย GitHub Actions (บล็อก)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [ภาพรวม Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [เอเจนต์พรอมป์ตใน Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ใช้ Microsoft Copilot harness กับเอเจนต์พรอมป์ต (ตัวอย่าง)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [ประกาศ Microsoft Copilot harness และความยืดหยุ่นของเอเจนต์ที่โฮสต์](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [เอเจนต์ที่ขับเคลื่อนด้วย Microsoft Copilot harness ใน Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [เปรียบเทียบเอเจนต์แบบประกาศกับเอเจนต์กลไกแบบกำหนดเองสำหรับ Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [การผสานรวม Microsoft Agent Framework กับ Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [การควบคุมการเข้าถึงตามบทบาทใน Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## ขั้นตอนถัดไป

สำหรับ **เอเจนต์ทดสอบเฉพาะ**, ให้เรียกใช้ `azd ai agent show --output json` ในสำเนาที่เริ่มต้นใช้งานแล้ว
และยืนยันชื่อก่อนเรียกใช้ `azd ai agent delete --force`. การดำเนินการนี้จะลบ **ทุกเวอร์ชัน**
และยุติเซสชันของเอเจนต์ ลบบทสนทนาทดสอบใด ๆ,
vector store **และไฟล์ต้นฉบับที่อัปโหลดแยกต่างหาก** เฉพาะเมื่อคุณสร้างรายการเหล่านี้สำหรับแบบฝึกหัดนี้เท่านั้น
ลบอิมเมจที่คุณสร้างด้วย ลบ
กลุ่มทรัพยากรสำหรับแล็บเฉพาะ หลังจากยืนยันแล้วว่าไม่มีโปรเจกต์ โมเดล หรือข้อมูลที่ใช้ร่วมกันอยู่ภายในเท่านั้น หยุด
เซิร์ฟเวอร์ในเครื่องและลบ `chatkit-server/chatkit_onboarding.db` หากคุณไม่ต้องการทรานสคริปต์อีกต่อไป

เอเจนต์ของคุณทำงานบนโครงสร้างพื้นฐานที่ Microsoft จัดการ หากต้องการนำไปใช้จริงในระดับองค์กร —
โดยควบคุมตำแหน่งที่จัดเก็บข้อมูล (อธิปไตยของข้อมูล เครือข่ายส่วนตัว และการนำ Azure ของคุณเองมาใช้กับ
Cosmos DB / Storage / AI Search) รวมถึงการกำกับดูแลเครื่องมือ — ให้ไปต่อที่
**[บทเรียนที่ 5: เอเจนต์ที่โฮสต์สำหรับใช้งานจริง](../lesson-5-hosted-agents-production/README.md)**, ซึ่ง
อธิบายความแตกต่างสำคัญระหว่าง **เอเจนต์ที่โฮสต์** กับ **โฮสต์ความสามารถ**.

เมื่อติดตั้งใช้งานเอเจนต์แล้ว คุณยังสามารถ [เรียกใช้ตามกำหนดเวลาด้วย routines](../lesson-10-routines/README.md)
(ตัวอย่าง) และ [ตรวจติดตามในการใช้งานจริง](../lesson-12-production-monitoring/README.md).
หากต้องการกำหนดให้มี smoke test และการประเมินก่อนรับการเปลี่ยนแปลง แล้วจึงเลื่อนเวอร์ชันที่ผ่านการทดสอบไปใช้งาน โปรดดู
[บทเรียนที่ 13: CI/CD สำหรับเอเจนต์](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->