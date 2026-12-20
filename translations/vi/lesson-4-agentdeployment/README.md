# Bài học 4: Triển khai tác tử với Microsoft Foundry Hosted Agents + ChatKit

Bài học này minh họa cách triển khai một tác tử sử dụng công cụ lên Microsoft Foundry dưới dạng hosted agent và tạo giao diện người dùng dựa trên ChatKit để tương tác với tác tử đó.

## Kiến trúc

Hosted agent là một **tác tử `DevOnboardingAgent`** (chạy trên `gpt-5.1`) có khả năng trả lời các câu hỏi về quy trình tiếp nhận nhân viên mới bằng hai công cụ được lưu trữ: một công cụ **File Search** trên kho vector danh bạ nhân viên và công cụ **Microsoft Learn MCP** . Giao diện người dùng React dùng ChatKit giao tiếp với phần phụ trợ FastAPI, gọi tác tử thông qua **Responses API**.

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

1. **Dự án Microsoft Foundry** trong khu vực hỗ trợ hosted agent và các công cụ bạn sử dụng
   (Ví dụ trong khóa học dùng North Central US; hãy kiểm tra [tính khả dụng hiện tại](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** đã xác thực (`az login`)
3. **Azure Developer CLI** (`azd`) cùng tiện ích mở rộng Microsoft Foundry để triển khai theo khuyến nghị
4. **Python 3.13** cho môi trường chạy hosted (ChatKit cũng hỗ trợ Python 3.12), và **Node.js 22.12+** cho Vite
5. Một `gpt-5.1` bản triển khai và kho vector danh bạ nhân viên **trong cùng dự án**. Hãy dùng [tập lệnh thiết lập kho vector của khóa học](../../../setup_vector_store.py) nếu cần.
6. Vai trò **Foundry Project Manager** để triển khai, cùng quyền truy cập mô hình và công cụ phù hợp cho danh tính của tác tử. Xem [quyền của hosted agent](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Bắt đầu nhanh

> **Tại sao dùng hosted agent?** Prompt agent cho phép Foundry chạy cấu hình gồm mô hình, chỉ dẫn
> và các công cụ được hỗ trợ; hosted agent chạy mã và framework của riêng bạn.
> Trong khóa học này, bạn toàn quyền kiểm soát việc điều phối Microsoft Agent Framework, các phần phụ thuộc và khả năng
> chuyển giao trong tương lai, còn Foundry quản lý dịch vụ lưu trữ.
> Phần triển khai bên dưới bắt đầu với một tác tử tiếp nhận nhân viên mới sử dụng một công cụ, chứ không phải quy trình
> nhiều tác tử đầy đủ từ Bài học 2–3.
> Hãy xem lại [Chọn loại tác tử trong Bài học 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> trước khi chọn môi trường chạy cho tình huống của riêng bạn.

### 1. Thiết lập biến môi trường

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Triển khai Hosted Agent

**Tùy chọn A: Triển khai mã nguồn bằng `azd` (được khuyến nghị; không cần Docker hay registry).** Bắt đầu tại
`lesson-4-agentdeployment`. Manifest sử dụng dự án và mô hình hiện có; đừng cấp phát
dự án mới chỉ để chạy mẫu này. Với `azd` 1.40.2 và `azure.ai.agents` 1.3.1
tiện ích mở rộng, bộ khung Python chạy không tương tác mặc định dùng triển khai mã nguồn. Ở đây, mẫu
đã chọn sẵn phương thức này: `codeConfiguration` chỉ định Python 3.13 và `main.py`. `azd deploy` tải lên
mã nguồn để xây dựng từ xa; phương thức này **không** xây dựng Dockerfile bên cạnh. Tệp
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) của dịch vụ loại trừ môi trường ảo, `.env` các tệp
và các tạo phẩm cục bộ khác khỏi gói tải lên. Việc triển khai và gọi dịch vụ có thể phát sinh chi phí.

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
đã khởi tạo đó. Dùng **ID tài nguyên** của dự án cho `--project-id`, không phải điểm cuối API HTTPS của dự án.
Bản triển khai đọc `azd` môi trường, **không phải** bài học của bạn `.env`. Foundry tự chèn `FOUNDRY_PROJECT_ENDPOINT`;
còn manifest cung cấp các giá trị mô hình và kho vector. Hãy chờ đến khi phiên bản của bạn báo
**đang hoạt động**, rồi đặt `HOSTED_AGENT_NAME` trong bài học `.env` thành **tên tác tử đã triển khai**
từ `show`. Dùng lại tên tác tử của người khác sẽ tạo ra một phiên bản của tác tử đó.
Để kiểm tra điểm cuối, các tệp phiên và nhật ký, xem [Vận hành hosted
agent đã triển khai](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Xem [dịch vụ lưu trữ với Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Tùy chọn B: Đăng ký container Linux của riêng bạn.** Dùng registry hiện có. Bạn cần quyền đẩy ảnh lên registry
và danh tính được quản lý của dự án Foundry cần có quyền **AcrPull** (hoặc **Container Registry Repository
Reader** trên registry bật ABAC). Xem [yêu cầu và quyền của container](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Đặt `IMAGE_URI` trong bài học `.env` thành máy chủ đăng nhập registry, kho lưu trữ và thẻ duy nhất.
Từ `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry tự động cấp phát từng phiên bản đã đăng ký. Tùy chọn [Bicep cho registry](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
chỉ tạo ACR và nhóm tài nguyên; không cấu hình Foundry hay gán vai trò registry.

### 3. Khởi chạy phần phụ trợ ChatKit

Trong một **cửa sổ terminal mới tại thư mục gốc của kho lưu trữ**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Máy chủ tải `../.env`. Truy cập `http://127.0.0.1:8001/health` để kiểm tra trạng thái sẵn sàng cục bộ
mà không gọi Foundry. Máy chủ dùng danh tính nhà phát triển của bạn và bản phát hành mặc định của tác tử được chỉ định
khi bạn gửi tin nhắn. ChatKit lưu bản ghi hội thoại cục bộ riêng trong SQLite và gửi các tin nhắn gần đây
cùng mỗi lượt hội thoại.

### 4. Khởi chạy giao diện người dùng ChatKit

Trong một **cửa sổ terminal khác tại thư mục gốc của kho lưu trữ**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Mở `http://localhost:3000`. Vite chuyển tiếp `/chatkit` tới `127.0.0.1:8001`; nếu bạn thay đổi cổng
của phần phụ trợ, hãy đặt `BACKEND_URL` khi khởi chạy Vite. Cả hai máy chủ đều là **bản demo cục bộ chỉ dành cho một người dùng**.
Phần phụ trợ chỉ chấp nhận các yêu cầu `/chatkit` từ đúng nguồn gốc của trình duyệt
`http://localhost:3000` có `application/json` kiểu nội dung. Các yêu cầu thiếu,
`null`, hoặc có Origin khác sẽ bị từ chối, kể cả lệnh gọi API từ dòng lệnh không có nguồn gốc.
Các bước kiểm tra yêu cầu từ trình duyệt này không phải là xác thực.
Không để người dùng khác truy cập proxy hoặc phần phụ trợ. Môi trường sản xuất cần xác thực, ngữ cảnh kho lưu trữ riêng cho từng người dùng, một
tuyến cùng nguồn gốc `/chatkit` và một `VITE_CHATKIT_API_DOMAIN_KEY`
được đăng ký tại thời điểm xây dựng giao diện người dùng. Trình duyệt cũng cần truy cập CDN OpenAI ChatKit.

### 5. Kiểm thử ứng dụng

Mở `http://localhost:3000` trong trình duyệt và thử các truy vấn sau:

**Tìm kiếm nhân viên:**
- "Tôi mới vào đây! Có ai từng làm việc tại Microsoft không?"
- "Ai có kinh nghiệm với Azure Functions?"

**Tài nguyên học tập:**
- "Tạo lộ trình học Kubernetes"
- "Tôi nên theo đuổi chứng chỉ nào về kiến trúc đám mây?"

**Trợ giúp lập trình:**
- "Giúp tôi viết mã Python để kết nối với CosmosDB"
- "Chỉ tôi cách tạo Azure Function"

**Câu hỏi liên quan đến hai công cụ:**
- "Tôi bắt đầu làm kỹ sư đám mây. Tôi nên kết nối với ai và nên học gì?"

## Cấu trúc dự án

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

## Tác tử và các công cụ của nó

Hosted agent là một **tác tử đơn** (`DevOnboardingAgent`, được định nghĩa trong `hosted-agent/main.py`) và xử lý ba lĩnh vực tiếp nhận nhân viên mới. Thay vì điều phối các tác tử con riêng biệt, nó cung cấp mỗi khả năng dưới dạng một công cụ (hoặc dựa trực tiếp vào mô hình):

| Khả năng | Cách xử lý | Công cụ |
|-----------|------------------|------|
| **Tìm kiếm và kết nối nhân viên** | File Search được lưu trữ trên Foundry, dùng kho vector danh bạ nhân viên | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Học tập và đào tạo** | Máy chủ Microsoft Learn MCP (công cụ MCP được lưu trữ) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Hỗ trợ lập trình** | Được xử lý trực tiếp bởi `gpt-5.1` mô hình — không cần công cụ bên ngoài | — |

Tác tử được tạo bằng `Agent(client=client, ...)` và phục vụ trên cổng 8088 với
`ResponsesHostServer(agent).run()`. Bộ điều hợp máy chủ xử lý lịch sử Responses; phần mô hình bên trong
máy khách cũng không lưu bản ghi hội thoại trùng lặp.

> **Ghi chú thiết kế.** Các bản nháp trước đây của bài học này dùng `HandoffBuilder` quy trình nhiều tác tử (Phân loại → tác tử chuyên môn). Tác tử được phát hành là một tác tử đơn sử dụng công cụ, giúp triển khai và lập luận đơn giản hơn cho các câu hỏi đáp về tiếp nhận nhân viên mới. Để xem ví dụ về điều phối nhiều tác tử và chuyển giao, hãy xem Bài học 2 và Bài học 3.

## Kiểm thử nhanh Hosted Agent (Cổng kiểm tra CI)

Triển khai hosted agent "thành công" chỉ chứng minh mặt phẳng điều khiển đã chấp nhận
định nghĩa — điều đó **không** chứng minh rằng tác tử thực sự trả lời được. Thiếu phần phụ thuộc,
định tuyến mô hình sai hoặc kết nối hết hạn có thể khiến tác tử hiển thị trạng thái xanh nhưng im lặng.

Bài học này cung cấp một **kiểm thử nhanh** đóng vai trò là cổng kiểm tra sau triển khai nhanh và ít tốn kém. Nó dùng
tác vụ GitHub [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
để gửi các prompt POST đến điểm cuối **Responses** của Foundry
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
và xác nhận văn bản được trả về. Nó phát hiện các bản triển khai bị lỗi, hồi quy xác thực,
lệch system prompt và lỗi luồng hội thoại chỉ trong vài giây.

> Kiểm thử nhanh **không phải** là phương án thay thế cho các bài đánh giá đầy đủ trong
> [Bài học 3](../lesson-3-agent-evals/README.md) — chúng bổ trợ cho nhau. Kiểm thử nhanh
> trả lời câu hỏi *"tác tử có truy cập được, có phản hồi và tuân theo các yêu cầu cơ bản của prompt hay không?"*;
> còn các bài đánh giá trả lời câu hỏi *"phản hồi tốt đến mức nào?"*. Chạy cổng kiểm tra ít tốn kém này sau mỗi lần triển khai.

### Các nội dung được kiểm thử

Danh mục nằm tại [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
và kiểm tra ba lĩnh vực của tác tử, cũng như mức độ tuân thủ prompt và luồng hội thoại nhiều lượt:

| Kiểm thử | Nội dung xác minh |
|------|------------------|
| `reachability` | Tác tử phản hồi bằng văn bản không rỗng, đúng chủ đề |
| `employee-search` | Lĩnh vực tìm kiếm tệp trả về phản hồi `200` (lành mạnh, phụ thuộc vào dữ liệu) |
| `learning-path` | Lĩnh vực học tập nhắc lại chủ đề và tạo câu trả lời theo dạng lộ trình |
| `coding-assistance` | Lĩnh vực lập trình trả về câu trả lời Python có cấu trúc giống mã |
| `prompt-adherence-offtopic` | Phản hồi tránh các thuật ngữ cụ thể về công thức làm bánh; đây là phép kiểm tra đại diện, không phải đánh giá chất lượng |
| `threading-turn-1/2` | Trạng thái hội thoại được giữ lại qua các lượt nhờ `previous_response_id` |

### Chạy trong CI

Quy trình [xác thực khóa học Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
kiểm tra hành vi Python, bản dựng giao diện người dùng, gói triển khai và tài liệu mà không cần tài khoản Azure
. Xem [Xác thực các mẫu](../README.md#validate-the-samples) để biết các lệnh chạy cục bộ.
Kiểm thử nhanh có kết nối Azure được thực hiện riêng: trong Actions, chọn **Xác thực khóa học Foundry → Chạy quy trình làm việc
quy trình làm việc** trên `main`, chọn `hosted` và trỏ tới một tác tử hiện có. Kiểm thử gửi các prompt có tính phí;
không triển khai tài nguyên.

Cấu hình các **biến** và **bí mật** của kho lưu trữ này cho tác vụ kiểm thử nhanh:

| Loại | Tên | Giá trị |
|------|------|-------|
| Biến | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Biến | `HOSTED_AGENT_NAME` | Tên tác tử đã triển khai (ví dụ: `dev-onboarding` — phải khớp với bản triển khai của bạn) |
| Bí mật | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Danh tính liên kết liên kết OIDC cho `azure/login` |

Danh tính của trình chạy cần có vai trò **Foundry User** tại phạm vi **dự án Foundry** cho các thao tác Responses và conversation của
mẫu này. Trước đây, vai trò này có tên là **Azure AI User**;
ID vai trò vẫn giữ nguyên. Dùng ID vai trò trong quá trình đổi tên:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Chạy cục bộ

Bạn có thể chạy cùng danh mục trước khi đẩy mã lên. Lấy mã thông báo mặt phẳng dữ liệu có phạm vi
`https://ai.azure.com/` và trỏ trình chạy tới bản triển khai của bạn:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Mã thoát: `0` tất cả đều đạt, `1` có xác nhận không đạt, `2` lỗi trình chạy (danh mục không hợp lệ / mã thông báo).

## Nội dung được xác thực

Đã kiểm tra vào ngày 10 tháng 12 năm 2026 trên một dự án Microsoft Foundry dùng thử với bản triển khai `gpt-5.1` .

| Bước | Kết quả |
|------|--------|
| `setup_vector_store.py` chờ lập chỉ mục, sau đó tác tử trả lời các câu hỏi về danh bạ nhân viên | Chạy trực tiếp |
| Chạy hosted agent cục bộ: câu trả lời về danh bạ có căn cứ và câu trả lời lập trình | Chạy trực tiếp |
| Triển khai mã nguồn Tùy chọn A, `show`, `doctor`, hai lần gọi trong một phiên để nhớ lại lượt đầu tiên | Chạy trực tiếp với bản dựng trước đó của `azure.ai.agents` tiện ích mở rộng (beta.22) và một lần nữa với `azd` 1.40.2 và `azure.ai.agents` 1.3.1 |
| Các trường hợp kiểm thử trong `hosted-agent/tests/smoke-tests.json` trên tác tử đã triển khai | Lần chạy đầu tiên đạt 6 trên 7 vì tác tử trả lời một yêu cầu lạc đề. Các chỉ dẫn về phạm vi trong `main.py` đã được siết chặt và lần chạy lại sau đó đạt 7 trên 7 trên cả hai bộ công cụ |
| Backend ChatKit chạy với agent đã triển khai: phản hồi dạng luồng, phát lại cuộc trò chuyện sau khi khởi động lại | Chỉ chạy trực tiếp với bản dựng tiện ích mở rộng trước đó. Frontend đã được dựng nhưng chưa chạy qua trình duyệt |
| `azd ai agent delete --force` | Chạy trực tiếp; agent và các phiên bản của agent đã bị xóa |
| Kiểm thử ngoại tuyến (`hosted-agent` 2, `chatkit-server` 4), bản dựng container và `/readiness` kiểm tra | Kiểm thử và bản dựng container chạy thành công trên máy cục bộ; `/readiness` trả về HTTP 200 và kiểm tra tình trạng Docker thành công. Đây là các bước kiểm tra CI được cấu hình cho pull request; quy trình làm việc đã viết lại vẫn chưa chạy trên GitHub |

**Chưa chạy:** Phương án B (`deploy.py` đẩy lên registry của riêng bạn và đăng ký image), công việc
kiểm tra smoke thủ công trên GitHub Actions và bản dựng container CI do GitHub lưu trữ.

## Khắc phục sự cố

### Agent không phản hồi
- Xác minh agent được lưu trữ đã được triển khai và đang chạy trong Microsoft Foundry
- Kiểm tra để đảm bảo `HOSTED_AGENT_NAME` khớp với triển khai của bạn và phiên bản phát hành được **kích hoạt**

### Lỗi vector store
- Đảm bảo `VECTOR_STORE_ID` được thiết lập chính xác
- Xác minh vector store chứa dữ liệu nhân viên

### Lỗi xác thực
- Chạy `az login` để làm mới thông tin xác thực
- Đảm bảo bạn có quyền truy cập vào dự án Microsoft Foundry

## Tài nguyên

- [Agent được lưu trữ trên Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Ví dụ tự lưu trữ OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [GitHub Action kiểm tra smoke AI](https://github.com/marketplace/actions/ai-smoke-test)
- [Kiểm tra smoke các agent Microsoft Foundry bằng GitHub Actions (bài blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Tổng quan về Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agent prompt trong Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Sử dụng bộ khung Microsoft Copilot với agent prompt (bản xem trước)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Thông báo về bộ khung Microsoft Copilot và khả năng phục hồi của agent được lưu trữ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agent được hỗ trợ bởi bộ khung Microsoft Copilot trong Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [So sánh agent khai báo và agent có công cụ tùy chỉnh cho Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Tích hợp Microsoft Agent Framework với Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kiểm soát truy cập dựa trên vai trò trong Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Các bước tiếp theo

Đối với một **agent kiểm thử chuyên dụng**, hãy chạy `azd ai agent show --output json` trong bản sao đã khởi tạo
và xác nhận tên trước khi chạy `azd ai agent delete --force`. Thao tác này sẽ xóa **tất cả các phiên bản**
và chấm dứt các phiên của agent. Xóa mọi cuộc trò chuyện kiểm thử, employee-directory
vector store **và tệp nguồn được tải lên riêng** chỉ khi bạn tạo chúng cho bài thực hành này.
Xóa mọi image bạn đã tạo. Chỉ xóa
nhóm tài nguyên phòng thực hành chuyên dụng sau khi xác nhận nhóm không chứa dự án, mô hình hoặc dữ liệu dùng chung nào. Dừng các máy chủ cục bộ và xóa
cục bộ và xóa `chatkit-server/chatkit_onboarding.db` nếu bạn không còn cần bản ghi hội thoại của nó.

Agent của bạn chạy trên cơ sở hạ tầng do Microsoft quản lý. Để đưa agent vào môi trường sản xuất doanh nghiệp —
kiểm soát nơi lưu trữ dữ liệu (chủ quyền dữ liệu, mạng riêng, Azure của riêng bạn
Cosmos DB / Storage / AI Search) và quản lý các công cụ của agent — hãy tiếp tục đến
**[Bài 5: Agent được lưu trữ trong môi trường sản xuất](../lesson-5-hosted-agents-production/README.md)**, nội dung này
giải thích sự khác biệt quan trọng giữa **Hosted Agents** và **Capability Hosts**.

Sau khi triển khai agent, bạn cũng có thể [chạy agent theo lịch bằng routines](../lesson-10-routines/README.md)
(bản xem trước) và [giám sát agent trong môi trường sản xuất](../lesson-12-production-monitoring/README.md).
Để kiểm soát các thay đổi bằng kiểm thử smoke và đánh giá, sau đó đưa phiên bản đã kiểm thử vào sử dụng, hãy xem
[Bài 13: CI/CD cho Agent](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->