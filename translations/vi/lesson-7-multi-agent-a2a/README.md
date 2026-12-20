# Bài học 7: Điều phối đa tác tử & Tác tử-tới-Tác tử (A2A)

Từ [Bài học 6](../lesson-6-toolbox/README.md) bạn có thể xây dựng các công cụ được quản trị và tác tử được lưu trữ.
Nhưng các hệ thống thực tế hiếm khi chỉ dùng **một** tác tử. Khi mở rộng quy mô, bạn kết hợp **nhiều** tác tử — một số do bạn
sở hữu, một số do các nhóm khác sở hữu, một số chạy hoàn toàn trong các tổ chức khác. Bài học này nói về
cách các tác tử phối hợp **với nhau**.

Bạn đã gặp một dạng thiết kế đa tác tử trong
[Bài học 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): mẫu **chuyển giao**
trong đó một tác tử phân loại yêu cầu chuyển tiếp đến các tác tử chuyên môn **trong cùng một tiến trình**. Bài học này tiến
thêm một cấp — đến **Tác tử-tới-Tác tử (A2A)**, giao thức mở dành cho các tác tử chạy như những
**dịch vụ kết nối mạng** và gọi lẫn nhau qua ranh giới tiến trình, nhóm và tổ chức.

## Mục tiêu học tập

Kết thúc bài học này, bạn sẽ có thể:

- Giải thích sự khác biệt giữa **điều phối trong tiến trình** (các quy trình/chuyển giao) và
  **giao tiếp Tác tử-tới-Tác tử (A2A)** và chọn cách phù hợp.
- Mô tả các thành phần cơ bản của A2A: **Thẻ tác tử**, **kỹ năng**, **tác vụ**, và **khám phá**.
- **Công khai** một tác tử Microsoft Agent Framework dưới dạng dịch vụ A2A bằng `A2AExecutor`.
- **Sử dụng** một tác tử từ xa như một đối tác kết nối mạng bằng `A2AAgent`.
- Áp dụng các mối quan tâm cấp doanh nghiệp cho A2A: **bảo mật, danh tính, quản trị, khả năng quan sát và chi phí**.

---

## Điều kiện tiên quyết

1. Đã hoàn thành [Bài học 2](../lesson-2-agent-development/README.md) (phát triển và điều phối tác tử).
2. Đối với **máy chủ**, một **dự án Microsoft Foundry** với một bản `gpt-5-codex` triển khai, và
   **Azure CLI** đã xác thực bằng `az login`. Máy khách cục bộ không cần thông tin xác thực Azure.
3. **Python 3.12+** đã cài đặt các phần phụ thuộc của khóa học (`python -m pip install -r requirements.txt`
   từ thư mục gốc của kho lưu trữ). Bộ `agent-framework-a2a` **điều hợp** đang ở giai đoạn phát hành trước; ví dụ sử dụng
   A2A Python SDK 1.x cùng với phần `http-server` extra và Uvicorn để phục vụ HTTP.
4. Đặt `FOUNDRY_PROJECT_ENDPOINT` trong thư mục gốc `.env`. Nếu bản triển khai lập trình của bạn có
   tên tùy chỉnh, hãy đặt `FOUNDRY_CODING_MODEL` thành tên đó; mặc định là `gpt-5-codex`.

---

## 1. Hai cách để các tác tử phối hợp

Không có một mẫu "đa tác tử" duy nhất. Hãy chọn mẫu phù hợp với **ranh giới**:

| Mẫu | Nơi các tác tử chạy | Cách chúng kết nối | Dùng khi |
|---------|------------------|------------------|----------|
| **Quy trình chuyển giao / Quy trình làm việc** (Bài học 2) | Một tiến trình, một cơ sở mã | Đồ thị trong bộ nhớ (`HandoffBuilder`, `WorkflowBuilder`) | Bạn sở hữu tất cả tác tử và triển khai chúng cùng nhau. |
| **Tác tử-tới-Tác tử (A2A)** (bài học này) | Các dịch vụ riêng biệt, vòng đời riêng biệt | Giao thức **A2A mở** qua HTTP, được khám phá thông qua **Thẻ tác tử** | Các tác tử thuộc sở hữu của những nhóm/hoặc tổ chức khác nhau, mở rộng độc lập hoặc được viết bằng các framework khác nhau. |

Chuyển giao là về **định tuyến bên trong một ứng dụng**. A2A là về **kết hợp tác tử thành
các dịch vụ độc lập** — tương đương với việc chuyển từ lời gọi hàm sang vi dịch vụ trong thế giới tác tử.

