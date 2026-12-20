# สร้างเอเจนต์ AI ตั้งแต่ศูนย์จนถึงใช้งานจริง

![สร้างเอเจนต์ AI ตั้งแต่ศูนย์จนถึงใช้งานจริง](../../translated_images/th/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 รองรับหลายภาษา

#### ดูแลคำแปลโดย [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[ภาษาอาหรับ](../ar/README.md) | [ภาษาเบงกอล](../bn/README.md) | [ภาษาบัลแกเรีย](../bg/README.md) | [ภาษาพม่า (เมียนมา)](../my/README.md) | [ภาษาจีน (ตัวย่อ)](../zh-CN/README.md) | [ภาษาจีน (ตัวเต็ม ฮ่องกง)](../zh-HK/README.md) | [ภาษาจีน (ตัวเต็ม มาเก๊า)](../zh-MO/README.md) | [ภาษาจีน (ตัวเต็ม ไต้หวัน)](../zh-TW/README.md) | [ภาษาโครเอเชีย](../hr/README.md) | [ภาษาเช็ก](../cs/README.md) | [ภาษาเดนมาร์ก](../da/README.md) | [ภาษาดัตช์](../nl/README.md) | [ภาษาเอสโตเนีย](../et/README.md) | [ภาษาฟินแลนด์](../fi/README.md) | [ภาษาฝรั่งเศส](../fr/README.md) | [ภาษาเยอรมัน](../de/README.md) | [ภาษากรีก](../el/README.md) | [ภาษาฮิบรู](../he/README.md) | [ภาษาฮินดี](../hi/README.md) | [ภาษาฮังการี](../hu/README.md) | [ภาษาอินโดนีเซีย](../id/README.md) | [ภาษาอิตาลี](../it/README.md) | [ภาษาญี่ปุ่น](../ja/README.md) | [ภาษากันนาดา](../kn/README.md) | [ภาษาเขมร](../km/README.md) | [ภาษาเกาหลี](../ko/README.md) | [ภาษาลิทัวเนีย](../lt/README.md) | [ภาษามลายู](../ms/README.md) | [ภาษามาลายาลัม](../ml/README.md) | [ภาษามราฐี](../mr/README.md) | [ภาษาเนปาล](../ne/README.md) | [ภาษาไนจีเรียนพิดจิน](../pcm/README.md) | [ภาษานอร์เวย์](../no/README.md) | [ภาษาเปอร์เซีย (ภาษาฟาร์ซี)](../fa/README.md) | [ภาษาโปแลนด์](../pl/README.md) | [ภาษาโปรตุเกส (บราซิล)](../pt-BR/README.md) | [ภาษาโปรตุเกส (โปรตุเกส)](../pt-PT/README.md) | [ภาษาปัญจาบ (อักษรคุรมุขี)](../pa/README.md) | [ภาษาโรมาเนีย](../ro/README.md) | [ภาษารัสเซีย](../ru/README.md) | [ภาษาเซอร์เบีย (อักษรซีริลลิก)](../sr/README.md) | [ภาษาสโลวัก](../sk/README.md) | [ภาษาสโลวีเนีย](../sl/README.md) | [ภาษาสเปน](../es/README.md) | [ภาษาสวาฮีลี](../sw/README.md) | [ภาษาสวีเดน](../sv/README.md) | [ภาษาตากาล็อก (ภาษาฟิลิปิโน)](../tl/README.md) | [ภาษาทมิฬ](../ta/README.md) | [ภาษาเตลูกู](../te/README.md) | [ภาษาไทย](./README.md) | [ภาษาตุรกี](../tr/README.md) | [ภาษายูเครน](../uk/README.md) | [ภาษาอูรดู](../ur/README.md) | [ภาษาเวียดนาม](../vi/README.md)

> **ต้องการโคลนลงในเครื่อง?**
>
> ที่เก็บข้อมูลนี้มีคำแปลมากกว่า 50 ภาษา ซึ่งเพิ่มขนาดดาวน์โหลดอย่างมาก หากต้องการโคลนโดยไม่รวมคำแปล ให้ใช้ sparse checkout:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> วิธีนี้จะดาวน์โหลดทุกอย่างที่จำเป็นสำหรับเรียนจนจบหลักสูตร โดยใช้เวลาดาวน์โหลดน้อยลงมาก
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## หลักสูตรที่สอนพื้นฐานวงจรการพัฒนาเอเจนต์ AI

[![ใบอนุญาต GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![ผู้ร่วมพัฒนา GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![ปัญหาใน GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![คำขอดึง GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![ยินดีรับ PR](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord ของ Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 เริ่มต้นใช้งาน

หลักสูตรนี้มีบทเรียนที่ครอบคลุมพื้นฐานการสร้างและปรับใช้เอเจนต์ AI

แต่ละบทเรียนต่อยอดจากบทก่อนหน้า เราจึงแนะนำให้เริ่มตั้งแต่ต้นและเรียนต่อเนื่องไปจนจบ

หากต้องการศึกษาเพิ่มเติมเกี่ยวกับหัวข้อเอเจนต์ AI สามารถดูได้ที่ [หลักสูตรเอเจนต์ AI สำหรับผู้เริ่มต้น](https://aka.ms/ai-agents-beginners).

### พบปะผู้เรียนคนอื่น รับคำตอบสำหรับคำถามของคุณ

หากติดขัดหรือมีคำถามเกี่ยวกับการสร้างเอเจนต์ AI เข้าร่วมช่อง Discord เฉพาะของเราได้ที่ [Discord ของ Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### สิ่งที่ต้องมี

บทเรียนที่ 1 และ 5 เน้นการตัดสินใจด้านการออกแบบและการใช้งานจริง ส่วนบทเรียนอื่น ๆ มีตัวอย่างที่เรียกใช้ได้ คุณสามารถ [fork ที่เก็บนี้](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) เพื่อสร้างสำเนาของคุณเอง

ปัจจุบันหลักสูตรนี้ใช้สิ่งต่อไปนี้:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — โปรเจกต์ที่มีการปรับใช้ **ซีรีส์ GPT-5** โมเดล (ตัวอย่างเช่น `gpt-5.1`). อย่า **ใช้** โมเดล GPT-4o ที่เลิกให้บริการแล้ว / GPT-4.1
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — ลงชื่อเข้าใช้ด้วย `az login` ก่อนเรียกใช้ตัวอย่างใด ๆ
- **Python 3.12 ขึ้นไป**

โปรดตรวจสอบว่าคุณเข้าถึงบริการเหล่านี้ได้ก่อนเริ่มต้น

**วงจรชีวิตของโมเดล:** โมเดล Foundry จะเลิกให้บริการตามกำหนดการที่เผยแพร่ไว้ ณ วันที่ 10 ธันวาคม 2026 Microsoft Learn ระบุว่า `gpt-5-codex` (โมเดลของ coding agent) จะเลิกให้บริการในวันที่ **17 มีนาคม 2027** และ `gpt-5.1` ในวันที่ **13 กรกฎาคม 2027**; โมเดล GPT-5 และ GPT-6 รุ่นใหม่พร้อมใช้งานโดยทั่วไปแล้ว ตัวอย่างเอเจนต์ข้อความส่วนใหญ่จะอ่านชื่อการปรับใช้จากตัวแปรสภาพแวดล้อม เช่น `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` หรือ `MODEL_DEPLOYMENT`; บางตัวอย่างกำหนดให้ระบุค่า ขณะที่บางตัวอย่างมีค่าเริ่มต้น หากต้องการเปลี่ยนไปใช้โมเดลรุ่นใหม่ ให้ปรับใช้โมเดลนั้นแล้วเปลี่ยนตัวแปรของตัวอย่างหรือการกำหนดค่าเอเจนต์ที่บันทึกไว้ ไฟล์ manifest บางไฟล์ระบุโมเดลโดยตรง รวมถึงไฟล์ในบทเรียนที่ 8 `azure.yaml`. ตรวจสอบ [กำหนดการเลิกให้บริการโมเดล](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) ก่อนเริ่มต้น การตรวจสอบ CI รายสัปดาห์จะแจ้งเตือนเมื่อโมเดลที่ระบุในหลักสูตรนี้ใกล้เลิกให้บริการ

### พัฒนาในคอนเทนเนอร์

การกำหนดค่า [devcontainer](../../.devcontainer/devcontainer.json) ใช้
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` อิมเมจ และมี Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI รวมถึงส่วนขยาย Python และ Bicep
สำหรับ VS Code และยังใช้งานกับ GitHub Codespaces ได้ด้วย ส่วน `3-` คำนำหน้าใช้กำหนดเวอร์ชันหลักของ
อิมเมจ; `3.12` กำหนดเวอร์ชัน Python ให้ตรงกับที่ใช้ใน CI ของหลักสูตร
การตั้งค่าคอนเทนเนอร์ไม่ต้องใช้รีจิสทรีส่วนตัวหรือลงชื่อเข้าใช้ Azure

1. สำหรับการพัฒนาในเครื่อง ให้ติดตั้ง Docker Desktop (หรือ runtime อื่นที่เข้ากันได้กับ Docker) และส่วนขยาย VS Code **Dev Containers** จากนั้นเริ่ม Docker
2. เปิดที่เก็บนี้ใน VS Code แล้วเรียกใช้ **Dev Containers: Reopen in Container** จาก Command Palette หรือสร้าง Codespace สำหรับที่เก็บนี้
3. รอให้การตั้งค่าติดตั้งข้อกำหนด Python ที่รูทใน `/home/vscode/.venvs/course`, ซึ่งจะเลือกให้อัตโนมัติสำหรับ Python และเทอร์มินัลใหม่ อย่าเปิดใช้งาน virtual environment ที่สร้างไว้ในระบบปฏิบัติการของเครื่องโฮสต์
4. สร้างไฟล์รูท `.env` จาก [`.env.example`](../../.env.example), โดยคงค่าเดิมที่มีอยู่ไว้ แล้วกรอกการตั้งค่าโปรเจกต์และโมเดล Microsoft Foundry ของคุณ
5. ลงชื่อเข้าใช้ในเทอร์มินัลของคอนเทนเนอร์ด้วย `az login --use-device-code`. สำหรับบทเรียนการปรับใช้ ให้เรียกใช้ `azd auth login --use-device-code`.

ทำตามคำแนะนำในบทเรียนเพื่อเรียกใช้ตัวอย่าง พอร์ต DevUI **8090-8096**, พอร์ต A2A
พอร์ตเซิร์ฟเวอร์ **9000**, และพอร์ต ChatKit **3000** และ **8001** จะถูกส่งต่อโดยอัตโนมัติ
ไม่มีการเริ่มเอเจนต์หรือจัดเตรียมทรัพยากร Azure ระหว่างการตั้งค่าคอนเทนเนอร์

บทเรียนที่ 4 มีการพึ่งพาเพิ่มเติมสำหรับแบ็กเอนด์ เอเจนต์ที่โฮสต์ และฟรอนต์เอนด์ โปรดทำตาม
[คำแนะนำการตั้งค่า](./lesson-4-agentdeployment/README.md), โดยใช้
virtual environment แยกกันสำหรับส่วนประกอบ Python แต่ละรายการ เพื่อให้แต่ละรายการใช้ข้อกำหนดของตนเอง
ติดตั้งแพ็กเกจฟรอนต์เอนด์ด้วย `npm ci`
จากไดเรกทอรีฟรอนต์เอนด์ของบทเรียนนั้น

Python 3.12 ใน dev container สามารถเรียกใช้ตัวอย่างของหลักสูตรและ ChatKit ได้ สำหรับ
hosted runtime เอง ให้ใช้ Dockerfile ของ Python 3.13 หรือ `azd` ซอร์ส
การปรับใช้ของบทเรียน ซึ่งทั้งสองแบบเลือก runtime แยกจาก dev container

เมื่อใช้ GitHub Codespaces บนเบราว์เซอร์ ให้เริ่มฟรอนต์เอนด์จากไดเรกทอรีนั้น
โดยระบุชื่อโฮสต์ที่ส่งต่อและอนุญาตอย่างชัดเจนด้วยคำสั่ง
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

คอนเทนเนอร์สามารถเข้าถึง Docker daemon ของโฮสต์เพื่อสร้างอิมเมจของบทเรียนที่ 4 ได้ เปิดเฉพาะ
ที่เก็บข้อมูลที่เชื่อถือได้เท่านั้น เนื่องจากการเข้าถึง Docker ทำให้ควบคุม daemon ของโฮสต์ได้
ข้อมูลประจำตัว Azure จะไม่ถูกเมานต์จากโฮสต์ของคุณ ให้ลงชื่อเข้าใช้ภายในคอนเทนเนอร์อีกครั้ง
หลังสร้างใหม่ ไฟล์ `.env` ที่มีอยู่จะไม่ถูกเขียนทับระหว่างการตั้งค่าคอนเทนเนอร์

> **💰 ค่าใช้จ่ายและการล้างทรัพยากร.** บทเรียนภาคปฏิบัติจะสร้างทรัพยากร Azure จริง ได้แก่ โปรเจกต์ Microsoft Foundry
> การปรับใช้โมเดล ที่เก็บเวกเตอร์ และ (ในบทเรียนที่ 4–6) เอเจนต์และกล่องเครื่องมือที่โฮสต์
> ทรัพยากรเหล่านี้อาจมีค่าใช้จ่ายตราบใดที่ยังคงอยู่ เมื่อเรียนจบบทเรียนหรือหลักสูตรแล้ว ให้ลบ
> ทรัพยากรที่ไม่ต้องการอีกต่อไป วิธีที่ง่ายที่สุดคือจัดเก็บทุกอย่างไว้ในกลุ่มทรัพยากร
> เฉพาะ แล้วลบทั้งกลุ่มเมื่อใช้งานเสร็จ:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> คุณยังสามารถลบเอเจนต์ ที่เก็บเวกเตอร์ และกล่องเครื่องมือแต่ละรายการได้จากพอร์ทัล Foundry

> **หมายเหตุเกี่ยวกับโมเดล.** หลักสูตรนี้ให้บริการโมเดลทั้งหมดผ่าน **Microsoft Foundry**. โดย **ไม่**
> ใช้ *GitHub Models*, ซึ่งเลิกให้บริการเมื่อวันที่ **30 กรกฎาคม 2026** — Microsoft Foundry คือเส้นทางการย้ายระบบอย่างเป็นทางการ หากคุณมีโค้ดเก่าที่เรียกใช้ GitHub Models ให้เปลี่ยนไปใช้การปรับใช้โมเดล Foundry
> แทน
> การปรับใช้โมเดล

เริ่มจาก [การเลือกประเภทเอเจนต์](./lesson-1-agent-design/README.md#choosing-an-agent-type)
เพื่อเปรียบเทียบเอเจนต์แบบ prompt และเอเจนต์ที่โฮสต์ของ Foundry, harness ของ Microsoft Copilot **(เวอร์ชันพรีวิว)** ใน
Foundry และเอเจนต์ Microsoft 365 Copilot หลักการทำงานของ Developer Onboarding Agent ในหลักสูตรยังคงอยู่
ในโค้ดของคุณ ขณะที่ Foundry จัดการโฮสต์สำหรับใช้งานจริง

หากต้องการดูความแตกต่างในโค้ด ให้เรียกใช้ [แล็บเอเจนต์ prompt ที่บันทึกไว้และ managed harness](./lesson-2-agent-development/saved-agents/README.md). เอเจนต์ prompt เริ่มต้นจะแสดงรายการตรวจสอบการเริ่มงาน ตัวอย่าง harness จะบันทึกรายการนั้นไว้ในพื้นที่ทำงานของบทสนทนาและอ่านกลับมาในเทิร์นถัดไป ใช้ [บทเรียนที่ 4](./lesson-4-agentdeployment/README.md) แทนเมื่อคุณต้องการให้ Foundry เรียกใช้กระบวนการ Python ของคุณเอง ตรวจสอบ [ตารางความพร้อมใช้งานของ Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) ก่อนเลือกโมเดล เครื่องมือ หรือ runtime เวอร์ชันพรีวิว

## 🗃️ บทเรียน

| **บทเรียน**         | **คำอธิบาย**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [การออกแบบเอเจนต์](./lesson-1-agent-design/README.md)       | แนะนำกรณีใช้งานเอเจนต์ “Developer Onboarding” และวิธีออกแบบเอเจนต์ที่มีประสิทธิภาพ  |
| [การพัฒนาเอเจนต์](./lesson-2-agent-development/README.md)  | การใช้ Microsoft Agent Framework (MAF)เพื่อสร้างเอเจนต์เฉพาะทางชุดหนึ่งที่ช่วยนักพัฒนาใหม่เริ่มต้นใช้งาน       |
| [การประเมินเอเจนต์](./lesson-3-agent-evals/README.md)  | ใช้ Microsoft Foundry เพื่อดูว่าเอเจนต์ AI ของเราทำงานได้ดีเพียงใด และจะปรับปรุงได้อย่างไร |
| [การปรับใช้เอเจนต์](./lesson-4-agentdeployment/README.md)   | ใช้เอเจนต์ที่โฮสต์โดย Microsoft Foundry และ OpenAI ChatKit เพื่อดูวิธีปรับใช้เอเจนต์ AI ในระบบจริง       |
| [เอเจนต์ที่โฮสต์สำหรับใช้งานจริง](./lesson-5-hosted-agents-production/README.md)   | นำเอเจนต์ที่โฮสต์ไปใช้งานจริงในองค์กร: เปรียบเทียบ Hosted Agents กับ Capability Hosts พร้อมพื้นที่จัดเก็บที่คุณนำมาเอง หน่วยความจำ และการกำกับดูแล       |
| [ชุดเครื่องมือ Microsoft](./lesson-6-toolbox/README.md)   | กำหนดเครื่องมือเพียงครั้งเดียวและจัดการจากส่วนกลาง: สร้างชุดเครื่องมือ เรียกใช้จากเอเจนต์ผ่านปลายทาง MCP เดียว และกำหนดเวอร์ชันเครื่องมืออย่างปลอดภัย       |
| [หลายเอเจนต์และ A2A](./lesson-7-multi-agent-a2a/README.md)   | ประกอบเอเจนต์เป็นบริการที่เชื่อมต่อกันผ่านเครือข่าย: เปิดให้เข้าถึงเอเจนต์ผ่าน (A2A) โปรโตคอล และเรียกใช้เอเจนต์ระยะไกลในฐานะเพียร์       |
| [เอเจนต์ที่โฮสต์บน AKS ของคุณเอง (พรีวิว)](./lesson-8-hosted-agents-on-aks/README.md)   | เรียกใช้เอเจนต์ที่โฮสต์บนคลัสเตอร์ Kubernetes ที่คุณดูแล: ใช้ AKS ของคุณเอง รูปแบบการดำเนินงานร่วมกัน การตรวจสอบความพร้อมของคลัสเตอร์ก่อนใช้งาน และคำแนะนำในการปรับใช้       |
| [Agent Optimizer (พรีวิว)](./lesson-9-agent-optimizer/README.md)   | ปรับปรุงเอเจนต์ด้วยวงจรการทำงานที่ขับเคลื่อนด้วยการประเมิน: ให้คะแนนค่าพื้นฐาน ให้ Agent Optimizer เสนอตัวเลือก จากนั้นตรวจสอบและนำตัวเลือกที่ดีที่สุดไปใช้       |
| [กิจวัตร (พรีวิว)](./lesson-10-routines/README.md)   | เรียกใช้เอเจนต์ตามกำหนดเวลาหรือตอบสนองต่อเหตุการณ์ ดูประวัติการเรียกใช้ และลบกิจวัตรเพื่อหยุดการใช้โทเค็น       |
| [เอเจนต์เสียง](./lesson-11-voice-agents/README.md)   | ทำให้เอเจนต์สื่อสารด้วยเสียง: สร้างเอเจนต์เสียงที่มีการจัดการ พูดคุยกับเอเจนต์จาก Python โดยไม่ใช้ไมโครโฟน และครอบคลุมโฟลว์เหตุการณ์ เวลาแฝง และความปลอดภัย       |
| [การตรวจสอบระบบในสภาพแวดล้อมจริง](./lesson-12-production-monitoring/README.md)   | ดูแลเอเจนต์หลังเปิดใช้งาน: ส่ง trace ไปยัง Application Insights สืบค้นด้วย KQL และให้คะแนนทราฟฟิกจริงด้วยการประเมินอย่างต่อเนื่อง (พรีวิว).       |
| [CI/CD สำหรับเอเจนต์](./lesson-13-agent-cicd/README.md)   | ป้องกันไม่ให้เอเจนต์ทำงานถดถอย: เรียกใช้การประเมินและการทดสอบแบบ smoke ใน GitHub Actions แล้วเลื่อนเวอร์ชันที่ผ่านการทดสอบขึ้นสู่ระบบจริง       |
| [หน่วยความจำและทักษะ (พรีวิว)](./lesson-14-memory-and-skills/README.md)   | ให้เอเจนต์มีหน่วยความจำระยะยาวที่ใช้ข้ามบทสนทนาได้ และจัดแพ็กเกจทักษะที่นำกลับมาใช้ซ้ำและกำหนดเวอร์ชันได้ เพื่อนำไปแนบกับเอเจนต์       |


## ตรวจสอบตัวอย่าง

เวิร์กโฟลว์ [การตรวจสอบหลักสูตร](../../.github/workflows/smoke-test-hosted-agent.yml) ทำงานเมื่อมี pull request, การ push ไปยัง `main`และทุกสัปดาห์ การเรียกใช้รายสัปดาห์จะตรวจจับการเปลี่ยนแปลงนอกรีโพนี้ รวมถึงการเปลี่ยนแปลงของ dependency การเผยแพร่ azd หรือส่วนขยาย Foundry รุ่นใหม่ และเอกสารที่มีการย้ายตำแหน่ง งานเหล่านี้ต้องเข้าถึงเครือข่ายเพื่อติดตั้งแพ็กเกจ แต่ **ไม่ต้องใช้บัญชี Azure การปรับใช้โมเดล PAT หรือ `.env`**.

| ตรวจสอบ | ทำซ้ำในเครื่อง |
| --- | --- |
| พฤติกรรมของตัวอย่าง Python และความเข้ากันได้กับ SDK | ใช้ **สภาพแวดล้อมเสมือนแยกต่างหาก** ที่รูทของรีโพสิทอรี (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13 ซึ่งตรงกับรันไทม์ของ)และ `lesson-4-agentdeployment/chatkit-server` (3.12)ในแต่ละสภาพแวดล้อม ให้เรียกใช้ `python -m pip install -r requirements.txt`, `python -m pip check`จากนั้น `python -m unittest discover -v -s tests`. |
| คอนเทนเนอร์สำหรับการพัฒนา | CI จะสร้าง `.devcontainer` การกำหนดค่าทั้งหมด รวมถึงฟีเจอร์และ `postCreateCommand`จากนั้นเรียกใช้ `python -m pip check` และชุดทดสอบที่รูทเป็น `vscode` ในสภาพแวดล้อมเสมือนของหลักสูตร หากต้องการทำซ้ำ ให้สร้างคอนเทนเนอร์สำหรับการพัฒนาใหม่ใน VS Code หรือ Codespaces แล้วเรียกใช้การตรวจสอบเหล่านั้นในเทอร์มินัลของคอนเทนเนอร์ การทดสอบสัญญาของรีโพสิทอรียังกำหนดให้เวอร์ชัน Python ตรงกับเมทริกซ์ CI ของหลักสูตรด้วย |
| สัญญาของรีโพสิทอรี | เป็นส่วนหนึ่งของชุดทดสอบที่รูท (`tests/test_repository_contracts.py`)การทดสอบนี้จะล้มเหลวเมื่อคำจำกัดความ azd ชี้ไปยังจุดเริ่มต้น ไฟล์ Dockerfile หรือโฟลเดอร์โปรเจกต์ที่ไม่มีอยู่ อ่านตัวแปรที่ไม่มีการบันทึกไว้ หรือมีชุดทดสอบที่ CI ไม่ได้เรียกใช้ นอกจากนี้ยังสแกนซอร์สเพื่อค้นหาโมเดลที่เลิกใช้แล้ว ไคลเอ็นต์รุ่นเก่า และตัวระบุหรือข้อมูลลับที่ใช้งานจริง |
| ส่วนหน้า ChatKit | จาก `lesson-4-agentdeployment/chatkit-server/frontend`ให้เรียกใช้ `npm ci` และ `npm run build` ด้วย Node.js 22 |
| แพ็กเกจสำหรับการปรับใช้ | CI คอมไพล์ Bicep ของรีจิสทรีที่เป็นตัวเลือก สร้างอิมเมจ Docker ของเอเจนต์ Lesson 4 ที่โฮสต์ไว้และ Lesson 8 บน AKS จาก requirements ที่ระบุเวอร์ชันไว้ และตรวจสอบ `/readiness` ในแต่ละรายการ โดยเรียกใช้ `azd ai agent doctor --local-only` โดยใช้ปลายทางทดสอบที่ไม่สามารถกำหนดเส้นทางได้ในทุก `azure.yaml` ในหลักสูตร (ที่โฮสต์อยู่ ฮาร์เนสที่มีการจัดการ และ [ที่โฮสต์บน AKS](./lesson-8-hosted-agents-on-aks/README.md) ในปัจจุบัน)pull request จะใช้เวอร์ชัน azd และส่วนขยายที่กำหนดไว้แน่นอน (`.github/azd-extensions.txt`)ส่วนการเรียกใช้รายสัปดาห์จะติดตั้งเวอร์ชันล่าสุดด้วย `azd ext install microsoft.foundry`โดยจะไม่มีการปรับใช้เอเจนต์ |
| ไวยากรณ์ของเวิร์กโฟลว์ | CI เรียกใช้ actionlint กับเวิร์กโฟลว์ของหลักสูตร และเทมเพลตการปรับใช้และการประเมินของ Lesson 13 หากต้องการเรียกใช้ในเครื่อง ให้เรียกใช้ `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| คำสั่ง azd ที่มีการบันทึกไว้ | `python .github/scripts/check_azd_docs.py` ตรวจสอบตัวอย่าง Markdown และ `run:` บล็อก GitHub Actions โดยจะล้มเหลวเมื่อ `azd` ไม่มีคำสั่ง คำสั่งย่อย หรือแฟล็กใน CLI ที่ติดตั้งไว้ ให้เรียกใช้หลังติดตั้งส่วนขยายที่ระบุไว้ใน `.github/azd-extensions.txt`โดยไม่ต้องลงชื่อเข้าใช้ |
| วงจรการใช้งานของโมเดล | ในการเรียกใช้รายสัปดาห์ `python .github/scripts/check_model_lifecycle.py` จะเปรียบเทียบโมเดลทุกตัวที่ระบุในซอร์สกับ [กำหนดการเลิกใช้งานของ Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)ระบบจะแจ้งเตือนก่อนเลิกใช้งาน 180 วัน และทำให้การตรวจสอบล้มเหลวก่อน 60 วัน |
| เอกสารและไวยากรณ์ | CI คอมไพล์ไฟล์ Python ที่ติดตามอยู่ และตรวจสอบพาธในเครื่อง จุดยึด และลิงก์สาธารณะใน Markdown ต้นฉบับ โดยจะไม่มีการแก้ไขคำแปลที่สร้างขึ้น |

**สิ่งที่ต้องใช้ Azure:** การตรวจสอบในเครื่องไม่สามารถยืนยันได้ว่าโมเดลพร้อมใช้งานในภูมิภาคของคุณหรือไม่ ตัวตนมีสิทธิ์อ่านข้อมูลของคุณหรือไม่ หรือเอเจนต์ให้คำตอบที่มีประโยชน์หรือไม่ หากต้องการทดสอบแบบ smoke กับ **ที่มีอยู่แล้ว** ให้เรียกใช้ **การตรวจสอบหลักสูตร Foundry → เรียกใช้เวิร์กโฟลว์** บน `main`เลือก `hosted`, `prompt`หรือ `harness` แล้วระบุชื่อเอเจนต์ที่เกี่ยวข้อง การตรวจสอบ/ฮาร์เนสจะตรวจสอบรันไทม์ที่บันทึกไว้ ส่งพรอมป์ต์ผ่านปลายทาง Responses ที่กำหนดขอบเขตตามเอเจนต์ กำหนดให้มีข้อความที่ไม่ว่างและเสร็จสมบูรณ์ แล้วลบบทสนทนาของเอเจนต์ ส่วนการตรวจสอบเอเจนต์ที่โฮสต์จะใช้ [กรณีทดสอบแบบ smoke ของ Lesson 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)ไม่มีงานใดปรับใช้เอเจนต์

กำหนดค่าตัวแปรของรีโพสิทอรี `FOUNDRY_PROJECT_ENDPOINT`และข้อมูลลับ `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` และ `AZURE_SUBSCRIPTION_ID` สำหรับ [ตัวตน GitHub ที่เชื่อมโยงแบบ OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) ซึ่งมี **สิทธิ์ Foundry User** ในการเข้าถึงโปรเจกต์ทดสอบ การเรียกใช้โมเดลและเครื่องมืออาจมีค่าใช้จ่าย ใช้ [Lesson 3](./lesson-3-agent-evals/README.md) สำหรับการประเมินคุณภาพ การทดสอบแบบ smoke ที่สำเร็จไม่ได้หมายความว่าได้คะแนนคุณภาพ

## 🎒 หลักสูตรอื่น ๆ

ทีมของเราจัดทำหลักสูตรอื่น ๆ! ลองดู:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j สำหรับผู้เริ่มต้น](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js สำหรับผู้เริ่มต้น](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain สำหรับผู้เริ่มต้น](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / เอเจนต์
[![AZD สำหรับผู้เริ่มต้น](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI สำหรับผู้เริ่มต้น](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP สำหรับผู้เริ่มต้น](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![เอเจนต์ AI สำหรับผู้เริ่มต้น](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### ซีรีส์ Generative AI
[![Generative AI สำหรับผู้เริ่มต้น](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generative AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generative AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generative AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### การเรียนรู้พื้นฐาน
[![ML สำหรับผู้เริ่มต้น](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![วิทยาการข้อมูลสำหรับผู้เริ่มต้น](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI สำหรับผู้เริ่มต้น](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![ความปลอดภัยทางไซเบอร์สำหรับผู้เริ่มต้น](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![การพัฒนาเว็บสำหรับผู้เริ่มต้น](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT สำหรับผู้เริ่มต้น](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![การพัฒนา XR สำหรับผู้เริ่มต้น](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### ซีรีส์ Copilot
[![Copilot สำหรับการเขียนโปรแกรมร่วมกับ AI](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot สำหรับ C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![การผจญภัยกับ Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## การมีส่วนร่วม

โปรเจกต์นี้ยินดีรับการมีส่วนร่วมและข้อเสนอแนะ โดยการมีส่วนร่วมส่วนใหญ่กำหนดให้คุณต้องยอมรับ
ข้อตกลงอนุญาตให้ใช้สิทธิ์สำหรับผู้มีส่วนร่วม (CLA) ซึ่งระบุว่าคุณมีสิทธิ์และได้มอบให้เรา
สิทธิ์ในการใช้ผลงานที่คุณมีส่วนร่วมแล้วจริง ๆ ดูรายละเอียดได้ที่ <https://cla.opensource.microsoft.com>.

เมื่อคุณส่ง pull request บอต CLA จะตรวจสอบโดยอัตโนมัติว่าคุณจำเป็นต้องส่ง
CLA หรือไม่ และจะปรับแต่ง PR ให้เหมาะสม (เช่น การตรวจสอบสถานะหรือความคิดเห็น)เพียงทำตามคำแนะนำ
ที่บอตให้ไว้ คุณจะต้องทำขั้นตอนนี้เพียงครั้งเดียวสำหรับทุกรีโพที่ใช้ CLA ของเรา

โปรเจกต์นี้ได้นำ [หลักจรรยาบรรณสำหรับโอเพนซอร์สของ Microsoft](https://opensource.microsoft.com/codeofconduct/).
หากต้องการข้อมูลเพิ่มเติม โปรดดู [คำถามที่พบบ่อยเกี่ยวกับหลักจรรยาบรรณ](https://opensource.microsoft.com/codeofconduct/faq/) หรือ
ติดต่อ [opencode@microsoft.com](mailto:opencode@microsoft.com) หากมีคำถามหรือข้อคิดเห็นเพิ่มเติม

## เครื่องหมายการค้า

โปรเจกต์นี้อาจมีเครื่องหมายการค้าหรือโลโก้ของโปรเจกต์ ผลิตภัณฑ์ หรือบริการ การใช้เครื่องหมายการค้า Microsoft
หรือโลโก้ที่ได้รับอนุญาตจะต้องเป็นไปตามและปฏิบัติตาม
[หลักเกณฑ์เกี่ยวกับเครื่องหมายการค้าและแบรนด์ของ Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
การใช้เครื่องหมายการค้าหรือโลโก้ของ Microsoft ในเวอร์ชันที่ดัดแปลงของโปรเจกต์นี้ต้องไม่ทำให้เกิดความสับสนหรือทำให้เข้าใจว่า Microsoft เป็นผู้สนับสนุน
การใช้เครื่องหมายการค้าหรือโลโก้ของบุคคลที่สามต้องเป็นไปตามนโยบายของบุคคลที่สามนั้น

## ขอความช่วยเหลือ

หากติดขัดหรือมีคำถามเกี่ยวกับการสร้างแอป AI เข้าร่วมได้ที่:

[Discord ของ Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

หากมีข้อเสนอแนะเกี่ยวกับผลิตภัณฑ์หรือพบข้อผิดพลาดระหว่างการสร้าง โปรดไปที่:

[![ฟอรัมสำหรับนักพัฒนา Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->