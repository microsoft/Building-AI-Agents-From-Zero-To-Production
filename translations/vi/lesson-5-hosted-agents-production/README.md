# Bài học 5: Tác tử được lưu trữ trong môi trường sản xuất — Lưu trữ, Bộ nhớ & Quản trị

Trong [Bài học 4](../lesson-4-agentdeployment/README.md) bạn đã triển khai
Tác tử **Developer Onboarding** dưới dạng Microsoft Foundry Hosted Agent và đặt giao diện ChatKit phía trước. Bài học đó
đã trả lời câu hỏi *"làm thế nào để triển khai một tác tử?"*. Bài học này trả lời những câu hỏi tiếp theo
trong môi trường doanh nghiệp: **Dữ liệu của tác tử được lưu ở đâu? Ai kiểm soát dữ liệu? Làm thế nào để đáp ứng các yêu cầu về tuân thủ,
mạng và quản trị?**

Ý tưởng quan trọng nhất trong bài học này là sự khác biệt giữa **Hosted Agent** và
**Capability Host** — hai khái niệm dễ nhầm lẫn nhưng giải quyết những
vấn đề hoàn toàn khác nhau.

## Mục tiêu học tập

Sau khi hoàn thành bài học này, bạn sẽ có thể:

- Giải thích **Hosted Agent** mang lại điều gì (thực thi do Microsoft quản lý) và những gì nó **không**.
- Chọn bên sở hữu khả năng điều phối: tác tử prompt, bộ khung Microsoft Copilot **(bản xem trước)** trong
  Foundry, hoặc mã của tác tử được lưu trữ của bạn.
- Giải thích **Capability Host** là gì và chính xác khi nào bạn cần nó.
- Chọn giữa **thiết lập tác tử cơ bản** (lưu trữ do Microsoft quản lý) và **thiết lập tác tử tiêu chuẩn**
  (tự cung cấp tài nguyên Azure).
- Tìm hiểu cách **lịch sử hội thoại, tệp tải lên và kho vectơ** được lưu trữ, cũng như cách
  chuyển hướng chúng đến Azure Cosmos DB, Azure Storage và Azure AI Search của riêng bạn.
- Áp dụng các biện pháp kiểm soát quản trị: chủ quyền dữ liệu, mạng riêng và **phê duyệt công cụ MCP được lưu trữ**.

---

## Điều kiện tiên quyết

1. Đã hoàn thành [Bài học 4](../lesson-4-agentdeployment/README.md) — bạn đã triển khai một tác tử được lưu trữ.
2. Một **dự án Microsoft Foundry** và một tài khoản Azure có quyền tạo tài nguyên
   (Cosmos DB, Storage, Azure AI Search) và gán vai trò trong đăng ký/và nhóm tài nguyên.
3. **Azure CLI** đã xác thực: `az login` (và `az account set --subscription <id>` nếu bạn có
   nhiều hơn một đăng ký).
4. Nếu làm theo quy trình cấp phát tùy chọn, **Azure CLI cùng Bicep** và hạn mức cho
   mô hình, SKU và khu vực đã chọn. Bài học này không yêu cầu cài đặt gói Python.

> Bài học này chủ yếu tập trung vào khái niệm và mặt phẳng điều khiển. Bạn có thể đọc từ đầu đến cuối mà không cần
> cấp phát tài nguyên, sau đó thực hiện các bài tập thực hành khi sẵn sàng cấu hình
> thiết lập tiêu chuẩn.

---

## 1. Hosted Agents: Foundry quản lý những gì cho bạn

Một **Hosted Agent** là tác tử có *môi trường thực thi* được Microsoft quản lý hoàn toàn
bởi Foundry Agent Service. Khi triển khai một hosted agent (như bạn đã làm trong Bài học 4), Foundry cung cấp:

- **Tính toán** — môi trường chạy thực thi mã và công cụ của tác tử.
- **Định cỡ tính toán** — Foundry quản lý việc cấp phát sandbox; trong Bài học 4, `azure.yaml` các yêu cầu
  CPU và bộ nhớ cho mỗi sandbox.
