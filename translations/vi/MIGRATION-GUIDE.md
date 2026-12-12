# Hướng dẫn di chuyển — Microsoft Foundry Agent Framework (Tháng 7 năm 2026)

Hướng dẫn này ánh xạ bề mặt SDK mà các mẫu trong khóa học ban đầu được viết cho
sang các gói Microsoft Agent Framework được dùng trong đợt **di chuyển tháng 7 năm 2026**. Mọi ánh xạ và
chữ ký bên dưới đều đã được xác minh vào thời điểm đó bằng cách kiểm tra các gói đã cài đặt
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **Ảnh chụp SDK, không phải tài liệu tham khảo API hiện hành.** Thư mục gốc `requirements.txt` hiện chọn các phiên bản gói mới hơn
> so với đợt di chuyển được ghi lại này. Hãy dùng tài liệu này cho môi trường khóa học và tham khảo
> tài liệu [tham khảo tích hợp Foundry hiện hành](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> và [tài liệu tham khảo nhà cung cấp mô hình](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> trước khi cập nhật các lời gọi SDK. Các đoạn mã trước/và sau bên dưới là ví dụ di chuyển mang tính lịch sử.

Đối với khóa học hiện tại, hãy cài đặt các gói thành phần trong [requirements.txt](../../requirements.txt).
Đặc biệt, đừng chuyển đổi lời gọi cũ `client.get_toolbox()` trong bảng bên dưới:
hãy dùng [trình tiêu thụ Toolbox có thể chạy được](../../lesson-6-toolbox/toolbox_agent.py).
Để dùng tài nguyên agent có phiên bản thay vì agent framework cục bộ, hãy so sánh
[các ví dụ về prompt đã lưu và harness được quản lý](./lesson-2-agent-development/saved-agents/README.md)
với [runtime được lưu trữ](./lesson-4-agentdeployment/README.md).

> **Vì sao điều này quan trọng:** khi đổi thương hiệu thành **Microsoft Foundry**, bề mặt client đã thay đổi
> từ `agent_framework.azure` (các lớp cũ `AzureAI*` sang) các lớp **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). Các lớp công cụ được lưu trữ cấp cao nhất cũ
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) đã bị xóa; các công cụ được lưu trữ
> hiện được tạo **từ client** thông qua `get_*_tool(...)` các phương thức factory.

---

## 1. Ánh xạ import và client

| Cũ (mẫu trong khóa học) | Mới (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → trả về `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP phía máy khách) | không thay đổi — vẫn `from agent_framework import MCPStreamableHTTPTool` |

**Đổi tên tham số thông tin xác thực:** các client cũ nhận `async_credential=...`;
`FoundryChatClient` nhận `credential=...`.

---

## 2. Chữ ký đã xác minh

```python
FoundryChatClient(
    *, project_endpoint: str | None = None,   # or set AZURE_AI_PROJECT_ENDPOINT
    project_client: AIProjectClient | None = None,
    model: str | None = None,                 # or set the model env var
    credential=None, ...
)

client.as_agent(*, id=None, name=None, description=None, instructions=None,
                tools=None, context_providers=None, middleware=None, ...) -> Agent

client.get_file_search_tool(*, vector_store_ids: list[str],
                            max_num_results: int | None = None, ...)

client.get_mcp_tool(*, name: str, url: str | None = None,
                    approval_mode: "always_require" | "never_require" | dict | None = None,
                    allowed_tools: list[str] | None = None, ...)

client.get_toolbox(name: str, *, version: str | None = None)   # Microsoft Toolbox
client.configure_azure_monitor(enable_sensitive_data: bool = False)  # Observability
```

---

## 3. Trước / sau — một agent duy nhất với công cụ MCP được lưu trữ

**Trước** (`azure-learning-agent.py`):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework import HostedMCPTool
from agent_framework.azure import AzureAIClient

client = AzureAIClient(async_credential=AzureCliCredential())
agent = client.create_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=HostedMCPTool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

**Sau** (Microsoft Foundry):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=client.get_mcp_tool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

---

## 4. Trước / sau — tìm kiếm tệp được lưu trữ (kho vector)

**Trước** (`employee-search-agent.py`):

```python
from agent_framework import ChatAgent, HostedFileSearchTool, HostedVectorStoreContent
from agent_framework.azure import AzureAIAgentClient

file_search_tool = HostedFileSearchTool(
    inputs=[HostedVectorStoreContent(vector_store_id=os.environ["VECTOR_STORE_ID"])]
)
agent = ChatAgent(
    chat_client=AzureAIAgentClient(async_credential=AzureCliCredential()),
    instructions="...",
    tools=[file_search_tool],
)
```

**Sau**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. Mẫu async đã lỗi thời

**Trước** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` đã lỗi thời. Nên dùng công cụ được lưu trữ `client.get_mcp_tool(...)`
(không cần kết nối thủ công), hoặc nếu bắt buộc phải dùng công cụ phía máy khách `MCPStreamableHTTPTool`, hãy bọc nó
trong `asyncio.run(...)` hoặc một `async with` ngữ cảnh.

---

## 6. Các bề mặt nâng cao tại thời điểm di chuyển

| Khả năng | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **Khả năng quan sát / đánh giá** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **runtime agent được lưu trữ** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **Lưu ý.** Các đoạn mã này đã được xác minh import và chữ ký bằng các gói tháng 7 năm 2026 nêu trên.
> Để thực thi đầu cuối, ngoài ra cần có một dự án Microsoft Foundry, một mô hình chat
> đã triển khai và (để tìm kiếm tệp) một kho vector đã được điền dữ liệu.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->