# Bài 12: Theo dõi tác tử trong môi trường production (tracing, KQL, đánh giá liên tục)

> **Trạng thái:** đã kiểm tra ngày 10 tháng 12 năm 2026. Tracing phía máy chủ thường khả dụng; tracing phía máy khách
> tracing, đánh giá liên tục và Cảnh báo đánh giá đang ở trạng thái **(xem trước)**. Các bước đã chạy
> trên một dự án Microsoft Foundry đang hoạt động được liệt kê trong **Nội dung đã xác thực**.

[Bài 3](../lesson-3-agent-evals/README.md) đã hướng dẫn bạn đánh giá tác tử trước khi ra mắt và
giới thiệu khả năng quan sát. Bài học này nói về **sau khi ra mắt**: bạn tìm hiểu những gì người dùng thực tế
trải nghiệm, tốc độ và chi phí ra sao, cũng như chất lượng có suy giảm hay không, mà không cần đọc nhật ký thủ công.

## Bạn sẽ học được gì

- Kết nối một tài nguyên **Application Insights** dựa trên workspace với dự án Foundry để mỗi lần chạy tác tử đều tạo ra các trace.
- Thêm **tracing phía máy khách** (xem trước) để mã của bạn và lần chạy tác tử dùng chung một trace ID.
- Truy vấn dữ liệu telemetry bằng **KQL**: các lần chạy gần đây, phân vị độ trễ, tỷ lệ lỗi, mức sử dụng token và chi phí.
- Gắn một **quy tắc đánh giá liên tục** (xem trước) để tự động chấm điểm một mẫu phản hồi trực tiếp, sau đó đọc điểm số.
- Biết `azd ai agent monitor` có tác dụng gì (chỉ dành cho tác tử được lưu trữ) và cảnh báo được áp dụng ở đâu.

## Điều kiện tiên quyết

