# Bài 7: Điều phối đa tác tử và giao tiếp giữa các tác tử (A2A)

Đến [Bài 6](../lesson-6-toolbox/README.md) bạn đã có thể xây dựng các công cụ được quản trị và các tác tử được lưu trữ.
Nhưng các hệ thống thực tế hiếm khi chỉ dùng **một** tác tử. Khi mở rộng quy mô, bạn kết hợp **nhiều** tác tử — một số do
bạn sở hữu, một số thuộc các nhóm khác, một số chạy hoàn toàn trong các tổ chức khác. Bài học này nói về
cách các tác tử làm việc **cùng nhau**.

Bạn đã gặp một dạng thiết kế đa tác tử trong
[Bài 2, `agent-orchestration.py`](../lesson-2-agent-development/README.md): mẫu **chuyển giao**
trong đó một tác tử phân loại chuyển yêu cầu đến các tác tử chuyên trách **trong cùng một tiến trình**. Bài học này tiến
lên một cấp — đến **Agent-to-Agent (A2A)**, giao thức mở dành cho các tác tử chạy như những
**dịch vụ mạng** độc lập và gọi lẫn nhau qua ranh giới tiến trình, nhóm và tổ chức.

## Mục tiêu học tập

Sau bài học này, bạn sẽ có thể:

- Giải thích sự khác biệt giữa **điều phối trong tiến trình** (chuyển giao/quy trình làm việc) và giao tiếp
  **Agent-to-Agent (A2A)** và chọn cách phù hợp.
- Mô tả các thành phần của A2A: **Agent Card**, **kỹ năng**, **tác vụ**, và **khám phá**.
- **Cung cấp** một tác tử Microsoft Agent Framework dưới dạng dịch vụ A2A bằng `A2AExecutor`.
- **Sử dụng** một tác tử từ xa như một tác tử ngang hàng qua mạng bằng `A2AAgent`.
- Áp dụng các yêu cầu doanh nghiệp cho A2A: **bảo mật, danh tính, quản trị, khả năng quan sát và chi phí**.

---

## Điều kiện tiên quyết

1. Đã hoàn thành [Bài 2](../lesson-2-agent-development/README.md) (phát triển và điều phối tác tử).
2. Một dự án **Microsoft Foundry** có bản triển khai mô hình hiện còn được hỗ trợ (ví dụ `gpt-5.1`, và
   `gpt-5-codex` cho ví dụ lập trình). Tránh dùng GPT-4o đã ngừng hỗ trợ / GPT-4.1.
3. **Azure CLI** đã xác thực: `az login`.
4. **Python 3.12+** với các gói phụ thuộc của khóa học đã được cài đặt (`pip install -r ../requirements.txt`).
   Bài 7 bổ sung các gói bản xem trước `agent-framework-a2a`, `a2a-sdk`, và `uvicorn` .
5. `FOUNDRY_PROJECT_ENDPOINT` và `FOUNDRY_MODEL` được đặt trong `.env` (xem README của khóa học).

---

## 1. Hai cách các tác tử làm việc cùng nhau

Không có một mẫu "đa tác tử" duy nhất. Hãy chọn mẫu phù hợp với **ranh giới**:

| Mẫu | Nơi tác tử chạy | Cách kết nối | Dùng khi |
|---------|------------------|------------------|----------|
| **Chuyển giao / Quy trình làm việc** (Bài 2) | Một tiến trình, một cơ sở mã | Đồ thị trong bộ nhớ (`HandoffBuilder`, `WorkflowBuilder`) | Bạn sở hữu tất cả tác tử và triển khai chúng cùng nhau. |
| **Agent-to-Agent (A2A)** (bài này) | Dịch vụ riêng biệt, vòng đời riêng biệt | Giao tiếp qua **giao thức A2A** mở trên HTTP, được khám phá qua **Agent Card** | Các tác tử thuộc các nhóm/tổ chức khác nhau, mở rộng quy mô độc lập hoặc được viết bằng các framework khác nhau. |

