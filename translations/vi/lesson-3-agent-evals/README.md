# Bài học 3: Đánh giá tác tử bằng Microsoft Foundry

Chào mừng bạn đến với bài học thứ ba của khóa học **"Xây dựng tác tử AI từ số 0 đến môi trường production"** !!

Trong [Bài học 2](../lesson-2-agent-development/README.md) bạn đã xây dựng các tác tử. Trong bài học này, bạn
sẽ học cách trả lời một câu hỏi khó hơn nhiều: **chúng có hoạt động tốt không?** Đưa một tác tử vào vận hành
thì dễ; nhưng biết liệu nó định tuyến chính xác, bám sát dữ liệu của bạn và sử dụng
các công cụ đúng cách hay không mới là điều phân biệt bản demo với hệ thống production.

Trong bài học này, chúng ta sẽ tìm hiểu:

- Vì sao việc đánh giá tác tử quan trọng và khác với kiểm thử truyền thống như thế nào
- Sự khác biệt giữa **khả năng quan sát**, **kiểm thử nhanh**, và **đánh giá**
- Quy trình nhiều tác tử mà chúng ta sẽ đo lường
- Các bộ đánh giá tích hợp sẵn của **Microsoft Foundry** (mức độ liên quan, tính bám sát dữ liệu, độ chính xác khi gọi công cụ, mức độ sử dụng đầu ra công cụ)
- Hướng dẫn từng bước về quy trình đánh giá trong [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Cách chạy và đọc kết quả

---

## Vì sao cần đánh giá tác tử?

Một bài kiểm thử đơn vị truyền thống khẳng định rằng `add(2, 2) == 4`. Tác tử không hoạt động theo cách đó — cùng một
lời nhắc có thể tạo ra cách diễn đạt khác nhau mỗi lần chạy, các công cụ có thể được gọi theo thứ tự khác nhau, và
“đúng” thường là vấn đề về mức độ chứ không phải đúng/sai. Bạn không thể kiểm tra chuỗi chính xác.

Thay vào đó, bạn đánh giá tác tử theo các **chiều chất lượng** bằng cách sử dụng các bộ *đánh giá dựa trên mô hình* (còn
được gọi là “LLM-as-a-judge”) cùng với các kiểm tra xác định về cách sử dụng công cụ. Cách này cho bạn biết những điều như:

- Câu trả lời có thực sự giải đáp câu hỏi không? (**mức độ liên quan**)
- Câu trả lời có được dữ liệu truy xuất hỗ trợ không, hay tác tử đã bịa ra thông tin? (**tính bám sát dữ liệu**)
- Tác tử có gọi đúng công cụ với các đối số chính xác không? (**độ chính xác khi gọi công cụ**)
- Tác tử có thực sự sử dụng những gì công cụ trả về không? (**mức độ sử dụng đầu ra công cụ**)

### Ba lớp chất lượng bổ trợ cho nhau

Đây không phải những kỹ thuật cạnh tranh với nhau — một tác tử production sử dụng cả ba:

| Lớp | Câu hỏi cần trả lời | Chi phí | Thời điểm chạy | Được đề cập trong |
|-------|--------------------|------|--------------|------------|
| **Khả năng quan sát / truy vết** | *Tác tử đã làm gì, từng bước một?* | Việc thu thập và lưu giữ dữ liệu đo từ xa có thể phát sinh chi phí | Liên tục trong môi trường production, sau khi cấu hình | Bài học này |
| **Kiểm thử nhanh** | *Tác tử có thể truy cập được và làm theo lời nhắc cơ bản không?* | Một hoặc nhiều lần gọi mô hình trực tiếp | Thủ công sau khi triển khai trong khóa học này | [Bài học 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Đánh giá** | *Mức độ **tốt** của các phản hồi?* | Chậm hơn, tính phí theo mức sử dụng mô hình | Theo yêu cầu / hằng đêm / trước khi phát hành | Bài học này |

Kiểm thử nhanh trả lời “có bị lỗi không?”; đánh giá trả lời “có tốt không?”. Bạn cần cả hai.

---

## Điều kiện tiên quyết

1. Đã hoàn thành [Bài học 2](../lesson-2-agent-development/README.md) (các tác tử + kho vector).
2. Một **dự án Microsoft Foundry** với vai trò **Foundry User** và một triển khai chat cho bộ đánh giá. Kiểm tra [các điều kiện tiên quyết về đánh giá trên đám mây](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** đã xác thực: `az login`.
4. **Python 3.12+** và môi trường ảo của Bài học 2 đã được kích hoạt. Từ thư mục gốc của kho lưu trữ:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Tái sử dụng các biến ở thư mục gốc của kho lưu trữ `.env`:

   | Biến | Mục đích |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Endpoint dự án Foundry của bạn (`https://<account>.services.ai.azure.com/api/projects/<project>`). Được các tác tử đọc từ `FoundryChatClient` **và** trình trợ giúp đánh giá. |
   | `FOUNDRY_MODEL` | Triển khai mô hình mà các **tác tử** sử dụng (ví dụ: `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Triển khai cho các yêu cầu lập trình (mặc định là `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Kho vector danh bạ nhân viên được tạo trong Bài học 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Triển khai mô hình được các bộ đánh giá **sử dụng** (mặc định là `FOUNDRY_MODEL`, sau đó `gpt-5.1`) |

> Bản thân các bộ đánh giá cũng được hỗ trợ bởi một mô hình, vì vậy `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> xác định triển khai nào sẽ thực hiện đánh giá — không nhất thiết phải là cùng mô hình mà các
> tác tử của bạn sử dụng.

---

## Quy trình chúng ta sẽ đánh giá

Để đánh giá một hệ thống, trước tiên bạn phải chạy hệ thống đó. Bài học này tái sử dụng quy trình **Developer Onboarding**
nhiều tác tử: một bộ điều phối **phân loại** chuyển giao công việc cho ba tác tử chuyên trách.

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

Quy trình được xây dựng bằng cơ chế điều phối **chuyển giao** của Microsoft Agent Framework. Điểm
cốt lõi trong việc đánh giá là **lượt của từng tác tử được lưu ở phía máy chủ** và được xác định bằng một
`response_id`. Chúng ta cung cấp các ID đó cho dịch vụ đánh giá.

---

## Quy trình đánh giá, từng bước một

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) triển khai quy trình gồm sáu bước. Sau đây là chức năng của từng bước
và lý do thực hiện.

### Bước 1 — Chạy quy trình và theo dõi ID phản hồi

Mẫu truyền `store=True` vào các tùy chọn mặc định của từng tác tử rồi chạy `workflow.run(query, stream=True)`. Với mỗi tác tử, mẫu ghi lại từng `AgentResponseUpdate.response_id`riêng biệt. ID phản hồi xác định một phản hồi mô hình đã lưu, chứ không phải toàn bộ cuộc hội thoại. Các phản hồi đã lưu là
dữ liệu gốc để đánh giá — bạn đang chấm điểm các phản hồi *thực tế* theo dạng production, chứ không phải các phản hồi được tạo lại
.

### Bước 2 — Tóm tắt dữ liệu đã thu thập

Bản tóm tắt nhanh in ra số lượng phản hồi mà mỗi tác tử tạo ra, để bạn xác nhận quy trình
đã thực sự chạy các tác tử mà bạn định chấm điểm.

### Bước 3 — Lấy các phản hồi cuối cùng

phản hồi cuối cùng của mỗi tác tử được lấy `response_id` thông qua máy khách tương thích OpenAI của dự án
để (`project_client.get_openai_client().responses.retrieve(...)`) bạn có thể xem trước
văn bản sẽ được đánh giá.

### Bước 4 — Tạo lượt đánh giá

Một lượt đánh giá được tạo với bốn bộ đánh giá tích hợp sẵn của Foundry **—**:

| Bộ đánh giá | `evaluator_name` | Chỉ số đo lường |
|-----------|------------------|------------------|
| Mức độ liên quan | `builtin.relevance` | Phản hồi có đáp ứng yêu cầu của người dùng không? |
| Tính bám sát dữ liệu | `builtin.groundedness` | Phản hồi có được dữ liệu công cụ truy xuất/hỗ trợ (hay bị bịa ra không?)? |
| Độ chính xác khi gọi công cụ | `builtin.tool_call_accuracy` | Các công cụ phù hợp có được gọi với đúng đối số không? |
| Mức độ sử dụng đầu ra công cụ | `builtin.tool_output_utilization` | Tác tử có thực sự dùng kết quả từ công cụ trong câu trả lời không? |

Mỗi bộ đánh giá được khởi tạo bằng triển khai có tên trong `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Vì sao chọn bốn bộ này?** Mức độ liên quan và tính bám sát dữ liệu đo lường *chất lượng câu trả lời*; Hai bộ đánh giá công cụ
> đo lường *hành vi của tác tử* — khía cạnh mà các chỉ số NLP truyền thống hoàn toàn bỏ sót. Với một hệ thống
> nhiều tác tử sử dụng công cụ, các chỉ số về công cụ thường là nơi ẩn chứa những hồi quy thực sự.

### Bước 5 — Chạy lượt đánh giá

Các phản hồi đã thu thập `response_id`được chuyển cho `evals.runs.create(...)` làm nguồn dữ liệu. Dịch vụ
chạy lại từng phản hồi đã lưu qua mọi bộ đánh giá.

### Bước 6 — Theo dõi và đọc kết quả

Khi hoàn tất, mẫu in ra số lượng kết quả và một
**`report_url`** — liên kết trực tiếp đến cổng thông tin Foundry, nơi bạn có thể xem điểm số theo từng chỉ số,
số lượt đạt/và không đạt, cùng các phản hồi được đánh giá riêng lẻ. Lượt chạy thất bại hoặc bị hủy sẽ gây ra lỗi. Mẫu dừng thăm dò sau 15 phút; việc này **không** hủy lượt chạy trên đám mây. Dùng ID được in ra để kiểm tra trên cổng thông tin.

---

## Chạy chương trình

```bash
python lesson-3-agent-evals/agent-evals.py
```

Theo mặc định, chương trình đánh giá truy vấn ví dụ đầu tiên
(`"I'm new here! Has anyone worked at Microsoft here?"`). Hai truy vấn ví dụ khác để tìm hiểu và lập trình
có trong `run_evaluation_workflow()` — thay đổi biến `query` để thử các tình huống định tuyến
giúp chạy nhiều tác tử hơn trong một lượt.

Luồng dự kiến trên bảng điều khiển:

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## Khả năng quan sát và truy vết

Đánh giá cho bạn biết *các phản hồi tốt đến đâu* ; **khả năng quan sát** cho bạn biết *điều gì đã xảy ra*
để tạo ra chúng. Tập lệnh đánh giá sử dụng ID phản hồi đã lưu, không bật tính năng truy vết và không cần tài nguyên Application Insights. Để bật tính năng này, hãy kết nối Application Insights với dự án, cài đặt trình xuất tùy chọn trong môi trường ảo, rồi bật một lần trong `create_agents`, ngay sau khi khởi tạo `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Dùng tính năng truy vết để điều tra điểm số thấp: chẳng hạn, tác tử nhân viên có gọi tìm kiếm tệp hay không? Không bật ghi lại nội dung nhạy cảm khi xử lý dữ liệu nhân viên thực tế. Việc thu thập và lưu giữ dữ liệu đo từ xa có thể phát sinh chi phí.

---

## Từ “chạy được” đến “tốt”: cách áp dụng trong thực tế

- **Cổng kiểm tra trước khi phát hành.** Chạy đánh giá trên một tập truy vấn đại diện cố định trước khi
  đưa lời nhắc hoặc mô hình mới vào sử dụng. So sánh điểm số với phiên bản trước — xem mức giảm là một
  hồi quy.
- **Tín hiệu chất lượng hằng đêm.** Lên lịch đánh giá để phát hiện sai lệch do dữ liệu hoặc các thay đổi về
  phụ thuộc.
- **Kết hợp với kiểm thử nhanh.** Chạy [kiểm thử nhanh ở Bài học 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  trên endpoint đã triển khai. Dùng đánh giá theo lịch hoặc trước khi phát hành để kiểm tra chất lượng sâu hơn; trong khóa học này, không có kiểm tra trực tiếp nào tự động chạy sau mỗi lần hợp nhất.

---

## Lưu ý về khả năng tương thích SDK

Mẫu sử dụng máy khách OpenAI dành riêng cho dự án và [hợp đồng đánh giá phản hồi đã lưu](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Hãy dùng các phiên bản phụ thuộc được khóa cố định của khóa học khi làm theo hướng dẫn. Nếu một chỉ số dành riêng cho công cụ không có điểm, hãy kiểm tra xem phản hồi đó có thực sự chứa lệnh gọi công cụ hoặc đầu ra của công cụ hay không; phản hồi chỉ chuyển giao không phải là câu trả lời đầy đủ.

Thư viện máy khách OpenAI có thể phát cảnh báo không dùng nữa liên quan đến Evals API của OpenAI. Mẫu này gọi đến **endpoint dự án Foundry của bạn**, chứ `api.openai.com`không phải API đó; hãy dùng hướng dẫn Microsoft Foundry ở trên để biết hợp đồng dịch vụ Azure.

---

## Tiếp theo nên làm gì

Việc đánh giá không dừng lại khi phát hành. [Bài học 12](../lesson-12-production-monitoring/README.md) chấm điểm lưu lượng trực tiếp bằng đánh giá liên tục, [Bài học 9](../lesson-9-agent-optimizer/README.md) dùng tập dữ liệu đánh giá để tự động cải thiện tác tử (bản xem trước), còn [Bài học 13](../lesson-13-agent-cicd/README.md) biến đánh giá và kiểm thử nhanh thành các cổng kiểm tra pull request.

---

## Tài nguyên

- [Đánh giá mô hình và ứng dụng AI tạo sinh (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Các bộ đánh giá tích hợp cho AI tạo sinh](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Khả năng quan sát trong Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Điều phối chuyển giao giữa các tác tử](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Tổng quan về Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Tác tử lời nhắc trong Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Sử dụng Microsoft Copilot harness với tác tử lời nhắc (bản xem trước)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Thông báo về Microsoft Copilot harness và khả năng phục hồi của tác tử được lưu trữ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Các tác tử được hỗ trợ bởi Microsoft Copilot harness trong Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [So sánh tác tử khai báo và tác tử dùng công cụ tùy chỉnh cho Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Tích hợp Microsoft Agent Framework với Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Tổng quan về truy vết tác tử và lưu ý về chi phí](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->