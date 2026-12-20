# Bài học 14: Bộ nhớ dài hạn và kỹ năng có thể tái sử dụng cho tác nhân Foundry (bản xem trước)

> **Trạng thái: bản xem trước. Tài liệu Learn được kiểm tra ngày 10 tháng 12 năm 2026.** Kho bộ nhớ, công cụ tìm kiếm bộ nhớ, Foundry
> các kỹ năng và bộ điều phối Microsoft Copilot đều là tính năng bản xem trước. Tên, giới hạn và khu vực có thể
> thay đổi. Xem [Điều khoản sử dụng bổ sung cho các bản xem trước Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Bạn sẽ học được gì

- Cách một **kho bộ nhớ** lưu giữ thông tin về người dùng qua các cuộc hội thoại, và điểm khác biệt so với
  kho lưu trữ hội thoại trong [Bài học 5](../lesson-5-hosted-agents-production/README.md).
- Cách giới hạn phạm vi bộ nhớ theo từng người dùng, gắn bộ nhớ vào tác nhân bằng công cụ tìm kiếm bộ nhớ và xóa
  bộ nhớ của người dùng.
- Cách tạo một **kỹ năng** (một gói `SKILL.md` có phiên bản), phát hành phiên bản 2 và gắn một phiên bản đã ghim
  vào tác nhân.
- Kỹ năng khác với các công cụ và máy chủ MCP mà bạn đã quản lý trong [Bài học 6](../lesson-6-toolbox/README.md).

## Điều kiện tiên quyết

| Yêu cầu | Chi tiết |
|------|--------|
| Dự án Foundry | Dự án Microsoft Foundry trong khu vực hỗ trợ bộ nhớ (và bộ điều phối Copilot cho bước gắn kỹ năng). Kiểm tra các trang Learn trong [Nguồn](#sources). |
| Vai trò | Foundry User trên dự án |
| Mô hình trò chuyện | Một `gpt-5.1` bản triển khai (`FOUNDRY_MODEL`) |
| Mô hình nhúng | Bản triển khai mô hình nhúng trong cùng dự án (`MEMORY_EMBEDDING_MODEL`). Ví dụ của Learn sử dụng `text-embedding-3-small`. Kiểm tra lịch ngừng cung cấp mô hình trước khi chọn. |
| Công cụ | Python 3.12+, Azure CLI đã đăng nhập (`az login`), `azd` phiên bản 1.40.2 trở lên với tiện ích mở rộng `azure.ai.skills` 1.0.1 |
| Gói | `pip install -r requirements.txt` (sử dụng `azure-ai-projects` 2.11.0) |
| Chi phí | Bản triển khai mô hình nhúng, các lệnh gọi mô hình và quá trình trích xuất bộ nhớ đều bị tính phí. Duy trì dung lượng nhỏ và dọn dẹp khi kết thúc. |

## 1. Khái niệm

### Bộ nhớ và lịch sử hội thoại

| | Kho lưu trữ hội thoại (Bài học 5) | Kho bộ nhớ (bài học này, bản xem trước) | Lịch sử do bạn tự lưu trữ |
|---|---|---|---|
| Lưu trữ | Mọi lượt trong một cuộc hội thoại | Thông tin người dùng đã đúc kết, bản tóm tắt và hướng dẫn đã học | Bất cứ nội dung nào bạn thiết kế |
| Thời hạn | Một cuộc hội thoại | Qua nhiều cuộc hội thoại, được khóa theo `scope` | Cho đến khi bạn xóa |
| Trích xuất | Không có (phát lại) | Do mô hình trò chuyện thực hiện, sau đó được nhúng để tìm kiếm | Bạn tự viết |
| Cần có | ID cuộc hội thoại | Mô hình trò chuyện, mô hình nhúng, phạm vi cho từng người dùng | Cơ sở dữ liệu và mã truy xuất |
| Xóa | Xóa cuộc hội thoại | `delete_scope` cho một người dùng hoặc xóa kho lưu trữ | Mã của bạn |

Dùng bộ nhớ để lưu những thông tin mà tác nhân *đã học* về một người. Dùng Foundry IQ hoặc AI Search cho nội dung
kiến thức công ty đã tuyển chọn và tìm kiếm tệp cho tài liệu riêng của người dùng.

### Kỹ năng, công cụ và MCP

| | Công cụ hoặc máy chủ MCP ([Bài học 6](../lesson-6-toolbox/README.md)) | Kỹ năng (bài học này, bản xem trước) |
|---|---|---|
| Nó là gì | Một điểm cuối có thể gọi để *thực hiện* một việc gì đó | Một thư mục chứa `SKILL.md` cho mô hình biết *cách* thực hiện một việc gì đó |
| Quản lý phiên bản | Các phiên bản hộp công cụ | Các phiên bản kỹ năng bất biến cùng một mặc định có thể thay đổi |
| Chạy mã | Có, trên máy chủ | Không, đó là hướng dẫn (cùng các tệp tham khảo tùy chọn) |

Có thể ghim kỹ năng vào một tác nhân prompt sử dụng bộ điều phối Microsoft Copilot (bản xem trước), gắn vào
hộp công cụ hoặc tải xuống dự án tác nhân.

## 2. Bộ nhớ

### Tạo bản triển khai mô hình nhúng

Kho bộ nhớ cần có một bản triển khai mô hình nhúng. Tạo một bản trong tài khoản Foundry của bạn (các bản triển khai nằm trong
tài khoản, không phải gói đăng ký). Dung lượng 1 là đủ cho bài học này. Nếu `Standard` không được cung cấp
trong khu vực của bạn, hãy dùng `GlobalStandard`.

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

### Tạo kho lưu trữ và tác nhân, sau đó chạy bản minh họa

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` tạo kho bộ nhớ (`MemoryStoreDefaultDefinition` bằng các mô hình trò chuyện và nhúng của bạn,
bật hồ sơ người dùng và bản tóm tắt trò chuyện) cùng một tác nhân prompt có `MemorySearchPreviewTool`. Phạm vi của công cụ
là `{{$userId}}`, giá trị này được Foundry điền từ `x-memory-user-id` tiêu đề bạn gửi trong mỗi lần gọi.

`demo` chạy ba cuộc hội thoại:

1. Alice nói rằng cô ấy ăn chay, thích cà phê rang đậm và làm việc với Python.
2. Tập lệnh chờ **một lần** (mặc định 70 giây) vì quá trình trích xuất không đồng bộ và được gộp theo thời gian chờ
   `update_delay`.
3. Một cuộc hội thoại hoàn toàn mới với Alice hỏi nên gọi món gì. Tác nhân nhớ lại thông tin của cô ấy.
4. Một cuộc hội thoại mới với Bob hỏi cùng câu đó. Tác nhân không biết gì về anh ấy.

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

Năm mục bao gồm thông tin hồ sơ, bản tóm tắt trò chuyện và hai mục *mang tính quy trình* mục (đã học
hướng dẫn). Bộ nhớ quy trình được bật theo mặc định, vì vậy hãy dự kiến có nhiều nội dung hơn thông tin bạn đã nhập.

### Quyền riêng tư và an toàn

- Kho bộ nhớ lưu dữ liệu cá nhân. Hãy cho người dùng biết nội dung nào được lưu và cung cấp cách để họ xóa
  (`delete_scope` theo từng người dùng; không thể hoàn tác việc xóa kho lưu trữ).
- Dùng `user_profile_details` để loại trừ dữ liệu nhạy cảm, và `default_ttl_seconds` (được thiết lập khi tạo)
  để tự động hết hạn.
- Bộ nhớ có thể bị đầu độc bằng cách tiêm lời nhắc. Hãy dùng Content Safety và kiểm thử đối kháng.
- Giới hạn: 100 phạm vi mỗi kho lưu trữ và 10.000 bộ nhớ mỗi phạm vi. Không hỗ trợ VNet.

## 3. Kỹ năng

Hai phiên bản kỹ năng trong thư mục này là `skills/dev-onboarding/v1` và `v2`. Phiên bản 2 bổ sung bước
đào tạo bảo mật bắt buộc. Mỗi thư mục có một tệp `SKILL.md` với `name` và `description` phần đầu
mục (cả hai đều không đặt trong dấu ngoặc kép; tên gồm chữ thường, chữ số và dấu gạch nối, tối đa 64 ký tự).

### Với azd

Nhóm lệnh ở dạng `azd ai skill` (số ít). Phần đầu mục `name` phải trùng với tên kỹ năng,
vì vậy hãy dùng bản sao của thư mục có `name` khớp với kỹ năng bạn tạo.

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
mặc định để khôi phục phiên bản trước.

### Với SDK

`manage_skill.py` sử dụng `project.beta.skills`. Lệnh này nén thư mục (cùng `SKILL.md` ở thư mục gốc
của tệp lưu trữ), kiểm tra tên rồi tải lên.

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

Việc tải lên một phiên bản cũng đặt phiên bản đó làm mặc định, vì vậy hãy chạy `default` khi muốn khôi phục phiên bản trước.

### Gắn vào tác nhân và đặt câu hỏi

Việc gắn cần có khu vực và dự án hỗ trợ bộ điều phối Microsoft Copilot (bản xem trước). Ghim một
phiên bản để tác nhân không thay đổi khi phiên bản mặc định thay đổi:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Câu trả lời làm theo danh sách kiểm tra của kỹ năng, bao gồm bước bảo mật ở phiên bản 2. Các tác nhân dùng bộ điều phối chỉ
có thể truy cập qua điểm cuối tác nhân riêng và cần có một cuộc hội thoại trong mỗi lần gọi; việc này được
`ask` xử lý.

## 4. Dọn dẹp

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Xóa tác nhân kỹ năng bằng API tác nhân (`force`), sau đó xóa bản triển khai mô hình nhúng:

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
| Phiên thứ hai của Alice không nhớ lại thông tin | Quá trình trích xuất không đồng bộ. Hãy chờ lâu hơn `MEMORY_UPDATE_DELAY`, hoặc tăng `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` gặp lỗi xác thực | azd có cơ chế đăng nhập riêng: chạy `azd auth login`. Tập lệnh SDK sử dụng `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Dùng `get_openai_client(agent_name=...)` làm `manage_skill.py ask` việc này cũng vậy. |
| `conversation parameter is required` | Trước tiên hãy tạo một cuộc hội thoại và truyền ID của cuộc hội thoại đó. |
| Tải lên kỹ năng bị từ chối | Không dùng dấu ngoặc kép `name` và `description`, tên trùng với tên kỹ năng, tối đa 512 tệp. |

## Nội dung đã được xác minh

**Trực tiếp (Ngày 10 tháng 12 năm 2026, dự án dùng một lần, North Central US):** tạo bản triển khai mô hình nhúng,
kho bộ nhớ và tác nhân; truy xuất thông tin qua các cuộc hội thoại cho một người dùng và cô lập với người dùng khác;
`search_memories`, `delete_scope`, xóa kho lưu trữ và tác nhân; tạo kỹ năng bằng SDK, phiên bản thứ hai, liệt kê
các phiên bản, chuyển đổi mặc định, gắn vào tác nhân dùng bộ điều phối Copilot, một `ask`, và xóa bản triển khai mô hình
.

**Chưa được xác minh trực tiếp:** các `azd ai skill` lệnh (xác thực azd thất bại trong môi trường kiểm thử
nên chỉ được kiểm tra ngoại tuyến dựa trên trợ giúp CLI), `azd ai skill download`; và
việc gắn kỹ năng vào hộp công cụ.

**Ngoại tuyến:** `tests/test_memory_and_skills.py` kiểm tra phần đầu mục và phiên bản của kỹ năng, các lệnh trong README
và các hàm hỗ trợ mẫu mà không cần mạng.

## Nguồn

- [Bộ nhớ trong Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Tạo và sử dụng bộ nhớ](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Kỹ năng](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Sử dụng công cụ và kỹ năng với bộ điều phối Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Lịch ngừng cung cấp mô hình](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Định dạng Agent Skills](https://agentskills.io)

## Các bước tiếp theo

Quay lại [Bài học 5](../lesson-5-hosted-agents-production/README.md) để tìm hiểu về kho lưu trữ hội thoại, hoặc
chuyển đến [Bài học 6](../lesson-6-toolbox/README.md) để quản lý công cụ và gắn kỹ năng vào hộp công cụ.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->