Chuyển giao là về **định tuyến trong một ứng dụng**. A2A là về **kết hợp các tác tử thành
dịch vụ độc lập** — tương đương với việc chuyển từ gọi hàm sang vi dịch vụ trong thế giới tác tử.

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

> **Hai cách có thể kết hợp.** Một bộ điều phối được xây dựng bằng `HandoffBuilder` có thể có **các tác tử A2A từ xa**
> làm thành phần tham gia — định tuyến trong tiến trình đến các dịch vụ có thể chạy ở bất cứ đâu.

---

## 2. Các thành phần của A2A

A2A là một **giao thức mở** (không dành riêng cho Microsoft), vì vậy tác tử A2A có thể được sử dụng bởi Microsoft
Agent Framework, LangGraph, mã tùy chỉnh hoặc nền tảng của một công ty khác. Có bốn khái niệm quan trọng:

- **Agent Card** — một tài liệu JSON nhỏ, được công bố tại
  `/.well-known/agent-card.json`, cung cấp **tên, mô tả, URL, phiên bản,
  kỹ năng và khả năng của tác tử**. Đây là cách máy khách **khám phá** những gì một tác tử từ xa có thể làm.
- **Kỹ năng** — những việc tác tử khai báo có thể thực hiện (`id`, `name`, `description`, `tags`,
  `examples`). Máy khách (và các mô hình) dùng thông tin này để quyết định có gọi tác tử hay không.
- **Tác vụ** — một lệnh gọi đến tác tử A2A là một **tác vụ** có vòng đời (đã gửi → đang xử lý →
  hoàn thành/thất bại). Máy chủ theo dõi tác vụ trong một **kho tác vụ**; các bản cập nhật theo luồng được hỗ trợ.
- **Khám phá** — máy khách chỉ cần URL để lấy Agent Card và biết cách gọi tác tử.

---

## 3. Cung cấp tác tử dưới dạng dịch vụ A2A — `a2a_server.py`

