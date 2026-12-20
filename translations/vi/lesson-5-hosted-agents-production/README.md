# Bài học 5: Tác tử được lưu trữ trong môi trường sản xuất — Lưu trữ, bộ nhớ và quản trị

Trong [Bài học 4](../lesson-4-agentdeployment/README.md) bạn đã triển khai
Tác tử **Microsoft Foundry Hosted Agent** Developer Onboarding và đặt giao diện ChatKit phía trước tác tử đó. Bài học
đó trả lời câu hỏi *"làm thế nào để triển khai một tác tử?"*. Bài học này trả lời những câu hỏi tiếp theo
trong môi trường doanh nghiệp: **Dữ liệu của tác tử được lưu ở đâu? Ai kiểm soát dữ liệu? Làm thế nào để đáp ứng các yêu cầu về tuân thủ,
mạng và quản trị?**

Ý tưởng quan trọng nhất trong bài học này là sự khác biệt giữa **Tác tử được lưu trữ** và
**Máy chủ khả năng** — hai khái niệm dễ nhầm lẫn nhưng giải quyết những
vấn đề hoàn toàn khác nhau.

## Mục tiêu học tập

Sau khi hoàn thành bài học này, bạn sẽ có thể:

- Giải thích **Tác tử được lưu trữ** cung cấp cho bạn những gì (môi trường thực thi do Microsoft quản lý) và những gì tác tử **không**.
- Chọn bên sở hữu việc điều phối: tác tử lời nhắc, bộ điều phối Microsoft Copilot **(bản xem trước)** trong
  Foundry hoặc mã của tác tử được lưu trữ.
- Giải thích **Máy chủ khả năng** là gì và chính xác khi nào bạn cần đến nó.
- Chọn giữa **thiết lập tác tử cơ bản** (lưu trữ do Microsoft quản lý) và **thiết lập tác tử tiêu chuẩn**
  (tài nguyên Azure do bạn cung cấp).
- Tìm hiểu cách **lịch sử hội thoại, tệp tải lên và kho vectơ** được lưu trữ và cách
  chuyển hướng chúng sang Azure Cosmos DB, Azure Storage và Azure AI Search của riêng bạn.
- Áp dụng các biện pháp kiểm soát quản trị: chủ quyền dữ liệu, mạng riêng và **phê duyệt công cụ MCP được lưu trữ**.

---

## Điều kiện tiên quyết

1. Đã hoàn thành [Bài học 4](../lesson-4-agentdeployment/README.md) — bạn đã triển khai một tác tử được lưu trữ.
2. Một **dự án Microsoft Foundry** và tài khoản Azure có quyền tạo tài nguyên
   (Cosmos DB, Storage, Azure AI Search) và gán vai trò trong đăng ký/và nhóm tài nguyên.
3. **Azure CLI** đã xác thực: `az login` (và `az account set --subscription <id>` nếu bạn có
   nhiều hơn một đăng ký).
4. Nếu làm theo quy trình cấp phát tùy chọn, **Azure CLI cùng Bicep** và hạn ngạch cho
   mô hình, SKU và khu vực đã chọn. Bài học này không yêu cầu cài đặt gói Python.

> Bài học này chủ yếu tập trung vào khái niệm và mặt phẳng điều khiển. Bạn có thể đọc từ đầu đến cuối mà không cần
> cấp phát bất cứ thứ gì, sau đó thực hiện các bài tập thực hành khi sẵn sàng cấu hình
> thiết lập tiêu chuẩn.

---

## 1. Tác tử được lưu trữ: Foundry quản lý những gì cho bạn

Một **Tác tử được lưu trữ** là tác tử có *môi trường thực thi* được Microsoft quản lý hoàn toàn
bởi Foundry Agent Service. Khi triển khai tác tử được lưu trữ (như bạn đã làm trong Bài học 4), Foundry cung cấp:

- **Điện toán** — môi trường thời gian chạy thực thi mã và công cụ của tác tử.
- **Định cỡ điện toán** — Foundry quản lý việc phân bổ hộp cát; các `azure.yaml` yêu cầu
  trong Bài học 4 dành cho CPU và bộ nhớ của mỗi hộp cát.
