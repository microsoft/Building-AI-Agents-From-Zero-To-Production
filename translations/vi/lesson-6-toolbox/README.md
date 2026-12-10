# Bài học 6: Microsoft Toolbox — Công cụ được quản trị dành cho tác tử

Bởi [Bài học 5](../lesson-5-hosted-agents-production/README.md) tác tử được lưu trữ của bạn chạy trong
môi trường production với cấu hình lưu trữ và quản trị mà tổ chức của bạn cần. Nhưng hãy nhìn lại
tác tử ở Bài học 4: mọi công cụ đều được **mã hóa cứng** vào `main.py` — URL Microsoft Learn MCP, kho vector tìm kiếm tệp, v.v. Cách này hiệu quả với một tác tử. Nhưng nó
không **thể** mở rộng cho
một tổ chức có hàng chục tác tử và nhóm.

Bài học này giới thiệu **Microsoft Toolbox**: cách Foundry cho phép bạn xác định một tập hợp được tuyển chọn gồm các
công cụ **một lần**, quản lý chúng **tập trung**, và cung cấp chúng cho bất kỳ tác tử nào thông qua một **điểm cuối
được quản trị duy nhất**.

## Mục tiêu học tập

Kết thúc bài học này, bạn sẽ có thể:

- Giải thích vấn đề bùng phát công cụ mà Toolbox giải quyết.
- Mô tả các trụ cột **Xây dựng** và **Sử dụng** cùng các loại công cụ mà một toolbox có thể chứa.
- **Xây dựng** một phiên bản toolbox bằng Foundry SDK.
- **Sử dụng** toolbox từ tác tử được lưu trữ bằng Microsoft Agent Framework thông qua một điểm cuối MCP duy nhất.
- Dùng **quản lý phiên bản** để triển khai các thay đổi công cụ mà không cần thay đổi mã tác tử hoặc triển khai lại.
- Áp dụng **quản trị**: RBAC, chèn thông tin xác thực và các chính sách (RAI) .

---

## Điều kiện tiên quyết

1. Đã hoàn thành [Bài học 4](../lesson-4-agentdeployment/README.md) và tốt nhất là cả
   [Bài học 5](../lesson-5-hosted-agents-production/README.md).
2. Một dự án **Microsoft Foundry** có quyền tạo và quản lý tài nguyên toolbox.
3. **Azure CLI** đã xác thực: `az login`. Các API toolbox của Foundry yêu cầu
   `https://ai.azure.com/.default` phạm vi token (được hiển thị trong mã bên dưới).
4. **Python 3.12+** đã cài đặt các phần phụ thuộc của khóa học (`pip install -r ../requirements.txt`).
5. Một triển khai mô hình hiện hành, chưa bị ngừng hỗ trợ (ví dụ `gpt-5.1`). Tránh dùng GPT-4o đã ngừng hỗ trợ / và GPT-4.1.

---

## 1. Vấn đề: bùng phát công cụ

Một tác tử có thể phụ thuộc vào nhiều công cụ — API REST, máy chủ MCP, bộ kết nối và luồng — mỗi công cụ
có mô hình xác thực và nhóm sở hữu riêng. Khi mở rộng trong toàn tổ chức:

- Các nhóm **tự triển khai lại cùng một công cụ** một cách độc lập.
- **Thông tin xác thực bị sao chép** giữa các tác tử và kho mã.
- **Việc quản trị trở nên thiếu nhất quán** — mỗi tác tử tự thực thi (hoặc quên) chính sách.
- Bạn cũng **khó nắm được** những công cụ nào đang tồn tại hoặc ai đang sử dụng chúng.

Quá trình phát triển bị đình trệ — không phải vì mô hình không đủ năng lực, mà vì **việc tích hợp công cụ trở thành
nút thắt cổ chai**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

Doanh nghiệp đã có sẵn hạ tầng — cổng kết nối, kho thông tin xác thực, chính sách và khả năng quan sát.
Điều còn thiếu là trải nghiệm dành cho nhà phát triển để đóng gói hạ tầng đó thành thứ gì đó **có thể tái sử dụng,
dễ khám phá và được quản trị theo mặc định**. Đó chính là Toolbox.

---

## 2. Toolbox là gì

Một **Toolbox** là một **tài nguyên Foundry được quản lý**. Bạn xác định một tập hợp công cụ được tuyển chọn một lần, quản lý
chúng tập trung trong Foundry và cung cấp thông qua **một điểm cuối tương thích MCP duy nhất** mà bất kỳ
tác tử nào cũng có thể sử dụng. Trong thời gian chạy, nền tảng xử lý **việc chèn thông tin xác thực, làm mới token và
thực thi chính sách doanh nghiệp**.

Vì toolbox là một tài nguyên được quản lý, bạn có thể thêm, xóa hoặc cấu hình lại công cụ **mà không cần
thay đổi mã trong tác tử** — tác tử luôn kết nối với cùng một điểm cuối.

Toolbox bao quát vòng đời công cụ thông qua bốn trụ cột; **Xây dựng** và **Sử dụng** hiện đã có
sẵn:

