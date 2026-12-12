# Bài 14: Bộ nhớ dài hạn và kỹ năng có thể tái sử dụng cho các tác tử Foundry (bản xem trước)

> **Trạng thái: bản xem trước. Được kiểm tra lần cuối vào ngày 10 tháng 12 năm 2026.** Kho bộ nhớ, công cụ tìm kiếm bộ nhớ, Foundry
> skills và Microsoft Copilot harness đều là các tính năng ở bản xem trước. Tên gọi, giới hạn và khu vực có thể
> thay đổi. Xem [Điều khoản sử dụng bổ sung dành cho các bản xem trước của Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Bạn sẽ học được gì

- Cách một **kho bộ nhớ** lưu giữ thông tin về người dùng qua các cuộc trò chuyện, và điểm khác biệt so với
  kho lưu trữ cuộc trò chuyện trong [Bài 5](../lesson-5-hosted-agents-production/README.md).
- Cách giới hạn bộ nhớ theo từng người dùng, gắn bộ nhớ vào tác tử bằng công cụ tìm kiếm bộ nhớ và xóa
  bộ nhớ của người dùng.
- Cách tạo một **kỹ năng** (gói `SKILL.md` được quản lý phiên bản), phát hành phiên bản 2 và gắn một
  phiên bản đã cố định vào tác tử.
- Kỹ năng khác với các công cụ và máy chủ MCP mà bạn đã quản lý trong [Bài 6](../lesson-6-toolbox/README.md).

## Điều kiện tiên quyết

| Yêu cầu | Chi tiết |
|------|--------|
| Dự án Foundry | Dự án Microsoft Foundry ở khu vực hỗ trợ bộ nhớ (và Copilot harness cho bước gắn kỹ năng). Kiểm tra các trang Learn trong [Nguồn](#sources). |
| Vai trò | Foundry User trên dự án |
| Mô hình trò chuyện | Một `gpt-5.1` triển khai (`FOUNDRY_MODEL`) |
| Mô hình nhúng | Một triển khai mô hình nhúng trong cùng dự án (`MEMORY_EMBEDDING_MODEL`). Ví dụ trên Learn sử dụng `text-embedding-3-small`. Kiểm tra lịch ngừng hỗ trợ mô hình trước khi chọn. |
| Công cụ | Python 3.12 trở lên, đã đăng nhập Azure CLI (`az login`), `azd` 1.40.2 trở lên cùng với tiện ích mở rộng `azure.ai.skills` 1.0.1 |
| Gói | `pip install -r requirements.txt` (sử dụng `azure-ai-projects` 2.11.0) |
| Chi phí | Triển khai mô hình nhúng, các lệnh gọi mô hình và việc trích xuất bộ nhớ đều bị tính phí. Hãy giữ dung lượng nhỏ và dọn dẹp khi kết thúc. |

## 1. Khái niệm

### Bộ nhớ và lịch sử cuộc trò chuyện

| | Kho lưu trữ cuộc trò chuyện (Bài 5) | Kho bộ nhớ (bài học này, bản xem trước) | Lịch sử do bạn tự lưu trữ |
|---|---|---|---|
| Lưu giữ | Mọi lượt trong một cuộc trò chuyện | Thông tin đã đúc kết về người dùng, bản tóm tắt và hướng dẫn đã học | Bất cứ nội dung nào bạn thiết kế |
| Thời hạn | Một cuộc trò chuyện | Qua nhiều cuộc trò chuyện, được khóa theo `scope` | Cho đến khi bạn xóa |
| Trích xuất | Không có (phát lại) | Được mô hình trò chuyện tự động thực hiện, sau đó được nhúng để tìm kiếm | Bạn tự viết |
| Cần có | ID cuộc trò chuyện | Mô hình trò chuyện, mô hình nhúng và phạm vi cho từng người dùng | Cơ sở dữ liệu và mã truy xuất |
| Xóa | Xóa cuộc trò chuyện | `delete_scope` cho một người dùng, hoặc xóa kho lưu trữ | Mã của bạn |

Dùng bộ nhớ cho những thông tin mà tác tử *đã học* về một người. Dùng Foundry IQ hoặc AI Search cho nội dung được tuyển chọn
của công ty, và tìm kiếm tệp cho tài liệu riêng của người dùng.

### Kỹ năng, công cụ và MCP

| | Công cụ hoặc máy chủ MCP ([Bài 6](../lesson-6-toolbox/README.md)) | Kỹ năng (bài học này, bản xem trước) |
|---|---|---|
| Là gì | Một điểm cuối có thể gọi, *thực hiện* một việc nào đó | Một thư mục có `SKILL.md` chỉ dẫn cho mô hình *cách* thực hiện một việc nào đó |
| Quản lý phiên bản | Các phiên bản trong hộp công cụ | Các phiên bản kỹ năng bất biến cùng một phiên bản mặc định có thể thay đổi |
| Chạy mã | Có, trên máy chủ | Không, đó là các chỉ dẫn (cùng các tệp tham chiếu tùy chọn) |

Có thể cố định một kỹ năng vào tác tử lời nhắc sử dụng Microsoft Copilot harness (bản xem trước), gắn vào
hộp công cụ hoặc tải xuống dự án tác tử.

## 2. Bộ nhớ

### Tạo triển khai mô hình nhúng

Kho bộ nhớ cần có triển khai mô hình nhúng. Tạo một triển khai trong tài khoản Foundry của bạn (các triển khai nằm trong
tài khoản, không phải gói đăng ký). Dung lượng 1 là đủ cho bài học này. Nếu `Standard` không được cung cấp
ở khu vực của bạn, hãy dùng `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Thiết lập môi trường

Sao chép `.env.example`, điền thông tin rồi xuất các biến. Ví dụ cho một phiên:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### Tạo kho lưu trữ và tác tử, sau đó chạy bản minh họa

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` tạo kho bộ nhớ (`MemoryStoreDefaultDefinition` với mô hình trò chuyện và mô hình nhúng của bạn,
đã bật hồ sơ người dùng và bản tóm tắt cuộc trò chuyện) cùng một tác tử lời nhắc có `MemorySearchPreviewTool`. Phạm vi của công cụ
là `{{$userId}}`, được Foundry điền từ `x-memory-user-id` tiêu đề bạn gửi trong mỗi lệnh gọi.

`demo` chạy ba cuộc trò chuyện:

1. Alice cho biết cô ấy ăn chay, thích cà phê rang đậm và làm việc với Python.
2. Tập lệnh chờ **một lần** (mặc định 70 giây) vì quá trình trích xuất không đồng bộ và được trì hoãn gộp theo
   `update_delay`.
3. Một cuộc trò chuyện hoàn toàn mới của Alice hỏi nên gọi món gì. Tác tử nhớ lại thông tin về cô ấy.
4. Một cuộc trò chuyện mới của Bob hỏi cùng câu đó. Tác tử không biết gì về anh ấy.

Kết quả quan sát được (đã rút gọn):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Kiểm tra và xóa bộ nhớ của người dùng

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

Năm mục bao gồm thông tin hồ sơ, bản tóm tắt cuộc trò chuyện và hai mục *thủ tục* mục (đã học
hướng dẫn). Bộ nhớ thủ tục được bật theo mặc định, vì vậy hãy chờ đợi nhiều mục hơn những thông tin bạn đã nhập.

### Quyền riêng tư và an toàn

- Kho bộ nhớ lưu trữ dữ liệu cá nhân. Hãy thông báo cho người dùng nội dung được lưu và cung cấp cách để họ xóa
  (`delete_scope` theo từng người dùng; thao tác xóa kho lưu trữ không thể hoàn tác).
- Dùng `user_profile_details` để loại trừ dữ liệu nhạy cảm, và `default_ttl_seconds` (được thiết lập khi tạo)
  để tự động hết hạn.
- Bộ nhớ có thể bị đầu độc thông qua chèn lời nhắc. Hãy dùng Content Safety và kiểm thử bằng các tình huống đối kháng.
- Giới hạn: 100 phạm vi trên mỗi kho lưu trữ và 10.000 bộ nhớ trên mỗi phạm vi. Không hỗ trợ với VNet.

## 3. Kỹ năng

Hai phiên bản kỹ năng trong thư mục này là `skills/dev-onboarding/v1` và `v2`. Phiên bản 2 bổ sung một bước
đào tạo bảo mật bắt buộc. Mỗi thư mục có một tệp `SKILL.md` với `name` và `description` phần
đầu (cả hai đều không đặt trong dấu ngoặc kép; tên gồm chữ thường, chữ số và dấu gạch nối, tối đa 64 ký tự).

### Với azd

Nhóm lệnh ở dạng `azd ai skill` (số ít). Trường đầu `name` phải khớp với tên kỹ năng,
vì vậy hãy dùng một bản sao của thư mục có trường `name` khớp với kỹ năng bạn tạo.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` không bao giờ thay đổi phiên bản hiện có; lệnh này tạo phiên bản tiếp theo. `--set-default-version` chuyển
mặc định để quay lui.

### Với SDK

`manage_skill.py` sử dụng `project.beta.skills`. Lệnh này nén thư mục thành tệp zip (với `SKILL.md` ở thư mục gốc của tệp lưu trữ
gốc), kiểm tra tên rồi tải tệp lên.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

Việc tải lên một phiên bản cũng đặt phiên bản đó làm mặc định, vì vậy hãy chạy `default` khi bạn muốn quay lui.

### Gắn vào tác tử và đặt câu hỏi

Để gắn kỹ năng, cần có khu vực và dự án hỗ trợ Microsoft Copilot harness (bản xem trước). Cố định một
phiên bản để tác tử không đổi theo phiên bản mặc định:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Câu trả lời tuân theo danh sách kiểm tra của kỹ năng, bao gồm bước bảo mật ở phiên bản 2. Các tác tử harness
chỉ có thể được truy cập qua điểm cuối tác tử riêng và cần có một cuộc trò chuyện trong mỗi lần gọi;
`ask` đảm nhiệm việc này.

## 4. Dọn dẹp

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Xóa tác tử kỹ năng bằng API agents (`force`), sau đó xóa triển khai mô hình nhúng:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## Khắc phục sự cố

| Triệu chứng | Cách khắc phục |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Dùng `--sku-name GlobalStandard`. |
| Phiên thứ hai của Alice không nhớ lại | Trích xuất diễn ra không đồng bộ. Hãy chờ lâu hơn `MEMORY_UPDATE_DELAY`, hoặc tăng `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` gặp lỗi xác thực | azd có cơ chế đăng nhập riêng: chạy `azd auth login`. Tập lệnh SDK sử dụng `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Dùng `get_openai_client(agent_name=...)` làm `manage_skill.py ask` vậy. |
| `conversation parameter is required` | Trước tiên, hãy tạo một cuộc trò chuyện rồi truyền ID của cuộc trò chuyện đó. |
| Tải kỹ năng lên bị từ chối | Không đặt trong dấu ngoặc kép `name` và `description`, tên trùng với tên kỹ năng, tối đa 512 tệp. |

## Nội dung đã được xác thực

**Kiểm tra trực tiếp (ngày 10 tháng 12 năm 2026, dự án tạm thời, North Central US):** tạo triển khai mô hình nhúng,
kho bộ nhớ và tác tử; khả năng nhớ lại qua các cuộc trò chuyện cho một người dùng và cô lập với người dùng khác;
`search_memories`, `delete_scope`, xóa kho lưu trữ và tác tử; tạo kỹ năng bằng SDK, tạo phiên bản thứ hai, liệt kê
các phiên bản, chuyển phiên bản mặc định, gắn vào tác tử Copilot harness, một `ask`, và xóa triển khai mô hình
.

**Chưa được xác minh trực tiếp:** các `azd ai skill` lệnh (xác thực azd không thành công trong môi trường kiểm thử
nên chỉ được đối chiếu ngoại tuyến với phần trợ giúp CLI), `azd ai skill download`, và
gắn kỹ năng vào hộp công cụ.

**Kiểm tra ngoại tuyến:** `tests/test_memory_and_skills.py` xác thực front matter và phiên bản của kỹ năng, các lệnh trong README
và các hàm trợ giúp mẫu mà không cần kết nối mạng.

## Nguồn

- [Bộ nhớ trong Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Tạo và sử dụng bộ nhớ](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Kỹ năng](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Sử dụng công cụ và kỹ năng với Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Lịch ngừng hỗ trợ mô hình](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Định dạng Agent Skills](https://agentskills.io)

## Các bước tiếp theo

Quay lại [Bài 5](../lesson-5-hosted-agents-production/README.md) để tìm hiểu về kho lưu trữ cuộc trò chuyện, hoặc
đến [Bài 6](../lesson-6-toolbox/README.md) để quản lý công cụ và gắn kỹ năng vào hộp công cụ.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->