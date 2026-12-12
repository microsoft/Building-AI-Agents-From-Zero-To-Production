# AGENTS.md

Hướng dẫn cho các tác nhân mã hóa AI (và những người cộng tác là con người) làm việc trong kho lưu trữ này. Nếu bạn là
một tác nhân tự động thực hiện thay đổi tại đây, hãy đọc file này trước và tuân theo.

## Đây là kho lưu trữ gì

**Xây dựng Tác nhân AI từ Con Số 0 đến Sản phẩm** là một khóa học học tập của Microsoft. Nó dạy các nhà phát triển
cách thiết kế, xây dựng, đánh giá, triển khai và vận hành các tác nhân AI trên **Microsoft Foundry** sử dụng
**Microsoft Agent Framework (MAF)**. Nội dung được tổ chức theo trình tự các bài học, mỗi bài có
file `README.md` và các ví dụ Python có thể chạy được.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Tài liệu gốc: `README.md` (bắt đầu từ đây), `MIGRATION-GUIDE.md` (chi tiết di chuyển SDK), `CHANGELOG.md`.

## Quy tắc vàng

1. **Không bao giờ commit thông tin bí mật.** Chỉ `*.env.example` các tệp được theo dõi; các `.env` tệp được
   bỏ qua bởi git. Đừng hardcode endpoint, khóa, token hoặc chuỗi kết nối trong mẫu hay tài liệu.
2. **Đừng chỉnh sửa `translations/` hoặc `translated_images/`.** Những mục này được tạo tự động bởi một
   GitHub Action dịch thuật. Không bao giờ chỉnh sửa thủ công; chỉ thay đổi mã nguồn trong các tệp bài học cấp cao nhất
   mà thôi.