Cơ chế điều phối đa tác tử tùy chỉnh và các đối tác A2A kết nối mạng mà bạn xây dựng ở đây phù hợp với
**tác tử được lưu trữ** trong Foundry; Microsoft 365 Copilot **các tác tử công cụ tùy chỉnh** cũng hỗ trợ
các kịch bản tác tử-tới-tác tử.
Bộ khung Microsoft Copilot **(bản xem trước)** trong Foundry có thể ủy quyền cho các tác tử con tích hợp sẵn, nhưng
ranh giới đó không giống với ranh giới của các đối tác A2A được triển khai độc lập và kết nối mạng.
Công cụ A2A được quản lý của Foundry [công cụ A2A được quản lý](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
là một cách riêng biệt để **gọi** các tác tử từ xa: `a2a` đối với giao thức 1.0 hiện đã được cung cấp rộng rãi;
`a2a_preview` đối với giao thức 0.3 vẫn đang ở giai đoạn xem trước. Ở đây, bạn tự chạy **máy chủ và máy khách**;
cả hai đều không được ví dụ này triển khai.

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

> **Chúng kết hợp được với nhau.** Một bộ điều phối do bạn xây dựng bằng `HandoffBuilder` có thể có **các tác tử A2A từ xa**
> làm thành phần tham gia — định tuyến trong tiến trình đến các dịch vụ có thể chạy ở bất cứ đâu.

---

## 2. Các thành phần cơ bản của A2A

A2A là một **giao thức mở** (không dành riêng cho Microsoft), vì vậy Microsoft có thể sử dụng một tác tử A2A thông qua
Agent Framework, LangGraph, mã tùy chỉnh hoặc nền tảng của một công ty khác. Có bốn khái niệm quan trọng:

- **Thẻ tác tử** — một tài liệu JSON nhỏ, được công bố tại
  `/.well-known/agent-card.json`, quảng bá **tên, mô tả, URL, phiên bản,
  kỹ năng và khả năng của tác tử**. Đây là cách máy khách **khám phá** những việc một tác tử từ xa có thể làm.
- **Kỹ năng** — những việc tác tử được khai báo là có thể thực hiện (`id`, `name`, `description`, `tags`,
  `examples`). Máy khách (và mô hình) dùng thông tin này để quyết định có gọi tác tử hay không.
- **Tác vụ** — một dịch vụ có thể trả về trực tiếp một thông điệp hoặc theo dõi yêu cầu dưới dạng **tác vụ** (đã gửi →
  đang xử lý → đã hoàn tất/đã thất bại). Máy chủ này theo dõi tác vụ trong bộ nhớ và công bố
  văn bản được truyền trực tuyến dưới dạng một **hiện vật**: đầu ra mà máy khách đọc từ tác vụ đã hoàn tất.
- **Khám phá** — khi chỉ được cung cấp một URL, máy khách sẽ tải Thẻ tác tử và biết cách gọi tác tử đó.

---

## 3. Công khai một tác tử dưới dạng dịch vụ A2A — `a2a_server.py`

Phía **xây dựng/phục vụ** bọc trợ lý lập trình bằng `A2AExecutor`. Trong
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` Thẻ tác tử của nó thực hiện hai việc. Thứ nhất, thẻ
khai báo `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: máy khách
biết nơi gửi thông điệp và cách mã hóa thông điệp. Thứ hai, máy chủ thiết lập hai tuyến:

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

Lưu ý rằng mã của tác tử **không thay đổi** — `A2AExecutor` điều chỉnh tác tử hiện có của bạn để tuân theo giao thức.
Phần `FoundryTextExecutor` của ví dụ giữ lại một chi tiết của luồng Responses: bản chụp nhanh
văn bản cuối cùng **thay thế** các đoạn được truyền trực tuyến, thay vì nối thêm câu trả lời lần thứ hai.
Thẻ tác tử giúp tác tử có thể **được khám phá** bởi bất kỳ máy khách A2A nào.

---

## 4. Sử dụng một tác tử từ xa — `a2a_client.py`

Phía **sử dụng** kết nối với một tác tử từ xa **qua URL**, tải Thẻ tác tử của nó và gọi nó
giống hệt như một tác tử cục bộ. Xem [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Tại đây `url` là URL cơ sở của máy chủ đáng tin cậy. Chỉ truyền `url` đến `A2AAgent` sẽ tạo ra
một thẻ tối thiểu thay vì tải thẻ đã được công bố.

Đó chính là mục đích của A2A: từ phía bên gọi, một tác tử từ xa hoạt động như bất kỳ
`agent_framework` tác tử nào khác, vì vậy bạn có thể đưa nó vào quy trình làm việc hoặc chuyển giao cho nó — dù nó chạy
trong một tiến trình khác, trên một máy khác và thuộc sở hữu của một nhóm khác.

### Chạy toàn bộ quy trình

Chạy các lệnh này từ **thư mục gốc của kho lưu trữ**, bằng môi trường khóa học trong cả hai cửa sổ terminal.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Bạn sẽ thấy phản hồi của trợ lý lập trình được gửi qua giao thức A2A. Mở
`http://localhost:9000/.well-known/agent-card.json` trong trình duyệt để xem Thẻ tác tử đã công bố.
Nếu cổng 9000 đang bận, hãy đổi cả `A2A_PORT` và `A2A_SERVER_URL` trong `.env`. Giữ `A2A_HOST`
trên loopback: bản minh họa không có **xác thực**. Dừng máy chủ bằng Ctrl+C.

**Không cần Azure:** chạy `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Bài kiểm thử A2A
khởi chạy máy chủ trên một cổng loopback còn trống, khám phá Thẻ tác tử và gửi một yêu cầu
JSON-RPC thực sự qua `A2AAgent`. Chỉ tác tử dựa trên mô hình được thay bằng một tác tử có kết quả xác định.

---

## 5. Các mối quan tâm cấp doanh nghiệp

Việc biến tác tử thành các dịch vụ kết nối mạng kéo theo những mối quan tâm tương tự như trong mọi hệ thống phân tán —
cộng thêm một số vấn đề đặc thù của AI:

- **Danh tính và xác thực.** Các trường `security_schemes` và `security_requirements`
  **trong Thẻ tác tử mô tả**, nhưng không thực thi xác thực. Trước khi triển khai, hãy thực thi xác thực và
  ủy quyền cho từng bên gọi đối với tác vụ và ID ngữ cảnh của họ. Máy khách có thể đính kèm thông tin xác thực bằng
  `auth_interceptor`; hãy dùng HTTPS và URL tác tử đáng tin cậy cho các đối tác kết nối mạng.
- **Quản trị.** Kết hợp A2A với [Toolbox trong Bài học 6](../lesson-6-toolbox/README.md): một tác tử từ xa
  có thể được công bố dưới dạng **công cụ A2A** trong một toolbox được quản trị để RBAC, việc chèn thông tin xác thực
  và các chính sách bảo vệ được áp dụng tập trung.
- **Khả năng quan sát.** Giờ đây, một yêu cầu vượt qua ranh giới tiến trình, vì vậy hãy truyền thông tin theo dõi xuyên suốt cuộc gọi.
  Bật [Khả năng quan sát Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) trên **cả** bộ
  điều phối lẫn từng tác tử từ xa để có được một dấu vết xuyên suốt từ đầu đến cuối.
- **Quản lý phiên bản.** Thẻ tác tử có trường `version`. Hãy xem nó như một API: các thay đổi bổ sung thường an toàn;
  việc phá vỡ hợp đồng của một kỹ năng cần phiên bản mới và khoảng thời gian chuyển đổi để người dùng áp dụng.
- **Độ tin cậy.** Các tác tử từ xa có thể gặp lỗi độc lập. Hãy đặt thời hạn chờ (`A2AAgent(timeout=...)`) và
  xử lý lỗi một phần. `InMemoryTaskStore` làm mất tác vụ khi khởi động lại; các bản sao trong môi trường sản xuất cần
  một kho lưu trữ dùng chung, bền vững, có kiểm tra quyền sở hữu.
- **Chi phí.** Một tác tử từ xa có thể thực hiện không, một hoặc nhiều lần gọi mô hình. Việc phân nhánh có thể làm tăng gấp nhiều lần lượng token
  tiêu thụ; nên định tuyến đến **một** tác tử phù hợp thay vì phát tán yêu cầu đến nhiều tác tử.

Để tìm hiểu về tác tử nên chạy sau theo lịch hoặc sự kiện thay vì gọi ngay một đối tác, hãy xem
[Bài học 10: quy trình định kỳ](../lesson-10-routines/README.md) (bản xem trước).

---

## Bài tập thực hành

1. **Thêm dịch vụ thứ hai.** Sao chép `a2a_server.py` để công khai tác tử **tìm kiếm nhân viên** trên cổng
   9001 với Thẻ tác tử và các kỹ năng riêng. Chạy cả hai rồi cho máy khách gọi từng tác tử.
2. **Điều phối các đối tác từ xa.** Xây dựng một bộ định tuyến nhỏ `HandoffBuilder` (hoặc bộ định tuyến thuần) có các thành phần tham gia
   bao gồm hai `A2AAgent`trỏ đến hai dịch vụ của bạn. Định tuyến truy vấn đến dịch vụ phù hợp.
3. **Bảo mật.** Thêm một `auth_interceptor` vào máy khách và yêu cầu mã thông báo bearer ở máy chủ.
   Điều gì sẽ hỏng nếu thiếu mã thông báo? Bạn sẽ lưu mã thông báo ở đâu trong môi trường sản xuất?
4. **Chuyển giao hay A2A.** Viết hai đoạn ngắn: khi nào bạn sẽ giữ lại cơ chế chuyển giao trong tiến trình của
   Bài học 2, và khi nào độ phức tạp tăng thêm của A2A là hợp lý? Hãy đưa ra một ví dụ cụ thể cho mỗi trường hợp.

---

## Tài nguyên

- [Tự lưu trữ tác tử A2A — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Khả năng của quy trình làm việc và điều phối đa tác tử — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Đặc tả giao thức A2A](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Kết nối với điểm cuối A2A từ Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Tổng quan về Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Tác tử nhắc lệnh trong Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Sử dụng bộ khung Microsoft Copilot với tác tử nhắc lệnh (bản xem trước)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Thông báo về bộ khung Microsoft Copilot và khả năng phục hồi của tác tử được lưu trữ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Các tác tử được hỗ trợ bởi bộ khung Microsoft Copilot trong Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [So sánh tác tử khai báo và tác tử công cụ tùy chỉnh cho Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Tích hợp Microsoft Agent Framework với Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kết nối với các tác tử A2A từ xa bằng Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Trước:** [Bài học 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->