# บทเรียนที่ 8: เอเจนต์ที่โฮสต์บนคลัสเตอร์ AKS ของคุณเอง (พรีวิว)

ใน [บทเรียนที่ 4](../lesson-4-agentdeployment/README.md) คุณได้ติดตั้งใช้งานเอเจนต์ที่โฮสต์ และ Microsoft
Foundry เรียกใช้เอเจนต์ให้คุณ ใน [บทเรียนที่ 5](../lesson-5-hosted-agents-production/README.md) คุณ
ได้เรียนรู้วิธีควบคุมกำกับเอเจนต์แล้ว สำหรับหลายทีม นั่นคือจุดที่เหมาะสมในการหยุด

บางองค์กรมีข้อกำหนดเพิ่มเติมอีกข้อหนึ่ง: **เวิร์กโหลดของเอเจนต์ต้องทำงานภายในขอบเขต
Kubernetes ที่องค์กรใช้งานอยู่แล้ว**, พร้อมระบบเครือข่าย นโยบาย การตรวจสอบ และ
การวางแผนความจุของตนเอง ฟีเจอร์ **เอเจนต์ที่โฮสต์บนคลัสเตอร์ AKS ของคุณเอง** หรือเรียกอีกอย่างว่า
**นำ AKS ของคุณมาเอง (BYO AKS)**, ออกแบบมาสำหรับกรณีนี้ เอเจนต์ของคุณจะทำงานบนคลัสเตอร์
Azure Kubernetes Service (AKS) ที่คุณเป็นเจ้าของ และ **Foundry Agent Service ยังคงเป็นที่สำหรับ
ติดตั้งใช้งาน กำหนดเวอร์ชัน และเรียกใช้เอเจนต์**.

