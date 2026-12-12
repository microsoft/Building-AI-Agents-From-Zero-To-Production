# บทเรียน 8: โฮสต์เอเจนต์บนคลัสเตอร์ AKS ของคุณเอง (พรีวิว)

ใน [บทเรียนที่ 4](../lesson-4-agentdeployment/README.md) คุณได้ปรับใช้เอเจนต์ที่โฮสต์ไว้ และ Microsoft
Foundry เป็นผู้เรียกใช้งานให้ ใน [บทเรียนที่ 5](../lesson-5-hosted-agents-production/README.md) คุณ
ได้เรียนรู้วิธีควบคุมดูแลเอเจนต์ สำหรับหลายทีม นั่นคือจุดที่เหมาะสมที่จะหยุด

บางองค์กรมีข้อกำหนดเพิ่มเติมอีกข้อหนึ่ง: **เวิร์กโหลดของเอเจนต์ต้องทำงานภายในขอบเขต
Kubernetes ที่องค์กรใช้งานอยู่แล้ว**, พร้อมเครือข่าย นโยบาย การตรวจสอบ และ
การวางแผนความจุของตนเอง ฟีเจอร์ **เอเจนต์ที่โฮสต์โดย Foundry บนคลัสเตอร์ AKS ของคุณเอง** หรือเรียกอีกอย่างว่า
**นำ AKS ของคุณเองมาใช้ (BYO AKS)**, ออกแบบมาสำหรับกรณีนี้ เอเจนต์ของคุณทำงานบนคลัสเตอร์
Azure Kubernetes Service (AKS) ที่คุณเป็นเจ้าของ และ **Foundry Agent Service ยังคงเป็นที่ที่คุณใช้
ปรับใช้ กำหนดเวอร์ชัน และเรียกใช้งานเอเจนต์**.

