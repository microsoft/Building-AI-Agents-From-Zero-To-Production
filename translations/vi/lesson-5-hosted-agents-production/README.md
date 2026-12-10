# Bài học 5: Tác tử được lưu trữ trong môi trường sản xuất — Lưu trữ, bộ nhớ và quản trị

Trong [Bài học 4](../lesson-4-agentdeployment/README.md) bạn đã triển khai Developer Onboarding
Agent dưới dạng **Microsoft Foundry Hosted Agent** và đưa giao diện ChatKit vào sử dụng. Bài học
đó trả lời câu hỏi *"làm thế nào để triển khai một tác tử?"*. Bài học này giải đáp những câu hỏi tiếp theo
trong doanh nghiệp: **Dữ liệu của tác tử được lưu ở đâu? Ai kiểm soát dữ liệu? Làm thế nào để đáp ứng các yêu cầu về tuân thủ,
mạng và quản trị?**

Ý tưởng quan trọng nhất trong bài học này là sự khác biệt giữa **Hosted Agent** và
**Capability Host** — hai khái niệm dễ nhầm lẫn nhưng giải quyết những
vấn đề hoàn toàn khác nhau.

## Mục tiêu học tập

Sau khi hoàn thành bài học này, bạn sẽ có thể:

- Giải thích những gì **Hosted Agent** mang lại cho bạn (khả năng thực thi do Microsoft quản lý) và những gì nó **không**.
- Giải thích **Capability Host** là gì và chính xác khi nào bạn cần đến nó.
- Chọn giữa **thiết lập tác tử cơ bản** (với lưu trữ do Microsoft quản lý) và **thiết lập tác tử tiêu chuẩn**
  (với tài nguyên Azure của riêng bạn).
- Tìm hiểu cách **lịch sử hội thoại, tệp tải lên và kho vector** được lưu trữ và cách
  chuyển hướng chúng đến Azure Cosmos DB, Azure Storage và Azure AI Search của riêng bạn.
- Áp dụng các biện pháp kiểm soát quản trị: chủ quyền dữ liệu, mạng riêng và **phê duyệt công cụ MCP được lưu trữ**.

---

## Điều kiện tiên quyết

1. Đã hoàn thành [Bài học 4](../lesson-4-agentdeployment/README.md) — bạn đã triển khai một tác tử được lưu trữ.
2. Một dự án **Microsoft Foundry** và một tài khoản Azure có quyền tạo tài nguyên
   (Cosmos DB, Storage, Azure AI Search) và gán vai trò trong đăng ký/và nhóm tài nguyên.
3. **Azure CLI** đã xác thực: `az login` (và `az account set --subscription <id>` nếu bạn có
   nhiều hơn một đăng ký).
4. **Azure Developer CLI** (`azd`) đã cài đặt — được dùng trong quy trình cấp phát thiết lập tiêu chuẩn.
5. **Python 3.12+** đã cài đặt các phần phụ thuộc của khóa học (`pip install -r ../requirements.txt`).
6. Một triển khai mô hình hiện hành, chưa bị ngừng cung cấp (ví dụ `gpt-5.1`). Tránh dùng GPT-4o đã ngừng cung cấp / và GPT-4.1.

> Bài học này chủ yếu tập trung vào khái niệm và mặt phẳng điều khiển. Bạn có thể đọc hết bài mà không cần
> cấp phát bất cứ thứ gì, sau đó thực hiện các bài tập thực hành khi sẵn sàng cấu hình
> thiết lập tiêu chuẩn.

---

## 1. Hosted Agent: Foundry quản lý những gì cho bạn

Một **Hosted Agent** là một tác tử có *môi trường thực thi* được Microsoft quản lý hoàn toàn
Foundry Agent Service. Khi triển khai một tác tử được lưu trữ (như bạn đã làm trong Bài học 4), Foundry cung cấp:

- **Điện toán** — môi trường thời gian chạy thực thi mã và công cụ của tác tử.
- **Mở rộng quy mô** — số bản sao tăng giảm theo tải (xem `agent.yaml` `scale` trong Bài học 4).
- **Danh tính** — danh tính được quản lý cho tác tử để xác thực với Azure mà không cần bí mật.
- **Khả năng quan sát** — truy vết và dữ liệu đo từ xa (xem phần khả năng quan sát trong Bài học 3).
- **Quản lý phiên** — các luồng/hội thoại, để những cuộc trò chuyện nhiều lượt “nhớ” các lượt trước.

> **Điểm chính:** Bạn **không** cần cấu hình Capability Host chỉ để *chạy* một
> Hosted Agent. Tác tử được lưu trữ hoạt động ngay với hạ tầng do Microsoft quản lý.

---

## 2. Hosted Agent và Capability Host

**Hosted Agent và Capability Host giải quyết những vấn đề khác nhau.**

**Hosted Agent** cung cấp môi trường thực thi do Microsoft quản lý, bao gồm điện toán, mở rộng quy mô,
danh tính, khả năng quan sát và quản lý phiên. Bạn **không** cần Capability Host chỉ để chạy
Hosted Agent.

**Capability Host** chỉ cần thiết khi bạn muốn Agent Service sử dụng tài nguyên **do khách hàng sở hữu
thay vì tài nguyên** lưu trữ do Microsoft quản lý. Nếu bạn hài lòng với thiết lập mặc định
gồm lưu trữ do Microsoft quản lý, tìm kiếm vector và lưu trữ hội thoại, **thì không cần cấu hình
Capability Host.**

Nếu tổ chức của bạn yêu cầu **chủ quyền dữ liệu, mạng riêng, biện pháp kiểm soát tuân thủ hoặc
lưu trữ trong Azure Cosmos DB, Azure Storage Account và Azure AI Search của riêng bạn**, thì
bạn cấu hình Capability Host để kết nối Agent Service với các tài nguyên đó.

Tóm lại trong một câu:

> Một **Hosted Agent** liên quan đến *nơi tác tử của bạn chạy*. Một **Capability Host** liên quan đến *nơi dữ liệu của
> tác tử được lưu trữ*.

| Mối quan tâm | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Điện toán / mở rộng quy mô / danh tính | ✅ Được cung cấp | — |
| Khả năng quan sát / truy vết | ✅ Được cung cấp | — |
| Quản lý phiên hội thoại và luồng | ✅ Được cung cấp | Chuyển hướng *vị trí lưu trữ* |
| Nơi lưu lịch sử hội thoại | Do Microsoft quản lý theo mặc định | Azure Cosmos DB của bạn |
| Nơi lưu các tệp đã tải lên | Do Microsoft quản lý theo mặc định | Azure Storage Account của bạn |
| Nơi lưu các vector embedding | Do Microsoft quản lý theo mặc định | Azure AI Search của bạn |
| Có cần thiết để chạy tác tử không? | ✅ Có (đó *là* máy chủ tác tử) | ❌ Không — tùy chọn |
| Cần thiết cho chủ quyền dữ liệu / Dùng lưu trữ của riêng bạn? | ❌ Chỉ riêng nó thì không đủ | ✅ Có |

---

## 3. Thiết lập tác tử cơ bản và tiêu chuẩn

Foundry mô tả hai cấu hình dữ liệu là **cơ bản** và **tiêu chuẩn** cho thiết lập tác tử.

