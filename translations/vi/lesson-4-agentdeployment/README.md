# Bài 4: Triển khai tác tử với Microsoft Foundry Hosted Agents + ChatKit

Bài học này trình bày cách triển khai một tác tử sử dụng công cụ lên Microsoft Foundry dưới dạng hosted agent, đồng thời tạo giao diện frontend dựa trên ChatKit để tương tác với tác tử đó.

## Kiến trúc

Hosted agent là một **tác tử đơn `DevOnboardingAgent`** (đang chạy trên `gpt-5.1`) và trả lời các câu hỏi về quy trình làm quen cho nhà phát triển bằng hai công cụ được lưu trữ: công cụ **File Search** trên vector store danh bạ nhân viên và công cụ **Microsoft Learn MCP** Frontend React dùng ChatKit giao tiếp với backend FastAPI, backend này gọi tác tử thông qua **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## Điều kiện tiên quyết

1. **Dự án Microsoft Foundry** ở khu vực hỗ trợ hosted agent và các công cụ bạn sử dụng
   (Ví dụ trong khóa học dùng North Central US; hãy kiểm tra [tình trạng cung cấp hiện tại](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** đã xác thực (`az login`)
3. **Azure Developer CLI** (`azd`) cùng phần mở rộng Microsoft Foundry để triển khai theo cách được khuyến nghị
4. **Python 3.13** cho môi trường chạy được lưu trữ (ChatKit cũng hỗ trợ Python 3.12), và **Node.js 22.12+** cho Vite
5. Một `gpt-5.1` bản triển khai **trong cùng dự án**. Nếu cần, hãy dùng [tập lệnh thiết lập vector store của khóa học](../../../setup_vector_store.py) .
6. Vai trò **Foundry Project Manager** để triển khai, cùng quyền truy cập mô hình và công cụ phù hợp cho danh tính của tác tử. Xem [quyền của hosted agent](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Bắt đầu nhanh

> **Tại sao dùng hosted agent?** Prompt agent cho phép Foundry chạy cấu hình gồm mô hình, chỉ dẫn
> và các công cụ được hỗ trợ; hosted agent chạy mã và framework của riêng bạn.
> Khóa học này giữ quyền kiểm soát việc điều phối Microsoft Agent Framework, các phần phụ thuộc và những lần
> chuyển giao trong tương lai, trong khi Foundry quản lý việc lưu trữ.
> Phần triển khai dưới đây bắt đầu với một tác tử làm quen sử dụng một công cụ, không phải quy trình
> nhiều tác tử hoàn chỉnh trong Bài 2–3.
> Hãy xem lại [Chọn loại tác tử trong Bài 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> trước khi chọn môi trường chạy cho tình huống của riêng bạn.

### 1. Thiết lập biến môi trường

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Triển khai Hosted Agent

**Phương án A: Triển khai mã nguồn bằng `azd` (được khuyến nghị; không cần Docker hoặc registry).** Bắt đầu trong
`lesson-4-agentdeployment`. Manifest sử dụng dự án và mô hình hiện có; đừng cấp phát
dự án mới chỉ để chạy ví dụ này. Với `azd` 1.40.2 và `azure.ai.agents` 1.3.1
phần mở rộng, bản dựng Python không tương tác mặc định triển khai mã. Mẫu ở đây
đã chọn sẵn cách này: `codeConfiguration` chỉ định Python 3.13 và `main.py`. `azd deploy` tải lên
mã nguồn để tạo bản dựng từ xa; cách này không **tạo** Dockerfile nằm cạnh đó. Dịch vụ
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) loại trừ môi trường ảo, `.env` tệp
và các tạo phẩm cục bộ khác khỏi nội dung tải lên. Việc triển khai và gọi tác tử có thể phát sinh phí.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

Dùng thư mục đích mới cho `init`; chạy các `azd` lệnh sau và chỉnh sửa tác tử trong bản sao
đã khởi tạo đó. Dùng **ID tài nguyên** của dự án cho `--project-id`, không dùng điểm cuối API HTTPS của dự án.
Bản triển khai đọc `azd` môi trường, **không phải** bài học của bạn `.env`. Foundry chèn các giá trị mô hình và vector store do manifest cung cấp. Chờ đến khi phiên bản của bạn hiển thị trạng thái `FOUNDRY_PROJECT_ENDPOINT`;
đang hoạt động
**rồi đặt**, trong bài học `HOSTED_AGENT_NAME` thành `.env` tên tác tử đã triển khai **lấy từ**
. Dùng lại tên tác tử của người khác sẽ tạo một phiên bản cho tác tử của họ. `show`Để kiểm tra điểm cuối, tệp phiên và nhật ký, hãy xem
Vận hành hosted agent đã triển khai [tác tử
Xem](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
dịch vụ lưu trữ với Agent Framework [Phương án B: Đăng ký container Linux của riêng bạn](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Dùng registry hiện có. Bạn cần quyền đẩy ảnh.** và danh tính được quản lý của dự án Foundry cần có quyền
AcrPull **hoặc** (Container Registry Repository **Reader
trên registry bật ABAC** . Xem)các yêu cầu và quyền của container [Đặt](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
trong bài học `IMAGE_URI` thành máy chủ đăng nhập registry, repository và một thẻ duy nhất. `.env` Từ
Foundry tự động cấp phát từng phiên bản đã đăng ký. Tùy chọn `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Bicep cho registry [chỉ tạo ACR và nhóm tài nguyên; không cấu hình Foundry hoặc gán vai trò registry.](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
3. Khởi động Backend ChatKit

### Trong

một terminal mới tại thư mục gốc của repository **Máy chủ tải**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

. Truy cập `../.env`để kiểm tra trạng thái sẵn sàng cục bộ `http://127.0.0.1:8001/health` mà không gọi Foundry. Khi bạn gửi tin nhắn, máy chủ dùng danh tính nhà phát triển và bản phát hành mặc định của tác tử được chỉ định. ChatKit lưu bản ghi hội thoại SQLite cục bộ riêng và gửi các tin nhắn gần đây trong mỗi lượt.
4. Khởi động Frontend ChatKit
Trong một
terminal mới khác tại thư mục gốc của repository

### Mở

. Vite chuyển tiếp các yêu cầu tới **; nếu thay đổi cổng backend, hãy đặt**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

khi khởi động Vite. Cả hai máy chủ đều là `http://localhost:3000`bản demo cục bộ cho một người dùng `/chatkit` Không để lộ proxy hoặc backend cho người dùng khác. Môi trường production cần xác thực, ngữ cảnh lưu trữ riêng cho từng người dùng, tuyến `127.0.0.1:8001`cùng nguồn gốc
và một `BACKEND_URL` công khai đã đăng ký **tại thời điểm build frontend. Trình duyệt cũng cần truy cập OpenAI ChatKit CDN.**.
5. Kiểm thử ứng dụng
Mở `/chatkit` trong trình duyệt và thử các truy vấn sau: `VITE_CHATKIT_API_DOMAIN_KEY`
Tìm kiếm nhân viên

### “Tôi mới đến đây

Có ai từng làm việc tại Microsoft chưa?” `http://localhost:3000` “Ai có kinh nghiệm với Azure Functions?”

**Tài nguyên học tập:**
- “Tạo lộ trình học Kubernetes”! “Tôi nên theo đuổi chứng chỉ nào về kiến trúc đám mây?”
- Hỗ trợ lập trình

**“Giúp tôi viết mã Python để kết nối với CosmosDB”:**
- “Chỉ tôi cách tạo Azure Function”
- Câu hỏi cần đến hai công cụ

**“Tôi sắp bắt đầu làm kỹ sư đám mây. Tôi nên kết nối với ai và nên học gì?”:**
- Cấu trúc dự án
- Tác tử và các công cụ

**Hosted agent là một:**
- tác tử đơn

## , được định nghĩa trong

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## và xử lý ba lĩnh vực làm quen. Thay vì điều phối các tác tử con riêng biệt, tác tử cung cấp từng khả năng dưới dạng công cụ

hoặc dựa trực tiếp vào mô hình **Khả năng** (`DevOnboardingAgent`Cách xử lý `hosted-agent/main.py`) Công cụ (Tìm kiếm và kết nối với nhân viên):

| File Search được lưu trữ trên Foundry, dùng vector store danh bạ nhân viên | Học tập và đào tạo | Máy chủ Microsoft Learn MCP |
|-----------|------------------|------|
| **công cụ MCP được lưu trữ** | Hỗ trợ lập trình | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Được xử lý trực tiếp bởi** | mô hình — không dùng công cụ bên ngoài (Tác tử được tạo bằng) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **và phục vụ trên cổng 8088 bằng** | . Bộ điều hợp của môi trường lưu trữ xử lý lịch sử Responses; mô hình bên trong `gpt-5.1` không lưu thêm một bản ghi hội thoại trùng lặp. | — |

Ghi chú thiết kế `Agent(client=client, ...)` Các bản nháp trước đây của bài học này dùng
`ResponsesHostServer(agent).run()`quy trình nhiều tác tử
Triage → tác tử chuyên môn

> **. Tác tử được phát hành là một tác tử đơn sử dụng công cụ, dễ triển khai và nắm bắt hơn cho hỏi đáp kiểu làm quen. Để xem ví dụ về điều phối nhiều tác tử và chuyển giao, hãy xem Bài 2 và Bài 3..** Kiểm tra nhanh Hosted Agent `HandoffBuilder` Cổng CI (Triển khai hosted agent “thành công” chỉ chứng minh mặt phẳng điều khiển đã chấp nhận)định nghĩa — điều đó không

## chứng minh rằng tác tử thực sự trả lời. Thiếu phần phụ thuộc, (định tuyến mô hình sai hoặc kết nối hết hạn có thể khiến tác tử báo trạng thái xanh nhưng im lặng.)

Bài học này cung cấp một
kiểm tra nhanh **nhẹ, đóng vai trò là cổng hậu triển khai nhanh chóng, ít tốn kém** . Kiểm tra này dùng
AI Smoke Test

GitHub Action để gửi POST các prompt đến điểm cuối **Responses** của tác tử Foundry
và xác nhận văn bản trả về. Chỉ trong vài giây, kiểm tra có thể phát hiện triển khai bị lỗi, thoái lui xác thực, [lệch prompt hệ thống và lỗi luồng hội thoại.](https://github.com/marketplace/actions/ai-smoke-test)
Kiểm tra nhanh **không** thay thế các đánh giá đầy đủ trong
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
Bài 3
— chúng bổ trợ cho nhau. Kiểm tra nhanh trả lời câu hỏi

> tác tử có thể truy cập được, có phản hồi và tuân theo các kỳ vọng cơ bản của prompt hay không **còn đánh giá trả lời câu hỏi** phản hồi tốt đến mức nào
> [. Chạy cổng kiểm tra ít tốn kém này sau mỗi lần triển khai.](../lesson-3-agent-evals/README.md) Nội dung được kiểm thử
> Danh mục nằm tại *"và kiểm tra ba lĩnh vực của tác tử, khả năng tuân thủ prompt và luồng hội thoại nhiều lượt:?"*;
> Kiểm thử *"Nội dung xác minh?"*. Tác tử trả lời bằng văn bản không rỗng và đúng chủ đề

### Lĩnh vực tìm kiếm tệp trả về phản hồi ổn định

phản hồi phụ thuộc vào dữ liệu [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
Lĩnh vực học tập nhắc lại chủ đề và tạo câu trả lời theo dạng lộ trình

| Lĩnh vực lập trình trả về câu trả lời Python có dạng mã | Phản hồi tránh các thuật ngữ cụ thể về công thức làm bánh; đây là phép kiểm tra đại diện, không phải đánh giá chất lượng |
|------|------------------|
| `reachability` | Trạng thái hội thoại được duy trì qua các lượt bằng |
| `employee-search` | Chạy trong CI `200` (Luồng xác thực khóa học Foundry) |
| `learning-path` | kiểm tra hành vi Python, bản dựng frontend, đóng gói triển khai và tài liệu mà không cần tài khoản Azure. Xem |
| `coding-assistance` | Xác thực các ví dụ |
| `prompt-adherence-offtopic` | để biết các lệnh chạy cục bộ. |
| `threading-turn-1/2` | Kiểm tra nhanh có kết nối Azure được thực hiện riêng: trong Actions, chọn `previous_response_id` |

### Xác thực khóa học Foundry → Chạy quy trình

trên [, chọn](../../../.github/workflows/smoke-test-hosted-agent.yml)
và trỏ tới một tác tử hiện có. Các prompt được gửi sẽ tính phí;
quy trình này không triển khai tài nguyên. [Hãy cấu hình các](../README.md#validate-the-samples) biến
và **bí mật
sau của repository cho tác vụ kiểm tra nhanh:** Loại `main`Tên `hosted` Giá trị
Biến

Biến **Tên tác tử đã triển khai** ví dụ **— phải khớp với bản triển khai của bạn** Bí mật

| Danh tính liên kết OIDC | Danh tính runner cần có vai trò | Foundry User |
|------|------|-------|
| tại phạm vi | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| dự án Foundry | `HOSTED_AGENT_NAME` | để chạy các thao tác Responses và conversation của ví dụ này. Trước đây vai trò này có tên là (Azure AI User `dev-onboarding` ID vai trò không thay đổi. Dùng ID vai trò trong thời gian chuyển đổi tên:) |
| Chạy cục bộ | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Bạn có thể chạy cùng danh mục trước khi đẩy mã. Lấy mã thông báo data-plane có phạm vi `azure/login` |

rồi trỏ runner tới bản triển khai của bạn: **Mã thoát:** tất cả đều đạt, **có xác nhận không đạt,** lỗi runner
danh mục không hợp lệ **mã thông báo**;
Nội dung được xác thực

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Đã kiểm tra ngày 10 tháng 12 năm 2026 trên một dự án Microsoft Foundry dùng một lần với bản triển khai

.
`https://ai.azure.com/` Bước

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Kết quả `0` chờ lập chỉ mục, sau đó tác tử trả lời các câu hỏi về danh bạ nhân viên `1` Chạy trực tiếp `2` Tác tử được lưu trữ chạy cục bộ: câu trả lời dựa trên danh bạ và câu trả lời về lập trình (Chạy trực tiếp / Triển khai mã nguồn theo Phương án A,).

## , hai lần gọi trong một phiên, trong đó lần sau nhớ lại lượt đầu tiên

Chạy trực tiếp với bản dựng cũ hơn của phần mở rộng `gpt-5.1` bản beta.22

| và chạy lại với | 1.40.2 cùng |
|------|--------|
| `setup_vector_store.py` Các trường hợp kiểm tra trong | với tác tử đã triển khai |
| Lần chạy đầu tiên đạt 6/7 vì tác tử trả lời một yêu cầu lạc đề. Chỉ dẫn về phạm vi trong | đã được siết chặt và lần chạy lại sau đó đạt 7/7 trên cả hai bộ công cụ |
| Backend ChatKit với tác tử đã triển khai: phản hồi dạng luồng, phát lại hội thoại sau khi khởi động lại `show`, `doctor`Chạy trực tiếp chỉ với bản dựng phần mở rộng cũ hơn. Frontend đã được build nhưng không được kiểm thử qua trình duyệt | Chạy trực tiếp; tác tử và các phiên bản của nó đã bị xóa `azure.ai.agents` Thao tác (Giá trị) Tác tử chờ lập chỉ mục rồi trả lời câu hỏi về danh bạ nhân viên `azd` Chạy trực tiếp `azure.ai.agents` 1.3.1 |
| Chạy trực tiếp `hosted-agent/tests/smoke-tests.json` Các lượt chạy trực tiếp với bản dựng phần mở rộng cũ hơn | và một lần nữa với `main.py` bản dựng phần mở rộng trước đó |
| Chạy trực tiếp; đã xóa tác tử và các phiên bản của tác tử | Chạy trực tiếp với bản dựng phần mở rộng cũ hơn mà thôi. Frontend đã được build, không chạy thử qua trình duyệt |
| `azd ai agent delete --force` | Chạy trực tiếp; tác tử và các phiên bản của nó đã bị xóa |
| Kiểm thử ngoại tuyến (`hosted-agent` 2, `chatkit-server` 4), xây dựng container và `/readiness` đầu dò | Kiểm thử và xây dựng container đều chạy thành công trên máy cục bộ; `/readiness` trả về HTTP 200 và kiểm tra tình trạng Docker đạt yêu cầu. Các bước này được cấu hình làm kiểm tra CI cho yêu cầu kéo; quy trình làm việc đã viết lại vẫn chưa chạy trên GitHub |

**Chưa chạy:** Tùy chọn B (`deploy.py` đẩy lên registry của riêng bạn và đăng ký image), tác vụ
kiểm tra nhanh thủ công của GitHub Actions và bản dựng container CI được GitHub lưu trữ.

## Khắc phục sự cố

### Tác tử không phản hồi
- Xác minh rằng tác tử được lưu trữ đã được triển khai và đang chạy trong Microsoft Foundry
- Kiểm tra để đảm bảo `HOSTED_AGENT_NAME` khớp với bản triển khai của bạn và một phiên bản phát hành đang ở trạng thái **hoạt động**

### Lỗi kho vector
- Đảm bảo rằng `VECTOR_STORE_ID` được thiết lập chính xác
- Xác minh rằng kho vector chứa dữ liệu nhân viên

### Lỗi xác thực
- Chạy `az login` để làm mới thông tin xác thực
- Đảm bảo bạn có quyền truy cập vào dự án Microsoft Foundry

## Tài nguyên

- [Tác tử được lưu trữ của Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Ví dụ tự lưu trữ OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [GitHub Action kiểm thử khói AI](https://github.com/marketplace/actions/ai-smoke-test)
- [Kiểm thử khói các tác tử Microsoft Foundry bằng GitHub Actions (bài viết blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Tổng quan về Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Tác tử prompt trong Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Sử dụng bộ harness Microsoft Copilot với tác tử prompt (bản xem trước)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Thông báo về bộ harness Microsoft Copilot và khả năng phục hồi của tác tử được lưu trữ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Tác tử được hỗ trợ bởi bộ harness Microsoft Copilot trong Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [So sánh tác tử khai báo và tác tử dùng công cụ tùy chỉnh cho Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Tích hợp Microsoft Agent Framework với Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kiểm soát truy cập dựa trên vai trò trong Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Các bước tiếp theo

Đối với một **tác tử kiểm thử chuyên dụng**, hãy chạy `azd ai agent show --output json` trong bản sao đã khởi tạo
và xác nhận tên trước khi chạy `azd ai agent delete --force`. Thao tác này sẽ xóa **tất cả các phiên bản**
và chấm dứt các phiên làm việc của tác tử. Xóa mọi cuộc trò chuyện kiểm thử, kho
vector **dành cho danh bạ nhân viên và tệp nguồn được tải lên riêng** chỉ khi bạn đã tạo chúng cho bài thực hành này.
Xóa mọi hình ảnh bạn đã tạo. Chỉ xóa một nhóm tài nguyên
dành riêng cho phòng thực hành sau khi xác nhận rằng nhóm đó không chứa dự án, mô hình hoặc dữ liệu dùng chung. Dừng các
máy chủ cục bộ và xóa `chatkit-server/chatkit_onboarding.db` nếu bạn không còn cần bản ghi hội thoại của nó.

Tác tử của bạn chạy trên cơ sở hạ tầng do Microsoft quản lý. Để đưa tác tử vào môi trường sản xuất doanh nghiệp —
kiểm soát nơi lưu trữ dữ liệu (chủ quyền dữ liệu, kết nối mạng riêng, sử dụng Azure của riêng bạn như
Cosmos DB / Storage / AI Search) và quản lý các công cụ của tác tử — hãy tiếp tục với
**[Bài 5: Tác tử được lưu trữ cho môi trường sản xuất](../lesson-5-hosted-agents-production/README.md)**, bài học này
giải thích sự khác biệt quan trọng giữa **Tác tử được lưu trữ** và **Máy chủ năng lực**.

Sau khi triển khai tác tử, bạn cũng có thể [lên lịch chạy tác tử bằng các quy trình tự động](../lesson-10-routines/README.md)
(bản xem trước) và [giám sát tác tử trong môi trường sản xuất](../lesson-12-production-monitoring/README.md).
Để chặn các thay đổi bằng kiểm thử khói và đánh giá, rồi phát hành phiên bản đã kiểm thử, hãy xem
[Bài 13: CI/CD cho tác tử](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->