- Đã hoàn thành Bài 1–3; có một dự án Microsoft Foundry với một `gpt-5.1` triển khai; `az login` đã hoàn thành.
- Python 3.12+ và `pip install -r requirements.txt` ở thư mục gốc của kho lưu trữ, cùng với
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Quyền tạo tài nguyên Application Insights và workspace Log Analytics, **Log Analytics Reader**
  trên các tài nguyên đó để chạy truy vấn, và **Foundry User** cho danh tính được quản lý của dự án (cần thiết cho các quy tắc đánh giá).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` và điền các giá trị giữ chỗ.

## 1. Kết nối Application Insights với dự án

Tạo workspace Log Analytics và tài nguyên Application Insights dựa trên workspace, sau đó kết nối chúng:
trong cổng thông tin Foundry, chọn **Vận hành > Quản trị** (hoặc **Xây dựng > Tác tử > Trace**) và **Kết nối** một tài nguyên
Application Insights. Sau đó, trace phía máy chủ cho tác tử prompt và tác tử được lưu trữ sẽ tự động chuyển đến đó;
bạn không cần thêm mã.

Cổng thông tin thực hiện việc này chỉ bằng một lần bấm. Để tạo tập lệnh, hãy tạo tài nguyên bằng `az`, sau đó thêm một kết nối dự án
thuộc danh mục `AppInsights` (kết nối là tài nguyên con của dự án trong ARM):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

Đặt chuỗi kết nối vào `.env` với giá trị `APPLICATIONINSIGHTS_CONNECTION_STRING` và ID ARM của thành phần vào
`APPINSIGHTS_RESOURCE_ID`. Khi tạo tài nguyên App Insights, một quy tắc cảnh báo *Phát hiện bất thường về lỗi* thông minh
cũng được tạo trong nhóm tài nguyên của bạn; hãy nhớ xóa quy tắc này trong [Dọn dẹp](#clean-up).

## 2. Tạo tác tử và phát trace

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (tracing phía máy khách, **xem trước**) cấu hình trình xuất Azure Monitor, đặt ba
câu hỏi thông qua điểm cuối Responses của dự án và in ra một **Trace ID**. Các yêu cầu phải đi qua
điểm cuối của dự án có một `agent_reference`, nếu không thì đánh giá liên tục sẽ không thể nhận được chúng.
Prompt và câu trả lời sẽ **không được** ghi lại trừ khi bạn truyền `--record-content`; chỉ sử dụng tùy chọn này trong quá trình phát triển.
`--entra-auth` xuất dữ liệu bằng danh tính Entra của bạn thay vì khóa chuỗi kết nối (chưa được xác minh trực tiếp).

Telemetry cần vài phút để xuất hiện trong Application Insights. Hãy chờ một lần rồi truy vấn. Ngay sau khi bạn
kết nối Application Insights, dịch vụ có thể cần vài phút để bắt đầu định tuyến các span phía máy chủ đến đó:
trong lần kiểm tra trực tiếp, ba lần chạy đầu tiên được gửi ngay sau khi kết nối chỉ tạo ra span phía máy khách, còn
các lần chạy được gửi sau đó tạo ra cả hai loại. Nếu thiếu span phía máy chủ, hãy gửi thêm câu hỏi sau khi chờ một lúc.

## 3. Truy vấn dữ liệu telemetry bằng KQL

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

Giá ở trên chỉ là giá trị giữ chỗ; hãy dùng số liệu hiện tại trên trang giá của Foundry.
Các span của tác tử được ghi vào bảng `dependencies` . Các trường được dùng trong truy vấn, tất cả đều được quan sát trong lần chạy trực tiếp:

| Trường trong `customDimensions` | Ý nghĩa |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Tác tử và phiên bản nào đã tạo ra span |
| `gen_ai.request.model`, `gen_ai.response.model` | Mô hình được yêu cầu và mô hình đã trả lời (phản hồi có hậu tố ngày tháng) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Token cho mỗi lần gọi mô hình, trên các `chat` span |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Liên kết trace với một cuộc hội thoại hoặc phản hồi |

Có hai điều thường khiến mọi người ngạc nhiên:

- **Mỗi lần chạy xuất hiện hai lần.** Dịch vụ phát ra `invoke_agent <name>:<version>` và, khi dùng tracing phía máy khách,
  tiến trình của bạn phát ra `invoke_agent <name>`. Span của dịch vụ có `gen_ai.agent.version`; các truy vấn về số lần chạy, lưu lượng và
  lỗi chỉ giữ lại span đó để mỗi lần chạy chỉ được đếm một lần.
- **Tên mô hình có hậu tố ngày tháng** (ví dụ `gpt-5.1-2025-11-13`), vì vậy hãy nhóm theo mô hình, không phải theo tên triển khai.

Kết quả quan sát được trong lần chạy trực tiếp (3 câu hỏi): `chat` p50 khoảng 1,7 giây, dịch vụ `invoke_agent` p50 khoảng 2,5 giây, và
266 token đầu vào cộng với 505 token đầu ra. Truy vấn lỗi không trả về hàng nào vì không có lỗi. Các truy vấn lỗi khi gọi công cụ
truy vấn lỗi (`execute_tool`) được viết theo cách tương tự nhưng **chưa được xác minh trực tiếp**: tác tử minh họa không có công cụ.

## 4. Chấm điểm lưu lượng trực tiếp bằng đánh giá liên tục (xem trước)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

Quy tắc được kích hoạt trên `responseCompleted`, lấy mẫu một tỷ lệ phần trăm phản hồi (`--sampling-rate`) và giới hạn chi phí bằng
`--max-hourly-runs` (mặc định của dịch vụ là 100 lần chạy mỗi giờ). Mỗi phản hồi được lấy mẫu trở thành một lần chạy đánh giá
được các bộ đánh giá chấm điểm (mặc định: mức độ liên quan, tuân thủ nhiệm vụ, nội dung bạo lực). Hãy dùng tỷ lệ lấy mẫu thấp với
lưu lượng thực tế. Một `scheduled` biến thể (`--interval-hours`, `--max-traces`) chấm điểm các trace gần đây theo lịch; tính năng này đang ở trạng thái
**xem trước** và **chưa được xác minh trực tiếp**.

Kết quả trực tiếp: ba phản hồi tạo ra ba lần chạy đã hoàn tất. Yêu cầu lạc đề mà tác tử đã từ chối chính xác
đạt 1,0 điểm về mức độ liên quan và không đạt ngưỡng đó. Đây là lời nhắc rằng cần xem xét các trường hợp không đạt trước khi
hành động dựa trên chúng: từ chối đôi khi là hành vi đúng.

**Dùng API nào??** Khóa học sử dụng `openai_client.evals.create` cùng với `project_client.evaluation_rules.create_or_update`
vì đó là nội dung được trang Learn về đánh giá liên tục hiện nay hướng dẫn. OpenAI SDK in ra thông báo
`DeprecationWarning` rằng Evals API đã ngừng hoạt động, và Learn không đề cập đến API này. Hãy kiểm tra lại trang
trước khi dựa vào thông tin này để xây dựng giải pháp; bài học này không đoán phương án thay thế.

## 5. Theo dõi nhật ký trực tiếp bằng `azd ai agent monitor`

Đối với một tác tử **được lưu trữ** ở (Bài 4, 5 và 8) bạn có thể truyền trực tiếp nhật ký vùng chứa:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Tính năng này không hoạt động với tác tử prompt trong bài học này. Các cờ lệnh đã được kiểm tra với `azd ai agent monitor
--help` (azd agents 1.3.1) nhưng lệnh này **chưa được xác minh trực tiếp**.

## 6. Cảnh báo và bảng điều khiển (bước tiếp theo)

Chưa được xác minh trực tiếp, ngoại trừ việc tạo Application Insights cũng tạo ra một quy tắc cảnh báo *Phát hiện bất thường về lỗi* .
Thẻ **Xây dựng > Tác tử > Giám sát** trong Foundry hiển thị các đánh giá định kỳ, hoạt động mô phỏng nhóm đỏ theo lịch (xem trước)
và Cảnh báo đánh giá (xem trước). Các quy tắc cảnh báo Azure Monitor dựa trên KQL của riêng bạn (ví dụ: tỷ lệ lỗi vượt quá
một ngưỡng) là bước tiếp theo; hãy tạo chúng từ các truy vấn trong `kql_queries.py`.

## Nội dung đã xác thực

Đã xác thực ngày 10 tháng 12 năm 2026 với azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 và openai 3.63.0, trên một dự án trực tiếp:
tạo tài nguyên, kết nối dự án, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` và `errors` với bộ lọc cuối cùng trên `gen_ai.agent.version`, được kiểm tra
bằng số lượng thô của cả hai loại span; `trace`, `latency` và `tokens` trong một lần chạy trước đó),
`create_evaluation_rule.py` (bộ đánh giá, continuous, list, results, pause, resume, delete) và dọn dẹp.
Truy vấn `errors` không trả về hàng nào vì không có lỗi, do đó nhánh xử lý lỗi chưa được kiểm tra trực tiếp.
**Chưa được xác minh trực tiếp:** quy tắc theo lịch, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
các truy vấn lỗi khi gọi công cụ, quy tắc cảnh báo và các chế độ xem trong cổng thông tin. Các bài kiểm tra ngoại tuyến trong
`tests/test_production_monitoring.py` không cần mạng.

