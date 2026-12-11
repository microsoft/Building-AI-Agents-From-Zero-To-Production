# บทเรียนที่ 13: ส่งมอบเอเจนต์ด้วย CI/CD

ในบทเรียนที่ 4 และ 5 คุณได้ติดตั้งใช้งานเอเจนต์ Developer Onboarding ด้วยตนเองโดยใช้ `azd deploy`. วิธีนี้ใช้ได้กับการเผยแพร่ครั้งแรก แต่ใช้ไม่ได้กับครั้งที่สิบ เพราะไม่มีใครจำได้ว่าเวอร์ชันใดกำลังใช้งานอยู่ ไม่มีใครเรียกใช้การตรวจสอบซ้ำ และการเปลี่ยนแปลงพรอมป์ต์ที่มีปัญหาก็เข้าถึงผู้ใช้ก่อนที่ใครจะได้อ่าน

ในบทเรียนนี้ คุณจะสร้างไปป์ไลน์สำหรับเอเจนต์เดียวกัน โดยจะประเมินคำขอดึงทุกครั้ง ทุกครั้งที่ผสานโค้ด จะมีการสร้าง ทดสอบ ติดตั้งใช้งานไปยังสภาพแวดล้อม staging ทดสอบแบบ smoke test และเผยแพร่ไปยัง production หลังจากมีผู้อนุมัติเท่านั้น คุณจะได้เวิร์กโฟลว์ GitHub Actions ที่พร้อมคัดลอกไปใช้สองชุด ไฟล์ smoke test ที่เรียกใช้ซ้ำบนแล็ปท็อปได้ การประเมินขนาดเล็ก และคู่มือขั้นตอนการย้อนกลับ

