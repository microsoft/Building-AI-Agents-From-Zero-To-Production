# Bài học 8: Tác tử được lưu trữ trên cụm AKS của riêng bạn (Bản xem trước)

Trong [Bài học 4](../lesson-4-agentdeployment/README.md) bạn đã triển khai một tác tử được lưu trữ và Microsoft
Foundry đã chạy tác tử đó cho bạn. Trong [Bài học 5](../lesson-5-hosted-agents-production/README.md) bạn
đã tìm hiểu cách quản trị tác tử. Với nhiều nhóm, dừng ở đó là lựa chọn phù hợp.

Một số tổ chức có thêm một yêu cầu: **khối lượng công việc của tác tử phải chạy trong
ranh giới Kubernetes mà họ đang vận hành**, với mạng, chính sách, hoạt động giám sát và
lập kế hoạch dung lượng riêng. Tính năng **tác tử được lưu trữ trên cụm AKS của riêng bạn** của Foundry, còn được gọi là
**mang AKS của riêng bạn (BYO AKS)**, được xây dựng cho trường hợp này. Tác tử của bạn chạy trên một cụm
Azure Kubernetes Service (AKS) mà bạn sở hữu, còn **Foundry Agent Service vẫn là nơi bạn
triển khai, quản lý phiên bản và gọi tác tử**.

