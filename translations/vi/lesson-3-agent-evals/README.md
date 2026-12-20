# Bài học 3: Đánh giá tác tử với Microsoft Foundry

Chào mừng bạn đến với bài học thứ ba của khóa học **"Xây dựng tác tử AI từ con số không đến môi trường sản xuất"** này!

Trong [Bài học 2](../lesson-2-agent-development/README.md) bạn đã xây dựng các tác tử. Trong bài học này, bạn
sẽ tìm hiểu cách trả lời một câu hỏi khó hơn nhiều: **chúng có hoạt động tốt không?** Việc triển khai một tác tử
hoạt động được thì dễ; biết liệu nó có định tuyến chính xác, bám sát dữ liệu và sử dụng
công cụ đúng cách hay không mới là điều phân biệt bản trình diễn với hệ thống sản xuất.

Trong bài học này, chúng ta sẽ tìm hiểu:

- Vì sao việc đánh giá tác tử quan trọng và khác với kiểm thử truyền thống như thế nào
- Sự khác biệt giữa **khả năng quan sát**, **kiểm thử khói**, và **đánh giá**
- Quy trình đa tác tử mà chúng ta sẽ đo lường
- Các bộ đánh giá tích hợp sẵn của **Microsoft Foundry** (mức độ liên quan, tính có căn cứ, độ chính xác khi gọi công cụ, mức độ sử dụng đầu ra của công cụ)
- Hướng dẫn từng bước về quy trình đánh giá trong [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Cách chạy quy trình và đọc kết quả

---

## Vì sao cần đánh giá tác tử?

Một kiểm thử đơn vị truyền thống xác nhận rằng `add(2, 2) == 4`như vậy. Tác tử không hoạt động theo cách đó — cùng một
lời nhắc có thể tạo ra cách diễn đạt khác nhau mỗi lần chạy, công cụ có thể được gọi theo thứ tự khác nhau và
“đúng” thường là vấn đề về mức độ chứ không phải giá trị đúng/sai. Bạn không thể xác nhận bằng cách so khớp chuỗi chính xác.

Thay vào đó, bạn đánh giá tác tử theo các **khía cạnh chất lượng** bằng cách sử dụng các bộ *đánh giá dựa trên mô hình* (còn
được gọi là “LLM làm giám khảo”) cùng với các bước kiểm tra xác định về việc sử dụng công cụ. Nhờ đó, bạn có thể biết những điều như:

- Câu trả lời có thực sự giải đáp câu hỏi không? (**mức độ liên quan**)
- Câu trả lời có được dữ liệu truy xuất hỗ trợ không, hay tác tử đã tạo thông tin ảo? (**tính có căn cứ**)
- Tác tử có gọi đúng công cụ với các đối số chính xác không? (**độ chính xác khi gọi công cụ**)
- Tác tử có thực sự sử dụng kết quả mà công cụ trả về không? (**mức độ sử dụng đầu ra của công cụ**)

### Ba lớp chất lượng bổ trợ lẫn nhau

Đây không phải là những kỹ thuật cạnh tranh nhau — một tác tử trong môi trường sản xuất sử dụng cả ba:

| Lớp | Câu hỏi được trả lời | Chi phí | Thời điểm chạy | Được đề cập trong |
|-------|--------------------|------|--------------|------------|
| **Khả năng quan sát / và truy vết** | *Tác tử đã làm gì, theo từng bước?* | Việc tiếp nhận và lưu giữ dữ liệu đo từ xa có thể phát sinh phí | Liên tục trong môi trường sản xuất, sau khi cấu hình | Bài học này |
| **Kiểm thử khói** | *Tác tử có thể truy cập được và làm theo lời nhắc cơ bản không?* | Một hoặc nhiều lần gọi mô hình trực tiếp | Thực hiện thủ công sau khi triển khai trong khóa học này | [Bài học 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Đánh giá** | *Câu trả lời **tốt** đến mức nào?* | Chậm hơn, tính phí theo mức sử dụng mô hình | Theo yêu cầu / hằng đêm / trước khi phát hành | Bài học này |

Kiểm thử khói trả lời câu hỏi “có bị lỗi không?”; đánh giá trả lời câu hỏi “có hoạt động tốt không?”. Bạn cần cả hai.

---

## Điều kiện tiên quyết

1. Đã hoàn thành [Bài học 2](../lesson-2-agent-development/README.md) (các tác tử + kho vector).
2. Một **dự án Microsoft Foundry** có vai trò **Foundry User** và một bản triển khai trò chuyện cho bộ giám khảo. Xem [các điều kiện tiên quyết để đánh giá trên đám mây](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** đã xác thực: `az login`.
4. **Python 3.12+** và môi trường ảo của Bài học 2 đã được kích hoạt. Từ thư mục gốc của kho lưu trữ:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Tái sử dụng các biến ở thư mục gốc của kho lưu trữ `.env`:

   | Biến | Mục đích |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Điểm cuối dự án Foundry của bạn (`https://<account>.services.ai.azure.com/api/projects/<project>`). Được các tác tử đọc từ `FoundryChatClient` **và** trình trợ giúp đánh giá. |
   | `FOUNDRY_MODEL` | Bản triển khai mô hình mà các **tác tử** sử dụng (ví dụ: `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Bản triển khai dùng cho các yêu cầu lập trình (có giá trị mặc định là `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Kho vector danh bạ nhân viên được tạo trong Bài học 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Bản triển khai mô hình được **các bộ đánh giá sử dụng** (có giá trị mặc định là `FOUNDRY_MODEL`, sau đó `gpt-5.1`) |

> Bản thân các bộ đánh giá cũng được hỗ trợ bởi một mô hình, vì vậy `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> xác định bản triển khai nào thực hiện việc chấm điểm — không nhất thiết phải là cùng mô hình mà
> các tác tử của bạn sử dụng.

---

## Quy trình chúng ta sẽ đánh giá

Để đánh giá một thứ, trước tiên bạn phải chạy nó. Bài học này sử dụng lại **quy trình Hỗ trợ Nhà phát triển**
đa tác tử: một điều phối viên **phân loại** chuyển giao công việc cho ba tác tử chuyên biệt.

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

Quy trình được xây dựng bằng cơ chế điều phối **chuyển giao** của Microsoft Agent Framework. Ý tưởng
then chốt trong việc đánh giá là **mọi lượt của tác tử đều được lưu ở phía máy chủ** và được nhận diện bằng một
`response_id`. Chúng ta sẽ cung cấp các ID đó cho dịch vụ đánh giá.

---

## Quy trình đánh giá từng bước

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) triển khai quy trình sáu bước. Sau đây là chức năng của từng bước
và lý do cần thực hiện.

### Bước 1 — Chạy quy trình và theo dõi ID phản hồi

Mẫu truyền `store=True` vào các tùy chọn mặc định của từng tác tử và chạy `workflow.run(query, stream=True)`. Với mỗi tác tử, mẫu ghi lại từng `AgentResponseUpdate.response_id`riêng biệt. ID phản hồi xác định một phản hồi mô hình đã lưu, chứ không phải toàn bộ cuộc hội thoại. Các phản hồi được lưu là dữ liệu thô
để đánh giá — bạn đang chấm điểm *các phản hồi thực* theo hình thức của môi trường sản xuất, chứ không phải các phản hồi được tạo lại
.

### Bước 2 — Tóm tắt nội dung đã ghi nhận

Bản tóm tắt nhanh cho biết mỗi tác tử đã tạo ra bao nhiêu phản hồi, giúp bạn xác nhận quy trình
đã thực sự chạy các tác tử mà bạn định chấm điểm.

### Bước 3 — Lấy các phản hồi cuối cùng

Phản hồi cuối cùng của mỗi tác tử `response_id` được truy xuất thông qua ứng dụng khách tương thích với OpenAI của dự án
để (`project_client.get_openai_client().responses.retrieve(...)`) bạn có thể xem trước
văn bản sẽ được chấm điểm.

### Bước 4 — Tạo lượt đánh giá

Một lượt đánh giá được tạo với bốn bộ đánh giá **tích hợp sẵn của Foundry**:

| Bộ đánh giá | `evaluator_name` | Chỉ số đo lường |
|-----------|------------------|------------------|
| Mức độ liên quan | `builtin.relevance` | Phản hồi có đáp ứng yêu cầu của người dùng không? |
| Tính có căn cứ | `builtin.groundedness` | Phản hồi có được dữ liệu truy xuất/từ công cụ (hỗ trợ, thay vì bịa đặt không?)? |
| Độ chính xác khi gọi công cụ | `builtin.tool_call_accuracy` | Các công cụ phù hợp có được gọi với đúng đối số không? |
| Mức độ sử dụng đầu ra của công cụ | `builtin.tool_output_utilization` | Tác tử có thực sự dùng kết quả của công cụ trong câu trả lời không? |

Mỗi bộ đánh giá được khởi tạo bằng bản triển khai có tên trong `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Vì sao chọn bốn bộ này?** Mức độ liên quan và tính có căn cứ đo lường *chất lượng câu trả lời*; hai bộ đánh giá công cụ
> đo lường *hành vi của tác tử* — khía cạnh mà các chỉ số NLP truyền thống hoàn toàn bỏ sót. Với hệ thống
> đa tác tử có sử dụng công cụ, các chỉ số công cụ thường là nơi ẩn chứa những suy giảm chất lượng thực sự.

### Bước 5 — Chạy lượt đánh giá

Các phản hồi `response_id`đã ghi nhận được chuyển cho `evals.runs.create(...)` làm nguồn dữ liệu. Dịch vụ
chạy lại từng phản hồi đã lưu qua mọi bộ đánh giá.

### Bước 6 — Theo dõi và đọc kết quả

Khi hoàn tất, mẫu sẽ in số lượng kết quả và một
**`report_url`** — liên kết trực tiếp đến cổng thông tin Foundry, nơi bạn có thể xem điểm số theo từng chỉ số,
số lượt đạt/và không đạt, cũng như từng phản hồi được chấm riêng. Lượt chạy thất bại hoặc bị hủy sẽ phát sinh lỗi. Mẫu ngừng thăm dò sau 15 phút; thao tác này **không** hủy lượt chạy trên đám mây. Dùng ID được in ra để kiểm tra trên cổng thông tin.

---

## Chạy quy trình

```bash
python lesson-3-agent-evals/agent-evals.py
```

Theo mặc định, quy trình đánh giá truy vấn ví dụ đầu tiên
(`"I'm new here! Has anyone worked at Microsoft here?"`). Hai truy vấn ví dụ khác dùng để tìm hiểu và lập trình
được cung cấp trong `run_evaluation_workflow()` — hãy thay đổi biến `query` để thử các tình huống định tuyến
chạy qua nhiều tác tử hơn trong cùng một lượt.

Luồng đầu ra dự kiến trên bảng điều khiển:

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

Đánh giá cho biết *câu trả lời tốt* đến mức nào; **khả năng quan sát** cho bạn biết *điều gì đã xảy ra*
để tạo ra chúng. Tập lệnh đánh giá dùng ID phản hồi đã lưu, không bật tính năng truy vết và không cần tài nguyên Application Insights. Để bật tùy chọn này, hãy kết nối Application Insights với dự án, cài đặt trình xuất tùy chọn trong môi trường ảo và bật một lần trong `create_agents`, ngay sau khi khởi tạo `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Dùng tính năng truy vết để tìm hiểu điểm số thấp: chẳng hạn, tác tử nhân viên có gọi tìm kiếm tệp không? Không bật ghi lại nội dung nhạy cảm khi xử lý dữ liệu nhân viên thực. Việc tiếp nhận và lưu giữ dữ liệu đo từ xa có thể phát sinh phí.

---

## Từ “chạy được” đến “hoạt động tốt”: cách áp dụng trong thực tế

- **Cổng kiểm tra trước khi phát hành.** Chạy đánh giá trên một tập truy vấn tiêu biểu cố định trước khi
  đưa lời nhắc hoặc mô hình mới vào sử dụng. So sánh điểm số với phiên bản trước — xem mức giảm là một
  sự suy giảm chất lượng.
- **Tín hiệu chất lượng hằng đêm.** Lên lịch đánh giá để phát hiện sự sai lệch do dữ liệu hoặc các thay đổi về
  phụ thuộc.
- **Kết hợp với kiểm thử khói.** Chạy bài [kiểm thử khói trong Bài học 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  trên một điểm cuối đã triển khai. Lên lịch đánh giá hoặc chạy trước khi phát hành để kiểm tra chất lượng chuyên sâu hơn; trong khóa học này, không kiểm tra trực tiếp nào tự động chạy sau mỗi lần hợp nhất.

---

## Lưu ý về khả năng tương thích SDK

Mẫu sử dụng ứng dụng khách OpenAI trong phạm vi dự án và [giao ước đánh giá phản hồi đã lưu](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Hãy giữ nguyên các phần phụ thuộc đã ghim phiên bản của khóa học khi làm theo hướng dẫn. Nếu một chỉ số dành riêng cho công cụ không có điểm số, hãy kiểm tra xem phản hồi đó có thực sự chứa lệnh gọi công cụ hoặc đầu ra của công cụ không; phản hồi chỉ chuyển giao công việc chưa phải là câu trả lời hoàn chỉnh.

Thư viện ứng dụng khách OpenAI có thể đưa ra cảnh báo không dùng nữa liên quan đến Evals API của OpenAI. Mẫu này gọi đến **điểm cuối dự án Foundry của bạn**, chứ không phải `api.openai.com`; hãy dùng hướng dẫn Microsoft Foundry ở trên để biết giao ước dịch vụ Azure.

---

## Tiếp theo nên làm gì

Việc đánh giá không dừng lại sau khi ra mắt. [Bài học 12](../lesson-12-production-monitoring/README.md) chấm điểm lưu lượng thực bằng đánh giá liên tục, [Bài học 9](../lesson-9-agent-optimizer/README.md) dùng tập dữ liệu đánh giá để tự động cải thiện tác tử (bản xem trước), còn [Bài học 13](../lesson-13-agent-cicd/README.md) biến đánh giá và kiểm thử khói thành các cổng kiểm tra yêu cầu kéo.

---

## Tài nguyên

- [Đánh giá các mô hình và ứng dụng AI tạo sinh (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Các bộ đánh giá tích hợp sẵn cho AI tạo sinh](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Khả năng quan sát trong Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Cơ chế điều phối chuyển giao giữa các tác tử](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Tổng quan về Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Tác tử lời nhắc trong Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Sử dụng bộ công cụ Microsoft Copilot với tác tử lời nhắc (bản xem trước)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Thông báo về bộ công cụ Microsoft Copilot và khả năng phục hồi của tác tử được lưu trữ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Các tác tử được hỗ trợ bởi bộ công cụ Microsoft Copilot trong Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [So sánh tác tử khai báo và tác tử dùng công cụ tùy chỉnh cho Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Tích hợp Microsoft Agent Framework với Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Tổng quan về truy vết tác tử và các cân nhắc về chi phí](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->