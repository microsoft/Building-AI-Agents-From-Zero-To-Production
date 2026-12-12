# Bài học 9: Tối ưu hóa tác tử của bạn bằng Agent Optimizer (bản xem trước)

Trong [Bài học 3](../lesson-3-agent-evals/README.md) bạn đã đo lường một tác tử. Giờ hãy để Microsoft
Foundry **cải thiện nó cho bạn**. Bộ **tối ưu hóa tác tử** chạy tác tử của bạn trên một bộ kiểm thử nhỏ,
chấm điểm các câu trả lời, đề xuất cấu hình tốt hơn, chấm điểm cả những cấu hình đó và cho bạn biết cấu hình nào thắng.
Bạn xem xét phương án thắng, áp dụng và triển khai lại.

> **Bản xem trước.** Agent Optimizer và lệnh `azd ai agent optimize` đang ở **bản xem trước**
> (Microsoft Learn được kiểm tra ngày 10 tháng 12 năm 2026). Với bạn, điều đó có nghĩa là: lệnh, cờ và đầu ra có thể
> thay đổi giữa các bản phát hành;
> [Điều khoản sử dụng bổ sung cho Bản xem trước Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> được áp dụng, và có thể cần cho phép đăng ký của bạn sử dụng tính năng này (Learn liệt kê lỗi HTTP 400 cho
> `optimize` với thông báo "đăng ký không nằm trong danh sách cho phép"). Cố định phiên bản công cụ và đọc lại
> `azd ai agent optimize --help` trước khi dựa vào một cờ. Mỗi lần chạy **gọi các mô hình của bạn và
> tác tử của bạn**, nên sẽ phát sinh phí.

> **Những gì đã được kiểm chứng trong kho lưu trữ này.** Chạy thực tế ngày 10 tháng 12 năm 2026 với `azd` 1.40.2 và
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (các cờ trực tiếp, `gpt-5.1` cho cả hai
> mô hình, 2 ứng viên), `status`, `status --candidate`, `list`, `download`, `apply`, một lần
> triển khai lại, sau đó gọi ứng viên thắng cuộc, cùng các lệnh dọn dẹp (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Chưa được xác minh khi chạy thực tế:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, và `cancel` trên một tác vụ đang chạy
> (hủy một tác vụ đã hoàn tất sẽ trả về lỗi). Các bài kiểm thử ngoại tuyến kiểm tra lệnh, cờ và tệp mẫu.

## Mục tiêu học tập

Sau khi hoàn thành bài học này, bạn sẽ có thể:

- Giải thích Agent Optimizer thay đổi những gì (chỉ thị, mô tả công cụ, mô hình) và những gì nó
  không bao giờ thay đổi (mã của bạn, logic công cụ, kiểu tham số).
- Chuẩn bị một tác tử được lưu trữ để **sẵn sàng cho optimizer** bằng cách dùng `load_config()` và một thư mục `.agent_configs/baseline/` .
- Viết một tập dữ liệu đánh giá nhỏ với tiêu chí ở cấp tác vụ và chạy quy trình: đường cơ sở, tập dữ liệu,
  bộ đánh giá, mục tiêu, ứng viên, trạng thái, áp dụng hoặc triển khai, tải xuống, hủy và liệt kê.
- Đọc bảng kết quả và quyết định liệu điểm số tăng có thực sự đáng kể hay không.
- Chọn giữa việc **tối ưu hóa**, **tự chỉnh sửa chỉ thị** và **chạy một lượt đánh giá theo Bài học 3**.

---

## Điều kiện tiên quyết

1. [Bài học 3](../lesson-3-agent-evals/README.md) (các lượt đánh giá) và
   [Bài học 4](../lesson-4-agentdeployment/README.md) (bạn đã triển khai một tác tử được lưu trữ từ mã nguồn).
2. Một dự án Microsoft Foundry ở khu vực có
   [tác tử được lưu trữ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Tính năng tối ưu hóa tác tử được lưu trữ khả dụng ở mọi nơi có tác tử được lưu trữ, ngoại trừ Norway East.
3. Vai trò: **Foundry User** trên dự án (để triển khai, gọi và chạy tối ưu hóa). Việc tạo một
   dự án hoặc một triển khai mô hình cần nhiều quyền hơn (Owner, hoặc Contributor kèm một vai trò gán vai trò).
4. Một **`gpt-5.1` triển khai** trong dự án. Bài học này dùng nó cho tác tử, *mô hình đánh giá*
   (chấm điểm các câu trả lời) và *mô hình tối ưu hóa* (tạo các ứng viên). Dùng `gpt-5.1` cho cả ba.
   Kiểm tra [lịch ngừng hỗ trợ mô hình](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   trước khi lập kế hoạch dựa trên một mô hình.
5. Công cụ: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** và phần mở rộng
   **`azure.ai.agents` 1.3.1** extension (`azd extension install azure.ai.agents`), Python 3.12 trở lên.
6. **Chi phí.** Một lần chạy với 8 tác vụ, 1 bộ đánh giá và 2 ứng viên sẽ đánh giá tác tử trên
   (1 đường cơ sở + 2 ứng viên) x 8 hàng, và bộ chấm điểm sẽ chấm từng câu trả lời. Công thức ước tính của Learn
   nằm trong [Chi phí và mức sử dụng token của Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Cả ước tính lẫn con số trong cổng thông tin đều không phải giới hạn chi tiêu. Xóa những gì bạn tạo (xem
   [Dọn dẹp](#clean-up)).

> **An toàn là trên hết.** Trong khi chạy, optimizer **thực sự gọi các công cụ của tác tử**, bằng
> quyền của tác tử. Không bao giờ tối ưu hóa tác tử có công cụ ghi, gửi hoặc xóa dữ liệu trong một
> hệ thống thực. Các công cụ trong bài học này chỉ đọc dữ liệu giả lập trong bộ nhớ.

---

## 1. Optimizer làm gì (và không làm gì)

Bạn cung cấp cho optimizer một **cấu hình cơ sở** (cấu hình mà tác tử hiện tải), một **tập dữ liệu**
(gồm các tác vụ có bước kiểm tra), **bộ đánh giá** (cách chấm điểm) và một **mục tiêu**. Sau đó, nó lặp qua các bước:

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
| **Chỉ thị** (`instructions.md`) | Mã Python, framework hoặc bộ điều hợp lưu trữ của bạn |
| **Mô tả công cụ** và mô tả tham số (`tools.json`) | Logic công cụ, kiểu tham số, giá trị mặc định và các trường bắt buộc |
| **Kỹ năng** (một `skills/` thư mục; chỉ dành cho tác tử được lưu trữ, không dùng trong bài học này) | Dữ liệu, nguồn kiến thức hoặc hạ tầng của bạn |
| **Mô hình** (chỉ khi bạn cung cấp các triển khai khác để tìm kiếm `--target-model`) | Tập dữ liệu và bộ đánh giá |

Tác tử của bạn gọi `load_config()` khi khởi động. Khi không có lượt chạy nào hoạt động, nó trả về cấu hình cơ sở; trong lúc
chạy, dịch vụ trỏ *cùng một mã* đến một ứng viên, vì vậy bạn không bao giờ phải sửa mã để thử ứng viên đó.

### Loại tác tử nào?

Tổng quan trên Learn cho biết **tác tử prompt** được tối ưu hóa từ cổng thông tin Foundry (thông qua thẻ **Optimize**
tab) còn **tác tử được lưu trữ** được tối ưu hóa bằng Azure Developer CLI. Bài học này dùng CLI, vì vậy mục tiêu là
một tác tử được lưu trữ **nhỏ**. Tác tử prompt không cần thay đổi mã và cổng thông tin hiển thị ước tính chi phí
trước khi bạn gửi, đây là lý do hợp lý để sau này thử dùng cổng thông tin với tác tử prompt
([Hướng dẫn bắt đầu nhanh: Tối ưu hóa tác tử prompt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Tối ưu hóa, tự chỉnh sửa hay đánh giá?

| Tình huống | Nên dùng |
| --- | --- |
| Bạn chưa biết tác tử đã hoạt động tốt hay chưa | Trước tiên, hãy chạy một lượt [Bài học 3](../lesson-3-agent-evals/README.md) đánh giá. Tối ưu hóa khi chưa có đường cơ sở đáng tin cậy sẽ gây lãng phí tiền. |
| Một lỗi rõ ràng (giọng điệu sai, thiếu một quy tắc) | Tự chỉnh sửa chỉ thị. Cách này nhanh hơn và miễn phí. |
| Nhiều điểm yếu nhỏ ở các tác vụ khác nhau, hoặc bạn muốn thử công bằng một số cách viết lại và mô hình | Optimizer: nó kiểm thử mọi ứng viên trên cùng một tập dữ liệu. |
| Điểm yếu nằm trong mã công cụ, dữ liệu hoặc truy xuất | Sửa mã hoặc dữ liệu. Optimizer chỉ thay đổi nội dung mô hình đọc. |
| Tác tử đã đạt điểm gần mức tối đa | Không có gì để cải thiện: Learn gọi mức tăng dưới 0.03 là "nhiễu". |

---

## 2. Mẫu: một tác tử hướng dẫn hội nhập được cố ý làm yếu

`onboarding-agent/` là một tác tử được lưu trữ nhỏ cho một công ty hư cấu (Contoso). Tác tử có ba
công cụ chỉ đọc (tìm đồng nghiệp, tìm lộ trình học tập, lấy danh sách kiểm tra). Cấu hình cơ sở của nó yếu ở
mục đích để optimizer có thứ cần sửa:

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

Vì chỉ thị cơ sở ghi "không quá mười từ", tác tử không thể liệt kê danh sách kiểm tra hoặc
trả về mã có thể hoạt động, nên mức độ đầy đủ theo từng tiêu chí của tác vụ `ground_truth` thấp. Đây là khoảng cách mà optimizer khắc phục.

### Tập dữ liệu

Tập dữ liệu là một tệp **JSONL**: mỗi dòng là một tác vụ với `name`duy nhất, một `query`và tùy chọn
`criteria` (mỗi mục là một `name` cùng một tiêu chí cụ thể, có thể kiểm thử `instruction`). Các bộ đánh giá bạn chọn sẽ chạy trên mọi
tác vụ; các tiêu chí bổ sung bước kiểm tra riêng cho từng tác vụ.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Khi đang học, hãy giới hạn ở 3 đến 10 tác vụ. Bao gồm các trường hợp biên (chủ đề không xác định, một yêu cầu
ngoài phạm vi), vì đó là lúc chỉ thị yếu bộc lộ vấn đề.

---

## 3. Thực hành

Chạy mọi thứ từ `lesson-9-agent-optimizer`. Dùng một tên tác tử **mới, duy nhất**. Tác tử Foundry
có tên duy nhất trong một dự án, vì vậy dùng lại tên sẽ tạo phiên bản mới của tác tử đó.

### Bước 1. Tạo dự án azd và triển khai cấu hình cơ sở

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

*Quan sát được: cấu hình cơ sở trả lời ngắn gọn, không quá mười từ.*

> Nếu `init` báo rằng bạn chưa đăng nhập hoặc cố sao chép một mẫu từ GitHub, hãy chạy lệnh bên trong
> một kho lưu trữ git (bản sao của khóa học này) rồi thử lại; với `--debug` lệnh đó đã chạy thành công trong môi trường của chúng tôi khi
> lệnh gọi thông thường không chạy được. Đây là sự cố đăng nhập chập chờn trong môi trường của chúng tôi, không phải hành vi đã được ghi nhận.

### Bước 2. Chạy optimizer

Dạng đơn giản nhất truyền trực tiếp tập dữ liệu và bộ đánh giá. `builtin.task_adherence` đánh giá
liệu tác tử có làm đúng yêu cầu hay không; `builtin.response_completeness` so sánh từng câu trả lời với
của hàng `ground_truth`, qua đó làm lộ rõ cấu hình cơ sở trả lời quá ngắn.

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
| `--eval-model` | Mô hình **chấm điểm** các câu trả lời. |
| `--optimize-model` | Mô hình **tạo** các ứng viên (`gpt-5.1` trong khóa học này). Bắt buộc. |
| `--goal` | `improve_quality` (mặc định) hoặc `reduce_cost`. |
| `--max-candidates` | Số lượng ứng viên cần tạo. Theo Learn: 2 ứng viên mất khoảng 5 đến 10 phút; mặc định là 5. |
| `--target-model` | Các triển khai khác để tìm kiếm làm mô hình phục vụ. Dùng cùng với `--goal reduce_cost`. Mô hình trùng với mô hình hiện tại của tác tử sẽ bị loại bỏ. |
| `--no-wait` | Gửi yêu cầu và trả về ID thao tác thay vì chờ. |

> `azd` 1.40.2 với `azure.ai.agents` 1.3.1 **từ chối tác tử kiểu cũ `eval.yaml`**. Nếu
> ghi chú cũ của bạn đề cập đến nó, hãy tạo một lượt đánh giá bằng `azd ai eval init` (xem
> [Tạo tập dữ liệu đánh giá và bộ đánh giá](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> rồi truyền `--eval <name>`, hoặc dùng `--config` cùng một tệp yêu cầu tối ưu hóa.

### Bước 3. Theo dõi lượt chạy

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Một lượt chạy với 2 ứng viên trên 8 tác vụ mất khoảng 8 đến 16 phút. Một ứng viên có thể hiển thị trạng thái `-`
nếu quá trình tìm kiếm bị đình trệ trước khi hoàn tất xác thực; lượt chạy vẫn thành công.

### Bước 4. Xem xét một ứng viên

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Bước 5. Áp dụng ứng viên thắng, xem xét khác biệt, triển khai lại

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` ghi ứng viên vào `.agent_configs/<candidate-id>/` và `azd deploy` triển khai nó.
`azd ai agent optimize deploy --candidate <candidate-id>` tạo phiên bản trực tiếp thông qua
API mà không chạm đến tệp của bạn. Learn khuyến nghị `apply` rồi `deploy` đối với mọi thứ ngoài một lượt
thử nghiệm nhanh, vì khi đó thay đổi có thể được xem xét và lưu trong hệ thống quản lý mã nguồn.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Bước 6. So sánh cấu hình cơ sở và cấu hình đã tối ưu hóa

Gọi lại cùng một câu hỏi và so sánh với Bước 1.

### Bước 7. Quản lý các lượt chạy

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` chỉ hoạt động khi tác vụ đang xếp hàng hoặc đang tiến hành. `download` lấy về một tệp mà ứng viên
khai báo (ví dụ: báo cáo phân tích dấu vết); lấy đường dẫn từ
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Đọc kết quả

Lượt chạy thực tế từ quy trình xác thực (8 tác vụ, 2 bộ đánh giá, `--max-candidates 2`khoảng 16 phút):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Cách đọc kết quả:

- Điểm số là giá trị tổng hợp từ 0.0 đến 1.0. Learn xem mức tăng dưới 0.03 là nhiễu. Mức tăng này
  (+0.28) khá lớn, nhưng chỉ dựa trên **8 tác vụ**, nên hãy xem đó là tín hiệu, không phải bằng chứng.
- **Chi phí mỗi tác vụ** cũng quan trọng. Phương án chiến thắng tốn khoảng 2,7 lần chi phí mỗi tác vụ so với phương án cơ sở.
- **Xem xét diff trước khi triển khai.** Các chỉ dẫn chiến thắng đã tăng từ một dòng lên khoảng 66 dòng
  và trích dẫn tên cùng câu trả lời lấy từ tập dữ liệu. Đó là **quá khớp với tập kiểm thử của bạn**.
  Kiểm thử lại tác tử đã áp dụng trên các tác vụ mà trình tối ưu hóa chưa từng thấy (một tệp giữ lại, hoặc một bài đánh giá của Bài 3
  đánh giá) trước khi phát hành.
- Nếu mọi ứng viên đều đạt điểm thấp hơn phương án cơ sở, đừng triển khai. Đây là một kết quả hợp lệ.
- Khi phương án cơ sở đã đạt điểm 1.0, công việc sẽ dừng sớm ("mọi ứng viên đều đã đạt
  điểm tuyệt đối"). Hai lần chạy xác thực đã cho thấy điều này: phương án cơ sở vốn đã đáp ứng yêu cầu của bộ đánh giá
  nên trình tối ưu hóa không có gì để cải thiện; hãy làm tập dữ liệu khó hơn hoặc bỏ qua bước tối ưu hóa.

Các phát hiện thực tế từ quá trình xác thực:

- `builtin.task_adherence` chỉ riêng nó đã chấm một phương án cơ sở ngắn gọn đạt 1.0, vì tác tử thực hiện đúng chỉ dẫn
  của chính nó. Thêm `builtin.response_completeness` cùng với một `ground_truth` cho mỗi hàng mới làm
  bộc lộ điểm yếu. Hãy chọn bộ đánh giá đo lường đúng điều bạn muốn cải thiện.
- Trong kết quả tải xuống theo từng tác vụ, các lý do của bộ đánh giá không trích dẫn
  `criteria`ở cấp tác vụ, vì vậy đừng chỉ dựa vào chúng; hãy dùng `ground_truth` và các bộ đánh giá.
- Trong một lần chạy, ứng viên chỉ có công cụ đạt điểm thấp hơn phương án cơ sở. Ứng viên có thể kém hơn.
- `apply` ghi `.agent_configs/<candidate>/`, một thư mục `baseline_opt_<job>` sao lưu, và đặt
  `OPTIMIZATION_CANDIDATE_ID` bên dưới dịch vụ `env` trong `azure.yaml`, đó là cách
  `load_config()` chọn ứng viên sau khi `azd deploy <service-name>`.
- CLI viết lại `metadata.yaml` bằng khóa `tool_file` (số ít).
- `azd ai agent init` đã ghi endpoint của dự án vào `azure.yaml`; đừng đưa tệp đó vào hệ thống quản lý mã nguồn.

---

## Dọn dẹp

Các lần chạy trình tối ưu hóa để lại tài nguyên trong dự án của bạn. Hãy xóa chúng khi hoàn tất:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Chạy lệnh này từ thư mục dự án azd. `<service-name>` là khóa nằm dưới `services:` trong `azure.yaml`,
vốn có thể khác với `name:`của tác tử đã triển khai. azd từ chối tên tác tử nếu tên đó không đồng thời là tên
dịch vụ. Giữ lại `--force` sau khi tác tử đã được gọi: nếu thiếu nó, dịch vụ có thể trả về
HTTP 409 vì các phiên đang ngăn việc xóa.

Tác tử không phải là tài nguyên duy nhất được tạo. Mỗi tác vụ cũng đăng ký một mục **đánh giá**
(`agent_optimization_eval_...`), một `opt-inline-...` **bộ dữ liệu**, và một `eval-data-<timestamp>`
bộ dữ liệu cho mỗi lần chạy đánh giá. Trong quá trình xác thực của bài học này, ba tác vụ đã tạo ra 3 mục đánh giá và
43 bộ dữ liệu (40 lần chạy đánh giá). Các lệnh đánh giá thuộc về tiện ích mở rộng `azure.ai.evaluations`
còn các lệnh bộ dữ liệu thuộc về tiện ích mở rộng riêng `azure.ai.dataset` . Cả hai đều đang ở giai đoạn
**Beta**, và gói `microsoft.foundry` không bao gồm tiện ích nào trong số đó. Hãy cài đặt chúng, sau đó xóa các mục
còn sót lại khỏi thư mục dự án azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Xóa một mục đánh giá sẽ xóa các lần chạy của mục đó nhưng không xóa các bộ dữ liệu, vì vậy hãy xóa cả hai. Tiền tố `eval-data-`
cũng được dùng cho các bộ dữ liệu do những quy trình `azd ai eval` khác để lại, chẳng hạn trong
[Bài 13](../lesson-13-agent-cicd/README.md), vì vậy hãy mở bộ dữ liệu và kiểm tra các hàng cùng thời điểm tạo
trước khi xóa theo tiền tố. Trong phiên bản 1.3.1 không có lệnh `optimize delete` , nên các tác vụ vẫn nằm trong
`optimize list` lịch sử.

---

## Khắc phục sự cố

| Triệu chứng | Nguyên nhân có khả năng | Cách khắc phục |
| --- | --- | --- |
| `optimize` trả về HTTP 400 | Gói đăng ký không được phép dùng bản xem trước | Hãy liên hệ đại diện Microsoft để xin quyền truy cập (Learn). |
| `legacy optimization/eval configuration is not supported` | Tác tử cũ `eval.yaml` hoặc tệp `--config` có khóa cấp cao nhất `agent` này | Dùng cờ, `--eval`, hoặc tệp yêu cầu tối ưu hóa hiện hành. |
| `a dataset is required` / `at least one evaluator is required` | Thiếu `--dataset` hoặc `--evaluator` | Truyền cả hai. |
| `optimization_model ... required` | Không có `--optimize-model` | Truyền một mô hình `gpt-5.1` đã triển khai. |
| Không tìm thấy cấu hình khi khởi động | `.agent_configs/baseline` chưa được triển khai | Đặt thư mục cạnh `main.py` và không nằm trong `.agentignore`. |
| Tác vụ bị treo | Sự cố dịch vụ | `azd ai agent optimize cancel <operation-id>` và thử lại. |
| HTTP 429 | Hạn mức dùng chung của mô hình | Chờ rồi thử lại; giảm số hàng và số ứng viên. |

---

## Nguồn

- [Trình tối ưu hóa tác tử là gì?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Chuẩn bị tác tử để dùng với trình tối ưu hóa](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Tối ưu hóa chỉ dẫn, kỹ năng, công cụ và mô hình của tác tử](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Tạo tập dữ liệu đánh giá và các bộ đánh giá](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Chi phí và mức sử dụng token của trình tối ưu hóa tác tử](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Hướng dẫn bắt đầu nhanh: Tối ưu hóa tác tử được lưu trữ](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Các bước tiếp theo

- Quay lại [Bài 3: Đánh giá tác tử](../lesson-3-agent-evals/README.md) để xây dựng các bộ đánh giá hiệu quả hơn.
- Tiếp tục đến [Bài 12: Giám sát trong môi trường production](../lesson-12-production-monitoring/README.md) để theo dõi tác tử đã tối ưu hóa trong môi trường production.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->