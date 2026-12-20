# บทเรียน 13: ส่งมอบเอเจนต์ด้วย CI/CD

ในบทเรียนที่ 4 และ 5 คุณได้ปรับใช้เอเจนต์ Developer Onboarding ด้วยตนเองโดยใช้ `azd deploy`ซึ่งใช้ได้กับการเผยแพร่ครั้งแรก แต่ใช้ไม่ได้กับครั้งที่สิบ เพราะไม่มีใครจำได้ว่าเวอร์ชันใดกำลังใช้งานอยู่ ไม่มีใครเรียกใช้การตรวจสอบซ้ำ และการเปลี่ยนพรอมต์ที่ไม่ดีอาจไปถึงผู้ใช้ก่อนที่จะมีใครตรวจดู

ในบทเรียนนี้ คุณจะวางไปป์ไลน์ครอบเอเจนต์ตัวเดิม ทุก pull request จะได้รับการประเมิน ทุกครั้งที่ merge จะมีการ build ทดสอบ ปรับใช้ใน staging ทดสอบ smoke test และเลื่อนขึ้นสู่ production ก็ต่อเมื่อมีคนอนุมัติ คุณจะได้เวิร์กโฟลว์ GitHub Actions ที่พร้อมคัดลอกไปใช้ 2 รายการ ไฟล์ smoke test ที่เรียกใช้ซ้ำบนแล็ปท็อปได้ การประเมินขนาดเล็ก และคู่มือขั้นตอนการย้อนกลับ

