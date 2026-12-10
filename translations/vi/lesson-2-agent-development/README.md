# Bài 2: Phát triển tác nhân

Chào mừng bạn đến với bài học thứ hai của khóa học "Xây dựng tác nhân AI từ con số không đến triển khai thực tế"!

Trong bài học này, chúng ta sẽ tìm hiểu:

- Các công cụ để tạo tác nhân AI
  
- Hướng dẫn thiết lập tài nguyên phát triển

- Các phương pháp hay nhất để phát triển tác nhân AI
  
- Hướng dẫn từng bước về mã tạo tác nhân AI
  
Hãy bắt đầu bằng cách tìm hiểu các công cụ chúng ta sẽ dùng để tạo tác nhân AI.

## Công cụ và hướng dẫn thiết lập

### Microsoft Foundry

Để truy cập các mô hình ngôn ngữ lớn (LLM) chúng ta sẽ sử dụng [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry). Việc sử dụng Foundry có phát sinh chi phí, vì vậy hãy đảm bảo làm theo hướng dẫn thiết lập tài khoản nếu bạn chưa có quyền truy cập.

### Các mô hình OpenAI

Các mẫu mã tác nhân trong khóa học này được thiết lập để sử dụng các mô hình OpenAI thông qua [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry).

Hãy sử dụng hướng dẫn này để tìm hiểu cách triển khai mô hình bằng Foundry: [Triển khai các mô hình Microsoft Foundry trong cổng Foundry](https://learn.microsoft.com/azure/ai-foundry/foundry-models/how-to/deploy-foundry-models?view=foundry-classic)

Chọn một mô hình thuộc dòng GPT-5 (ví dụ `gpt-5.1`) cho khóa học này. Tránh sử dụng các mô hình đã ngừng hỗ trợ như GPT-4o và GPT-4.1, vốn sẽ kết thúc vòng đời vào năm 2026.

### Microsoft Agent Framework

Như đã đề cập trước đó, chúng ta sẽ sử dụng [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) để tạo và điều phối các tác nhân AI.

Bạn sẽ cần **Python 3.12 trở lên**. Để cài đặt Microsoft Agent Framework và các gói cần thiết khác, hãy chạy lệnh sau trong thư mục gốc của dự án này:

```bash
pip install -r requirements.txt
```

### Xác thực với Azure

Các tác nhân xác thực với Microsoft Foundry bằng thông tin đăng nhập Azure CLI của bạn
(`AzureCliCredential`), vì vậy bạn phải đăng nhập trước khi chạy bất kỳ mẫu nào:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Đảm bảo tài khoản của bạn có vai trò **Azure AI User** hoặc vai trò (tương đương) trong dự án Foundry
để có thể gọi các API mô hình và tác nhân.

### Thiết lập các biến .env

Để chạy các mẫu mã trong khóa học này, bạn cần tạo một tệp `.env` trong thư mục gốc của dự án này. 

Để dễ dàng hơn, bạn có thể sao chép tệp `.env.example` được cung cấp:

```bash
cp .env.example .env
``` 

Sau đó điền hai biến mà các tác nhân sử dụng (tệp `FoundryChatClient` sẽ tự động
nạp các biến này):

| Biến | Mô tả | Nơi tìm |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Điểm cuối của **dự án** Foundry của bạn, kết thúc bằng `/api/projects/<project>` | Cổng Foundry → dự án của bạn → **Overview** → *Endpoints* |
| `FOUNDRY_MODEL` | Tên bản triển khai mô hình mà các tác nhân của bạn sử dụng (ví dụ `gpt-5.1`) | Cổng Foundry → **Models + endpoints** |

### Tạo kho lưu trữ vectơ nhân viên

Một mẫu — **Employee Search Agent** — tìm kiếm trong danh bạ nhân viên được lưu trong
Microsoft Foundry **kho lưu trữ vectơ**. Hãy tạo kho này một lần và sao chép ID được in ra vào `.env`
với tên `VECTOR_STORE_ID` (chạy từ thư mục gốc của kho mã để nạp `.env`):

```bash
python lesson-2-agent-development/setup_vector_store.py
```

### Chạy một mẫu

Mỗi tác nhân chạy DevUI cục bộ riêng. Ví dụ:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Sau đó mở URL `http://localhost:<port>` được in ra trong trình duyệt để trò chuyện với tác nhân.

## Các tác nhân trong bài học này

Mỗi mẫu là một tác nhân độc lập được xây dựng bằng Microsoft Agent Framework. Kết hợp lại, chúng
triển khai các kịch bản bạn đã thiết kế trong [Bài 1](../lesson-1-agent-design/README.md):

| Mẫu | Kịch bản trong Bài 1 | Công cụ được sử dụng | Cổng |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Kịch bản 1 — Tìm kiếm nhân viên | Tính năng **tìm kiếm tệp** do Foundry lưu trữ trên một kho lưu trữ vectơ | 8090 |
| `task-recommendation-agent.py` | Kịch bản 2 — Đề xuất nhiệm vụ | **GitHub MCP** máy chủ (công cụ MCP được lưu trữ) | 8095 |
| `azure-learning-agent.py` | Kịch bản 3 — Trợ lý lập trình (nghiên cứu) | **Microsoft Learn MCP** máy chủ (công cụ MCP được lưu trữ) | 8092 |
| `coding-agent.py` | Kịch bản 3 — Trợ lý lập trình (mã) | **Code Interpreter** | 8093 |
| `learning-recommendation-agent.py` | Tác nhân hỗ trợ | Learn MCP + suy luận | 8091 |
| `agent-orchestration.py` | Kết nối các kịch bản | Điều phối đa tác nhân bằng **chuyển giao** giữa các tác nhân | 8094 |

> **Lưu ý về Task Recommendation Agent.** `task-recommendation-agent.py` cần một
> `GITHUB_PERSONAL_ACCESS_TOKEN` trong `.env` (tạo một cái tại
> <https://github.com/settings/personal-access-tokens/new>). Tác nhân này đọc
> hoạt động GitHub gần đây của nhà phát triển và đề xuất 1–3 issue đang mở phù hợp — đúng như thiết kế của Kịch bản 2.
> Đây là mẫu duy nhất gọi GitHub; các mẫu khác chỉ cần dự án Foundry của bạn.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->