> **พรีวิว.** เอเจนต์ที่โฮสต์บนคลัสเตอร์ AKS ของคุณเองอยู่ในสถานะ **พรีวิวสาธารณะ**. ข้อกำหนด
> [การใช้งานเพิ่มเติมสำหรับพรีวิว Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> มีผลบังคับใช้ ชุดฟีเจอร์อาจเปลี่ยนแปลงได้ และตัวอย่างของ Microsoft เองระบุว่าเป็น *ไม่ใช่* เทมเพลต
> ที่พร้อมใช้งานจริง นอกจากนี้ยังต้องใช้การสมัครใช้งานและภูมิภาคที่เปิดใช้งาน
> พรีวิวด้วย โหนด AKS การปรับใช้โมเดล รีจิสทรีคอนเทนเนอร์ ที่เก็บข้อมูล และข้อมูลการวัดและส่งข้อมูลทางไกล ล้วน
> **มีค่าใช้จ่าย Azure**.

> **สิ่งที่ผ่านการตรวจสอบในที่เก็บนี้.** เครื่องมือ preflight เอเจนต์ตัวอย่าง
> manifest และการทดสอบในบทเรียนนี้ผ่านการตรวจสอบด้วย CI แบบออฟไลน์ โดยไม่ต้องมีบัญชี Azure
> สร้างอิมเมจคอนเทนเนอร์ในเครื่องแล้ว: `/readiness` ส่ง HTTP 200 กลับมา และการตรวจสอบสถานะ Docker
> ผ่านแล้ว เวิร์กโฟลว์ที่โฮสต์บน GitHub ยังไม่ได้ทำงาน ขั้นตอน
> การจัดเตรียม การติดตั้งใช้งาน และการตรวจสอบคลัสเตอร์อ้างอิงตาม Microsoft Learn และ
> ตัวอย่างอย่างเป็นทางการ แต่หลักสูตรนี้ **ยังไม่ได้ทำขั้นตอนเหล่านี้จนจบ**: ซึ่งต้องใช้การสมัครใช้งานที่เปิดใช้งานพรีวิว
> และโหนด AKS ที่มีค่าใช้จ่าย โดยเฉพาะอย่างยิ่ง `gpt-5.1` การติดตั้งใช้งานด้วย
> `FoundryChatClient` เป็นตัวเลือกของหลักสูตรนี้ ส่วนตัวอย่างอย่างเป็นทางการใช้ `gpt-oss-120b`โปรดตรวจสอบ
> [บทความความพร้อมใช้งานของฟีเจอร์](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> เพื่อดูสถานะล่าสุดก่อนวางแผนโดยอิงฟีเจอร์นี้

## วัตถุประสงค์การเรียนรู้

เมื่อจบบทเรียนนี้ คุณจะสามารถ:

- ตัดสินใจได้ว่าเมื่อใดควรโฮสต์เอเจนต์บน **คลัสเตอร์ AKS ของคุณเอง** แทนการใช้โฮสติ้งที่ Foundry จัดการ
- อธิบายได้ว่า **ใครดูแลส่วนใด** (Foundry คุณ และ Azure) รวมถึง **ข้อมูลประจำตัว** ใดบ้างที่เกี่ยวข้อง
- ระบุ **ข้อจำกัด** ของพรีวิวที่ส่งผลต่อการออกแบบก่อนเริ่มสร้างได้
- **ตรวจสอบคลัสเตอร์ AKS** ตามข้อกำหนดที่ระบุไว้ได้ด้วยเครื่องมือ preflight ที่เรียกใช้ได้
- อ่าน `azure.yaml` ที่เชื่อมต่อโปรเจ็กต์ Foundry กับคลัสเตอร์และติดตั้งใช้งาน **คอนเทนเนอร์**
  เอเจนต์ที่โฮสต์
- ติดตั้งใช้งาน เรียกใช้ และตรวจสอบเอเจนต์ พร้อมทราบว่าส่วนใดบ้างที่คุณต้องตรวจสอบเอง

---

## ข้อกำหนดเบื้องต้น

1. เรียนจบ [บทเรียนที่ 4](../lesson-4-agentdeployment/README.md) (แล้ว คุณจะทราบว่าเอเจนต์ที่โฮสต์คืออะไร)
   และอ่าน [บทเรียนที่ 5](../lesson-5-hosted-agents-production/README.md).
2. การสมัครใช้งานและภูมิภาค Azure **ที่เปิดใช้งานพรีวิว BYO AKS**. เพื่อให้ Foundry สร้าง
   ข้อมูลประจำตัวสนับสนุนและการกำหนดบทบาท บัญชีของคุณต้องมีสิทธิ์ **Owner**, หรือ
   **Contributor** รวมถึง **Role Based Access Control Administrator**, ในการสมัครใช้งาน
   ผู้ดูแลระบบสามารถจัดเตรียมสิ่งเหล่านี้ล่วงหน้าได้เช่นกัน โปรดดู
   [การเตรียมทรัพยากรด้วยตนเอง](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. โควตาสำหรับการปรับใช้ `gpt-5.1` Global Standard และสำหรับพูลโหนดเอเจนต์ AKS
4. เครื่องมือในเครื่อง: Azure CLI, **Azure Developer CLI (`azd`) เวอร์ชัน 1.27.1 ขึ้นไป**, Python 3.13,
   `kubectl` และ Azure `kubelogin`.
5. ส่วนขยายที่พรีวิวนี้ใช้:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

สำหรับส่วนต่าง ๆ ของบทเรียนนี้ที่ทำงานแบบออฟไลน์ (เครื่องมือ preflight และการทดสอบ) คุณต้องใช้เพียง
การขึ้นต่อกันของหลักสูตรจากไดเรกทอรีรากของที่เก็บ (`python -m pip install -r requirements.txt`).

---

## 1. เหตุใดจึงโฮสต์เอเจนต์บนคลัสเตอร์ AKS ของคุณเอง

ลองคิดว่าเป็นการเลือก **ตำแหน่งที่ทรัพยากรประมวลผลทำงาน**. โค้ดเอเจนต์ โปรโตคอล Responses และ
วิธีเรียกใช้เอเจนต์ยังคงเหมือนเดิม เปลี่ยนเพียงผู้เป็นเจ้าของเครื่องที่อยู่เบื้องล่างเท่านั้น

| เลือก... | เมื่อใด |
|---|---|
| **โฮสติ้งที่ Foundry จัดการ** (บทเรียนที่ 4 และ 5) | คุณต้องการลดภาระการปฏิบัติงานให้เหลือน้อยที่สุด Microsoft จะดูแลโครงสร้างพื้นฐานโฮสติ้ง นี่เป็นตัวเลือกเริ่มต้นและมีฟีเจอร์มากที่สุด |
| **คลัสเตอร์ AKS ของคุณเอง** (บทเรียนนี้) | นโยบายกำหนดให้เวิร์กโหลดทำงานภายในขอบเขต Kubernetes ของคุณ คุณมีแนวทางกำกับดูแล AKS ระบบเครือข่าย การตรวจสอบ และการจัดการความจุอยู่แล้ว หรือคุณต้องการให้เครือข่าย ข้อมูลประจำตัว ที่เก็บข้อมูล และรีจิสทรีสำหรับทรัพยากรประมวลผลของเอเจนต์อยู่ภายใต้การจัดการของลูกค้า |

ความรับผิดชอบ **แบ่งปันกัน**:

| Microsoft จัดการ | คุณจัดการ |
|---|---|
| Foundry Agent Service และ API ของบริการ | คลัสเตอร์ AKS พูลโหนด เวอร์ชัน Kubernetes และอิมเมจโหนด |
| การติดตั้งใช้งานและอัปเดตคอมโพเนนต์ Foundry ที่ติดตั้งในคลัสเตอร์ของคุณ | เครือข่ายเสมือน DNS เส้นทาง ไฟร์วอลล์ และ private endpoint |
| การประสานงานเอเจนต์และการกำหนดเส้นทางการเรียกใช้ที่ผ่านการรับรองความถูกต้อง | ข้อมูลประจำตัวที่มีการจัดการ การกำหนดบทบาท ที่เก็บข้อมูล และ Azure Container Registry |
| สถานะความสมบูรณ์ของบริการ Foundry | โค้ดเอเจนต์ อิมเมจคอนเทนเนอร์ ความจุคลัสเตอร์ และการตรวจสอบของคุณเอง |

> **ประเด็นสำคัญ:** BYO AKS โอน **การปฏิบัติงาน** มาให้คุณ หากไม่มีใครในทีมต้องการแพตช์
> อิมเมจโหนดและปรับขนาดพูลโหนด ให้ใช้โฮสติ้งที่ Foundry จัดการต่อไป

---

## 2. วิธีการทำงาน

Foundry ยังคงเป็น **จุดเข้าใช้บริการ**. เอเจนต์ทำงานเป็นเวิร์กโหลด Kubernetes ใน
พูลโหนดเฉพาะที่แยกสภาพแวดล้อมในคลัสเตอร์ของคุณ คอมโพเนนต์ที่ติดตั้งโดย Foundry (ส่วนขยาย AKS)
จะแปลงการติดตั้งใช้งานเอเจนต์เป็นทรัพยากร Kubernetes และกำหนดเส้นทางคำขอไปยังทรัพยากรเหล่านั้น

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

ข้อมูลประจำตัวห้ารายการช่วยแยกความรับผิดชอบออกจากกัน การรู้ว่าแต่ละรายการคืออะไรช่วยประหยัดเวลาหลายชั่วโมงในการ
แก้ไขข้อบกพร่อง:

| ข้อมูลประจำตัว | วัตถุประสงค์ |
|---|---|
| **คุณ (ผู้ปฏิบัติงาน)** | สร้างการกำหนดค่าโฮสติ้งและติดตั้งใช้งานเอเจนต์ ไม่ได้ใช้โดยเอเจนต์ที่กำลังทำงาน |
| **ข้อมูลประจำตัวที่มีการจัดการสำหรับโฮสติ้ง** | Foundry ใช้ข้อมูลนี้เพื่อติดตั้งและจัดการคอมโพเนนต์ Foundry ในคลัสเตอร์ของคุณ |
| **ข้อมูลประจำตัวที่มีการจัดการสำหรับเวิร์กโหลด** | เวิร์กโหลดของเอเจนต์ใช้ข้อมูลนี้เพื่อเข้าถึงที่เก็บข้อมูลสแนปช็อตเซสชัน |
| **ข้อมูลประจำตัว kubelet ของ AKS** | ใช้ตรวจสอบสิทธิ์โหนดเมื่อดึงอิมเมจเอเจนต์จาก Azure Container Registry คอนเทนเนอร์เอเจนต์ไม่ได้ดึงอิมเมจของตัวเอง |
| **ข้อมูลประจำตัวอินสแตนซ์เอเจนต์** | ข้อมูลประจำตัวของเอเจนต์ที่ติดตั้งใช้งานแล้ว ซึ่งจำเป็นต้องเข้าถึง **โมเดล**. |

เซสชันของเอเจนต์จะถูกพักและเรียกคืนโดยเก็บถาวรไดเรกทอรีโฮมของแต่ละเซสชันไว้ใน
บัญชีที่เก็บข้อมูล **ที่คุณเป็นเจ้าของ**. Microsoft จัดการเนื้อหาในนั้น ซึ่งอาจมีการเปลี่ยนแปลงหรือลบได้
โดยไม่แจ้งให้ทราบ ให้ถือว่าเป็นสถานะของแพลตฟอร์ม ไม่ใช่พื้นที่เก็บข้อมูลของคุณเอง

อ่าน [บทความสถาปัตยกรรมฉบับเต็ม](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
เพื่อดูรายละเอียดเกี่ยวกับโฟลว์เครือข่าย TLS ภายใน และการจัดการใบรับรอง

---

## 3. ตรวจสอบข้อจำกัดก่อนเริ่มสร้าง

ฟีเจอร์เอเจนต์ที่โฮสต์หลายอย่างทำงานเหมือนกันในตัวเลือกโฮสติ้งทั้งสองแบบ แต่ไม่ใช่ทั้งหมด วางแผน
โดยคำนึงถึงความแตกต่างเหล่านี้ (สถานะ ณ พรีวิวเดือนธันวาคม 2026 โปรดตรวจสอบ
[บทความความพร้อมใช้งานของฟีเจอร์](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**อีกครั้งเสมอ:**

- **ไม่รองรับในการพรีวิว.** ของบทเรียนที่ 4 `azure.yaml` ใช้ `codeConfiguration`บน AKS คุณ
  ต้องระบุ **อิมเมจคอนเทนเนอร์** แทน ซึ่งเป็นเหตุผลที่บทเรียนนี้มี
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- การเผยแพร่โดยตรงไปยัง Microsoft 365 Copilot และ Teams
- คำสั่งประมวลผลเซสชันและพอร์ตเซสชันที่เปิดเผย
- การกำกับดูแล Azure Policy สำหรับการรับส่งข้อมูลขาออก สแนปช็อตหน่วยความจำเมื่อเริ่มต้น และแค็ตตาล็อกทักษะส่วนตัว
- รันไทม์ **Microsoft Copilot harness**. เป็นรันไทม์สำหรับเอเจนต์ที่ใช้พรอมป์ต์ (โปรดดู
  [บทเรียนที่ 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ดังนั้นจึงไม่เกี่ยวข้องกับกรณีนี้

**พร้อมใช้งาน แต่มีความแตกต่าง:**

- เซสชันพร้อมกันขึ้นอยู่กับ **ความจุของพูลโหนด**, ไม่ใช่ขีดจำกัดตายตัวของแพลตฟอร์ม
- มีนโยบายควบคุมการรับส่งข้อมูลขาออก ยกเว้นส่วนหัวที่ใช้ข้อมูลลับ
- Terraform ใช้งานได้ในรูปแบบ **แยกเดี่ยว** แต่ไม่ผ่าน `azd`.
- รีจิสทรีของบุคคลที่สาม (JFrog, Harbor) ใช้งานได้ผ่านผู้ให้บริการข้อมูลประจำตัว Kubernetes ที่คุณ
  ติดตั้งบนโหนด

**ปัญหาที่ทราบ:** ใน Japan West, Poland Central, Switzerland West, UK West และ West Central US
การรับส่งข้อมูลจาก Foundry ไปยังคลัสเตอร์ของคุณใช้เครือข่าย **สาธารณะ** แม้จะใช้เครือข่ายเสมือน
แบบกำหนดเองก็ตาม

---

## 4. ขั้นตอนที่ 1: ตรวจสอบคลัสเตอร์ของคุณ

คลัสเตอร์ที่เกือบถูกต้องจะล้มเหลวในช่วงท้ายและแก้ไขได้ช้า พรีวิวกำหนดการตั้งค่าเฉพาะไว้ ดังนั้น
ให้ตรวจสอบก่อน บทเรียนนี้มี [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)เครื่องมือ
ขนาดเล็กที่อ่านผลลัพธ์จาก `az aks show` และรายงานข้อกำหนดแต่ละข้อที่ระบุไว้เป็น **ผ่าน**, **ไม่ผ่าน**
หรือ **คำเตือน**.

| ด้าน | ข้อกำหนด |
|---|---|
| คลัสเตอร์ | AKS **Standard** (ไม่ใช่ Automatic)Kubernetes **เวอร์ชัน 1.31 ขึ้นไป**, ข้อมูลประจำตัวที่มีการจัดการ (ไม่ใช่ service principal) |
| ระบบเครือข่าย | **Azure CNI Overlay** หรือ **Azure CNI Pod Subnet**, ที่มี **นโยบายเครือข่าย** เปิดใช้งาน (kubenet และ Azure CNI Node Subnet ใช้ไม่ได้) |
| ข้อมูลประจำตัว | **เปิดใช้งาน** และ **Workload Identity** แล้ว |
| พูลเอเจนต์ | พูล **User** เฉพาะบน **Azure Linux** ที่มี **`KataVmIsolation`**, โหนดอย่างน้อยหนึ่งโหนด อิมเมจโหนดเวอร์ชัน `AKSAzureLinux-V3katagen2-202608.14.0` หรือใหม่กว่า และป้ายกำกับ `agents.ai.azure.com/sandbox-node=true` |
| สถานะ | ทั้งคลัสเตอร์ **และ** พูลเอเจนต์ต้องรายงานสถานะ `Succeeded` |
| ภูมิภาค | คลัสเตอร์อยู่ใน **ภูมิภาคเดียวกัน** กับบัญชี Foundry และอยู่ในการสมัครใช้งานเดียวกัน |

เรียกใช้กับคลัสเตอร์ของคุณ (เป็นแบบอ่านอย่างเดียว โดยเรียกใช้เพียง `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

หรือเรียกใช้กับผลลัพธ์ที่บันทึกไว้ โดยไม่ต้องเข้าถึง Azure เลย:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

ตัวอย่างคลัสเตอร์ที่มีข้อผิดพลาดเล็กน้อย (นี่เป็นตัวอย่างจำลอง):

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

รหัสออกคือ `0` เมื่อไม่มีข้อผิดพลาด `1` เมื่อมีข้อกำหนดที่ไม่ผ่าน และ `2` เมื่อคลัสเตอร์
อ่านไม่ได้ คุณจึงนำไปใช้ในไปป์ไลน์ได้ โดยเครื่องมือนี้จะไม่แสดงรหัสการสมัครใช้งานหรือรหัสทรัพยากร

> **ผลลัพธ์ที่ผ่านเป็นสิ่งจำเป็น แต่ยังไม่เพียงพอ.** เครื่องมือนี้ไม่ได้ตรวจสอบเครือข่ายและ
> กฎไฟร์วอลล์ สิทธิ์ โควตา หรือการเปิดใช้งานพรีวิว

ไม่มีคลัสเตอร์ที่เข้ากันได้ใช่ไหม ที่เก็บตัวอย่างอย่างเป็นทางการ
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
มี `provision_aks` สคริปต์สำหรับสร้างคลัสเตอร์ (Azure CNI Overlay, OIDC, Workload Identity
และพูล sandbox Kata)เรียกใช้หนึ่งครั้งโดยไม่ระบุ `-Apply` เพื่อตรวจสอบแผนก่อน แล้วจึงเรียกใช้
preflight กับผลลัพธ์

---

## 5. ขั้นตอนที่ 2: วางแผนเครือข่ายและสิทธิ์

Foundry ต้องเข้าถึงคลัสเตอร์ของคุณ และเอเจนต์ของคุณต้องเข้าถึงสิ่งที่ต้องใช้ ดำเนินการตาม
[กฎเครือข่ายและไฟร์วอลล์](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**ก่อน** จัดเตรียมทรัพยากร ประเด็นที่มักสำคัญที่สุดมีดังนี้:

- **ขาเข้า.** Foundry เข้าถึง `foundry-router` บริการในคลัสเตอร์ เมื่อใช้เครือข่ายส่วนตัว
  ให้อนุญาต TCP 443 จากซับเน็ตที่มอบหมายให้ Foundry (ที่มีขนาด `/27` ซับเน็ตหรือใหญ่กว่า
  ซึ่งมอบหมายให้ `Microsoft.App/environments`) โหลดบาลานเซอร์ภายใน หากบัญชี Foundry ของคุณ
  ไม่ได้ใช้การแทรกเครือข่ายเสมือนส่วนตัว (และอยู่ในภูมิภาคที่มีปัญหาที่ทราบตามรายการด้านล่าง),
  Foundry จะใช้โหลดบาลานเซอร์ **สาธารณะ** แทน โดยอนุญาต TCP 443 ไปยัง IP ของโหลดบาลานเซอร์จาก
  `AzureMachineLearning` แท็กบริการ (`AzureCloud` ใน East US 2 และ Sweden Central)และอย่า
  วางพร็อกซีหรือไฟร์วอลล์เว็บแอปพลิเคชันที่ยุติ TLS ไว้ด้านหน้า
- **ขาออก.** อนุญาตส่วนขยาย AKS, Microsoft Container Registry, Microsoft Entra ID,
  รีจิสทรีของคุณ ที่เก็บสแนปช็อตเซสชัน ข้อมูลการวัดและส่งข้อมูลทางไกล และปลายทาง Foundry อย่าใช้
  การตรวจสอบ TLS กับระนาบควบคุม AKS, Microsoft Container Registry หรือการลงชื่อเข้าใช้ Entra
- **การบล็อกปลายทางเหล่านี้อาจทำให้การจัดเตรียมหรือการอัปเดตส่วนขยายหมดเวลา**, ดังนั้นกรณีที่
  ค้าง `azd provision` มักเป็นปัญหาไฟร์วอลล์

---

## 6. ขั้นตอนที่ 3: อ่านเอเจนต์และ manifest

ตัวอย่างนี้ตั้งใจทำให้มีขนาดเล็ก เพื่อให้ **เรื่องโฮสติ้ง** เป็นเนื้อหาของบทเรียน ไม่ใช่ตัวเอเจนต์

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** เป็นเอเจนต์ Microsoft Agent Framework ทั่วไปที่ให้บริการผ่าน
`ResponsesHostServer`เช่นเดียวกับบทเรียนที่ 4 ทุกประการ สิ่งที่เพิ่มเข้ามามีเพียงเครื่องมือหนึ่งรายการคือ
`describe_runtime`ซึ่งรายงานข้อเท็จจริงเกี่ยวกับโพรเซสที่ตอบคำขอ (ชื่อโฮสต์ เวอร์ชัน Python
และมีตัวแปรบริการ Kubernetes หรือไม่)คำสั่งจะบอกให้โมเดลรายงาน
เฉพาะสิ่งที่เครื่องมือส่งกลับมาเท่านั้น ดังนั้นเอเจนต์จึงไม่เคย *กล่าวอ้าง* ว่าทำงานบน AKS โดยไม่มีหลักฐาน

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** สร้างอิมเมจ อิมเมจของ hosted agent ต้องรับฟัง
ที่พอร์ต **8088** และตอบกลับ `/readiness`เช่นเดียวกับ Lesson 4

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** เป็นจุดที่ BYO AKS เข้ามาเกี่ยวข้อง มีสามส่วนสำคัญคือ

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

- `agentHosting.clusterResourceId` ระบุ `azd` ว่าจะเชื่อมต่อโปรเจ็กต์ Foundry กับคลัสเตอร์ใด
  หากไม่มีค่านี้ `azd` จะไม่สร้างการเชื่อมต่อนั้น (หากคุณสร้างทรัพยากร Foundry ใน
  Azure portal แล้วเลือก **Connected AKS cluster**, พอร์ทัลจะสร้างการเชื่อมต่อให้ และคุณต้อง
  นำบล็อกนี้ออก)
- `docker` ด้วย `remoteBuild: true` ปรับใช้ **คอนเทนเนอร์**. ไม่มี `codeConfiguration`,
  เนื่องจาก AKS ไม่รองรับการปรับใช้จากซอร์สโค้ด
- การปรับใช้โมเดลใช้ `gpt-5.1`ตามมาตรฐานของหลักสูตร ตัวอย่างอย่างเป็นทางการของ Microsoft ใช้
  `gpt-oss-120b` และเปลี่ยนไลบรารีไคลเอ็นต์เพื่อรองรับสิ่งนี้ แต่ตัวอย่างนี้ยังคงใช้
  `FoundryChatClient` เหมือนกับส่วนอื่น ๆ ของหลักสูตร

> **หมายเหตุ.** บัญชี Foundry และคลัสเตอร์ AKS ต้องอยู่ใน **ภูมิภาคเดียวกัน** และ
> การสมัครใช้งานเดียวกัน ตั้งค่า `AZURE_LOCATION` เป็นภูมิภาคของคลัสเตอร์

---

## 7. ขั้นตอนที่ 4: จัดเตรียมและปรับใช้

เรียกใช้คำสั่งเหล่านี้จาก `lesson-8-hosted-agents-on-aks`คำสั่งเหล่านี้จะสร้างทรัพยากรที่มีค่าใช้จ่าย ให้แทนที่
ตัวยึดตำแหน่งด้วยค่าของคุณเอง และ **อย่าคอมมิตค่าเหล่านี้**; `azd` จัดเก็บค่าตัวแปรสภาพแวดล้อมไว้ใน
โฟลเดอร์ที่ git ไม่ติดตาม `.azure/` โฟลเดอร์

**1. เปิดใช้ตัวอย่างในเชลล์ที่เรียกใช้ `azd provision`:**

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

**3. จัดเตรียม Foundry (บัญชี โปรเจ็กต์ โมเดล และการเชื่อมต่อ AKS)จากนั้นปรับใช้เอเจนต์:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

ดำเนินการต่อเมื่อ JSON มี `instance_identity.principal_id`ซึ่งคือ **อินสแตนซ์เอเจนต์
ข้อมูลระบุตัวตน** จากขั้นตอนที่ 2

**4. ให้สิทธิ์เอเจนต์เข้าถึงโมเดล.** ส่วนขยายไม่ได้กำหนดบทบาทนี้ให้คุณ ใช้
ของ **อินสแตนซ์เอเจนต์** เป็น principal ไม่ใช่ข้อมูลระบุตัวตนของโฮสต์หรือเวิร์กโหลด และกำหนดขอบเขตให้กับ
บัญชี Foundry ที่โฮสต์การปรับใช้โมเดล

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. ตรวจสอบความพร้อมและสนทนากับเอเจนต์:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

คำตอบครั้งที่สองควรมี `ORCHID`ซึ่งแสดงให้เห็นว่าเซสชัน Foundry ยังคงเก็บ
บทสนทนาไว้ `azd ai agent doctor` ไม่ได้ทดสอบการเรียกโมเดล ดังนั้นการเรียกใช้งานจริงจึงเป็นการทดสอบที่แท้จริง
การกำหนดบทบาทอาจใช้เวลาสองสามนาทีกว่าจะมีผล หากการเรียกครั้งแรกล้มเหลวด้วยข้อผิดพลาดด้าน
การอนุญาต ให้รอสักครู่แล้วลองอีกครั้ง

---

## 8. ขั้นตอนที่ 5: ตรวจสอบและดำเนินงาน

ใช้คำสั่ง **แบบอ่านอย่างเดียว** เพื่อดูว่า Foundry วางเอเจนต์ของคุณไว้อย่างไร Foundry จัดการ
ทรัพยากรเหล่านี้ ดังนั้นให้ดูได้แต่อย่าเปลี่ยนแปลง

เครื่องมือ Kubernetes ทั้งสามรายการ (`az aks get-credentials`, `kubelogin` และ `kubectl`) ต้องใช้
ไฟล์ **kubeconfig เดียวกันทั้งหมด**. บทเรียนนี้ใช้ไฟล์เฉพาะเพื่อป้องกันไม่ให้คำสั่งเปลี่ยนบริบทของคลัสเตอร์
อื่น ๆ ของคุณ และตั้งค่า `KUBECONFIG` เพื่อให้เครื่องมือทุกตัวค้นหาไฟล์นี้เจอ ตัวแปรสภาพแวดล้อม
จะมีผลเฉพาะในเชลล์ปัจจุบัน ดังนั้นให้เรียกใช้คำสั่งเหล่านี้ทั้งหมดในเซสชันเดียวกัน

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

ในรายการเนมสเปซ ให้มองหา `foundry-system` และเนมสเปซของโปรเจ็กต์ของคุณ โดย
`foundry-router` บริการควรมี IP ของ load balancer (ไม่ใช่ `<pending>`) และพ็อดควร
มีสถานะเป็น `Ready`โฟลเดอร์ `.azure/` นี้ถูก git เพิกเฉย ดังนั้น kubeconfig จะไม่ถูกนำไปใส่ในคอมมิต

อ่านบันทึกของเอเจนต์ผ่าน Foundry โดยใช้ ID เซสชันที่พิมพ์ออกมาโดย `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

บน AKS การสังเกตการณ์มีสองชั้น Foundry จะบันทึก **การติดตามการเรียกใช้ฝั่งบริการ** ไปยัง
ทรัพยากร Application Insights ที่เชื่อมต่อกับโปรเจ็กต์ของคุณ **คุณ** ต้องรับผิดชอบดูแลโหนด
Kubernetes เครือข่าย รีจิสทรี และสถานะพื้นที่จัดเก็บ รวมถึง OpenTelemetry collector ที่คุณเรียกใช้

**การแก้ไขปัญหา**

| อาการ | สิ่งที่ควรตรวจสอบ |
|---|---|
| `azd provision` หรือการติดตั้งส่วนขยายหมดเวลา | กฎขาออกสำหรับส่วนขยาย AKS และปลายทาง Microsoft Container Registry |
| `azd provision` ล้มเหลวพร้อมข้อผิดพลาดด้านสิทธิ์ | คุณต้องมี Owner หรือ Contributor พร้อม Role Based Access Control Administrator มิฉะนั้นให้ผู้ดูแลระบบ [จัดเตรียมทรัพยากรด้วยตนเอง](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| การเรียกใช้ล้มเหลวด้วยข้อผิดพลาดด้านการอนุญาตโมเดล | บทบาทนี้กำหนดให้กับ **อินสแตนซ์เอเจนต์** principal และกำหนดขอบเขตให้กับ **บัญชีที่โฮสต์โมเดล**; รอให้การเปลี่ยนแปลงมีผล |
| ยังไม่มี `instance_identity.principal_id` ในขณะนี้ | การปรับใช้ยังไม่เสร็จ รอแล้วเรียกใช้ `azd ai agent show --output json` และ `azd ai agent doctor` |
| Foundry เชื่อมต่อกับคลัสเตอร์ไม่ได้ | `foundry-router` มี IP ของ load balancer กฎขาเข้าตรงกับ IP นั้น และภูมิภาคนี้ไม่อยู่ในรายการปัญหาที่ทราบ |
| ไม่รู้จักการตั้งค่า AKS โดย `azd` | คุณตั้งค่า `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` ใน **เชลล์** นั้น และ `microsoft.foundry` ส่วนขยายของคุณรองรับ BYO AKS (ตัวอย่างอย่างเป็นทางการระบุว่าบันเดิลมาตรฐานอาจยังไม่มีความสามารถตัวอย่างนี้) |
| `kubectl` แสดงคลัสเตอร์ผิดรายการหรือขอให้คุณลงชื่อเข้าใช้ | `KUBECONFIG` ชี้ไปยังไฟล์ของบทเรียน **ในเชลล์นี้**. เรียกใช้ `kubectl config current-context`จากนั้นเรียกใช้ `kubelogin convert-kubeconfig -l azurecli` อีกครั้ง |

ดู
[คู่มือการแก้ไขปัญหา](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
อย่างเป็นทางการเพื่อวินิจฉัยปัญหาเพิ่มเติม

ดูข้อมูลเกี่ยวกับเกณฑ์ประเมิน pull request การทดสอบ smoke test และการเลื่อนเวอร์ชันเอเจนต์แบบเป็นขั้นตอนได้ที่
[บทเรียนที่ 13: CI/CD สำหรับเอเจนต์](../lesson-13-agent-cicd/README.md).

ดูข้อมูลเกี่ยวกับเกณฑ์ประเมิน pull request การทดสอบ smoke test และการเลื่อนเวอร์ชันเอเจนต์แบบเป็นขั้นตอนได้ที่
[บทเรียนที่ 13: CI/CD สำหรับเอเจนต์](../lesson-13-agent-cicd/README.md).

---

## 9. ล้างทรัพยากร

โหนด AKS รีจิสทรี พื้นที่จัดเก็บ และการปรับใช้โมเดลจะยังคงมีค่าใช้จ่ายจนกว่าคุณจะลบ
ทรัพยากรเหล่านี้ เมื่อเสร็จแล้ว ให้ทำตามกระบวนการที่องค์กรอนุมัติ เช่น ลบ
กลุ่มทรัพยากรที่เก็บทรัพยากร Foundry

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

หากสร้างคลัสเตอร์ AKS สำหรับบทเรียนนี้ ให้ลบคลัสเตอร์แยกต่างหาก และลบไฟล์
kubeconfig ในเครื่องเพื่อไม่ให้เหลือข้อมูลประจำตัวของคลัสเตอร์ อย่าลบทรัพยากรที่คุณไม่ได้เป็นเจ้าของ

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

จากรากของที่เก็บโค้ด

```bash
python -m unittest -v tests.test_aks_hosting
```

การทดสอบจะตรวจสอบข้อกำหนดเบื้องต้นทั้งหมด (และตรวจสอบว่าแต่ละข้อสามารถทำให้ล้มเหลวได้)ทั้งการสะกดคุณสมบัติของ Azure CLI และ
ARM REST รายงานจะไม่พิมพ์ ID ทรัพยากร และค่าคงที่ของ manifest
(เชื่อมต่อ AKS ปรับใช้คอนเทนเนอร์ และไม่มี `codeConfiguration`)รวมถึงตรวจสอบว่าเอเจนต์เริ่มทำงานและตอบกลับ
`/readiness` ภายในโพรเซส นอกจากนี้ CI ยังเรียกใช้ `azd ai agent doctor --local-only` กับ manifest ด้วย

---

## แบบฝึกหัดภาคปฏิบัติ

1. **หาจุดผิดพลาด.** บันทึกผลลัพธ์ของ `az aks show` สำหรับคลัสเตอร์ทดสอบ แล้วเรียกใช้การตรวจสอบก่อนเริ่มต้น
   แก้ไขการตรวจสอบแต่ละข้อที่ไม่ผ่าน หรืออธิบายว่าเหตุใดจึงแก้ไขในคลัสเตอร์ที่มีอยู่ไม่ได้
2. **เลือกโฮสต์.** สำหรับ (กรณี) เดโมแฮ็กกาธอน (กรณี) ธนาคารที่มีนโยบายกำหนดให้การประมวลผลทั้งหมดอยู่ภายใน
   Kubernetes ในการสมัครใช้งานของตนเอง และ (กรณี) ทีมที่ไม่มีความเชี่ยวชาญด้าน Kubernetes ให้ตัดสินใจเลือกระหว่าง
   โฮสต์ที่ Foundry จัดการกับคลัสเตอร์ AKS ของคุณเอง พร้อมให้เหตุผลประกอบ
3. **อ่าน manifest.** ใน `azure.yaml`ให้หาบรรทัดที่กำหนดว่าเอเจนต์จะทำงานที่ใด จะเกิดอะไรขึ้นกับ
   ค่าเดียวกันนี้ `azure.yaml` หากคุณลบบรรทัดนั้น
4. **ทำความเข้าใจข้อมูลระบุตัวตน.** สำหรับแต่ละขั้นตอน (การดึงอิมเมจ สแนปช็อตเซสชัน การเรียกโมเดล และการติดตั้ง
   ส่วนขยาย Foundry)ให้ระบุข้อมูลระบุตัวตนที่ดำเนินการนั้น
5. **แปลงเอเจนต์จาก Lesson 4.** คุณต้องเปลี่ยนอะไรใน `azure.yaml` ของ Lesson 4 เพื่อปรับใช้
   เอเจนต์บน AKS และคุณจะสูญเสียฟีเจอร์ใดของ Lesson 4 ไปบ้าง

---

## แหล่งข้อมูล

- [โฮสต์เอเจนต์บนคลัสเตอร์ AKS ของคุณเอง (ตัวอย่าง)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [คู่มือเริ่มต้นฉบับย่อ: ปรับใช้เอเจนต์ที่โฮสต์บน AKS (ตัวอย่าง)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [ข้อกำหนดเบื้องต้นและข้อกำหนดของ AKS (ตัวอย่าง)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [สถาปัตยกรรมและทรัพยากร (ตัวอย่าง)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [ความพร้อมใช้งานและข้อจำกัดของฟีเจอร์ (ตัวอย่าง)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [กำหนดค่าเครือข่ายและกฎไฟร์วอลล์สำหรับ BYO-AKS (ตัวอย่าง)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [จัดเตรียมทรัพยากรสำหรับเอเจนต์ที่โฮสต์บนคลัสเตอร์ AKS ของคุณด้วยตนเอง](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [แก้ไขปัญหาเอเจนต์ที่โฮสต์บนคลัสเตอร์ AKS ของคุณเอง](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [ตัวอย่างอย่างเป็นทางการ: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [เอเจนต์ที่โฮสต์ใน Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [เอกสารประกอบ Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ปฏิเสธความรับผิดชอบ**:
เอกสารนี้ได้รับการแปลโดยใช้บริการแปลภาษา AI [Co-op Translator](https://github.com/Azure/co-op-translator) ขณะที่เราพยายามให้ความถูกต้อง โปรดทราบว่าการแปลโดยอัตโนมัติอาจมีข้อผิดพลาดหรือความไม่ถูกต้อง เอกสารต้นฉบับในภาษาต้นทางควรถูกพิจารณาเป็นแหล่งข้อมูลที่เชื่อถือได้ สำหรับข้อมูลที่สำคัญ แนะนำให้ใช้การแปลโดยมนุษย์มืออาชีพ เราไม่รับผิดชอบต่อความเข้าใจผิดหรือการตีความที่ผิดพลาดที่เกิดขึ้นจากการใช้การแปลนี้
<!-- CO-OP TRANSLATOR DISCLAIMER END -->