- **Danh tính** — danh tính được quản lý cho tác tử, giúp tác tử xác thực với Azure mà không cần bí mật.
- **Khả năng quan sát** — theo dõi và đo từ xa (xem phần khả năng quan sát trong Bài học 3).
- **Quản lý phiên** — nền tảng quản lý các phiên của tác tử được lưu trữ. Bên gọi vẫn phải xác định
  cuộc hội thoại, nối chuỗi các phản hồi hoặc gửi lịch sử cần thiết cho lượt tiếp theo.

> **Điểm chính:** Bạn **không** cần cấu hình Máy chủ khả năng chỉ để *chạy* một
> Tác tử được lưu trữ. Tác tử được lưu trữ hoạt động ngay với hạ tầng do Microsoft quản lý.

> **Tùy chọn lưu trữ (bản xem trước).** Theo mặc định, Foundry cũng vận hành điện toán. Nếu
> tổ chức của bạn phải chạy tải công việc của tác tử trong ranh giới Kubernetes của riêng mình, Foundry có thể lưu trữ
> cùng một tác tử dạng container trên **cụm AKS do bạn sở hữu**. Điều đó chuyển việc vận hành cụm sang cho bạn
> và có những khác biệt về tính năng. Xem [Bài học 8](../lesson-8-hosted-agents-on-aks/README.md).

### Vận hành một tác tử được lưu trữ đã triển khai

