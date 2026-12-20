# Bài học 2: Phát triển tác tử

Trong Bài học 1, bạn đã ghép các câu hỏi trong quy trình hội nhập với các công cụ. Ở đây, bạn sẽ cấu hình tác tử cục bộ đầu tiên, xác minh câu trả lời dựa trên danh bạ nhân viên và tìm hiểu cách một tác tử điều phối chuyển yêu cầu cho tác tử chuyên biệt.

## Công cụ và hướng dẫn thiết lập

### Microsoft Foundry

Các mẫu chạy trong tiến trình Python của bạn và sử dụng [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) để suy luận bằng mô hình và sử dụng các công cụ được lưu trữ. Mở DevUI của chúng không có nghĩa là triển khai tác tử. Việc gửi tin nhắn và lưu trữ tệp có thể phát sinh phí.

### Các mô hình OpenAI

Các mẫu mã tác tử trong khóa học này được thiết lập để sử dụng các mô hình OpenAI thông qua [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Làm theo hướng dẫn [Thiết lập tài nguyên Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) để triển khai `gpt-5.1` cho tính năng trò chuyện. Đối với các yêu cầu lập trình, hãy triển khai thêm `gpt-5-codex` trong cùng dự án. Ghi lại **tên triển khai**, không nhất thiết phải trùng với tên mô hình.

### Microsoft Agent Framework

Như đã đề cập trước đó, chúng ta sẽ sử dụng [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) để tạo và điều phối các tác tử AI.

Từ thư mục gốc của kho lưu trữ, hãy tạo một môi trường ảo bằng **Python 3.12 trở lên** rồi kích hoạt môi trường đó. Sau đó cài đặt các gói của khóa học với phiên bản được ghim:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Xác thực bằng Azure

Các tác tử xác thực với Microsoft Foundry bằng thông tin xác thực Azure CLI của bạn
(`AzureCliCredential`), vì vậy bạn phải đăng nhập trước khi chạy bất kỳ mẫu nào:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Đảm bảo tài khoản của bạn có vai trò **Foundry User** trên dự án Foundry để có thể tạo
và kiểm thử các tác tử. Trước đây, vai trò này có tên là **Azure AI User**; ; ID vai trò và các
quyền hạn cốt lõi không thay đổi. Xem [quyền kiểm soát truy cập dựa trên vai trò của Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
nếu cổng thông tin vẫn hiển thị tên cũ trong quá trình đổi tên.

### Thiết lập các biến .env

Để chạy các mẫu mã trong khóa học này, bạn cần tạo một `.env` tệp trong thư mục gốc của dự án này. 

Để thuận tiện hơn, bạn có thể sao chép tệp `.env.example` được cung cấp:

```bash
cp .env.example .env
``` 

Điền các cài đặt triển khai sau:

| Biến | Ý nghĩa | Vị trí tìm thấy |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Dự án **Foundry** endpoint, kết thúc bằng `/api/projects/<project>` | Cổng thông tin Foundry → dự án của bạn → **Tổng quan** → *Endpoints* |
| `FOUNDRY_MODEL` | Tên triển khai mô hình mà các tác tử của bạn sử dụng (ví dụ `gpt-5.1`) | Cổng thông tin Foundry → **Mô hình + endpoints** |
| `FOUNDRY_CODING_MODEL` | Triển khai dùng cho lập trình (mặc định là `gpt-5-codex`) | Cùng dự án → **Mô hình + endpoints** |

### Tạo kho vector nhân viên

Tác tử nhân viên, quy trình bàn giao và Bài học 3 tìm kiếm trong danh bạ nhân viên được lưu trong
Microsoft Foundry **kho vector**. Chỉ cần tạo kho một lần rồi sao chép ID được in ra vào `.env`
với tên `VECTOR_STORE_ID` (chạy từ thư mục gốc của kho lưu trữ để nhận diện `.env`):

```bash
python setup_vector_store.py
```

Cả hai điểm vào thiết lập đều tải lên cùng một [`data/employees.md`](../data/employees.md) vào một kho mới; chỉ chạy một điểm vào. Nếu sử dụng tài khoản lưu trữ của riêng mình, hãy kiểm tra [quyền tìm kiếm tệp](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), bao gồm cả **Storage Blob Data Contributor** để tải lên.

### Chạy một mẫu

Mỗi tác tử chạy DevUI cục bộ riêng. Ví dụ:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Mở `http://localhost:8090`. Nếu DevUI yêu cầu bearer token, hãy dán **token DevUI cục bộ** từ terminal, không dùng thông tin xác thực Azure hoặc GitHub của bạn. Thử hỏi “Ai quản lý Nhóm Kỹ thuật AI?” rồi đối chiếu câu trả lời với [`data/employees.md`](../data/employees.md). Dừng máy chủ bằng Ctrl+C. Dùng lại kho vector cho Bài học 3; khi hoàn thành khóa học, hãy xóa kho đó và tệp đã tải lên khỏi dự án.

## Các tác tử trong bài học này

Mỗi mẫu là một tác tử độc lập được xây dựng bằng Microsoft Agent Framework. Kết hợp lại, chúng
triển khai các tình huống bạn đã thiết kế trong [Bài học 1](../lesson-1-agent-design/README.md):

| Mẫu | Tình huống trong Bài học 1 | Công cụ được sử dụng | Cổng |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Tình huống 1 — Tìm kiếm nhân viên | Được lưu trữ trên Foundry **tìm kiếm tệp** trong kho vector | 8090 |
| `task-recommendation-agent.py` | Tình huống 2 — Đề xuất nhiệm vụ | **GitHub MCP** máy chủ (công cụ MCP được lưu trữ) | 8095 |
| `azure-learning-agent.py` | Tình huống 3 — Trợ lý lập trình (nghiên cứu) | **Microsoft Learn MCP** máy chủ (công cụ MCP được lưu trữ) | 8092 |
| `coding-agent.py` | Tình huống 3 — Trợ lý lập trình (lập trình) | Sử dụng trực tiếp mô hình lập trình; không dùng công cụ Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Tác tử hỗ trợ | Learn MCP + suy luận | 8091 |
| `agent-orchestration.py` | Điều hướng câu hỏi về con người, học tập và lập trình (không gọi GitHub) | đa tác tử **bàn giao** điều phối | 8094 |

Để thử bàn giao, hãy khởi chạy `python lesson-2-agent-development/agent-orchestration.py` và mở cổng 8094. Hỏi “Cho tôi xem ví dụ Python về Azure Function được kích hoạt bằng HTTP.” Quan sát quá trình phân loại chuyển giao cho tác tử học tập để tra cứu tài liệu, rồi chuyển cho tác tử lập trình để tạo đoạn mã. Hãy xem lại mã được tạo trước khi tự chạy.

> **Lưu ý về Tác tử Đề xuất nhiệm vụ.** `task-recommendation-agent.py` cần có một
> `GITHUB_PERSONAL_ACCESS_TOKEN` trong `.env` (tạo một token tại
> <https://github.com/settings/personal-access-tokens/new>). Tác tử này đọc các
> commit GitHub gần đây và vấn đề đang mở trong kho lưu trữ bạn chỉ định. Hãy dùng một
> token có thời hạn ngắn, chỉ có quyền đọc **Nội dung** và **Vấn đề** chỉ áp dụng cho các kho lưu trữ mong muốn.
> Tác tử chuyển tiếp token qua Foundry đến GitHub. Đừng dán token vào DevUI.

Để so sánh các tác tử chạy trong tiến trình này với tài nguyên có phiên bản trong Foundry, hãy tiếp tục xem [các ví dụ về tác tử lời nhắc đã lưu và bộ khung Microsoft Copilot](./saved-agents/README.md). Để người dùng trò chuyện với tác tử thay vì nhập văn bản, hãy xem [Bài học 11: tác tử giọng nói](../lesson-11-voice-agents/README.md).

## Tài nguyên

- [Tổng quan về Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Tác tử lời nhắc trong Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Sử dụng bộ khung Microsoft Copilot với tác tử lời nhắc (bản xem trước)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Thông báo về bộ khung Microsoft Copilot và khả năng phục hồi của tác tử được lưu trữ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Tác tử được hỗ trợ bởi bộ khung Microsoft Copilot trong Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [So sánh tác tử khai báo và tác tử công cụ tùy chỉnh cho Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Tích hợp Microsoft Agent Framework với Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kiểm soát truy cập dựa trên vai trò trong Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->