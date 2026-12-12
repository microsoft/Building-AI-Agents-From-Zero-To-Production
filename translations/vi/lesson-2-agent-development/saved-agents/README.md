# Chạy cùng một tác vụ làm quen với hai môi trường chạy lời nhắc của Foundry

Một [tác tử lời nhắc đã lưu](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) có tên và phiên bản trong dự án Foundry của bạn. Foundry chạy các chỉ thị của tác tử. Điều này khác với ví dụ DevUI ở Bài 2, nơi Python điều phối các lệnh gọi mô hình, và khác với [tác tử được lưu trữ của Bài 4](../../lesson-4-agentdeployment/README.md), nơi Foundry chạy **mã của bạn**.

| Hãy thử | Điều cần chú ý |
| --- | --- |
| [Môi trường chạy lời nhắc mặc định](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Một tác tử có phiên bản trả lời câu hỏi trong danh sách kiểm tra. Không cần container, điều phối tùy chỉnh hay công cụ harness. |
| [Harness Microsoft Copilot (bản xem trước)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Vẫn là một tác tử lời nhắc. Tác tử có thể ghi danh sách kiểm tra vào không gian làm việc được quản lý của mình và đọc lại ở lượt tiếp theo. Không cần chạy ảnh Docker hay harness cục bộ. |

## 1. Tạo tác tử lời nhắc mặc định

Cài đặt [các phần phụ thuộc ở thư mục gốc](../../../../requirements.txt), đăng nhập bằng `az login`và sao chép [`.env.example`](../../../../.env.example) vào `.env` ở thư mục gốc của kho mã. Đặt `FOUNDRY_PROJECT_ENDPOINT` và `FOUNDRY_MODEL` thành giá trị **dự án** và **tên triển khai**. Danh tính của bạn cần có quyền truy cập **Foundry User** vào dự án đó.

Từ thư mục gốc của kho mã:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Tìm `Created onboarding-…, version …` theo sau là một danh sách kiểm tra không rỗng. Tập lệnh tạo một tác tử có tên duy nhất, bắt đầu một cuộc hội thoại, gọi endpoint Responses của tác tử, rồi xóa cuộc hội thoại và tác tử mẫu khi thoát. SDK `allow_preview=True` bật **client trong phạm vi tác tử**; nhưng không bật harness Copilot. Lệnh gọi này làm phát sinh mức sử dụng mô hình. Nếu bạn dừng tiến trình trước khi dọn dẹp, chỉ xóa tác tử mẫu được in ra trong Foundry.

## 2. Thử harness Copilot được quản lý (bản xem trước công khai)

Hãy dùng một **tên tác tử mới**: trong thời gian xem trước này, bạn không thể thêm hoặc gỡ harness bằng cách thay đổi phiên bản của một tác tử hiện có. Trước tiên, hãy kiểm tra [các khu vực và mô hình được hỗ trợ](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . Triển khai phải hỗ trợ khả năng suy luận và gọi công cụ; các triển khai mô hình do bạn tự cung cấp không được hỗ trợ. Bản xem trước này không có SLA dành cho môi trường sản xuất.

Hãy dùng một **dự án học tập hiện có** và triển khai mô hình. Cài đặt [azd và các tiện ích mở rộng Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), đăng nhập bằng `azd auth login`và mở `managed-harness` trong cửa sổ dòng lệnh. Bật bản xem trước cho shell đó:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Trong Bash, dùng `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Đặt rõ ràng môi trường azd: môi trường này tách biệt với Python của kho mã `.env`. Thay các giá trị giữ chỗ bên dưới bằng giá trị hiện có của bạn. Nếu `onboarding-checklist` đã được sử dụng, hãy đổi `name` của dịch vụ trong `azure.yaml` thành tên mới trước khi triển khai.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Kiểm tra phiên bản đã phát hành: định nghĩa của phiên bản này phải có `kind: prompt`, `harness.type: microsoft_copilot_preview`, và chỉ cho phép đọc tệp/ghi trong bộ công cụ harness. Ví dụ này không cần shell, quyền truy cập web, tác tử phụ hay kết nối công cụ.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Hãy tìm các thao tác với tệp trong dấu vết phản hồi, chứ không chỉ dựa vào lời khẳng định rằng tệp đã được ghi. Trong đầu ra SDK, chúng là `function_call` các mục như `create` và `view`, mỗi mục theo sau là một `function_call_output`. Lượt thứ hai phải sử dụng **cùng một cuộc hội thoại**. Một cuộc hội thoại mới có không gian làm việc riêng và không thể thấy tệp; đây không phải là nơi lưu trữ tài liệu lâu dài. Trong mã SDK, hãy dùng endpoint **Responses của tác tử** và chỉ định rõ một cuộc hội thoại trong mỗi yêu cầu. Endpoint Responses cấp dự án không thể thay thế endpoint này.

Đọc lại danh sách kiểm tra dưới dạng văn bản khác với việc trả về một tệp có thể tải xuống. Để trả về các tệp đã tạo hoặc sử dụng Toolbox, **danh tính của tác tử** cũng cần có Foundry User trên dự án; chỉ cấp quyền đó cho nhà phát triển là chưa đủ. Bài thực hành này không cần các khả năng đó.

Khi hoàn tất, hãy chạy `azd ai agent delete` trong thư mục của ví dụ này. Xem lại tên đích ở lời nhắc xác nhận; đừng **xóa** dự án dùng chung hoặc nhóm tài nguyên. Trong tập lệnh, `--no-prompt` cũng cần có `--force` sự đồng ý rõ ràng. Xem [Sử dụng harness Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) để biết các giới hạn hiện hành về công cụ, tệp, danh tính và bản xem trước.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->