- **Danh tính** — danh tính được quản lý cho tác tử, giúp tác tử xác thực với Azure mà không cần bí mật.
- **Khả năng quan sát** — theo dõi và dữ liệu đo từ xa (xem phần khả năng quan sát trong Bài học 3).
- **Quản lý phiên** — nền tảng quản lý các phiên được lưu trữ. Bên gọi vẫn phải xác định
  hội thoại, nối chuỗi các phản hồi hoặc gửi lịch sử cần thiết cho lượt tiếp theo.

> **Điểm chính:** Bạn **không** cần cấu hình Capability Host chỉ để *chạy* một
> Hosted Agent. Tác tử được lưu trữ hoạt động ngay với hạ tầng do Microsoft quản lý.

> **Tùy chọn lưu trữ (bản xem trước).** Theo mặc định, Foundry cũng vận hành năng lực tính toán. Nếu
> tổ chức của bạn phải chạy khối lượng công việc của tác tử bên trong ranh giới Kubernetes của mình, Foundry có thể lưu trữ
> cùng một tác tử dạng container trên một **cụm AKS do bạn sở hữu**. Điều đó chuyển trách nhiệm vận hành cụm sang bạn
> và có khác biệt về tính năng. Xem [Bài học 8](../lesson-8-hosted-agents-on-aks/README.md).

### Vận hành một tác tử được lưu trữ đã triển khai