## Dọn dẹp

Xóa theo thứ tự này. Xóa quy tắc theo lịch trước để ngừng tính phí:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## Khắc phục sự cố

| Triệu chứng | Cách khắc phục |
|---|---|
| Truy vấn không trả về hàng nào | Chờ vài phút sau lần chạy; xác nhận khoảng thời gian và `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Máy chậm; đặt `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Các lần chạy đánh giá kết thúc ở trạng thái thất bại | Gọi tác tử thông qua điểm cuối Responses của dự án với một `agent_reference`. |
| Quy tắc đánh giá bị từ chối | Cấp cho danh tính được quản lý của dự án vai trò **Foundry User** trên tài nguyên Foundry. |
| Truy vấn bị cấm | Thêm **Log Analytics Reader** (và Privileged Monitoring Data Reader cho các bảng được bảo vệ). |
| API truy vấn trả về HTTP 429 | Trình trợ giúp sẽ chờ rồi thử lại; hãy giảm khoảng thời gian. |
| Số lượng có vẻ bị nhân đôi | Bạn đang đếm cả span phía máy khách và phía dịch vụ; hãy lọc theo `gen_ai.agent.version`. |

## Nguồn

- [Thiết lập tracing cho tác tử Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Tracing phía máy khách (xem trước)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Đánh giá liên tục và theo lịch (xem trước)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Bảng điều khiển giám sát tác tử](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Các bước tiếp theo

- Dùng các tín hiệu này để cải thiện tác tử trong [Bài 9](../../../lesson-9-agent-optimizer).
- Kiểm soát bản phát hành bằng các bài đánh giá và triển khai an toàn trong [Bài 13](../../../lesson-13-agent-cicd).
- Lên lịch chạy định kỳ hoặc theo sự kiện bằng [Bài 10: quy trình](../lesson-10-routines/README.md) (xem trước).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->