# Bài học 7: Điều phối đa tác nhân & giao tiếp giữa các tác nhân (A2A)

Trong [Bài học 6](../lesson-6-toolbox/README.md) bạn có thể xây dựng các công cụ được quản trị và tác nhân được lưu trữ.
Nhưng các hệ thống thực tế hiếm khi chỉ dùng **một** tác nhân. Khi mở rộng quy mô, bạn kết hợp **nhiều** tác nhân — một số do bạn
sở hữu, một số thuộc các nhóm khác, một số hoàn toàn chạy trong các tổ chức khác. Bài học này nói về
cách các tác nhân hoạt động **cùng nhau**.

Bạn đã gặp một dạng thiết kế đa tác nhân trong
[Bài học 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): mẫu **chuyển giao**
trong đó tác nhân phân loại chuyển yêu cầu đến các tác nhân chuyên biệt **trong một quy trình duy nhất**. Bài học này nâng lên
một cấp — đến **giao tiếp giữa các tác nhân (A2A)**, giao thức mở dành cho các tác nhân chạy dưới dạng dịch vụ độc lập được
**kết nối mạng** và gọi lẫn nhau qua ranh giới quy trình, nhóm và tổ chức.

## Mục tiêu học tập

Kết thúc bài học này, bạn sẽ có thể:

- Giải thích sự khác biệt giữa **điều phối trong quy trình** (chuyển giao/và quy trình làm việc) với
  **giao tiếp giữa các tác nhân (A2A)** và chọn cách phù hợp.
- Mô tả các khối cấu thành A2A: **Thẻ tác nhân**, **kỹ năng**, **tác vụ**, và **khám phá**.
- **Cung cấp** một tác nhân Microsoft Agent Framework dưới dạng dịch vụ A2A bằng `A2AExecutor`.
- **Sử dụng** một tác nhân từ xa như một đối tác qua mạng bằng `A2AAgent`.
- Áp dụng các mối quan tâm cấp doanh nghiệp vào A2A: **bảo mật, danh tính, quản trị, khả năng quan sát và chi phí**.

---

## Điều kiện tiên quyết

1. Đã hoàn thành [Bài học 2](../lesson-2-agent-development/README.md) (phát triển và điều phối tác nhân).
2. Đối với **máy chủ**, một **dự án Microsoft Foundry** có một bản triển khai, và `gpt-5-codex` Azure CLI
   **đã xác thực bằng** ; máy khách cục bộ không cần thông tin xác thực Azure. `az login`. Máy khách cục bộ không cần thông tin xác thực Azure.
3. **Python 3.12+** đã cài đặt các phần phụ thuộc của khóa học (`python -m pip install -r requirements.txt`
   từ thư mục gốc của kho lưu trữ). `agent-framework-a2a` **bộ chuyển đổi** đang ở trạng thái phát hành trước; ví dụ sử dụng
   SDK Python A2A 1.x cùng phần bổ sung `http-server` và Uvicorn để phục vụ HTTP.
4. Đặt `FOUNDRY_PROJECT_ENDPOINT` trong thư mục gốc `.env`. Nếu bản triển khai mã của bạn có tên tùy chỉnh, hãy đặt
   thành tên đó; mặc định là `FOUNDRY_CODING_MODEL` . `gpt-5-codex`.

---

## 1. Hai cách để các tác nhân phối hợp

Không có một mẫu đa tác nhân duy nhất. Hãy chọn mẫu phù hợp với **ranh giới**:

| Mẫu | Nơi tác nhân chạy | Cách chúng kết nối | Dùng khi |
|---------|------------------|------------------|----------|
| **Chuyển giao / Quy trình** (Bài học 2) | Một quy trình, một cơ sở mã | Đồ thị trong bộ nhớ (`HandoffBuilder`, `WorkflowBuilder`) | Bạn sở hữu tất cả tác nhân và triển khai chúng cùng nhau. |
| **Giao tiếp giữa các tác nhân (A2A)** (bài học này) | Các dịch vụ riêng biệt, vòng đời riêng biệt | Mở **giao thức A2A** qua HTTP, được khám phá thông qua **Thẻ tác nhân** | Các tác nhân thuộc sở hữu của những nhóm khác nhau/hoặc tổ chức, mở rộng quy mô độc lập hay được viết bằng các framework khác nhau. |

Chuyển giao là về **định tuyến bên trong một ứng dụng**. A2A là về **kết hợp tác nhân thành
các dịch vụ độc lập** — tương đương với việc chuyển từ lời gọi hàm sang vi dịch vụ đối với tác nhân.