> **Bản xem trước.** Tác tử được lưu trữ trên cụm AKS của riêng bạn đang ở giai đoạn **xem trước công khai**. Các
> [Điều khoản Sử dụng Bổ sung cho Bản xem trước Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> được áp dụng; bộ tính năng có thể thay đổi và mẫu chính thức của Microsoft được mô tả là *không phải* một mẫu
> sẵn sàng cho môi trường sản xuất. Tính năng này cũng cần một gói đăng ký và khu vực được bật cho
> bản xem trước. Các nút AKS, triển khai mô hình, sổ đăng ký vùng chứa, bộ nhớ và dữ liệu đo từ xa đều
> **phát sinh chi phí Azure**.

> **Nội dung đã được kiểm chứng trong kho lưu trữ này.** Công cụ kiểm tra trước, tác tử mẫu,
> tệp kê khai và các bài kiểm thử trong bài học này được kiểm tra bằng CI ngoại tuyến mà không cần tài khoản Azure.
> Ảnh vùng chứa đã được dựng cục bộ: `/readiness` trả về HTTP 200 và kiểm tra tình trạng Docker
> đã đạt. Quy trình làm việc do GitHub lưu trữ vẫn chưa được chạy. Các bước
> cấp phát, triển khai và xác minh cụm tuân theo Microsoft Learn và
> mẫu chính thức, nhưng khóa học này **chưa chạy các bước đó từ đầu đến cuối**: vì chúng cần một gói đăng ký được bật bản xem trước
> và các nút AKS tính phí. Cụ thể, `gpt-5.1` việc triển khai bằng
> `FoundryChatClient` là lựa chọn của khóa học này; mẫu chính thức sử dụng `gpt-oss-120b`. Hãy kiểm tra
> [bài viết về tình trạng sẵn có của tính năng](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> để biết trạng thái hiện tại trước khi lập kế hoạch dựa trên một tính năng.

## Mục tiêu học tập

Sau khi hoàn thành bài học này, bạn sẽ có thể:

- Quyết định khi nào nên lưu trữ tác tử trên **cụm AKS của riêng bạn** thay vì dùng dịch vụ lưu trữ do Foundry quản lý.
- Giải thích **ai vận hành phần nào** (Foundry, bạn và Azure) và những **danh tính** nào có liên quan.
- Liệt kê các **giới hạn** của bản xem trước có ảnh hưởng đến thiết kế trước khi bạn bắt đầu xây dựng.
- **Kiểm tra cụm AKS** theo các yêu cầu đã công bố bằng một công cụ kiểm tra trước có thể chạy được.
- Đọc một `azure.yaml` kết nối dự án Foundry với cụm và triển khai một **vùng chứa**
  tác tử được lưu trữ.
- Triển khai, gọi và giám sát tác tử, đồng thời biết những phần nào bạn phải tự giám sát.

---

## Điều kiện tiên quyết

1. Đã hoàn thành [Bài học 4](../lesson-4-agentdeployment/README.md) (bạn đã biết tác tử được lưu trữ là gì)
   và đã đọc [Bài học 5](../lesson-5-hosted-agents-production/README.md).
2. Một gói đăng ký và khu vực Azure **được bật cho bản xem trước BYO AKS**. Để cho phép Foundry tạo
   các danh tính hỗ trợ và việc gán vai trò, tài khoản của bạn cần có **Owner**, hoặc
   **Contributor** cùng với **Role Based Access Control Administrator**, trên gói đăng ký.
   Quản trị viên có thể cấp phát trước các tài nguyên này; xem
   [chuẩn bị tài nguyên thủ công](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Hạn mức cho một triển khai `gpt-5.1` Global Standard và cho nhóm nút tác tử AKS.
4. Công cụ cục bộ: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 trở lên**, Python 3.13,
   `kubectl` và Azure `kubelogin`.
5. Các tiện ích mở rộng mà bản xem trước sử dụng:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Đối với các phần ngoại tuyến của bài học này (công cụ kiểm tra trước và các bài kiểm thử) bạn chỉ cần các
phần phụ thuộc của khóa học từ thư mục gốc của kho lưu trữ (`python -m pip install -r requirements.txt`).

---

## 1. Vì sao lưu trữ tác tử trên cụm AKS của riêng bạn?

Hãy xem đây là việc lựa chọn **nơi đặt tài nguyên tính toán**. Mã tác tử, giao thức Responses và
cách bạn gọi tác tử vẫn giữ nguyên. Chỉ có quyền sở hữu các máy bên dưới thay đổi.

| Chọn... | Khi nào |
|---|---|
| **Dịch vụ lưu trữ do Foundry quản lý** (Bài học 4 và 5) | Bạn muốn giảm tối đa công việc vận hành. Microsoft chạy hạ tầng lưu trữ. Đây là lựa chọn mặc định và có nhiều tính năng nhất. |
| **Cụm AKS của riêng bạn** (bài học này) | Chính sách yêu cầu khối lượng công việc chạy trong ranh giới Kubernetes của bạn; bạn đã có quy trình quản trị AKS, mạng, giám sát và dung lượng; hoặc bạn cần mạng, danh tính, bộ nhớ và sổ đăng ký do khách hàng quản lý cho tài nguyên tính toán của tác tử. |

Trách nhiệm được **chia sẻ**:

| Microsoft quản lý | Bạn quản lý |
|---|---|
| Foundry Agent Service và các API của dịch vụ | Cụm AKS, nhóm nút, phiên bản Kubernetes và ảnh nút |
| Triển khai và cập nhật các thành phần Foundry được cài đặt trong cụm của bạn | Mạng ảo, DNS, tuyến đường, tường lửa và điểm cuối riêng tư |
| Điều phối tác tử và định tuyến lệnh gọi đã xác thực | Danh tính được quản lý, việc gán vai trò, bộ nhớ và Azure Container Registry |
| Tình trạng của dịch vụ Foundry | Mã tác tử, ảnh vùng chứa, dung lượng cụm và hoạt động giám sát của riêng bạn |

> **Điểm chính:** BYO AKS chuyển **công việc vận hành** sang cho bạn. Nếu không ai trong nhóm muốn vá các
> ảnh nút và điều chỉnh kích thước nhóm nút, hãy tiếp tục dùng dịch vụ lưu trữ do Foundry quản lý.

---

## 2. Cách thức hoạt động

Foundry vẫn là **điểm truy cập dịch vụ**. Tác tử chạy dưới dạng khối lượng công việc Kubernetes trong một
nhóm nút chuyên dụng, được cô lập trong cụm của bạn. Các thành phần do Foundry cài đặt (một tiện ích mở rộng AKS)
chuyển đổi việc triển khai tác tử thành tài nguyên Kubernetes và định tuyến yêu cầu đến chúng.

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

Năm danh tính giúp tách biệt trách nhiệm. Biết rõ danh tính nào là danh tính nào sẽ tiết kiệm hàng giờ
gỡ lỗi:

| Danh tính | Mục đích |
|---|---|
| **Bạn (người vận hành)** | Tạo cấu hình lưu trữ và triển khai tác tử. Không được dùng bởi tác tử đang chạy. |
| **Danh tính được quản lý của dịch vụ lưu trữ** | Foundry dùng danh tính này để cài đặt và quản lý các thành phần Foundry trong cụm của bạn. |
| **Danh tính được quản lý của khối lượng công việc** | Được khối lượng công việc của tác tử sử dụng để truy cập bộ nhớ lưu ảnh chụp phiên. |
| **Danh tính kubelet của AKS** | Xác thực nút khi nút tải ảnh tác tử của bạn từ Azure Container Registry. Vùng chứa tác tử không tự tải ảnh của nó. |
| **Danh tính phiên bản tác tử** | Danh tính của chính tác tử đã triển khai. Danh tính này cần quyền truy cập vào **mô hình**. |

Các phiên của tác tử được tạm dừng và tiếp tục bằng cách lưu trữ thư mục chính của mỗi phiên vào
tài khoản lưu trữ **mà bạn sở hữu**. Microsoft quản lý nội dung trong đó; nội dung có thể bị thay đổi hoặc xóa
mà không cần thông báo. Hãy xem đây là trạng thái của nền tảng, không phải nơi lưu trữ dữ liệu của riêng bạn.

Đọc toàn bộ [bài viết về kiến trúc](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
để tìm hiểu về luồng mạng, TLS nội bộ và cách xử lý chứng chỉ.

---

## 3. Kiểm tra các giới hạn trước khi xây dựng

Nhiều tính năng của tác tử được lưu trữ hoạt động giống nhau với cả hai lựa chọn lưu trữ, nhưng không phải tất cả. Hãy lập kế hoạch
dựa trên những khác biệt này (trạng thái tính đến bản xem trước tháng 12 năm 2026; luôn kiểm tra lại
[bài viết về tình trạng sẵn có của tính năng](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Không được hỗ trợ trong bản xem trước:**

- **Triển khai từ mã nguồn.** Tính năng của Bài học 4 `azure.yaml` sử dụng `codeConfiguration`. Trên AKS, bạn
  phải cung cấp một **ảnh vùng chứa** thay vào đó; đó là lý do bài học này có riêng
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Xuất bản trực tiếp lên Microsoft 365 Copilot và Teams.
- Lệnh tính toán phiên và các cổng phiên được công khai.
- Quản trị Azure Policy cho lưu lượng đi ra, ảnh chụp bộ nhớ khi khởi động và danh mục kỹ năng riêng tư.
- Bộ **Microsoft Copilot**. là môi trường chạy dành cho các tác tử lời nhắc (xem
  [Bài học 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  nên không áp dụng ở đây.

**Có sẵn, nhưng có khác biệt:**

- Số phiên đồng thời phụ thuộc vào **dung lượng nhóm nút**, chứ không bị giới hạn cố định bởi nền tảng.
- Có chính sách lưu lượng mạng đi ra, ngoại trừ các tiêu đề dựa trên bí mật.
- Terraform hoạt động dưới dạng **độc lập** Terraform, nhưng không thông qua `azd`.
- Các sổ đăng ký bên thứ ba (JFrog, Harbor) hoạt động thông qua một trình cung cấp thông tin xác thực Kubernetes mà bạn
  cài đặt trên các nút.

**Sự cố đã biết:** tại Japan West, Poland Central, Switzerland West, UK West và West Central US,
lưu lượng từ Foundry đến cụm của bạn sử dụng mạng **công khai** ngay cả khi có mạng ảo
tùy chỉnh.

---

## 4. Bước 1: Kiểm tra cụm của bạn

Một cụm gần đạt yêu cầu vẫn có thể gặp lỗi muộn và khó phát hiện. Bản xem trước yêu cầu các thiết lập cụ thể, vì vậy
hãy kiểm tra chúng trước. Bài học này có kèm [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), một công cụ nhỏ
đọc kết quả đầu ra của `az aks show` và báo cáo từng yêu cầu đã công bố là **ĐẠT**, **KHÔNG ĐẠT**
hoặc **CẢNH BÁO**.

| Khu vực | Yêu cầu |
|---|---|
| Cụm | AKS **Standard** (không phải Automatic), Kubernetes **1.31 trở lên**, danh tính được quản lý (không phải dịch vụ chính) |
| Mạng | **Azure CNI Overlay** hoặc **Azure CNI Pod Subnet**, có bật **chính sách mạng** kubenet và Azure CNI Node Subnet không đáp ứng yêu cầu (kubenet và Azure CNI Node Subnet không đáp ứng yêu cầu) |
| Danh tính | **OIDC issuer** và **Workload Identity** được bật |
| Nhóm tác tử | một nhóm **User** chuyên dụng trên **Azure Linux** có **`KataVmIsolation`**, ít nhất một nút, ảnh nút phiên bản `AKSAzureLinux-V3katagen2-202608.14.0` trở lên và nhãn `agents.ai.azure.com/sandbox-node=true` |
| Trạng thái | Cụm **và** nhóm tác tử đều báo cáo `Succeeded` |
| Khu vực | Cụm nằm trong **cùng khu vực** với tài khoản Foundry, trong cùng một gói đăng ký |

Chạy công cụ trên cụm của bạn (chỉ đọc, công cụ chỉ gọi `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Hoặc chạy trên đầu ra đã lưu, hoàn toàn không cần truy cập Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Đây là kết quả của một cụm có một vài lỗi (đây là ví dụ tổng hợp):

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

Mã thoát là `0` khi không có lỗi, `1` khi có yêu cầu không đạt và `2` khi không thể đọc cụm
để bạn có thể dùng công cụ trong quy trình. Công cụ không bao giờ in mã gói đăng ký hoặc mã tài nguyên.

> **Kết quả đạt là điều kiện cần, nhưng chưa đủ.** Công cụ không kiểm tra mạng và
> quy tắc tường lửa, quyền, hạn mức hoặc việc bật bản xem trước.

Bạn không có cụm tương thích? Kho lưu trữ mẫu chính thức,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
có kèm một `provision_aks` tập lệnh tạo cụm (Azure CNI Overlay, OIDC, Workload Identity
và nhóm nút hộp cát Kata). Hãy chạy một lần mà không có `-Apply` để xem lại kế hoạch trước, rồi chạy
công cụ kiểm tra trước trên kết quả.

---

## 5. Bước 2: Lập kế hoạch mạng và quyền

Foundry phải truy cập được cụm của bạn và tác tử phải truy cập được các phần phụ thuộc. Hãy xem xét
[các quy tắc mạng và tường lửa](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**trước khi** cấp phát. Những điểm thường quan trọng nhất:

- **Lưu lượng vào.** Foundry truy cập `foundry-router` dịch vụ trong cụm. Với mạng riêng tư, hãy cho phép TCP 443 từ mạng con được ủy quyền cho Foundry
  một mạng con (có kích thước `/27` hoặc lớn hơn
  được ủy quyền cho `Microsoft.App/environments`) bộ cân bằng tải nội bộ của nó. Nếu tài khoản Foundry của bạn
  không sử dụng tính năng chèn mạng ảo riêng tư (và ở các khu vực gặp sự cố đã biết bên dưới),
  Foundry sẽ dùng bộ cân bằng tải **công khai** thay thế: cho phép TCP 443 đến địa chỉ IP của bộ cân bằng tải từ
  `AzureMachineLearning` thẻ dịch vụ (`AzureCloud` tại East US 2 và Sweden Central), và không
  đặt proxy hoặc tường lửa ứng dụng web chấm dứt TLS ở phía trước.
- **Lưu lượng ra.** Cho phép tiện ích mở rộng AKS, Microsoft Container Registry, Microsoft Entra ID,
  sổ đăng ký của bạn, bộ nhớ lưu ảnh chụp phiên, dữ liệu đo từ xa và các điểm cuối Foundry. Không áp dụng
  kiểm tra TLS cho mặt phẳng điều khiển AKS, Microsoft Container Registry hoặc đăng nhập Entra.
- **Chặn các điểm cuối này có thể khiến quá trình cấp phát hoặc cập nhật tiện ích mở rộng bị hết thời gian chờ**, vì vậy một
  bị đình trệ `azd provision` thường là do sự cố tường lửa.

---

## 6. Bước 3: Đọc tác tử và tệp kê khai

Mẫu được cố ý giữ nhỏ để phần **lưu trữ** mới là nội dung bài học, không phải tác tử.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** là một tác tử Microsoft Agent Framework thông thường, được cung cấp qua
`ResponsesHostServer`, giống hệt Bài học 4. Điểm khác biệt duy nhất là có thêm một công cụ,
`describe_runtime`, cung cấp thông tin về tiến trình đang phản hồi (tên máy chủ, phiên bản Python
và liệu các biến dịch vụ Kubernetes có hiện diện hay không). Chỉ dẫn yêu cầu mô hình báo cáo
chỉ những gì công cụ trả về, vì vậy tác nhân không bao giờ *tuyên bố* rằng nó chạy trên AKS mà không có bằng chứng.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** tạo image. Image của hosted agent phải lắng nghe
trên cổng **8088** và phản hồi `/readiness`, như trong Bài 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** là nơi BYO AKS xuất hiện. Có ba phần quan trọng:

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

- `agentHosting.clusterResourceId` cho biết `azd` cụm nào sẽ kết nối với dự án Foundry.
  Nếu thiếu nó, `azd` sẽ không tạo kết nối đó. (Nếu bạn tạo tài nguyên Foundry trong
  Azure portal và chọn **Connected AKS cluster**, thì portal sẽ tạo kết nối và bạn
  xóa khối này.)
- `docker` với `remoteBuild: true` triển khai một **container**. Không có `codeConfiguration`,
  vì triển khai từ mã nguồn không được hỗ trợ trên AKS.
- Việc triển khai mô hình là `gpt-5.1`, tiêu chuẩn của khóa học. Mẫu chính thức của Microsoft sử dụng
  `gpt-oss-120b` và chuyển sang dùng các thư viện máy khách cho lựa chọn đó; mẫu này giữ nguyên
  `FoundryChatClient` như phần còn lại của khóa học.

> **Lưu ý.** Tài khoản Foundry và cụm AKS phải ở **cùng khu vực** và cùng
> đăng ký. Đặt `AZURE_LOCATION` thành khu vực của cụm.

---

## 7. Bước 4: Cấp phát và triển khai

Chạy các lệnh này từ `lesson-8-hosted-agents-on-aks`. Chúng tạo ra các tài nguyên tính phí. Thay thế
các giá trị giữ chỗ bằng giá trị của bạn và **không bao giờ commit chúng**; `azd` lưu các giá trị môi trường trong
một thư mục bị git bỏ qua `.azure/` .

**1. Bật tính năng xem trước trong shell chạy `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Tạo môi trường và trỏ môi trường đó đến cụm của bạn:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Cấp phát Foundry (tài khoản, dự án, mô hình và kết nối AKS), sau đó triển khai tác nhân:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Tiếp tục khi JSON có chứa `instance_identity.principal_id`. Đó là **phiên bản tác nhân
định danh** từ Bước 2.

**4. Cấp quyền truy cập mô hình cho tác nhân.** Tiện ích mở rộng không tự gán vai trò này cho bạn. Hãy dùng
định danh **phiên bản tác nhân** chứ không phải định danh lưu trữ hoặc khối lượng công việc, đồng thời giới hạn phạm vi ở
tài khoản Foundry lưu trữ bản triển khai mô hình:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Kiểm tra trạng thái sẵn sàng và trò chuyện với tác nhân:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Câu trả lời thứ hai cần có `ORCHID`, cho thấy phiên Foundry vẫn giữ lại
cuộc trò chuyện. `azd ai agent doctor` không kiểm tra các lệnh gọi mô hình, vì vậy lệnh invoke mới là phép thử thực sự.
Việc gán vai trò có thể mất vài phút để được áp dụng; nếu lệnh gọi đầu tiên thất bại với lỗi
ủy quyền, hãy chờ rồi thử lại.

---

## 8. Bước 5: Xác minh và vận hành

Dùng các lệnh **chỉ đọc** để xem Foundry đã bố trí tác nhân của bạn như thế nào. Foundry quản lý các
tài nguyên này, vì vậy chỉ xem chứ đừng thay đổi.

Ba công cụ Kubernetes (`az aks get-credentials`, `kubelogin` và `kubectl`) phải cùng sử dụng
một **tệp kubeconfig**. Bài học này dùng một tệp riêng để các lệnh không thể thay đổi ngữ cảnh của
cụm khác, đồng thời đặt `KUBECONFIG` để mọi công cụ đều tìm thấy tệp đó. Biến môi trường
chỉ tồn tại trong shell hiện tại, vì vậy hãy chạy tất cả các lệnh này trong cùng một phiên.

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

Trong danh sách không gian tên, hãy tìm `foundry-system` và không gian tên của dự án. Dịch vụ
`foundry-router` cần có địa chỉ IP của bộ cân bằng tải (chứ không phải `<pending>`) và pod của dịch vụ phải
ở trạng thái `Ready`. Thư mục `.azure/` bị git bỏ qua, vì vậy tệp kubeconfig sẽ không bao giờ bị đưa vào commit.

Đọc nhật ký của chính tác nhân thông qua Foundry, bằng ID phiên được in ra bởi `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Trên AKS, khả năng quan sát có hai lớp. Foundry ghi lại **dấu vết lệnh gọi ở phía dịch vụ** vào tài nguyên
Application Insights được kết nối với dự án của bạn. **Bạn** chịu trách nhiệm về tình trạng của nút,
Kubernetes, mạng, registry và bộ nhớ, cũng như mọi bộ thu thập OpenTelemetry mà bạn chạy.

**Khắc phục sự cố**

| Triệu chứng | Kiểm tra |
|---|---|
| `azd provision` hoặc quá trình cài đặt tiện ích mở rộng hết thời gian chờ | Các quy tắc lưu lượng đi ra cho tiện ích mở rộng AKS và các điểm cuối Microsoft Container Registry |
| `azd provision` thất bại với lỗi quyền | Bạn cần quyền Owner hoặc Contributor cùng với Role Based Access Control Administrator. Nếu không, hãy nhờ quản trị viên [chuẩn bị tài nguyên theo cách thủ công](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Lệnh invoke thất bại do lỗi ủy quyền mô hình | Vai trò được gán cho **định danh** phiên bản tác nhân và giới hạn phạm vi ở **tài khoản lưu trữ mô hình**; chờ cho đến khi thay đổi được áp dụng |
| Chưa có `instance_identity.principal_id` vẫn chưa | Quá trình triển khai chưa hoàn tất. Hãy chờ rồi chạy lại `azd ai agent show --output json` và `azd ai agent doctor` |
| Foundry không thể kết nối với cụm | `foundry-router` có địa chỉ IP của bộ cân bằng tải, quy tắc truy cập vào khớp với địa chỉ đó và khu vực không nằm trong danh sách sự cố đã biết |
| Cài đặt AKS không được `azd` | nhận diện. Bạn đã đặt `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` trong **shell đó, và** tiện ích mở rộng của bạn có hỗ trợ BYO AKS `microsoft.foundry` tài liệu mẫu chính thức lưu ý rằng gói tiêu chuẩn có thể chưa bao gồm chức năng xem trước (mẫu chính thức lưu ý rằng gói tiêu chuẩn có thể chưa bao gồm chức năng xem trước) |
| `kubectl` hiển thị sai cụm hoặc yêu cầu bạn đăng nhập | `KUBECONFIG` trỏ đến tệp của bài học **trong shell này**. Chạy `kubectl config current-context`, sau đó chạy `kubelogin convert-kubeconfig -l azurecli` một lần nữa |

Xem
[hướng dẫn khắc phục sự cố](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
chính thức để tìm hiểu thêm về chẩn đoán.

Để biết về cổng đánh giá pull request, kiểm thử smoke và quảng bá phiên bản tác nhân theo từng giai đoạn, hãy xem
[Bài 13: CI/CD cho tác nhân](../lesson-13-agent-cicd/README.md).

Để biết về cổng đánh giá pull request, kiểm thử smoke và quảng bá phiên bản tác nhân theo từng giai đoạn, hãy xem
[Bài 13: CI/CD cho tác nhân](../lesson-13-agent-cicd/README.md).

---

## 9. Dọn dẹp

Các nút AKS, registry, bộ nhớ và bản triển khai mô hình sẽ tiếp tục phát sinh chi phí cho đến khi bạn xóa
chúng. Khi hoàn tất, hãy làm theo quy trình đã được tổ chức của bạn phê duyệt, chẳng hạn như xóa
nhóm tài nguyên chứa các tài nguyên Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Xóa riêng cụm AKS nếu bạn tạo cụm cho bài học này, đồng thời xóa tệp
kubeconfig cục bộ để không còn thông tin xác thực của cụm. Đừng xóa tài nguyên không thuộc quyền sở hữu của bạn.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Kiểm thử các phần ngoại tuyến

Từ thư mục gốc của kho lưu trữ:

```bash
python -m unittest -v tests.test_aks_hosting
```

Các bài kiểm thử kiểm tra mọi yêu cầu tiên quyết (và xác nhận từng yêu cầu có thể thất bại), cả cách viết thuộc tính của Azure CLI và
ARM REST, đảm bảo báo cáo không bao giờ in ID tài nguyên, các bất biến của manifest
(kết nối AKS, triển khai container, không có `codeConfiguration`), đồng thời xác nhận tác nhân khởi động và trả lời
`/readiness` ngay trong tiến trình. CI cũng chạy `azd ai agent doctor --local-only` trên manifest.

---

## Bài tập thực hành

1. **Tìm lỗi.** Lưu kết quả đầu ra của `az aks show` cho một cụm thử nghiệm rồi chạy bước kiểm tra trước.
   Sửa từng bước kiểm tra thất bại hoặc giải thích vì sao bạn không thể thay đổi nó trên một cụm hiện có.
2. **Chọn nơi lưu trữ.** Với (trường hợp) buổi trình diễn hackathon, (trường hợp) ngân hàng có chính sách yêu cầu mọi tài nguyên tính toán phải nằm trong
   Kubernetes thuộc đăng ký của chính ngân hàng, và (trường hợp) một nhóm không có chuyên môn về Kubernetes, hãy quyết định giữa dịch vụ lưu trữ do Foundry quản lý và cụm AKS riêng, rồi giải thích lựa chọn của bạn.
   dịch vụ lưu trữ do Foundry quản lý và cụm AKS riêng, rồi giải thích lựa chọn của bạn.
3. **Đọc manifest.** Trong `azure.yaml`, hãy tìm dòng quyết định nơi tác nhân chạy. Điều gì
   xảy ra với cùng `azure.yaml` nếu bạn xóa dòng đó?
4. **Lập sơ đồ các định danh.** Với từng bước (kéo image, chụp ảnh nhanh phiên, gọi mô hình, cài đặt tiện ích mở rộng
   Foundry), hãy nêu định danh thực hiện bước đó.
5. **Chuyển đổi tác nhân của Bài 4.** Bạn cần thay đổi điều gì trong `azure.yaml` của Bài 4 để triển khai
   tác nhân trên AKS, và bạn sẽ mất những tính năng nào của Bài 4?

---

## Tài nguyên

- [Hosted agent trên cụm AKS của riêng bạn (bản xem trước)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Hướng dẫn nhanh: Triển khai hosted agent lên AKS (bản xem trước)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Điều kiện tiên quyết và yêu cầu đối với AKS (bản xem trước)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Kiến trúc và tài nguyên (bản xem trước)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Tính khả dụng và giới hạn của tính năng (bản xem trước)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Cấu hình mạng và quy tắc tường lửa cho BYO-AKS (bản xem trước)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Chuẩn bị thủ công các tài nguyên cho hosted agent trên cụm AKS của bạn](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Khắc phục sự cố hosted agent trên cụm AKS của riêng bạn](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Mẫu chính thức: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Hosted agent trong Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Tài liệu Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->