Từ **thư mục triển khai đã khởi tạo** trong Bài học 4, kiểm tra phiên bản và
điểm cuối có thể gọi của phiên bản đó. `show` cho biết phiên bản có đang hoạt động hay không; `endpoint show` cho biết cách máy khách có thể
truy cập phiên bản. Không lệnh nào gửi yêu cầu đến mô hình.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Dùng `agent_session_id` được trả về bởi `create` để thực hiện `SESSION_ID` bên dưới (Bash). Phiên này là
một sandbox được cô lập bằng máy ảo, **không phải** bản ghi hội thoại. Thông thường, lần gọi đầu tiên sẽ tạo một phiên cho bạn;
hãy tạo phiên rõ ràng khi cần đưa tệp vào trước yêu cầu đầu tiên.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` giải phóng năng lực tính toán đang chạy và giữ lại các tệp trong phiên thông thường; `delete` xóa
phiên cùng các tệp của phiên vĩnh viễn. Cả hai đều không thay thế việc xóa một hội thoại Responses.
Foundry mở rộng quy mô **theo từng phiên**, chứ không theo từng bản sao: mức phân bổ CPU và RAM trong Bài học 4 được tính phí
cho mỗi sandbox đang hoạt động, kể cả thời gian nhàn rỗi cho đến khi tạm ngưng. Kiểm tra [khả dụng theo khu vực của hosted agent
và giá cả](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
trước khi chọn khu vực triển khai. Bài tập này không cần bật tùy chọn xem trước nào.
Để tự động gọi tác tử theo lịch hoặc sự kiện, xem [Bài học 10: quy trình](../lesson-10-routines/README.md) (bản xem trước).
Để thiết lập cổng đánh giá yêu cầu kéo, kiểm thử khói, triển khai theo giai đoạn và quảng bá, xem
[Bài học 13: CI/CD cho Agents](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted Agent, prompt agent hay bộ khung Copilot?

Trong [Bài học 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), bạn đã chọn loại tác tử
trước khi chọn chi tiết triển khai. Một **Hosted Agent** nói về *nơi tác tử chạy*, nhưng
lựa chọn loại và môi trường chạy cũng xác định **bên nào sở hữu khả năng điều phối**. Foundry lưu trữ
không có nghĩa là mã của bạn do Foundry xác định luồng điều khiển.

| Lựa chọn trong Foundry | Bên nào sở hữu khả năng điều phối? | Những gì bạn duy trì | Hãy chọn khi |
|---|---|---|---|
| **Prompt agent** | Foundry điều phối mô hình đã cấu hình và các công cụ được hỗ trợ | Định nghĩa có phiên bản: mô hình, hướng dẫn và công cụ | Cấu hình đáp ứng được tác vụ |
| **Prompt agent với bộ khung Microsoft Copilot (bản xem trước)** | Microsoft vận hành vòng lặp được quản lý, công cụ, kỹ năng, không gian làm việc sandbox và tính năng ủy quyền tích hợp cho tác tử phụ | Định nghĩa prompt agent và các công cụ, kỹ năng đã được xem xét | Bạn cần xử lý nhiều bước bằng công cụ, kỹ năng, tệp hoặc lệnh mà không phải vận hành môi trường chạy |
| **Hosted agent** | Bạn sở hữu bộ khung và luồng điều khiển ứng dụng; Foundry quản lý việc lưu trữ | Mã, container, phần phụ thuộc, middleware và hành vi phục hồi | Bạn cần trạng thái tùy chỉnh, phân nhánh, phê duyệt của con người, bàn giao hoặc điều phối nhiều tác tử |

Bộ khung là một **lựa chọn môi trường chạy cho prompt agent**, chứ không phải một loại tác tử khác. Prompt agent
có hoặc không có bộ khung đều được gọi thông qua Responses API. Hãy chọn hosted agent nếu
bạn cần thay đổi bộ khung, phần phụ thuộc hoặc mô hình tiến trình thay vì cấu hình
vòng lặp được quản lý. Khả năng phục hồi khi chạy dài hạn cho hosted agent đã được cung cấp rộng rãi kể từ
**ngày 28 tháng 10 năm 2026**; ứng dụng của bạn vẫn cần điểm kiểm tra và biện pháp bảo vệ chống thực hiện hành động trùng lặp.
Tính năng này không tự bật chỉ bằng cách giữ lại một hội thoại.

> **Điểm chính:** Bộ khung Microsoft Copilot trong Foundry đang ở trạng thái **(bản xem trước)**. Chỉ chọn bộ khung này khi
> tạo tác tử; không hỗ trợ chuyển đổi một tác tử hiện có. Không hỗ trợ tự cung cấp mô hình,
> và Microsoft không khuyến nghị môi trường chạy xem trước này cho khối lượng công việc sản xuất.

Hãy xem quyết định về dữ liệu là một vấn đề riêng. **Capability Host** vẫn quyết định nơi lưu dữ liệu Agent Service được hỗ trợ,
bất kể bạn chọn loại tác tử nào; chúng không chọn công cụ điều phối.
Không gian làm việc hội thoại của bộ khung không thay thế cho việc lưu trữ đầu ra lâu dài, và
Capability Host không phải công tắc để chuyển hướng mọi tệp sandbox hoặc dữ liệu của công cụ bên ngoài.
Hãy xem xét ranh giới lưu trữ và phê duyệt của từng dịch vụ được kết nối.

Copilot Studio cũng cung cấp bộ khung Microsoft Copilot bên cạnh bộ khung tiêu chuẩn.
Tính năng soạn thảo bằng ngôn ngữ tự nhiên **(bản xem trước)**, về kỹ năng, hook, Code Interpreter gốc và bộ nhớ
**(bản xem trước)** có chính sách hỗ trợ riêng và được tính phí theo mức sử dụng bằng Copilot Credits.
Tính năng nâng cấp của Studio **(bản xem trước)** tạo một tác tử bộ khung mới từ tác tử tiêu chuẩn thay vì
chuyển đổi trực tiếp tác tử hiện có.
Đừng áp dụng các giới hạn xem trước hoặc giả định về thanh toán của Foundry cho nền tảng khác.

---

## 3. Hosted Agents và Capability Hosts

**Hosted Agents và Capability Hosts giải quyết các vấn đề khác nhau.**

**Hosted Agents** cung cấp môi trường thực thi do Microsoft quản lý, bao gồm năng lực tính toán, khả năng mở rộng,
danh tính, khả năng quan sát và quản lý phiên. Bạn **không** cần Capability Host chỉ để chạy
một Hosted Agent.

**Capability Hosts** chỉ cần thiết khi bạn muốn Agent Service sử dụng **tài nguyên thuộc sở hữu của khách hàng
thay** vì bộ nhớ do Microsoft quản lý. Nếu bạn hài lòng với mặc định về
lưu trữ do Microsoft quản lý, tìm kiếm vectơ và lưu trữ hội thoại, **thì không cần cấu hình
Capability Host.**

Nếu tổ chức của bạn yêu cầu **chủ quyền dữ liệu, biện pháp kiểm soát tuân thủ hoặc lưu trữ trong các tài nguyên
Azure Cosmos DB, Azure Storage Account và Azure AI Search của riêng bạn**, thì
bạn cấu hình Capability Hosts để kết nối Agent Service với các tài nguyên đó.
Hãy chọn mạng riêng biệt: mạng riêng được hỗ trợ với cả thiết lập cơ bản và tiêu chuẩn,
theo [các yêu cầu về mạng](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Tóm lại trong một câu:

> Một **Hosted Agent** nói về *nơi tác tử chạy*. Một **Capability Host** nói về *nơi
> dữ liệu của tác tử được lưu*.

| Mối quan tâm | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Năng lực tính toán / mở rộng quy mô / danh tính | ✅ Được cung cấp | — |
| Khả năng quan sát / theo dõi | ✅ Được cung cấp | — |
| Quản lý phiên hội thoại và chuỗi hội thoại | ✅ Được cung cấp | Chuyển hướng *nơi lưu trữ* |
| Nơi lưu lịch sử hội thoại | Do Microsoft quản lý theo mặc định | Azure Cosmos DB của bạn |
| Nơi lưu tệp đã tải lên | Do Microsoft quản lý theo mặc định | Azure Storage Account của bạn |
| Nơi lưu các embedding vectơ | Do Microsoft quản lý theo mặc định | Azure AI Search của bạn |
| Có cần để chạy tác tử không? | Chỉ khi bạn chọn loại hosted agent | ❌ Không — tùy chọn |
| Cần thiết cho chủ quyền dữ liệu / Tự cung cấp bộ nhớ? | ❌ Không đủ nếu chỉ dùng riêng | ✅ Có |

---

## 4. Thiết lập tác tử cơ bản và tiêu chuẩn

Foundry mô tả hai cấu hình dữ liệu là **cơ bản** và **tiêu chuẩn** cho thiết lập tác tử.

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### Khi nào nên tiếp tục dùng thiết lập cơ bản (không cần Capability Host)

- Phát triển, tạo mẫu và kiểm thử.
- Công cụ nội bộ mà bộ nhớ do Microsoft quản lý đáp ứng chính sách xử lý dữ liệu của bạn.
- Bạn muốn có lộ trình nhanh nhất để tạo tác tử hoạt động với ít hạ tầng nhất.

### Khi nào cần thiết lập tiêu chuẩn (Capability Hosts)

- **Chủ quyền dữ liệu** — dữ liệu Agent Service được hỗ trợ phải nằm trong đăng ký Azure của bạn/và khu vực của đăng ký đó.
- **Kiểm soát bảo mật** — bạn phải sử dụng tài khoản lưu trữ, cơ sở dữ liệu và dịch vụ tìm kiếm của riêng mình.
- **Tuân thủ** — bạn có yêu cầu pháp lý hoặc tổ chức về nơi lưu dữ liệu.

Chỉ riêng mạng riêng không đòi hỏi thiết lập tiêu chuẩn. Cả thiết lập cơ bản lẫn tiêu chuẩn đều hỗ trợ
mạng ảo do bạn tự cung cấp; thiết lập tiêu chuẩn còn lưu dữ liệu tác tử được hỗ trợ trong tài nguyên của bạn.

> **Khuyến nghị của Microsoft:** hãy sử dụng *riêng biệt* các tài khoản Foundry/và dự án cho thiết lập tiêu chuẩn so với
> thiết lập cơ bản. Các định nghĩa tác tử, tệp, hội thoại và kho vectơ hiện có **sẽ không được
> di chuyển** khi bạn chuyển đổi bộ nhớ. Đừng thử nghiệm trên dự án Bài học 4 đang hoạt động của bạn.

---

## 5. Cách Capability Hosts hoạt động

Một **Capability Host** là tài nguyên con mà bạn cấu hình ở **hai phạm vi**: tài khoản **Foundry**
và dự án **Foundry**. Nó cho Agent Service biết nơi lưu trữ và xử lý dữ liệu tác tử:
lịch sử hội thoại, tệp tải lên và kho vectơ.

Có hai quy tắc quan trọng nhất:

1. **Tài khoản trước, dự án sau.** Bạn không thể tạo capability host cấp dự án nếu chưa có
   capability host cấp tài khoản.
2. **Cấu hình không được kế thừa.** Capability host ở **cấp dự án** là cấu hình mà Agent Service
   thực sự đọc để quyết định sẽ dùng tài nguyên lưu trữ/hội thoại/và vectơ nào. Các
   kết nối cấp tài khoản *không* được dự án tự động sử dụng — capability host cấp dự án phải
   tham chiếu rõ ràng đến chúng.

### Các kết nối cần có trong thiết lập tiêu chuẩn

Capability host tham chiếu đến các **kết nối** (được tạo trong dự án/của tài khoản Foundry) trỏ đến
tài nguyên Azure của bạn:

| Thuộc tính capability host | Lưu trữ | Tài nguyên Azure của bạn |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Định nghĩa tác tử + lịch sử hội thoại | Azure Cosmos DB |
| `storageConnections` | Tệp tải lên / lưu trữ blob | Azure Storage Account |
| `vectorStoreConnections` | Embedding vectơ để truy xuất/tìm kiếm | Azure AI Search |
| `aiServicesConnections` *(không bắt buộc)* | Các triển khai mô hình của riêng bạn | Azure OpenAI |

Mỗi kết nối phải có `authType`, `category`, `target` (dịch vụ **URL điểm cuối**, chứ không phải
ID tài nguyên)và phải điền `metadata.ResourceId` (ID tài nguyên Azure đầy đủ) nếu không, Agent Service
không thể phân giải tài nguyên khi chạy.

### Cấu hình các capability host (trong mặt phẳng điều khiển)

Đối với môi trường kiểm thử mới, hãy dùng [mẫu Bicep thiết lập tiêu chuẩn của Microsoft](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Mẫu này cấp phát hoặc kết nối các dịch vụ lưu trữ, cấu hình kết nối và gán vai trò,
đồng thời tạo capability host theo đúng thứ tự. Hãy đọc các tham số của mẫu **trước khi**
triển khai: chọn phiên bản `gpt-5.1` mô hình và dung lượng được hỗ trợ cho khu vực của bạn thay vì
chấp nhận mô hình mặc định, đồng thời xem xét các tài nguyên đo từ xa tùy chọn. Việc này có thể phát sinh phí
ngay cả khi không ai gọi tác tử. Hãy dùng [thiết lập mạng riêng](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
thay vì mẫu mạng công khai khi cần.

Sau đây là các **Azure Resource Manager** yêu cầu minh họa chỉ hai tài nguyên capability host
tài nguyên; chúng **không** tạo các dịch vụ nền, quyền hoặc kết nối. Trước tiên
hãy tạo **capability host cấp tài khoản** và chờ quá trình cấp phát hoàn tất thành công:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Sau đó tạo **capability host cấp dự án** tham chiếu đến các kết nối của bạn:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **Các ràng buộc cần nhớ:**
> - **Mỗi phạm vi chỉ có một capability host.** Tạo capability host thứ hai trong cùng phạm vi sẽ trả về `409 Conflict`.
> - **Không thể cập nhật.** Để thay đổi cấu hình, bạn phải **xóa rồi tạo lại** capability host.
> - **Việc xóa sẽ gây mất dữ liệu.** Xóa capability host sẽ thu hồi quyền truy cập của các tác tử vào những tệp,
>   cuộc hội thoại và kho vector mà capability host đó trỏ đến.

### Xác minh hoạt động

Sau khi cấu hình, hãy chạy một cuộc hội thoại thử nghiệm và xác nhận rằng:

- Cuộc hội thoại xuất hiện trong **Azure Cosmos DB của bạn**.
- Tệp đã tải lên xuất hiện trong **tài khoản Azure Storage của bạn**.
- Dữ liệu vector xuất hiện trong **chỉ mục Azure AI Search của bạn**.

---

## 6. Quản lý bộ nhớ và ngữ cảnh

“Quản lý phiên” (một tính năng của Hosted Agent) và mối quan tâm về “nơi lưu trữ các luồng” (của Capability Host
kết hợp để cung cấp cho tác tử của bạn) bộ nhớ **Một**:

- Foundry **cuộc hội thoại** chứa các mục trò chuyện theo thứ tự. Ngoài ra, Responses API có thể
  nối chuỗi các lệnh gọi thông qua `previous_response_id`, như trong các bài kiểm tra nhanh ở Bài học 4. Đây không
  phải là cách lưu trạng thái quy trình tùy ý hoặc ghi nhớ mọi cuộc trò chuyện trước đây.
- Với **thiết lập cơ bản**, trạng thái cuộc trò chuyện trong luồng/được lưu trữ trong bộ nhớ do Microsoft quản lý.
- Với **thiết lập tiêu chuẩn**, trạng thái tương tự được lưu trữ lâu dài trong **Azure Cosmos DB của bạn** thông qua
  `threadStorageConnections` — cung cấp lịch sử hội thoại bền vững, có thể truy vấn và thuộc quyền kiểm soát của bạn.

Luồng **ChatKit** của Bài học 4 là một bản ghi riêng trong cơ sở dữ liệu SQLite của phần phụ trợ. Các
mục gần đây sẽ được phát lại trong yêu cầu tiếp theo. Capability Host **không** di chuyển
cơ sở dữ liệu, dấu vết, lưu lượng MCP hoặc dữ liệu công cụ bên ngoài vào Cosmos DB. Hãy tính đến các bản sao đó
riêng biệt khi thiết kế chính sách lưu giữ, truy cập và xóa.

**Bộ nhớ dài hạn (bản xem trước).** Một cuộc hội thoại ghi nhớ một cuộc trò chuyện. Để ghi nhớ thông tin của người dùng
qua các cuộc hội thoại riêng biệt, hãy dùng kho bộ nhớ Foundry, được giới thiệu trong
[Bài học 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Danh sách kiểm tra về quản trị và bảo mật

Sử dụng danh sách kiểm tra này khi đưa hosted agent từ nguyên mẫu vào môi trường sản xuất:

- [ ] **Ghi lại loại tác tử và lựa chọn môi trường chạy;** không đưa các môi trường chạy ở trạng thái xem trước như
      bộ điều phối Microsoft Copilot **(bản xem trước)** trong Foundry vào môi trường sản xuất.
- [ ] **Quyết định dùng thiết lập cơ bản hay tiêu chuẩn** dựa trên các câu hỏi ở §4 — và ghi lại quyết định.
- [ ] **Chủ quyền dữ liệu:** nếu cần, hãy cấu hình Capability Host để lịch sử hội thoại
      (Cosmos DB), tệp (Storage)và vector (AI Search) nằm trong/khu vực đăng ký của bạn.
- [ ] **Mạng riêng:** chọn cấu hình mạng ảo BYO được hỗ trợ cho thiết lập cơ bản hoặc
      tiêu chuẩn, đồng thời xem xét các phụ thuộc kết nối ra ngoài thay vì mặc định rằng mọi lưu lượng công cụ đều ở
      bên trong mạng của bạn.
- [ ] **RBAC:** cấp quyền tối thiểu cần thiết. Để tạo capability host cần có vai trò **Contributor** trên
      tài khoản Foundry; để cấp quyền truy cập vào tài nguyên Azure của bạn cần có vai trò **User Access Administrator**
      hoặc **Owner**.
- [ ] **Quản trị công cụ Hosted MCP:** xem xét mọi máy chủ MCP mà tác tử có thể gọi và đặt
      **chế độ phê duyệt** (xem §8). Không bao giờ cung cấp công cụ bên ngoài chưa được xem xét cho tác tử trong môi trường sản xuất.
- [ ] **Khả năng quan sát:** xác nhận tính năng truy vết/đã bật đo từ xa (trong Bài học 3) để bạn có thể kiểm tra các lệnh gọi công cụ.
- [ ] **Chi phí:** Tài nguyên BYO (Cosmos DB, AI Search, Storage) được tính phí vào *đăng ký* của bạn —
      hãy định cỡ và giám sát chúng. Thiết lập cơ bản gộp phần lưu trữ vào dịch vụ được quản lý.

---

## 8. Công cụ Hosted MCP và quy trình phê duyệt

Tác tử hướng dẫn dành cho nhà phát triển trong Bài học 4 đã sử dụng **một công cụ Hosted MCP** —
[máy chủ MCP Microsoft Learn](https://learn.microsoft.com/en-us/training/support/mcp) — được thêm bằng cách:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **(Giao thức ngữ cảnh mô hình) (MCP)** là một tiêu chuẩn mở cho phép tác tử khám phá và gọi
các công cụ bên ngoài thông qua một giao diện thống nhất. **Công cụ Hosted MCP** cho phép Foundry gọi máy chủ MCP thay mặt
tác tử. Có hai cơ chế quản trị quan trọng trong môi trường sản xuất:

- **`approval_mode`** — kiểm soát việc người/gọi có phải phê duyệt từng lần gọi công cụ hay không.
  - `never_require` phù hợp với máy chủ chỉ đọc đáng tin cậy như Microsoft Learn.
  - Đối với máy chủ có thể **ghi dữ liệu** hoặc truy cập các hệ thống nhạy cảm, hãy yêu cầu phê duyệt để lệnh gọi được
    xem xét trước khi thực thi. Đây là **quy trình phê duyệt**.
- **Danh sách cho phép máy chủ** — chỉ kết nối với máy chủ MCP mà bạn đã xem xét và tin cậy. Hãy coi
  URL như một phụ thuộc sản xuất bất kỳ.

> **Bài tập thiết kế:** hãy thay đổi chính sách trên giấy thành `always_require`. Bạn sẽ hiển thị ở đâu
> tên và đối số của công cụ, xác thực người xét duyệt, rồi gửi quyết định chấp thuận hoặc từ chối của họ
> trở lại cho tác tử? Bộ chuyển đổi ChatKit chỉ dùng văn bản của Bài học 4 **không** triển khai quy trình khứ hồi đó;
> chỉ thay đổi cờ sẽ không tạo ra giao diện xác nhận.

---

## Những gì đã được xác thực

Đã kiểm tra ngày 10 tháng 12 năm 2026 với `azd` 1.40.2 và `azure.ai.agents` 1.3.1 trên
một dự án Microsoft Foundry dùng thử, với tác tử của Bài học 4.

- **Đã chạy thực tế:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` và `delete --force`.
- **Chạy thực tế qua SDK, không phải CLI:** để tạo, liệt kê và hiển thị phiên. Độ trễ đăng nhập trên
  máy thử nghiệm khiến các lệnh gọi tương đương `azd ai agent sessions create`, `list` và `show` thỉnh thoảng thất bại, vì vậy
  các lệnh chính xác trong [Vận hành hosted agent đã triển khai](#operate-a-deployed-hosted-agent) chưa được
  xác minh thực tế cho ba lệnh con đó ((chúng có trong phần trợ giúp của CLI)).
- **Chưa chạy:** thiết lập tiêu chuẩn với Capability Host (trong các mục 3 đến 5), lưu trữ do bạn tự cung cấp và
  danh sách kiểm tra quản trị. Hãy coi các mục đó là hướng dẫn thiết kế và kiểm tra từng lệnh trên trang Learn được liên kết
  trước khi chạy trong môi trường của bạn.

---

## Bài tập thực hành

1. **Phân loại tình huống.** Với mỗi tình huống sau, hãy quyết định dùng *thiết lập cơ bản* hay *tiêu chuẩn* và giải thích lý do:
   (a) bản trình diễn hackathon, (b) trợ lý hướng dẫn nhập môn trong lĩnh vực chăm sóc sức khỏe xử lý PII, (c) bot FAQ nội bộ,
   d (tác tử ngân hàng phải giữ toàn bộ dữ liệu trong khu vực.) Lập bản đồ lưu trữ
2. **Với tác tử trong Bài học 4, hãy liệt kê thuộc tính capability host nào sẽ lưu trữ.** các mục sau:
   của tác tử (a) lịch sử trò chuyện, (b) tệp nhân viên đã tải lên, (c) embedding vector.
3. **Thiết kế quy trình phê duyệt.** Thêm một công cụ MCP giả định có tên “tạo phiếu Jira” vào tác tử.
   Bạn `approval_mode` sẽ dùng gì và tại sao?
4. **Đánh đổi về chi phí.** Viết hai hoặc ba câu về tác động chi phí khi chuyển từ thiết lập cơ bản
   sang thiết lập tiêu chuẩn cho một tác tử có lưu lượng truy cập cao.
5. **Phân loại tình huống: prompt agent, prompt agent + bộ điều phối Copilot hay hosted agent.**
   Hãy chọn cho (a) một FAQ sử dụng các công cụ tìm kiếm được hỗ trợ, (b) một thử nghiệm chỉ có tính năng xem trước, nghiên cứu
   tệp bằng kỹ năng và lệnh shell, và (c) một quy trình hướng dẫn nhập môn trong môi trường sản xuất có
   phần mềm trung gian tùy chỉnh, phê duyệt và bàn giao cho chuyên gia. Giải thích ai chịu trách nhiệm điều phối và tại sao
   bộ điều phối Microsoft Copilot **(ở trạng thái xem trước)** trong Foundry không phải là lựa chọn cho môi trường sản xuất.

---

## Tài nguyên

- [Mẫu Bicep cho thiết lập tiêu chuẩn và các điều kiện tiên quyết](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability host — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Thiết lập tác tử tiêu chuẩn (sẵn sàng cho doanh nghiệp tích hợp sẵn)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Sử dụng tài nguyên của riêng bạn](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Thiết lập môi trường tác tử (cơ bản so với tiêu chuẩn)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Thiết lập mạng riêng cho Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Thêm kết nối vào dự án của bạn](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Máy chủ MCP Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Tổng quan về Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agent trong Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Sử dụng bộ điều phối Microsoft Copilot với prompt agent (bản xem trước)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Thông báo về bộ điều phối Microsoft Copilot và khả năng phục hồi của hosted agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Tác tử được hỗ trợ bởi bộ điều phối Microsoft Copilot trong Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [So sánh tác tử khai báo và tác tử công cụ tùy chỉnh cho Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Tích hợp Microsoft Agent Framework với Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Khả năng phục hồi cho hosted agent chạy lâu](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Các tùy chọn mạng cho Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hosted agent trên cụm AKS của riêng bạn (bản xem trước)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — xem [Bài học 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Bộ điều phối trong Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Nâng cấp lên bộ điều phối Microsoft Copilot trong Copilot Studio (bản xem trước)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Dọn dẹp:** Nếu bạn đã cấp phát một môi trường thực hành riêng, hãy xem lại tài nguyên của môi trường đó và xóa nhóm tài nguyên của môi trường
khi hoàn tất. Chỉ xóa tác tử sẽ không dừng tính phí cho các tài nguyên BYO
như tìm kiếm, cơ sở dữ liệu, lưu trữ hoặc giám sát. Không xóa các tài nguyên dùng chung.

**Trước:** [Bài học 4 — Triển khai tác tử](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Tiếp theo:** [Bài học 6 — Bộ công cụ Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->