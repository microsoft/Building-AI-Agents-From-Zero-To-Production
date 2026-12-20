# Nhật ký thay đổi

Tất cả thay đổi đáng chú ý đối với **Xây dựng tác nhân AI từ con số không đến môi trường sản xuất** đều được ghi lại tại đây.

Định dạng này dựa trên [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Khóa học này là chương trình học luôn được cập nhật chứ không phải gói phần mềm có phiên bản, vì vậy các mục được nhóm
theo ngày triển khai một nhóm thay đổi thay vì theo số phiên bản ngữ nghĩa.

## Ngày 11 tháng 12 năm 2026

- Làm mới ảnh nền dev-container công khai thành
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, đồng thời giữ nguyên
  môi trường chạy Python 3.12 của khóa học và ghim rõ ràng phiên bản chính của ảnh.
- Bổ sung kiểm thử CI để dựng toàn bộ dev container, chạy lệnh thiết lập,
  kiểm tra các phần phụ thuộc và chạy bộ kiểm thử ở thư mục gốc với tư cách `vscode` người dùng.
  Kiểm thử hợp đồng ngoại tuyến ngăn việc cập nhật ảnh âm thầm thay đổi Python
  mà không cập nhật ma trận CI của khóa học.

## Ngày 10 tháng 12 năm 2026

- Bổ sung [Bài 8: Tác nhân được lưu trữ trên cụm AKS của riêng bạn](./lesson-8-hosted-agents-on-aks/README.md)
  cho **tùy chọn xem trước** mang AKS của riêng bạn. Nội dung trình bày khi nào nên chọn tùy chọn này, mô hình vận hành và danh tính dùng chung,
  các giới hạn của bản xem trước (bao gồm việc không triển khai mã nguồn, do đó cần có
  ảnh container), mạng và quyền, cùng hướng dẫn triển khai, gọi và giám sát
  từng bước. Nội dung có một tác nhân mẫu dựa trên container với một `azure.yaml` sử dụng
  `agentHosting`, cùng một công cụ ngoại tuyến `aks_preflight.py` để kiểm tra cụm AKS theo các
  yêu cầu đã ghi lại. Có thêm một `aks-hosted-agents` kỹ năng và các bài kiểm thử ngoại tuyến. Tác nhân mẫu
  và ảnh container của nó đã được chạy trên một `gpt-5.1` lần triển khai thực tế bên ngoài AKS.
  Việc cấp phát cụm, triển khai lên AKS và giám sát tuân theo Microsoft Learn và
  mẫu chính thức; chưa được chạy xuyên suốt từ đầu đến cuối vì cần gói đăng ký có bật bản xem trước và
  các nút Kata tính phí.
- Bổ sung một [phòng thực hành về tác nhân dùng lời nhắc đã lưu và bộ khung Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Người học có thể so sánh định nghĩa lời nhắc có quản lý phiên bản, bộ khung xem trước với không gian làm việc
  theo từng cuộc hội thoại và môi trường chạy Python được lưu trữ hiện có. Mẫu bộ khung bật quyền đọc tệp/và ghi tệp
  mà không bật lệnh shell, truy xuất web hay tác nhân con.
- Cập nhật các mẫu có thể chạy để dùng các thành phần SDK tương thích và đã ghim phiên bản. Sửa lỗi đăng ký DevUI,
  lập chỉ mục kho vector, dữ liệu đầu vào đánh giá, triển khai được lưu trữ, phát lại hội thoại ChatKit,
  khám phá Toolbox đã xác thực và xử lý yêu cầu/phản hồi A2A.
- Mở rộng [CI của khóa học](./README.md#validate-the-samples) từ biên dịch byte và liên kết tài liệu đã thay đổi
  sang kiểm thử hợp đồng khi chạy, kiểm tra frontend, dựng container và khởi chạy tác nhân được lưu trữ ở Bài 4
  và tác nhân AKS ở Bài 8, kiểm tra định nghĩa azd cùng toàn bộ Markdown được duy trì.
  Pull request và các lần chạy hằng tuần không cần thông tin xác thực Azure. Một kiểm thử smoke thủ công riêng có thể
  nhắm đến một bản triển khai tác nhân được lưu trữ, lời nhắc mặc định hoặc bộ khung được quản lý hiện có. Các quy trình
  GitHub Actions được kiểm tra bằng actionlint, bao gồm các mẫu triển khai và đánh giá ở Bài 13.
  Lần chạy đầu tiên trên GitHub-hosted phát hiện hai lỗi mà các lần chạy cục bộ không phát hiện được: lychee 0.24 đóng gói lại
  tệp lưu trữ của nó, vì vậy trình kiểm tra liên kết đã chuyển sang `lychee-action` 2.9.0; các phép thăm dò container
  giờ đây sẽ thử lại khi gặp bất kỳ lỗi kết nối nào, vì Docker trên Linux đặt lại kết nối tới cổng đã xuất bản
  cho đến khi máy chủ bên trong container bắt đầu lắng nghe.
- Mở rộng Dependabot, ngoài GitHub Actions, sang bảy bộ yêu cầu Python đã ghim phiên bản, frontend ChatKit
  và ảnh nền container. Các bản cập nhật được gom thành pull request hằng tuần, sau thời gian chờ
  bảy ngày, để quy trình xác thực của khóa học kiểm thử chúng trước khi hợp nhất.
- Chuyển bộ công cụ đã xác thực sang **azd 1.40.2** và **phần mở rộng Foundry agents 1.3.1**
  (trước đây `1.0.0-beta.22`). Pull request kiểm thử các phiên bản đã ghim đó. Lần chạy hằng tuần cũng kiểm thử
  azd mới nhất và `azd ext install microsoft.foundry`, là cách cài đặt mà các bài học
  hướng dẫn, để bản phát hành mới từ upstream xuất hiện tại đó trước khi đến tay người học. Bộ
  `microsoft.foundry` không bao gồm phần mở rộng Beta evaluations
  (`azure.ai.evaluations`, được dùng trong `azd ai eval`) hoặc phần mở rộng Beta dataset
  (`azure.ai.dataset`, được dùng trong `azd ai dataset`); các bài học cần chúng sẽ cài đặt riêng.
  Một lần chạy cài đặt sạch cho thấy các lệnh dataset trong phần dọn dẹp của Bài 9 không vượt qua được
  kiểm tra tài liệu cho đến khi phần mở rộng đó được ghim phiên bản.
- Bổ sung kiểm thử hợp đồng ngoại tuyến cho kho mã (`tests/test_repository_contracts.py`). Chạy bước kiểm tra CI
  với một tệp kê khai cố ý bị lỗi cho thấy rằng `azd ai agent doctor --local-only` không
  xác minh có điểm vào triển khai mã, vì vậy các bài kiểm thử kiểm tra thư mục dự án, điểm vào, Dockerfile
  và các biến được ghi trong tài liệu của từng định nghĩa azd. Chúng cũng báo lỗi nếu bộ kiểm thử không được
  kết nối vào CI, đồng thời quét mã nguồn để tìm mô hình đã ngừng dùng, client cũ và mã định danh hoặc bí mật đang hoạt động.
  Mỗi quy tắc được xác nhận là báo lỗi khi có vi phạm được cài cắm mà không in ra giá trị khớp.
- Bổ sung bước kiểm tra tài liệu, `.github/scripts/check_azd_docs.py`, bước này phân giải `azd` các lệnh trong
  ví dụ Markdown và khối GitHub Actions `run:` theo `--help`của CLI đã cài đặt, đồng thời báo lỗi
  nếu gặp lệnh con hoặc cờ không xác định. Bước này chạy trong CI với các phiên bản phần mở rộng được ghim trong
  `.github/azd-extensions.txt`, và hằng tuần với bản phát hành mới nhất, nhờ đó cờ bị đổi tên sẽ được phát hiện
  trước khi người học gặp phải. Lần chạy cục bộ cuối cùng, trong cấu hình azd sạch chỉ có các phần mở rộng
  đã ghim, đã kiểm tra 337 lệnh (thuộc 64 lệnh riêng biệt) mà không có lệnh cũ nào. Một lần thăm dò trước đó trên tài liệu
  có sáu lỗi được cài cắm đã báo cáo đủ cả sáu.
- Ghi lại vòng đời mô hình và bổ sung cơ chế kiểm tra hằng tuần. Microsoft Learn liệt kê `gpt-5-codex` sẽ ngừng hoạt động
  vào ngày 17 tháng 3 năm 2027 và `gpt-5.1` vào ngày 13 tháng 7 năm 2027, vì vậy README gốc và `AGENTS.md` giờ đây cũng nêu rõ điều đó và
  giải thích cách chuyển sang mô hình mới hơn. `.github/scripts/check_model_lifecycle.py` đọc lịch
  ngừng hoạt động của Learn, tìm mọi mô hình được nhắc đến trong mã nguồn và cảnh báo trước 180 ngày, đồng thời
  báo lỗi trước 60 ngày. Quy trình chạy theo lịch hằng tuần thay vì chạy trên pull request. Bản thân các mô hình
  của khóa học không thay đổi và vẫn cần được quyết định trước những ngày đó.
- Chạy Bài 1–7 trên một dự án Microsoft Foundry đang hoạt động (`gpt-5.1`) và sửa các vấn đề phát hiện được.
  Client của Bài 7 giờ đọc Agent Card A2A trước khi gọi máy chủ, và máy chủ không còn
  lặp lại câu trả lời cuối cùng. Lần chạy smoke thực tế đầu tiên của tác nhân được lưu trữ ở Bài 4 trả lời một yêu cầu
  không liên quan, vì vậy hướng dẫn xác định phạm vi đã chặt chẽ hơn và toàn bộ bộ smoke hiện đều đạt. Một
  mẫu ở Bài 2 cần token GitHub cá nhân chưa được chạy; các bước dùng kho lưu trữ và máy chủ khả năng của riêng bạn ở Bài 5
  cũng chưa được chạy trực tiếp.
- Bổ sung [Bài 9: Tối ưu hóa tác nhân](./lesson-9-agent-optimizer/README.md) (bản xem trước), với vòng lặp
  tối ưu hóa dựa trên đánh giá và xem xét ứng viên. Ứng viên thắng cuộc trong thử nghiệm trực tiếp cải thiện
  điểm số đo được nhưng bị khớp quá mức với tập dữ liệu nhỏ, vì vậy bài học yêu cầu đánh giá trên tập dữ liệu giữ lại trước khi sử dụng.
- Bổ sung [Bài 10: Quy trình tự động](./lesson-10-routines/README.md) (bản xem trước), với các lần chạy tác nhân theo lịch và
  được kích hoạt bởi sự kiện, lịch sử chạy, quản lý vòng đời và dọn dẹp. Các quy trình chạy một lần và cron năm phút
  đã được thử nghiệm trực tiếp; các luồng được kích hoạt bởi sự kiện mới chỉ được ghi lại, chưa được xác minh.
- Bổ sung [Bài 11: Tác nhân thoại](./lesson-11-voice-agents/README.md), trình bày luồng thoại được quản lý ở bản GA
  và các giới hạn xem trước của realtime, điện thoại và các tính năng liên quan. Client nhập văn bản và WAV
  đã được thử nghiệm trực tiếp; một bản cài đặt sạch `azd deploy` và đầu vào micro vẫn chưa được xác minh.
- Bổ sung [Bài 12: Giám sát môi trường sản xuất](./lesson-12-production-monitoring/README.md), trình bày
  dấu vết Application Insights, KQL và đánh giá liên tục. Các truy vấn lọc lần chạy cuối cùng về số lượng và
  lỗi đã được chạy lại trực tiếp và chỉ đếm các span tác nhân phía máy chủ một lần.
- Bổ sung [Bài 13: CI/CD cho tác nhân](./lesson-13-agent-cicd/README.md), kèm các mẫu GitHub Actions
  để kiểm tra pull request ngoại tuyến, kiểm thử smoke ở môi trường staging, cổng đánh giá, phát hành và khôi phục.
  Các lệnh đã được chạy lại trên một dự án dùng một lần; cả lần chạy do GitHub lưu trữ lẫn
  `azd pipeline config` đều chưa được thực hiện.
- Bổ sung [Bài 14: Bộ nhớ và kỹ năng](./lesson-14-memory-and-skills/README.md) (bản xem trước), trình bày
  bộ nhớ xuyên suốt các cuộc hội thoại, cô lập người dùng, xóa bộ nhớ và kỹ năng tái sử dụng có quản lý phiên bản. Các luồng làm việc
  của SDK đã được thử nghiệm trực tiếp; các thao tác `azd ai skill` CLI vẫn chưa được xác minh.

## Ngày 2 tháng 12 năm 2026

### Bổ sung
- **Chọn loại tác nhân** trong Bài 1: tác nhân lời nhắc Foundry, tác nhân lời nhắc thoại và tác nhân được lưu trữ;
  các lệnh gọi Responses API trực tiếp; tác nhân khai báo và tác nhân công cụ tùy chỉnh Microsoft 365 Copilot; cùng
  bộ khung Microsoft Copilot như một lựa chọn môi trường chạy, chứ không phải một loại tác nhân khác.
- Các phần liên hệ ngắn trong Bài 4–7 giải thích vì sao Developer Onboarding Agent dùng tác nhân được lưu trữ,
  cách toolbox hoạt động trên nhiều loại tác nhân và sự khác nhau giữa tác nhân con tích hợp sẵn với các đối tác A2A qua mạng.
- Bổ sung phần so sánh môi trường sản xuất, mục kiểm tra quản trị môi trường chạy và bài tập phân loại tình huống
  trong Bài 5, cùng các liên kết nguồn hiện hành trong từng bài học.

### Thay đổi
- Xác thực bản cập nhật theo tài liệu Microsoft về ngày **2 tháng 12 năm 2026**. Microsoft
  Copilot harness trong Foundry vẫn ở trạng thái **(xem trước)**, chỉ cho phép chọn khi tạo, không
  hỗ trợ mô hình do người dùng tự mang đến và không được khuyến nghị cho môi trường sản xuất.
- Phân biệt bản xem trước nâng cấp của Copilot Studio **(đang ở giai đoạn xem trước)**, tạo một tác nhân harness mới từ một tác nhân
  tiêu chuẩn, với lựa chọn môi trường chạy chỉ áp dụng khi tạo của Foundry.
- Đính chính hướng dẫn cũ: **Azure AI User → Foundry User**, miễn phí/theo dõi liên tục →
  đo từ xa được cấu hình rõ ràng và có thể phát sinh phí, quá trình chuyển đổi đang diễn ra → mẫu đã
  được chuyển đổi, và tuyên bố về Code Interpreter → mẫu mã hóa chỉ dùng mô hình đã phát hành.
- Tách mạng riêng khỏi lựa chọn/lưu trữ tiêu chuẩn cơ bản: BYO virtual networking
  hỗ trợ cả hai. Giữ nguyên phân biệt giữa Hosted Agent và Capability Host.
- Đánh dấu các trích đoạn SDK Toolbox trước đây là tư liệu lịch sử hoặc minh họa, đồng thời liên kết đến hướng dẫn
  quản lý hiện hành mà không thay đổi mẫu mã hay các phần phụ thuộc đã ghim. Làm rõ rằng hướng dẫn chuyển đổi
  ghi lại chữ ký SDK của tháng 7 chứ không phải phiên bản phụ thuộc hiện tại.
- Thay phần giữ chỗ về các tùy chọn lưu trữ trong tương lai ở README gốc bằng phần tổng quan về loại tác nhân và
  chuyển hướng dẫn ngừng hoạt động của GitHub Models sang thì quá khứ.
- Sửa các liên kết tài nguyên ChatKit và A2A đã chuyển vị trí, liên kết đến tài liệu Learn MCP thay vì
  điểm cuối lập trình của nó, và xóa mục kế hoạch triển khai không tồn tại khỏi Bài 4.

### Ngừng dùng / Đã xóa
- **quy trình khai báo Foundry (bản xem trước) đã ngừng hoạt động vào ngày 1 tháng 12 năm 2026.** Dùng cách
  điều phối dựa trên mã với Microsoft Agent Framework trong một tác nhân được lưu trữ. Điều này không đồng nghĩa với việc ngừng quy trình làm việc của Agent
  Framework. Xem [hướng dẫn di chuyển dịch vụ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` vẫn là tài liệu tham khảo SDK tháng 7 năm 2026, không phải hướng dẫn về thay đổi dịch vụ.

## Ngày 13 tháng 7 năm 2026

### Bổ sung
- **Vệ sinh kho mã để chia sẻ công khai** — tăng cường bảo mật `.gitignore` bằng một mục riêng về
  Python / notebook / bí mật / hệ điều hành (các biến thể tệp env, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), đồng thời giữ mọi `*.env.example`
  tệp được theo dõi. Bổ sung mục này `CHANGELOG.md`, một `AGENTS.md` hướng dẫn dành cho người đóng góp/và hướng dẫn tác nhân cùng kỹ năng của khóa học
  vào kho mã.

### Thay đổi
- Chuẩn bị kho mã để chia sẻ công khai: xóa thông tin nhận dạng cá nhân và môi trường thực
  (như tên tài khoản, dự án, nhóm tài nguyên và danh tính) khỏi tài liệu đã xuất bản, đồng thời chuyển báo cáo phân tích khoảng cách
  hiện đại hóa/nội bộ ra khỏi kho mã (và phần tóm tắt dành cho người học được đưa vào
  nhật ký thay đổi này).

## [2026 Foundry modernisation]

Làm mới toàn diện về kỹ thuật, thuật ngữ và chương trình học để đồng bộ khóa học với
**nền tảng Microsoft Foundry 2026** . Xem `MIGRATION-GUIDE.md` để biết chi tiết chuyển đổi ở cấp mã.

### Bổ sung
- **Bài 5 – Tác nhân được lưu trữ cho môi trường sản xuất** (`lesson-5-hosted-agents-production/`): Hosted Agent và
  Capability Host, Cosmos DB do người dùng tự mang đến / Storage / AI Search, lưu bộ nhớ và luồng hội thoại,
  quy trình phê duyệt Hosted MCP và danh sách kiểm tra quản trị.
- **Bài 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): định nghĩa công cụ một lần và quản trị chúng
  tập trung, cùng một mẫu sử dụng có thể chạy (`toolbox_agent.py`) truy cập toolbox thông qua một
  điểm cuối MCP duy nhất.
- **Bài 7 – Đa tác nhân và A2A** (`lesson-7-multi-agent-a2a/`): cung cấp một tác nhân qua
  Agent-to-Agent (A2A) protocol (`a2a_server.py`) và sử dụng tác nhân từ xa như một đối tác
  (`a2a_client.py`). Đã xác thực trực tiếp từ đầu đến cuối.
- **Tác tử đề xuất nhiệm vụ** (`lesson-2-agent-development/task-recommendation-agent.py`):
  triển khai Kịch bản 2 của Bài học 1 bằng cách sử dụng máy chủ MCP từ xa của GitHub làm công cụ.
- **Tập lệnh thiết lập kho véc-tơ** (`setup_vector_store.py`): tạo và điền dữ liệu vào kho véc-tơ
  mà tác tử tìm kiếm nhân viên phụ thuộc vào (đã được đề cập trước đó nhưng bị thiếu).
- **Kiểm tra smoke CI + cổng kiểm tra tĩnh** (`.github/workflows/smoke-test-hosted-agent.yml`): một `static` tác vụ chạy
  `py_compile` và markdown-link-check trên mỗi PR/lần đẩy; một `smoke` tác vụ chạy
  hành động AI Smoke Test đối với tác tử được triển khai trên máy chủ (OIDC, `workflow_dispatch`).
- **Các điều kiện tiên quyết và hướng dẫn thiết lập** được thêm vào mọi bài học và README gốc
  (Python 3.12 trở lên, `az login`, hướng dẫn chọn mô hình, chi phí và dọn dẹp).
- **Tài liệu trọng điểm mới**: `MIGRATION-GUIDE.md`.

### Đã thay đổi
- **Đổi thương hiệu**: *Azure AI Foundry* → **Microsoft Foundry** trong toàn bộ khóa học.
- **Chuyển đổi SDK** sang giao diện Microsoft Agent Framework hiện tại — các mẫu giờ đây sử dụng
  `agent-framework` `1.2.0` với `FoundryChatClient` và **Responses API**, thay thế
  các mẫu `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` trước đây.
- **Ghim phiên bản phụ thuộc**: `requirements.txt` giờ đây ghim phiên bản `agent-framework`, `agent-framework-foundry`
  và các gói liên quan thay vì cài đặt các bản phát hành trước chưa ghim phiên bản, giúp các mẫu có thể tái tạo.
- **Biến môi trường** được đồng bộ giữa `deploy.py`, `agent.yaml`, `main.py` và
  `.env.example` các tệp.
- Các sơ đồ kiến trúc README và tác tử/danh mục kịch bản được viết lại để khớp với mã đã phát hành.

### Đã sửa
- Sửa liên kết bị hỏng trong README gốc đến Bài học 4 (`lesson-4-agentdeployment`).
- Soạn README cho Bài học 3 vốn trước đó còn trống (đánh giá + khả năng quan sát).
- Đã thay thế `asyncio.get_event_loop().run_until_complete` mẫu đã lỗi thời trong
  tác tử đề xuất nội dung học tập.

### Không còn được dùng / Đã loại bỏ
- Đã loại bỏ mọi chỗ sử dụng **GPT-4o / GPT-4.1** Các mô hình. Các mẫu trò chuyện và đánh giá giờ đây sử dụng
  **gpt-5.1**; các mẫu lập trình sử dụng **gpt-5-codex**.
- Đã ghi rõ rằng **GitHub Models** sẽ ngừng hoạt động vào (ngày 30 tháng 7 năm 2026); khóa học cung cấp mọi mô hình
  thông qua Microsoft Foundry và không phụ thuộc vào GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->