> **พรีวิว.** ฟีเจอร์เอเจนต์ที่โฮสต์บนคลัสเตอร์ AKS ของคุณเองอยู่ในช่วง **พรีวิวสาธารณะ**. ข้อกำหนด
> [การใช้งานเพิ่มเติมสำหรับ Microsoft Azure รุ่นพรีวิว](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> มีผลบังคับใช้ ชุดฟีเจอร์อาจเปลี่ยนแปลงได้ และตัวอย่างของ Microsoft เองก็ระบุว่าเป็น *ไม่ใช่* แม่แบบที่พร้อมสำหรับ
> ใช้งานจริง นอกจากนี้ยังต้องใช้การสมัครใช้งานและภูมิภาคที่เปิดใช้งาน
> พรีวิว โหนด AKS การปรับใช้โมเดล รีจิสทรีคอนเทนเนอร์ ที่เก็บข้อมูล และข้อมูลเทเลเมทรี ล้วนมีค่าใช้จ่าย
> **ใน Azure**.

> **สิ่งที่ผ่านการตรวจสอบในที่เก็บนี้.** เครื่องมือ preflight เอเจนต์ตัวอย่าง
> แมนิเฟสต์ และการทดสอบในบทเรียนนี้ครอบคลุมด้วยการตรวจสอบ CI แบบออฟไลน์โดยไม่ต้องใช้บัญชี Azure
> แสดงผล HTTP 200 และการตรวจสอบสถานะของ Docker `/readiness` ผ่านแล้ว เวิร์กโฟลว์ที่โฮสต์บน GitHub ยังไม่ได้ทำงาน ขั้นตอน
> การจัดเตรียม การปรับใช้ และการตรวจสอบคลัสเตอร์เป็นไปตาม Microsoft Learn และ
> ตัวอย่างอย่างเป็นทางการ แต่หลักสูตรนี้ยัง
> ไม่ได้เรียกใช้ขั้นตอนเหล่านั้นตั้งแต่ต้นจนจบ **โดยขั้นตอนเหล่านี้ต้องใช้การสมัครใช้งานที่เปิดใช้งานพรีวิว**: และโหนด AKS ที่มีค่าใช้จ่าย โดยเฉพาะอย่างยิ่ง
> การปรับใช้ด้วย `gpt-5.1` เป็นตัวเลือกของหลักสูตรนี้ ส่วนตัวอย่างอย่างเป็นทางการใช้
> `FoundryChatClient` ตรวจสอบ `gpt-oss-120b`เพื่อดูสถานะปัจจุบันก่อนวางแผนโดยอิงจากฟีเจอร์ดังกล่าว
> [บทความเกี่ยวกับความพร้อมใช้งานของฟีเจอร์](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> ก่อนวางแผนโดยอิงจากฟีเจอร์ดังกล่าว

## วัตถุประสงค์การเรียนรู้

เมื่อจบบทเรียนนี้ คุณจะสามารถ:

- ตัดสินใจได้ว่าเมื่อใดควรโฮสต์เอเจนต์บน **คลัสเตอร์ AKS ของคุณเอง** แทนการใช้โฮสติ้งที่ Foundry จัดการ
- อธิบายได้ว่า **ใครเป็นผู้ดูแลส่วนใดบ้าง** (Foundry คุณ และ Azure) และมี **ข้อมูลประจำตัว** ใดเกี่ยวข้องบ้าง
- แจกแจง **ข้อจำกัด** ของพรีวิวที่ส่งผลต่อการออกแบบก่อนเริ่มสร้าง
- **ตรวจสอบคลัสเตอร์ AKS** ตามข้อกำหนดที่ระบุไว้โดยใช้เครื่องมือ preflight ที่เรียกใช้งานได้
- อ่าน `azure.yaml` ที่เชื่อมต่อโปรเจ็กต์ Foundry กับคลัสเตอร์และปรับใช้ **คอนเทนเนอร์**
  เอเจนต์ที่โฮสต์ไว้
- ปรับใช้ เรียกใช้งาน และตรวจสอบเอเจนต์ พร้อมทำความเข้าใจว่าส่วนใดบ้างที่คุณต้องตรวจสอบเอง

---

## ข้อกำหนดเบื้องต้น

1. เรียนจบ [บทเรียนที่ 4](../lesson-4-agentdeployment/README.md) (คุณจะทราบว่าเอเจนต์ที่โฮสต์ไว้คืออะไร)
   และอ่าน [บทเรียนที่ 5](../lesson-5-hosted-agents-production/README.md).
2. การสมัครใช้งานและภูมิภาคของ Azure **ที่เปิดใช้งานพรีวิว BYO AKS**. เพื่อให้ Foundry สร้าง
   ข้อมูลประจำตัวสนับสนุนและการกำหนดบทบาท บัญชีของคุณต้องมีสิทธิ์ **Owner**, หรือ
   **Contributor** และ **Role Based Access Control Administrator**, ในการสมัครใช้งาน
   ผู้ดูแลระบบสามารถจัดเตรียมสิ่งเหล่านี้ไว้ล่วงหน้าได้ด้วยตนเอง ดูที่
   [การเตรียมทรัพยากรด้วยตนเอง](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. โควตาสำหรับการปรับใช้ `gpt-5.1` Global Standard และสำหรับกลุ่มโหนดเอเจนต์ AKS
4. เครื่องมือภายในเครื่อง: Azure CLI, **Azure Developer CLI (`azd`) เวอร์ชัน 1.27.1 ขึ้นไป**, Python 3.13,
   `kubectl` และ Azure `kubelogin`.
5. ส่วนขยายที่พรีวิวนี้ใช้:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

สำหรับส่วนต่าง ๆ ในบทเรียนนี้ที่ทำงานแบบออฟไลน์ (เครื่องมือ preflight และการทดสอบ) คุณต้องใช้เพียง
ส่วนที่ต้องใช้จากโฟลเดอร์รากของที่เก็บ (`python -m pip install -r requirements.txt`).

---

## 1. เหตุใดจึงควรโฮสต์เอเจนต์บนคลัสเตอร์ AKS ของคุณเอง

ลองคิดว่าเป็นการเลือก **ตำแหน่งที่โฮสต์การประมวลผล**. โค้ดเอเจนต์ โปรโตคอล Responses และ
วิธีเรียกใช้งานเอเจนต์ยังคงเหมือนเดิม เปลี่ยนเพียงผู้เป็นเจ้าของเครื่องที่อยู่เบื้องหลังเท่านั้น

| เลือก... | เมื่อใด |
|---|---|
| **โฮสติ้งที่ Foundry จัดการ** (บทเรียนที่ 4 และ 5) | คุณต้องการลดภาระการดำเนินงานให้เหลือน้อยที่สุด Microsoft จะเรียกใช้โครงสร้างพื้นฐานโฮสติ้งให้ นี่คือตัวเลือกเริ่มต้นและมีฟีเจอร์ครบถ้วนที่สุด |
| **คลัสเตอร์ AKS ของคุณเอง** (บทเรียนนี้) | นโยบายกำหนดให้เวิร์กโหลดทำงานภายในขอบเขต Kubernetes ของคุณ คุณมีแนวทางการกำกับดูแล AKS เครือข่าย การตรวจสอบ และการวางแผนความจุอยู่แล้ว หรือคุณต้องการจัดการเครือข่าย ข้อมูลประจำตัว ที่เก็บข้อมูล และรีจิสทรีสำหรับการประมวลผลของเอเจนต์ด้วยตนเอง |

ความรับผิดชอบเป็นแบบ **ร่วมกัน**:

| Microsoft จัดการ | คุณจัดการ |
|---|---|
| Foundry Agent Service และ API ของบริการ | คลัสเตอร์ AKS กลุ่มโหนด เวอร์ชัน Kubernetes และอิมเมจโหนด |
| การปรับใช้และอัปเดตคอมโพเนนต์ Foundry ที่ติดตั้งในคลัสเตอร์ของคุณ | เครือข่ายเสมือน DNS เส้นทาง ไฟร์วอลล์ และจุดสิ้นสุดส่วนตัว |
| การจัดการประสานงานเอเจนต์และการกำหนดเส้นทางการเรียกใช้งานที่ผ่านการรับรองความถูกต้อง | ข้อมูลประจำตัวที่มีการจัดการ การกำหนดบทบาท ที่เก็บข้อมูล และ Azure Container Registry |
| สถานะความสมบูรณ์ของบริการ Foundry | โค้ดเอเจนต์ อิมเมจคอนเทนเนอร์ ความจุของคลัสเตอร์ และการตรวจสอบของคุณเอง |

> **ประเด็นสำคัญ:** BYO AKS โอน **การดำเนินงาน** มาให้คุณ หากไม่มีใครในทีมต้องการติดตั้งแพตช์ให้อิมเมจ
> โหนดและปรับขนาดกลุ่มโหนด ให้ใช้โฮสติ้งที่ Foundry จัดการต่อไป

---

## 2. วิธีการทำงาน

Foundry ยังคงเป็น **จุดเชื่อมต่อบริการ**. เอเจนต์ทำงานเป็นเวิร์กโหลด Kubernetes ใน
กลุ่มโหนดเฉพาะที่แยกอย่างปลอดภัยภายในคลัสเตอร์ของคุณ คอมโพเนนต์ที่ติดตั้งโดย Foundry (ซึ่งเป็นส่วนขยาย AKS)
จะแปลงการปรับใช้เอเจนต์เป็นทรัพยากร Kubernetes และกำหนดเส้นทางคำขอไปยังทรัพยากรเหล่านั้น

```mermaid
flowchart LR
    Client[Your app or azd] -->|invoke| FAS[Foundry Agent Service]
    subgraph YOURS["Your Azure subscription"]
        subgraph AKS["Your AKS cluster"]
            Router[foundry-router]
            Pool["Agent node pool<br/>(Kata sandbox)"]
        end
        ACR[(Container Registry)]
        Store[(Session snapshot storage)]
        Model[(Model deployment)]
    end
    FAS -->|authenticated request| Router --> Pool
    Pool -->|workload identity| Model
    Pool --> Store
    ACR -->|kubelet pulls image| Pool
```

ข้อมูลประจำตัวห้ารายการช่วยแยกความรับผิดชอบให้ชัดเจน การรู้ว่าแต่ละรายการคืออะไรช่วยประหยัดเวลาหลายชั่วโมงในการ
แก้ไขข้อบกพร่อง:

| ข้อมูลประจำตัว | วัตถุประสงค์ |
|---|---|
| **คุณ (ผู้ปฏิบัติงาน)** | สร้างการกำหนดค่าโฮสติ้งและปรับใช้เอเจนต์ ไม่ได้ใช้โดยเอเจนต์ที่กำลังทำงาน |
| **ข้อมูลประจำตัวที่มีการจัดการสำหรับโฮสติ้ง** | Foundry ใช้ข้อมูลนี้เพื่อติดตั้งและจัดการคอมโพเนนต์ Foundry ในคลัสเตอร์ของคุณ |
| **ข้อมูลประจำตัวที่มีการจัดการสำหรับเวิร์กโหลด** | เวิร์กโหลดของเอเจนต์ใช้ข้อมูลนี้เพื่อเข้าถึงที่เก็บข้อมูลสแนปช็อตเซสชัน |
| **ข้อมูลประจำตัว kubelet ของ AKS** | ใช้รับรองความถูกต้องให้โหนดเมื่อดึงอิมเมจเอเจนต์ของคุณจาก Azure Container Registry คอนเทนเนอร์เอเจนต์ไม่ได้ดึงอิมเมจของตัวเอง |
| **ข้อมูลประจำตัวของอินสแตนซ์เอเจนต์** | ข้อมูลประจำตัวของเอเจนต์ที่ปรับใช้ ซึ่งจำเป็นต้องมีสิทธิ์เข้าถึง **โมเดลของคุณ**. |

เซสชันของเอเจนต์จะถูกระงับและเรียกคืนโดยการเก็บถาวรโฮมไดเรกทอรีของแต่ละเซสชันไว้ใน
บัญชีที่เก็บข้อมูล **ที่คุณเป็นเจ้าของ**. Microsoft จัดการเนื้อหาในนั้น ซึ่งอาจมีการเปลี่ยนแปลงหรือลบได้
โดยไม่ต้องแจ้งให้ทราบ ให้ถือว่านี่เป็นสถานะของแพลตฟอร์ม ไม่ใช่ที่เก็บข้อมูลของคุณเอง

อ่าน [บทความสถาปัตยกรรมฉบับเต็ม](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
เกี่ยวกับโฟลว์เครือข่าย TLS ภายใน และการจัดการใบรับรอง

---

## 3. ตรวจสอบข้อจำกัดก่อนเริ่มสร้าง

ฟีเจอร์เอเจนต์ที่โฮสต์ไว้หลายอย่างทำงานเหมือนกันในตัวเลือกโฮสติ้งทั้งสองแบบ แต่ไม่ใช่ทั้งหมด วางแผน
โดยคำนึงถึงความแตกต่างเหล่านี้ (สถานะ ณ พรีวิวเดือนธันวาคม 2026 โปรดตรวจสอบ
[บทความเกี่ยวกับความพร้อมใช้งานของฟีเจอร์](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**ฟีเจอร์ที่ไม่รองรับในพรีวิว:**

- **การปรับใช้จากซอร์สโค้ด.** ของบทเรียนที่ 4 `azure.yaml` ใช้ `codeConfiguration`บน AKS คุณ
  ต้องระบุ **อิมเมจคอนเทนเนอร์** แทน นี่จึงเป็นเหตุผลที่บทเรียนนี้มี
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- การเผยแพร่โดยตรงไปยัง Microsoft 365 Copilot และ Teams
- คำสั่งประมวลผลเซสชันและพอร์ตเซสชันที่เปิดให้ใช้งาน
- การกำกับดูแล Azure Policy สำหรับการรับส่งข้อมูลขาออก สแนปช็อตหน่วยความจำตอนเริ่มต้น และแค็ตตาล็อกทักษะส่วนตัว
- ชุดเครื่องมือ **Microsoft Copilot**. เป็นรันไทม์สำหรับเอเจนต์พรอมป์ต์ (ดู
  [บทเรียนที่ 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ดังนั้นจึงไม่เกี่ยวข้องกับที่นี่

**ใช้งานได้ โดยมีข้อแตกต่าง:**

- จำนวนเซสชันที่ทำงานพร้อมกันขึ้นอยู่กับ **ความจุของกลุ่มโหนด**, ไม่ใช่ข้อจำกัดตายตัวของแพลตฟอร์ม
- ใช้นโยบายการรับส่งข้อมูลเครือข่ายขาออกได้ ยกเว้นส่วนหัวที่อิงกับข้อมูลลับ
- Terraform ใช้งานได้ในรูปแบบ **แบบสแตนด์อโลน** แต่ไม่ผ่าน `azd`.
- รีจิสทรีของบุคคลที่สาม (JFrog, Harbor) ใช้งานได้ผ่านผู้ให้บริการข้อมูลรับรอง Kubernetes ที่คุณ
  ติดตั้งบนโหนด

**ปัญหาที่ทราบ:** ใน Japan West, Poland Central, Switzerland West, UK West และ West Central US
การรับส่งข้อมูลจาก Foundry ไปยังคลัสเตอร์ของคุณใช้เครือข่าย **สาธารณะ** แม้จะใช้เครือข่ายเสมือน
แบบกำหนดเองก็ตาม

---

## 4. ขั้นตอนที่ 1: ตรวจสอบคลัสเตอร์ของคุณ

คลัสเตอร์ที่เกือบจะถูกต้องอาจล้มเหลวช้าและแก้ไขยาก พรีวิวนี้กำหนดการตั้งค่าเฉพาะไว้ ดังนั้น
ให้ตรวจสอบก่อน บทเรียนนี้มี [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)เครื่องมือนี้
ซึ่งอ่านผลลัพธ์จาก `az aks show` และรายงานข้อกำหนดแต่ละข้อที่ระบุไว้เป็น **ผ่าน**, **ไม่ผ่าน**
หรือ **คำเตือน**.

| ส่วน | ข้อกำหนด |
|---|---|
| คลัสเตอร์ | AKS **แบบ Standard** (ไม่ใช่แบบ Automatic)Kubernetes **เวอร์ชัน 1.31 ขึ้นไป**, ข้อมูลประจำตัวที่มีการจัดการ (ไม่ใช่ Service Principal) |
| เครือข่าย | **Azure CNI Overlay** หรือ **Azure CNI Pod Subnet**, ที่มี **นโยบายเครือข่าย** เปิดใช้งาน (kubenet และ Azure CNI Node Subnet ใช้งานไม่ได้) |
| ข้อมูลประจำตัว | **ตัวออก OIDC** และ **Workload Identity** เปิดใช้งาน |
| กลุ่มเอเจนต์ | กลุ่ม **User** เฉพาะบน **Azure Linux** ที่มี **`KataVmIsolation`**, อย่างน้อยหนึ่งโหนด และอิมเมจโหนดเวอร์ชัน `AKSAzureLinux-V3katagen2-202608.14.0` ขึ้นไป พร้อมป้ายกำกับ `agents.ai.azure.com/sandbox-node=true` |
| สถานะ | คลัสเตอร์ **และ** กลุ่มเอเจนต์ต่างรายงานสถานะ `Succeeded` |
| ภูมิภาค | คลัสเตอร์อยู่ใน **ภูมิภาคเดียวกัน** กับบัญชี Foundry และอยู่ในการสมัครใช้งานเดียวกัน |

เรียกใช้เครื่องมือนี้กับคลัสเตอร์ของคุณ (เป็นแบบอ่านอย่างเดียว โดยเรียกใช้เพียง `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

หรือเรียกใช้กับผลลัพธ์ที่บันทึกไว้ โดยไม่ต้องเข้าถึง Azure เลย:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

ตัวอย่างคลัสเตอร์ที่มีข้อผิดพลาดบางประการเป็นดังนี้ (นี่คือตัวอย่างจำลอง):

```text
AKS preflight for cluster 'aks-demo'
[PASS] Kubernetes version: 1.36.3 meets the 1.31 minimum
[PASS] AKS Standard: SKU Base is supported
[FAIL] Network plugin: kubenet isn't supported; use Azure CNI Overlay or Azure CNI Pod Subnet (kubenet and Azure CNI Node Subnet fail)
[FAIL] Network policy: Network policy is not enabled on the cluster
[PASS] Cluster identity: Managed identity (SystemAssigned)
[FAIL] OIDC issuer: Enable the OIDC issuer (--enable-oidc-issuer)
[PASS] Workload Identity: Enabled
[PASS] Cluster provisioning: Succeeded
[PASS] Agent pool 'sandbox': mode: User mode
[PASS] Agent pool 'sandbox': OS: Azure Linux
[PASS] Agent pool 'sandbox': Kata isolation: workloadRuntime KataVmIsolation
[PASS] Agent pool 'sandbox': nodes: 1 node(s)
[FAIL] Agent pool 'sandbox': node image: AKSAzureLinux-V3katagen2-202607.30.1 is older than AKSAzureLinux-V3katagen2-202608.14.0; upgrade the node image
[PASS] Agent pool 'sandbox': provisioning: Succeeded
[PASS] Region match: Cluster and Foundry account are both in westus2
11 passed, 4 failed, 0 warning(s)
```

รหัสออกคือ `0` เมื่อไม่มีข้อผิดพลาด `1` เมื่อข้อกำหนดไม่ผ่าน และ `2` เมื่อไม่สามารถอ่านคลัสเตอร์ได้ คุณจึงใช้เครื่องมือนี้ในไปป์ไลน์ได้ โดยเครื่องมือจะไม่แสดงรหัสการสมัครใช้งานหรือทรัพยากร
เลย

> **ผลการตรวจสอบผ่านเป็นสิ่งจำเป็น แต่ยังไม่เพียงพอ.** เครื่องมือนี้ไม่ได้ตรวจสอบเครือข่ายและ
> กฎไฟร์วอลล์ สิทธิ์ โควตา หรือการเปิดใช้งานพรีวิว

ไม่มีคลัสเตอร์ที่เข้ากันได้ใช่ไหม ที่เก็บตัวอย่างอย่างเป็นทางการ
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
มี `provision_aks` สคริปต์ที่สร้างคลัสเตอร์ให้ (Azure CNI Overlay, OIDC, Workload Identity
และกลุ่มแซนด์บ็อกซ์ Kata)เรียกใช้หนึ่งครั้งโดยไม่ใช้ `-Apply` เพื่อตรวจสอบแผนก่อน จากนั้นจึงเรียกใช้
preflight กับผลลัพธ์

---

## 5. ขั้นตอนที่ 2: วางแผนเครือข่ายและสิทธิ์

Foundry ต้องเข้าถึงคลัสเตอร์ของคุณ และเอเจนต์ต้องเข้าถึงส่วนที่ต้องพึ่งพา ดำเนินการตาม
[กฎเครือข่ายและไฟร์วอลล์](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**ก่อน** จัดเตรียมทรัพยากร ประเด็นที่มักมีความสำคัญมากที่สุดมีดังนี้:

- **ขาเข้า.** Foundry เข้าถึง `foundry-router` บริการในคลัสเตอร์ เมื่อใช้เครือข่ายส่วนตัว ให้เปิด TCP 443 จากซับเน็ตที่มอบหมายให้ Foundry
  ซึ่งเป็นซับเน็ต (ขนาด `/27` ขึ้นไป
  ซึ่งมอบหมายให้ `Microsoft.App/environments`) โหลดบาลานเซอร์ภายในของบริการ หากบัญชี Foundry ของคุณ
  ไม่ได้ใช้การแทรกเครือข่ายเสมือนส่วนตัว (หรืออยู่ในภูมิภาคที่มีปัญหาที่ทราบด้านล่าง),
  Foundry จะใช้โหลดบาลานเซอร์ **สาธารณะ** แทน โดยอนุญาต TCP 443 ไปยัง IP ของบริการจาก
  `AzureMachineLearning` แท็กบริการ (`AzureCloud` ใน East US 2 และ Sweden Central)และอย่า
  วางพร็อกซีหรือไฟร์วอลล์เว็บแอปพลิเคชันที่ยุติ TLS ไว้ด้านหน้า
- **ขาออก.** อนุญาตส่วนขยาย AKS, Microsoft Container Registry, Microsoft Entra ID,
  รีจิสทรีของคุณ ที่เก็บข้อมูลสแนปช็อตเซสชัน เทเลเมทรี และปลายทาง Foundry อย่าใช้
  การตรวจสอบ TLS กับระนาบควบคุม AKS, Microsoft Container Registry หรือการลงชื่อเข้าใช้ Entra
- **การบล็อกปลายทางเหล่านี้อาจทำให้การจัดเตรียมทรัพยากรหรือการอัปเดตส่วนขยายหมดเวลา**, ดังนั้นหาก
  ค้าง `azd provision` มักเป็นปัญหาที่ไฟร์วอลล์

---

## 6. ขั้นตอนที่ 3: อ่านเอเจนต์และแมนิเฟสต์

ตัวอย่างนี้ตั้งใจทำให้มีขนาดเล็ก เพื่อให้ **การโฮสต์** เป็นบทเรียน ไม่ใช่ตัวเอเจนต์

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** คือเอเจนต์ Microsoft Agent Framework ทั่วไปที่ให้บริการผ่าน
`ResponsesHostServer`เหมือนกับบทเรียนที่ 4 ทุกประการ สิ่งที่เพิ่มเข้ามามีเพียงเครื่องมือเดียวคือ
`describe_runtime`ซึ่งรายงานข้อเท็จจริงเกี่ยวกับกระบวนการที่ตอบกลับ (ชื่อโฮสต์ เวอร์ชัน Python
และระบุว่ามีตัวแปรบริการ Kubernetes หรือไม่)คำสั่งจะบอกโมเดลให้รายงาน
เฉพาะสิ่งที่เครื่องมือตอบกลับมาเท่านั้น ดังนั้นเอเจนต์จึงไม่เคย *กล่าวอ้าง* ว่าทำงานบน AKS โดยไม่มีหลักฐาน

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** สร้างอิมเมจ อิมเมจของเอเจนต์ที่โฮสต์ต้องรับฟัง
บนพอร์ต **8088** และตอบกลับ `/readiness`เช่นเดียวกับ Lesson 4

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** เป็นส่วนที่มี BYO AKS อยู่ มีสามส่วนที่สำคัญ:

```yaml
services:
  ai-project:
    host: azure.ai.project
    agentHosting:
      clusterResourceId: ${AKS_RESOURCE_ID}   # connects the Foundry project to your cluster
    deployments:
      - name: gpt-5.1                         # azd creates the model deployment
        ...
  aks-agent:
    host: azure.ai.agent
    kind: hosted
    project: agent
    docker:
      path: Dockerfile
      remoteBuild: true                       # build the image in ACR, not on your machine
```

- `agentHosting.clusterResourceId` ระบุ `azd` ว่าจะเชื่อมต่อคลัสเตอร์ใดกับโปรเจกต์ Foundry
  หากไม่มีสิ่งนี้ `azd` จะไม่สร้างการเชื่อมต่อนั้น (หากคุณสร้างทรัพยากร Foundry ใน
  พอร์ทัล Azure แล้วเลือก **คลัสเตอร์ AKS ที่เชื่อมต่อ**, พอร์ทัลจะสร้างการเชื่อมต่อให้ และคุณสามารถ
  นำบล็อกนี้ออกได้)
- `docker` ด้วย `remoteBuild: true` จะติดตั้งใช้งาน **คอนเทนเนอร์**. ไม่มี `codeConfiguration`,
  เนื่องจาก AKS ไม่รองรับการติดตั้งใช้งานจากซอร์สโค้ด
- การติดตั้งใช้งานโมเดลคือ `gpt-5.1`ซึ่งเป็นมาตรฐานของหลักสูตร ตัวอย่างอย่างเป็นทางการของ Microsoft ใช้
  `gpt-oss-120b` และเปลี่ยนไลบรารีไคลเอ็นต์ไปใช้สิ่งนั้น ตัวอย่างนี้ยังคงใช้
  `FoundryChatClient` แบบเดียวกับส่วนอื่น ๆ ของหลักสูตร

> **หมายเหตุ.** บัญชี Foundry และคลัสเตอร์ AKS ต้องอยู่ใน **ภูมิภาคเดียวกัน** และ
> การสมัครใช้งานเดียวกัน กำหนด `AZURE_LOCATION` เป็นภูมิภาคของคลัสเตอร์

---

## 7. ขั้นตอนที่ 4: จัดเตรียมและติดตั้งใช้งาน

เรียกใช้คำสั่งเหล่านี้จาก `lesson-8-hosted-agents-on-aks`ซึ่งจะสร้างทรัพยากรที่มีค่าใช้จ่าย ให้แทนที่
ตัวแทนค่าด้วยค่าของคุณเอง และ **อย่าคอมมิตค่าเหล่านั้นเด็ดขาด**; `azd` จัดเก็บค่าตัวแปรสภาพแวดล้อมไว้ใน
โฟลเดอร์ที่ถูกยกเว้นจาก git `.azure/` โฟลเดอร์หนึ่ง

**1. เปิดใช้ฟีเจอร์พรีวิวในเชลล์ที่เรียกใช้ `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. สร้างสภาพแวดล้อมและชี้ไปยังคลัสเตอร์ของคุณ:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. จัดเตรียม Foundry (บัญชี โปรเจกต์ โมเดล และการเชื่อมต่อ AKS)จากนั้นติดตั้งใช้งานเอเจนต์:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

ดำเนินการต่อเมื่อ JSON มี `instance_identity.principal_id`ซึ่งก็คือ **อินสแตนซ์เอเจนต์
ข้อมูลระบุตัวตน** จากขั้นตอนที่ 2

**4. ให้สิทธิ์เอเจนต์เข้าถึงโมเดล.** ส่วนขยายไม่ได้กำหนดบทบาทนี้ให้คุณ ใช้
รายการ **หลักของอินสแตนซ์เอเจนต์** ไม่ใช่ข้อมูลระบุตัวตนของโฮสต์หรือเวิร์กโหลด และกำหนดขอบเขตเป็น
บัญชี Foundry ที่โฮสต์การติดตั้งใช้งานโมเดล:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. ตรวจสอบความพร้อมและพูดคุยกับเอเจนต์:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

คำตอบที่สองควรมี `ORCHID`ซึ่งแสดงว่าเซสชัน Foundry ยังคงเก็บ
การสนทนาไว้ `azd ai agent doctor` ไม่ได้ทดสอบการเรียกโมเดล ดังนั้นการเรียกใช้งานจริงจึงเป็นการทดสอบที่แท้จริง
การกำหนดบทบาทอาจใช้เวลาสักครู่จึงจะมีผล หากการเรียกครั้งแรกล้มเหลวด้วยข้อผิดพลาด
เกี่ยวกับการอนุญาต ให้รอสักครู่แล้วลองอีกครั้ง

---

## 8. ขั้นตอนที่ 5: ตรวจสอบและดำเนินงาน

ใช้คำสั่งแบบ **อ่านอย่างเดียว** เพื่อดูว่า Foundry จัดวางเอเจนต์ของคุณอย่างไร Foundry จัดการ
ทรัพยากรเหล่านี้ ดังนั้นให้ตรวจดู แต่อย่าแก้ไข

เครื่องมือ Kubernetes ทั้งสามตัว (`az aks get-credentials`, `kubelogin` และ `kubectl`) ต้องใช้
ไฟล์ **kubeconfig เดียวกัน**. บทเรียนนี้ใช้ไฟล์เฉพาะ เพื่อป้องกันไม่ให้คำสั่งเปลี่ยนบริบทของคลัสเตอร์
อื่น ๆ ของคุณ และกำหนดค่า `KUBECONFIG` เพื่อให้เครื่องมือทุกตัวค้นหาไฟล์ได้ ตัวแปรสภาพแวดล้อม
จะคงอยู่เฉพาะในเชลล์ปัจจุบัน ดังนั้นให้เรียกใช้คำสั่งเหล่านี้ทั้งหมดในเซสชันเดียวกัน

```powershell
New-Item -ItemType Directory -Path .azure -Force | Out-Null
$env:KUBECONFIG = Join-Path $PWD.Path '.azure/lesson-kubeconfig'
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file $env:KUBECONFIG
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

```bash
mkdir -p .azure
export KUBECONFIG="$PWD/.azure/lesson-kubeconfig"
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file "$KUBECONFIG"
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

ในรายการเนมสเปซ ให้ค้นหา `foundry-system` และเนมสเปซของโปรเจกต์ของคุณ บริการ
`foundry-router` ควรมี IP ของ Load Balancer (ไม่ใช่ `<pending>`) และพ็อดควร
มีสถานะเป็น `Ready`โฟลเดอร์ `.azure/` ถูกยกเว้นจาก git ดังนั้น kubeconfig จะไม่ถูกนำไปใส่ในการคอมมิต

อ่านบันทึกของเอเจนต์ผ่าน Foundry โดยใช้รหัสเซสชันที่แสดงโดย `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

บน AKS การสังเกตการณ์มีสองชั้น Foundry บันทึก **การติดตามการเรียกใช้ฝั่งบริการ** ไว้ในทรัพยากร
Application Insights ที่เชื่อมต่อกับโปรเจกต์ของคุณ **คุณ** มีหน้าที่ดูแลสถานะของโหนด
Kubernetes เครือข่าย รีจิสทรี และพื้นที่จัดเก็บ รวมถึงตัวรวบรวม OpenTelemetry ที่คุณเรียกใช้

**การแก้ไขปัญหา**

| อาการ | สิ่งที่ควรตรวจสอบ |
|---|---|
| `azd provision` หรือการติดตั้งส่วนขยายหมดเวลา | กฎขาออกสำหรับส่วนขยาย AKS และปลายทาง Microsoft Container Registry |
| `azd provision` ล้มเหลวโดยมีข้อผิดพลาดเกี่ยวกับสิทธิ์ | คุณต้องมีบทบาท Owner หรือบทบาท Contributor พร้อม Role Based Access Control Administrator มิฉะนั้นให้ผู้ดูแลระบบ [จัดเตรียมทรัพยากรด้วยตนเอง](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| การเรียกใช้งานล้มเหลวเนื่องจากข้อผิดพลาดในการอนุญาตโมเดล | กำหนดบทบาทให้กับ **อินสแตนซ์เอเจนต์** หลักและกำหนดขอบเขตเป็น **บัญชีที่โฮสต์โมเดล**; รอให้การเปลี่ยนแปลงมีผล |
| ยังไม่มี `instance_identity.principal_id` ในขณะนี้ | การติดตั้งใช้งานยังไม่เสร็จ รอสักครู่ แล้วเรียกใช้ `azd ai agent show --output json` และ `azd ai agent doctor` |
| Foundry เชื่อมต่อกับคลัสเตอร์ไม่ได้ | `foundry-router` มี IP ของ Load Balancer กฎขาเข้าตรงกับ IP นั้น และภูมิภาคไม่ได้อยู่ในรายการปัญหาที่ทราบ |
| ไม่รู้จักการตั้งค่า AKS ใน `azd` | คุณได้กำหนด `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` ใน **เชลล์นั้น และ** ส่วนขยายของคุณ `microsoft.foundry` รองรับ BYO AKS (ตัวอย่างอย่างเป็นทางการระบุว่าชุดมาตรฐานอาจยังไม่มีความสามารถพรีวิวนี้) |
| `kubectl` แสดงคลัสเตอร์ผิดแห่งหรือขอให้คุณลงชื่อเข้าใช้ | `KUBECONFIG` ชี้ไปยังไฟล์ของบทเรียน **ในเชลล์นี้**. เรียกใช้ `kubectl config current-context`จากนั้นเรียกใช้ `kubelogin convert-kubeconfig -l azurecli` อีกครั้ง |

ดู
[คู่มือการแก้ไขปัญหา](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
อย่างเป็นทางการเพื่อวินิจฉัยปัญหาเชิงลึก

สำหรับเกตประเมินผลคำขอดึง การทดสอบควัน และการเลื่อนเวอร์ชันเอเจนต์แบบเป็นขั้นตอน โปรดดู
[บทเรียนที่ 13: CI/และ CD สำหรับเอเจนต์](../lesson-13-agent-cicd/README.md).

สำหรับเกตประเมินผลคำขอดึง การทดสอบควัน และการเลื่อนเวอร์ชันเอเจนต์แบบเป็นขั้นตอน โปรดดู
[บทเรียนที่ 13: CI/และ CD สำหรับเอเจนต์](../lesson-13-agent-cicd/README.md).

---

## 9. ล้างทรัพยากร

โหนด AKS รีจิสทรี พื้นที่จัดเก็บ และการติดตั้งใช้งานโมเดลจะยังคงมีค่าใช้จ่ายจนกว่าคุณจะลบ
ทรัพยากรเหล่านั้น เมื่อเสร็จแล้ว ให้ทำตามกระบวนการที่องค์กรอนุมัติ เช่น ลบ
กลุ่มทรัพยากรที่เก็บทรัพยากร Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

ลบคลัสเตอร์ AKS แยกต่างหากหากคุณสร้างขึ้นสำหรับบทเรียนนี้ และนำไฟล์
kubeconfig ในเครื่องออก เพื่อไม่ให้มีข้อมูลประจำตัวของคลัสเตอร์หลงเหลืออยู่ อย่าลบทรัพยากรที่คุณไม่ได้เป็นเจ้าของ

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## ทดสอบส่วนที่ทำงานแบบออฟไลน์

จากรูทของที่เก็บ:

```bash
python -m unittest -v tests.test_aks_hosting
```

การทดสอบจะตรวจสอบข้อกำหนดเบื้องต้นทุกข้อ (และตรวจสอบว่าแต่ละข้อสามารถทำให้ล้มเหลวได้)รวมถึงการสะกดคุณสมบัติของทั้ง Azure CLI และ
ARM REST รายงานจะไม่พิมพ์รหัสทรัพยากร อินวาเรียนต์ของแมนนิเฟสต์
(เชื่อมต่อ AKS ติดตั้งใช้งานคอนเทนเนอร์ ไม่มี `codeConfiguration`)และเอเจนต์เริ่มทำงานและตอบกลับ
`/readiness` ภายในกระบวนการ ส่วน CI ยังเรียกใช้ `azd ai agent doctor --local-only` กับแมนนิเฟสต์ด้วย

---

## แบบฝึกหัดภาคปฏิบัติ

1. **หาจุดผิดพลาด.** บันทึกผลลัพธ์ของ `az aks show` สำหรับคลัสเตอร์ทดสอบ แล้วเรียกใช้การตรวจสอบเบื้องต้น
   แก้ไขการตรวจสอบที่ไม่ผ่านแต่ละข้อ หรืออธิบายว่าทำไมคุณจึงเปลี่ยนแปลงสิ่งนั้นในคลัสเตอร์ที่มีอยู่ไม่ได้
2. **เลือกโฮสต์.** สำหรับ (ก) การสาธิตในแฮ็กกาธอน (ข) ธนาคารที่มีนโยบายกำหนดให้การประมวลผลทั้งหมดอยู่ภายใน
   Kubernetes ของการสมัครใช้งานของตนเอง และ (ค) ทีมที่ไม่มีความเชี่ยวชาญด้าน Kubernetes ให้ตัดสินใจเลือกระหว่าง
   โฮสต์ที่ Foundry จัดการกับคลัสเตอร์ AKS ของคุณเอง พร้อมอธิบายเหตุผล
3. **อ่านแมนนิเฟสต์.** ใน `azure.yaml`ค้นหาบรรทัดที่กำหนดว่าเอเจนต์จะทำงานที่ใด แล้วจะ
   เกิดอะไรขึ้นกับ `azure.yaml` รายการเดียวกันหากคุณลบรายการนั้น
4. **ทำแผนผังข้อมูลระบุตัวตน.** สำหรับแต่ละขั้นตอน (การดึงอิมเมจ สแนปช็อตเซสชัน การเรียกโมเดล การติดตั้งส่วนขยาย
   Foundry)ให้ระบุข้อมูลระบุตัวตนที่ดำเนินการนั้น
5. **แปลงเอเจนต์จาก Lesson 4.** คุณต้องเปลี่ยนอะไรใน `azure.yaml` ของ Lesson 4 เพื่อปรับใช้
   เอเจนต์บน AKS และฟีเจอร์ใดของ Lesson 4 ที่จะสูญเสียไป

---

## แหล่งข้อมูล

- [เอเจนต์ที่โฮสต์บนคลัสเตอร์ AKS ของคุณเอง (พรีวิว)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [เริ่มต้นใช้งานฉบับย่อ: ติดตั้งใช้งานเอเจนต์ที่โฮสต์บน AKS (พรีวิว)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [ข้อกำหนดเบื้องต้นและข้อกำหนดของ AKS (พรีวิว)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [สถาปัตยกรรมและทรัพยากร (พรีวิว)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [ความพร้อมใช้งานของฟีเจอร์และข้อจำกัด (พรีวิว)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [กำหนดค่าเครือข่ายและกฎไฟร์วอลล์สำหรับ BYO-AKS (พรีวิว)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [จัดเตรียมทรัพยากรสำหรับเอเจนต์ที่โฮสต์บนคลัสเตอร์ AKS ของคุณด้วยตนเอง](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [แก้ไขปัญหาเอเจนต์ที่โฮสต์บนคลัสเตอร์ AKS ของคุณเอง](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [ตัวอย่างอย่างเป็นทางการ: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [เอเจนต์ที่โฮสต์ใน Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [เอกสาร Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->