```mermaid
flowchart TD
    Q{"Do you need data sovereignty,<br/>private networking, or storage<br/>in your own Azure resources?"}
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

### Khi nào nên dùng thiết lập cơ bản (không cần Capability Host)

- Phát triển, tạo mẫu và thử nghiệm.
- Các công cụ nội bộ mà chính sách xử lý dữ liệu cho phép dùng lưu trữ do Microsoft quản lý.
- Bạn muốn nhanh chóng có một tác tử hoạt động với lượng hạ tầng cần thiết ít nhất.

### Khi nào cần thiết lập tiêu chuẩn (Capability Host)

- **Chủ quyền dữ liệu** — toàn bộ dữ liệu của tác tử phải nằm trong đăng ký Azure của bạn/và khu vực của đăng ký đó.
- **Kiểm soát bảo mật** — bạn phải dùng tài khoản lưu trữ, cơ sở dữ liệu và dịch vụ tìm kiếm của riêng mình.
- **Tuân thủ** — bạn có yêu cầu pháp lý hoặc của tổ chức về nơi lưu dữ liệu.
- **Mạng riêng** — lưu lượng phải nằm bên trong mạng ảo của bạn (mạng ảo của riêng bạn).

> **Khuyến nghị từ Microsoft:** hãy dùng *các tài khoản Foundry riêng biệt* và/dự án cho thiết lập tiêu chuẩn và
> cơ bản. Tránh kết hợp các loại thiết lập trong cùng một tài khoản Foundry.

---

## 4. Cách Capability Host hoạt động

Một **Capability Host** là tài nguyên con được bạn cấu hình ở **hai phạm vi**: tài khoản **Foundry**
và dự án **Foundry**. Nó cho Agent Service biết nơi lưu trữ và xử lý dữ liệu của tác tử:
lịch sử hội thoại, tệp tải lên và kho vector.

Hai quy tắc quan trọng nhất là:

1. **Tài khoản trước, dự án sau.** Bạn không thể tạo capability host cấp dự án nếu chưa có
   capability host cấp tài khoản.
2. **Cấu hình không được kế thừa.** Capability host cấp **dự án** là cấu hình mà Agent Service
   thực sự đọc để xác định cần dùng những tài nguyên lưu trữ,/hội thoại và/vector nào. Các kết nối cấp tài khoản
   thì *không* được dự án tự động sử dụng — capability host cấp dự án phải
   tham chiếu rõ ràng đến các kết nối đó.

### Các kết nối cần có trong thiết lập tiêu chuẩn

Capability host tham chiếu đến các **kết nối** (được tạo trong tài khoản hoặc/dự án) Foundry của bạn, trỏ đến
tài nguyên Azure của bạn:

| Thuộc tính capability host | Lưu trữ | Tài nguyên Azure của bạn |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Định nghĩa tác tử + lịch sử hội thoại | Azure Cosmos DB |
| `storageConnections` | Tệp tải lên / lưu trữ blob | Azure Storage Account |
| `vectorStoreConnections` | Vector embedding dùng để truy xuất/tìm kiếm | Azure AI Search |
| `aiServicesConnections` *(tùy chọn)* | Triển khai mô hình của riêng bạn | Azure OpenAI |

Mỗi kết nối phải có `authType`, `category`, `target` (URL điểm cuối của **dịch vụ**, chứ không phải
ID tài nguyên), và phải có `metadata.ResourceId` (ID tài nguyên Azure đầy đủ) được điền; nếu không, Agent Service
không thể phân giải tài nguyên khi chạy.

### Cấu hình capability host (mặt phẳng điều khiển)

Hiện tại, capability host được quản lý thông qua **Azure Resource Manager REST API** (chưa có
SDK để quản lý capability host). Trước tiên, tạo capability host cấp **tài khoản** :

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Sau đó tạo capability host cấp **dự án** có tham chiếu đến các kết nối của bạn:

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

> **Các hạn chế cần nhớ:**
> - **Mỗi phạm vi chỉ có một capability host.** Nếu tạo thêm một capability host khác trong cùng phạm vi, yêu cầu sẽ trả về lỗi `409 Conflict`.
> - **Không thể cập nhật.** Để thay đổi cấu hình, bạn phải **xóa rồi tạo lại** capability host.
> - **Xóa sẽ làm mất dữ liệu.** Xóa capability host sẽ khiến các tác tử không còn truy cập được vào tệp,
>   hội thoại và kho vector mà host đó trỏ đến.

### Xác minh hoạt động

Sau khi cấu hình, hãy chạy một hội thoại thử nghiệm và xác nhận rằng:

- Các hội thoại xuất hiện trong **Azure Cosmos DB của bạn**.
- Tệp đã tải lên xuất hiện trong **Azure Storage Account của bạn**.
- Dữ liệu vector xuất hiện trong **chỉ mục Azure AI Search của bạn**.

---

## 5. Quản lý bộ nhớ và ngữ cảnh

“Quản lý phiên” (là tính năng của Hosted Agent) còn “nơi lưu trữ các luồng” (là mối quan tâm của
Capability Host; cả hai) kết hợp giúp tác tử của bạn có **bộ nhớ**:

- Một **luồng** (hội thoại) chứa các lượt trò chuyện theo thứ tự. Các lệnh gọi của luồng trong Responses API được nhóm
  với nhau thông qua `previous_response_id` (như bạn đã thấy trong các bài kiểm tra nhanh ở Bài học 4).
- Với **thiết lập cơ bản**, trạng thái luồng/và hội thoại được lưu trữ trên hệ thống do Microsoft quản lý.
- Với **thiết lập tiêu chuẩn**, trạng thái đó được lưu trữ **trong Azure Cosmos DB của bạn** thông qua
  `threadStorageConnections` — nhờ đó bạn có lịch sử hội thoại lâu dài, có thể truy vấn và nằm trong phạm vi chủ quyền dữ liệu của mình.

Đây là điểm khác biệt giữa một tác tử “ghi nhớ trong một phiên” và một hệ thống doanh nghiệp
lưu giữ mọi hội thoại trong ranh giới tuân thủ của riêng bạn.

---

## 6. Danh sách kiểm tra về quản trị và bảo mật

Dùng danh sách kiểm tra này khi đưa tác tử được lưu trữ từ giai đoạn tạo mẫu vào môi trường sản xuất:

- [ ] **Quyết định dùng thiết lập cơ bản hay tiêu chuẩn** dựa trên các câu hỏi ở §3 — ghi lại quyết định.
- [ ] **Chủ quyền dữ liệu:** nếu cần, hãy cấu hình Capability Host để lịch sử hội thoại
      (trong Cosmos DB), tệp (trong Storage)và vector (trong AI Search) nằm trong đăng ký Azure của bạn/và khu vực của đăng ký đó.
- [ ] **Mạng riêng:** với thiết lập tiêu chuẩn, hãy hạn chế lưu lượng bằng tính năng Bring Your Own Virtual
      Network để dữ liệu không thể rời khỏi mạng của bạn (giúp ngăn chặn việc thất thoát dữ liệu).
- [ ] **RBAC:** cấp quyền tối thiểu cần thiết. Để tạo capability host cần có quyền **Contributor** trên tài khoản
      Foundry; để cấp quyền truy cập vào tài nguyên Azure của bạn cần có quyền **User Access Administrator**
      hoặc **Owner**.
- [ ] **Quản trị công cụ MCP được lưu trữ:** xem xét từng máy chủ MCP mà tác tử có thể gọi và đặt chế độ
      **phê duyệt** (xem §7). Không bao giờ cung cấp một công cụ bên ngoài chưa được xem xét cho tác tử trong môi trường sản xuất.
- [ ] **Khả năng quan sát:** xác nhận rằng tính năng truy vết và/dữ liệu đo từ xa đã được bật (theo Bài học 3) để bạn có thể kiểm tra các lệnh gọi công cụ.
- [ ] **Chi phí:** Tài nguyên của riêng bạn (Cosmos DB, AI Search, Storage) được tính phí vào *đăng ký* của bạn —
      hãy định cỡ và theo dõi chúng. Với thiết lập cơ bản, chi phí lưu trữ được gộp vào dịch vụ được quản lý.

---

## 7. Công cụ MCP được lưu trữ và quy trình phê duyệt

Developer Onboarding Agent trong Bài học 4 đã sử dụng một **công cụ MCP được lưu trữ** —
[máy chủ MCP Microsoft Learn](https://learn.microsoft.com/api/mcp) — được thêm bằng:

```python
client.get_mcp_tool(
    name="Microsoft Learn MCP",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **(Giao thức ngữ cảnh mô hình, (MCP))** là một tiêu chuẩn mở cho phép tác tử tìm kiếm và gọi
các công cụ bên ngoài thông qua một giao diện thống nhất. **Công cụ MCP được lưu trữ** cho phép Foundry gọi máy chủ MCP thay mặt cho
tác tử. Có hai biện pháp quản trị quan trọng trong môi trường sản xuất:

- **`approval_mode`** — kiểm soát việc người dùng/có phải phê duyệt từng lần gọi công cụ hay không.
  - `never_require` là lựa chọn thuận tiện cho máy chủ chỉ đọc đáng tin cậy như Microsoft Learn.
  - Đối với máy chủ có thể **ghi dữ liệu** hoặc truy cập các hệ thống nhạy cảm, hãy yêu cầu phê duyệt để lệnh gọi được
    xem xét trước khi thực thi. Đây là **quy trình phê duyệt**.
- **Danh sách cho phép máy chủ** — chỉ kết nối với máy chủ MCP mà bạn đã xem xét và tin cậy. Hãy coi URL MCP
  như mọi thành phần phụ thuộc khác trong môi trường sản xuất.

> **Thử ngay:** thay đổi tác tử trong Bài học 4 để `approval_mode` yêu cầu phê duyệt, triển khai lại, rồi
> quan sát cách các lệnh gọi công cụ tạm dừng để chờ xác nhận trước khi chạy.

---

## Bài tập thực hành

1. **Phân loại tình huống.** Với mỗi tình huống sau, hãy quyết định dùng thiết lập *cơ bản* hay *tiêu chuẩn* và giải thích lý do:
   (a) một bản trình diễn tại hackathon, (b) một trợ lý hướng dẫn nhập viện xử lý thông tin nhận dạng cá nhân, (c) một bot
   FAQ nội bộ, (d) một tác tử ngân hàng phải giữ mọi dữ liệu trong cùng khu vực.
2. **Lập sơ đồ lưu trữ.** Với tác tử trong Bài học 4, hãy liệt kê thuộc tính capability host nào sẽ lưu trữ
   các dữ liệu sau: (a) lịch sử trò chuyện, (b) tệp nhân viên đã tải lên, (c) vector embedding.
3. **Thiết kế quy trình phê duyệt.** Thêm một công cụ MCP giả định “tạo phiếu Jira” vào tác tử.
   Bạn sẽ `approval_mode` dùng gì và vì sao?
4. **Đánh đổi về chi phí.** Viết hai hoặc ba câu về tác động chi phí khi chuyển từ thiết lập cơ bản
   sang thiết lập tiêu chuẩn cho một tác tử có lưu lượng cao.

---

## Tài nguyên

- [Capability host — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Thiết lập tác tử tiêu chuẩn (khả năng sẵn sàng cho doanh nghiệp tích hợp sẵn)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Dùng tài nguyên của riêng bạn](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Thiết lập môi trường cho tác tử của bạn (cơ bản so với tiêu chuẩn)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Thiết lập mạng riêng cho Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Thêm kết nối vào dự án của bạn](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Máy chủ MCP của Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Giao thức Ngữ cảnh Mô hình](https://modelcontextprotocol.io/)

---

**Trước:** [Bài học 4 — Triển khai tác tử](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Tiếp theo:** [Bài học 6 — Bộ công cụ Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->