> **สถานะ:** ตรวจสอบเมื่อวันที่ 10 ธันวาคม 2026 คำสั่ง `azd ai eval` ส่วนขยาย (เวอร์ชัน `azure.ai.evaluations` 1.0.0-beta.2) และ `microsoft/ai-agent-evals` GitHub Action อยู่ในสถานะ **เบต้า**, และบางส่วนของคำแนะนำ Learn ด้าน CI/CD สำหรับเอเจนต์ที่โฮสต์ถูกระบุว่าเป็น **(เวอร์ชันตัวอย่าง)**. คำสั่งและผลลัพธ์อาจเปลี่ยนแปลงได้ รายการหน้า Learn อยู่ใน [แหล่งที่มา](#sources).

> **สิ่งที่ตรวจสอบแล้ว:** การทดสอบแบบออฟไลน์ใน `tests/test_agent_cicd.py` และ `actionlint` ตรวจสอบเทมเพลตเวิร์กโฟลว์ทั้งสองชุด คำสั่งที่เวิร์กโฟลว์เรียกใช้ได้รับการทดลองเรียกใช้ด้วยตนเองกับโปรเจ็กต์ Microsoft Foundry ชั่วคราว โดยใช้ azd 1.40.2 และ `azure.ai.agents` 1.3.1. **ไม่ได้เรียกใช้เวิร์กโฟลว์ที่โฮสต์บน GitHub และไม่ได้เรียกใช้ `azd pipeline config` ไม่ได้เรียกใช้.** รายการทั้งหมดอยู่ใน [สิ่งที่ตรวจสอบแล้ว](#what-is-validated).

## วัตถุประสงค์การเรียนรู้

เมื่อจบบทเรียนนี้ คุณจะทำสิ่งต่อไปนี้ได้:

- อธิบายได้ว่าการส่งมอบเอเจนต์แตกต่างจากการส่งมอบแอปทั่วไปอย่างไร
- ตั้งค่าการลงชื่อเข้าใช้แบบไม่ใช้รหัสผ่านจาก GitHub ไปยัง Azure (OIDC)และทราบอย่างชัดเจนว่า `azd pipeline config` สร้างอะไร
- กำหนดให้คำขอดึงผ่านเกณฑ์อัตราการผ่านการประเมินด้วย `azd ai eval`.
- ติดตั้งใช้งานไปยัง staging ทดสอบแบบ smoke test และเผยแพร่ไปยัง production หลังได้รับอนุมัติ โดยไม่ส่งทราฟฟิกไปยังเวอร์ชันที่ยังไม่ผ่านการทดสอบ
- ย้อนกลับโดยกำหนดให้ endpoint ชี้ไปยังเวอร์ชันที่ทราบว่าทำงานได้ดี
- ควบคุมค่าใช้จ่ายของไปป์ไลน์ ให้ปลอดภัยต่อคำขอดึงจาก fork และเสริมความแข็งแกร่งเพื่อป้องกันการโจมตีห่วงโซ่อุปทาน

## ข้อกำหนดเบื้องต้น

| คุณต้องมี | เหตุผล |
| --- | --- |
| เอเจนต์ที่โฮสต์จากบทเรียนที่ 4 ซึ่งติดตั้งใช้งานแล้วอย่างน้อยหนึ่งครั้ง | ไปป์ไลน์จะติดตั้งใช้งาน `lesson-4-agentdeployment/hosted-agent`. |
| [บทเรียนที่ 3](../lesson-3-agent-evals/README.md) (การประเมิน) | เกณฑ์จะนำแนวคิดของตัวประเมินที่ให้คะแนนโดยผู้ตัดสินกลับมาใช้ |
| ที่เก็บ GitHub ที่คุณดูแลจัดการได้ พร้อมสภาพแวดล้อม | สภาพแวดล้อมใช้เก็บการอนุมัติและตัวแปรเฉพาะแต่ละขั้น บนแผน GitHub Free สภาพแวดล้อมพร้อมใช้งานเฉพาะที่เก็บสาธารณะเท่านั้น |
| Azure Developer CLI (`azd`) 1.40.2 ขึ้นไป | เทมเพลตระบุเวอร์ชัน 1.40.2 ไว้ตายตัว |
| ส่วนขยาย `azure.ai.agents` ส่วนขยาย (1.3.1) | ติดตั้งด้วยคำสั่ง `azd extension install azure.ai.agents --version 1.3.1`. |
| ส่วนขยาย `azure.ai.evaluations` ส่วนขยาย (**เบต้า**, 1.0.0-beta.2) | ติดตั้งด้วยคำสั่ง `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. แพ็กเกจส่วนขยาย `microsoft.foundry` ไม่มีส่วนนี้มาให้ จึงต้องติดตั้งแยกต่างหาก |
| Python 3.13 | การทดสอบของเอเจนต์จากบทเรียนที่ 4 ใช้ 3.13 ใน CI |
| GitHub CLI (`gh`) | ใช้ตั้งค่าตัวแปรและตรวจสอบการตรึงเวอร์ชันของแอ็กชัน |
| `jq` และ `yq` (ไม่บังคับ) | เรียกใช้ขั้นตอนของเวิร์กโฟลว์ซ้ำบนเครื่องของคุณ เทมเพลตใช้สำเนาที่มีอยู่แล้วบนรันเนอร์ที่โฮสต์บน GitHub |
| สิทธิ์สร้างการลงทะเบียนแอป Microsoft Entra และกำหนดบทบาทในโปรเจ็กต์ Foundry | OIDC ต้องใช้ข้อมูลระบุตัวตนสำหรับไปป์ไลน์ หากคุณไม่มีสิทธิ์ ให้ขอความช่วยเหลือจากผู้ดูแลระบบ |

เทมเพลตอ่านชื่อการติดตั้งใช้งานโมเดลจากตัวแปร `MODEL_DEPLOYMENT` และหลักสูตรใช้ `gpt-5.1` สำหรับแชตและสำหรับโมเดลผู้ตัดสินการประเมิน โมเดลจะเลิกใช้งานตามกำหนดการที่ประกาศไว้ ดังนั้นให้ตรวจสอบ [กำหนดการเลิกใช้งานโมเดล](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) ก่อนเลือกการติดตั้งใช้งานสำหรับไปป์ไลน์ที่จะทำงานต่อเนื่องหลายเดือน

## การส่งมอบเอเจนต์แตกต่างจากการส่งมอบแอปอย่างไร

ไปป์ไลน์ของเอเจนต์มีขั้นตอนเหมือนกับไปป์ไลน์อื่น ๆ ได้แก่ สร้าง ทดสอบ ติดตั้งใช้งาน และเผยแพร่ สิ่งที่เปลี่ยนไปคือสิ่งที่แต่ละขั้นตอนรับประกันได้

| ประเด็น | ไปป์ไลน์แอปทั่วไป | ไปป์ไลน์เอเจนต์ |
| --- | --- | --- |
| ความหมายของการผ่านการทดสอบ | อินพุตเดียวกัน ให้เอาต์พุตเดียวกัน คุณตรวจสอบความเท่ากัน | พรอมป์ต์เดิมอาจได้ถ้อยคำต่างกันทุกครั้ง **กรณีทดสอบ smoke** ตรวจสอบสตริงย่อยแบบผ่อนปรนโดยไม่สนตัวพิมพ์เล็กใหญ่ เพื่อยืนยันว่าเอเจนต์ยังทำงานและอยู่ในขอบเขต ส่วน **การประเมิน** ใช้ให้คะแนนคุณภาพ: โมเดลผู้ตัดสินให้คะแนนคำตอบบนชุดข้อมูล และเกณฑ์วัดจากอัตราการผ่าน ไม่ใช่การที่ "ทุกอย่างเป็นสีเขียว" |
| สิ่งที่เปลี่ยนแปลงได้โดยไม่มีการคอมมิต | แทบไม่มีอะไร เพราะล็อกการพึ่งพาไว้แล้ว | การติดตั้งใช้งานโมเดล (อาจเลิกใช้งานเวอร์ชัน โควตาเปลี่ยนแปลง)ปลายทางของเครื่องมือ และเนื้อหาใน vector store คอมมิตเดิมอาจทำงานต่างไปในสัปดาห์หน้า ดังนั้นให้เรียกใช้การตรวจสอบตามกำหนดเวลาด้วย ([บทเรียนที่ 12](../lesson-12-production-monitoring/README.md)). |
| การติดตั้งใช้งานเทียบกับการเผยแพร่ | การติดตั้งใช้งานคือการเผยแพร่ | `azd deploy` สร้างเอเจนต์เวอร์ชันใหม่ที่เปลี่ยนแปลงไม่ได้ **เวอร์ชัน**. endpoint ของเอเจนต์จะให้บริการเวอร์ชันล่าสุด เว้นแต่คุณจะตรึงเวอร์ชันไว้ การเผยแพร่คือการเปลี่ยนการกำหนดเส้นทาง ดังนั้นให้ตรึงเวอร์ชัน production ก่อน |
| การย้อนกลับ | ติดตั้งบิลด์เก่าอีกครั้ง | กำหนดให้ endpoint ชี้ไปยังเวอร์ชันเก่า เวอร์ชันจะยังคงอยู่จนกว่าคุณจะลบ และจะไม่มีการนำหมายเลขเวอร์ชันกลับมาใช้ซ้ำ |
| ข้อมูลระบุตัวตน | ข้อมูลระบุตัวตนสำหรับการติดตั้งใช้งานเพียงชุดเดียว | ข้อมูลระบุตัวตนของไปป์ไลน์ใช้ติดตั้งใช้งาน ส่วนข้อมูลระบุตัวตนของเอเจนต์แต่ละตัวใช้เรียกโมเดลและเครื่องมือขณะทำงาน กำหนดเฉพาะบทบาทที่จำเป็นให้แต่ละตัว |
| สภาพแวดล้อม | มักเป็นแอปเดียวที่มีหลายสล็อต | Learn แนะนำให้ใช้โปรเจ็กต์ Foundry แยกกันในแต่ละสภาพแวดล้อม |
| ค่าใช้จ่ายของการทดสอบหนึ่งครั้ง | นาทีการใช้ CPU | รวมถึงโทเค็นของโมเดลด้วย การประเมินห้าแถวใช้โทเค็นของผู้ตัดสินประมาณ 10,000 ถึง 12,000 โทเค็น และใช้เวลาประมาณหนึ่งนาทีในการทดลองเรียกใช้ซ้ำสำหรับบทเรียนนี้ |

## เนื้อหาในบทเรียนนี้

| เส้นทาง | รายละเอียด |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | พุชไปยัง `main`: สร้างและทดสอบ ติดตั้งใช้งานไปยัง staging ทดสอบแบบ smoke test แล้วจึงเผยแพร่ไปยัง production หลังได้รับอนุมัติ |
| `workflows/evaluate-agent.yml` | เกณฑ์คำขอดึง: ตรวจสอบแบบออฟไลน์สำหรับทุกคน และประเมินแบบเรียลไทม์สำหรับคำขอดึงจากที่เก็บเดียวกัน |
| `smoke-cases.json` | กรณีทดสอบ smoke ห้ากรณีที่เรียกใช้ซ้ำได้ ในรูปแบบเดียวกับที่เวิร์กโฟลว์ smoke ของหลักสูตรใช้ |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | นิยามการประเมินและชุดข้อมูลห้าแถว |
| `evals/evidence.jq` | สร้างอาร์ติแฟกต์หลักฐานจากรายการที่อนุญาต เพื่อไม่ให้คำตอบของเอเจนต์ออกนอกการรัน |
| `rollback.md` | คู่มือขั้นตอนการย้อนกลับ |

เวิร์กโฟลว์อยู่ในโฟลเดอร์นี้ ไม่ได้อยู่ใน `.github/workflows/`จึงจะไม่ทำงานในที่เก็บของหลักสูตร คัดลอกไปยังที่เก็บของคุณเองเพื่อใช้งาน ([ขั้นตอนที่ 5](#step-5-copy-and-adapt-the-templates)).

## ภาพรวมของไปป์ไลน์

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| เกณฑ์ | จุดที่ทำงาน | ไปป์ไลน์จะหยุดเมื่อ |
| --- | --- | --- |
| การทดสอบหน่วย | `build-test`, `offline-checks` | การทดสอบของเอเจนต์รายการใดรายการหนึ่งล้มเหลว หรือเอเจนต์ไม่มีการทดสอบ |
| `azd ai agent doctor --local-only` | `build-test` | นิยามโปรเจ็กต์หรือไฟล์แพ็กเกจมีปัญหา โดยไม่มีการลงชื่อเข้าใช้ Azure |
| กรณีทดสอบ smoke | `deploy-staging`, `promote-production` | เวอร์ชันที่ติดตั้งใช้งานแล้วไม่ตอบสนอง หรือทำงานนอกขอบเขต |
| อัตราการผ่านการประเมิน | `live-eval` | มีแถวน้อยกว่า 80 เปอร์เซ็นต์ที่ผ่าน |
| การอนุมัติสภาพแวดล้อม | `evaluation`, `production` | ผู้ตรวจสอบที่จำเป็นยังไม่ได้อนุมัติ |
| การตรวจสอบเวอร์ชันที่ให้บริการ | `promote-production` | endpoint ไม่ได้ให้บริการเวอร์ชันที่คุณเพิ่งเผยแพร่ |

## ขั้นตอนที่ 1: เรียกใช้การตรวจสอบบนเครื่องของคุณ

เรียกใช้สิ่งเดียวกับที่ `build-test` งานทำ เพื่อให้ไปป์ไลน์ที่ล้มเหลวไม่ทำให้คุณประหลาดใจ

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

จากนั้นเรียกใช้การตรวจสอบโปรเจ็กต์แบบออฟไลน์ โดยไม่ต้องลงชื่อเข้าใช้: ใช้ค่าตัวยึดแทนโปรเจ็กต์ Foundry

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

คำสั่งจะออกด้วยรหัส 0 เมื่อมีการตรวจสอบผ่านอย่างน้อยหนึ่งรายการและไม่มีรายการใดล้มเหลว รหัส 1 เมื่อมีรายการใดล้มเหลว และรหัส 2 เมื่อข้ามการตรวจสอบทั้งหมด `azd env new` ทำให้สภาพแวดล้อมใหม่เป็นค่าเริ่มต้น ดังนั้นเมื่อทำเสร็จแล้ว ให้ลบโฟลเดอร์ `.azure/offline` แล้วเรียกใช้ `azd env select <your-environment>` เพื่อกลับไปใช้สภาพแวดล้อมเดิมของคุณ

## ขั้นตอนที่ 2: เรียกใช้กรณีทดสอบ smoke ซ้ำ

`smoke-cases.json` มีรูปแบบเดียวกับไฟล์ที่เวิร์กโฟลว์ smoke ของหลักสูตรใช้ แต่ละกรณีจะส่งพรอมป์ต์ไปยัง Responses endpoint ของเอเจนต์ แล้วตรวจสอบคำตอบ:

| การตรวจสอบ | ความหมาย |
| --- | --- |
| `status` | สถานะ HTTP ต้องตรงกัน |
| `contains_any` | ต้องมีคำใดคำหนึ่งปรากฏอย่างน้อยหนึ่งคำ |
| `contains_all` | ต้องมีทุกคำปรากฏ |
| `contains_none` | ต้องไม่มีคำใดปรากฏ |

การจับคู่ไม่สนตัวพิมพ์เล็กใหญ่ จึงรองรับกรณีที่เอเจนต์ใช้ถ้อยคำคำตอบใหม่ `save_response_id_as` และ `use_previous_response_id` เชื่อมสองเทิร์นเข้าด้วยกัน ซึ่งเป็นวิธีที่ `threading-turn-2` ใช้ตรวจสอบว่าเอเจนต์จำสิ่งที่คุณพูดได้

ใช้กรณีทดสอบ smoke ให้น้อยและประหยัดค่าใช้จ่าย กรณีเหล่านี้ยืนยันว่าเอเจนต์ยังทำงานและอยู่ในขอบเขต ส่วนการประเมินใช้ตัดสินคุณภาพ

ไปป์ไลน์เรียกใช้กรณีเหล่านี้ด้วยแอ็กชัน `JFolberth/ai-smoketest` คุณสามารถเรียกใช้สคริปต์ runner ตัวเดียวกัน ซึ่งตรึงไว้กับคอมมิตเดียวกัน จากแล็ปท็อปของคุณได้ ขั้นแรกให้ติดตั้งใช้งานเอเจนต์และอ่านเวอร์ชันที่สร้างขึ้น:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

ผลลัพธ์ของ `show` มี ID อยู่ด้วย ดังนั้นให้อ่านเฉพาะฟิลด์ที่ต้องการ: `name`, `version` และ `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

แทนที่ `--agent-version 1` ด้วยเวอร์ชันที่ `show` รายงาน หากไม่ใส่แฟล็ก จะทดสอบเวอร์ชันที่ endpoint ให้บริการ ตั้งค่า `FOUNDRY_PROJECT_ENDPOINT` เป็น `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. ลบ `smoke-tests.py` เมื่อใช้งานเสร็จ สำเนานี้เป็นไฟล์ที่ดาวน์โหลดมา ไม่ใช่ส่วนหนึ่งของบทเรียน

## ขั้นตอนที่ 3: ให้ GitHub ลงชื่อเข้าใช้ Azure โดยไม่ใช้ซีเคร็ต

OpenID Connect (OIDC) ช่วยให้เวิร์กโฟลว์แลกโทเค็น GitHub ที่มีอายุสั้นกับโทเค็น Azure ได้ คุณไม่ต้องเก็บรหัสผ่าน Azure เชื่อถือ **ข้อมูลรับรองแบบสหพันธ์** ซึ่งระบุว่า: โทเค็นจากที่เก็บนี้ที่มี subject นี้ สามารถดำเนินการในนามของแอปนี้ได้ แอ็กชัน `azure/login` จะทำการแลกเปลี่ยน `azd config set auth.useAzCliAuth true` จากนั้นทำให้ azd นำเซสชัน Azure CLI นั้นกลับมาใช้ซ้ำ

คุณสร้างข้อมูลระบุตัวตนได้สองวิธี:

| | `azd pipeline config` | ด้วยตนเอง (พอร์ทัล หรือ `az`) |
| --- | --- | --- |
| ความพยายาม | คำสั่งแบบโต้ตอบเพียงคำสั่งเดียว | มีหลายขั้นตอน |
| บทบาท | กำหนด Contributor และ User Access Administrator ให้โดยค่าเริ่มต้น `--principal-role` ใช้เปลี่ยนบทบาท | คุณกำหนดสิทธิ์ตามที่ Learn ระบุ: **Foundry User** และ **Contributor** ในโปรเจ็กต์ Foundry |
| ข้อมูลรับรองแบบสหพันธ์ | มีเฉพาะ subject สำหรับ branch และคำขอดึงเท่านั้น | หนึ่งรายการต่อ subject แต่ละรายการที่คุณใช้ รวมถึงสภาพแวดล้อม |
| ตัวแปร | เขียนตัวแปรที่เก็บ | คุณเขียนเอง |
| เหมาะสำหรับ | การเรียนรู้ใน subscription แบบ sandbox | subscription ที่ใช้ร่วมกันและ subscription สำหรับ production |

### สิ่งที่ `azd pipeline config` ทำ

`azd pipeline config` เป็นการดำเนินการแบบโต้ตอบ จึงไม่สามารถทำงานด้วย `--no-prompt`ได้ แม้ azd จะเปิดโหมดไม่ถามยืนยันด้วยตนเองใน CI ก็ตาม เนื่องจากคำสั่งนี้เปลี่ยนแปลง tenant ของคุณ บทเรียนนี้จึง **ไม่ได้** เรียกใช้ รายละเอียดด้านล่างอ้างอิงจากวิธีใช้คำสั่งและซอร์สโค้ด azd 1.40.2

```bash
azd pipeline config
```

คำสั่งนี้จะ:

1. สร้างหรือใช้รายการเดิมซ้ำ (`--principal-id`, `--principal-name`)สำหรับการลงทะเบียนแอป Microsoft Entra และ service principal
2. กำหนดบทบาทให้ โดยค่าเริ่มต้นคือ Contributor และ User Access Administrator ใน subscription ของคุณ ซึ่งมากเกินความจำเป็นของไปป์ไลน์สำหรับติดตั้งใช้งาน
3. เพิ่มข้อมูลรับรองแบบสหพันธ์ที่มี issuer เป็น `https://token.actions.githubusercontent.com` และ audience เป็น `api://AzureADTokenExchange`. subject ได้แก่ `repo:<owner>/<repo>:pull_request`branch ปัจจุบันของคุณ และ `main`.
4. ตั้งค่า **ตัวแปร**, ของที่เก็บ ไม่ใช่ซีเคร็ต: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` และ `AZURE_CLIENT_ID`. ID เหล่านี้ไม่ใช่ข้อมูลรับรอง ซีเคร็ตมีอยู่เฉพาะใน `pipeline.secrets` ใน `azure.yaml`.
5. เพิ่มไฟล์เริ่มต้น `.github/workflows/azure-dev.yml` เมื่อที่เก็บของคุณยังไม่มีไฟล์ดังกล่าว โดยไม่ได้ตรึงเวอร์ชันและมี `id-token: write`ระดับบนสุด ดังนั้นให้ใช้เทมเพลตของบทเรียนนี้แทน

การตั้งค่านี้ **ไม่** สร้างข้อมูลประจำตัวแบบ federated สำหรับ environments ของ GitHub หากคุณใช้ azd รุ่นเก่าและพารามิเตอร์ Bicep หรือ Terraform มีเครื่องหมายอัญประกาศ แบ็กสแลช หรือขึ้นบรรทัดใหม่ ให้เรียกใช้อีกครั้งหลังอัปเกรดเป็น azd 1.40.2 เนื่องจากรุ่นนี้เปลี่ยนวิธีจัดเก็บค่าเหล่านั้น (ดูบันทึกประจำรุ่นได้ที่ [แหล่งที่มา](#sources)).

อย่าใช้ `--auth-type client-credentials` กับ pipeline นี้ เพราะจะสร้าง secret ที่มีอายุยาว ซึ่งเป็นสิ่งที่ OIDC หลีกเลี่ยงโดยตรง

### เพิ่มข้อมูลประจำตัวของ environment

งานที่ระบุ `environment:` จะได้รับ subject ของ OIDC `repo:<owner>/<repo>:environment:<name>`environment ทั้งสามในเทมเพลตต้องมีข้อมูลประจำตัวแบบ federated ของตัวเอง:

| งาน | Environment | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

บันทึกเป็น `credential-production.json`แล้วทำซ้ำสำหรับอีกสองรายการโดยใช้ชื่อและ subject ของแต่ละรายการ ขั้นตอนนี้ไม่ได้ดำเนินการในบทเรียน:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

จากนั้นกำหนดบทบาทที่ Learn ระบุสำหรับการปรับใช้โค้ดให้กับข้อมูลประจำตัว **ผู้ใช้ Foundry** และ **ผู้ร่วมให้ข้อมูล**, ในโปรเจ็กต์ Foundry เป้าหมาย กำหนดขอบเขตการมอบหมายให้ครอบคลุมเฉพาะโปรเจ็กต์ ไม่ใช่ทั้ง subscription การปรับใช้คอนเทนเนอร์ต้องมีบทบาท Azure Container Registry เพิ่มเติม ใช้โปรเจ็กต์ Foundry แยกต่างหาก และหากเป็นไปได้ ให้ใช้ข้อมูลประจำตัวแยกต่างหากสำหรับ production

## ขั้นตอนที่ 4: สร้าง environments และตัวแปร

สร้าง environments ใน **การตั้งค่า** > **Environments**:

| Environment | ใช้โดย | การป้องกัน |
| --- | --- | --- |
| `evaluation` | การประเมินแบบสดของ pull request | ผู้ตรวจสอบที่จำเป็น Pull request จาก repository เดียวกันสามารถแก้ไขไฟล์ workflow ได้ ดังนั้นการอนุมัตินี้จึงเป็นกลไกควบคุมที่ป้องกันไม่ให้โค้ดที่ยังไม่ได้รับการตรวจสอบเข้าถึง Azure |
| `staging` | ปรับใช้กับ staging | สาขาสำหรับการปรับใช้: `main` เท่านั้น |
| `production` | เลื่อนระดับเป็น production | ผู้ตรวจสอบที่จำเป็น (สูงสุดหกคน), **ป้องกันการตรวจสอบงานของตนเอง**, สาขาสำหรับการปรับใช้: `main` เท่านั้น |

ค่า `environment:` ของงานจะกำหนดว่าต้องอ่านตัวแปรและ secrets ของ environment ใด และ secrets ของ environment จะเข้าถึงได้โดยงานก็ต่อเมื่อผ่านการอนุมัติแล้วเท่านั้น นั่นจึงเป็นเหตุผลที่เทมเพลตอ่านค่าของ Foundry จากแต่ละ environment ข้อยกเว้นเพียงอย่างเดียวคือ `AGENT_EVAL_ENABLED`: ค่า `live-eval` ของงาน `if:` จะได้รับการประเมินก่อนทราบ environment ของงาน ดังนั้นสวิตช์นี้จึงต้องเป็น **ของ repository** ตัวแปร

เพิ่มตัวแปรเหล่านี้ใน **แต่ละ** environment โดยใช้ค่าของ environment นั้น ๆ ใช้ `gh variable set` หรือหน้าการตั้งค่า:

| ชื่อ | ค่า |
| --- | --- |
| `AZURE_CLIENT_ID` | แอปพลิเคชันของ app registration (ไคลเอ็นต์) ID |
| `AZURE_TENANT_ID` | ID ของ tenant ใน Entra ของคุณ |
| `AZURE_SUBSCRIPTION_ID` | subscription ที่มีโปรเจ็กต์ Foundry อยู่ |
| `AZURE_LOCATION` | รีเจียนของโปรเจ็กต์ เช่น `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | ID ทรัพยากร Azure ของโปรเจ็กต์ `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | ชื่อ model deployment ในโปรเจ็กต์นั้น เช่น `gpt-5.1`. |
| `VECTOR_STORE_ID` | vector store ที่ agent ของ Lesson 4 ใช้ค้นหา |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

จากนั้นเปิดการประเมินแบบสด โดยค่าเริ่มต้นจะปิดอยู่จนกว่าคุณจะตั้งค่าตัวแปรของ repository นี้:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### ควรใช้ secrets หรือตัวแปร?

| ค่า | จัดเก็บเป็น | เหตุผล |
| --- | --- | --- |
| ID ของไคลเอ็นต์ tenant และ subscription | ตัวแปร (หรือเป็น secret ของ environment หากองค์กรของคุณต้องการ) | ค่าเหล่านี้ใช้ระบุข้อมูลประจำตัว แต่ไม่ใช่ข้อมูลรับรองสำหรับยืนยันตัวตน: subject ของข้อมูลประจำตัวแบบ federated เป็นตัวกำหนดว่าใครลงชื่อเข้าใช้ได้ เทมเพลตอ่าน `secrets.X || vars.X`ดังนั้นใช้แบบใดก็ได้ |
| endpoint ของ Foundry, ID โปรเจ็กต์, ชื่อโมเดล | ตัวแปร | การกำหนดค่า |
| รหัสผ่าน คีย์ และ client secrets | ไม่ต้องจัดเก็บ | OIDC ทำให้ไม่จำเป็นต้องใช้ข้อมูลเหล่านี้ หากคุณเพิ่มรายการใด ให้จัดเก็บเป็น secret ของ environment และห้ามพิมพ์ออกมา |

## ขั้นตอนที่ 5: คัดลอกและปรับเทมเพลต

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

แก้ไขสิ่งเหล่านี้ก่อน push:

| ตำแหน่ง | สิ่งที่ต้องทำ |
| --- | --- |
| `env:` ที่ด้านบนของแต่ละไฟล์ | `AGENT_DIR`, `SERVICE` (ชื่อบริการใน `azure.yaml`), `SMOKE_CASES`และเวอร์ชันที่ระบุไว้ |
| `paths:` ตัวกรอง | ตัวกรองไม่สามารถอ่าน `env`ได้ ดังนั้นให้แก้ไขพาธที่ระบุเป็นข้อความตรง ๆ ด้วย |
| `PASS_RATE`, `MAX_ROWS` | เกณฑ์ของ gate และขีดจำกัดขนาดชุดข้อมูลใน `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` และชุดข้อมูลของคุณเอง |

ทุก action ในเทมเพลตถูกตรึงไว้กับ commit SHA แบบเต็ม โดยมีเวอร์ชันอยู่ในคอมเมนต์ท้ายบรรทัด ตรวจสอบ pin แต่ละรายการด้วยตนเอง คำสั่งนี้จะแสดง commit ที่แท็กชี้ไป:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

สำหรับ `actions/checkout` ที่ `v7.0.1` คำสั่งจะแสดง `3d3c42e5aac5ba805825da76410c181273ba90b1`ซึ่งเป็นค่าที่อยู่ในเทมเพลต

## วิธีทำงานของ deploy workflow

`deploy-hosted-agent.yml` ทำงานเมื่อมีการ push ไปยัง `main` ที่มีการเปลี่ยนแปลง agent, smoke cases หรือ workflow และเมื่อสั่งด้วยตนเอง ค่า `permissions` ระดับบนสุดว่างเปล่า แต่ละงานขอสิทธิ์เท่าที่จำเป็น และมีเพียงสองงาน deploy เท่านั้นที่ได้รับ `id-token: write`.

### สร้างและทดสอบ

`build-test` ไม่มีสิทธิ์เข้าถึง Azure โดยจะติดตั้ง dependencies ของ agent และเรียกใช้ unit tests (และล้มเหลวหากไม่มีการทดสอบ เพราะ pipeline ที่ไม่มีการทดสอบไม่ได้ใช้ gate ควบคุมอะไรเลย)ตรวจสอบความถูกต้องของ `smoke-cases.json` ด้วย `jq`จากนั้นเรียกใช้ `azd ai agent doctor --local-only` โดยใช้ค่าตัวแทน

### ปรับใช้กับ staging

`deploy-staging` ทำงานใน `staging` environment ทีละงาน (`cancel-in-progress: false`ดังนั้นการรันใหม่จะรอ แทนที่จะตัดการปรับใช้ที่กำลังดำเนินการอยู่กลางคัน)จากนั้นลงชื่อเข้าใช้ด้วย OIDC แล้ว:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` ทำงานบน runner ใหม่ ดังนั้น workflow จึงตั้งค่าทุกค่าที่ `azure.yaml` ต้องใช้ ได้แก่ tenant, endpoint และ ID ของโปรเจ็กต์, model deployment และ vector store โดย workflow เขียนผลลัพธ์ของ `show` ลงในไฟล์ใต้ `$RUNNER_TEMP` และแสดงเฉพาะเวอร์ชันกับสถานะ สถานะต้องเป็น `active`จากนั้นเรียกใช้ smoke cases กับเวอร์ชันนั้นโดยเฉพาะ

ก่อนปรับใช้ workflow จะตรวจสอบให้แน่ใจว่า `azure.yaml` อยู่ในรายการของ `.agentignore`ของ agent คำสั่ง azd จะบรรจุ `azure.yaml` ไปพร้อมกับโค้ด เว้นแต่คุณจะยกเว้นไว้ และงาน production จะแก้ไข `azure.yaml` ใน workspace ของ runner หากไม่ยกเว้น การเปลี่ยนแปลงการกำหนดเส้นทางจะเปลี่ยนแพ็กเกจและสร้างเวอร์ชันใหม่

### เลื่อนระดับเป็น production

`promote-production` รอให้ผู้ตรวจสอบอนุมัติ ผู้ตรวจสอบอาจอนุมัติหลังจาก push ไปแล้วหลายชั่วโมง ดังนั้นงานจึงเริ่มด้วยการตรวจสอบเพื่อป้องกัน: หาก `main` มี commit ใหม่กว่าตัวที่การรันนี้สร้างไว้ งานจะหยุด ให้อนุมัติการรันที่ใหม่กว่าแทน จากนั้น:

1. **ค้นหาเวอร์ชันที่ production ให้บริการอยู่ในขณะนี้.** runner ใหม่ไม่มีสถานะ azd ของ agent ดังนั้นงานจึงสอบถาม Foundry REST API ว่า endpoint ให้บริการเวอร์ชันใดอยู่ หากได้ 404 แสดงว่านี่คือรีลีสแรก
2. **ตรึง production ไว้กับเวอร์ชันนั้น.** endpoint จะใช้เวอร์ชันล่าสุด เว้นแต่จะมีตัวเลือกเวอร์ชันกำหนดไว้ และ `azd deploy` ใช้ตัวเลือกดังกล่าวใน `azure.yaml`ดังนั้นงานจึงเขียนกฎสัดส่วน 100 เปอร์เซ็นต์สำหรับเวอร์ชันปัจจุบันลงใน `azure.yaml`จากนั้นเรียกใช้ `azd ai agent endpoint update "$SERVICE" --force --no-prompt` และตรวจสอบผลลัพธ์ด้วย `azd ai agent endpoint show "$SERVICE" -o json`ไม่มีการสร้างเวอร์ชันใหม่
3. **ปรับใช้เวอร์ชันที่จะนำขึ้นใช้งาน.** `azd deploy --no-prompt` สร้างเวอร์ชันใหม่ โดย production ยังคงให้บริการเวอร์ชันที่ตรึงไว้
4. **ทดสอบเวอร์ชันที่จะนำขึ้นใช้งาน** ผ่านเซสชันที่ตรึงเวอร์ชันไว้ เซสชันที่ตรึงเวอร์ชันจะใช้เวอร์ชันดังกล่าวตลอดช่วงที่ compute ทำงาน หลังจากหมดเวลาเมื่อไม่มีการใช้งาน (ค่าเริ่มต้นคือ 15 นาที) เซสชันจะกลับไปใช้เวอร์ชันของ endpoint
5. **เลื่อนระดับ.** เขียนกฎสัดส่วน 100 เปอร์เซ็นต์สำหรับเวอร์ชันที่จะนำขึ้นใช้งาน แล้วเรียกใช้ `endpoint update` อีกครั้ง
6. **ตรวจสอบยืนยัน.** คำขอใหม่ที่ไม่มีเซสชันต้องได้รับคำตอบจากเวอร์ชันที่เลื่อนระดับแล้ว โดยคำตอบจะแจ้งเวอร์ชันนั้นใน `agent_reference.version`.
7. **ทดสอบซ้ำตามลักษณะที่ไคลเอ็นต์ใช้งาน**, โดยไม่ระบุเวอร์ชัน
8. **ย้อนกลับเมื่อเกิดข้อผิดพลาด.** หากขั้นตอนใดหลังการเลื่อนระดับล้มเหลว งานจะตรึงกลับไปยังเวอร์ชันก่อนหน้า โดยจะไม่ลบเวอร์ชันที่จะนำขึ้นใช้งาน ดู [rollback.md](rollback.md).

มีรายละเอียดสำคัญสามข้อ และการ replay สำหรับบทเรียนนี้พบผลของแต่ละข้อ:

- ตัวเลือกเป็นข้อความที่ระบุตรง ๆ azd ไม่ขยายค่า `${VAR}` ภายใน `agentEndpoint`ดังนั้นงานจึงแก้ไขไฟล์ใน workspace ของ runner การแก้ไขนี้จะไม่ถูก commit
- ตัวเลือกนี้ยอมรับกฎเดียวที่สัดส่วน 100 เปอร์เซ็นต์ การแบ่งเป็นสองกฎถูกปฏิเสธด้วย HTTP 400 ดังนั้นเทมเพลตจึงส่งทราฟฟิกทั้งหมดไปยังเวอร์ชันเดียว
- รีลีสแรกไม่สามารถใช้ gate ได้ เพราะยังไม่มีเวอร์ชันให้ตรึง และตัวเลือกเริ่มต้นจะให้บริการเวอร์ชันล่าสุด อย่างไรก็ตาม การอนุมัติและ smoke test บน staging ยังคงช่วยป้องกันความเสี่ยง

## ขั้นตอนที่ 6: กำหนดให้การประเมินเป็น gate สำหรับ pull request

`evaluate-agent.yml` มีสองงาน

**`offline-checks`** ทำงานกับ pull request ทุกครั้ง รวมถึงจาก fork โดยจะเรียกใช้การทดสอบของ agent ตรวจสอบความถูกต้องของ smoke cases ตรวจสอบว่านิยามการประเมินมีเป้าหมาย agent หนึ่งรายการและ evaluator อย่างน้อยหนึ่งรายการ และล้มเหลวหากชุดข้อมูลว่าง มีแถวที่ไม่มี `query`หรือมีจำนวนแถวมากกว่า `MAX_ROWS` งานนี้ไม่ใช้โทเค็น

**`live-eval`** ทำงานก็ต่อเมื่อเป็นไปตามเงื่อนไขทั้งหมดต่อไปนี้: ตัวแปรของ repository `AGENT_EVAL_ENABLED` มีค่าเป็น `true`pull request มาจาก repository เดียวกัน ไม่ใช่ draft และผู้เขียนไม่ใช่ Dependabot pull request จาก fork และ Dependabot จะไม่ได้รับ secrets หรือโทเค็น OIDC จึงไม่มีทางไปถึงงานนี้ งานจะ:

1. ปรับใช้โค้ดของ pull request เป็น **agent ชั่วคราว** ที่ตั้งชื่อว่า `<agent>-pr<number>-<run id>`โดยกำหนดชื่อใหม่ให้บริการในสำเนาของ `azure.yaml`บน runner pull request แต่ละรายการจะทดสอบโค้ดของตัวเองและไม่แตะต้อง agent ตัวจริง
2. ทดสอบ agent ชั่วคราวด้วย smoke tests คำขอราคาถูกห้ารายการช่วยยืนยันว่าการปรับใช้ทำงานก่อนที่การประเมินจะใช้โทเค็นของผู้ตัดสิน
3. ลงทะเบียนการประเมินด้วยชื่อเฉพาะสำหรับการรันนั้น เริ่มการประเมิน แล้วรอ:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. สร้างอาร์ติแฟกต์ **หลักฐาน** ด้วย `evals/evidence.jq`เขียนตารางสรุปลงในงาน และทำให้การตรวจสอบล้มเหลวเมื่อ gate ไม่ผ่าน
5. ลบการประเมินและ agent ชั่วคราวเสมอ แม้เกิดความล้มเหลวหรือการยกเลิก:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### วิธีคำนวณอัตราการผ่าน

`--fail-on "pass-rate=0.8"` นำจำนวนแถวที่ผ่านหารด้วยจำนวนแถวทั้งหมด แถวที่ล้มเหลว เกิดข้อผิดพลาด หรือถูกข้าม ล้วนส่งผลให้อัตราการผ่านลดลง ดังนั้นแถวที่เสียหนึ่งแถวจึงมีผลเท่ากับคำตอบที่ผิดหนึ่งข้อ

นิยามใน `evals/azure.eval.yaml` ใช้ evaluator ในตัว `builtin.relevance` ซึ่งให้คะแนนคำตอบแต่ละรายการตั้งแต่ 1 ถึง 5 แถวจะผ่านเมื่อคะแนนถึงเกณฑ์ของ evaluator ซึ่งกำหนดเป็น 3 เว้นแต่คุณจะตั้งค่า `initializationParameters.threshold`การ replay ยืนยันแล้วว่าใช้เกณฑ์ราย evaluator ได้ โมเดลผู้ตัดสินมาจาก `MODEL_DEPLOYMENT`ดังนั้นการรันจึงไม่ต้องใช้ deployment อื่น

มีรายละเอียดสองข้อที่ทำให้การ replay ใช้เวลานาน:

- **จับคู่การตอบกลับกับ `{{sample.output_text}}`.** การจับคู่เริ่มต้นจะส่งไปที่ `sample.output_items`ซึ่งทำให้เกิดข้อผิดพลาดในแถวที่ agent เรียกใช้เครื่องมือ MCP ที่โฮสต์ไว้ แถวที่เกิดข้อผิดพลาดจะส่งผลให้อัตราการผ่านลดลง
- **ใช้ชื่อการประเมิน ไม่ใช่ ID สำหรับการรันครั้งแรก.** `azd ai eval run start` ต้องใช้ `--eval <name>` และ `--path`ส่วน `create` ของ runner ใหม่จะสร้างกลุ่มการประเมินใหม่เสมอ ด้วยเหตุนี้แต่ละการรันจึงใช้ชื่อของตัวเองและลบกลุ่มดังกล่าวหลังใช้งาน

### รหัสการออกจากโปรแกรม

Learn ระบุว่าคำสั่งจะออกด้วยรหัส 1 เมื่อคุณภาพไม่ผ่านเกณฑ์และเมื่อเกิดความล้มเหลวในการทำงาน ในการ replay, azd 1.40.2 พร้อมกับ `azure.ai.evaluations` 1.0.0-beta.2 ออกจากโปรแกรมด้วยรหัส **2** เมื่อคุณภาพไม่ผ่านเกณฑ์ และ **1** เมื่อเกิดข้อผิดพลาดในการทำงาน workflow จะถือว่ารหัสการออกจากโปรแกรมที่ไม่ใช่ศูนย์เป็นความล้มเหลว จึงไม่ขึ้นอยู่กับความแตกต่างนี้ สคริปต์ของคุณก็ควรทำเช่นเดียวกัน

### สิ่งที่หลักฐานประกอบด้วย

ไฟล์ส่งออกดิบมีคำตอบทั้งหมดของเอเจนต์ ลิงก์รายงาน และชื่อผู้ใช้ ดังนั้นเวิร์กโฟลว์จึงไม่เคยอัปโหลดไฟล์นี้ `evals/evidence.jq` คัดลอกเฉพาะรายการที่อนุญาต ได้แก่ การตั้งค่า gate สถานะและจำนวนของการรัน การใช้โทเค็น และสำหรับแต่ละแถว ได้แก่ query เวอร์ชันเอเจนต์ ตัวประเมิน คะแนน เกณฑ์ปิด และป้ายกำกับ พร้อมเหตุผลจากผู้ตัดสินที่ตัดให้เหลือ 300 อักขระ เหตุผลอาจยกคำบางคำจากคำตอบมาอ้างอิง จึงควรถือว่าอาร์ติแฟกต์นี้มีข้อมูลอ่อนไหว ระบบจะเก็บไว้ 14 วัน ส่วนไฟล์ดิบจะถูกลบในขั้นตอน cleanup

### เรียกใช้ gate ด้วยตนเอง

ก่อนเชื่อถือ CI ให้เรียกใช้ gate กับเอเจนต์ที่ปรับใช้แล้วของคุณ `evals/azure.eval.yaml` เป้าหมาย `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

นำ `<run-id>` จาก `run start` เอาต์พุตไปใช้ ส่งรหัสทางออกของ gate ไปยัง `--arg gate_exit`. `export.json` มีคำตอบทั้งหมดและลิงก์รายงาน จึงถูกเพิ่มไว้ใน git-ignored ให้ลบเมื่อใช้งานเสร็จแล้ว บน PowerShell ให้แทนที่ `"$FOUNDRY_PROJECT_ENDPOINT"` ด้วย `$env:FOUNDRY_PROJECT_ENDPOINT` และใช้ `cd lesson-13-agent-cicd\evals`.

### ทางเลือกอื่น (เบตา)

Learn ยังอธิบายถึง `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)ซึ่งรับรหัสเอเจนต์เป็น `name:version`โดย **เบตา**, และแท็กนี้อาจเปลี่ยนแปลงได้ บทเรียนนี้ไม่ได้ทดลองใช้ หากนำไปใช้ ให้ pin กับ commit ที่ตรวจสอบแล้ว เช่นเดียวกับ action อื่น ๆ ในที่นี้

### หมายเหตุเกี่ยวกับ Evals API

OpenAI Python SDK แสดงข้อความแจ้งว่า Evals API ของแพลตฟอร์ม OpenAI เลิกใช้แล้ว โดยมีกำหนดปิดให้บริการวันที่ 30 พฤศจิกายน 2026 การประเมินสำหรับบทเรียนนี้ยังทำงานสำเร็จเมื่อวันที่ 10 ธันวาคม 2026 และหน้า Learn สำหรับ `azd ai eval` และ GitHub Action ซึ่งตรวจสอบในวันนั้น ไม่ได้กล่าวถึงการเลิกใช้งาน บทเรียนนี้ใช้ `azd ai eval`ซึ่งเป็นเส้นทางที่ Learn ระบุไว้สำหรับ pipeline โปรดอ่านหน้า Learn อีกครั้งใน [แหล่งข้อมูล](#sources) ก่อนนำไปต่อยอด และคอยติดตามการเปลี่ยนแปลง

## การป้องกันสาขา

ปกป้อง `main` ใน **Settings** > **Branches** (หรือ ruleset):

- กำหนดให้ต้องสร้าง pull request ก่อน merge และกำหนดให้ต้องได้รับอนุมัติจาก Code Owners เพิ่มรายการ `CODEOWNERS` สำหรับ `.github/workflows/` เพื่อให้การเปลี่ยนแปลงเวิร์กโฟลว์ต้องผ่านการตรวจสอบจากผู้รับผิดชอบ pipeline
- กำหนดให้ต้องผ่าน status checks **การตรวจสอบแบบออฟไลน์** และ **ประเมินเอเจนต์ของ pull request**.
- กำหนดให้สาขาต้องเป็นปัจจุบันก่อน merge
- บล็อกการ force push และการลบ

งานที่จำเป็นซึ่งมีสถานะเป็น **skipped** จะแสดงสถานะ `Success` และไม่ขัดขวางการ merge นี่คือเหตุผลที่ pull request จาก fork, pull request แบบ draft และกรณีที่ไม่ได้ตั้งค่า `AGENT_EVAL_ENABLED` จะผ่าน gate แบบ live ได้ สำหรับการมีส่วนร่วมจาก fork ให้ตรวจสอบการเปลี่ยนแปลง จากนั้น push สาขาไปยัง repository ของคุณ เพื่อให้ pull request มาจาก repository เดียวกันและเรียกใช้ gate ได้ ให้ถือว่าเมื่อไม่มี `AGENT_EVAL_ENABLED` หมายถึงปิด gate อยู่ ไม่ใช่ผ่าน gate แล้ว

## การควบคุมค่าใช้จ่าย

| กลไก | วิธีที่เทมเพลตนำไปใช้ |
| --- | --- |
| ตัวกรองเส้นทาง | เวิร์กโฟลว์ทั้งสองจะทำงานเฉพาะเมื่อมีการเปลี่ยนแปลงเอเจนต์ การประเมิน กรณีทดสอบ smoke หรือไฟล์เวิร์กโฟลว์ |
| การทำงานพร้อมกัน | การประเมินจะยกเลิกการรันเก่าของ pull request เดียวกัน ส่วนงาน deploy จะเข้าคิวแทน เพื่อไม่ให้การ deploy ถูกตัดกลางคัน |
| กฎการข้าม | pull request แบบ draft, pull request จาก fork และ pull request จาก Dependabot จะไม่เริ่มงาน live |
| สวิตช์ | งาน live จะยังปิดอยู่จนกว่า `AGENT_EVAL_ENABLED` จะเป็น `true`. |
| ขีดจำกัดจำนวนแถว | `MAX_ROWS` (25) ทำให้งานออฟไลน์ล้มเหลวก่อนที่จะใช้โทเค็นใด ๆ |
| ชุดข้อมูลขนาดเล็ก | การประเมินห้าแถวใช้โทเค็นผู้ตัดสินประมาณ 10,000 ถึง 12,000 โทเค็น และใช้เวลา 50 ถึง 75 วินาที |

การเรียกผู้ตัดสินจะนับรวมในโควตาโทเค็นต่อนาทีของ deployment ดังนั้นหากมี pull request สองรายการประเมินพร้อมกัน deployment ขนาดเล็กอาจได้รับ HTTP 429 ได้ หากเกิดกรณีนี้ ให้ใช้ deployment แยกสำหรับ CI หาก runner หยุดทำงานก่อนถึงขั้นตอน cleanup เอเจนต์ชั่วคราวและการประเมินจะยังคงค้างอยู่ ให้กวาดลบรายการที่เหลือเป็นครั้งคราว: เอเจนต์มีชื่อว่า `<agent>-pr<number>-<run id>`ส่วนการประเมินมีชื่อว่า `pr<number>-<run id>-<attempt>`การลบการประเมินไม่ได้ลบชุดข้อมูลที่อ่านไปด้วย: หลังจากเรียกใช้คำสั่งของบทเรียนนี้ซ้ำแล้ว ชุดข้อมูลที่ชื่อ `eval-data-<timestamp>` ซึ่งตรงกับ `evals/dataset.jsonl` ยังคงอยู่ในโปรเจกต์ ดังนั้นให้กวาดลบชุดข้อมูลเหล่านั้นด้วย (ดู [การล้างข้อมูล](#clean-up))อย่าตั้งเวลาให้ gate ของ pull request ทำงานซ้ำ การประเมิน production อย่างต่อเนื่องคือ [บทเรียนที่ 12](../lesson-12-production-monitoring/README.md).

## ย้อนกลับ

`rollback.md` คือคู่มือปฏิบัติงาน สรุปสั้น ๆ คือ การย้อนกลับเป็นการเปลี่ยนเส้นทาง ไม่ใช่การ deploy ใหม่ ให้ pin endpoint กับเวอร์ชันล่าสุดที่ใช้งานได้ด้วย `azd ai agent endpoint update`จากนั้นตรวจสอบว่าเวอร์ชันใดเป็นผู้ตอบ อย่ารีบลบเวอร์ชันที่มีปัญหา Learn ระบุชัดเจนว่าการลบไม่ใช่การย้อนกลับ

## ทำให้ pipeline แข็งแกร่งขึ้น

| แนวทางปฏิบัติ | เหตุผล |
| --- | --- |
| Pin ทุก action ด้วย commit SHA แบบเต็ม และใส่เวอร์ชันไว้ในคอมเมนต์ต่อท้าย | แท็กเปลี่ยนแปลงได้ แท็กที่ถูกโจมตีจะทำงานใน pipeline ของคุณด้วยสิทธิ์ของคุณ |
| ให้ Dependabot อัปเดต pin | ดูตัวอย่างโค้ดด้านล่าง ซึ่งจะอัปเดต SHA และคอมเมนต์พร้อมกัน |
| เปิดใช้นโยบาย repository ที่กำหนดให้ action ต้องใช้ commit SHA แบบเต็ม | แพลตฟอร์มจะปฏิเสธ action ที่ไม่ได้ pin แทนการพึ่งพาการตรวจสอบ |
| `permissions: {}` ที่ด้านบน แล้วกำหนดเป็นราย job | job จะไม่ได้รับสิ่งใดที่ไม่ได้ร้องขอ `id-token: write` จะปรากฏเฉพาะใน job ที่ลงชื่อเข้าใช้ Azure เท่านั้น |
| `persist-credentials: false` ในขั้นตอน checkout | โทเค็นของ job จะไม่ถูกทิ้งไว้ใน repository ที่ checkout |
| อย่าใช้ `pull_request_target` กับโค้ดจาก pull request | เนื่องจากจะทำงานพร้อม secrets เทมเพลตเหล่านี้ใช้ `pull_request`. |
| อย่าใส่ `${{ github.event.* }}` ข้อความไว้ใน `run:` | ชื่อเรื่องและชื่อสาขาที่ไม่น่าเชื่อถืออาจกลายเป็นโค้ด shell ได้ ให้ส่งผ่านด้วย `env:`. |
| อย่าพิมพ์ `azd env get-values` หรือ `azd ai agent show` เอาต์พุตดิบ | ข้อมูลเหล่านี้มีรหัสและ endpoint ให้พิมพ์เฉพาะสองฟิลด์ที่ต้องใช้ |
| เก็บรหัสไว้นอกบล็อก `env:` ของ step ที่คุณซ่อนไม่ได้ | GitHub จะแสดงค่า `env:` ของ step ที่ด้านบนของ log ดังนั้นเทมเพลตจึงส่งรหัสการรันผ่านไฟล์ใน `$RUNNER_TEMP`. |
| ตรวจสอบการเปลี่ยนแปลงของ `.github/workflows/` ผ่าน Code Owners | pull request จาก repository เดียวกันสามารถแก้ไขเวิร์กโฟลว์ที่ได้รับสิทธิ์เข้าถึง Azure ได้ การอนุมัติของ `evaluation` environment เป็นการควบคุมขั้นที่สอง |

Dependabot อ่านเฉพาะเวิร์กโฟลว์ใต้ `.github/workflows/`ดังนั้นให้คัดลอกเทมเพลตก่อน บันทึกสิ่งนี้เป็น `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## การแก้ไขปัญหา

| อาการ | สาเหตุ | วิธีแก้ |
| --- | --- | --- |
| `azure/login` ล้มเหลวโดยแสดง `AADSTS70021`ไม่มีระเบียน federated identity ที่ตรงกัน | OIDC subject ของ job ไม่มี federated credential job ที่ใช้ `environment:` จะใช้ subject ของ environment และ `azd pipeline config` จะไม่สร้าง subject เหล่านั้น | เพิ่ม credential สำหรับ `repo:<owner>/<repo>:environment:<name>` ([ขั้นตอนที่ 3](#add-the-environment-credentials)). |
| `azure/login` ไม่สามารถรับ ID token ได้ | job ไม่มีสิทธิ์ `id-token: write`. | เพิ่มสิทธิ์ให้กับ job นั้นเท่านั้น |
| `azd deploy` หรือ `azd ai agent delete` ล้มเหลวโดยมีข้อผิดพลาดด้านการอนุญาต (โดยทั่วไปคือ HTTP 403) | identity ไม่มีบทบาท Foundry User หรือ Contributor ในโปรเจกต์ | กำหนดบทบาททั้งสองในขอบเขตโปรเจกต์ |
| `azd ai agent show` ล้มเหลวใน azd environment ที่สร้างใหม่ | `show` อ่านค่าที่ `azd deploy` เขียนลงใน azd environment แต่ runner ที่เพิ่งเริ่มทำงานยังไม่มีค่าเหล่านั้น | เรียกใช้ `show` หลังจาก `azd deploy` ภายใน job เดียวกัน `azd ai agent endpoint show` ทำงานได้ใน environment ใหม่ |
| `azd ai agent doctor` (โดยไม่มี `--local-only`) ล้มเหลวเมื่อใช้ **เอเจนต์ที่โฮสต์ทำงานอยู่** | ยังไม่ได้ deploy เอเจนต์ไปยังโปรเจกต์นั้น | เรียกใช้ `azd deploy`pipeline ใช้เฉพาะ `--local-only` ก่อน deploy |
| “หยุดหากมี commit ใหม่เข้ามา” | คุณอนุมัติหรือเรียกใช้การรันเก่าอีกครั้ง | อนุมัติการรันล่าสุด การย้อนกลับคือการ pin ใหม่ ไม่ใช่การรันซ้ำ ([rollback.md](rollback.md)). |
| กรณีทดสอบ smoke ล้มเหลวใน `contains_any` | อาจเป็นการถดถอยจริง หรือถ้อยคำเปลี่ยนไป | อ่านข้อความตอบกลับใน job log แล้วเรียกใช้กรณีเดียวกันจากแล็ปท็อปของคุณ ([ขั้นตอนที่ 2](#step-2-replay-the-smoke-cases))จากนั้นแก้คำสั่งหรือขยายชุดคำที่ยอมรับ |
| การประเมินมี `errored` แถว | การแมปการตอบกลับเริ่มต้นจะเกิดข้อผิดพลาดกับแถวที่เป็น tool call | แมป `response` ไปยัง `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` ล้มเหลว | การรันครั้งแรกต้องใช้ชื่อการประเมินและ `--path`. | ส่งชื่อไปตามที่เวิร์กโฟลว์ทำ |
| ขั้นตอน gate ออกจากโปรแกรมด้วยรหัส 2 | มีการละเมิดคุณภาพ (ดู [รหัสทางออก](#exit-codes)). | อ่านตารางสรุปของ job แล้วแก้เอเจนต์หรือเกณฑ์ปิด |
| `azd ai eval` แจ้งว่าไม่สามารถอ่านสถานะส่วนขยายได้ | `delete` ทำงานนอก azd project คำเตือนนี้ไม่มีผลเสีย | ไม่ต้องสนใจ ตรวจสอบว่าการประเมินถูกลบไปแล้ว |
| การประเมินได้รับ HTTP 429 | โควตาของ deployment ผู้ตัดสินหมดแล้ว | รอแล้วเรียกใช้อีกครั้ง เพิ่มโควตา หรือใช้ deployment แยกสำหรับ CI |
| “ไม่มีการทดสอบ/test_*.py” เกิดข้อผิดพลาด | เอเจนต์ไม่มี unit test | เพิ่มการทดสอบ pipeline ที่ไม่มีการทดสอบก็ไม่ได้ควบคุมอะไรเลย |
| เอเจนต์ที่ตกค้างซึ่งมีชื่อว่า `<agent>-pr<number>-<run id>` | ขั้นตอน cleanup ไม่ได้ทำงาน | ลบออกจาก Foundry portal |

## ล้างข้อมูล

หากสร้าง pipeline จริงเพื่อฝึกฝน ให้ลบสิ่งที่สร้างขึ้นออก:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

คำสั่งแรกจะลบเอเจนต์ที่ `dev-onboarding` service ใน `azure.yaml` อธิบายไว้ รวมถึงทุกเวอร์ชัน เรียกใช้ในโฟลเดอร์ agent: azd จะค้นหาชื่อ service ใน `azure.yaml`ดังนั้นหากชื่อเอเจนต์ไม่ตรงกับชื่อ service ระบบจะปฏิเสธ เพิ่ม `--version <number>` เพื่อลบเวอร์ชันเดียว `azd ai eval delete` จะลบการประเมินและการรัน แต่ไม่ลบชุดข้อมูลที่อ่านไป ชุดข้อมูลที่ชื่อ `eval-data-<timestamp>` ซึ่งมีแถวตรงกับ `evals/dataset.jsonl` ยังคงอยู่ในโปรเจกต์ ดังนั้นให้แสดงรายการและลบชุดข้อมูลเหล่านั้นด้วย คำสั่งชุดข้อมูลมาจากส่วนขยาย Beta แยกต่างหาก และ `azure.ai.dataset` ส่วน [บทเรียนที่ 9](../lesson-9-agent-optimizer/README.md#clean-up) จะแสดงวิธีติดตั้ง คำสั่ง และเหตุผลที่ควรตรวจสอบแถวของชุดข้อมูลก่อนลบด้วย prefix จากนั้นลบ environment ใน **Settings** > **Environments** และตัวแปร `AGENT_EVAL_ENABLED` แล้วนำเวิร์กโฟลว์ที่คัดลอกไว้ออก การลบ app registration จะลบ federated credential ของแอปด้วย

## สิ่งที่ผ่านการตรวจสอบ

ตรวจสอบเมื่อวันที่ 10 ธันวาคม 2026 ด้วย azd 1.40.2, `azure.ai.agents` 1.3.1 และ `azure.ai.evaluations` 1.0.0-beta.2 (**เบตา**).

**เรียกใช้จริง** กับโปรเจกต์ Microsoft Foundry สำหรับทดสอบ โดยเรียกใช้คำสั่งที่เวิร์กโฟลว์ใช้ด้วยตนเอง ผ่าน developer identity:

- นำบทเรียนที่ 4 `azure.yaml` ไปใช้ในโฟลเดอร์ scratch ด้วย `azd ai agent init --template`จากนั้น `azd deploy --no-prompt`.
- กรณีทดสอบ smoke ทั้งห้ารายการ (ผ่าน 5 จาก 5 รายการ)ทั้งผ่าน runner script ใน [ขั้นตอนที่ 2](#step-2-replay-the-smoke-cases) และในรูปแบบคำขอธรรมดาใน [`rollback.md`](rollback.md)ทั้งใน bash และ PowerShell
- การ pin endpoint กับเวอร์ชัน การ deploy เวอร์ชันใหม่ การเลื่อนระดับ การตรวจสอบเวอร์ชันที่ให้บริการผ่าน `agent_reference.version`การย้อนกลับ และ `azd ai agent delete --version`.
- การเปลี่ยนแปลง `.agentignore` โดยใช้ `.agentignore`, `azd package` ของบทเรียนที่ 4 เอง ซึ่งวาง `azure.yaml` ไว้ในแพ็กเกจโค้ด เมื่อ `azure.yaml` ถูกตัดออก การเปลี่ยนตัวเลือกเวอร์ชันและเรียกใช้ `azd deploy --no-prompt` อีกครั้งไม่ได้สร้างเวอร์ชันใหม่
- gate การประเมิน: `create`, `run start`, `run show --wait --fail-on`, `run output export`และ `delete`รวมถึงตัวกรองหลักฐาน เกณฑ์ปิดต่อผู้ประเมิน และรหัสทางออก
- โฟลว์ที่สร้างเอเจนต์ชั่วคราวแยกสำหรับแต่ละ pull request พร้อม cleanup
- `azd ai agent doctor --local-only` (ผ่าน 7 รายการ ล้มเหลว 0 รายการ ข้าม 8 รายการ).

**ตรวจสอบแบบออฟไลน์แล้ว:** `tests/test_agent_cicd.py` แยกวิเคราะห์เวิร์กโฟลว์ทั้งสองรายการและตรวจสอบการปักหมุด สิทธิ์ ทริกเกอร์ กรณีทดสอบเบื้องต้น ไฟล์การประเมิน ตัวกรองหลักฐาน และคำสั่งกับแฟล็กใน README นี้ `actionlint` เวอร์ชัน 1.7.12 โดย ShellCheck ไม่รายงานปัญหาใด ๆ สำหรับเทมเพลตทั้งสองรายการ

**ไม่ได้รัน:**

- การรันเวิร์กโฟลว์บน GitHub-hosted ยังไม่ได้ทดสอบการอนุมัติสภาพแวดล้อม การลงชื่อเข้าใช้ OIDC จาก runner พฤติกรรมการทำงานพร้อมกันขณะที่งานรอการอนุมัติ และการอัปโหลดอาร์ติแฟกต์
- `azd pipeline config` และ `az ad app federated-credential create`. คำอธิบายมาจากข้อความช่วยเหลือและซอร์สโค้ดของ azd
- การ `microsoft/ai-agent-evals` ดำเนินการ
- ชุดบทบาท Azure ขั้นต่ำ การเล่นซ้ำใช้ข้อมูลประจำตัวของนักพัฒนา
- การลบ agent จะลบข้อมูลประจำตัว agent ของ Entra ด้วยหรือไม่
- โปรเจ็กต์ staging และ production แยกจากกัน การเล่นซ้ำใช้โปรเจ็กต์เดียวสำหรับทั้งสองระยะ

## แหล่งข้อมูล

- [ตั้งค่า CI/CD สำหรับเอเจนต์ที่โฮสต์ด้วย Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (ตัวอย่าง)
- [ตั้งค่า CI/CD สำหรับเอเจนต์ที่โฮสต์](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [วิธีเรียกใช้การประเมินใน GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (ตัวอย่าง)
- [เรียกใช้การประเมิน agent ด้วย CLI ของ azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (ตัวอย่าง)
- [ภาพรวมส่วนขยายการประเมิน Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [เลื่อนเอเจนต์ที่โฮสต์ไปยัง production ด้วย Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [จัดการเอเจนต์ที่โฮสต์](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [วงจรการพัฒนา agent ใน Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [เอเจนต์ที่โฮสต์ใน Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [กำหนดการยุติการใช้งานโมเดล](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [ตรวจสอบสิทธิ์กับ Azure จาก GitHub Actions ด้วย OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [สำรวจการรองรับ CI ของ Azure Developer CLI/ไปป์ไลน์ CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [บันทึกประจำรุ่น azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [เกี่ยวกับการเสริมความปลอดภัยด้วย OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [จัดการสภาพแวดล้อมสำหรับการปรับใช้](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [ข้อมูลอ้างอิงการใช้งานอย่างปลอดภัย](https://docs.github.com/en/actions/reference/security/secure-use)
- [ทำให้ actions ของคุณเป็นเวอร์ชันล่าสุดอยู่เสมอด้วย Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [ใช้เงื่อนไขเพื่อควบคุมการทำงานของงาน](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) และ [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## ขั้นตอนถัดไป

- ติดตาม agent หลังเผยแพร่: [บทเรียนที่ 12: การตรวจติดตาม production](../lesson-12-production-monitoring/README.md).
- ปรับปรุง agent จาก traces ก่อนการเผยแพร่ครั้งถัดไป: [บทเรียนที่ 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- เรียกใช้งานตามกำหนดเวลากับ agent ของคุณ: [บทเรียนที่ 10: รูทีน](../lesson-10-routines/README.md).
- เพิ่มหน่วยความจำและทักษะให้ agent: [บทเรียนที่ 14: หน่วยความจำและทักษะ](../lesson-14-memory-and-skills/README.md).
- ทบทวนการปรับใช้อีกครั้ง: [บทเรียนที่ 4](../lesson-4-agentdeployment/README.md) และ [บทเรียนที่ 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->