> **สถานะ:** ตรวจสอบเมื่อ 10 ธันวาคม 2026 ส่วน `azd ai eval` คำสั่ง (ส่วนขยาย `azure.ai.evaluations` 1.0.0-beta.2) และ `microsoft/ai-agent-evals` GitHub Action อยู่ในสถานะ **เบต้า**, และบางส่วนของคำแนะนำ Learn เกี่ยวกับ CI/CD สำหรับเอเจนต์ที่โฮสต์อยู่ระบุว่าเป็น **(ตัวอย่างทดลอง)**. คำสั่งและผลลัพธ์อาจเปลี่ยนแปลง หน้า Learn ที่เกี่ยวข้องระบุไว้ใน [แหล่งที่มา](#sources).

> **สิ่งที่ตรวจสอบแล้ว:** การทดสอบแบบออฟไลน์ใน `tests/test_agent_cicd.py` และ `actionlint` ตรวจสอบเทมเพลตเวิร์กโฟลว์ทั้งสองรายการแล้ว คำสั่งที่เวิร์กโฟลว์เรียกใช้ได้รับการทดลองด้วยตนเองกับโปรเจ็กต์ Microsoft Foundry ชั่วคราว โดยใช้ azd 1.40.2 และ `azure.ai.agents` 1.3.1. **ไม่มีการเรียกใช้เวิร์กโฟลว์ที่โฮสต์บน GitHub และ `azd pipeline config` ไม่ได้เรียกใช้.** ดูรายการทั้งหมดได้ใน [สิ่งที่ตรวจสอบแล้ว](#what-is-validated).

## วัตถุประสงค์การเรียนรู้

เมื่อเรียนจบบทเรียนนี้ คุณจะสามารถ:

- อธิบายความแตกต่างระหว่างการส่งมอบเอเจนต์กับการส่งมอบแอปทั่วไป
- ตั้งค่าการลงชื่อเข้าใช้แบบไม่ใช้รหัสผ่านจาก GitHub ไปยัง Azure (OIDC)และทราบอย่างชัดเจนว่า `azd pipeline config` สร้างอะไร
- กำหนดให้ pull request ต้องผ่านเกณฑ์อัตราการผ่านการประเมินด้วย `azd ai eval`.
- ปรับใช้ใน staging ทดสอบ smoke test และเลื่อนขึ้น production หลังได้รับอนุมัติ โดยไม่ส่งทราฟฟิกไปยังเวอร์ชันที่ยังไม่ผ่านการทดสอบ
- ย้อนกลับโดยชี้ endpoint ไปยังเวอร์ชันที่ทราบว่าใช้งานได้
- ทำให้ไปป์ไลน์มีค่าใช้จ่ายต่ำ ปลอดภัยสำหรับ pull request จาก fork และแข็งแกร่งต่อการโจมตีห่วงโซ่อุปทาน

## ข้อกำหนดเบื้องต้น

| คุณต้องมี | เหตุผล |
| --- | --- |
| เอเจนต์ที่โฮสต์จากบทเรียนที่ 4 ซึ่งปรับใช้อย่างน้อยหนึ่งครั้งแล้ว | ไปป์ไลน์จะปรับใช้ `lesson-4-agentdeployment/hosted-agent`. |
| [บทเรียนที่ 3](../lesson-3-agent-evals/README.md) (การประเมิน) | เกณฑ์ตรวจสอบนี้นำแนวคิดของตัวประเมินที่ให้คะแนนโดยผู้ประเมินมาใช้ซ้ำ |
| ที่เก็บ GitHub ที่คุณมีสิทธิ์จัดการ พร้อม environments | Environments ใช้เก็บการอนุมัติและตัวแปรแยกตามแต่ละขั้น บนแผน GitHub Free จะใช้ environments ได้เฉพาะที่เก็บสาธารณะเท่านั้น |
| Azure Developer CLI (`azd`) 1.40.2 ขึ้นไป | เทมเพลตกำหนดเวอร์ชัน 1.40.2 ไว้ตายตัว |
| ส่วนขยาย `azure.ai.agents` ติดตั้งด้วย (1.3.1) | ติดตั้งด้วย `azd extension install azure.ai.agents --version 1.3.1`. |
| ส่วนขยาย `azure.ai.evaluations` ส่วนขยาย (**เบต้า**, 1.0.0-beta.2) | ติดตั้งด้วย `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. แพ็กเกจส่วนขยาย `microsoft.foundry` ไม่มีส่วนนี้มาให้ จึงต้องติดตั้งแยกต่างหาก |
| Python 3.13 | การทดสอบของเอเจนต์จากบทเรียนที่ 4 ทำงานบน Python 3.13 ใน CI |
| GitHub CLI (`gh`) | ใช้ตั้งค่าตัวแปรและตรวจสอบการกำหนดเวอร์ชันของ action |
| `jq` และ `yq` (ไม่บังคับ) | ใช้เรียกขั้นตอนของเวิร์กโฟลว์ซ้ำบนเครื่องของคุณ เทมเพลตใช้สำเนาที่มีอยู่แล้วบน runner ที่โฮสต์โดย GitHub |
| สิทธิ์ในการสร้างการลงทะเบียนแอป Microsoft Entra และกำหนดบทบาทในโปรเจ็กต์ Foundry | OIDC ต้องมีข้อมูลระบุตัวตนสำหรับไปป์ไลน์ หากคุณทำไม่ได้ ให้ขอความช่วยเหลือจากผู้ดูแลระบบ |

เทมเพลตอ่านชื่อการปรับใช้โมเดลจากตัวแปร `MODEL_DEPLOYMENT` และหลักสูตรใช้ `gpt-5.1` สำหรับแชตและสำหรับผู้ประเมินการประเมิน โมเดลจะเลิกใช้งานตามกำหนดการที่ประกาศไว้ ดังนั้นโปรดตรวจสอบ [กำหนดการเลิกใช้งานโมเดล](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) ก่อนเลือกการปรับใช้สำหรับไปป์ไลน์ที่จะทำงานต่อเนื่องหลายเดือน

## ความแตกต่างระหว่างการส่งมอบเอเจนต์กับการส่งมอบแอป

ไปป์ไลน์ของเอเจนต์มีขั้นตอนเหมือนกับไปป์ไลน์อื่น ๆ ได้แก่ build, test, deploy และ release สิ่งที่เปลี่ยนไปคือสิ่งที่แต่ละขั้นตอนรับประกันได้

| ประเด็น | ไปป์ไลน์แอปทั่วไป | ไปป์ไลน์เอเจนต์ |
| --- | --- | --- |
| ความหมายของการทดสอบที่ผ่าน | อินพุตเดิมต้องได้เอาต์พุตเดิม คุณตรวจสอบความเท่ากัน | พรอมต์เดิมให้ถ้อยคำต่างกันทุกครั้ง **กรณีทดสอบ smoke** ตรวจสอบ substring แบบไม่เคร่งครัดและไม่สนใจตัวพิมพ์เล็กใหญ่ เพื่อยืนยันว่าเอเจนต์ทำงานและอยู่ในขอบเขต ส่วน **การประเมิน** ใช้ให้คะแนนคุณภาพ: โมเดลผู้ประเมินให้คะแนนคำตอบจากชุดข้อมูล และเกณฑ์ผ่านคืออัตราการผ่าน ไม่ใช่การที่ "ทุกอย่างเป็นสีเขียว" |
| สิ่งที่เปลี่ยนแปลงโดยไม่มีการ commit | แทบไม่มีอะไรเลย เพราะล็อก dependencies ไว้แล้ว | เวอร์ชันการปรับใช้โมเดล (อาจเลิกใช้งาน โควตาอาจเปลี่ยน)endpoint ของเครื่องมือ และเนื้อหาใน vector store ดังนั้น commit เดิมอาจทำงานต่างไปในสัปดาห์หน้า จึงควรเรียกใช้การตรวจสอบตามกำหนดเวลาด้วย ([บทเรียนที่ 12](../lesson-12-production-monitoring/README.md)). |
| การปรับใช้กับการเผยแพร่ | การปรับใช้ก็คือการเผยแพร่ | `azd deploy` จะสร้างเอเจนต์เวอร์ชันใหม่ที่เปลี่ยนแปลงไม่ได้ **เวอร์ชัน**. endpoint ของเอเจนต์จะให้บริการเวอร์ชันล่าสุด เว้นแต่คุณจะกำหนดเวอร์ชันไว้โดยเฉพาะ การเผยแพร่คือการเปลี่ยนเส้นทาง ดังนั้นให้กำหนดเวอร์ชันสำหรับ production ก่อน |
| การย้อนกลับ | ปรับใช้บิลด์เก่าอีกครั้ง | ชี้ endpoint ไปยังเวอร์ชันก่อนหน้า เวอร์ชันจะยังคงอยู่จนกว่าคุณจะลบ และจะไม่มีการนำหมายเลขเวอร์ชันกลับมาใช้ซ้ำ |
| ข้อมูลระบุตัวตน | ข้อมูลระบุตัวตนเดียวสำหรับการปรับใช้ | ข้อมูลระบุตัวตนของไปป์ไลน์ใช้ปรับใช้ ส่วนข้อมูลระบุตัวตนของเอเจนต์แต่ละตัวใช้เรียกโมเดลและเครื่องมือขณะทำงาน ให้สิทธิ์แต่ละตัวเท่าที่จำเป็นเท่านั้น |
| Environments | มักเป็นแอปเดียวที่มีหลายสล็อต | Learn แนะนำให้ใช้โปรเจ็กต์ Foundry แยกกันในแต่ละ environment |
| ค่าใช้จ่ายของการทดสอบหนึ่งครั้ง | นาทีการใช้ CPU | รวมถึงโทเค็นของโมเดลด้วย การประเมินห้าแถวใช้โทเค็นของผู้ประเมินประมาณ 10,000 ถึง 12,000 โทเค็น และใช้เวลาประมาณหนึ่งนาทีในการทดลองซ้ำสำหรับบทเรียนนี้ |

## บทเรียนนี้มีอะไรบ้าง

| เส้นทาง | รายละเอียด |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push ไปยัง `main`: build และ test ปรับใช้ใน staging ทดสอบ smoke test แล้วเลื่อนขึ้น production หลังได้รับอนุมัติ |
| `workflows/evaluate-agent.yml` | เกณฑ์ตรวจสอบ pull request: ตรวจสอบแบบออฟไลน์สำหรับทุกคน และประเมินแบบเรียลไทม์สำหรับ pull request จากที่เก็บเดียวกัน |
| `smoke-cases.json` | กรณีทดสอบ smoke ห้ารายการที่เรียกใช้ซ้ำได้ โดยมีรูปแบบตามที่เวิร์กโฟลว์ smoke ของหลักสูตรใช้ |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | นิยามการประเมินและชุดข้อมูลห้าแถว |
| `evals/evidence.jq` | สร้างอาร์ติแฟกต์หลักฐานจากรายการที่อนุญาต เพื่อไม่ให้คำตอบของเอเจนต์ออกจากการรัน |
| `rollback.md` | คู่มือขั้นตอนการย้อนกลับ |

เวิร์กโฟลว์อยู่ในโฟลเดอร์นี้ ไม่ได้อยู่ใน `.github/workflows/`จึงไม่เคยทำงานในที่เก็บของหลักสูตร คัดลอกไปยังที่เก็บของคุณเพื่อใช้งาน ([ขั้นตอนที่ 5](#step-5-copy-and-adapt-the-templates)).

## ภาพรวมของไปป์ไลน์

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| เกณฑ์ตรวจสอบ | ตำแหน่ง | เงื่อนไขที่ทำให้ไปป์ไลน์หยุด |
| --- | --- | --- |
| การทดสอบหน่วย | `build-test`, `offline-checks` | การทดสอบเอเจนต์รายการใดล้มเหลว หรือเอเจนต์ไม่มีการทดสอบ |
| `azd ai agent doctor --local-only` | `build-test` | นิยามโปรเจ็กต์หรือไฟล์แพ็กเกจมีข้อผิดพลาด ไม่ต้องลงชื่อเข้าใช้ Azure |
| กรณีทดสอบ smoke | `deploy-staging`, `promote-production` | เวอร์ชันที่ปรับใช้ไม่ตอบกลับหรือทำงานนอกบทบาท |
| อัตราการผ่านการประเมิน | `live-eval` | มีแถวน้อยกว่า 80 เปอร์เซ็นต์ที่ผ่าน |
| การอนุมัติ environment | `evaluation`, `production` | ผู้ตรวจสอบที่กำหนดยังไม่อนุมัติ |
| การตรวจสอบเวอร์ชันที่ให้บริการ | `promote-production` | endpoint ไม่ได้ให้บริการเวอร์ชันที่เพิ่งเลื่อนขึ้น |

## ขั้นตอนที่ 1: เรียกใช้การตรวจสอบบนเครื่องของคุณ

เรียกใช้สิ่งเดียวกับที่ `build-test` งานทำ เพื่อไม่ให้ไปป์ไลน์ที่ล้มเหลวทำให้คุณประหลาดใจ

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

จากนั้นเรียกใช้การตรวจสอบโปรเจ็กต์แบบออฟไลน์ โดยไม่ต้องลงชื่อเข้าใช้: ใช้ค่าตัวแทนแทนโปรเจ็กต์ Foundry

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

คำสั่งจะจบด้วยรหัส 0 เมื่อมีการตรวจสอบอย่างน้อยหนึ่งรายการที่ผ่านและไม่มีรายการใดล้มเหลว จบด้วยรหัส 1 เมื่อมีการตรวจสอบรายการใดล้มเหลว และจบด้วยรหัส 2 เมื่อการตรวจสอบทุกรายการถูกข้าม `azd env new` ทำให้ environment ใหม่เป็นค่าเริ่มต้น ดังนั้นเมื่อเสร็จแล้ว ให้ลบโฟลเดอร์ `.azure/offline` แล้วเรียกใช้ `azd env select <your-environment>` เพื่อกลับไปใช้ของคุณเอง

## ขั้นตอนที่ 2: เรียกใช้กรณีทดสอบ smoke ซ้ำ

`smoke-cases.json` มีรูปแบบเดียวกับไฟล์ที่เวิร์กโฟลว์ smoke ของหลักสูตรใช้ แต่ละกรณีจะส่งพรอมต์ไปยัง Responses endpoint ของเอเจนต์และตรวจสอบคำตอบ:

| การตรวจสอบ | ความหมาย |
| --- | --- |
| `status` | สถานะ HTTP ต้องตรงกัน |
| `contains_any` | ต้องมีคำใดคำหนึ่งปรากฏอย่างน้อยหนึ่งคำ |
| `contains_all` | ต้องมีทุกคำปรากฏ |
| `contains_none` | ห้ามมีคำใด ๆ ปรากฏ |

การจับคู่ไม่สนใจตัวพิมพ์เล็กใหญ่ จึงรองรับการที่เอเจนต์ใช้ถ้อยคำคำตอบใหม่ `save_response_id_as` และ `use_previous_response_id` เชื่อมสองรอบการสนทนา ซึ่งเป็นวิธีที่ `threading-turn-2` ใช้ตรวจสอบว่าเอเจนต์จำสิ่งที่คุณพูดได้

ให้มีกรณีทดสอบ smoke เพียงไม่กี่รายการและมีค่าใช้จ่ายต่ำ กรณีเหล่านี้ยืนยันว่าเอเจนต์ทำงานและอยู่ในขอบเขต ส่วนการประเมินใช้ตัดสินคุณภาพ

ไปป์ไลน์เรียกใช้กรณีเหล่านี้ด้วย `JFolberth/ai-smoketest` action คุณสามารถเรียกใช้สคริปต์ runner ตัวเดียวกันที่กำหนด commit เดียวกันจากแล็ปท็อปได้ ก่อนอื่นให้ปรับใช้เอเจนต์และอ่านเวอร์ชันที่สร้างขึ้น:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

เอาต์พุตของ `show` มีรหัสต่าง ๆ รวมอยู่ด้วย ดังนั้นให้อ่านเฉพาะฟิลด์ที่ต้องใช้: `name`, `version` และ `status`.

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

แทนที่ `--agent-version 1` ด้วยเวอร์ชันที่ `show` รายงานไว้ หากไม่ใส่แฟล็ก ระบบจะทดสอบเวอร์ชันที่ endpoint ให้บริการอยู่ ตั้งค่า `FOUNDRY_PROJECT_ENDPOINT` เป็น `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. ลบ `smoke-tests.py` เมื่อเสร็จแล้ว นี่คือสำเนาที่ดาวน์โหลดมา ไม่ใช่ส่วนหนึ่งของบทเรียน

## ขั้นตอนที่ 3: ให้ GitHub ลงชื่อเข้าใช้ Azure โดยไม่ใช้ secret

OpenID Connect (OIDC) ช่วยให้เวิร์กโฟลว์แลกโทเค็น GitHub อายุสั้นเป็นโทเค็น Azure ได้ โดยไม่ต้องเก็บรหัสผ่าน Azure เชื่อถือ **ข้อมูลรับรองแบบสหพันธ์** ซึ่งระบุว่าโทเค็นจากที่เก็บนี้และมี subject นี้สามารถทำงานในฐานะแอปนี้ได้ ส่วน `azure/login` action ใช้แลกเปลี่ยนโทเค็น `azd config set auth.useAzCliAuth true` จากนั้นทำให้ azd ใช้เซสชัน Azure CLI นั้นซ้ำ

คุณสร้างข้อมูลระบุตัวตนได้สองวิธี:

| | `azd pipeline config` | ด้วยตนเอง (พอร์ทัลหรือ `az`) |
| --- | --- | --- |
| ความพยายาม | ใช้คำสั่งแบบโต้ตอบคำสั่งเดียว | มีขั้นตอนมากกว่า |
| บทบาท | ให้ Contributor และ User Access Administrator เป็นค่าเริ่มต้น `--principal-role` ใช้เปลี่ยนบทบาท | คุณกำหนดบทบาทตามที่ Learn ระบุ: **Foundry User** และ **Contributor** ในโปรเจ็กต์ Foundry |
| ข้อมูลรับรองแบบสหพันธ์ | มีเฉพาะ subject ของ branch และ pull request | เพิ่มหนึ่งรายการต่อ subject ที่ใช้ รวมถึง environments |
| ตัวแปร | เขียนตัวแปรลงในที่เก็บ | คุณเป็นผู้เขียนค่าเหล่านี้ |
| เหมาะสำหรับ | การเรียนรู้ใน subscription สำหรับ sandbox | subscription ที่ใช้ร่วมกันและ subscription สำหรับ production |

### สิ่งที่ `azd pipeline config` ทำ

`azd pipeline config` เป็นการดำเนินการแบบโต้ตอบ ไม่สามารถทำงานด้วย `--no-prompt`ได้ แม้ azd จะเปิดโหมดไม่ต้องถามยืนยันเองใน CI ก็ตาม เนื่องจากคำสั่งนี้เปลี่ยนแปลง tenant ของคุณ บทเรียนนี้จึง **ไม่ได้** เรียกใช้ ข้อมูลด้านล่างมาจากวิธีใช้คำสั่งและซอร์สของ azd 1.40.2

```bash
azd pipeline config
```

คำสั่งนี้จะ:

1. สร้างหรือนำกลับมาใช้ (`--principal-id`, `--principal-name`)การลงทะเบียนแอป Microsoft Entra และ service principal
2. กำหนดบทบาทให้ โดยค่าเริ่มต้นคือ Contributor และ User Access Administrator ใน subscription ของคุณ ซึ่งมากเกินกว่าที่ไปป์ไลน์ปรับใช้ต้องใช้
3. เพิ่มข้อมูลรับรองแบบสหพันธ์ด้วย issuer `https://token.actions.githubusercontent.com` และ audience `api://AzureADTokenExchange`. ส่วน subject คือ `repo:<owner>/<repo>:pull_request`, branch ปัจจุบันของคุณ และ `main`.
4. กำหนด **ตัวแปร**, ของที่เก็บ ไม่ใช่ secrets: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` และ `AZURE_CLIENT_ID`. รหัสเหล่านี้ไม่ใช่ข้อมูลรับรอง โดย secrets จะมาจาก `pipeline.secrets` ใน `azure.yaml`.
5. เพิ่มไฟล์เริ่มต้น `.github/workflows/azure-dev.yml` เมื่อที่เก็บของคุณยังไม่มี โดยไฟล์นี้ไม่ได้กำหนดเวอร์ชันของ action ไว้ และมี `id-token: write`ระดับบนสุด ดังนั้นให้ใช้เทมเพลตของบทเรียนนี้แทน

มัน **ไม่** สร้างข้อมูลรับรองแบบรวมศูนย์สำหรับสภาพแวดล้อม GitHub หากคุณใช้ azd เวอร์ชันเก่า และพารามิเตอร์ Bicep หรือ Terraform ของคุณมีเครื่องหมายอัญประกาศ แบ็กสแลช หรือขึ้นบรรทัดใหม่ ให้เรียกใช้อีกครั้งหลังอัปเกรดเป็น azd 1.40.2 เนื่องจากรุ่นนี้เปลี่ยนวิธีจัดเก็บค่าเหล่านั้น (ดูบันทึกประจำรุ่นได้ที่ [แหล่งที่มา](#sources)).

อย่าใช้ `--auth-type client-credentials` สำหรับไปป์ไลน์นี้ เพราะจะสร้าง secret ที่มีอายุการใช้งานยาวนาน ซึ่งเป็นสิ่งที่ OIDC ช่วยหลีกเลี่ยงโดยตรง

### เพิ่มข้อมูลรับรองของสภาพแวดล้อม

งานที่ระบุ `environment:` จะได้รับหัวเรื่อง OIDC `repo:<owner>/<repo>:environment:<name>`แต่ละสภาพแวดล้อมทั้งสามในเทมเพลตต้องมีข้อมูลรับรองแบบรวมศูนย์ของตัวเอง:

| งาน | สภาพแวดล้อม | หัวเรื่อง |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

บันทึกไฟล์นี้เป็น `credential-production.json`แล้วทำซ้ำสำหรับอีกสองสภาพแวดล้อม โดยใช้ชื่อและหัวเรื่องของแต่ละสภาพแวดล้อม ขั้นตอนนี้ไม่ได้ดำเนินการในบทเรียน:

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

จากนั้นกำหนดบทบาทที่ Learn ระบุสำหรับการปรับใช้โค้ดให้กับข้อมูลประจำตัว **ผู้ใช้ Foundry** และ **ผู้ร่วมให้ข้อมูล**, ในโปรเจ็กต์ Foundry เป้าหมาย กำหนดขอบเขตการมอบหมายไว้ที่โปรเจ็กต์ ไม่ใช่การสมัครใช้งาน การปรับใช้คอนเทนเนอร์ต้องมีบทบาท Azure Container Registry เพิ่มเติม ใช้โปรเจ็กต์ Foundry แยกต่างหาก และควรใช้ข้อมูลประจำตัวแยกต่างหากสำหรับการใช้งานจริงด้วย

## ขั้นตอนที่ 4: สร้างสภาพแวดล้อมและตัวแปร

สร้างสภาพแวดล้อมใน **การตั้งค่า** > **สภาพแวดล้อม**:

| สภาพแวดล้อม | ใช้โดย | การป้องกัน |
| --- | --- | --- |
| `evaluation` | การประเมินแบบเรียลไทม์ของคำขอ pull | ผู้ตรวจสอบที่ต้องอนุมัติ คำขอ pull จากที่เก็บเดียวกันสามารถแก้ไขไฟล์เวิร์กโฟลว์ได้ ดังนั้นการอนุมัตินี้จึงเป็นมาตรการควบคุมที่ป้องกันไม่ให้โค้ดที่ยังไม่ได้ตรวจสอบเข้าถึง Azure |
| `staging` | ปรับใช้กับ staging | สาขาการปรับใช้: `main` เท่านั้น |
| `production` | เลื่อนระดับไป production | ผู้ตรวจสอบที่ต้องอนุมัติ (สูงสุดหกคน), **ป้องกันการตรวจสอบงานของตนเอง**, สาขาการปรับใช้: `main` เท่านั้น |

ของงาน `environment:` เป็นตัวกำหนดว่าจะอ่านตัวแปรและ secret ของสภาพแวดล้อมใด และ secret ของสภาพแวดล้อมจะส่งถึงงานได้ก็ต่อเมื่อการอนุมัติผ่านแล้ว นั่นคือเหตุผลที่เทมเพลตอ่านค่าของ Foundry จากแต่ละสภาพแวดล้อม ข้อยกเว้นเพียงอย่างเดียวคือ `AGENT_EVAL_ENABLED`: `live-eval` ของงาน `if:` จะได้รับการประเมินก่อนทราบสภาพแวดล้อมของงาน ดังนั้นสวิตช์นี้จึงต้องเป็น **ของที่เก็บ** ตัวแปร

เพิ่มตัวแปรเหล่านี้ใน **แต่ละ** สภาพแวดล้อม โดยใช้ค่าของสภาพแวดล้อมนั้นเอง ใช้ `gh variable set` หรือหน้าการตั้งค่า:

| ชื่อ | ค่า |
| --- | --- |
| `AZURE_CLIENT_ID` | รหัสแอปพลิเคชันของการลงทะเบียนแอป (ไคลเอ็นต์) รหัส |
| `AZURE_TENANT_ID` | รหัสผู้เช่า Entra ของคุณ |
| `AZURE_SUBSCRIPTION_ID` | การสมัครใช้งานที่มีโปรเจ็กต์ Foundry |
| `AZURE_LOCATION` | ภูมิภาคของโปรเจ็กต์ เช่น `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | รหัสทรัพยากร Azure ของโปรเจ็กต์ `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | ชื่อการปรับใช้โมเดลในโปรเจ็กต์นั้น เช่น `gpt-5.1`. |
| `VECTOR_STORE_ID` | ที่เก็บเวกเตอร์ที่เอเจนต์ Lesson 4 ใช้ค้นหา |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

จากนั้นเปิดการประเมินแบบเรียลไทม์ โดยจะปิดอยู่จนกว่าคุณจะตั้งค่าตัวแปรของที่เก็บนี้:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### ควรใช้ secret หรือตัวแปร?

| ค่า | จัดเก็บเป็น | เหตุผล |
| --- | --- | --- |
| รหัสไคลเอ็นต์ ผู้เช่า และการสมัครใช้งาน | ตัวแปร (หรือ secret ของสภาพแวดล้อม หากองค์กรของคุณต้องการเช่นนั้น) | ค่าเหล่านี้ใช้ระบุข้อมูลประจำตัว ไม่ใช่ข้อมูลรับรองสำหรับเข้าสู่ระบบ: หัวเรื่องของข้อมูลรับรองแบบรวมศูนย์เป็นตัวกำหนดว่าใครเข้าสู่ระบบได้ เทมเพลตอ่าน `secrets.X || vars.X`ดังนั้นใช้แบบใดก็ได้ |
| ปลายทาง Foundry, รหัสโปรเจ็กต์, ชื่อโมเดล | ตัวแปร | การกำหนดค่า |
| รหัสผ่าน คีย์ และ client secret | ห้ามจัดเก็บ | OIDC ช่วยขจัดความจำเป็นในการใช้สิ่งเหล่านี้ หากคุณเพิ่มข้อมูลดังกล่าว ให้จัดเก็บเป็น secret ของสภาพแวดล้อมและอย่าแสดงออกมาเด็ดขาด |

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

เปลี่ยนค่าเหล่านี้ก่อนพุช:

| ตำแหน่ง | สิ่งที่ต้องทำ |
| --- | --- |
| `env:` ที่ด้านบนของแต่ละไฟล์ | `AGENT_DIR`, `SERVICE` (ชื่อบริการใน `azure.yaml`), `SMOKE_CASES`และเวอร์ชันที่ปักหมุดไว้ |
| `paths:` ตัวกรอง | ตัวกรองไม่สามารถอ่าน `env`ได้ ดังนั้นให้เปลี่ยนเส้นทางที่ระบุเป็นค่าคงที่ด้วย |
| `PASS_RATE`, `MAX_ROWS` | เกณฑ์ขั้นต่ำของประตูตรวจสอบและขีดจำกัดขนาดชุดข้อมูลใน `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` และชุดข้อมูลของคุณเอง |

ทุกแอ็กชันในเทมเพลตถูกปักหมุดไว้กับ commit SHA แบบเต็ม โดยมีเวอร์ชันอยู่ในความคิดเห็นท้ายบรรทัด ตรวจสอบการปักหมุดแต่ละรายการด้วยตนเอง คำสั่งนี้จะแสดง commit ที่แท็กชี้ไปยัง:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

สำหรับ `actions/checkout` ที่ `v7.0.1` จะแสดง `3d3c42e5aac5ba805825da76410c181273ba90b1`ซึ่งเป็นค่าที่อยู่ในเทมเพลต

## วิธีทำงานของเวิร์กโฟลว์การปรับใช้

`deploy-hosted-agent.yml` ทำงานเมื่อมีการพุชไปยัง `main` ที่มีการเปลี่ยนแปลงเอเจนต์ กรณีทดสอบ smoke หรือเวิร์กโฟลว์ และเมื่อสั่งทำงานเอง ค่า `permissions` ระดับบนสุดจะว่างเปล่า แต่ละงานจะขอสิทธิ์เท่าที่จำเป็น และมีเพียงสองงานปรับใช้เท่านั้นที่ได้รับ `id-token: write`.

### สร้างและทดสอบ

`build-test` ไม่มีสิทธิ์เข้าถึง Azure โดยจะติดตั้งทรัพยากรที่เอเจนต์ต้องใช้ เรียกใช้การทดสอบหน่วย (และทำให้ล้มเหลวหากไม่มีการทดสอบ เพราะไปป์ไลน์ที่ไม่มีการทดสอบก็ไม่มีสิ่งใดให้ใช้เป็นเกณฑ์ควบคุม)ตรวจสอบความถูกต้องของ `smoke-cases.json` ด้วย `jq`จากนั้นเรียกใช้ `azd ai agent doctor --local-only` ด้วยค่าตัวยึดตำแหน่ง

### ปรับใช้กับ staging

`deploy-staging` ทำงานในสภาพแวดล้อม `staging` ทีละงาน (`cancel-in-progress: false`ดังนั้นการเรียกใช้ครั้งใหม่จะรอ แทนที่จะตัดการปรับใช้กลางคัน)จากนั้นเข้าสู่ระบบด้วย OIDC แล้วทำสิ่งต่อไปนี้:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` ทำงานบน runner ใหม่ ดังนั้นเวิร์กโฟลว์จึงกำหนดค่าทุกค่าที่ `azure.yaml` ต้องใช้ ได้แก่ ผู้เช่า ปลายทางและรหัสโปรเจ็กต์ การปรับใช้โมเดล และที่เก็บเวกเตอร์ เวิร์กโฟลว์จะเขียนผลลัพธ์ของ `show` ลงในไฟล์ใต้ `$RUNNER_TEMP` และแสดงเฉพาะเวอร์ชันกับสถานะ สถานะต้องเป็น `active`จากนั้นกรณีทดสอบ smoke จะทำงานกับเวอร์ชันนั้นโดยตรง

ก่อนปรับใช้ เวิร์กโฟลว์จะตรวจสอบให้แน่ใจว่า `azure.yaml` อยู่ในรายการของ `.agentignore`ของเอเจนต์ azd จะรวมแพ็กเกจ `azure.yaml` ไปพร้อมกับโค้ด เว้นแต่คุณจะยกเว้นไว้ และงาน production จะแก้ไข `azure.yaml` ในพื้นที่ทำงานของ runner หากไม่ยกเว้นไว้ การเปลี่ยนเส้นทางจะทำให้แพ็กเกจเปลี่ยนและสร้างเวอร์ชันใหม่

### เลื่อนระดับไป production

`promote-production` จะรอผู้ตรวจสอบ ผู้ตรวจสอบอาจอนุมัติหลังจากพุชไปแล้วหลายชั่วโมง ดังนั้นงานจึงเริ่มต้นด้วยการตรวจสอบเงื่อนไข: หาก `main` มี commit ใหม่กว่าตัวที่การเรียกใช้นี้สร้างขึ้น งานจะหยุด ให้ไปอนุมัติการเรียกใช้ครั้งใหม่กว่า จากนั้น:

1. **ค้นหาเวอร์ชันที่ production ให้บริการอยู่ในขณะนี้.** runner ใหม่ไม่มีสถานะ azd ของเอเจนต์ ดังนั้นงานจึงสอบถาม Azure REST API ของ Foundry ว่าปลายทางให้บริการเวอร์ชันใดอยู่ หากได้ 404 แสดงว่านี่เป็นรุ่นแรก
2. **ปักหมุด production ไว้ที่เวอร์ชันนั้น.** ปลายทางจะติดตามเวอร์ชันใหม่ล่าสุด เว้นแต่จะระบุตัวเลือกเวอร์ชันไว้ และ `azd deploy` จะใช้ตัวเลือกดังกล่าวใน `azure.yaml`ดังนั้นงานจึงเขียนกฎ 100 เปอร์เซ็นต์สำหรับเวอร์ชันปัจจุบันลงใน `azure.yaml`จากนั้นเรียกใช้ `azd ai agent endpoint update "$SERVICE" --force --no-prompt` และตรวจสอบผลลัพธ์ด้วย `azd ai agent endpoint show "$SERVICE" -o json`โดยไม่มีการสร้างเวอร์ชันใหม่
3. **ปรับใช้เวอร์ชันผู้สมัคร.** `azd deploy --no-prompt` จะสร้างเวอร์ชันใหม่ โดย production ยังคงให้บริการเวอร์ชันที่ปักหมุดไว้
4. **ทดสอบ smoke กับเวอร์ชันผู้สมัคร** ผ่านเซสชันที่ปักหมุดเวอร์ชันไว้ เซสชันที่ปักหมุดจะยังคงใช้เวอร์ชันผู้สมัครขณะที่ระบบประมวลผล หลังจากหมดเวลาว่าง (ค่าเริ่มต้นคือ 15 นาที) เซสชันจะกลับไปใช้เวอร์ชันของปลายทาง
5. **เลื่อนระดับ.** เขียนกฎ 100 เปอร์เซ็นต์สำหรับเวอร์ชันผู้สมัคร แล้วเรียกใช้ `endpoint update` อีกครั้ง
6. **ตรวจสอบ.** คำขอใหม่ที่ไม่มีเซสชันต้องได้รับการตอบกลับจากเวอร์ชันที่เลื่อนระดับแล้ว การตอบกลับจะแสดงเวอร์ชันไว้ใน `agent_reference.version`.
7. **ทดสอบ smoke อีกครั้งตามที่ไคลเอ็นต์เห็น**, โดยไม่ระบุเวอร์ชัน
8. **ย้อนกลับเมื่อเกิดข้อผิดพลาด.** หากขั้นตอนใดหลังการเลื่อนระดับล้มเหลว งานจะปักหมุดกลับไปยังเวอร์ชันก่อนหน้า โดยจะไม่ลบเวอร์ชันผู้สมัคร ดูที่ [rollback.md](rollback.md).

มีรายละเอียดสำคัญสามข้อ ซึ่งการทดสอบซ้ำสำหรับบทเรียนนี้พบครบทุกข้อ:

- ตัวเลือกเป็นค่าตรงตัว azd ไม่แทนค่า `${VAR}` ภายใน `agentEndpoint`ดังนั้นงานจึงแก้ไขไฟล์ในพื้นที่ทำงานของ runner โดยไม่มีการ commit การแก้ไขนี้
- ตัวเลือกยอมรับกฎเดียวที่ 100 เปอร์เซ็นต์ การแบ่งเป็นสองกฎถูกปฏิเสธด้วย HTTP 400 ดังนั้นเทมเพลตจึงส่งทราฟฟิกทั้งหมดไปยังเวอร์ชันเดียว
- รุ่นแรกไม่สามารถใช้เป็นเกณฑ์ควบคุมได้ เพราะไม่มีเวอร์ชันให้ปักหมุด และตัวเลือกเริ่มต้นจะให้บริการเวอร์ชันล่าสุด อย่างไรก็ตาม การอนุมัติและการทดสอบ smoke บน staging ยังคงช่วยป้องกันความเสี่ยงได้

## ขั้นตอนที่ 6: กำหนดให้การประเมินเป็นเกณฑ์ควบคุมคำขอ pull

`evaluate-agent.yml` มีสองงาน

**`offline-checks`** ทำงานกับคำขอ pull ทุกรายการ รวมถึงจาก fork โดยจะเรียกใช้การทดสอบของเอเจนต์ ตรวจสอบกรณีทดสอบ smoke ยืนยันว่าคำจำกัดความการประเมินมีเป้าหมายเอเจนต์หนึ่งรายการและตัวประเมินอย่างน้อยหนึ่งรายการ และทำให้ล้มเหลวหากชุดข้อมูลว่างเปล่า มีแถวที่ไม่มี `query`หรือมีแถวเกิน `MAX_ROWS` รายการ โดยไม่ใช้โทเค็น

**`live-eval`** ทำงานก็ต่อเมื่อเป็นไปตามเงื่อนไขทั้งหมดต่อไปนี้: ตัวแปรของที่เก็บ `AGENT_EVAL_ENABLED` เป็นค่า `true`คำขอ pull มาจากที่เก็บเดียวกัน ไม่ใช่แบบร่าง และผู้เขียนไม่ใช่ Dependabot คำขอ pull จาก fork และ Dependabot จะไม่ได้รับ secret หรือโทเค็น OIDC จึงไม่สามารถเข้าถึงงานนี้ได้ งานจะทำสิ่งต่อไปนี้:

1. ปรับใช้โค้ดของคำขอ pull เป็นเอเจนต์ **ชั่วคราว** ชื่อว่า `<agent>-pr<number>-<run id>`โดยตั้งชื่อบริการใหม่ในสำเนาของ `azure.yaml`ที่อยู่บน runner คำขอ pull แต่ละรายการจะทดสอบโค้ดของตนเองและไม่แตะต้องเอเจนต์จริง
2. ทดสอบ smoke กับเอเจนต์ชั่วคราว คำขอราคาถูกห้ารายการจะยืนยันว่าการปรับใช้ทำงานได้ก่อนที่การประเมินจะใช้โทเค็นของผู้ตัดสิน
3. ลงทะเบียนการประเมินด้วยชื่อที่ไม่ซ้ำกันสำหรับการเรียกใช้ครั้งนั้น เริ่มการประเมิน แล้วรอ:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. สร้างอาร์ติแฟกต์ **หลักฐาน** ด้วย `evals/evidence.jq`เขียนตารางสรุปลงในงาน และทำให้การตรวจสอบล้มเหลวหากเกณฑ์ประเมินไม่ผ่าน
5. ลบการประเมินและเอเจนต์ชั่วคราวเสมอ แม้จะล้มเหลวหรือถูกยกเลิก:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### วิธีคำนวณอัตราการผ่าน

`--fail-on "pass-rate=0.8"` นำจำนวนแถวที่ผ่านมาหารด้วยจำนวนแถวทั้งหมด แถวที่ล้มเหลว เกิดข้อผิดพลาด หรือถูกข้าม ล้วนถูกนับเป็นผลเสียต่อการเรียกใช้ ดังนั้นแถวที่เสียหนึ่งแถวจึงมีผลเท่ากับคำตอบผิดหนึ่งข้อ

คำจำกัดความใน `evals/azure.eval.yaml` ใช้ตัวประเมิน `builtin.relevance` ในตัว ซึ่งให้คะแนนคำตอบแต่ละข้อจาก 1 ถึง 5 แถวจะผ่านเมื่อคะแนนถึงเกณฑ์ของตัวประเมิน ซึ่งมีค่าเป็น 3 เว้นแต่คุณจะตั้งค่า `initializationParameters.threshold`การทดสอบซ้ำยืนยันว่ามีการใช้เกณฑ์เฉพาะของตัวประเมิน โมเดลผู้ตัดสินมาจาก `MODEL_DEPLOYMENT`ดังนั้นการเรียกใช้จึงไม่ต้องมีการปรับใช้รายการอื่น

มีรายละเอียดสองข้อที่ทำให้การทดสอบซ้ำใช้เวลานาน:

- **แมปการตอบกลับไปยัง `{{sample.output_text}}`.** การแมปเริ่มต้นส่ง `sample.output_items`ซึ่งทำให้เกิดข้อผิดพลาดในแถวที่เอเจนต์เรียกใช้เครื่องมือ MCP ที่โฮสต์อยู่ แถวที่เกิดข้อผิดพลาดจะส่งผลต่ออัตราการผ่าน
- **ใช้ชื่อการประเมิน ไม่ใช่รหัส สำหรับการเรียกใช้ครั้งแรก.** `azd ai eval run start` ต้องการ `--eval <name>` และ `--path`ของ runner ใหม่ `create` จะสร้างกลุ่มการประเมินใหม่เสมอ นั่นคือเหตุผลที่แต่ละการเรียกใช้มีชื่อของตัวเองและลบกลุ่มนั้นทิ้ง

### รหัสออก

Learn ระบุว่าคำสั่งจะออกด้วยรหัส 1 เมื่อคุณภาพไม่ผ่านเกณฑ์และเมื่อเกิดความผิดพลาดในการทำงาน ในการทดสอบซ้ำ azd 1.40.2 กับ `azure.ai.evaluations` 1.0.0-beta.2 ออกด้วยรหัส **2** เมื่อคุณภาพไม่ผ่านเกณฑ์ และรหัส **1** เมื่อเกิดข้อผิดพลาดในการทำงาน เวิร์กโฟลว์ถือว่ารหัสออกที่ไม่ใช่ศูนย์ทุกรหัสเป็นความล้มเหลว จึงไม่ขึ้นอยู่กับความแตกต่างนี้ สคริปต์ของคุณเองก็ควรทำเช่นเดียวกัน

### หลักฐานประกอบด้วยอะไร

ไฟล์ส่งออกดิบมีคำตอบทั้งหมดของเอเจนต์ ลิงก์รายงาน และชื่อผู้ใช้ ดังนั้นเวิร์กโฟลว์จึงไม่เคยอัปโหลดไฟล์นี้ `evals/evidence.jq` คัดลอกเฉพาะรายการที่อนุญาต ได้แก่ การตั้งค่า gate สถานะและจำนวนของการรัน การใช้โทเค็น และสำหรับแต่ละแถว ได้แก่ คำค้นหา เวอร์ชันเอเจนต์ ตัวประเมิน คะแนน เกณฑ์ ป้ายกำกับ และเหตุผลจากผู้ตัดสินที่ตัดให้เหลือ 300 อักขระ เหตุผลอาจยกคำบางคำจากคำตอบมาอ้างอิง จึงควรถือว่าอาร์ติแฟกต์นี้มีข้อมูลละเอียดอ่อน ระบบเก็บไว้ 14 วัน และลบไฟล์ดิบในขั้นตอน cleanup

### เรียกใช้ gate ด้วยตนเอง

ก่อนเชื่อถือ CI ให้เรียกใช้ gate กับเอเจนต์ที่ปรับใช้แล้ว `evals/azure.eval.yaml` เป้าหมาย `dev-onboarding`.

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

นำ `<run-id>` จากเอาต์พุตของ `run start` ส่งรหัสออกของ gate ไปยัง `--arg gate_exit`. `export.json` มีคำตอบทั้งหมดและลิงก์รายงาน จึงถูกยกเว้นจาก Git ด้วย .gitignore ลบออกเมื่อใช้งานเสร็จ ใน PowerShell ให้แทนที่ `"$FOUNDRY_PROJECT_ENDPOINT"` ด้วย `$env:FOUNDRY_PROJECT_ENDPOINT` และใช้ `cd lesson-13-agent-cicd\evals`.

### ทางเลือกอื่น (เบต้า)

Learn ยังอธิบายถึง `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)ซึ่งรับรหัสเอเจนต์เป็น `name:version`และเป็น **เบต้า**, โดยเป็นแท็กที่เปลี่ยนแปลงได้ และบทเรียนนี้ไม่ได้เรียกใช้ หากนำไปใช้ ให้ตรึงไว้กับ commit ที่ผ่านการตรวจสอบแล้วเช่นเดียวกับ action อื่น ๆ ที่นี่

### หมายเหตุเกี่ยวกับ Evals API

OpenAI Python SDK แสดงข้อความแจ้งว่า Evals API ของแพลตฟอร์ม OpenAI เลิกใช้งานแล้ว โดยมีกำหนดปิดให้บริการในวันที่ 30 พฤศจิกายน 2026 การประเมินสำหรับบทเรียนนี้ยังทำงานสำเร็จเมื่อวันที่ 10 ธันวาคม 2026 และหน้า Learn สำหรับ `azd ai eval` และ GitHub Action ซึ่งตรวจสอบในวันนั้น ไม่ได้กล่าวถึงการเลิกใช้งาน บทเรียนนี้ใช้ `azd ai eval`ซึ่งเป็นแนวทางที่ Learn ระบุไว้สำหรับ pipeline โปรดอ่านหน้า Learn อีกครั้งใน [แหล่งข้อมูล](#sources) ก่อนนำไปใช้ต่อ และคอยติดตามการเปลี่ยนแปลง

## การป้องกันสาขา

ป้องกัน `main` ใน **การตั้งค่า** > **สาขา** (หรือ ruleset):

- กำหนดให้ต้องมี pull request ก่อนผสาน และกำหนดให้ Code Owners อนุมัติ เพิ่มรายการ `CODEOWNERS` สำหรับ `.github/workflows/` เพื่อให้การเปลี่ยนแปลงเวิร์กโฟลว์ต้องได้รับการตรวจสอบจากผู้ดูแล pipeline
- กำหนดให้ต้องผ่านการตรวจสอบสถานะ **การตรวจสอบแบบออฟไลน์** และ **ประเมินเอเจนต์ของ pull request**.
- กำหนดให้สาขาต้องเป็นปัจจุบันก่อนผสาน
- บล็อกการ force push และการลบ

งานที่ต้องผ่านซึ่งมีสถานะ **ข้าม** จะแสดงสถานะ `Success` และไม่ขัดขวางการผสาน นี่คือสาเหตุที่ pull request จาก fork, pull request ฉบับร่าง และกรณีที่ไม่ได้ตั้งค่า `AGENT_EVAL_ENABLED` ผ่าน live gate ได้ สำหรับการมีส่วนร่วมจาก fork ให้ตรวจสอบการเปลี่ยนแปลง แล้วส่งสาขาไปยัง repository ของคุณ เพื่อให้ pull request มาจาก repository เดียวกันและเรียกใช้ gate ได้ ให้ถือว่าการไม่มี `AGENT_EVAL_ENABLED` หมายถึงปิด gate อยู่ ไม่ใช่ผ่าน gate แล้ว

## การควบคุมค่าใช้จ่าย

| กลไก | วิธีที่เทมเพลตใช้ |
| --- | --- |
| ตัวกรองเส้นทาง | เวิร์กโฟลว์ทั้งสองจะทำงานเฉพาะเมื่อมีการเปลี่ยนแปลงเอเจนต์ การประเมิน กรณีทดสอบแบบ smoke หรือไฟล์เวิร์กโฟลว์ |
| การทำงานพร้อมกัน | การประเมินจะยกเลิกการรันเก่าของ pull request เดียวกัน ส่วนงาน deploy จะเข้าคิวแทน เพื่อไม่ให้การ deploy ถูกตัดกลางคัน |
| กฎการข้าม | pull request ฉบับร่าง, pull request จาก fork และ pull request ของ Dependabot จะไม่เริ่มงาน live |
| สวิตช์ | งาน live จะยังปิดอยู่จนกว่า `AGENT_EVAL_ENABLED` จะเป็น `true`. |
| ขีดจำกัดจำนวนแถว | `MAX_ROWS` (25) ทำให้งานออฟไลน์ล้มเหลวก่อนใช้โทเค็นใด ๆ |
| ชุดข้อมูลขนาดเล็ก | การประเมินห้าแถวใช้โทเค็นของผู้ตัดสินประมาณ 10,000 ถึง 12,000 โทเค็น และใช้เวลา 50 ถึง 75 วินาที |

การเรียกผู้ตัดสินจะนับรวมในโควตาโทเค็นต่อนาทีของ deployment ดังนั้น pull request สองรายการที่ประเมินพร้อมกันอาจได้รับ HTTP 429 เมื่อใช้ deployment ขนาดเล็ก หากเกิดเหตุการณ์นี้ ให้ใช้ deployment แยกสำหรับ CI หาก runner หยุดทำงานก่อนถึงขั้นตอน cleanup เอเจนต์และการประเมินชั่วคราวจะยังค้างอยู่ คอยตรวจและเก็บกวาดรายการที่เหลือเป็นครั้งคราว: เอเจนต์มีชื่อว่า `<agent>-pr<number>-<run id>`ส่วนการประเมินมีชื่อว่า `pr<number>-<run id>-<attempt>`การลบการประเมินไม่ได้ลบชุดข้อมูลที่อ่านไปด้วย: หลังเรียกใช้คำสั่งของบทเรียนนี้ซ้ำ ชุดข้อมูลที่ชื่อ `eval-data-<timestamp>` ซึ่งมีแถวตรงกับ `evals/dataset.jsonl` ยังคงอยู่ในโปรเจกต์ จึงควรเก็บกวาดรายการเหล่านั้นด้วย (ดู [การล้างข้อมูล](#clean-up))อย่าตั้งเวลาให้ gate ของ pull request ทำงานซ้ำ การประเมิน production อย่างต่อเนื่องคือ [บทเรียนที่ 12](../lesson-12-production-monitoring/README.md).

## ย้อนกลับ

`rollback.md` คือคู่มือปฏิบัติการฉบับย่อ: การย้อนกลับเป็นการเปลี่ยนเส้นทาง ไม่ใช่การ deploy ใหม่ กำหนด endpoint ให้ชี้ไปยังเวอร์ชันล่าสุดที่ยังใช้งานได้ด้วย `azd ai agent endpoint update`แล้วตรวจสอบว่าเวอร์ชันใดเป็นผู้ตอบ อย่ารีบลบเวอร์ชันที่มีปัญหา Learn ระบุชัดเจนว่าการลบไม่ใช่การย้อนกลับ

## เสริมความปลอดภัยให้ pipeline

| แนวปฏิบัติ | เหตุผล |
| --- | --- |
| ตรึง action ทุกตัวด้วย commit SHA แบบเต็ม พร้อมระบุเวอร์ชันไว้ในคอมเมนต์ท้ายบรรทัด | แท็กเปลี่ยนแปลงได้ หากแท็กถูกโจมตี ก็จะทำงานใน pipeline พร้อมสิทธิ์ของคุณ |
| ให้ Dependabot อัปเดตค่าที่ตรึงไว้ | ดูตัวอย่างด้านล่าง ซึ่งจะอัปเดต SHA และคอมเมนต์พร้อมกัน |
| เปิดใช้นโยบาย repository ที่กำหนดให้ action ใช้ commit SHA แบบเต็ม | แพลตฟอร์มจะปฏิเสธ action ที่ไม่ได้ตรึงไว้ แทนที่จะต้องพึ่งการตรวจสอบ |
| `permissions: {}` ที่ระดับบนสุด แล้วกำหนดเพิ่มเติมในแต่ละงาน | งานจะไม่ได้รับสิ่งใดที่ไม่ได้ร้องขอ `id-token: write` ปรากฏเฉพาะในงานที่ลงชื่อเข้าใช้ Azure |
| `persist-credentials: false` ในขั้นตอน checkout | โทเค็นของงานจะไม่ถูกทิ้งไว้ใน repository ที่ checkout มา |
| ห้ามใช้ `pull_request_target` กับโค้ดจาก pull request | เพราะจะทำงานพร้อม secrets เทมเพลตเหล่านี้ใช้ `pull_request`. |
| ห้ามใส่ `${{ github.event.* }}` เป็นข้อความภายใน `run:` | ชื่อเรื่องและชื่อสาขาที่ไม่ผ่านการตรวจสอบอาจกลายเป็นโค้ด shell ให้ส่งค่าผ่าน `env:`. |
| อย่าพิมพ์ `azd env get-values` หรือ `azd ai agent show` เอาต์พุตดิบ | เนื่องจากมีรหัสและ endpoint ให้พิมพ์เฉพาะสองฟิลด์ที่ต้องใช้ |
| เก็บรหัสไม่ให้ปรากฏในบล็อก `env:` ของขั้นตอนที่คุณซ่อนไม่ได้ | GitHub จะแสดงค่า `env:` ของขั้นตอนที่ด้านบนของบันทึก ดังนั้นเทมเพลตจึงส่งรหัสการรันผ่านไฟล์ใน `$RUNNER_TEMP`. |
| ตรวจสอบการเปลี่ยนแปลงของ `.github/workflows/` ผ่าน Code Owners | pull request จาก repository เดียวกันสามารถแก้ไขเวิร์กโฟลว์ที่เข้าถึง Azure ได้ การอนุมัติของ `evaluation` สภาพแวดล้อมเป็นมาตรการควบคุมชั้นที่สอง |

Dependabot อ่านเฉพาะเวิร์กโฟลว์ภายใต้ `.github/workflows/`ดังนั้นให้คัดลอกเทมเพลตก่อน บันทึกสิ่งนี้เป็น `.github/dependabot.yml`:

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
| `azure/login` ล้มเหลวพร้อมข้อความ `AADSTS70021`ไม่มีระเบียนข้อมูลประจำตัวแบบ federated ที่ตรงกัน | subject ของ OIDC ในงานไม่มี federated credential งานที่ใช้ `environment:` จะใช้ subject ของ environment และ `azd pipeline config` จะไม่สร้าง subject เหล่านั้น | เพิ่ม credential สำหรับ `repo:<owner>/<repo>:environment:<name>` ([ขั้นตอนที่ 3](#add-the-environment-credentials)). |
| `azure/login` ไม่สามารถรับ ID token ได้ | งานไม่มีสิทธิ์ `id-token: write`. | เพิ่มสิทธิ์เฉพาะให้กับงานนั้นเท่านั้น |
| `azd deploy` หรือ `azd ai agent delete` ล้มเหลวพร้อมข้อผิดพลาดด้านการอนุญาต (โดยทั่วไปคือ HTTP 403) | ข้อมูลประจำตัวไม่มีบทบาท Foundry User หรือ Contributor ในโปรเจกต์ | กำหนดบทบาททั้งสองในระดับโปรเจกต์ |
| `azd ai agent show` ล้มเหลวกับสภาพแวดล้อม azd ใหม่ | `show` อ่านค่าที่ `azd deploy` เขียนลงในสภาพแวดล้อม azd และ runner ใหม่ยังไม่มีค่าเหล่านั้น | เรียกใช้ `show` หลังจาก `azd deploy` ภายในงานเดียวกัน `azd ai agent endpoint show` ทำงานได้กับสภาพแวดล้อมใหม่ |
| `azd ai agent doctor` (โดยไม่มี `--local-only`) ล้มเหลวเมื่อ **เอเจนต์ที่โฮสต์ทำงานอยู่** | ยังไม่ได้ deploy เอเจนต์ไปยังโปรเจกต์นั้น | เรียกใช้ `azd deploy`ส่วน pipeline ใช้เฉพาะ `--local-only` ก่อน deploy |
| “หยุดหากมี commit ใหม่เข้ามา” | คุณอนุมัติหรือเรียกใช้การรันเก่าซ้ำ | อนุมัติการรันล่าสุด การย้อนกลับคือการตรึงค่าใหม่ ไม่ใช่การรันซ้ำ ([rollback.md](rollback.md)). |
| กรณีทดสอบแบบ smoke ล้มเหลวที่ `contains_any` | อาจเป็นการถดถอยจริง หรือถ้อยคำเปลี่ยนไป | อ่านคำตอบในบันทึกงาน แล้วเรียกใช้กรณีเดียวกันจากแล็ปท็อปของคุณ ([ขั้นตอนที่ 2](#step-2-replay-the-smoke-cases))จากนั้นแก้ไขคำสั่งหรือขยายคำที่ยอมรับ |
| การประเมินมี `errored` แถว | การจับคู่คำตอบเริ่มต้นทำให้เกิดข้อผิดพลาดกับแถวการเรียกใช้เครื่องมือ | จับคู่ `response` กับ `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` ล้มเหลว | การรันครั้งแรกต้องใช้ชื่อการประเมินและ `--path`. | ส่งชื่อไปด้วยตามที่เวิร์กโฟลว์ทำ |
| ขั้นตอน gate ออกจากการทำงานด้วยรหัส 2 | เกิดการละเมิดคุณภาพ (ดู [รหัสออก](#exit-codes)). | อ่านตารางสรุปงาน แล้วแก้ไขเอเจนต์หรือเกณฑ์ |
| `azd ai eval` แสดงคำเตือนว่าอ่านสถานะส่วนขยายไม่ได้ | `delete` ทำงานนอกโปรเจกต์ azd คำเตือนนี้ไม่มีผลเสีย | เพิกเฉยต่อคำเตือน ตรวจสอบว่าการประเมินถูกลบแล้ว |
| การประเมินได้รับ HTTP 429 | โควตาของ deployment สำหรับผู้ตัดสินหมดแล้ว | รอแล้วเรียกใช้ซ้ำ เพิ่มโควตา หรือใช้ deployment แยกสำหรับ CI |
| “ไม่มีการทดสอบ/test_*.py” error | เอเจนต์ไม่มี unit test | เพิ่มการทดสอบ หาก pipeline ไม่มีการทดสอบ ก็ไม่มีอะไรให้ gate |
| เอเจนต์ที่ยังค้างชื่อ `<agent>-pr<number>-<run id>` | ขั้นตอน cleanup ไม่ได้ทำงาน | ลบรายการเหล่านั้นใน Foundry portal |

## ล้างข้อมูล

หากคุณสร้าง pipeline จริงเพื่อฝึกฝน ให้ลบสิ่งที่สร้างขึ้นออก:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

คำสั่งแรกจะลบเอเจนต์ที่ `dev-onboarding` service ใน `azure.yaml` อธิบายไว้ พร้อมทุกเวอร์ชัน ให้เรียกใช้จากโฟลเดอร์เอเจนต์: azd ค้นหาชื่อ service ใน `azure.yaml`ดังนั้นหากชื่อเอเจนต์ต่างจากชื่อ service ระบบจะปฏิเสธ เพิ่ม `--version <number>` เพื่อลบเวอร์ชันเดียว `azd ai eval delete` จะลบการประเมินและการรันของการประเมิน แต่ไม่ลบชุดข้อมูลที่อ่านไป ชุดข้อมูลที่ชื่อ `eval-data-<timestamp>` ซึ่งแถวตรงกับ `evals/dataset.jsonl` จะยังอยู่ในโปรเจกต์ ดังนั้นให้แสดงรายการและลบออกด้วย คำสั่งชุดข้อมูลมาจากส่วนขยายเบต้าแยกต่างหาก `azure.ai.dataset` และ [บทเรียนที่ 9](../lesson-9-agent-optimizer/README.md#clean-up) แสดงวิธีติดตั้ง ส่วนคำสั่ง และเหตุผลที่ควรตรวจสอบแถวของชุดข้อมูลก่อนลบโดยใช้คำนำหน้าชื่อ จากนั้นลบ environment ใน **การตั้งค่า** > **สภาพแวดล้อม** และตัวแปร `AGENT_EVAL_ENABLED` แล้วลบเวิร์กโฟลว์ที่คัดลอกมา การลบ app registration จะลบ federated credential ของแอปนั้นด้วย

## สิ่งที่ผ่านการตรวจสอบ

ตรวจสอบเมื่อวันที่ 10 ธันวาคม 2026 ด้วย azd 1.40.2, `azure.ai.agents` 1.3.1 และ `azure.ai.evaluations` 1.0.0-beta.2 (**เบต้า**).

**เรียกใช้จริง** กับโปรเจกต์ Microsoft Foundry ชั่วคราว โดยเรียกใช้คำสั่งที่เวิร์กโฟลว์ใช้ด้วยตนเองโดยใช้ข้อมูลประจำตัวของนักพัฒนา:

- นำบทเรียนที่ 4 มาใช้ `azure.yaml` ในโฟลเดอร์ scratch ด้วย `azd ai agent init --template`จากนั้น `azd deploy --no-prompt`.
- กรณีทดสอบแบบ smoke ทั้งห้ากรณี (ผ่าน 5 จาก 5 รายการ)ทั้งผ่านสคริปต์ runner ใน [ขั้นตอนที่ 2](#step-2-replay-the-smoke-cases) และคำขอแบบธรรมดาใน [`rollback.md`](rollback.md)ทั้งใน bash และ PowerShell
- การตรึง endpoint ไว้กับเวอร์ชันหนึ่ง การ deploy เวอร์ชันใหม่ การเลื่อนระดับ การตรวจสอบเวอร์ชันที่ให้บริการผ่าน `agent_reference.version`การย้อนกลับ และ `azd ai agent delete --version`.
- การเปลี่ยนแปลง `.agentignore` โดยใช้ `.agentignore`, `azd package` ของบทเรียนที่ 4 เอง ซึ่งใส่ `azure.yaml` ไว้ในแพ็กเกจโค้ด เมื่อ `azure.yaml` ถูกยกเว้น การเปลี่ยนตัวเลือกเวอร์ชันและเรียกใช้ `azd deploy --no-prompt` อีกครั้งจะไม่สร้างเวอร์ชันใหม่
- gate การประเมิน: `create`, `run start`, `run show --wait --fail-on`, `run output export`และ `delete`รวมถึงตัวกรองหลักฐาน เกณฑ์แยกตามผู้ประเมิน และรหัสออก
- โฟลว์ที่สร้างเอเจนต์ชั่วคราวต่อ pull request พร้อม cleanup
- `azd ai agent doctor --local-only` (ผ่าน 7 รายการ ไม่ผ่าน 0 รายการ ข้าม 8 รายการ).

**ตรวจสอบแบบออฟไลน์แล้ว:** `tests/test_agent_cicd.py` แยกวิเคราะห์เวิร์กโฟลว์ทั้งสองรายการ และตรวจสอบ pins, สิทธิ์, ทริกเกอร์, กรณีทดสอบเบื้องต้น, ไฟล์การประเมิน, ตัวกรองหลักฐาน และคำสั่งกับแฟล็กใน README `actionlint` 1.7.12 โดย ShellCheck ไม่รายงานปัญหาใด ๆ สำหรับเทมเพลตทั้งสองรายการ

**ไม่ได้รัน:**

- การรันเวิร์กโฟลว์บน GitHub-hosted ซึ่งยังไม่ได้ทดสอบการอนุมัติสภาพแวดล้อม การลงชื่อเข้าใช้ OIDC จาก runner พฤติกรรมการทำงานพร้อมกันขณะงานรอการอนุมัติ และการอัปโหลดอาร์ติแฟกต์
- `azd pipeline config` และ `az ad app federated-credential create`. คำอธิบายของรายการเหล่านี้มาจากข้อความช่วยเหลือและซอร์สโค้ดของ azd
- ส่วน `microsoft/ai-agent-evals` Action
- ชุดบทบาท Azure ขั้นต่ำ การทดสอบซ้ำใช้ข้อมูลประจำตัวของนักพัฒนา
- การลบเอเจนต์จะลบข้อมูลประจำตัวเอเจนต์ Entra ของเอเจนต์นั้นด้วยหรือไม่
- โปรเจกต์ staging และ production แยกจากกัน การทดสอบซ้ำใช้โปรเจกต์เดียวสำหรับทั้งสองขั้นตอน

## แหล่งที่มา

- [ตั้งค่า CI/CD สำหรับเอเจนต์ที่โฮสต์ด้วย Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (พรีวิว)
- [ตั้งค่า CI/CD สำหรับเอเจนต์ที่โฮสต์](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [วิธีเรียกใช้การประเมินใน GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (พรีวิว)
- [เรียกใช้การประเมินเอเจนต์ด้วย CLI ของ azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (พรีวิว)
- [ภาพรวมส่วนขยายการประเมินของ Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [เลื่อนระดับเอเจนต์ที่โฮสต์ไปยัง production ด้วย Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [จัดการเอเจนต์ที่โฮสต์](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [วงจรการพัฒนาเอเจนต์ใน Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [เอเจนต์ที่โฮสต์ใน Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [กำหนดการยุติการให้บริการโมเดล](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [ตรวจสอบสิทธิ์กับ Azure จาก GitHub Actions ด้วย OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [สำรวจการรองรับ CI ของ Azure Developer CLI/ไปป์ไลน์ CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [บันทึกประจำรุ่น azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [เกี่ยวกับการเสริมความปลอดภัยด้วย OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [จัดการสภาพแวดล้อมสำหรับการปรับใช้](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [ข้อมูลอ้างอิงการใช้งานอย่างปลอดภัย](https://docs.github.com/en/actions/reference/security/secure-use)
- [ดูแลให้ actions ของคุณเป็นเวอร์ชันล่าสุดด้วย Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [ใช้เงื่อนไขเพื่อควบคุมการทำงานของงาน](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) และ [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## ขั้นตอนถัดไป

- ติดตามเอเจนต์หลังการเผยแพร่: [บทเรียนที่ 12: การติดตามตรวจสอบ production](../lesson-12-production-monitoring/README.md).
- ปรับปรุงเอเจนต์จาก trace ก่อนการเผยแพร่ครั้งถัดไป: [บทเรียนที่ 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- เรียกใช้งานที่กำหนดเวลาไว้กับเอเจนต์ของคุณ: [บทเรียนที่ 10: กิจวัตร](../lesson-10-routines/README.md).
- เพิ่มหน่วยความจำและทักษะให้เอเจนต์: [บทเรียนที่ 14: หน่วยความจำและทักษะ](../lesson-14-memory-and-skills/README.md).
- ทบทวนการปรับใช้อีกครั้ง: [บทเรียนที่ 4](../lesson-4-agentdeployment/README.md) และ [บทเรียนที่ 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->