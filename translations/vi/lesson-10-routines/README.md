# Bài học 10: Chạy agent theo lịch hoặc sự kiện bằng routines (bản xem trước)

> **Bản xem trước.** Routines và tiện ích mở rộng `azd ai routine` đang ở giai đoạn xem trước và có thể thay đổi. Bài học này đã được đối chiếu với Microsoft Learn và dịch vụ đang hoạt động vào ngày 10 tháng 12 năm 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Cho đến nay, bạn tự khởi chạy mọi lần chạy agent. Một **routine** yêu cầu Microsoft Foundry gọi agent thay bạn khi một trình kích hoạt được kích hoạt: vào một thời điểm, theo lịch cron hoặc khi có sự kiện. Trong bài học này, bạn sẽ tạo một agent nhỏ để tổng hợp nội dung họp đứng, chạy agent bằng routine một lần và routine cron, kiểm tra các lần chạy rồi xóa mọi thứ.

## Nội dung đã xác minh

| Phần | Trạng thái |
|------|--------|
| Kiểm thử ngoại tuyến (`tests/test_routines.py`): lược đồ YAML, giới hạn tối thiểu của cron, logic trợ giúp, lệnh trong README, không có định danh | Đạt ở máy cục bộ; CI chạy kiểm thử mỗi khi có pull request |
| Tạo agent và routines bằng Python SDK; routine một lần và `*/5` routine cron đều được kích hoạt và hoàn tất; `enable`, `disable`, `dispatch`, `list`, `delete` | Chạy trực tiếp ngày 10 tháng 12 năm 2026 |
| `azd ai routine create --file`, `show`, `delete` | Chạy trực tiếp. `list` trả về "No routines found" dù routines vẫn tồn tại; hãy dùng SDK `list` (xem [Khắc phục sự cố](#troubleshooting)) |
| Đọc phản hồi của agent cho một lần chạy routine | **Chưa xác minh.** Bản ghi lần chạy cung cấp `response_id`, nhưng trong thử nghiệm của chúng tôi, việc truy xuất bản ghi từ Responses API trả về lỗi 404 |
| Trình kích hoạt sự kiện (`github_issue`, Teams `custom`) | **Chưa chạy.** Chúng cần kết nối GitHub hoặc Teams; phần mô tả chỉ dựa trên Learn |
| `azd ai routine update`, và `create` cùng `--trigger/--at/--time-zone` các cờ | **Chưa chạy trực tiếp** |

## Mục tiêu học tập

- Giải thích routine là gì và không phải là gì.
- Chọn trình kích hoạt (một lần, định kỳ, sự kiện) và tuân thủ các giới hạn của nó.
- Viết routine thành tệp YAML hoặc tạo routine từ dòng lệnh hay Python.
- Đọc lịch sử chạy, tạm dừng routine và **xóa routine** để ngừng tiêu tốn token.

## Điều kiện tiên quyết

- Bài học 1-2 (agent dùng prompt) và, đối với trường hợp được lưu trữ, [Bài học 4](../lesson-4-agentdeployment/README.md) và [Bài học 5](../lesson-5-hosted-agents-production/README.md).
- Một dự án Microsoft Foundry có `gpt-5.1` triển khai trong một [khu vực được hỗ trợ](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (không phải UK West, Switzerland West, Japan West, UAE North hoặc Norway East).
- Vai trò **Foundry User** trên dự án (trở lên) .
- Python 3.12+, Azure CLI (`az login`) và Azure Developer CLI (`azd`) có tiện ích mở rộng routines: `azd ext install azure.ai.routines`.

> **Chi phí.** Routine tiếp tục được kích hoạt và mỗi lần kích hoạt đều chạy mô hình cho đến khi bạn xóa routine. Hãy xóa mọi routine bạn tạo. Phần [Dọn dẹp](#clean-up) nên được nghĩ đến trước, không phải sau cùng.

## 1. Routine là gì

Routine là một quy tắc được lưu trữ: **một trình kích hoạt** cộng với **một hành động**. Khi trình kích hoạt được kích hoạt, Foundry gọi agent của bạn bằng dữ liệu đầu vào đã lưu. Routine không phải là:

| Không phải là | Vì sao |
|-----------|-----|
| Một [A2A](../lesson-7-multi-agent-a2a/README.md) lời gọi | A2A là một agent gọi agent khác trong khi bạn chờ. Routine không có bên gọi: nền tảng sẽ là bên gọi vào thời điểm sau đó. |
| Một công việc CI hoặc cron trên máy của bạn | Routine chạy trong Foundry, với danh tính của agent, ngay cả khi máy tính xách tay của bạn đã tắt. |
| Vòng lặp riêng của agent được lưu trữ | Agent được lưu trữ chạy mã của bạn khi được gọi. Routine quyết định *khi nào* sẽ gọi agent đó. Công cụ nhắc nhở chỉ dành cho agent được lưu trữ cho phép agent tự lên lịch thay thế. |

### Trình kích hoạt

| Trình kích hoạt `type` | Thời điểm kích hoạt | Giới hạn |
|----------------|-------|--------|
| `schedule` | Theo biểu thức cron gồm 5 trường | Khoảng cách giữa các lần chạy tối thiểu là 5 phút (dịch vụ sẽ từ chối `*/2 * * * *`); `time_zone` bắt buộc (tên IANA hoặc Windows) |
| `timer` | Một lần, vào thời điểm ISO 8601 có độ lệch UTC | Chỉ chạy một lần; không lặp lại |
| `github_issue` | Khi một sự cố được mở hoặc đóng | Cần kết nối GitHub, chủ sở hữu, kho lưu trữ và `issue_event` |
| `custom` (Teams) | Khi có tin nhắn mới trong kênh | Cần kết nối Teams và thông tin chi tiết về kênh |

### Hành động, dữ liệu đầu vào và danh tính

- Hành động là `invoke_agent_responses_api` (giao thức Responses) hoặc `invoke_agent_invocations_api`. Chỉ định mục tiêu bằng chính xác một trong các giá trị `agent_name` hoặc `agent_endpoint_id`. Agent dùng prompt và agent được lưu trữ đều hoạt động; agent quy trình công việc thì không.
- `input` là nội dung agent nhận được. Với trình kích hoạt sự kiện, tải trọng sự kiện sẽ thay thế nội dung đó.
- Theo mặc định, routine chạy dưới **danh tính của agent**. `authorization.identity: creator` sẽ chạy dưới danh tính của bạn, nhưng bạn chỉ có thể đặt tùy chọn này khi tạo routine.
- Các lần gửi thất bại sẽ được thử lại (tối đa 5 lần). Một lần chạy được đánh dấu hoàn tất khi điểm cuối của agent chấp nhận lời gọi với trạng thái 2xx, chứ không phải khi agent hoàn thành công việc.

### Tệp YAML hay dòng lệnh?

| Sử dụng | Khi nào dùng |
|-----|------|
| Tệp YAML (`--file`hoặc `manage_routines.py create FILE`) | Có thể xem xét, lặp lại và đưa vào hệ thống quản lý mã nguồn |
| Cờ (`azd ai routine create --trigger ...`) | Một thử nghiệm nhanh |

**Tên trường khác nhau tùy công cụ.** Các tệp trong [`routines/`](../../../lesson-10-routines/routines) dùng tên camelCase `azd` yêu cầu (`cronExpression`, `timeZone`, `agentName`). `azd` bị từ chối snake_case trong `--file` trong thử nghiệm của chúng tôi. REST API và Python SDK dùng snake_case (`cron_expression`), vì vậy `manage_routines.py` chuyển đổi giúp bạn.

## 2. Tạo agent mục tiêu

Agent mẫu chỉ gồm hướng dẫn: agent chuyển một vài ghi chú thành bản tổng hợp họp đứng gồm ba gạch đầu dòng. Đặt điểm cuối rồi tạo agent.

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

## 3. Xem trước một routine mà không gửi

`--dry-run` xác thực tệp (giới hạn tối thiểu của cron, múi giờ, một trình kích hoạt, một trường agent) và in phần thân SDK. Không có gì được tạo.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Chạy một lần sau năm phút

`--run-in-minutes` thay ngày giữ chỗ trong tệp bằng thời điểm "hiện tại cộng N phút" theo UTC.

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

Ngay sau khi tạo, `runs` đã hiển thị một lần chạy, `Running` ở trạng thái `queued`. Chạy lại sau khi thời điểm đã qua: trạng thái chuyển thành `Finished` / `completed`, với `attempt_source` `timer_delivery`, một `response_id` và một `task_id`. Trong thử nghiệm của chúng tôi, lần chạy kết thúc khoảng một giây sau thời điểm kích hoạt.

Kích hoạt routine theo yêu cầu bằng `dispatch`; dữ liệu đầu vào chỉ áp dụng cho lần chạy này:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Chạy theo lịch rồi tạm dừng

Tạo routine chạy vào các ngày trong tuần, liệt kê routine, sau đó vô hiệu hóa rồi bật lại. Routine đã bị vô hiệu hóa sẽ không bao giờ được kích hoạt.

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

Hai `*.disabled.yaml` tệp thể hiện các routine được tạo bằng `enabled: false`: một routine tổng kết vào thứ Sáu và một routine dùng `authorization.identity: creator`. Tạo chúng ở trạng thái vô hiệu hóa, đọc chúng bằng `show`, và chỉ bật khi bạn thực sự muốn.

## 6. Thực hiện tương tự bằng `azd`

`azd` đọc các tệp giống nhau. Các lệnh cần một điểm cuối dự án (`-p`, hoặc `azd ai project set`) và một phiên đã đăng nhập `az` . Trên máy chậm, lần gọi đầu tiên có thể thất bại với lỗi đăng nhập cho đến khi token Azure CLI được lưu vào bộ nhớ đệm; hãy chạy `az account get-access-token` một lần rồi thử lại.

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

Cờ dùng cho các thử nghiệm nhanh, chẳng hạn như `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Chỉ có thể đặt loại trình kích hoạt, loại hành động và danh tính gửi khi tạo; `update` thay đổi các mục còn lại. Chạy `azd ai routine create --help` để xem danh sách đầy đủ.

## Dọn dẹp

Xóa **routines trước, rồi đến agent**. Routine còn sót lại sẽ tiếp tục kích hoạt một agent không còn tồn tại, hoặc tiếp tục tiêu tốn token nếu agent vẫn tồn tại. Những tên chưa được tạo sẽ chỉ báo "not found".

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

`list` sẽ không còn hiển thị nội dung nào của bạn trước khi bạn xóa agent.

## Kiểm thử các phần ngoại tuyến

Từ thư mục gốc của kho lưu trữ: `python -m unittest discover -v -s tests -p test_routines.py`. Không cần quyền truy cập Azure.

## Khắc phục sự cố

| Triệu chứng | Nguyên nhân và cách khắc phục |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Khoảng thời gian cron dưới 5 phút. Hãy dùng `*/5` hoặc lâu hơn. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Bạn đã cung cấp cho lệnh `azd` create một tệp snake_case . Dùng camelCase hoặc tạo bằng `manage_routines.py`. |
| `azd` thất bại với `AzureDeveloperCLICredential: exit status 1` | Lấy token `az` chậm. Chạy `az account get-access-token` một lần rồi thử lại. |
| `azd ai routine list` hiển thị "No routines found" | Đã gặp ở phiên bản 1.0.0 khi dịch vụ có routines. Hãy dùng `python manage_routines.py list`. |
| Routine một lần không bao giờ được kích hoạt | `at` nằm trong quá khứ, không có độ lệch UTC hoặc routine đang bị vô hiệu hóa. |
| Lỗi 404 khi truy xuất `response_id` | của một lần chạy `runs` Đã gặp trong thử nghiệm của chúng tôi; hãy đọc bản ghi lần chạy từ |
| Lỗi quyền | Bạn cần vai trò Foundry User trở lên trên dự án. |

## Các bước tiếp theo

- Theo dõi các lần chạy routine, chi phí và lỗi trong [Bài học 12: giám sát môi trường production](../lesson-12-production-monitoring/README.md).
- So sánh với các lời gọi giữa agent trong [Bài học 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Nguồn

- [Chạy agent bằng routines (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Công cụ nhắc nhở cho agent được lưu trữ (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->