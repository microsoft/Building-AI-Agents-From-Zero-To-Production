# Nhật ký thay đổi

Tất cả thay đổi đáng chú ý đối với **Xây dựng tác tử AI từ con số không đến môi trường sản xuất** được ghi lại tại đây.

Định dạng này dựa trên [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Khóa học này là chương trình học liên tục chứ không phải gói phần mềm được quản lý phiên bản, vì vậy các mục được nhóm
theo ngày phát hành thay đổi thay vì theo số phiên bản ngữ nghĩa.

## 10 tháng 12 năm 2026

- Bổ sung [Bài học 8: Tác tử được lưu trữ trên cụm AKS của riêng bạn](./lesson-8-hosted-agents-on-aks/README.md)
  cho tùy chọn **bản xem trước** mang AKS của riêng bạn. Nội dung trình bày khi nào nên chọn tùy chọn này, mô hình vận hành và danh tính dùng chung, các giới hạn của bản xem trước
  bao gồm việc không triển khai mã nguồn, do đó cần có hình ảnh bộ chứa (bao gồm việc không triển khai mã nguồn, do đó cần có
  hình ảnh bộ chứa), mạng và quyền, cùng hướng dẫn triển khai, gọi và giám sát
  từng bước. Nội dung có một tác tử mẫu dựa trên bộ chứa với `azure.yaml` sử dụng
  `agentHosting`, và một `aks_preflight.py` công cụ ngoại tuyến kiểm tra cụm AKS theo
  các yêu cầu được ghi lại. Có kèm `aks-hosted-agents` kỹ năng và các bài kiểm tra ngoại tuyến mới. Tác tử mẫu và hình ảnh bộ chứa của nó đã được chạy trên một
  triển khai trực tiếp bên ngoài AKS. `gpt-5.1` Việc cấp phát cụm, triển khai lên AKS và giám sát làm theo Microsoft Learn và mẫu chính thức
  Việc cấp phát cụm, triển khai lên AKS và giám sát làm theo Microsoft Learn và mẫu chính thức
  mẫu, nhưng chưa được chạy đầu cuối vì cần thuê bao có bật bản xem trước và
  các nút Kata tính phí.
- Bổ sung [phòng thực hành về tác tử lời nhắc đã lưu và bộ khung Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Người học có thể so sánh định nghĩa lời nhắc có quản lý phiên bản, bộ khung xem trước với không gian làm việc tệp riêng cho từng cuộc hội thoại, và môi trường chạy Python được lưu trữ hiện có. Mẫu bộ khung cho phép đọc tệp
  và ghi tệp/ghi
  mà không bật lệnh shell, truy xuất web hoặc tác tử con.
- Cập nhật các mẫu có thể chạy để dùng những thành phần SDK tương thích, được ghim phiên bản. Sửa lỗi đăng ký DevUI, lập chỉ mục kho vectơ, dữ liệu đầu vào đánh giá, triển khai được lưu trữ, phát lại hội thoại ChatKit, khám phá Toolbox đã xác thực và xử lý yêu cầu
  Cập nhật các mẫu có thể chạy để dùng những thành phần SDK tương thích, được ghim phiên bản. Sửa lỗi đăng ký DevUI, lập chỉ mục kho vectơ, dữ liệu đầu vào đánh giá, triển khai được lưu trữ, phát lại hội thoại ChatKit, khám phá Toolbox đã xác thực và xử lý yêu cầu
  phản hồi A2A./phản hồi
- Mở rộng [CI của khóa học](./README.md#validate-the-samples) từ biên dịch byte và liên kết tài liệu đã thay đổi
  thành kiểm thử hợp đồng thời gian chạy, kiểm tra frontend, dựng bộ chứa khởi chạy các tác tử được lưu trữ của Bài học 4 và tác tử AKS của Bài học 8, kiểm tra định nghĩa azd và toàn bộ Markdown được duy trì.
  thành kiểm thử hợp đồng thời gian chạy, kiểm tra frontend, dựng bộ chứa khởi chạy các tác tử được lưu trữ của Bài học 4 và tác tử AKS của Bài học 8, kiểm tra định nghĩa azd và toàn bộ Markdown được duy trì.
  Yêu cầu kéo và các lần chạy hằng tuần không cần thông tin xác thực Azure. Một kiểm thử nhanh thủ công riêng có thể
  nhắm đến một triển khai bộ khung đã lưu trữ, lời nhắc mặc định hoặc được quản lý hiện có. Các quy trình làm việc GitHub Actions
  được kiểm tra bằng actionlint, bao gồm các mẫu triển khai và đánh giá của Bài học 13.
  Lần chạy đầu tiên trên GitHub-hosted phát hiện hai lỗi mà các lần chạy cục bộ không tìm ra: lychee 0.24 đóng gói lại
  tệp lưu trữ của nó, vì vậy trình kiểm tra liên kết chuyển sang `lychee-action` 2.9.0, còn các phép thăm dò bộ chứa
  giờ thử lại với mọi lỗi kết nối, vì Docker trên Linux đặt lại kết nối tới cổng đã công bố cho đến khi máy chủ bên trong bộ chứa lắng nghe.
  giờ thử lại với mọi lỗi kết nối, vì Docker trên Linux đặt lại kết nối tới cổng đã công bố cho đến khi máy chủ bên trong bộ chứa lắng nghe.
- Mở rộng Dependabot ngoài GitHub Actions để bao gồm bảy bộ yêu cầu Python được ghim phiên bản, frontend ChatKit và các hình ảnh cơ sở của bộ chứa. Các bản cập nhật được nhóm thành yêu cầu kéo hằng tuần, sau
  thời gian chờ bảy ngày, để quy trình xác thực khóa học kiểm tra chúng trước khi hợp nhất.
  thời gian chờ bảy ngày, để quy trình xác thực khóa học kiểm tra chúng trước khi hợp nhất.
- Chuyển bộ công cụ đã xác thực sang **azd 1.40.2** và **tiện ích mở rộng Foundry agents 1.3.1**
  (trước đây `1.0.0-beta.22`). Yêu cầu kéo kiểm tra các phiên bản được ghim này. Lần chạy hằng tuần cũng kiểm tra
  azd mới nhất và `azd ext install microsoft.foundry`, là cách cài đặt mà các bài học
  hướng dẫn, nhờ đó bản phát hành mới từ thượng nguồn xuất hiện tại đây trước khi đến tay người học. Gói
  `microsoft.foundry` không bao gồm tiện ích mở rộng Beta evaluations
  (`azure.ai.evaluations`, được dùng bởi `azd ai eval`) hoặc tiện ích mở rộng Beta dataset
  (`azure.ai.dataset`, được dùng bởi `azd ai dataset`); các bài học cần chúng sẽ cài đặt riêng.
  Lần chạy cài đặt sạch cho thấy các lệnh dataset trong phần dọn dẹp của Bài học 9 không vượt qua kiểm tra
  tài liệu cho đến khi tiện ích mở rộng đó được ghim phiên bản.
- Bổ sung kiểm thử hợp đồng kho lưu trữ ngoại tuyến (`tests/test_repository_contracts.py`). Chạy kiểm tra CI
  trên một manifest được cố ý làm sai cho thấy `azd ai agent doctor --local-only` không
  xác minh rằng có điểm vào triển khai mã, vì vậy các bài kiểm tra kiểm tra thư mục dự án, điểm vào, Dockerfile và các biến được ghi tài liệu trong từng định nghĩa azd.
  Chúng cũng báo lỗi nếu bộ kiểm thử không được nối vào CI, đồng thời quét mã nguồn để tìm mô hình đã ngừng dùng, máy khách cũ và mã định danh hoặc bí mật trực tiếp.
  Chúng cũng báo lỗi nếu bộ kiểm thử không được nối vào CI, đồng thời quét mã nguồn để tìm mô hình đã ngừng dùng, máy khách cũ và mã định danh hoặc bí mật trực tiếp.
  Mỗi quy tắc được xác nhận là báo lỗi khi có vi phạm được cài sẵn mà không in giá trị khớp.
- Bổ sung kiểm tra tài liệu, `.github/scripts/check_azd_docs.py`, để phân giải `azd` các lệnh trong
  ví dụ Markdown và các khối GitHub Actions `run:` theo `--help`của CLI đã cài đặt, và báo lỗi
  khi gặp lệnh con hoặc cờ không xác định. Kiểm tra này chạy trong CI với các phiên bản tiện ích mở rộng được ghim trong
  `.github/azd-extensions.txt`, và hằng tuần với bản phát hành mới nhất, nhờ đó cờ bị đổi tên sẽ được phát hiện
  trước khi người học gặp phải. Lần chạy cục bộ cuối cùng, trong cấu hình azd sạch chỉ có các tiện ích mở rộng
  được ghim, đã kiểm tra 337 lệnh (khác nhau, gồm 64 lệnh riêng biệt) mà không có lệnh cũ nào. Một tài liệu kiểm tra trước đó
  với sáu lỗi được cài sẵn đã báo cáo đủ cả sáu.
- Ghi lại vòng đời mô hình và bổ sung cơ chế bảo vệ chạy hằng tuần. Microsoft Learn liệt kê `gpt-5-codex` sẽ ngừng hoạt động
  vào ngày 17 tháng 3 năm 2027 và `gpt-5.1` vào ngày 13 tháng 7 năm 2027, vì vậy README gốc và `AGENTS.md` giờ nêu rõ điều này và
  giải thích cách chuyển sang mô hình mới hơn. `.github/scripts/check_model_lifecycle.py` đọc
  lịch ngừng hoạt động, tìm mọi mô hình được nhắc đến trong mã nguồn, cảnh báo trước 180 ngày và
  báo lỗi trước 60 ngày. Cơ chế này chạy theo lịch hằng tuần thay vì khi có yêu cầu kéo. Bản thân các mô hình trong khóa học
  không thay đổi và vẫn cần được quyết định trước những ngày đó.
- Chạy Bài học 1–7 trên một dự án Microsoft Foundry trực tiếp (`gpt-5.1`) và sửa các vấn đề phát hiện được.
  Máy khách của Bài học 7 giờ đọc Thẻ tác tử A2A trước khi gọi máy chủ, và máy chủ không còn
  lặp lại câu trả lời cuối cùng. Lần kiểm thử nhanh trực tiếp đầu tiên của tác tử được lưu trữ trong Bài học 4 đã trả lời một
  yêu cầu ngoài phạm vi, vì vậy hướng dẫn về phạm vi được siết chặt hơn và toàn bộ bộ kiểm thử nhanh hiện đã đạt. Một
  mẫu trong Bài học 2 cần mã thông báo GitHub cá nhân chưa được chạy, và các bước dùng bộ lưu trữ của riêng bạn
  cùng máy chủ chức năng trong Bài học 5 chưa được chạy trực tiếp.
- Bổ sung [Bài học 9: Tối ưu hóa tác tử](./lesson-9-agent-optimizer/README.md) (bản xem trước), với vòng lặp tối ưu hóa dựa trên đánh giá và xem xét ứng viên.
  Ứng viên tốt nhất trên môi trường trực tiếp cải thiện điểm số đo được nhưng bị quá khớp với tập dữ liệu nhỏ, vì vậy bài học yêu cầu đánh giá trên tập dữ liệu giữ lại trước khi sử dụng.
  Ứng viên tốt nhất trên môi trường trực tiếp cải thiện điểm số đo được nhưng bị quá khớp với tập dữ liệu nhỏ, vì vậy bài học yêu cầu đánh giá trên tập dữ liệu giữ lại trước khi sử dụng.
- Bổ sung [Bài học 10: Quy trình](./lesson-10-routines/README.md) (bản xem trước), với các lần chạy tác tử theo lịch và được kích hoạt bởi sự kiện, lịch sử chạy, quản lý vòng đời và dọn dẹp. Các quy trình định kỳ một lần và mỗi năm phút
  đã được thử nghiệm trực tiếp; các luồng kích hoạt bởi sự kiện vẫn chỉ được ghi tài liệu, chưa được xác minh.
  đã được thử nghiệm trực tiếp; các luồng kích hoạt bởi sự kiện vẫn chỉ được ghi tài liệu, chưa được xác minh.
- Bổ sung [Bài học 11: Tác tử thoại](./lesson-11-voice-agents/README.md), trình bày luồng thoại được quản lý đã phát hành chính thức
  và các giới hạn của bản xem trước quanh thời gian thực, điện thoại và các tính năng liên quan. Máy khách nhập văn bản và WAV đã được thử nghiệm trực tiếp; môi trường
  sạch `azd deploy` và đầu vào micrô vẫn chưa được xác minh.
- Bổ sung [Bài học 12: Giám sát môi trường sản xuất](./lesson-12-production-monitoring/README.md), trình bày
  dấu vết Application Insights, KQL và đánh giá liên tục. Các truy vấn chạy cuối cùng đã lọc, về số lượng và
  lỗi được chạy lại trực tiếp và chỉ đếm một lần các span tác tử phía máy chủ.
- Bổ sung [Bài học 13: CI/CD cho tác tử](./lesson-13-agent-cicd/README.md), với các mẫu GitHub Actions
  cho kiểm tra yêu cầu kéo ngoại tuyến, kiểm thử nhanh môi trường dàn dựng, cổng đánh giá, phát hành và khôi phục.
  Các lệnh đã được chạy lại trên một dự án tạm; không có lần chạy nào trên GitHub-hosted hoặc
  `azd pipeline config` được thực hiện.
- Bổ sung [Bài học 14: Bộ nhớ và kỹ năng](./lesson-14-memory-and-skills/README.md) (bản xem trước), trình bày
  bộ nhớ xuyên suốt các cuộc hội thoại, cô lập người dùng, xóa bộ nhớ và kỹ năng có thể tái sử dụng được quản lý phiên bản. Các quy trình làm việc SDK
  đã được thử nghiệm trực tiếp; `azd ai skill` các thao tác CLI vẫn chưa được xác minh.

## Ngày 2 tháng 12 năm 2026

### Bổ sung
- **Lựa chọn loại tác tử** trong Bài học 1: tác tử lời nhắc Foundry, tác tử lời nhắc thoại và tác tử được lưu trữ;
  các lệnh gọi Responses API trực tiếp; tác tử khai báo và tác tử công cụ tùy chỉnh Microsoft 365 Copilot; và
  bộ khung Microsoft Copilot như một lựa chọn môi trường chạy, chứ không phải một loại tác tử khác.
- Các phần kết nối ngắn trong Bài học 4–7 giải thích vì sao Developer Onboarding Agent dùng tác tử được lưu trữ, cách Toolbox hoạt động trên nhiều loại tác tử và sự khác nhau giữa tác tử con tích hợp sẵn với các đối tác A2A qua mạng.
  Các phần kết nối ngắn trong Bài học 4–7 giải thích vì sao Developer Onboarding Agent dùng tác tử được lưu trữ, cách Toolbox hoạt động trên nhiều loại tác tử và sự khác nhau giữa tác tử con tích hợp sẵn với các đối tác A2A qua mạng.
- Bổ sung phần so sánh trong môi trường sản xuất, mục kiểm tra quản trị môi trường chạy và bài tập phân loại tình huống trong Bài học 5, cùng liên kết nguồn hiện hành trong mỗi bài học.
  Bổ sung phần so sánh trong môi trường sản xuất, mục kiểm tra quản trị môi trường chạy và bài tập phân loại tình huống trong Bài học 5, cùng liên kết nguồn hiện hành trong mỗi bài học.

### Thay đổi
- Đã xác thực bản cập nhật theo tài liệu Microsoft ngày **2 tháng 12 năm 2026**. Microsoft
  Copilot harness trong Foundry vẫn ở trạng thái **(bản xem trước)**, với lựa chọn chỉ khi tạo, không hỗ trợ
  mô hình do bạn tự mang đến và không được khuyến nghị cho môi trường sản xuất.
- Phân biệt bản nâng cấp của Copilot Studio **(bản xem trước)**, tạo một tác tử harness mới từ tác tử
  tiêu chuẩn, với lựa chọn môi trường chạy chỉ khi tạo của Foundry.
- Sửa hướng dẫn cũ: **Azure AI User → Foundry User**, miễn phí/truy vết luôn bật →
  đo từ xa được cấu hình rõ ràng và có thể phát sinh phí, quá trình di trú đang diễn ra → mẫu đã được di trú
  mẫu đã di trú, và các tuyên bố về Code Interpreter → mẫu mã hóa chỉ dùng mô hình đã phát hành.
- Tách mạng riêng khỏi lựa chọn lưu trữ/tiêu chuẩn cơ bản: BYO virtual networking
  hỗ trợ cả hai. Giữ nguyên phân biệt giữa Hosted Agent và Capability Host.
- Đánh dấu các trích đoạn SDK Toolbox trước đây là nội dung lịch sử hoặc minh họa và liên kết hướng dẫn quản lý hiện hành mà không thay đổi mẫu mã hoặc các phần phụ thuộc được ghim phiên bản. Làm rõ rằng hướng dẫn di trú
  ghi lại chữ ký SDK của tháng 7 chứ không phải các phiên bản phần phụ thuộc hiện tại.
  ghi lại chữ ký SDK của tháng 7 chứ không phải các phiên bản phần phụ thuộc hiện tại.
- Thay phần giữ chỗ về tùy chọn lưu trữ trong tương lai của README gốc bằng phần tổng quan về loại tác tử, và chuyển hướng dẫn ngừng hoạt động của GitHub Models sang thì quá khứ.
  Thay phần giữ chỗ về tùy chọn lưu trữ trong tương lai của README gốc bằng phần tổng quan về loại tác tử, và chuyển hướng dẫn ngừng hoạt động của GitHub Models sang thì quá khứ.
- Sửa các liên kết tài nguyên ChatKit và A2A đã chuyển, liên kết tài liệu MCP của Learn thay vì điểm cuối lập trình, đồng thời xóa mục kế hoạch triển khai không tồn tại khỏi Bài học 4.
  Sửa các liên kết tài nguyên ChatKit và A2A đã chuyển, liên kết tài liệu MCP của Learn thay vì điểm cuối lập trình, đồng thời xóa mục kế hoạch triển khai không tồn tại khỏi Bài học 4.

### Đã ngừng hỗ trợ / Đã xóa
- **quy trình làm việc khai báo của Foundry (bản xem trước) đã ngừng hoạt động vào ngày 1 tháng 12 năm 2026.** Dùng phương pháp
  điều phối dựa trên mã với Microsoft Agent Framework trong tác tử được lưu trữ. Điều này không có nghĩa Agent
  Framework workflows đã ngừng hoạt động. Xem [hướng dẫn di trú dịch vụ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` vẫn là tài liệu tham khảo SDK tháng 7 năm 2026, không phải hướng dẫn thay đổi dịch vụ.

## Ngày 13 tháng 7 năm 2026

### Bổ sung
- **Vệ sinh kho lưu trữ để chia sẻ công khai** — tăng cường bảo mật `.gitignore` với mục riêng về
  Python / notebook / bí mật / hệ điều hành (các biến thể tệp env, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), đồng thời giữ mọi `*.env.example`
  tệp được theo dõi. Bổ sung mục này `CHANGELOG.md`, một `AGENTS.md` hướng dẫn/cho tác tử cộng tác viên và kỹ năng khóa học
  các tệp.

### Thay đổi
- Chuẩn bị kho lưu trữ để chia sẻ công khai: loại bỏ mã định danh cá nhân và môi trường trực tiếp
  (như tên tài khoản, dự án, nhóm tài nguyên và danh tính) khỏi tài liệu đã xuất bản, đồng thời chuyển báo cáo phân tích khoảng cách về
  hiện đại hóa/ra khỏi kho lưu trữ (bản tóm tắt dành cho người học nằm trong
  nhật ký thay đổi này).

## [2026 Foundry modernisation]

Bản cập nhật toàn diện về kỹ thuật, thuật ngữ và chương trình học, giúp khóa học phù hợp với nền tảng
**Microsoft Foundry 2026** . Xem `MIGRATION-GUIDE.md` để biết chi tiết di trú ở cấp mã.

### Bổ sung
- **Bài học 5 – Tác tử được lưu trữ cho môi trường sản xuất** (`lesson-5-hosted-agents-production/`): Hosted Agents và
  Capability Hosts, Cosmos DB do bạn tự mang đến / Storage / AI Search, bộ nhớ và lưu trữ luồng hội thoại,
  luồng phê duyệt MCP được lưu trữ và danh sách kiểm tra quản trị.
- **Bài học 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): định nghĩa công cụ một lần và quản trị tập trung
  thêm mẫu sử dụng có thể chạy (`toolbox_agent.py`) kết nối tới một toolbox thông qua một
  điểm cuối MCP duy nhất.
- **Bài học 7 – Đa tác tử và A2A** (`lesson-7-multi-agent-a2a/`): công khai tác tử qua giao thức mở
  Agent-to-Agent (A2A) và sử dụng tác tử từ xa làm đối tác (`a2a_server.py`) và sử dụng tác tử từ xa làm đối tác
  (`a2a_client.py`). Đã xác thực trực tiếp từ đầu đến cuối.
- **Tác tử đề xuất tác vụ** (`lesson-2-agent-development/task-recommendation-agent.py`):
  triển khai Kịch bản 2 của Bài học 1 bằng máy chủ MCP từ xa GitHub làm công cụ.
- **Tập lệnh thiết lập kho vectơ** (`setup_vector_store.py`): tạo và điền dữ liệu vào kho vectơ
  mà tác tử tìm kiếm nhân viên phụ thuộc vào (được nhắc đến trước đây nhưng bị thiếu).
- **Kiểm tra nhanh CI + cổng kiểm tra tĩnh** (`.github/workflows/smoke-test-hosted-agent.yml`): một `static` tác vụ chạy
  `py_compile` và markdown-link-check trên mọi PR/và lần push; một `smoke` tác vụ chạy AI Smoke Test
  action trên một tác nhân được lưu trữ đã triển khai (OIDC, `workflow_dispatch`).
- **Điều kiện tiên quyết và hướng dẫn thiết lập** được thêm vào mọi bài học và README gốc
  (Python 3.12+, `az login`, hướng dẫn về mô hình, chi phí và dọn dẹp).
- **Tài liệu chủ đạo mới**: `MIGRATION-GUIDE.md`.

### Đã thay đổi
- **Đổi thương hiệu**: *Azure AI Foundry* → **Microsoft Foundry** trong toàn bộ khóa học.
- **Di chuyển SDK** sang giao diện Microsoft Agent Framework hiện tại — các mẫu hiện dùng
  `agent-framework` `1.2.0` kết hợp với `FoundryChatClient` và **Responses API**, thay thế
  các `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mẫu trước đây.
- **Các dependency được ghim phiên bản**: `requirements.txt` hiện ghim phiên bản `agent-framework`, `agent-framework-foundry`
  và các gói liên quan thay vì cài đặt các bản phát hành trước chưa ghim phiên bản, giúp các mẫu có thể tái tạo.
- **Các biến môi trường** được đồng bộ trên `deploy.py`, `agent.yaml`, `main.py` và các
  `.env.example` tệp.
- Các sơ đồ kiến trúc trong README và/danh mục tình huống của tác nhân được viết lại để khớp với mã đã phát hành.

### Đã sửa
- Đã sửa liên kết bị hỏng trong README gốc tới Bài học 4 (`lesson-4-agentdeployment`).
- Đã viết README cho Bài học 3 vốn để trống (đánh giá + khả năng quan sát).
- Đã thay thế `asyncio.get_event_loop().run_until_complete` mẫu không còn được khuyến nghị trong
  tác nhân đề xuất nội dung học tập.

### Không còn được khuyến nghị / Đã loại bỏ
- Đã loại bỏ hoàn toàn việc sử dụng **GPT-4o / GPT-4.1** Các mô hình. Các mẫu trò chuyện và đánh giá hiện dùng
  **gpt-5.1**; các mẫu lập trình dùng **gpt-5-codex**.
- Đã ghi rõ rằng **GitHub Models** sẽ ngừng hoạt động vào (ngày 30 tháng 7 năm 2026); khóa học cung cấp mọi mô hình
  thông qua Microsoft Foundry và không phụ thuộc vào GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->