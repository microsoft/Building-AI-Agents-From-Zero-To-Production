# Xây dựng AI Agent từ con số không đến môi trường sản xuất

![Xây dựng AI Agent từ con số không đến môi trường sản xuất](../../translated_images/vi/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Hỗ trợ đa ngôn ngữ

#### Bản dịch được duy trì bằng [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Tiếng Ả Rập](../ar/README.md) | [Tiếng Bengal](../bn/README.md) | [Tiếng Bulgaria](../bg/README.md) | [Tiếng Miến Điện (Myanmar)](../my/README.md) | [Tiếng Trung (Giản thể)](../zh-CN/README.md) | [Tiếng Trung (Phồn thể, Hồng Kông)](../zh-HK/README.md) | [Tiếng Trung (Phồn thể, Ma Cao)](../zh-MO/README.md) | [Tiếng Trung (Phồn thể, Đài Loan)](../zh-TW/README.md) | [Tiếng Croatia](../hr/README.md) | [Tiếng Séc](../cs/README.md) | [Tiếng Đan Mạch](../da/README.md) | [Tiếng Hà Lan](../nl/README.md) | [Tiếng Estonia](../et/README.md) | [Tiếng Phần Lan](../fi/README.md) | [Tiếng Pháp](../fr/README.md) | [Tiếng Đức](../de/README.md) | [Tiếng Hy Lạp](../el/README.md) | [Tiếng Do Thái](../he/README.md) | [Tiếng Hindi](../hi/README.md) | [Tiếng Hungary](../hu/README.md) | [Tiếng Indonesia](../id/README.md) | [Tiếng Ý](../it/README.md) | [Tiếng Nhật](../ja/README.md) | [Tiếng Kannada](../kn/README.md) | [Tiếng Khmer](../km/README.md) | [Tiếng Hàn](../ko/README.md) | [Tiếng Lithuania](../lt/README.md) | [Tiếng Mã Lai](../ms/README.md) | [Tiếng Malayalam](../ml/README.md) | [Tiếng Marathi](../mr/README.md) | [Tiếng Nepal](../ne/README.md) | [Tiếng Pidgin Nigeria](../pcm/README.md) | [Tiếng Na Uy](../no/README.md) | [Tiếng Ba Tư (Farsi)](../fa/README.md) | [Tiếng Ba Lan](../pl/README.md) | [Tiếng Bồ Đào Nha (Brazil)](../pt-BR/README.md) | [Tiếng Bồ Đào Nha (Bồ Đào Nha)](../pt-PT/README.md) | [Tiếng Punjab (Gurmukhi)](../pa/README.md) | [Tiếng Romania](../ro/README.md) | [Tiếng Nga](../ru/README.md) | [Tiếng Serbia (Chữ Kirin)](../sr/README.md) | [Tiếng Slovakia](../sk/README.md) | [Tiếng Slovenia](../sl/README.md) | [Tiếng Tây Ban Nha](../es/README.md) | [Tiếng Swahili](../sw/README.md) | [Tiếng Thụy Điển](../sv/README.md) | [Tiếng Tagalog (Tiếng Filipino)](../tl/README.md) | [Tiếng Tamil](../ta/README.md) | [Tiếng Telugu](../te/README.md) | [Tiếng Thái](../th/README.md) | [Tiếng Thổ Nhĩ Kỳ](../tr/README.md) | [Tiếng Ukraina](../uk/README.md) | [Tiếng Urdu](../ur/README.md) | [Tiếng Việt](./README.md)

> **Ưu tiên sao chép về máy cục bộ?**
>
> Kho lưu trữ này bao gồm bản dịch sang hơn 50 ngôn ngữ, làm tăng đáng kể dung lượng tải xuống. Để sao chép mà không có bản dịch, hãy dùng sparse checkout:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> Cách này cung cấp mọi thứ bạn cần để hoàn thành khóa học với tốc độ tải xuống nhanh hơn nhiều.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Khóa học hướng dẫn các kiến thức cơ bản về vòng đời phát triển AI Agent

[![Giấy phép GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Người đóng góp trên GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Vấn đề GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Yêu cầu kéo GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Hoan nghênh PR](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 Bắt đầu

Khóa học này gồm các bài học về kiến thức cơ bản để xây dựng và triển khai AI Agent.

Mỗi bài học được xây dựng dựa trên bài trước đó, vì vậy chúng tôi khuyên bạn nên bắt đầu từ đầu và học lần lượt đến cuối.

Nếu muốn tìm hiểu thêm về các chủ đề AI Agent, bạn có thể xem [Khóa học AI Agents For Beginners](https://aka.ms/ai-agents-beginners).

### Gặp gỡ những người học khác và được giải đáp thắc mắc

Nếu gặp khó khăn hoặc có câu hỏi về việc xây dựng AI Agent, hãy tham gia Kênh Discord dành riêng cho khóa học tại [Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### Bạn cần gì

Bài 1 và 5 tập trung vào các quyết định về thiết kế và môi trường sản xuất. Các bài học khác có các mẫu có thể chạy được. Bạn có thể [tạo fork của kho lưu trữ này](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) để tạo bản sao của riêng mình.

Hiện khóa học này sử dụng những công cụ sau:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — một dự án có triển khai **dòng GPT-5** mô hình (ví dụ `gpt-5.1`). Đừng **sử dụng** các mô hình GPT-4o đã ngừng hoạt động / và GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — đăng nhập bằng `az login` trước khi chạy bất kỳ mẫu nào
- **Python 3.12 trở lên**

Vui lòng đảm bảo bạn có quyền truy cập vào các dịch vụ này trước khi bắt đầu.

**Vòng đời mô hình:** Các mô hình Foundry ngừng hoạt động theo lịch đã công bố. Tính đến ngày 10 tháng 12 năm 2026, Microsoft Learn cho biết `gpt-5-codex` (mô hình của tác tử lập trình) sẽ ngừng hoạt động vào ngày **17 tháng 3 năm 2027** và `gpt-5.1` vào ngày **13 tháng 7 năm 2027**; các mô hình GPT-5 và GPT-6 mới hơn đã được cung cấp rộng rãi. Hầu hết các mẫu tác tử văn bản đọc tên triển khai từ một biến môi trường như `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` hoặc `MODEL_DEPLOYMENT`; một số yêu cầu biến này, trong khi những mẫu khác có giá trị mặc định. Để chuyển sang mô hình mới hơn, hãy triển khai mô hình đó rồi thay đổi biến của mẫu hoặc cấu hình tác tử đã lưu. Một vài tệp kê khai đặt trực tiếp mô hình, bao gồm cả `azure.yaml`của Bài 8. Hãy kiểm tra [lịch ngừng hoạt động của mô hình](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) trước khi bắt đầu. Một lượt kiểm tra CI hằng tuần sẽ cảnh báo khi một mô hình được nhắc đến trong khóa học sắp ngừng hoạt động.

### Phát triển trong Container

Cấu hình [devcontainer](../../.devcontainer/devcontainer.json) cung cấp Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI cùng các tiện ích mở rộng Python và Bicep
cho VS Code. Cấu hình này cũng hoạt động trong GitHub Codespaces.

1. Để phát triển trên máy cục bộ, hãy cài đặt Docker Desktop (hoặc một môi trường chạy tương thích với Docker khác) và tiện ích mở rộng **Dev Containers** của VS Code, sau đó khởi động Docker.
2. Mở kho lưu trữ này trong VS Code và chạy **Dev Containers: Reopen in Container** từ Command Palette, hoặc tạo Codespace cho kho lưu trữ.
3. Chờ quá trình thiết lập cài đặt các yêu cầu Python ở thư mục gốc vào `/home/vscode/.venvs/course`, được tự động chọn cho Python và các terminal mới. Không kích hoạt môi trường ảo được tạo trên hệ điều hành của máy chủ.
4. Tạo tệp gốc `.env` từ [`.env.example`](../../.env.example), giữ nguyên mọi giá trị hiện có và điền thông tin dự án Microsoft Foundry cùng các cài đặt mô hình của bạn.
5. Trong terminal của container, đăng nhập bằng `az login --use-device-code`. Đối với các bài học triển khai, hãy chạy thêm `azd auth login --use-device-code`.

Làm theo hướng dẫn của bài học để chạy các mẫu. Các cổng DevUI **8090-8096**, cổng A2A
cổng máy chủ **9000**, và các cổng ChatKit **3000** và **8001** được tự động chuyển tiếp.
Không có tác tử nào được khởi chạy và không có tài nguyên Azure nào được cấp phát trong quá trình thiết lập container.

Bài 4 có thêm các phần phụ thuộc cho backend, tác tử được lưu trữ và frontend. Hãy làm theo
[hướng dẫn thiết lập](./lesson-4-agentdeployment/README.md)của bài, đồng thời dùng các môi trường ảo riêng
cho từng thành phần Python để mỗi thành phần sử dụng bộ yêu cầu riêng.
Cài đặt các gói frontend bằng `npm ci`
từ thư mục frontend của bài.

Python 3.12 của dev container có thể chạy các mẫu trong khóa học và ChatKit. Đối với
bản thân môi trường chạy được lưu trữ, hãy dùng Dockerfile Python 3.13 của môi trường đó hoặc `azd` mã nguồn
triển khai của bài học; cả hai đều chọn môi trường chạy độc lập với dev container.

Khi sử dụng GitHub Codespaces chạy trên trình duyệt, hãy khởi động frontend từ thư mục đó
và chỉ định rõ hostname được chuyển tiếp của nó bằng cách chạy
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Container có thể truy cập Docker daemon trên máy chủ để tạo các image cho Bài 4. Chỉ mở
các kho lưu trữ đáng tin cậy trong container, vì quyền truy cập Docker cho phép kiểm soát Docker daemon trên máy chủ.
Thông tin xác thực Azure không được gắn từ máy chủ vào container; hãy đăng nhập lại bên trong container
sau khi dựng lại. Các tệp `.env` hiện có sẽ không bao giờ bị quá trình thiết lập container ghi đè.

> **💰 Chi phí và dọn dẹp.** Các bài học thực hành tạo ra tài nguyên Azure thực tế — một dự án
> Microsoft Foundry, một triển khai mô hình, một kho vector và (trong các Bài 4–6) các tác tử và hộp công cụ được lưu trữ.
> Những tài nguyên này có thể phát sinh chi phí trong thời gian tồn tại. Khi hoàn thành một bài học — hoặc toàn bộ khóa học — hãy xóa
> các tài nguyên bạn không còn cần. Cách đơn giản nhất là đặt mọi thứ trong một nhóm tài nguyên riêng
> và xóa toàn bộ nhóm khi hoàn tất:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Bạn cũng có thể xóa từng tác tử, kho vector và hộp công cụ riêng lẻ từ cổng thông tin Foundry.

> **Lưu ý về mô hình.** Khóa học này cung cấp tất cả mô hình thông qua **Microsoft Foundry**. Khóa học **không**
> sử dụng *GitHub Models*, đã ngừng hoạt động vào ngày **30 tháng 7 năm 2026** — Microsoft Foundry là con đường
> di chuyển chính thức. Nếu bạn có mã cũ gọi GitHub Models, hãy chuyển mã sang một triển khai mô hình Foundry
> thay thế.

Hãy bắt đầu với [Chọn loại tác tử](./lesson-1-agent-design/README.md#choosing-an-agent-type)
để so sánh tác tử prompt và tác tử được lưu trữ của Foundry, bộ điều phối Microsoft Copilot **(bản xem trước)** trong
Foundry và các tác tử Microsoft 365 Copilot. Khóa học giữ
logic của Developer Onboarding Agent trong mã của bạn, trong khi Foundry quản lý việc lưu trữ trong môi trường sản xuất.

Để thấy sự khác biệt trong mã, hãy chạy [phòng thực hành về tác tử prompt đã lưu và bộ điều phối được quản lý](./lesson-2-agent-development/saved-agents/README.md). Tác tử prompt mặc định trả về danh sách kiểm tra onboarding. Ví dụ về bộ điều phối lưu danh sách đó vào không gian làm việc hội thoại và đọc lại ở lượt tiếp theo. Hãy dùng [Bài 4](./lesson-4-agentdeployment/README.md) thay vào đó khi bạn cần Foundry chạy quy trình Python của riêng mình. Hãy kiểm tra [bảng khả dụng của Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) trước khi chọn mô hình, công cụ hoặc môi trường chạy bản xem trước.

## 🗃️ Các bài học

| **Bài học**         | **Mô tả**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Thiết kế tác tử](./lesson-1-agent-design/README.md)       | Giới thiệu về trường hợp sử dụng tác tử “Developer Onboarding” và cách thiết kế tác tử hiệu quả  |
| [Phát triển tác tử](./lesson-2-agent-development/README.md)  | Sử dụng Microsoft Agent Framework (MAF), xây dựng một nhóm tác tử chuyên biệt để hỗ trợ các nhà phát triển mới làm quen.       |
| [Đánh giá tác tử](./lesson-3-agent-evals/README.md)  | Sử dụng Microsoft Foundry để tìm hiểu hiệu quả hoạt động của AI Agent và cách cải thiện chúng. |
| [Triển khai tác tử](./lesson-4-agentdeployment/README.md)   | Sử dụng tác tử được lưu trữ trên Microsoft Foundry và OpenAI ChatKit để tìm hiểu cách triển khai AI Agent vào môi trường sản xuất.       |
| [Tác tử được lưu trữ trong môi trường sản xuất](./lesson-5-hosted-agents-production/README.md)   | Đưa một tác tử được lưu trữ vào môi trường sản xuất doanh nghiệp: Tác tử được lưu trữ so với máy chủ năng lực, sử dụng bộ nhớ lưu trữ của riêng bạn, bộ nhớ và quản trị.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Định nghĩa công cụ một lần và quản lý tập trung: xây dựng hộp công cụ, sử dụng hộp công cụ từ tác tử thông qua một điểm cuối MCP và tạo phiên bản công cụ an toàn.       |
| [Đa tác tử & A2A](./lesson-7-multi-agent-a2a/README.md)   | Kết hợp các tác tử thành dịch vụ được kết nối mạng: cung cấp một tác tử qua giao thức Agent-to-Agent mở (A2A) và sử dụng tác tử từ xa như một tác tử ngang hàng.       |
| [Tác tử được lưu trữ trên AKS của riêng bạn (Bản xem trước)](./lesson-8-hosted-agents-on-aks/README.md)   | Chạy một tác tử được lưu trữ trên cụm Kubernetes do bạn vận hành: tự mang AKS của mình, mô hình vận hành dùng chung, kiểm tra sơ bộ cụm và hướng dẫn triển khai.       |
| [Agent Optimizer (Bản xem trước)](./lesson-9-agent-optimizer/README.md)   | Cải thiện một tác tử bằng vòng lặp dựa trên đánh giá: chấm điểm đường cơ sở, để Agent Optimizer đề xuất các ứng viên, sau đó xem xét và áp dụng ứng viên tốt nhất.       |
| [Quy trình định kỳ (Bản xem trước)](./lesson-10-routines/README.md)   | Chạy tác tử theo lịch hoặc để phản hồi một sự kiện, đọc lịch sử lượt chạy và xóa quy trình định kỳ để chúng ngừng tiêu tốn token.       |
| [Tác tử giọng nói](./lesson-11-voice-agents/README.md)   | Tạo giọng nói cho tác tử: tạo tác tử giọng nói được quản lý, trò chuyện với tác tử từ Python mà không cần micrô, đồng thời tìm hiểu luồng sự kiện, độ trễ và bảo mật.       |
| [Giám sát môi trường production](./lesson-12-production-monitoring/README.md)   | Vận hành tác tử sau khi ra mắt: gửi dấu vết đến Application Insights, truy vấn bằng KQL và chấm điểm lưu lượng trực tiếp bằng đánh giá liên tục (bản xem trước).       |
| [CI/CD cho tác tử](./lesson-13-agent-cicd/README.md)   | Ngăn tác tử bị thoái lui: chạy đánh giá và kiểm thử nhanh trong GitHub Actions, sau đó đưa phiên bản đã kiểm thử lên production.       |
| [Bộ nhớ và kỹ năng (Bản xem trước)](./lesson-14-memory-and-skills/README.md)   | Cung cấp cho tác tử bộ nhớ dài hạn xuyên suốt các cuộc hội thoại và đóng gói các kỹ năng có thể tái sử dụng, có phiên bản để gắn vào tác tử.       |


## Xác thực các ví dụ

Quy trình [xác thực khóa học](../../.github/workflows/smoke-test-hosted-agent.yml) chạy khi có yêu cầu kéo, khi đẩy mã lên `main`, và hằng tuần. Lần chạy hằng tuần phát hiện các thay đổi bên ngoài kho lưu trữ này, bao gồm phần phụ thuộc, các bản phát hành mới của tiện ích mở rộng azd hoặc Foundry và tài liệu đã được chuyển vị trí. Các tác vụ này cần truy cập mạng để cài đặt gói, nhưng **không cần tài khoản Azure, triển khai mô hình, PAT hay `.env`**.

| Kiểm tra | Tái tạo cục bộ |
| --- | --- |
| Hành vi của ví dụ Python và tính tương thích của SDK | Sử dụng một **môi trường ảo riêng biệt** tại thư mục gốc của kho lưu trữ (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, khớp với môi trường chạy của nó), và `lesson-4-agentdeployment/chatkit-server` (3.12). Trong mỗi môi trường, chạy `python -m pip install -r requirements.txt`, `python -m pip check`, sau đó `python -m unittest discover -v -s tests`. |
| Các quy ước của kho lưu trữ | Là một phần của bộ kiểm thử ở thư mục gốc (`tests/test_repository_contracts.py`). Quy trình này báo lỗi khi một định nghĩa azd trỏ đến điểm vào, Dockerfile hoặc thư mục dự án không tồn tại, đọc một biến chưa được tài liệu hóa hoặc có bộ kiểm thử mà CI không chạy. Quy trình cũng quét mã nguồn để tìm các mô hình đã ngừng sử dụng, client cũ và mã định danh hoặc bí mật đang hoạt động. |
| Giao diện ChatKit | Từ `lesson-4-agentdeployment/chatkit-server/frontend`, chạy `npm ci` và `npm run build` với Node.js 22. |
| Đóng gói để triển khai | CI biên dịch Bicep registry tùy chọn, dựng các ảnh Docker cho tác tử được lưu trữ ở Bài 4 và tác tử AKS ở Bài 8 từ các phần phụ thuộc đã ghim phiên bản, đồng thời kiểm tra `/readiness` trong từng bài. Quy trình chạy `azd ai agent doctor --local-only` với một điểm cuối kiểm thử không thể định tuyến trong mỗi `azure.yaml` của khóa học (bộ kiểm thử được lưu trữ, quản lý và [được lưu trữ trên AKS](./lesson-8-hosted-agents-on-aks/README.md) hiện nay). Các yêu cầu kéo sử dụng phiên bản azd và tiện ích mở rộng đã ghim (`.github/azd-extensions.txt`); lần chạy hằng tuần cũng cài đặt phiên bản mới nhất bằng `azd ext install microsoft.foundry`. Quy trình này không triển khai tác tử. |
| Cú pháp quy trình | CI chạy actionlint trên quy trình của khóa học và các mẫu triển khai, đánh giá của Bài 13. Để chạy cục bộ, hãy dùng `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Các lệnh azd được tài liệu hóa | `python .github/scripts/check_azd_docs.py` kiểm tra các ví dụ Markdown và các khối GitHub Actions `run:` và báo lỗi khi một `azd` lệnh, lệnh con hoặc cờ không có trong CLI đã cài đặt. Hãy chạy sau khi cài đặt các tiện ích mở rộng được liệt kê trong `.github/azd-extensions.txt`; không cần đăng nhập. |
| Vòng đời mô hình | Trong lần chạy hằng tuần, `python .github/scripts/check_model_lifecycle.py` đối chiếu từng mô hình được nhắc đến trong mã nguồn với [lịch ngừng hỗ trợ của Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Quy trình cảnh báo trước 180 ngày và báo lỗi trước 60 ngày. |
| Tài liệu và cú pháp | CI biên dịch các tệp Python được theo dõi và kiểm tra đường dẫn cục bộ, liên kết neo và liên kết công khai trong Markdown nguồn. Không chỉnh sửa các bản dịch được tạo tự động. |

**Những gì cần Azure:** các kiểm tra cục bộ không thể xác định liệu một mô hình có sẵn trong khu vực của bạn, một danh tính có thể đọc dữ liệu của bạn hay tác tử có đưa ra câu trả lời hữu ích hay không. Để kiểm thử nhanh một bản triển khai **hiện có** , hãy chạy **Xác thực khóa học Foundry → Chạy quy trình làm việc** trên `main`. Chọn `hosted`, `prompt`, hoặc `harness` và cung cấp tên tác tử tương ứng. Lời nhắc/trong bước kiểm tra harness sẽ xác minh môi trường chạy đã lưu, gửi lời nhắc qua điểm cuối Responses dành riêng cho tác tử, yêu cầu văn bản hoàn tất và không rỗng, rồi dọn dẹp cuộc hội thoại. Bước kiểm tra tác tử được lưu trữ sử dụng [các trường hợp kiểm thử nhanh của Bài 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Cả hai tác vụ đều không triển khai tác tử.

Đặt cấu hình biến của kho lưu trữ `FOUNDRY_PROJECT_ENDPOINT`, và các bí mật `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` và `AZURE_SUBSCRIPTION_ID` cho một [danh tính GitHub liên kết bằng OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) có quyền truy cập **Foundry User** vào dự án kiểm thử. Các lệnh gọi mô hình và công cụ có thể phát sinh phí. Hãy dùng [Bài 3](./lesson-3-agent-evals/README.md) để đánh giá chất lượng; kiểm thử nhanh thành công không đồng nghĩa với điểm chất lượng tốt.

## 🎒 Các khóa học khác

Nhóm chúng tôi xây dựng các khóa học khác! Khám phá:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j dành cho người mới bắt đầu](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js dành cho người mới bắt đầu](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain dành cho người mới bắt đầu](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Tác tử
[![AZD dành cho người mới bắt đầu](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI biên dành cho người mới bắt đầu](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP dành cho người mới bắt đầu](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Tác tử AI dành cho người mới bắt đầu](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Loạt bài AI tạo sinh
[![AI tạo sinh dành cho người mới bắt đầu](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI tạo sinh (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![AI tạo sinh (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![AI tạo sinh (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Kiến thức nền tảng
[![Học máy dành cho người mới bắt đầu](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Khoa học dữ liệu dành cho người mới bắt đầu](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI dành cho người mới bắt đầu](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![An ninh mạng dành cho người mới bắt đầu](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Phát triển web dành cho người mới bắt đầu](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT dành cho người mới bắt đầu](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Phát triển XR dành cho người mới bắt đầu](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Loạt bài Copilot
[![Copilot hỗ trợ lập trình AI theo cặp](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot dành cho C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Cuộc phiêu lưu cùng Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Đóng góp

Dự án này hoan nghênh các đóng góp và đề xuất. Hầu hết các đóng góp đều yêu cầu bạn đồng ý với một
Thỏa thuận cấp phép đóng góp (CLA) tuyên bố rằng bạn có quyền và thực sự cấp cho chúng tôi
quyền sử dụng đóng góp của bạn. Để biết chi tiết, hãy truy cập <https://cla.opensource.microsoft.com>.

Khi bạn gửi yêu cầu kéo, bot CLA sẽ tự động xác định xem bạn có cần cung cấp
CLA hay không và thêm thông tin phù hợp vào PR (ví dụ: kiểm tra trạng thái, bình luận). Chỉ cần làm theo hướng dẫn
do bot cung cấp. Bạn chỉ cần thực hiện việc này một lần cho tất cả các kho lưu trữ sử dụng CLA của chúng tôi.

Dự án này đã áp dụng [Quy tắc ứng xử nguồn mở của Microsoft](https://opensource.microsoft.com/codeofconduct/).
Để biết thêm thông tin, hãy xem [Câu hỏi thường gặp về Quy tắc ứng xử](https://opensource.microsoft.com/codeofconduct/faq/) hoặc
liên hệ [opencode@microsoft.com](mailto:opencode@microsoft.com) nếu có thêm câu hỏi hoặc nhận xét.

## Nhãn hiệu

Dự án này có thể chứa nhãn hiệu hoặc biểu trưng của các dự án, sản phẩm hoặc dịch vụ. Việc sử dụng nhãn hiệu hoặc biểu trưng của Microsoft được cho phép
phải tuân thủ
[Hướng dẫn về nhãn hiệu và thương hiệu của Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Việc sử dụng nhãn hiệu hoặc biểu trưng của Microsoft trong các phiên bản đã chỉnh sửa của dự án này không được gây nhầm lẫn hoặc ngụ ý rằng Microsoft tài trợ cho dự án.
Mọi hoạt động sử dụng nhãn hiệu hoặc biểu trưng của bên thứ ba đều phải tuân thủ chính sách của bên thứ ba đó.

## Nhận trợ giúp

Nếu bạn gặp khó khăn hoặc có câu hỏi về việc xây dựng ứng dụng AI, hãy tham gia:

[Discord Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

Nếu bạn có ý kiến phản hồi về sản phẩm hoặc gặp lỗi trong quá trình xây dựng, hãy truy cập:

[![Diễn đàn nhà phát triển Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->