Phía **Xây dựng/cung cấp dịch vụ** bọc bất kỳ tác tử Microsoft Agent Framework nào bằng `A2AExecutor` và gắn nó
vào một ứng dụng HTTP A2A. Xem [`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py). Phần kết nối chính:

```python
from agent_framework.a2a import A2AExecutor
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill

agent = client.as_agent(name="coding-assistant", instructions="...")

agent_card = AgentCard(
    name="Coding Assistant",
    description="Generates runnable code samples...",
    url="http://localhost:9000/",
    version="1.0.0",
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=["text"],
    default_output_modes=["text"],
    skills=[AgentSkill(id="generate-code", name="Generate code",
                       description="Write a runnable code snippet.", tags=["code"])],
)

request_handler = DefaultRequestHandler(
    agent_executor=A2AExecutor(agent),
    task_store=InMemoryTaskStore(),
)
app = A2AStarletteApplication(agent_card=agent_card, http_handler=request_handler).build()
# served with uvicorn on port 9000
```

Lưu ý mã tác tử **không thay đổi** — `A2AExecutor` điều chỉnh tác tử hiện có của bạn để tương thích với giao thức.
Agent Card giúp tác tử **có thể được khám phá** bởi bất kỳ máy khách A2A nào.

---

## 4. Sử dụng tác tử từ xa — `a2a_client.py`

Phía **Sử dụng** kết nối với tác tử từ xa **bằng URL**, lấy Agent Card của tác tử và gọi nó
giống hệt một tác tử cục bộ. Xem [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
from agent_framework.a2a import A2AAgent

remote_agent = A2AAgent(name="remote-coding-assistant", url="http://localhost:9000")
result = await remote_agent.run("Write a Python function that reverses a string.")
print(result.text)
```

Đó chính là mục đích của A2A: từ phía bên gọi, một tác tử từ xa hoạt động như bất kỳ tác tử
`agent_framework` nào, vì vậy bạn có thể đưa nó vào quy trình làm việc hoặc chuyển giao cho nó — dù nó chạy
trong một tiến trình khác, trên một máy khác, do một nhóm khác sở hữu.

### Chạy toàn bộ quy trình

```bash
# Terminal 1 — start the A2A service
python a2a_server.py

# Terminal 2 — call it
python a2a_client.py "Write a Python function that reverses a string."
```

Bạn sẽ thấy phản hồi của trợ lý lập trình được gửi qua giao thức A2A. Mở
`http://localhost:9000/.well-known/agent-card.json` trong trình duyệt để xem Agent Card đã công bố.

---

## 5. Các yêu cầu doanh nghiệp

Việc biến tác tử thành dịch vụ mạng đặt ra những vấn đề giống như mọi hệ thống phân tán —
cùng một số vấn đề đặc thù của AI:

- **Danh tính và xác thực.** Không bao giờ cung cấp tác tử A2A mà không xác thực. Agent Card chứa
  `security` / `security_schemes`, và `A2AAgent` chấp nhận một `auth_interceptor` để bên gọi đính kèm
  thông tin xác thực (token bearer OAuth, khóa API). Dùng Entra ID / danh tính được quản lý để
  xác thực giữa các dịch vụ trong môi trường sản xuất; đặt dịch vụ sau một cổng kết nối.
- **Quản trị.** Kết hợp A2A với [Toolbox của Bài 6](../lesson-6-toolbox/README.md): một tác tử
  từ xa có thể được công bố dưới dạng **công cụ A2A** trong một toolbox được quản trị để RBAC, việc đưa thông tin xác thực vào
  và các chính sách bảo vệ được áp dụng tập trung.
- **Khả năng quan sát.** Giờ đây một yêu cầu đi qua ranh giới tiến trình, vì vậy hãy truyền thông tin truy vết qua các lệnh gọi.
  Bật [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) trên **cả** bộ
  điều phối và từng tác tử từ xa để có một dấu vết xuyên suốt.
- **Quản lý phiên bản.** Agent Card có một `version`. Hãy coi nó như một API: các thay đổi bổ sung là an toàn;
  thay đổi phá vỡ hợp đồng của một kỹ năng cần phiên bản mới và thời gian chuyển đổi cho bên sử dụng.
- **Độ tin cậy.** Các tác tử từ xa có thể thất bại độc lập. Đặt thời gian chờ (`A2AAgent(timeout=...)`), xử lý
  lỗi một phần và không để một tác tử ngang hàng chậm chặn toàn bộ quá trình điều phối.
- **Chi phí.** Mỗi lệnh gọi tác tử từ xa là một lần gọi mô hình riêng. Gọi phân nhánh làm tăng chi phí token —
  hãy dự trù ngân sách và ưu tiên định tuyến đến **một** tác tử phù hợp nhất thay vì gửi cho nhiều tác tử.

---

## Bài tập thực hành

1. **Thêm dịch vụ thứ hai.** Sao chép `a2a_server.py` để cung cấp tác tử **employee-search** trên cổng
   9001 với Agent Card và các kỹ năng riêng. Chạy cả hai và cho một máy khách gọi từng dịch vụ.
2. **Điều phối các tác tử ngang hàng từ xa.** Xây dựng một `HandoffBuilder` (hoặc bộ định tuyến đơn giản) có các thành phần tham gia
   bao gồm hai `A2AAgent`trỏ đến hai dịch vụ của bạn. Định tuyến một truy vấn đến dịch vụ phù hợp.
3. **Bảo mật.** Thêm một `auth_interceptor` vào máy khách và yêu cầu token bearer trên máy chủ.
   Điều gì không hoạt động nếu thiếu token? Bạn sẽ lưu token ở đâu trong môi trường sản xuất?
4. **Chuyển giao so với A2A.** Viết hai đoạn ngắn: khi nào bạn sẽ giữ cơ chế chuyển giao trong tiến trình của Bài 2,
   và khi nào độ phức tạp bổ sung của A2A là cần thiết? Cho một ví dụ cụ thể cho mỗi trường hợp.

---

## Tài nguyên

- [Agent-to-Agent (A2A) — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/a2a)
- [Điều phối đa tác tử — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/)
- [Đặc tả giao thức A2A](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service — các mẫu đa tác tử](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/connected-agents)

---

**Bài trước:** [Bài 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->