# Xây dựng tác tử AI từ con số không đến môi trường sản xuất

![Xây dựng tác tử AI từ con số không đến môi trường sản xuất](../../translated_images/vi/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Hỗ trợ đa ngôn ngữ

#### Bản dịch được duy trì bởi [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Tiếng Ả Rập](../ar/README.md) | [Tiếng Bengal](../bn/README.md) | [Tiếng Bulgaria](../bg/README.md) | [Tiếng Myanmar (Myanmar)](../my/README.md) | [Tiếng Trung (Giản thể)](../zh-CN/README.md) | [Tiếng Trung (Phồn thể, Hồng Kông)](../zh-HK/README.md) | [Tiếng Trung (Phồn thể, Ma Cao)](../zh-MO/README.md) | [Tiếng Trung (Phồn thể, Đài Loan)](../zh-TW/README.md) | [Tiếng Croatia](../hr/README.md) | [Tiếng Séc](../cs/README.md) | [Tiếng Đan Mạch](../da/README.md) | [Tiếng Hà Lan](../nl/README.md) | [Tiếng Estonia](../et/README.md) | [Tiếng Phần Lan](../fi/README.md) | [Tiếng Pháp](../fr/README.md) | [Tiếng Đức](../de/README.md) | [Tiếng Hy Lạp](../el/README.md) | [Tiếng Hebrew](../he/README.md) | [Tiếng Hindi](../hi/README.md) | [Tiếng Hungary](../hu/README.md) | [Tiếng Indonesia](../id/README.md) | [Tiếng Ý](../it/README.md) | [Tiếng Nhật](../ja/README.md) | [Tiếng Kannada](../kn/README.md) | [Tiếng Khmer](../km/README.md) | [Tiếng Hàn](../ko/README.md) | [Tiếng Lithuania](../lt/README.md) | [Tiếng Mã Lai](../ms/README.md) | [Tiếng Malayalam](../ml/README.md) | [Tiếng Marathi](../mr/README.md) | [Tiếng Nepal](../ne/README.md) | [Tiếng Pidgin Nigeria](../pcm/README.md) | [Tiếng Na Uy](../no/README.md) | [Tiếng Ba Tư (Farsi)](../fa/README.md) | [Tiếng Ba Lan](../pl/README.md) | [Tiếng Bồ Đào Nha (Brazil)](../pt-BR/README.md) | [Tiếng Bồ Đào Nha (Bồ Đào Nha)](../pt-PT/README.md) | [Tiếng Punjab (Gurmukhi)](../pa/README.md) | [Tiếng Romania](../ro/README.md) | [Tiếng Nga](../ru/README.md) | [Tiếng Serbia (Chữ Kirin)](../sr/README.md) | [Tiếng Slovakia](../sk/README.md) | [Tiếng Slovenia](../sl/README.md) | [Tiếng Tây Ban Nha](../es/README.md) | [Tiếng Swahili](../sw/README.md) | [Tiếng Thụy Điển](../sv/README.md) | [Tiếng Tagalog (Tiếng Filipino)](../tl/README.md) | [Tiếng Tamil](../ta/README.md) | [Tiếng Telugu](../te/README.md) | [Tiếng Thái](../th/README.md) | [Tiếng Thổ Nhĩ Kỳ](../tr/README.md) | [Tiếng Ukraina](../uk/README.md) | [Tiếng Urdu](../ur/README.md) | [Tiếng Việt](./README.md)

> **Muốn sao chép về máy cục bộ??**
>
> Kho lưu trữ này có hơn 50 bản dịch ngôn ngữ, làm tăng đáng kể dung lượng tải xuống. Để sao chép mà không kèm bản dịch, hãy dùng sparse checkout:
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

## Khóa học hướng dẫn các kiến thức cơ bản về vòng đời phát triển tác tử AI

[![Giấy phép GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![Người đóng góp trên GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Vấn đề trên GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Yêu cầu kéo trên GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Hoan nghênh PR](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Discord của Microsoft Foundry](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 Bắt đầu

Khóa học này gồm các bài học về kiến thức cơ bản để xây dựng và triển khai tác tử AI.

Mỗi bài học tiếp nối bài trước, vì vậy chúng tôi khuyên bạn nên bắt đầu từ đầu và học lần lượt đến hết.

Nếu muốn tìm hiểu thêm về các chủ đề liên quan đến tác tử AI, bạn có thể xem [Khóa học Tác tử AI cho người mới bắt đầu](https://aka.ms/ai-agents-beginners).

### Gặp gỡ những người học khác, nhận câu trả lời cho câu hỏi của bạn

Nếu gặp khó khăn hoặc có câu hỏi về việc xây dựng tác tử AI, hãy tham gia kênh Discord riêng của chúng tôi trên [Discord của Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### Bạn cần những gì

Mỗi bài học đều có một mẫu mã mà bạn có thể chạy trên máy cục bộ. Bạn có thể [tạo nhánh của kho lưu trữ này](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) để tạo bản sao của riêng mình.

Hiện khóa học này sử dụng những công cụ sau:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — một dự án có triển khai **dòng GPT-5** mô hình (ví dụ `gpt-5.1`). Không **được** sử dụng GPT-4o đã ngừng hỗ trợ / các mô hình GPT-4.1.
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — đăng nhập bằng `az login` trước khi chạy bất kỳ mẫu nào
- **Python 3.12 trở lên**

Vui lòng đảm bảo bạn có quyền truy cập vào các dịch vụ này trước khi bắt đầu.

> **💰 Chi phí và dọn dẹp.** Các bài học thực hành tạo ra tài nguyên Azure thực tế — một
> dự án Microsoft Foundry, một bản triển khai mô hình, một kho lưu trữ vector và (trong Bài học 4–6) các tác tử và hộp công cụ được lưu trữ.
> Những tài nguyên này có thể phát sinh chi phí trong thời gian tồn tại. Khi hoàn thành một bài học — hoặc cả khóa học — hãy xóa
> các tài nguyên bạn không còn cần nữa. Cách đơn giản nhất là đặt mọi thứ vào một nhóm tài nguyên riêng
> rồi xóa toàn bộ nhóm đó khi hoàn tất:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Bạn cũng có thể xóa từng tác tử, kho lưu trữ vector và hộp công cụ riêng lẻ từ cổng Foundry.

> **Lưu ý về mô hình.** Khóa học này cung cấp tất cả mô hình thông qua **Microsoft Foundry**. Khóa học **không**
> sử dụng *GitHub Models*, dịch vụ sẽ ngừng hoạt động vào ngày **30 tháng 7 năm 2026** — Microsoft Foundry là
> lộ trình di chuyển chính thức. Nếu có mã cũ gọi GitHub Models, hãy chuyển sang bản triển khai mô hình Foundry
> thay thế.

Sắp có thêm các tùy chọn về dịch vụ và lưu trữ mô hình. 

## 🗃️ Bài học

| **Bài học**         | **Mô tả**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Thiết kế tác tử](./lesson-1-agent-design/README.md)       | Giới thiệu trường hợp sử dụng tác tử “Hướng dẫn cho nhà phát triển mới” và cách thiết kế các tác tử hiệu quả  |
| [Phát triển tác tử](./lesson-2-agent-development/README.md)  | Sử dụng Microsoft Agent Framework (MAF), xây dựng một nhóm tác tử chuyên biệt để hỗ trợ nhà phát triển mới làm quen.       |
| [Đánh giá tác tử](./lesson-3-agent-evals/README.md)  | Sử dụng Microsoft Foundry để tìm hiểu hiệu quả hoạt động của các tác tử AI và cách cải thiện chúng. |
| [Triển khai tác tử](./lesson-4-agentdeployment/README.md)   | Sử dụng tác tử được lưu trữ trên Microsoft Foundry và OpenAI ChatKit để tìm hiểu cách đưa tác tử AI vào môi trường sản xuất.       |
| [Tác tử được lưu trữ trong môi trường sản xuất](./lesson-5-hosted-agents-production/README.md)   | Đưa tác tử được lưu trữ vào môi trường sản xuất cấp doanh nghiệp: Tác tử được lưu trữ so với Máy chủ năng lực, sử dụng bộ lưu trữ của riêng bạn, bộ nhớ và quản trị.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Định nghĩa công cụ một lần và quản lý tập trung: xây dựng hộp công cụ, sử dụng hộp công cụ đó từ một tác tử thông qua một điểm cuối MCP và quản lý phiên bản công cụ an toàn.       |
| [Đa tác tử và A2A](./lesson-7-multi-agent-a2a/README.md)   | Kết hợp các tác tử thành dịch vụ kết nối mạng: cung cấp một tác tử qua giao thức Agent-to-Agent mở (A2A) và sử dụng tác tử từ xa như một tác tử ngang hàng.       |


## 🎒 Các khóa học khác

Nhóm chúng tôi xây dựng các khóa học khác! Hãy xem:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j cho người mới bắt đầu](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js cho người mới bắt đầu](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain cho người mới bắt đầu](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Tác tử
[![AZD cho người mới bắt đầu](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI cho người mới bắt đầu](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP cho người mới bắt đầu](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Tác tử AI cho người mới bắt đầu](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Chuỗi bài học về AI tạo sinh
[![AI tạo sinh cho người mới bắt đầu](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI tạo sinh (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![AI tạo sinh (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![AI tạo sinh (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Kiến thức nền tảng
[![Học máy cho người mới bắt đầu](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Khoa học dữ liệu cho người mới bắt đầu](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI cho người mới bắt đầu](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![An ninh mạng cho người mới bắt đầu](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Phát triển web cho người mới bắt đầu](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT cho người mới bắt đầu](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Phát triển XR cho người mới bắt đầu](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Chuỗi bài học về Copilot
[![Copilot cho lập trình kết hợp AI](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot cho C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Cuộc phiêu lưu cùng Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Đóng góp

Dự án này hoan nghênh các đóng góp và đề xuất. Hầu hết đóng góp đều yêu cầu bạn đồng ý với
Thỏa thuận cấp phép dành cho người đóng góp (CLA) và xác nhận rằng bạn có quyền, cũng như thực sự cấp cho chúng tôi
quyền sử dụng đóng góp của bạn. Để biết chi tiết, hãy truy cập <https://cla.opensource.microsoft.com>.

Khi gửi yêu cầu kéo, bot CLA sẽ tự động xác định xem bạn có cần cung cấp
CLA hay không và thêm thông tin phù hợp vào PR (ví dụ: kiểm tra trạng thái, bình luận). Chỉ cần làm theo hướng dẫn
do bot cung cấp. Bạn chỉ cần thực hiện việc này một lần cho tất cả kho lưu trữ sử dụng CLA của chúng tôi.

Dự án này đã áp dụng [Quy tắc ứng xử dành cho mã nguồn mở của Microsoft](https://opensource.microsoft.com/codeofconduct/).
Để biết thêm thông tin, hãy xem [Câu hỏi thường gặp về Quy tắc ứng xử](https://opensource.microsoft.com/codeofconduct/faq/) hoặc
liên hệ [opencode@microsoft.com](mailto:opencode@microsoft.com) nếu bạn có thêm câu hỏi hoặc ý kiến.

## Nhãn hiệu

Dự án này có thể chứa nhãn hiệu hoặc logo của các dự án, sản phẩm hoặc dịch vụ. Việc sử dụng nhãn hiệu hoặc logo của Microsoft được cho phép
phải tuân thủ và làm theo
[Hướng dẫn về nhãn hiệu và thương hiệu của Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Việc sử dụng nhãn hiệu hoặc logo của Microsoft trong các phiên bản đã chỉnh sửa của dự án này không được gây nhầm lẫn hoặc ngụ ý rằng Microsoft tài trợ cho dự án.
Mọi việc sử dụng nhãn hiệu hoặc logo của bên thứ ba đều phải tuân theo chính sách của các bên thứ ba đó.

## Nhận trợ giúp

Nếu bạn gặp khó khăn hoặc có câu hỏi về việc xây dựng ứng dụng AI, hãy tham gia:

[![Discord của Microsoft Foundry](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

Nếu bạn có phản hồi về sản phẩm hoặc gặp lỗi trong quá trình xây dựng, hãy truy cập:

[![Diễn đàn nhà phát triển Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->