Cách điều phối đa tác nhân tùy chỉnh và các đối tác A2A qua mạng mà bạn xây dựng ở đây thuộc
**lộ trình tác nhân được lưu trữ** trong Foundry; các tác nhân **engine tùy chỉnh của Microsoft 365 Copilot** cũng hỗ trợ
các tình huống giao tiếp giữa tác nhân với tác nhân.
Bộ điều phối Microsoft Copilot **(bản xem trước)** trong Foundry có thể ủy quyền cho các tác nhân con tích hợp sẵn, nhưng
đó không phải là ranh giới giống với các đối tác A2A qua mạng được triển khai độc lập.
Công cụ A2A được quản lý của Foundry [công cụ A2A được quản lý](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
là một cách riêng để **gọi** các tác nhân từ xa: `a2a` cho giao thức 1.0 hiện đã được phát hành chính thức;
`a2a_preview` cho giao thức 0.3 vẫn đang ở trạng thái xem trước. Ở đây, bạn tự chạy **máy chủ và máy khách**;
cả hai đều không được ví dụ triển khai.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **Chúng kết hợp.** Một bộ điều phối bạn xây dựng bằng `HandoffBuilder` có thể có **các tác nhân A2A từ xa**
> làm thành phần tham gia — định tuyến trong quy trình đến các dịch vụ vốn có thể chạy ở bất cứ đâu.

---

## 2. Các khối cấu thành A2A

A2A là một **giao thức mở** (không dành riêng cho Microsoft), vì vậy Microsoft
Agent Framework, LangGraph, mã tùy chỉnh hoặc ngăn xếp của một công ty khác đều có thể sử dụng tác nhân A2A. Có bốn khái niệm quan trọng:

- **Thẻ tác nhân** — một tài liệu JSON nhỏ, được công bố tại
  `/.well-known/agent-card.json`, giới thiệu **tên, mô tả, URL, phiên bản
  kỹ năng và khả năng của tác nhân**. Đây là cách máy khách **khám phá** những gì một tác nhân từ xa có thể làm.
- **Kỹ năng** — những việc tác nhân được khai báo là có thể thực hiện (`id`, `name`, `description`, `tags`,
  `examples`). Máy khách (và mô hình) dùng chúng để quyết định có gọi tác nhân hay không.
- **Tác vụ** — dịch vụ có thể trả về thông báo trực tiếp hoặc theo dõi yêu cầu dưới dạng một **tác vụ** (đã gửi →
  đang xử lý → đã hoàn tất/đã thất bại). Máy chủ này theo dõi tác vụ trong bộ nhớ và công bố
  văn bản được truyền trực tuyến dưới dạng một **hiện vật**: là đầu ra mà máy khách đọc từ tác vụ đã hoàn tất.
- **Khám phá** — máy khách chỉ cần có URL là có thể tải Thẻ tác nhân và biết cách gọi tác nhân.

---

## 3. Cung cấp tác nhân dưới dạng dịch vụ A2A — `a2a_server.py`

Phần **xây dựng/phục vụ** bọc trợ lý lập trình bằng `A2AExecutor`. Trong
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` thực hiện hai việc. Thứ nhất, Thẻ tác nhân của nó
khai báo `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: máy khách
biết cả nơi gửi thông báo lẫn cách mã hóa thông báo đó. Thứ hai, máy chủ gắn kết hai tuyến:

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

Lưu ý rằng mã tác nhân **không thay đổi** — `A2AExecutor` chuyển tác nhân hiện có của bạn sang giao thức này.
Phần `FoundryTextExecutor` của ví dụ giữ nguyên một chi tiết của luồng Responses: ảnh chụp nhanh
văn bản cuối cùng **thay thế** các đoạn được truyền trực tuyến thay vì nối thêm câu trả lời lần thứ hai.
Thẻ tác nhân giúp tác nhân **có thể được khám phá** bởi bất kỳ máy khách A2A nào.

---

## 4. Sử dụng tác nhân từ xa — `a2a_client.py`

Phần **sử dụng** kết nối với một tác nhân từ xa **bằng URL**, tải Thẻ tác nhân của nó và gọi nó
y như một tác nhân cục bộ. Xem [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

Ở đây `url` là URL cơ sở của máy chủ đáng tin cậy. Chỉ truyền `url` đến `A2AAgent` sẽ tạo
một thẻ tối giản thay vì tải thẻ đã công bố.

Đó là toàn bộ ý tưởng của A2A: từ phía bên gọi, một tác nhân từ xa hoạt động như bất kỳ
`agent_framework` tác nhân nào khác, nên bạn có thể đưa nó vào quy trình làm việc hoặc chuyển giao cho nó — dù nó chạy
trong một quy trình khác, trên một máy khác và thuộc sở hữu của một nhóm khác.

### Chạy từ đầu đến cuối

Chạy các lệnh này từ **thư mục gốc của kho lưu trữ**, với môi trường khóa học trong cả hai cửa sổ dòng lệnh.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Bạn sẽ thấy phản hồi của trợ lý lập trình được gửi qua giao thức A2A. Mở
`http://localhost:9000/.well-known/agent-card.json` trong trình duyệt để xem Thẻ tác nhân đã công bố.
Nếu cổng 9000 đang bận, hãy đổi cả `A2A_PORT` và `A2A_SERVER_URL` trong `.env`. Giữ `A2A_HOST`
ở địa chỉ loopback: bản minh họa **không có xác thực**. Dừng máy chủ bằng Ctrl+C.

**Không cần Azure:** chạy `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Bài kiểm thử A2A
khởi động máy chủ trên một cổng loopback khả dụng, khám phá Thẻ tác nhân và gửi một yêu cầu
JSON-RPC thực sự qua `A2AAgent`. Chỉ tác nhân được hỗ trợ bởi mô hình được thay bằng một tác nhân có tính xác định.

---

## 5. Các mối quan tâm cấp doanh nghiệp

Việc chuyển tác nhân thành dịch vụ qua mạng dẫn đến những mối quan tâm giống như trong mọi hệ thống phân tán —
cộng thêm một số vấn đề đặc thù của AI:

- **Danh tính và xác thực.** Thẻ tác nhân có `security_schemes` và `security_requirements`
  **mô tả**, nhưng không thực thi việc xác thực. Trước khi triển khai, hãy thực thi xác thực và
  phân quyền cho từng tác vụ và ID ngữ cảnh của bên gọi. Máy khách có thể đính kèm thông tin xác thực bằng
  `auth_interceptor`; hãy dùng HTTPS và URL tác nhân đáng tin cậy cho các đối tác qua mạng.
- **Quản trị.** Kết hợp A2A với [Toolbox trong Bài học 6](../lesson-6-toolbox/README.md): một tác nhân từ xa
  có thể được công bố dưới dạng **công cụ A2A** bên trong một toolbox được quản trị để RBAC, việc chèn thông tin xác thực
  và các chính sách rào chắn được áp dụng tập trung.
- **Khả năng quan sát.** Yêu cầu giờ đây vượt qua ranh giới quy trình, vì vậy hãy truyền thông tin theo dõi xuyên suốt lời gọi.
  Bật [Khả năng quan sát của Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) trên **cả** bộ điều phối lẫn
  từng tác nhân từ xa để có được một dấu vết xuyên suốt từ đầu đến cuối.
- **Quản lý phiên bản.** Thẻ tác nhân có trường `version`. Hãy xem nó như một API: các thay đổi bổ sung đều an toàn;
  việc phá vỡ hợp đồng của một kỹ năng cần phiên bản mới và khoảng thời gian chuyển đổi cho bên sử dụng.
- **Độ tin cậy.** Các tác nhân từ xa có thể gặp lỗi độc lập. Đặt thời gian chờ (`A2AAgent(timeout=...)`) và
  xử lý lỗi một phần. `InMemoryTaskStore` làm mất tác vụ khi khởi động lại; các bản sao trong môi trường sản xuất cần
  một kho lưu trữ dùng chung, bền vững với bước kiểm tra quyền sở hữu.
- **Chi phí.** Một tác nhân từ xa có thể thực hiện không, một hoặc nhiều lời gọi mô hình. Việc phân tán yêu cầu có thể nhân lên lượng token
  được tiêu thụ; hãy ưu tiên định tuyến đến **một** tác nhân phù hợp thay vì phát tán đến nhiều tác nhân.

Để chạy tác nhân theo lịch hoặc sự kiện vào lúc sau thay vì gọi ngay một đối tác, hãy xem
[Bài học 10: quy trình tự động](../lesson-10-routines/README.md) (bản xem trước).

---

## Bài tập thực hành

1. **Thêm dịch vụ thứ hai.** Sao chép `a2a_server.py` để cung cấp tác nhân **tìm kiếm nhân viên** trên cổng
   9001, với Thẻ tác nhân và kỹ năng riêng. Chạy cả hai rồi để máy khách gọi từng dịch vụ.
2. **Điều phối các đối tác từ xa.** Xây dựng một bộ định tuyến nhỏ `HandoffBuilder` (hoặc bộ định tuyến thông thường) có các thành phần tham gia
   bao gồm hai `A2AAgent`trỏ đến hai dịch vụ của bạn. Định tuyến truy vấn đến dịch vụ phù hợp.
3. **Bảo mật dịch vụ.** Thêm một `auth_interceptor` vào máy khách và yêu cầu máy chủ dùng bearer token.
   Điều gì sẽ xảy ra nếu thiếu token? Trong môi trường sản xuất, bạn sẽ lưu token ở đâu?
4. **Chuyển giao so với A2A.** Viết hai đoạn ngắn: khi nào bạn sẽ giữ cách
   chuyển giao trong quy trình của Bài học 2, và khi nào độ phức tạp bổ sung của A2A là chính đáng? Hãy đưa ra một ví dụ cụ thể cho mỗi trường hợp.

---

## Tài liệu tham khảo

- [Tự lưu trữ tác nhân A2A — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Khả năng quy trình làm việc và điều phối đa tác nhân — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Đặc tả giao thức A2A](https://a2a-protocol.org/)
- [SDK Python A2A (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Kết nối đến điểm cuối A2A từ Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Tổng quan về Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Tác nhân prompt trong Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Sử dụng bộ điều phối Microsoft Copilot với tác nhân prompt (bản xem trước)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Thông báo về bộ điều phối Microsoft Copilot và khả năng phục hồi của tác nhân được lưu trữ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Tác nhân được hỗ trợ bởi bộ điều phối Microsoft Copilot trong Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [So sánh tác nhân khai báo và tác nhân engine tùy chỉnh cho Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Tích hợp Microsoft Agent Framework với Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kết nối với tác nhân A2A từ xa bằng Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Trước đó:** [Bài học 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->