Từ **thư mục triển khai đã khởi tạo** trong Bài học 4, hãy kiểm tra phiên bản và
điểm cuối có thể gọi của phiên bản đó. `show` cho biết phiên bản đang hoạt động hay không; `endpoint show` cho biết cách các ứng dụng khách có thể
kết nối đến phiên bản đó. Không lệnh nào gửi yêu cầu đến mô hình.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Dùng `agent_session_id` được trả về bởi `create` cho `SESSION_ID` bên dưới (Bash). Đây là một phiên
hộp cát được cô lập bằng máy ảo, **không phải** bản ghi hội thoại. Thông thường, lần gọi đầu tiên sẽ tạo phiên cho bạn;
hãy tạo phiên rõ ràng khi cần đưa tệp vào trước yêu cầu đầu tiên.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` giải phóng điện toán đang chạy và giữ lại các tệp của phiên thông thường; `delete` xóa
phiên cùng các tệp của phiên đó vĩnh viễn. Cả hai đều không thay thế việc xóa một cuộc hội thoại Responses.
Foundry mở rộng quy mô **theo từng phiên**, chứ không phải theo từng bản sao: mức phân bổ CPU và RAM trong Bài học 4 được tính phí
cho mỗi hộp cát đang hoạt động, kể cả thời gian nhàn rỗi cho đến khi tạm ngưng. Kiểm tra [khu vực khả dụng của tác tử được lưu trữ
và giá cả](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
trước khi chọn khu vực triển khai. Bài tập này không cần bật tùy chọn xem trước nào.
Để tự động gọi tác tử theo lịch hoặc sự kiện, xem [Bài học 10: quy trình](../lesson-10-routines/README.md) (bản xem trước).
Để thiết lập cổng đánh giá yêu cầu kéo, kiểm tra nhanh, triển khai theo giai đoạn và nâng cấp phiên bản, xem
[Bài học 13: CI/CD cho tác tử](../lesson-13-agent-cicd/README.md).

---

## 2. Tác tử được lưu trữ, tác tử lời nhắc hay bộ điều phối Copilot?

Trong [Bài học 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), bạn đã chọn loại tác tử
trước khi chọn chi tiết triển khai. Một **Tác tử được lưu trữ** liên quan đến *nơi tác tử của bạn chạy*, nhưng
việc chọn loại và môi trường chạy cũng xác định **ai sở hữu việc điều phối**. Foundry lưu trữ
mã của bạn không có nghĩa là Foundry định nghĩa luồng điều khiển của mã.

| Lựa chọn trong Foundry | Ai sở hữu việc điều phối? | Những gì bạn duy trì | Chọn khi |
|---|---|---|---|
| **Tác tử lời nhắc** | Foundry điều phối mô hình đã cấu hình và các công cụ được hỗ trợ | Định nghĩa có phiên bản: mô hình, chỉ dẫn và công cụ | Cấu hình đáp ứng yêu cầu của tác vụ |
| **Tác tử lời nhắc với bộ điều phối Microsoft Copilot (bản xem trước)** | Microsoft vận hành vòng lặp được quản lý, công cụ, kỹ năng, không gian làm việc hộp cát và cơ chế ủy quyền cho tác tử con tích hợp | Định nghĩa tác tử lời nhắc cùng các công cụ và kỹ năng đã được xem xét | Bạn cần thực hiện nhiều bước với công cụ, kỹ năng, tệp hoặc lệnh mà không phải vận hành môi trường chạy |
| **Tác tử được lưu trữ** | Bạn sở hữu khung và luồng điều khiển ứng dụng; Foundry quản lý việc lưu trữ | Mã, container, phần phụ thuộc, phần mềm trung gian và hành vi khôi phục | Bạn cần trạng thái tùy chỉnh, nhánh, phê duyệt của con người, bàn giao hoặc điều phối nhiều tác tử |

Bộ điều phối là một **lựa chọn môi trường chạy cho tác tử lời nhắc**, chứ không phải một loại tác tử khác. Tác tử lời nhắc
dù có hay không có bộ điều phối đều được gọi thông qua Responses API. Hãy chọn tác tử được lưu trữ nếu
bạn cần thay đổi khung, phần phụ thuộc hoặc mô hình quy trình thay vì cấu hình
vòng lặp được quản lý. Khả năng phục hồi khi chạy lâu cho tác tử được lưu trữ đã chính thức khả dụng rộng rãi vào ngày
**28 tháng 10 năm 2026**; ứng dụng của bạn vẫn cần điểm kiểm tra và cơ chế ngăn hành động trùng lặp.
Chỉ giữ lại một cuộc hội thoại không tự động bật tính năng này.

> **Điểm chính:** Bộ điều phối Microsoft Copilot trong Foundry đang ở trạng thái **(bản xem trước)**. Chỉ chọn bộ điều phối này khi
> tạo tác tử; không hỗ trợ chuyển đổi tác tử hiện có. Không hỗ trợ mô hình do bạn tự cung cấp, và Microsoft không khuyến nghị môi trường chạy xem trước này cho tải công việc sản xuất.
> Không được hỗ trợ; Microsoft không khuyến nghị môi trường chạy xem trước này cho tải công việc sản xuất.

Hãy tách biệt quyết định về dữ liệu. **Máy chủ khả năng** vẫn quyết định nơi lưu dữ liệu Agent Service được hỗ trợ,
bất kể bạn chọn loại tác tử nào; chúng không chọn công cụ điều phối.
Không gian làm việc hội thoại của bộ điều phối không thay thế cho nơi lưu trữ đầu ra lâu dài, và
Máy chủ khả năng không phải công tắc để chuyển hướng mọi tệp hộp cát hoặc dữ liệu của công cụ bên ngoài.
Hãy xem xét ranh giới lưu trữ và phê duyệt của từng dịch vụ được kết nối.

Copilot Studio cũng cung cấp bộ điều phối Microsoft Copilot bên cạnh bộ điều phối tiêu chuẩn.
Tính năng tạo nội dung bằng ngôn ngữ tự nhiên **(bản xem trước)**, các kỹ năng, hook, Code Interpreter gốc và bộ nhớ
**(bản xem trước)** có các điều khoản hỗ trợ và cách tính phí Copilot Credits theo mức sử dụng riêng.
Tính năng nâng cấp của Studio **(bản xem trước)** tạo một tác tử bộ điều phối mới từ tác tử tiêu chuẩn thay vì
chuyển đổi tác tử hiện có tại chỗ.
Đừng áp dụng các giới hạn xem trước hoặc giả định về thanh toán của Foundry cho nền tảng khác.

---

## 3. Tác tử được lưu trữ và Máy chủ khả năng

**Tác tử được lưu trữ và Máy chủ khả năng giải quyết những vấn đề khác nhau.**

**Tác tử được lưu trữ** cung cấp môi trường thực thi do Microsoft quản lý, bao gồm điện toán, mở rộng quy mô,
danh tính, khả năng quan sát và quản lý phiên. Bạn **không** cần Máy chủ khả năng chỉ để chạy
Tác tử được lưu trữ.

**Máy chủ khả năng** chỉ cần thiết khi bạn muốn Agent Service sử dụng **tài nguyên thuộc sở hữu khách hàng
thay** vì lưu trữ do Microsoft quản lý. Nếu bạn hài lòng với dịch vụ lưu trữ, tìm kiếm vectơ và khả năng lưu trữ hội thoại mặc định do Microsoft quản lý,
thì **không cần cấu hình Máy chủ khả năng
nào.**

Nếu tổ chức của bạn yêu cầu **chủ quyền dữ liệu, biện pháp kiểm soát tuân thủ hoặc lưu trữ trong các tài nguyên
Azure Cosmos DB, Azure Storage Account và Azure AI Search của riêng bạn**, thì
bạn cấu hình Máy chủ khả năng để kết nối Agent Service với các tài nguyên đó.
Hãy chọn mạng riêng biệt: mạng riêng được hỗ trợ với thiết lập cơ bản hoặc tiêu chuẩn,
theo [các yêu cầu về mạng](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Tóm lại:

> Một **Tác tử được lưu trữ** liên quan đến *nơi tác tử của bạn chạy*. Một **Máy chủ khả năng** liên quan đến *nơi
> dữ liệu của tác tử được lưu trữ*.

| Mối quan tâm | Tác tử được lưu trữ | Máy chủ khả năng |
|---------|--------------|-----------------|
| Điện toán / mở rộng quy mô / danh tính | ✅ Được cung cấp | — |
| Khả năng quan sát / theo dõi | ✅ Được cung cấp | — |
| Quản lý phiên hội thoại và chuỗi phiên | ✅ Được cung cấp | Chuyển hướng *nơi lưu trữ* |
| Nơi lưu lịch sử hội thoại | Mặc định do Microsoft quản lý | Azure Cosmos DB của bạn |
| Nơi lưu tệp đã tải lên | Mặc định do Microsoft quản lý | Azure Storage Account của bạn |
| Nơi lưu các vectơ nhúng | Mặc định do Microsoft quản lý | Azure AI Search của bạn |
| Có cần thiết để chạy tác tử không? | Chỉ khi bạn chọn loại tác tử được lưu trữ | ❌ Không — tùy chọn |
| Cần thiết cho chủ quyền dữ liệu / Tự cung cấp dịch vụ lưu trữ? | ❌ Không đủ nếu chỉ dùng riêng | ✅ Có |

---

## 4. Thiết lập tác tử cơ bản và tiêu chuẩn

Foundry gọi hai cấu hình dữ liệu này là **cơ bản** và **tiêu chuẩn** cho thiết lập tác tử.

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

### Khi nào nên duy trì thiết lập cơ bản (không có Máy chủ khả năng)

- Phát triển, tạo nguyên mẫu và kiểm thử.
- Công cụ nội bộ trong đó lưu trữ do Microsoft quản lý đáp ứng chính sách xử lý dữ liệu của bạn.
- Bạn muốn con đường nhanh nhất để có một tác tử hoạt động với ít hạ tầng nhất.

### Khi nào bạn cần thiết lập tiêu chuẩn (Máy chủ khả năng)

- **Chủ quyền dữ liệu** — dữ liệu Agent Service được hỗ trợ phải nằm trong đăng ký Azure của bạn/và khu vực của đăng ký đó.
- **Kiểm soát bảo mật** — bạn phải sử dụng tài khoản lưu trữ, cơ sở dữ liệu và dịch vụ tìm kiếm của riêng mình.
- **Tuân thủ** — bạn có yêu cầu về quy định hoặc tổ chức liên quan đến nơi lưu dữ liệu.

Chỉ riêng mạng riêng không yêu cầu thiết lập tiêu chuẩn. Cả thiết lập cơ bản và tiêu chuẩn đều hỗ trợ
mạng ảo do bạn cung cấp; thiết lập tiêu chuẩn còn đặt dữ liệu tác tử được hỗ trợ vào tài nguyên của bạn.

> **Khuyến nghị từ Microsoft:** hãy sử dụng *các* tài khoản Foundry riêng biệt/cho dự án thiết lập tiêu chuẩn và
> thiết lập cơ bản. Các định nghĩa tác tử, tệp, cuộc hội thoại và kho vectơ hiện có **sẽ không được
> di chuyển** khi bạn chuyển đổi nơi lưu trữ. Đừng thử nghiệm trên dự án đang hoạt động của Bài học 4.

---

## 5. Cách Máy chủ khả năng hoạt động

Một **Máy chủ khả năng** là tài nguyên con mà bạn cấu hình ở **hai phạm vi**: tài khoản **Foundry**
và dự án **Foundry**. Nó cho Agent Service biết nơi lưu trữ và xử lý dữ liệu của tác tử:
lịch sử hội thoại, tệp tải lên và kho vectơ.

Hai quy tắc quan trọng nhất:

1. **Tài khoản trước dự án.** Bạn không thể tạo máy chủ khả năng cấp dự án nếu chưa có
   máy chủ khả năng cấp tài khoản.
2. **Cấu hình không được kế thừa.** Máy chủ khả năng cấp **dự án** là cấu hình mà Agent Service
   thực sự đọc để xác định sẽ dùng tài nguyên lưu trữ/hội thoại/và vectơ nào. Các kết nối cấp tài khoản
   là *không* được dự án tự động sử dụng — máy chủ khả năng cấp dự án phải
   tham chiếu rõ ràng đến chúng.

### Các kết nối cần thiết cho thiết lập tiêu chuẩn

Máy chủ khả năng tham chiếu đến các **kết nối** (được tạo trong dự án/tài khoản Foundry của bạn) trỏ đến
các tài nguyên Azure của bạn:

| Thuộc tính máy chủ khả năng | Lưu trữ | Tài nguyên Azure của bạn |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Định nghĩa tác tử + lịch sử hội thoại | Azure Cosmos DB |
| `storageConnections` | Tệp tải lên / lưu trữ blob | Azure Storage Account |
| `vectorStoreConnections` | Vectơ nhúng dùng cho truy xuất/tìm kiếm | Azure AI Search |
| `aiServicesConnections` *(tùy chọn)* | Các triển khai mô hình của riêng bạn | Azure OpenAI |

Mỗi kết nối phải có `authType`, `category`, `target` (dịch vụ **URL điểm cuối**, chứ không phải
ID tài nguyên)và `metadata.ResourceId` (ID tài nguyên Azure đầy đủ) được điền; nếu không, Agent Service
không thể phân giải tài nguyên trong thời gian chạy.

### Cấu hình máy chủ khả năng (trên mặt phẳng điều khiển)

Đối với môi trường thử nghiệm mới, hãy dùng mẫu Bicep [thiết lập tiêu chuẩn](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
của Microsoft. Mẫu này cấp phát hoặc kết nối các dịch vụ lưu trữ, cấu hình kết nối và phân công vai trò,
đồng thời tạo máy chủ khả năng theo đúng thứ tự cần thiết. Hãy đọc các tham số của mẫu **trước khi**
triển khai: chọn phiên bản mô hình và dung lượng được hỗ trợ cho khu vực của bạn thay vì `gpt-5.1` chấp nhận mô hình mặc định, đồng thời xem xét các tài nguyên đo từ xa tùy chọn. Việc này có thể phát sinh phí
ngay cả khi không ai gọi tác tử. Hãy sử dụng
thiết lập mạng riêng [thay cho mẫu mạng công khai khi được yêu cầu.](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
thay cho mẫu mạng công khai khi cần.

Các **Azure Resource Manager** yêu cầu sau minh họa chỉ hai tài nguyên máy chủ khả năng
; chúng **không** tạo các dịch vụ nền, quyền hoặc kết nối. Trước tiên, hãy
tạo máy chủ khả năng cho **tài khoản** và đợi quá trình cấp phát hoàn tất thành công:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Sau đó tạo máy chủ khả năng cho **dự án** tham chiếu đến các kết nối của bạn:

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
> - **Mỗi phạm vi chỉ có một máy chủ khả năng.** Tạo máy chủ thứ hai ở cùng phạm vi sẽ trả về `409 Conflict`.
> - **Không thể cập nhật.** Để thay đổi cấu hình, bạn phải **xóa rồi tạo lại** máy chủ khả năng.
> - **Việc xóa có tính phá hủy.** Xóa máy chủ khả năng sẽ thu hồi quyền truy cập của các tác nhân vào những tệp,
>   cuộc hội thoại và kho vectơ mà máy chủ đó trỏ đến.

### Xác minh hoạt động

Sau khi cấu hình, hãy chạy một cuộc hội thoại thử nghiệm và xác nhận rằng:

- Các cuộc hội thoại xuất hiện trong **Azure Cosmos DB của bạn**.
- Các tệp đã tải lên xuất hiện trong **tài khoản Azure Storage của bạn**.
- Dữ liệu vectơ xuất hiện trong **chỉ mục Azure AI Search của bạn**.

---

## 6. Quản lý bộ nhớ và ngữ cảnh

“Quản lý phiên” (một tính năng của Hosted Agent) và mối quan tâm về “nơi lưu trữ các luồng” (của Capability Host
kết hợp với nhau để cung cấp cho tác nhân của bạn) bộ nhớ **Foundry**:

- conversation **lưu trữ các mục trò chuyện theo thứ tự. Ngoài ra, Responses API có thể** nối chuỗi các lệnh gọi thông qua
  như trong các bài kiểm tra nhanh ở Bài học 4. Cách này không `previous_response_id`giống với việc lưu trữ trạng thái quy trình tùy ý hoặc ghi nhớ mọi cuộc trò chuyện trước đây.
  Với
- thiết lập cơ bản **trạng thái cuộc trò chuyện của luồng**, được lưu trữ trong bộ nhớ do Microsoft quản lý./Với
- thiết lập tiêu chuẩn **cùng trạng thái đó được lưu trữ lâu dài trong**, Azure Cosmos DB của bạn **thông qua** — cung cấp lịch sử hội thoại bền vững, có thể truy vấn và chủ quyền dữ liệu.
  `threadStorageConnections` ChatKit thread của Bài học 4

là một bản ghi riêng trong cơ sở dữ liệu SQLite của phần phụ trợ. Các **mục gần đây được phát lại trong yêu cầu tiếp theo. Capability Host không** di chuyển
cơ sở dữ liệu, dấu vết, lưu lượng MCP hoặc dữ liệu công cụ bên ngoài đó vào Cosmos DB. Hãy tính đến những bản sao này **một cách riêng biệt khi thiết kế chính sách lưu giữ, truy cập và xóa dữ liệu.** Bộ nhớ dài hạn
bản xem trước
Một cuộc hội thoại ghi nhớ một cuộc trò chuyện. Để ghi nhớ thông tin của người dùng

**qua nhiều cuộc hội thoại riêng biệt, hãy sử dụng kho bộ nhớ Foundry, được đề cập trong (Bài học 14).** 7. Danh sách kiểm tra quản trị và bảo mật
Hãy dùng danh sách kiểm tra này khi đưa tác nhân được lưu trữ từ nguyên mẫu vào sản xuất:
[Ghi lại loại tác nhân và lựa chọn môi trường chạy](../lesson-14-memory-and-skills/README.md).

---

## đừng đưa các môi trường chạy ở giai đoạn xem trước như

bộ khung Microsoft Copilot

- [ ] **bản xem trước;** trong Foundry vào môi trường sản xuất.
      Quyết định dùng thiết lập cơ bản hay tiêu chuẩn **(dựa trên các câu hỏi ở §4 — ghi lại quyết định.)** Chủ quyền dữ liệu
- [ ] **nếu cần, hãy cấu hình Capability Hosts để lịch sử hội thoại** Cosmos DB
- [ ] **, tệp:** Storage
      (, và vectơ)AI Search (nằm trong)khu vực đăng ký của bạn. (Mạng riêng) chọn cấu hình mạng ảo BYO được hỗ trợ cho thiết lập cơ bản hoặc/tiêu chuẩn, và xem xét các phụ thuộc gửi đi thay vì cho rằng mọi lưu lượng công cụ đều nằm
- [ ] **trong mạng của bạn.:** RBAC
      cấp quyền tối thiểu cần thiết. Để tạo capability host, cần có vai trò
      Contributor
- [ ] **trên:** tài khoản Foundry; để cấp quyền truy cập vào tài nguyên Azure của bạn, cần có vai trò **User Access Administrator** hoặc
      Owner **Quản trị công cụ MCP được lưu trữ**
      xem xét mọi máy chủ MCP mà tác nhân của bạn có thể gọi và đặt **chế độ phê duyệt**.
- [ ] **xem §8:** . Không bao giờ để tác nhân sản xuất sử dụng công cụ bên ngoài chưa được xem xét.
      **Khả năng quan sát** (xác nhận rằng tính năng theo dõi)đo lường từ xa đã được bật
- [ ] **Bài học 3:** để bạn có thể kiểm tra các lệnh gọi công cụ./Chi phí (Các tài nguyên BYO) Cosmos DB, AI Search, Storage
- [ ] **được tính phí vào:** đăng ký của (bạn —) hãy định cỡ và giám sát chúng. Thiết lập cơ bản gộp phần lưu trữ vào dịch vụ được quản lý. *8. Công cụ MCP được lưu trữ và quy trình phê duyệt* Developer Onboarding Agent trong Bài học 4 đã sử dụng một
      công cụ MCP được lưu trữ

---

## — máy chủ Microsoft Learn MCP

— được thêm bằng cách: **Giao thức Model Context** MCP
[là một tiêu chuẩn mở cho phép tác nhân khám phá và gọi](https://learn.microsoft.com/en-us/training/support/mcp) các công cụ bên ngoài thông qua một giao diện thống nhất.

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Công cụ MCP được lưu trữ **cho phép Foundry gọi máy chủ MCP thay mặt (tác nhân. Hai đòn bẩy quản trị cần lưu ý trong môi trường sản xuất:)** — kiểm soát việc người
gọi có phải phê duyệt từng lần gọi công cụ hay không. **phù hợp với máy chủ chỉ đọc đáng tin cậy như Microsoft Learn.** Với máy chủ có thể
ghi

- **`approval_mode`** hoặc truy cập các hệ thống nhạy cảm, hãy yêu cầu phê duyệt để lệnh gọi được/xem xét trước khi thực thi. Đây là
  - `never_require` quy trình phê duyệt
  - Danh sách cho phép máy chủ **— chỉ kết nối với các máy chủ MCP mà bạn đã xem xét và tin tưởng. Hãy xem URL MCP** như mọi phụ thuộc sản xuất khác.
    Bài tập thiết kế **thay đổi chính sách trên giấy thành**.
- **. Bạn sẽ hiển thị ở đâu** tên và đối số của công cụ, xác thực người đánh giá, rồi gửi phê duyệt hoặc từ chối của họ
  trở lại tác nhân? Bộ điều hợp ChatKit chỉ dùng văn bản của Bài học 4 không

> **triển khai:** quy trình khứ hồi đó; `always_require`chỉ thay đổi cờ sẽ không tạo ra giao diện người dùng xác nhận.
> Nội dung đã xác minh
> Đã kiểm tra ngày 10 tháng 12 năm 2026 với **1.40.2 và** 1.3.1 trên một dự án Microsoft Foundry dùng thử, với tác nhân của Bài học 4.
> Chạy thực tế

---

## và

Chạy thực tế qua SDK, không phải CLI `azd` để tạo, liệt kê và hiển thị một phiên. Độ trễ đăng nhập trên `azure.ai.agents` máy thử nghiệm khiến các lệnh gọi tương đương
và

- **thỉnh thoảng thất bại, vì vậy:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` các lệnh chính xác trong `delete --force`.
- **Vận hành tác nhân được lưu trữ đã triển khai:** chưa được
  xác minh thực tế cho ba lệnh con đó `azd ai agent sessions create`, `list` chúng có trong trợ giúp CLI `show` Chưa chạy
  thiết lập tiêu chuẩn với Capability Hosts [các mục từ 3 đến 5](#operate-a-deployed-hosted-agent) , sử dụng bộ nhớ do bạn tự cung cấp và
  danh sách kiểm tra quản trị. Hãy xem các mục này là hướng dẫn thiết kế, đồng thời kiểm tra từng lệnh trên trang Learn được liên kết (trước khi chạy trong môi trường của bạn.).
- **Bài tập thực hành:** Phân loại một tình huống (Với từng trường hợp sau, hãy quyết định dùng)thiết lập cơ bản
  hay
  thiết lập tiêu chuẩn

---

## và giải thích lý do:

1. **a.** bản trình diễn tại hackathon, *b* trợ lý hướng dẫn nhập học trong lĩnh vực chăm sóc sức khỏe xử lý PII, *c* bot hỏi đáp nội bộ
   (d) tác nhân ngân hàng phải giữ mọi dữ liệu trong khu vực. (Lập bản đồ lưu trữ) Với tác nhân của Bài học 4, hãy liệt kê thuộc tính capability host nào sẽ lưu trữ (a) lịch sử trò chuyện,
   b (các tệp nhân viên đã tải lên,) c
2. **các vector nhúng..** Thiết kế quy trình phê duyệt
   Thêm một công cụ MCP giả định “tạo phiếu Jira” vào tác nhân. (Bạn sẽ) sử dụng gì và tại sao? (Đánh đổi về chi phí) Viết hai hoặc ba câu về tác động chi phí khi chuyển từ thiết lập cơ bản (sang thiết lập tiêu chuẩn cho một tác nhân có lưu lượng cao.) Phân loại tình huống: tác nhân prompt, tác nhân prompt + bộ khung Copilot, hay tác nhân được lưu trữ
3. **Chọn cho.** a
   câu hỏi thường gặp sử dụng các công cụ tìm kiếm được hỗ trợ, `approval_mode` b
4. **thử nghiệm chỉ có trong bản xem trước, nghiên cứu.** các tệp bằng kỹ năng và lệnh shell, và
   c
5. **quy trình hướng dẫn nhập học trong môi trường sản xuất với.**
   phần mềm trung gian tùy chỉnh, phê duyệt và bàn giao cho chuyên gia. Giải thích ai chịu trách nhiệm điều phối và vì sao (bộ khung Microsoft Copilot) bản xem trước (trong Foundry không phải là lựa chọn cho môi trường sản xuất.) Tài nguyên
   Mẫu Bicep và điều kiện tiên quyết cho thiết lập tiêu chuẩn (Capability hosts — Microsoft Foundry) Thiết lập tác nhân tiêu chuẩn
   khả năng sẵn sàng cho doanh nghiệp tích hợp sẵn
   Sử dụng tài nguyên của riêng bạn **(Thiết lập môi trường tác nhân)** cơ bản hay tiêu chuẩn

---

## Thiết lập mạng riêng cho Foundry Agent Service

- [Thêm kết nối vào dự án](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Máy chủ Microsoft Learn MCP](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Giao thức Model Context (Tổng quan về Foundry Agent Service)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Tác nhân prompt trong Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Sử dụng bộ khung Microsoft Copilot với tác nhân prompt (bản xem trước)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Thông báo về bộ khung Microsoft Copilot và khả năng phục hồi của tác nhân được lưu trữ](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Tác nhân sử dụng bộ khung Microsoft Copilot trong Copilot Studio](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [So sánh tác nhân khai báo và tác nhân công cụ tùy chỉnh cho Microsoft 365 Copilot](https://learn.microsoft.com/training/support/mcp)
- [Tích hợp Microsoft Agent Framework với Foundry Agent Service](https://modelcontextprotocol.io/)
- [Khả năng phục hồi cho tác nhân được lưu trữ chạy lâu](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Các tùy chọn mạng cho Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Tác nhân được lưu trữ trên cụm AKS của riêng bạn (bản xem trước)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [— xem](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Bài học 8](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Bộ khung trong Copilot Studio](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Nâng cấp lên bộ khung Microsoft Copilot trong Copilot Studio](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [bản xem trước](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Dọn dẹp](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Nếu bạn đã cấp phát một phòng thực hành riêng, hãy xem xét các tài nguyên của phòng và xóa nhóm tài nguyên của phòng (khi hoàn tất. Chỉ xóa tác nhân sẽ không ngừng tính phí cho các tài nguyên BYO dùng cho)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) tìm kiếm, cơ sở dữ liệu, lưu trữ hoặc giám sát. Đừng xóa tài nguyên dùng chung. [Trước](../lesson-8-hosted-agents-on-aks/README.md)
- [Bài học 4 — Triển khai tác nhân](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Tiếp (Bài học 6 — Bộ công cụ Microsoft)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Dọn dẹp:** Nếu bạn đã cấp phát một phòng thực hành riêng, hãy xem xét các tài nguyên của phòng và xóa nhóm tài nguyên của phòng
khi hoàn tất. Chỉ xóa tác nhân sẽ không ngừng tính phí cho các tài nguyên BYO dùng cho
tìm kiếm, cơ sở dữ liệu, lưu trữ hoặc giám sát. Đừng xóa tài nguyên dùng chung.

**Trước:** [Bài học 4 — Triển khai tác nhân](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Tiếp:** [Bài học 6 — Bộ công cụ Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->