3. **Không dùng mô hình lỗi thời.** Dùng **`gpt-5.1`** để đánh giá trò chuyện/và **`gpt-5-codex`** để lập trình.
   Đừng **đưa** vào sử dụng `gpt-4o`, `gpt-4.1`, hoặc bất kỳ mô hình đã ngừng hỗ trợ nào, và đừng sử dụng *GitHub Models*
   (đã ngừng hoạt động ngày 30 tháng 7 năm 2026) — tất cả mô hình đều được cung cấp thông qua Microsoft Foundry. Mô hình ngừng hỗ trợ theo
   [lịch do Learn công bố](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   tính đến ngày 10 tháng 12 năm 2026, `gpt-5-codex` ngừng hỗ trợ ngày 17 tháng 3 năm 2027 và `gpt-5.1` ngày 13 tháng 7 năm 2027. Lần chạy hàng tuần
   `check_model_lifecycle.py` cảnh báo trước 180 ngày và thất bại trước 60 ngày. Khi điều đó xảy ra, hãy triển khai bản
   thay thế, cập nhật các giá trị mặc định, `.env.example` tệp, `azure.yaml` và tài liệu cùng lúc, rồi lặp lại các
   bước kiểm tra trực tiếp của bài học trước khi hợp nhất.
4. **Dùng bề mặt SDK hiện hành.** Các mẫu hướng đến các gói thành phần Agent Framework được ghim phiên bản trong `requirements.txt`
   với `FoundryChatClient` và **Responses API**. Đừng đưa trở lại các
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mẫu cũ.
5. **Dùng thuật ngữ hiện hành**: *Microsoft Foundry* (không phải "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *tác tử được lưu trữ trên cụm AKS của riêng bạn (BYO AKS, bản xem trước)*.

## Cài đặt

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # các mẫu xác thực bằng danh tính nhà phát triển của bạn
cp .env.example .env         # sau đó điền điểm cuối dự án Foundry + mô hình của bạn
```

Yêu cầu: **Python 3.12+**, **Azure CLI**, và quyền truy cập vào một dự án **Microsoft Foundry**
với mô hình GPT-5-series đã triển khai. Mỗi README bài học liệt kê các yêu cầu và biến môi trường
cần thiết (xem file `.env.example` cấp bài học nếu có).

## Chạy các ví dụ

Hầu hết các ví dụ bài học 2 khởi chạy **DevUI** cục bộ trên một cổng chuyên dụng (ví dụ từ 8090–8096); máy chủ A2A
trong bài học 7 lắng nghe ở cổng 9000. Kiểm tra docstring/README từng ví dụ để biết lệnh và cổng chính xác.
Vì các ví dụ gọi đến điểm cuối Foundry thật, cần có `.env` hợp lệ và `az login`.

## Xác thực thay đổi

Sử dụng [các lệnh xác thực trong README](./README.md#validate-the-samples).
Chạy từng bộ kiểm thử hợp đồng Python trong môi trường dành riêng cho nó `requirements.txt`.

- **Cổng kiểm tra tĩnh (phải đạt trước khi commit):** biên dịch bytecode cho mọi ví dụ.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Trên Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Liên kết Markdown:** CI kiểm tra toàn bộ Markdown nguồn bằng lychee. Kiểm tra ngoại tuyến các liên kết neo cục bộ
  và các liên kết công khai bằng `.github/lychee.toml`.
- **Kiểm thử hợp đồng ngoại tuyến:** `tests/test_repository_contracts.py` làm bản dựng thất bại khi một azd
  `azure.yaml` trỏ đến dự án, điểm vào hoặc Dockerfile không tồn tại, đọc một biến mà README hoặc
  `.env.example` tài liệu không mô tả, hoặc khi một bộ kiểm thử bị thiếu trong ma trận CI. Công cụ cũng quét mã nguồn để tìm
  các mô hình đã ngừng sử dụng, ứng dụng khách cũ, điểm cuối GitHub Models và mã định danh đang hoạt động hoặc bí mật. Các
  thông báo nêu tên tệp và quy tắc, không bao giờ nêu giá trị khớp được tìm thấy.
- **Định nghĩa azd và các lệnh được tài liệu hóa:** một `manifests` tác vụ CI cài đặt các phần mở rộng azd được liệt kê
  trong `.github/azd-extensions.txt`, chạy `azd ai agent doctor --local-only` trên mọi `azure.yaml` mà nó
  tìm thấy, và chạy `python .github/scripts/check_azd_docs.py`, công cụ này kiểm tra các ví dụ Markdown và
  GitHub Actions `run:` các khối `azd` lệnh, lệnh con và cờ không có trong
  CLI đã cài đặt. Các pull request sử dụng azd và
  phiên bản phần mở rộng được ghim; lịch chạy hàng tuần cũng chạy bản phát hành mới nhất (`azd ext install
  microsoft.foundry`), nhờ vậy thay đổi từ upstream sẽ xuất hiện ở đó trước khi đến với người học. Hãy đặt
  `docs-check: skip` trên dòng ngay trước khối mã để loại trừ một ví dụ có chủ ý về lệnh đã ngừng sử dụng.
  Ở máy cục bộ, hãy cài đặt các phần mở rộng tương tự, rồi chạy tập lệnh từ thư mục gốc của kho lưu trữ.
- **Vòng đời mô hình:** theo lịch hàng tuần và trong các lần chạy thủ công (không chạy trên pull request, vì quy trình này đọc
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` tìm mọi tên mô hình được sử dụng trong
  mã nguồn và đối chiếu với lịch ngừng hỗ trợ của Learn. Công cụ cảnh báo trước 180 ngày và làm bản dựng thất bại trước
  60 ngày, hoặc khi một mô hình đã ngừng hoạt động. Các mô hình bị khóa học cấm sẽ được bỏ qua.
- **Kiểm thử nhanh:** `.github/workflows/smoke-test-hosted-agent.yml` có thể gọi một dịch vụ hiện có được lưu trữ,
  lời nhắc mặc định hoặc một bản triển khai harness được quản lý (`workflow_dispatch` trên `main`, OIDC).
  Các kiểm tra pull request không yêu cầu thông tin xác thực Azure hay triển khai. Bài học về lưu trữ AKS
  (Bài học 8) chỉ được kiểm tra ngoại tuyến: kiểm thử đơn vị và `azd ai agent doctor --local-only`.

CI tự động phát hiện `.py` các tệp và `azure.yaml` định nghĩa, vì vậy các mẫu mới được bao phủ mà không cần chỉnh sửa
quy trình làm việc. Một bộ kiểm thử mới (một `tests/` thư mục nằm cạnh một `requirements.txt`) cần có một mục trong
`python-samples` ma trận; bài kiểm thử hợp đồng sẽ thất bại cho đến khi mục đó được thêm vào. Đừng commit mã không vượt qua
`py_compile`.

## Quy ước cam kết

- Viết cam kết tập trung với thông điệp rõ ràng, mệnh lệnh.
- Bao gồm phần co-author trên các cam kết có trợ giúp tác nhân:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Không cam kết bộ nhớ đệm sinh ra, môi trường ảo, hoặc file `.env` (tất cả đều bị git-ignore).

## Nơi thực hiện các thay đổi cụ thể

| Thay đổi | Vị trí |
|--------|----------|
| Tường thuật khóa học / văn bản bài học | `lesson-*/README.md` (chỉ nguồn — không bao giờ `translations/`) |
| Mã có thể chạy | `lesson-*/**.py`, `setup_vector_store.py` |
| Phụ thuộc | `requirements.txt` tệp (giữ nguyên các phiên bản đã ghim). Dependabot mở các bản cập nhật được nhóm hằng tuần; chỉ hợp nhất chúng khi quy trình xác thực khóa học thành công |
| Tài liệu về biến môi trường | `.env.example`, cấp bài học `.env.example` |
| CI / cổng kiểm tra tĩnh | `.github/workflows/` |
| Kỹ năng của khóa học dành cho trợ lý AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->