# Bài 10: Chạy agent theo lịch hoặc khi có sự kiện bằng routines (bản xem trước)

> **Bản xem trước.** Routines và tiện ích mở rộng `azd ai routine` đang ở giai đoạn xem trước và có thể thay đổi. Bài học này được đối chiếu với Microsoft Learn và dịch vụ trực tiếp vào ngày 10 tháng 12 năm 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Cho đến nay, bạn tự khởi chạy mọi lần chạy agent. Một **routine** cho Microsoft Foundry biết để gọi agent thay bạn khi một trình kích hoạt được kích hoạt: vào một thời điểm, theo lịch cron hoặc khi có sự kiện. Trong bài học này, bạn tạo một agent "tóm tắt họp đứng" nhỏ, chạy agent bằng routine chạy một lần và routine cron, kiểm tra các lần chạy rồi xóa mọi thứ.

## Nội dung đã được xác thực

| Phần | Trạng thái |
|------|--------|
| Kiểm thử ngoại tuyến (`tests/test_routines.py`): lược đồ YAML, giới hạn tối thiểu của cron, logic trợ giúp, lệnh README, không có mã định danh | Đạt ở máy cục bộ; CI chạy các kiểm thử này trên mọi yêu cầu kéo |
| Tạo agent và routines bằng Python SDK; một routine chạy một lần và một routine `*/5` cron đều được kích hoạt và hoàn tất; `enable`, `disable`, `dispatch`, `list`, `delete` | Chạy trực tiếp vào ngày 10 tháng 12 năm 2026 |
| `azd ai routine create --file`, `show`, `delete` | Chạy trực tiếp. `list` trả về "No routines found" dù routines đang tồn tại; hãy dùng SDK `list` (xem [Khắc phục sự cố](#troubleshooting)) |
| Đọc phản hồi của agent cho một lần chạy routine | **Chưa xác minh.** Bản ghi lần chạy cung cấp một `response_id`, nhưng khi thử nghiệm, việc lấy nội dung đó từ Responses API trả về lỗi 404 |
| Trình kích hoạt sự kiện (`github_issue`, Teams `custom`) | **Chưa chạy.** Chúng cần kết nối GitHub hoặc Teams; nội dung chỉ được mô tả dựa trên Learn |
| `azd ai routine update`, và `create` cùng với `--trigger/--at/--time-zone` cờ | **Chưa chạy trực tiếp** |

## Mục tiêu học tập

- Giải thích routine là gì và không phải là gì.
- Chọn một trình kích hoạt (một lần, định kỳ, sự kiện) và tuân thủ các giới hạn của nó.
- Viết routine dưới dạng tệp YAML hoặc tạo routine từ dòng lệnh hay Python.
- Đọc lịch sử chạy, tạm dừng routine và **xóa routine** để routine ngừng tiêu tốn token.

## Điều kiện tiên quyết

- Bài 1-2 (agent dựa trên lời nhắc) và, đối với trường hợp được lưu trữ, [Bài 4](../lesson-4-agentdeployment/README.md) và [Bài 5](../lesson-5-hosted-agents-production/README.md).
- Một dự án Microsoft Foundry có `gpt-5.1` một bản triển khai trong [khu vực được hỗ trợ](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (không bao gồm UK West, Switzerland West, Japan West, UAE North hoặc Norway East).
- Vai trò **Foundry User** trở lên (hoặc cao hơn) trên dự án.
- Python 3.12 trở lên, Azure CLI (`az login`) và Azure Developer CLI (`azd`) có tiện ích mở rộng routines: `azd ext install azure.ai.routines`.

> **Chi phí.** Routine tiếp tục được kích hoạt và mỗi lần kích hoạt đều chạy mô hình cho đến khi bạn xóa routine. Hãy xóa mọi routine bạn tạo. Phần [Dọn dẹp](#clean-up) nên được nghĩ đến ngay từ đầu, chứ không phải cuối cùng.

## 1. Routine là gì

Routine là một quy tắc được lưu trữ: **một trình kích hoạt** cộng với **một hành động**. Khi trình kích hoạt được kích hoạt, Foundry gọi agent của bạn bằng dữ liệu đầu vào mà bạn đã lưu. Routine không phải là:

| Đây không phải là | Lý do |
|-----------|-----|
| một lệnh gọi [A2A](../lesson-7-multi-agent-a2a/README.md) A2A | là một agent gọi agent khác trong khi bạn chờ. Routine không có bên gọi: nền tảng sẽ đóng vai bên gọi vào thời điểm sau đó. |
| Tác vụ CI hoặc cron trên máy của bạn | Nó chạy trong Foundry, với danh tính của agent, ngay cả khi máy tính xách tay của bạn đang tắt. |
| Vòng lặp riêng của agent được lưu trữ | Agent được lưu trữ chạy mã của bạn khi được gọi. Routine quyết định *khi nào* gọi agent đó. Công cụ nhắc việc chỉ dành cho agent được lưu trữ cho phép agent tự lên lịch thay thế. |

### Trình kích hoạt

| Trình kích hoạt `type` | Thời điểm kích hoạt | Giới hạn |
|----------------|-------|--------|
| `schedule` | Theo biểu thức cron gồm 5 trường | Ít nhất 5 phút giữa các lần chạy (dịch vụ từ chối `*/2 * * * *`); `time_zone` bắt buộc (Tên IANA hoặc Windows) |
| `timer` | Một lần, vào thời điểm ISO 8601 có độ lệch UTC | Chỉ chạy một lần; không lặp lại |
| `github_issue` | Khi một sự cố được mở hoặc đóng | Cần kết nối GitHub, chủ sở hữu, kho lưu trữ và `issue_event` |
| `custom` (Teams) | Khi có tin nhắn mới trong kênh | Cần kết nối Teams và thông tin chi tiết về kênh |

### Hành động, dữ liệu đầu vào và danh tính

- Hành động là `invoke_agent_responses_api` (giao thức Responses) hoặc `invoke_agent_invocations_api`. Đặt tên đích bằng chính xác một trong các trường `agent_name` hoặc `agent_endpoint_id`. Agent dựa trên lời nhắc và agent được lưu trữ đều hoạt động; agent quy trình thì không.
- `input` là dữ liệu agent nhận được. Với trình kích hoạt sự kiện, tải trọng sự kiện sẽ thay thế dữ liệu này.
- Theo mặc định, routine chạy bằng **danh tính của agent**. `authorization.identity: creator` chạy bằng danh tính của bạn, nhưng bạn chỉ có thể đặt tùy chọn này khi tạo routine.
- Các lần gửi không thành công sẽ được thử lại (tối đa 5 lần). Một lần chạy được đánh dấu là hoàn tất khi điểm cuối của agent chấp nhận lệnh gọi với trạng thái 2xx, chứ không phải khi agent hoàn thành công việc.

### Tệp YAML hay dòng lệnh?

| Sử dụng | Khi nào dùng |
|-----|------|
| Tệp YAML (`--file`, hoặc `manage_routines.py create FILE`) | Dễ xem xét, có thể lặp lại, lưu được trong hệ thống quản lý mã nguồn |
| Cờ (`azd ai routine create --trigger ...`) | Thử nghiệm nhanh |

**Tên trường khác nhau tùy công cụ.** Các tệp trong [`routines/`](../../../lesson-10-routines/routines) dùng tên camelCase `azd` yêu cầu (`cronExpression`, `timeZone`, `agentName`). `azd` bị từ chối snake_case trong `--file` trong thử nghiệm của chúng tôi. REST API và Python SDK sử dụng snake_case (`cron_expression`), vì vậy `manage_routines.py` sẽ chuyển đổi giúp bạn.

## 2. Tạo agent đích

Agent mẫu chỉ gồm hướng dẫn: agent biến một vài ghi chú thành bản tóm tắt họp đứng gồm ba gạch đầu dòng. Đặt điểm cuối rồi tạo agent.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Xem trước routine mà không gửi đi

`--dry-run` xác thực tệp (giới hạn tối thiểu của cron, múi giờ, một trình kích hoạt, một trường agent) và in phần nội dung SDK. Không có gì được tạo.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Chạy một lần sau năm phút

`--run-in-minutes` thay ngày giữ chỗ trong tệp bằng thời điểm "bây giờ cộng N phút" theo UTC.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Ngay sau khi tạo, `runs` đã hiển thị một lần chạy, `Running` ở giai đoạn `queued`. Chạy lại sau khi thời gian đã qua: trạng thái chuyển thành `Finished` / `completed`, với `attempt_source` `timer_delivery`, một `response_id` và một `task_id`. Trong thử nghiệm của chúng tôi, lần chạy kết thúc khoảng một giây sau thời điểm kích hoạt.

Kích hoạt routine theo yêu cầu bằng `dispatch`; dữ liệu đầu vào chỉ áp dụng cho lần chạy này:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Chạy theo lịch, sau đó tạm dừng

Tạo routine chạy vào các ngày trong tuần, liệt kê routine, rồi tắt và bật lại. Routine bị tắt sẽ không bao giờ được kích hoạt.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

Hai `*.disabled.yaml` tệp cho thấy các routine được tạo bằng `enabled: false`: một bản tổng kết thứ Sáu và một bản sử dụng `authorization.identity: creator`. Tạo chúng ở trạng thái tắt, đọc bằng `show`, và chỉ bật khi bạn thực sự muốn.

## 6. Thực hiện tương tự bằng `azd`

`azd` đọc cùng các tệp đó. Các lệnh cần điểm cuối dự án (`-p`, hoặc `azd ai project set`) và một phiên `az` đã đăng nhập. Trên máy chậm, lệnh gọi đầu tiên có thể thất bại với lỗi đăng nhập cho đến khi token Azure CLI được lưu vào bộ nhớ đệm; hãy chạy `az account get-access-token` một lần rồi thử lại.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Cờ dùng cho các thử nghiệm nhanh, chẳng hạn `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Chỉ có thể đặt loại trình kích hoạt, loại hành động và danh tính gửi đi khi tạo; `update` thay đổi các mục còn lại. Chạy `azd ai routine create --help` để xem danh sách đầy đủ.

## Dọn dẹp

Xóa **các routines trước, rồi đến agent**. Routine còn sót lại sẽ tiếp tục kích hoạt một agent không còn tồn tại, hoặc vẫn tiêu tốn token nếu agent còn tồn tại. Những tên chưa từng được tạo sẽ chỉ báo "not found".

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` trước khi bạn xóa agent, kết quả cần cho thấy không có mục nào của bạn.

## Kiểm thử các phần ngoại tuyến

Từ thư mục gốc của kho lưu trữ: `python -m unittest discover -v -s tests -p test_routines.py`. Không cần quyền truy cập Azure.

## Khắc phục sự cố

| Triệu chứng | Nguyên nhân và cách khắc phục |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Khoảng thời gian cron dưới 5 phút. Hãy dùng `*/5` hoặc lâu hơn. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Bạn đã đưa `azd` cho lệnh tạo một snake_case tệp. Hãy dùng camelCase hoặc tạo bằng `manage_routines.py`. |
| `azd` không thành công với `AzureDeveloperCLICredential: exit status 1` | Việc lấy token `az` chậm. Chạy `az account get-access-token` một lần rồi thử lại. |
| `azd ai routine list` hiển thị "No routines found" | Đã gặp trong phiên bản 1.0.0 khi dịch vụ vẫn có routines. Hãy dùng `python manage_routines.py list`. |
| Routine chạy một lần không bao giờ được kích hoạt | `at` đã ở quá khứ, không có độ lệch UTC hoặc routine đang bị tắt. |
| Lỗi 404 khi lấy `response_id` | đã gặp trong thử nghiệm của chúng tôi; thay vào đó, hãy đọc bản ghi lần chạy từ `runs` . |
| Lỗi quyền | Bạn cần vai trò Foundry User trở lên trên dự án. |

## Các bước tiếp theo

- Theo dõi các lần chạy routine, chi phí và lỗi trong [Bài 12: Giám sát môi trường sản xuất](../lesson-12-production-monitoring/README.md).
- So sánh với các lệnh gọi giữa các agent trong [Bài 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Nguồn

- [Chạy agent bằng routines (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Công cụ nhắc việc cho agent được lưu trữ (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->