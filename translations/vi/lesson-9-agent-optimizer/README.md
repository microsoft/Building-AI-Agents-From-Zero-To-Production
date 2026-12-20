# Bài học 9: Tối ưu hóa tác tử của bạn bằng Agent Optimizer (bản xem trước)

Trong [Bài học 3](../lesson-3-agent-evals/README.md) bạn đã đo lường một tác tử. Giờ hãy để Microsoft
Foundry **cải thiện tác tử thay bạn**. Bộ **tối ưu hóa tác tử** chạy tác tử của bạn trên một bộ kiểm thử nhỏ,
chấm điểm các câu trả lời, đề xuất cấu hình tốt hơn, chấm điểm cả những cấu hình đó rồi cho bạn biết cấu hình nào chiến thắng.
Bạn xem xét cấu hình chiến thắng, áp dụng cấu hình đó và triển khai lại.

> **Bản xem trước.** Agent optimizer và lệnh `azd ai agent optimize` nằm trong **bản xem trước**
> (Microsoft Learn được kiểm tra ngày 10 tháng 12 năm 2026). Điều đó có nghĩa là: các lệnh, cờ và kết quả có thể
> thay đổi giữa các bản phát hành. Các
> [Điều khoản sử dụng bổ sung dành cho Bản xem trước Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> được áp dụng và có thể cần cho phép đăng ký của bạn sử dụng tính năng này (Learn liệt kê lỗi HTTP 400 khi dùng
> `optimize` với nội dung “đăng ký không có trong danh sách cho phép”). Hãy ghim phiên bản công cụ và đọc lại
> `azd ai agent optimize --help` trước khi dựa vào một cờ. Mỗi lần chạy **gọi các mô hình của bạn và
> tác tử**, nên phát sinh chi phí.

> **Những gì đã được xác thực trong kho lưu trữ này.** Chạy trực tiếp ngày 10 tháng 12 năm 2026 với `azd` 1.40.2 và
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (các cờ trực tiếp, `gpt-5.1` cho cả hai
> mô hình, 2 ứng viên), `status`, `status --candidate`, `list`, `download`, `apply`,
> triển khai lại rồi gọi ứng viên chiến thắng, cùng các lệnh dọn dẹp (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Chưa được xác minh trực tiếp:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, và `cancel` trên một tác vụ đang chạy
> (lệnh cancel trên một tác vụ đã hoàn tất trả về lỗi). Các bài kiểm thử ngoại tuyến kiểm tra lệnh, cờ và tệp mẫu.

## Mục tiêu học tập

Sau khi hoàn thành bài học này, bạn sẽ có thể:

- Giải thích những gì agent optimizer thay đổi (chỉ dẫn, mô tả công cụ, mô hình) và những gì nó
  không bao giờ thay đổi (mã, logic công cụ, kiểu tham số của bạn).
- Khiến một tác tử được lưu trữ **sẵn sàng cho trình tối ưu hóa** bằng `load_config()` và một thư mục `.agent_configs/baseline/` .
- Viết một tập dữ liệu đánh giá nhỏ với tiêu chí ở cấp tác vụ rồi chạy quy trình: đường cơ sở, tập dữ liệu,
  bộ đánh giá, mục tiêu, ứng viên, trạng thái, áp dụng hoặc triển khai, tải xuống, hủy và liệt kê.
- Đọc bảng kết quả và quyết định xem điểm số tăng có thực sự đáng kể hay không.
- Chọn giữa **tối ưu hóa**, **tự chỉnh sửa chỉ dẫn** và **chạy đánh giá trong Bài học 3**.

---

## Điều kiện tiên quyết

1. [Bài học 3](../lesson-3-agent-evals/README.md) (các bài đánh giá) và
   [Bài học 4](../lesson-4-agentdeployment/README.md) (bạn đã triển khai một tác tử được lưu trữ từ mã nguồn).
2. Một dự án Microsoft Foundry ở khu vực có
   [tác tử được lưu trữ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Tối ưu hóa tác tử được lưu trữ khả dụng ở mọi nơi có tác tử được lưu trữ, ngoại trừ Norway East.
3. Vai trò: **Foundry User** trên dự án (để triển khai, gọi và chạy quy trình tối ưu hóa)Việc tạo
   một dự án hoặc triển khai mô hình cần có thêm quyền (Owner, hoặc Contributor cùng với một vai trò gán quyền).
4. Một **`gpt-5.1` triển khai** trong dự án. Bài học này dùng nó cho tác tử, *mô hình đánh giá*
   (chấm điểm câu trả lời) và *mô hình tối ưu hóa* (tạo các ứng viên). Dùng `gpt-5.1` cho cả ba.
   Kiểm tra [lịch ngừng hoạt động của mô hình](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   trước khi lập kế hoạch dựa trên một mô hình.
5. Công cụ: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** và phần mở rộng
   **`azure.ai.agents` 1.3.1** extension (`azd extension install azure.ai.agents`), Python 3.12 trở lên.
6. **Chi phí.** Một lần chạy với 8 tác vụ, 1 bộ đánh giá và 2 ứng viên sẽ đánh giá tác tử trên
   (1 đường cơ sở + 2 ứng viên) x 8 hàng, và bộ chấm điểm sẽ chấm từng câu trả lời. Công thức ước tính của Learn
   nằm trong [Chi phí và mức sử dụng token của Agent optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Cả con số ước tính lẫn số liệu trên cổng thông tin đều không phải giới hạn chi tiêu. Xóa những gì bạn tạo (xem
   [Dọn dẹp](#clean-up)).

> **An toàn là trên hết.** Trong khi chạy, trình tối ưu hóa **thực sự gọi các công cụ của tác tử**, bằng
> quyền của tác tử. Đừng bao giờ tối ưu hóa một tác tử có công cụ ghi, gửi hoặc xóa dữ liệu trong
> hệ thống thực. Các công cụ trong bài học này chỉ đọc dữ liệu giả lập trong bộ nhớ.

---

## 1. Trình tối ưu hóa làm gì (và không làm gì)

Bạn cung cấp cho trình tối ưu hóa một **cấu hình đường cơ sở** (là cấu hình mà tác tử hiện tải), một **tập dữ liệu**
(gồm các tác vụ có bước kiểm tra), **bộ đánh giá** (cách chấm điểm) và một **mục tiêu**. Sau đó, trình tối ưu hóa lặp lại quy trình:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Nó thay đổi | Nó không thay đổi |
| --- | --- |
| **Chỉ dẫn** (`instructions.md`) | Mã Python, framework hoặc bộ điều hợp lưu trữ của bạn |
| **Mô tả công cụ** và mô tả tham số (`tools.json`) | Logic công cụ, kiểu tham số, giá trị mặc định và các trường bắt buộc |
| **Kỹ năng** (một thư mục `skills/` , chỉ dành cho tác tử được lưu trữ; không dùng trong bài học này) | Dữ liệu, nguồn kiến thức hoặc hạ tầng của bạn |
| **Mô hình** (chỉ khi bạn cung cấp các triển khai khác để nó tìm kiếm `--target-model`) | Tập dữ liệu và bộ đánh giá |

Tác tử của bạn gọi `load_config()` khi khởi động. Khi không có lần chạy nào đang hoạt động, nó trả về cấu hình đường cơ sở; trong
một lần chạy, dịch vụ chuyển *cùng một mã* sang ứng viên, vì vậy bạn không bao giờ phải sửa mã để thử ứng viên.

### Loại tác tử nào?

Tổng quan trên Learn cho biết **tác tử prompt** được tối ưu hóa từ cổng thông tin Foundry (qua thẻ **Optimize**
và) còn **tác tử được lưu trữ** được tối ưu hóa bằng Azure Developer CLI. Bài học này dùng CLI, vì vậy mục tiêu là
một tác tử được lưu trữ **nhỏ**. Tác tử prompt không cần thay đổi mã và cổng thông tin hiển thị ước tính chi phí
trước khi bạn gửi yêu cầu; đó là lý do hợp lý để sau này thử dùng cổng thông tin với tác tử prompt
([Hướng dẫn bắt đầu nhanh: Tối ưu hóa tác tử prompt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Tối ưu hóa, tự chỉnh sửa hay đánh giá?

| Tình huống | Hãy dùng |
| --- | --- |
| Bạn chưa biết tác tử hoạt động tốt hay chưa | Một bài [đánh giá trong Bài học 3](../lesson-3-agent-evals/README.md) trước tiên. Tối ưu hóa mà không có đường cơ sở đáng tin cậy là lãng phí tiền. |
| Một lỗi rõ ràng (giọng điệu không phù hợp, thiếu quy tắc) | Tự chỉnh sửa chỉ dẫn. Nhanh hơn và miễn phí. |
| Nhiều điểm yếu nhỏ ở các tác vụ, hoặc bạn muốn thử công bằng nhiều cách viết lại và mô hình | Trình tối ưu hóa: nó kiểm tra mọi ứng viên trên cùng một tập dữ liệu. |
| Điểm yếu nằm trong mã công cụ, dữ liệu hoặc truy xuất | Sửa mã hoặc dữ liệu. Trình tối ưu hóa chỉ thay đổi những gì mô hình đọc. |
| Tác tử đã đạt điểm gần mức tối đa | Không có gì để cải thiện: Learn xem mức tăng dưới 0.03 là “nhiễu”. |

---

## 2. Mẫu: tác tử hướng dẫn nhân viên mới được cố ý thiết kế yếu

`onboarding-agent/` là một tác tử được lưu trữ nhỏ dành cho một công ty hư cấu (Contoso). Tác tử có ba
công cụ chỉ đọc (tìm đồng nghiệp, tìm lộ trình học tập, lấy danh sách kiểm tra). Cấu hình đường cơ sở của nó yếu ở
mục đích để trình tối ưu hóa có thứ cần khắc phục:

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` là toàn bộ phần tích hợp:

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

Vì chỉ dẫn đường cơ sở ghi “không quá mười từ”, tác tử không thể liệt kê danh sách kiểm tra hoặc
trả về mã có thể hoạt động, nên mức độ đầy đủ so với `ground_truth` từng tác vụ thấp. Trình tối ưu hóa sẽ thu hẹp khoảng cách đó.

### Tập dữ liệu

Một tập dữ liệu là **JSONL**: mỗi dòng một tác vụ với một `name`duy nhất, một `query`và có thể có
`criteria` (ở cấp tác vụ, mỗi mục là một `name` cùng với một tiêu chí cụ thể, có thể kiểm thử `instruction`). Các bộ đánh giá bạn chọn sẽ chạy trên mọi
tác vụ; tiêu chí bổ sung các bước kiểm tra riêng cho từng tác vụ.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Khi mới học, hãy giới hạn ở 3 đến 10 tác vụ. Bao gồm cả trường hợp ngoại lệ (một chủ đề không xác định, một yêu cầu
ngoài phạm vi), vì chỉ dẫn yếu thường bộc lộ ở những trường hợp này.

---

## 3. Thực hành

Chạy mọi thứ từ `lesson-9-agent-optimizer`. Dùng một **tên tác tử mới và duy nhất**. Tác tử Foundry
có tên duy nhất trong một dự án, vì vậy dùng lại tên sẽ tạo phiên bản mới của tác tử đó.

### Bước 1. Tạo dự án azd và triển khai cấu hình đường cơ sở

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*Quan sát được: câu trả lời của cấu hình đường cơ sở ngắn gọn, không quá mười từ.*

> Nếu `init` báo rằng bạn chưa đăng nhập hoặc tìm cách sao chép mẫu từ GitHub, hãy chạy lệnh này bên trong
> một kho lưu trữ git (bản sao của khóa học này) rồi thử lại; với `--debug` cách này đã hoạt động với chúng tôi khi
> lệnh thông thường không hoạt động. Đây là sự cố đăng nhập không ổn định trong môi trường của chúng tôi, không phải hành vi được ghi nhận trong tài liệu.

### Bước 2. Chạy trình tối ưu hóa

Cách đơn giản nhất là truyền trực tiếp tập dữ liệu và bộ đánh giá. `builtin.task_adherence` đánh giá
liệu tác tử có thực hiện điều được yêu cầu hay không; `builtin.response_completeness` so sánh từng câu trả lời với
của hàng `ground_truth`, qua đó làm lộ rõ cấu hình đường cơ sở quá ngắn gọn.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Cờ | Ý nghĩa |
| --- | --- |
| `--dataset` | Tệp JSONL cục bộ hoặc tập dữ liệu đã đăng ký dưới dạng `name:version`. |
| `--evaluator` | Bộ đánh giá tích hợp sẵn hoặc tùy chỉnh. Lặp lại cờ này để thêm bộ đánh giá. |
| `--eval-model` | Mô hình dùng để **chấm điểm** các câu trả lời. |
| `--optimize-model` | Mô hình dùng để **tạo** các ứng viên (`gpt-5.1` trong khóa học này). Bắt buộc. |
| `--goal` | `improve_quality` (mặc định) hoặc `reduce_cost`. |
| `--max-candidates` | Số ứng viên cần tạo. Theo Learn: 2 ứng viên mất khoảng 5 đến 10 phút; mặc định là 5. |
| `--target-model` | Các triển khai khác để tìm kiếm dưới dạng mô hình phục vụ. Dùng cùng với `--goal reduce_cost`. Mô hình trùng với mô hình hiện tại của tác tử sẽ bị loại bỏ. |
| `--no-wait` | Gửi yêu cầu và trả về ID thao tác thay vì chờ. |

> `azd` 1.40.2 với `azure.ai.agents` 1.3.1 **từ chối tác tử kiểu cũ `eval.yaml`**. Nếu
> ghi chú cũ của bạn đề cập đến nó, hãy tạo một đánh giá bằng `azd ai eval init` (xem
> [Tạo tập dữ liệu đánh giá và bộ đánh giá](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> rồi truyền `--eval <name>`, hoặc dùng `--config` cùng với tệp yêu cầu tối ưu hóa.

### Bước 3. Theo dõi lần chạy

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Với 2 ứng viên trên 8 tác vụ, một lần chạy mất khoảng 8 đến 16 phút. Trạng thái của ứng viên có thể hiển thị là `-`
nếu quá trình tìm kiếm bị đình trệ trước khi hoàn tất xác thực; lần chạy vẫn thành công.

### Bước 4. Xem xét một ứng viên

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Bước 5. Áp dụng ứng viên chiến thắng, xem xét phần khác biệt rồi triển khai lại

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` ghi ứng viên vào `.agent_configs/<candidate-id>/` và `azd deploy` triển khai ứng viên.
`azd ai agent optimize deploy --candidate <candidate-id>` tạo phiên bản trực tiếp qua
API mà không chỉnh sửa tệp của bạn. Learn khuyến nghị `apply` sau đó `deploy` đối với mọi việc ngoài một lần
thử nghiệm nhanh, vì khi đó thay đổi có thể được xem xét và lưu trong hệ thống kiểm soát phiên bản.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Bước 6. So sánh cấu hình đường cơ sở và cấu hình đã tối ưu hóa

Gọi lại cùng một câu hỏi rồi so sánh với Bước 1.

### Bước 7. Quản lý các lần chạy

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` chỉ hoạt động khi tác vụ đang xếp hàng hoặc đang diễn ra. `download` tải xuống một tệp mà ứng viên
khai báo (ví dụ: báo cáo phân tích dấu vết); lấy đường dẫn từ
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Đọc kết quả

Lần chạy thực tế trong quá trình xác thực (8 tác vụ, 2 bộ đánh giá, `--max-candidates 2`, khoảng 16 phút):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Cách đọc kết quả:

- Điểm số là giá trị tổng hợp từ 0.0 đến 1.0. Learn xem mức tăng dưới 0.03 là nhiễu. Mức tăng này
  (+0.28) khá lớn, nhưng chỉ trên **8 tác vụ**, vì vậy hãy xem đây là tín hiệu, không phải bằng chứng.
- **Chi phí cho mỗi tác vụ** cũng quan trọng. Ứng viên chiến thắng có chi phí cho mỗi tác vụ cao gấp khoảng 2,7 lần mức cơ sở.
- **Xem xét diff trước khi triển khai.** Các chỉ dẫn chiến thắng đã tăng từ một dòng lên khoảng 66 dòng
  và trích dẫn tên cùng câu trả lời lấy từ tập dữ liệu. Đây là **hiện tượng quá khớp với tập kiểm thử**.
  Kiểm thử lại tác tử đã áp dụng trên các tác vụ mà trình tối ưu hóa chưa từng thấy (một tệp giữ lại, hoặc một bài đánh giá Bài 3
  đánh giá) trước khi phát hành.
- Nếu mọi ứng viên đều đạt điểm thấp hơn mức cơ sở, đừng triển khai. Đây là một kết quả hợp lệ.
- Khi mức cơ sở đã đạt điểm 1.0, công việc sẽ dừng sớm ("mọi ứng viên đều đã đạt
  điểm tuyệt đối"). Hai lần chạy xác thực đã cho thấy điều này: mức cơ sở vốn đã đáp ứng yêu cầu của bộ đánh giá
  khiến trình tối ưu hóa không còn gì để cải thiện, vì vậy hãy làm cho tập dữ liệu khó hơn hoặc bỏ qua việc tối ưu hóa.

Các phát hiện thực tế từ quá trình xác thực:

- `builtin.task_adherence` riêng đã chấm mức cơ sở ngắn gọn đạt 1.0, vì tác tử thực sự làm theo chỉ dẫn
  của chính nó. Việc thêm `builtin.response_completeness` cùng với một `ground_truth` cho mỗi hàng mới
  làm lộ ra điểm yếu. Hãy chọn các bộ đánh giá đo lường đúng điều bạn muốn cải thiện.
- Trong kết quả theo từng tác vụ đã tải xuống, phần giải thích của bộ đánh giá không trích dẫn nội dung ở cấp tác vụ
  `criteria`, vì vậy đừng chỉ dựa vào chúng; hãy dùng `ground_truth` và các bộ đánh giá.
- Ứng viên chỉ có công cụ trong một lần chạy đạt điểm thấp hơn mức cơ sở. Các ứng viên có thể kém hơn.
- `apply` ghi `.agent_configs/<candidate>/`, một thư mục sao lưu và đặt `baseline_opt_<job>` trong dịch vụ
  `OPTIMIZATION_CANDIDATE_ID` trong `env` đó, đây là cách `azure.yaml`chọn ứng viên sau
  `load_config()` khi `azd deploy <service-name>`.
- CLI ghi đè `metadata.yaml` bằng khóa `tool_file` (ở dạng số ít).
- `azd ai agent init` đã ghi điểm cuối của dự án vào `azure.yaml`; không đưa tệp đó vào hệ thống quản lý mã nguồn.

---

## Dọn dẹp

Các lần chạy trình tối ưu hóa để lại tài nguyên trong dự án của bạn. Hãy xóa chúng khi hoàn tất:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Chạy lệnh này từ thư mục dự án azd. `<service-name>` là khóa nằm dưới `services:` trong `azure.yaml`,
có thể khác với tên của tác tử đã triển khai `name:`. azd từ chối tên tác tử nếu tên đó không đồng thời là tên dịch vụ. Hãy giữ
sau khi tác tử đã được gọi: nếu thiếu mục này, dịch vụ có thể trả về `--force` HTTP 409 vì các phiên đang chặn thao tác xóa.
The agent is not the only thing created. Each job also registers an

đánh giá **, một**
(`agent_optimization_eval_...`)tập dữ liệu `opt-inline-...` **và một**, tập dữ liệu cho mỗi lần chạy đánh giá. Trong quá trình xác thực của bài học này, ba công việc đã tạo ra 3 đánh giá và `eval-data-<timestamp>`
43 tập dữ liệu
40 lần chạy đánh giá (. Các lệnh đánh giá thuộc về tiện ích mở rộng)và các lệnh về tập dữ liệu thuộc về tiện ích mở rộng riêng `azure.ai.evaluations`
. Cả hai đều đang ở trạng thái `azure.ai.dataset` Beta
**và**, gói không bao gồm cả hai. Hãy cài đặt chúng, rồi xóa các mục `microsoft.foundry` còn sót lại khỏi thư mục dự án azd:
Xóa một đánh giá sẽ xóa các lần chạy của nó nhưng không xóa tập dữ liệu, vì vậy hãy xóa cả hai. Tiền tố

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

cũng được dùng cho các tập dữ liệu do những quy trình `eval-data-`
khác để lại, chẳng hạn trong `azd ai eval` Bài 13
[, vì vậy hãy mở tập dữ liệu và kiểm tra các hàng cùng thời điểm tạo](../lesson-13-agent-cicd/README.md)trước khi xóa theo tiền tố. Không có lệnh
trong phiên bản 1.3.1, vì vậy các công việc vẫn nằm trong `optimize delete` lịch sử.
`optimize list` Khắc phục sự cố

---

## Triệu chứng

| Nguyên nhân có thể | Cách khắc phục | trả về HTTP 400 |
| --- | --- | --- |
| `optimize` Gói đăng ký không được phép dùng bản xem trước | Hãy liên hệ với Microsoft để được cấp quyền truy cập | Learn (Tác tử kiểu cũ). |
| `legacy optimization/eval configuration is not supported` | hoặc tệp `eval.yaml` có khóa cấp cao nhất `--config` key `agent` Dùng các cờ, | hoặc tệp yêu cầu tối ưu hóa hiện hành. `--eval`Thiếu |
| `a dataset is required` / `at least one evaluator is required` | hoặc `--dataset` Truyền cả hai. `--evaluator` | Không có |
| `optimization_model ... required` | Truyền một mô hình `--optimize-model` | đã triển khai. `gpt-5.1` Không tìm thấy cấu hình khi khởi động |
| chưa được triển khai | `.agent_configs/baseline` Giữ thư mục bên cạnh | và không nằm trong `main.py` Công việc bị treo `.agentignore`. |
| Sự cố dịch vụ | rồi thử lại. | `azd ai agent optimize cancel <operation-id>` HTTP 429 |
| Hạn mức dùng chung của mô hình | Chờ rồi thử lại; giảm số hàng và số ứng viên. | Nguồn |

---

## Trình tối ưu hóa tác tử là gì?

- [Chuẩn bị tác tử để sẵn sàng tối ưu hóa](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Tối ưu hóa chỉ dẫn, kỹ năng, công cụ và mô hình của tác tử](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Tạo tập dữ liệu đánh giá và các bộ đánh giá](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Chi phí và mức sử dụng token của trình tối ưu hóa tác tử](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Hướng dẫn nhanh: Tối ưu hóa tác tử được lưu trữ](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Các bước tiếp theo](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Quay lại

- Bài 3: Đánh giá tác tử [để xây dựng các bộ đánh giá tốt hơn.](../lesson-3-agent-evals/README.md) Tiếp tục đến
- Bài 12: Giám sát trong môi trường sản xuất [để theo dõi tác tử đã tối ưu hóa trong môi trường sản xuất.](../lesson-12-production-monitoring/README.md) để theo dõi tác tử đã tối ưu hóa trong môi trường sản xuất.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->