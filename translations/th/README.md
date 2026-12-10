# สร้าง AI Agent ตั้งแต่เริ่มต้นจนพร้อมใช้งานจริง

![สร้าง AI Agent ตั้งแต่เริ่มต้นจนพร้อมใช้งานจริง](../../translated_images/th/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 รองรับหลายภาษา

#### ดูแลคำแปลโดย [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[ภาษาอาหรับ](../ar/README.md) | [ภาษาเบงกาลี](../bn/README.md) | [ภาษาบัลแกเรีย](../bg/README.md) | [ภาษาพม่า (เมียนมา)](../my/README.md) | [ภาษาจีน (ตัวย่อ)](../zh-CN/README.md) | [ภาษาจีน (ตัวเต็ม ฮ่องกง)](../zh-HK/README.md) | [ภาษาจีน (ตัวเต็ม มาเก๊า)](../zh-MO/README.md) | [ภาษาจีน (ตัวเต็ม ไต้หวัน)](../zh-TW/README.md) | [ภาษาโครเอเชีย](../hr/README.md) | [ภาษาเช็ก](../cs/README.md) | [ภาษาเดนมาร์ก](../da/README.md) | [ภาษาดัตช์](../nl/README.md) | [ภาษาเอสโตเนีย](../et/README.md) | [ภาษาฟินแลนด์](../fi/README.md) | [ภาษาฝรั่งเศส](../fr/README.md) | [ภาษาเยอรมัน](../de/README.md) | [ภาษากรีก](../el/README.md) | [ภาษาฮีบรู](../he/README.md) | [ภาษาฮินดี](../hi/README.md) | [ภาษาฮังการี](../hu/README.md) | [ภาษาอินโดนีเซีย](../id/README.md) | [ภาษาอิตาลี](../it/README.md) | [ภาษาญี่ปุ่น](../ja/README.md) | [ภาษากันนาดา](../kn/README.md) | [ภาษาเขมร](../km/README.md) | [ภาษาเกาหลี](../ko/README.md) | [ภาษาลิทัวเนีย](../lt/README.md) | [ภาษามาเลย์](../ms/README.md) | [ภาษามาลายาลัม](../ml/README.md) | [ภาษามราฐี](../mr/README.md) | [ภาษาเนปาล](../ne/README.md) | [ภาษาไนจีเรียนพิดจิน](../pcm/README.md) | [ภาษานอร์เวย์](../no/README.md) | [ภาษาเปอร์เซีย (ฟาร์ซี)](../fa/README.md) | [ภาษาโปแลนด์](../pl/README.md) | [ภาษาโปรตุเกส (บราซิล)](../pt-BR/README.md) | [ภาษาโปรตุเกส (โปรตุเกส)](../pt-PT/README.md) | [ภาษาปัญจาบ (อักษรกูร์มุขี)](../pa/README.md) | [ภาษาโรมาเนีย](../ro/README.md) | [ภาษารัสเซีย](../ru/README.md) | [ภาษาเซอร์เบีย (อักษรซีริลลิก)](../sr/README.md) | [ภาษาสโลวัก](../sk/README.md) | [ภาษาสโลวีเนีย](../sl/README.md) | [ภาษาสเปน](../es/README.md) | [ภาษาสวาฮีลี](../sw/README.md) | [ภาษาสวีเดน](../sv/README.md) | [ภาษาตากาล็อก (ภาษาฟิลิปปินส์)](../tl/README.md) | [ภาษาทมิฬ](../ta/README.md) | [ภาษาเตลูกู](../te/README.md) | [ภาษาไทย](./README.md) | [ภาษาตุรกี](../tr/README.md) | [ภาษายูเครน](../uk/README.md) | [ภาษาอูรดู](../ur/README.md) | [ภาษาเวียดนาม](../vi/README.md)

> **ต้องการโคลนในเครื่อง?**
>
> ที่เก็บข้อมูลนี้มีคำแปลมากกว่า 50 ภาษา ซึ่งทำให้ขนาดดาวน์โหลดใหญ่ขึ้นมาก หากต้องการโคลนโดยไม่รวมคำแปล ให้ใช้ sparse checkout:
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
> วิธีนี้จะดาวน์โหลดทุกอย่างที่จำเป็นสำหรับเรียนหลักสูตรนี้ โดยใช้เวลาดาวน์โหลดน้อยลงมาก
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## หลักสูตรสอนพื้นฐานวงจรการพัฒนา AI Agent

[![สัญญาอนุญาต GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![ผู้ร่วมพัฒนา GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![ปัญหา GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![คำขอดึง GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![ยินดีรับ PR](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Discord ของ Microsoft Foundry](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 เริ่มต้นใช้งาน

หลักสูตรนี้ประกอบด้วยบทเรียนเกี่ยวกับพื้นฐานการสร้างและปรับใช้ AI Agent

แต่ละบทเรียนต่อยอดจากบทเรียนก่อนหน้า เราจึงแนะนำให้เริ่มจากต้นและเรียนต่อเนื่องไปจนจบ

หากต้องการศึกษาเรื่อง AI Agent เพิ่มเติม ลองดู [หลักสูตร AI Agents สำหรับผู้เริ่มต้น](https://aka.ms/ai-agents-beginners).

### พบปะผู้เรียนคนอื่น ๆ และรับคำตอบสำหรับคำถามของคุณ

หากติดขัดหรือมีคำถามเกี่ยวกับการสร้าง AI Agent เข้าร่วมช่อง Discord เฉพาะของเราได้ที่ [Discord ของ Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### สิ่งที่ต้องมี

แต่ละบทเรียนมีตัวอย่างโค้ดของตัวเองซึ่งคุณสามารถเรียกใช้ในเครื่องได้ คุณสามารถ [แยกที่เก็บข้อมูลนี้](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) เพื่อสร้างสำเนาของคุณเอง

หลักสูตรนี้ใช้สิ่งต่อไปนี้:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — โปรเจกต์ที่มีการปรับใช้ **GPT-5 series** โมเดล (เช่น `gpt-5.1`). อย่า **ใช้** โมเดล GPT-4o ที่เลิกให้บริการแล้ว / และ GPT-4.1
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — ลงชื่อเข้าใช้ด้วย `az login` ก่อนเรียกใช้ตัวอย่างใด ๆ
- **Python 3.12 ขึ้นไป**

โปรดตรวจสอบว่าคุณเข้าถึงบริการเหล่านี้ได้ก่อนเริ่มต้น

> **💰 ค่าใช้จ่ายและการล้างทรัพยากร.** บทเรียนภาคปฏิบัติจะสร้างทรัพยากร Azure จริง ได้แก่ Microsoft Foundry
> โปรเจกต์ การปรับใช้โมเดล ที่เก็บเวกเตอร์ และ (ในบทเรียนที่ 4–6) เอเจนต์และกล่องเครื่องมือที่โฮสต์ไว้
> ทรัพยากรเหล่านี้อาจมีค่าใช้จ่ายตราบใดที่ยังคงอยู่ เมื่อเรียนจบบทเรียนหรือหลักสูตรแล้ว ให้ลบ
> ทรัพยากรที่ไม่ต้องการอีกต่อไป วิธีที่ง่ายที่สุดคือรวมทุกอย่างไว้ในกลุ่มทรัพยากรเฉพาะ
> แล้วลบทั้งกลุ่มเมื่อใช้งานเสร็จ:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> คุณยังสามารถลบเอเจนต์ ที่เก็บเวกเตอร์ และกล่องเครื่องมือแต่ละรายการได้จากพอร์ทัล Foundry

> **หมายเหตุเกี่ยวกับโมเดล.** หลักสูตรนี้ให้บริการโมเดลทั้งหมดผ่าน **Microsoft Foundry**. โดย **ไม่**
> ใช้ *GitHub Models*, ซึ่งจะยุติการให้บริการในวันที่ **30 กรกฎาคม 2026** — Microsoft Foundry เป็นแนวทางการย้ายระบบอย่างเป็นทางการ
> หากมีโค้ดเก่าที่เรียกใช้ GitHub Models ให้เปลี่ยนไปใช้การปรับใช้โมเดลของ Foundry
> แทน

เร็ว ๆ นี้จะมีตัวเลือกเพิ่มเติมสำหรับการโฮสต์โมเดลและบริการ 

## 🗃️ บทเรียน

| **บทเรียน**         | **คำอธิบาย**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [การออกแบบ Agent](./lesson-1-agent-design/README.md)       | แนะนำกรณีการใช้งาน Agent สำหรับ "การเริ่มงานของนักพัฒนา" และวิธีออกแบบ Agent ที่มีประสิทธิภาพ  |
| [การพัฒนา Agent](./lesson-2-agent-development/README.md)  | ใช้ Microsoft Agent Framework (MAF)เพื่อสร้าง Agent เฉพาะทางหลายตัวที่จะช่วยนักพัฒนาหน้าใหม่เริ่มต้นทำงาน       |
| [การประเมิน Agent](./lesson-3-agent-evals/README.md)  | ใช้ Microsoft Foundry เพื่อดูว่า AI Agent ของเราทำงานได้ดีเพียงใด และจะปรับปรุงได้อย่างไร |
| [การปรับใช้ Agent](./lesson-4-agentdeployment/README.md)   | ใช้เอเจนต์ที่โฮสต์บน Microsoft Foundry และ OpenAI ChatKit เพื่อเรียนรู้การนำ AI Agent ไปใช้งานจริง       |
| [เอเจนต์ที่โฮสต์สำหรับใช้งานจริง](./lesson-5-hosted-agents-production/README.md)   | นำเอเจนต์ที่โฮสต์ไปใช้งานจริงในระดับองค์กร: เปรียบเทียบ Hosted Agents กับ Capability Hosts ใช้ที่เก็บข้อมูลของคุณเอง รวมถึงหน่วยความจำและการกำกับดูแล       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | กำหนดเครื่องมือเพียงครั้งเดียวและกำกับดูแลจากส่วนกลาง: สร้างกล่องเครื่องมือ เรียกใช้จาก Agent ผ่าน MCP endpoint เดียว และจัดการเวอร์ชันเครื่องมืออย่างปลอดภัย       |
| [หลาย Agent และ A2A](./lesson-7-multi-agent-a2a/README.md)   | ประกอบ Agent เป็นบริการที่เชื่อมต่อกัน: เปิดให้เรียกใช้ Agent ผ่านโปรโตคอล Agent-to-Agent แบบเปิด (A2A) และเรียกใช้ Agent ระยะไกลในฐานะ Agent ระดับเดียวกัน       |


## 🎒 หลักสูตรอื่น ๆ

ทีมของเราจัดทำหลักสูตรอื่น ๆ ด้วย! ลองดู:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j สำหรับผู้เริ่มต้น](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js สำหรับผู้เริ่มต้น](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain สำหรับผู้เริ่มต้น](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agents
[![AZD สำหรับผู้เริ่มต้น](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI สำหรับผู้เริ่มต้น](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP สำหรับผู้เริ่มต้น](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI Agents สำหรับผู้เริ่มต้น](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### ชุดหลักสูตร Generative AI
[![Generative AI สำหรับผู้เริ่มต้น](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generative AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generative AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generative AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### การเรียนรู้พื้นฐาน
[![ML สำหรับผู้เริ่มต้น](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![วิทยาศาสตร์ข้อมูลสำหรับผู้เริ่มต้น](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI สำหรับผู้เริ่มต้น](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![ความปลอดภัยทางไซเบอร์สำหรับผู้เริ่มต้น](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![การพัฒนาเว็บสำหรับผู้เริ่มต้น](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT สำหรับผู้เริ่มต้น](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![การพัฒนา XR สำหรับผู้เริ่มต้น](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### ชุดหลักสูตร Copilot
[![Copilot สำหรับการเขียนโปรแกรมแบบคู่กับ AI](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot สำหรับ C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![การผจญภัยกับ Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## การมีส่วนร่วม

โครงการนี้ยินดีรับการมีส่วนร่วมและข้อเสนอแนะ การมีส่วนร่วมส่วนใหญ่กำหนดให้คุณต้องยอมรับ
ข้อตกลงสิทธิ์การใช้งานสำหรับผู้ร่วมพัฒนา (CLA) โดยรับรองว่าคุณมีสิทธิ์และได้มอบสิทธิ์ให้เรา
ในการใช้ผลงานที่คุณมีส่วนร่วม สำหรับรายละเอียด โปรดไปที่ <https://cla.opensource.microsoft.com>.

เมื่อส่งคำขอดึง CLA bot จะตรวจสอบโดยอัตโนมัติว่าคุณต้องส่ง
CLA หรือไม่ และจะกำกับ PR ให้เหมาะสม (เช่น การตรวจสอบสถานะหรือความคิดเห็น)เพียงทำตามคำแนะนำ
ที่บอตแจ้ง คุณต้องดำเนินการนี้เพียงครั้งเดียวสำหรับทุกที่เก็บข้อมูลที่ใช้ CLA ของเรา

โครงการนี้ได้นำ [หลักจรรยาบรรณสำหรับโอเพนซอร์สของ Microsoft](https://opensource.microsoft.com/codeofconduct/).
หากต้องการข้อมูลเพิ่มเติม โปรดดู [คำถามที่พบบ่อยเกี่ยวกับหลักจรรยาบรรณ](https://opensource.microsoft.com/codeofconduct/faq/) หรือ
ติดต่อ [opencode@microsoft.com](mailto:opencode@microsoft.com) หากมีคำถามหรือความคิดเห็นเพิ่มเติม

## เครื่องหมายการค้า

โครงการนี้อาจมีเครื่องหมายการค้าหรือโลโก้ของโครงการ ผลิตภัณฑ์ หรือบริการต่าง ๆ การใช้งานเครื่องหมายการค้าหรือโลโก้ของ Microsoft ที่ได้รับอนุญาต
อยู่ภายใต้ข้อกำหนดและต้องเป็นไปตาม
[แนวทางการใช้เครื่องหมายการค้าและแบรนด์ของ Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
การใช้เครื่องหมายการค้าหรือโลโก้ของ Microsoft ในเวอร์ชันที่แก้ไขของโปรเจกต์นี้ต้องไม่ทำให้เกิดความสับสนหรือสื่อเป็นนัยว่า Microsoft ให้การสนับสนุน
การใช้เครื่องหมายการค้าหรือโลโก้ของบุคคลที่สามอยู่ภายใต้นโยบายของบุคคลที่สามเหล่านั้น

## ขอความช่วยเหลือ

หากคุณติดขัดหรือมีคำถามเกี่ยวกับการสร้างแอป AI เข้าร่วมได้ที่:

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

หากคุณมีข้อเสนอแนะเกี่ยวกับผลิตภัณฑ์หรือพบข้อผิดพลาดระหว่างการสร้าง โปรดไปที่:

[![ฟอรัมสำหรับนักพัฒนา Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->