| Trụ cột | Trạng thái | Chức năng |
|--------|--------|-----------------|
| **Xây dựng** | Đã có sẵn | Chọn công cụ, cấu hình xác thực tập trung và phát hành toolbox có thể tái sử dụng cho bất kỳ nhóm nào. |
| **Sử dụng** | Đã có sẵn | Kết nối bất kỳ tác tử nào với một điểm cuối tương thích MCP để tự động khám phá và gọi tất cả công cụ trong toolbox. |

Giao diện sử dụng **mở**: bất kỳ môi trường chạy hoặc ứng dụng khách nào tương thích MCP cũng có thể dùng toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio hoặc
mã tùy chỉnh.

### Các loại công cụ mà toolbox có thể chứa

Tìm kiếm web · MCP · Azure AI Search · Trình thông dịch mã · Tìm kiếm tệp · OpenAPI · **Tác tử với tác tử
(A2A)** · Fabric IQ · Tìm kiếm công cụ · Work IQ · Tự động hóa trình duyệt · Tham chiếu kỹ năng, cùng với
**một chính sách (RAI) Guardrail** được áp dụng ở cấp toolbox.

> **Mẹo:** Thêm một `description` vào **từng** công cụ để mô hình có thể chọn đúng công cụ. Toolbox
> cho phép tối đa **một công cụ không có tên cho mỗi loại** — hãy đặt tên
> duy nhất `name`cho từng phiên bản bổ sung cùng loại, nếu không bạn sẽ gặp `invalid_payload` lỗi.

---

## 3. Xây dựng toolbox

Toolbox được quản lý bằng các Foundry SDK (Python/.NET/JavaScript), REST API, `azd`và
**Microsoft Foundry Toolkit for VS Code**. Sau đây là (`azure-ai-projects`) mẫu Python:

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

Lưu ý điều bạn **không** làm: không có bí mật nào trong tác tử. Thông tin xác thực được lưu trong một
**kết nối** (`project_connection_id`) của Foundry và được nền tảng chèn vào lúc gọi.

> **Lưu ý về bản xem trước.** Việc **quản lý** (tạo và/cập nhật phiên bản toolbox) là tính năng xem trước.
> Các `project.toolboxes.*` thao tác được trình bày ở trên có trong các bản SDK xem trước và REST API, `azd`,
> cũng như trong **Foundry Toolkit for VS Code** — chúng **không** có trong SDK đã ghim `azure-ai-projects` được dùng
> ở những phần khác của khóa học này. Hãy xem đoạn mã trên là hình thức của bước Xây dựng; để thao tác qua giao diện, hãy tạo toolbox trong
> cổng thông tin Foundry **hoặc** Foundry Toolkit **Thao tác**. Sử dụng
> **bên dưới hiện hoạt động với SDK đã ghim của khóa học.** 4. Sử dụng toolbox từ tác tử

---

## Một toolbox cung cấp một

điểm cuối MCP **. Có hai mẫu:**. Vai trò

| Điểm cuối | Khi nào sử dụng | Bên sử dụng toolbox |
|------|----------|-------------|
| **Kết nối các tác tử. Luôn cung cấp** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | phiên bản mặc định **Nhà phát triển toolbox**. |
| **Kiểm thử một phiên bản cụ thể trước khi đưa lên sử dụng.** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Kết nối các tác tử với điểm cuối |

> **dành cho bên sử dụng *Vì điểm cuối này luôn cung cấp phiên bản mặc định, bạn* có thể đưa phiên bản mới lên sử dụng.** mà không cần thay đổi mã tác tử hoặc triển khai lại
> Tích hợp với tác tử được lưu trữ bằng Microsoft Agent Framework **Hãy nhớ lại tác tử ở Bài học 4, đã thêm một công cụ MCP được mã hóa cứng duy nhất bằng**.

### . Với

Toolbox, thay vào đó bạn trỏ `client.get_mcp_tool(...)`một
đến điểm cuối toolbox — và tác tử **nhận được** `MCPStreamableHTTPTool` mọi
công cụ trong toolbox, được quản trị tập trung: **Lưu ý tương ứng** : dùng một mô hình

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

