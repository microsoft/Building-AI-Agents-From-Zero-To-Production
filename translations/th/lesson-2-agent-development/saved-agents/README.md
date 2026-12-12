# เรียกใช้งานงานเริ่มต้นใช้งานเดียวกันด้วยรันไทม์พรอมป์ต์ Foundry สองแบบ

เอเจนต์ [พรอมป์ต์ที่บันทึกไว้](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) มีชื่อและเวอร์ชันในโปรเจ็กต์ Foundry ของคุณ Foundry จะเรียกใช้คำสั่งของเอเจนต์ ซึ่งแตกต่างจากตัวอย่าง DevUI ของ Lesson 2 ที่ Python เป็นผู้ควบคุมการเรียกใช้โมเดล และแตกต่างจาก [เอเจนต์ที่โฮสต์ของ Lesson 4](../../lesson-4-agentdeployment/README.md)ซึ่ง Foundry เป็นผู้เรียกใช้ **โค้ดของคุณ**.

| ลองทำสิ่งนี้ | สิ่งที่ควรสังเกต |
| --- | --- |
| [รันไทม์พรอมป์ต์เริ่มต้น](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | เอเจนต์ที่มีเวอร์ชันจะตอบคำถามในเช็กลิสต์ โดยไม่ต้องมีคอนเทนเนอร์ การควบคุมการทำงานแบบกำหนดเอง หรือเครื่องมือ harness |
| [harness ของ Microsoft Copilot (รุ่นพรีวิว)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | ยังคงเป็นเอเจนต์พรอมป์ต์ โดยสามารถเขียนเช็กลิสต์ลงในพื้นที่ทำงานที่จัดการให้ และอ่านได้ในรอบถัดไป ไม่ต้องใช้ Docker image หรือ harness ในเครื่อง |

## 1. สร้างเอเจนต์พรอมป์ต์เริ่มต้น

ติดตั้ง [ข้อกำหนดระดับรูท](../../../../requirements.txt)ลงชื่อเข้าใช้ด้วย `az login`และคัดลอก [`.env.example`](../../../../.env.example) ไปยัง `.env` กำหนด `FOUNDRY_PROJECT_ENDPOINT` และ `FOUNDRY_MODEL` ให้เป็น **โปรเจ็กต์** ปลายทาง **และชื่อการดีพลอย**. ข้อมูลประจำตัวของคุณต้องมีสิทธิ์ **Foundry User** ในโปรเจ็กต์นั้น

จากไดเรกทอรีรูทของ repository:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

มองหา `Created onboarding-…, version …` ตามด้วยเช็กลิสต์ที่มีรายการอย่างน้อยหนึ่งรายการ สคริปต์จะสร้างเอเจนต์ที่มีชื่อไม่ซ้ำ เริ่มการสนทนา เรียกใช้ Responses endpoint ของเอเจนต์ แล้วลบการสนทนาและเอเจนต์ตัวอย่างเมื่อออกจากโปรแกรม ส่วน SDK `allow_preview=True` เปิดใช้ **ไคลเอ็นต์ที่กำหนดขอบเขตให้เอเจนต์**; แต่ไม่ได้เปิดใช้ harness ของ Copilot การเรียกใช้นี้มีค่าใช้จ่ายจากการใช้งานโมเดล หากคุณขัดจังหวะโปรเซสก่อนการล้างข้อมูล ให้ลบเฉพาะเอเจนต์ตัวอย่างที่พิมพ์แสดงไว้ใน Foundry

## 2. ทดลองใช้ harness ของ Copilot ที่จัดการให้ (พรีวิวสาธารณะ)

ใช้ **ชื่อเอเจนต์ใหม่**: ในช่วงพรีวิวนี้ คุณไม่สามารถเพิ่มหรือนำ harness ออกได้ด้วยการเปลี่ยนเวอร์ชันของเอเจนต์ที่มีอยู่ ตรวจสอบ [ภูมิภาคและโมเดลที่รองรับ](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) ก่อน การดีพลอยต้องรองรับการให้เหตุผลและการเรียกใช้เครื่องมือ ส่วนการดีพลอยที่ใช้โมเดลของคุณเองไม่รองรับ พรีวิวนี้ไม่มี SLA สำหรับการใช้งานจริง

ใช้ **โปรเจ็กต์การเรียนรู้ที่มีอยู่** และการดีพลอยโมเดล ติดตั้ง [azd และส่วนขยายของ Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)ลงชื่อเข้าใช้ด้วย `azd auth login`และเปิด `managed-harness` ในเทอร์มินัล เปิดใช้พรีวิวสำหรับเชลล์นั้น:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

ใน Bash ให้ใช้ `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`กำหนดสภาพแวดล้อม azd อย่างชัดเจน ซึ่งแยกต่างหากจาก Python ของ repository `.env`แทนที่ตัวยึดตำแหน่งด้านล่างด้วยค่าที่มีอยู่ของคุณ หาก `onboarding-checklist` มีการใช้งานอยู่แล้ว ให้เปลี่ยน `name` ของบริการใน `azure.yaml` เป็นชื่อใหม่ก่อนดีพลอย

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

ตรวจสอบเวอร์ชันที่เผยแพร่แล้ว โดยคำจำกัดความควรมี `kind: prompt`, `harness.type: microsoft_copilot_preview`และเปิดใช้เฉพาะการอ่านไฟล์กับการเขียนไฟล์/ในชุดเครื่องมือ harness ตัวอย่างนี้ไม่จำเป็นต้องใช้ shell การเข้าถึงเว็บ เอเจนต์ย่อย หรือการเชื่อมต่อเครื่องมือ

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

ตรวจสอบการดำเนินการกับไฟล์ใน trace การตอบกลับ ไม่ใช่เพียงข้อความอ้างว่าเขียนไฟล์แล้ว ในเอาต์พุตของ SDK การดำเนินการเหล่านี้คือ `function_call` รายการต่าง ๆ เช่น `create` และ `view`โดยแต่ละรายการจะตามด้วย `function_call_output`การสนทนาเดิม **เดียวกัน**. การสนทนาใหม่จะมีพื้นที่ทำงานแยกต่างหากและมองไม่เห็นไฟล์นี้ จึงไม่ใช่พื้นที่จัดเก็บเอกสารถาวร ในโค้ด SDK ให้ใช้ **ของเอเจนต์** Responses endpoint และระบุการสนทนาอย่างชัดเจนในทุกคำขอ โดย Responses endpoint ระดับโปรเจ็กต์ใช้แทนกันในกรณีนี้ไม่ได้

การอ่านข้อความเช็กลิสต์กลับมาไม่เหมือนกับการส่งไฟล์ที่ดาวน์โหลดได้ หากต้องการส่งไฟล์ที่สร้างขึ้นหรือใช้ Toolbox **ข้อมูลประจำตัวของเอเจนต์** ก็ต้องมีสิทธิ์ Foundry User ในโปรเจ็กต์ด้วย การให้สิทธิ์เฉพาะนักพัฒนาไม่เพียงพอ แล็บนี้ไม่จำเป็นต้องใช้ความสามารถทั้งสองอย่าง

เมื่อทำเสร็จแล้ว ให้เรียกใช้ `azd ai agent delete` ในไดเรกทอรีของตัวอย่างนี้ ตรวจสอบชื่อเป้าหมายที่ข้อความยืนยัน และอย่า **ลบ** โปรเจ็กต์ที่ใช้ร่วมกันหรือกลุ่มทรัพยากร ในสคริปต์ `--no-prompt` ยังต้องมี `--force` เป็นการยินยอมอย่างชัดเจนด้วย ดูที่ [ใช้ harness ของ Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) สำหรับข้อจำกัดล่าสุดเกี่ยวกับเครื่องมือ ไฟล์ ข้อมูลประจำตัว และพรีวิว

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->