hiện hành `.env` (chẳng hạn như **chứ** không phải `gpt-5.1`, **mô hình đã ngừng hỗ trợ** Kiểm tra trước
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **Trước khi kết nối toàn bộ tác tử, hãy kết nối một SDK ứng dụng khách MCP.** với (`pip install mcp`) điểm cuối dành riêng cho
> phiên bản **và liệt kê các công cụ để xác nhận chúng tải như mong đợi.** Chạy mẫu sử dụng

### Bài học này có kèm một mẫu có thể chạy được ở phía sử dụng,

. Mẫu dùng [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py)cùng một
mẫu bạn đã học ở Bài học 2, nhưng trỏ công cụ `FoundryChatClient.get_mcp_tool(...)` MCP duy nhất
đến điểm cuối **toolbox** — nhờ đó tác tử nhận được mọi công cụ được quản trị trong toolbox:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

Mở `http://localhost:8096` URL được in ra và đặt câu hỏi sử dụng một trong các công cụ của
toolbox. Thêm hoặc nâng cấp một công cụ trong toolbox rồi hỏi lại — **mà không thay đổi
mã này** — để thấy cách quản trị tập trung và quản lý phiên bản hoạt động.

---

## 5. Quản lý phiên bản: triển khai thay đổi công cụ an toàn

Quản lý phiên bản trong Toolbox cho phép bạn kiểm soát rõ ràng thời điểm các thay đổi có hiệu lực:

1. **Tạo** một phiên bản toolbox mới với bộ công cụ đã cập nhật.
2. **Kiểm thử** phiên bản đó qua điểm cuối dành riêng cho (nhà phát triển) .
3. **Đưa** phiên bản đó lên `default_version` khi bạn đã sẵn sàng.

Mọi tác tử được trỏ đến điểm cuối **dành cho bên sử dụng** sẽ tự động nhận phiên bản đã được đưa lên — **không cần
thay đổi mã, không cần triển khai lại**. (Phiên bản đầu tiên bạn tạo sẽ tự động được đưa lên làm mặc định.)

Đây là cách tương đương với triển khai blue/green trong quản trị công cụ: bạn kiểm tra thay đổi riêng biệt,
sau đó chuyển phiên bản mặc định cho mọi bên sử dụng cùng lúc.

---

## 6. Quản trị: cách Toolbox tăng cường khả năng kiểm soát

Toolbox được **quản trị theo mặc định**. Các cơ chế quản trị bạn cần biết:

- **RBAC.** Cấp vai trò **Foundry User** trong dự án cho từng danh tính: **nhà phát triển** quản lý các phiên bản toolbox,
  danh tính được quản lý của tác tử **dành cho tác tử được lưu trữ gọi công cụ khi** (chạy
  , và, đối với luồng OAuth,)người dùng cuối **có danh tính được ủy quyền.** Thông tin xác thực tập trung
- **Thông tin xác thực của công cụ được lưu trong các.** kết nối **của Foundry,**, không phải trong mã tác tử
  hoặc `.env` tệp. Nền tảng chèn thông tin xác thực và làm mới token trong thời gian chạy.
- **Cơ chế bảo vệ (chính sách RAI).** Gắn chính sách AI có trách nhiệm được đặt tên vào một phiên bản toolbox thông qua
  `policies.rai_config.rai_policy_name`. Chính sách này chạy ở **cấp toolbox**, độc lập với mọi bộ lọc nội dung ở cấp
  mô hình, sàng lọc đầu vào và đầu ra của công cụ.
- **Phê duyệt MCP.** Các biện pháp kiểm soát theo từng công cụ `require_approval` xác định liệu một lệnh gọi công cụ MCP có cần phê duyệt hay không —
  cùng khái niệm về quy trình phê duyệt mà bạn đã thấy trong [Bài học 5 §7](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **Mạng riêng.** Toolbox hỗ trợ cấu hình mạng ảo cho các doanh nghiệp cần
  giữ lưu lượng truy cập trong mạng của mình.
- **Khả năng quan sát.** Vì các công cụ được lập danh mục tập trung, cuối cùng bạn cũng có được danh sách các công cụ
  đang tồn tại và những ai đang sử dụng chúng.

---

## Bài tập thực hành

1. **Tái cấu trúc Bài học 4.** Tác tử ở Bài học 4 mã hóa cứng công cụ Microsoft Learn MCP. Phác thảo cách bạn
   sẽ chuyển công cụ đó vào một `agent-tools` toolbox và trỏ lại `main.py` đến điểm cuối dành cho bên sử dụng toolbox
   . Cần thay đổi gì trong `main.py`? Những gì sẽ không còn nằm ở đó?
2. **Thiết kế nâng cấp phiên bản.** Bạn cần thêm công cụ Tìm kiếm web vào một toolbox đang hoạt động được năm
   tác tử sử dụng. Mô tả trình tự tạo → kiểm thử → đưa lên sử dụng và giải thích vì sao không tác tử nào trong năm tác tử
   cần triển khai lại.
3. **Chọn danh tính xác thực.** Với một tác tử được lưu trữ gọi công cụ MCP dựa trên OAuth thông qua
   toolbox, hãy liệt kê những danh tính cần có vai trò **Foundry User** và lý do.
4. **Vị trí của cơ chế bảo vệ.** Giải thích sự khác nhau giữa bộ lọc nội dung ở cấp mô hình và một
   cơ chế bảo vệ của toolbox, đồng thời đưa ra một tình huống cụ thể cần dùng cơ chế bảo vệ của toolbox.

---

## Tài nguyên

- [Tạo, kiểm thử và triển khai toolbox trong Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Danh mục công cụ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Nhà cung cấp Microsoft Foundry (công cụ)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Tổng quan về cơ chế bảo vệ](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Bắt đầu với Foundry trong VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**Trước:** [Bài học 5 — Tác tử được lưu trữ trong môi trường production](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Tiếp theo:** [Bài học 7 — Đa tác tử và A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->