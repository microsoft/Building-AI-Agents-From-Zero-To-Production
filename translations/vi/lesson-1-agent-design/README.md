# Bài học 1&#58; Thiết kế tác tử AI

Trong bài học này, bạn sẽ thiết kế một trợ lý cho tuần làm việc đầu tiên của một nhà phát triển&#46; Bạn sẽ chọn loại tác tử, quyết định ai phụ trách điều phối giữa các chuyên gia và ghép từng nhiệm vụ hội nhập với các công cụ và dữ liệu cần thiết&#46;

> **Trước khi bắt đầu khóa học.** Bài học đầu tiên này mang tính khái niệm — không có mã nào cần chạy&#46;
> Từ [Bài học 2](../lesson-2-agent-development/README.md) trở đi, bạn sẽ cần&#58; một gói đăng ký **Azure
> có quyền truy cập vào** Microsoft Foundry **một**, đã triển khai **`gpt-5.1` mô hình**
> (`gpt-5-codex` cho các tác vụ lập trình), **Python 3.12+**, và **Azure CLI**
> (`az login`)&#46; Xem [Những gì bạn cần](../README.md#what-you-need) trong README của khóa học để biết đầy đủ
> danh sách và liên kết&#46;

## Tác tử AI là gì?

![Tác tử AI là gì?](../../../translated_images/vi/what-are-ai-agents.47a544a1d03481ab.webp)

Tác tử sử dụng mô hình và chỉ dẫn để quyết định cách thực hiện một tác vụ&#46; Ví dụ&#58; khi nhân viên mới hỏi “Ai quản lý nhóm của tôi?”, tác tử dành cho nhân viên nên tra cứu câu trả lời thay vì đoán&#46;

- **Mô hình và chỉ dẫn:** Mô hình diễn giải yêu cầu; các chỉ dẫn giải thích nhiệm vụ của nó và khi nào cần tra cứu danh bạ&#46;
- **Công cụ:** Công cụ cho phép tác tử thực hiện việc gì đó bên ngoài mô hình, chẳng hạn như tìm kiếm tệp hoặc gọi API để lấy các vấn đề đang mở&#46;
- **Trạng thái hội thoại:** Trạng thái lưu giữ ngữ cảnh giữa các lượt trao đổi&#46; Việc ghi nhớ điều gì đó qua những cuộc hội thoại riêng biệt đòi hỏi phải có thiết kế lưu trữ và truy xuất rõ ràng; điều này không tự động xảy ra&#46;

## Chọn loại tác tử

Trước khi chọn công cụ, hãy quyết định mức độ bạn cần tự quản lý tác tử&#46; Microsoft mô tả các
loại tác tử trong từng nền tảng, vì vậy tác tử prompt của Foundry và tác tử khai báo của Microsoft 365
không phải là những tên gọi có thể dùng thay thế cho nhau&#46; Hãy bắt đầu bằng câu hỏi về môi trường sản xuất&#58; **ai phụ trách việc điều phối
và môi trường chạy — Microsoft hay bạn?** Điều phối là logic lựa chọn lời gọi mô hình tiếp theo,
công cụ, chuyên gia hoặc bước phê duyệt&#46; Dịch vụ lưu trữ được quản lý không nhất thiết có nghĩa là Microsoft sở hữu
logic đó&#58; tác tử được lưu trữ chạy mã của bạn trên hạ tầng do Foundry quản lý&#46;

### Bắt đầu từ nền tảng và ranh giới quyền sở hữu

Dùng phần tổng quan này để khớp mức độ kiểm soát với tình huống hội nhập của bạn, thay vì
mặc định chọn phương án linh hoạt nhất&#46;

| Nền tảng và tùy chọn | Bạn cung cấp | Ai phụ trách điều phối và thực thi? | Chọn khi |
|---|---|---|---|
| **Foundry Agent Service&#58; tác tử prompt** | Một mô hình, chỉ dẫn và công cụ được hỗ trợ, được lưu dưới dạng cấu hình có phiên bản | Foundry chạy tác tử và điều phối mô hình cùng các công cụ; bạn gọi tác tử thông qua Responses API | Chỉ dẫn và các công cụ được hỗ trợ đáp ứng tác vụ, không cần mã môi trường chạy tùy chỉnh |
| **Foundry Agent Service&#58; tác tử prompt dựa trên giọng nói** | Cấu hình của tác tử giọng nói | Foundry quản lý việc điều phối; các ứng dụng khách kết nối thông qua Voice Live | Bạn cần tương tác bằng lời nói theo thời gian thực mà không phải lưu trữ phần điều phối giọng nói |
| **Foundry Agent Service&#58; tác tử được lưu trữ** | Mã và framework của bạn, được đóng gói thành container | Bạn sở hữu logic ứng dụng; Foundry cung cấp điểm cuối, danh tính, khả năng mở rộng, phiên và khả năng quan sát | Bạn cần điều phối tùy chỉnh, middleware, trạng thái, phân nhánh, phê duyệt của con người hoặc luồng đa tác tử |
| **Microsoft 365 Copilot&#58; tác tử khai báo** | Chỉ dẫn, kiến thức và hành động | Copilot cung cấp bộ điều phối và các mô hình, không cần lưu trữ công cụ thực thi bổ sung | Bạn muốn mở rộng Copilot trong phạm vi cơ chế điều phối và các biện pháp kiểm soát Microsoft 365 hiện có |
| **Microsoft 365 Copilot&#58; tác tử công cụ tùy chỉnh** | Các mô hình và cơ chế điều phối của bạn | Bạn sở hữu công cụ thực thi và tự thu xếp nơi lưu trữ bên ngoài Microsoft 365 | Bạn cần quy trình phức tạp hoặc tự chủ, hay khả năng cộng tác giữa các tác tử |

Khóa học này sử dụng **Microsoft Foundry**. Tác tử được lưu trữ có thể sử dụng Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK hoặc một framework khác; container là ranh giới triển khai,
không phải yêu cầu phải dùng một thư viện điều phối cụ thể&#46; Khả năng phục hồi cho tác tử được lưu trữ chạy lâu
đã được cung cấp rộng rãi vào ngày **28 tháng 10 năm 2026**. Việc cung cấp tính năng đó không tự động giúp mọi
ứng dụng có khả năng phục hồi&#58; hãy đưa việc khôi phục và xử lý hành động trùng lặp vào thiết kế của bạn&#46;

Gọi trực tiếp **Responses API** là một lựa chọn khác khi ứng dụng của bạn sở hữu phần
định nghĩa và không cần tài nguyên tác tử đã lưu&#46; Đừng nhầm kiểu này với việc triển khai tác tử prompt có phiên bản hoặc ứng dụng được lưu trữ&#46; Các luồng công việc khai báo của Foundry
bản xem trước (đã ngừng hoạt động) vào
ngày 1 tháng 12 năm 2026 **; với quy trình tùy chỉnh mới, hãy dùng phương thức điều phối dựa trên mã với Microsoft**; Agent Framework trong tác tử được lưu trữ&#46;
Hãy xem bộ khung thực thi Microsoft Copilot là một lựa chọn môi trường chạy

### Bộ khung thực thi

Microsoft Copilot **cung cấp vòng lặp tác tử do Microsoft quản lý&#46; Nó chọn các bước khi** công việc tiến triển, gọi công cụ, áp dụng kỹ năng có thể tái sử dụng, thao tác với tệp trong môi trường hộp cát và
giao phần việc có giới hạn cho các tác tử con tích hợp sẵn&#46; Đây không phải loại tác tử Foundry thứ tư&#46;
Trong Foundry, bộ khung thực thi đã bước vào

bản xem trước công khai vào ngày 28 tháng 10 năm 2026 **Hãy chọn nó cho một**. tác tử prompt
**cần thực hiện nhiều bước với công cụ, kỹ năng, tệp hoặc lệnh mà không bắt nhóm của bạn phải vận hành** vòng lặp&#46; Tài nguyên này vẫn là tác tử prompt, được gọi thông qua điểm cuối Responses API riêng của tác tử&#46; Các khả năng bao gồm công cụ hệ thống tệp, shell, tìm nạp web và tác tử con,
các kỹ năng được đóng gói trong
thư mục và công cụ MCP tương thích&#46; Mỗi cuộc hội thoại có một không gian làm việc hộp cát
riêng biệt&#46; `SKILL.md` Điểm chính
Trong Foundry, chỉ chọn bộ khung thực thi Microsoft Copilot

> **bản xem trước:** khi **(tạo tác tử; không hỗ trợ chuyển đổi tác tử hiện có&#46; Môi trường chạy này không hỗ trợ mô hình do bạn tự cung cấp&#46;)** Microsoft không khuyến nghị dùng bản xem trước cho khối lượng công việc sản xuất&#46;
> So sánh hai môi trường chạy trong
> phòng thực hành tác tử đã lưu

trước tiên, hãy yêu cầu một tác tử prompt mặc định lập danh sách kiểm tra, sau đó yêu cầu bộ khung thực thi lưu danh sách và đọc lại ở lượt tiếp theo&#46; [Copilot Studio cũng cung cấp bộ khung thực thi Microsoft Copilot bên cạnh bộ khung tiêu chuẩn&#46;](../lesson-2-agent-development/saved-agents/README.md):
Tính năng tạo bằng ngôn ngữ tự nhiên

bản xem trước
thay thế việc tạo chủ đề tường minh; kỹ năng thay thế **(công cụ prompt, còn hook thay thế chủ đề để xử lý hành vi trong vòng đời&#46; Tính năng này bao gồm Code)** Interpreter tích hợp và bộ nhớ
bản xem trước
với hình thức tính phí theo mức sử dụng trong **(Copilot Credits)**, Bản xem trước nâng cấp của **Studio**.
có thể tạo tác tử bộ khung thực thi mới từ tác tử tiêu chuẩn; đừng **(cho rằng các giới hạn lựa chọn của Foundry được áp dụng giống hệt trên mọi nền tảng&#46;)** Tách biệt các quyết định sản xuất
Chọn vòng lặp do Microsoft quản lý khi hành vi được hỗ trợ là đủ&#46; Chọn tác tử được lưu trữ

### khi bạn cần sở hữu framework, cơ chế điều phối, middleware, phần phụ thuộc hoặc mô hình quy trình&#46;

Trong cả hai trường hợp, hãy xem xét danh tính, quyền của công cụ, ranh giới phê duyệt, theo dõi và chi phí trước khi
triển khai&#46; Môi trường chạy được quản lý không xóa bỏ trách nhiệm đối với những gì công cụ của bạn thực hiện&#46;
Đối với người dùng Microsoft 365, tác tử khai báo kế thừa các biện pháp kiểm soát bảo mật, tuân thủ và AI có trách nhiệm của Microsoft 365&#46; Tác tử công cụ tùy chỉnh cho bạn quyền kiểm soát nhưng trách nhiệm bảo mật
và tuân thủ của công cụ thực thi vẫn thuộc về bạn&#46; Tác tử Foundry cũng có thể được phát hành lên Microsoft

Teams và Microsoft 365 Copilot&#58; nơi người dùng gặp tác tử không quyết định ai sở hữu công cụ thực thi của tác tử&#46;
Điểm chính
Muốn Microsoft vận hành vòng lặp quyết định? Hãy chọn tác tử khai báo hoặc tác tử prompt của Foundry; cân nhắc bộ khung thực thi Copilot
bản xem trước

> **trong Foundry chỉ sau khi chấp nhận các:** điều khoản của bản xem trước&#46; Cần tự sở hữu vòng lặp đó? Hãy chọn tác tử công cụ tùy chỉnh hoặc tác tử được lưu trữ của Foundry&#46;
> Vì sao khóa học này sử dụng tác tử được lưu trữ **(Tác tử hội nhập nhà phát triển của bạn bao gồm các trách nhiệm về)** Tìm kiếm nhân viên
> Đề xuất nhiệm vụ

### và

Trợ lý lập trình&#46; Microsoft Agent Framework cho phép bạn tự quản lý việc định tuyến, **chuyển giao và điều phối đa tác tử thay vì phụ thuộc vào một vòng lặp được quản lý cố định&#46;**, **Đây là** lý do Bài học 4 triển khai một tác tử được lưu trữ
**Việc triển khai đó chủ ý bắt đầu với một tác tử sử dụng công cụ, phụ trách tìm kiếm nhân viên, học tập và lập trình, chứ chưa phải toàn bộ quy trình chuyên gia; Bài học 2–3** hướng dẫn chuyển giao, còn Bài học 7 bổ sung các tác tử ngang hàng kết nối qua mạng&#46; Tác tử được lưu trữ duy trì lộ trình đến khả năng
điều phối tùy chỉnh mà không yêu cầu bạn tự quản lý hạ tầng lưu trữ&#46; **Trường hợp sử dụng tác tử AI của chúng ta
Chúng ta sẽ xây dựng gì?.** Trong khóa học này, chúng ta sẽ xây dựng một ứng dụng tác tử AI giúp các nhà phát triển mới hội nhập vào Nhóm Phát triển Tác tử AI của chúng ta
Trước khi bắt đầu phát triển, bước đầu tiên để tạo một ứng dụng tác tử AI thành công là xác định rõ các tình huống về cách chúng ta mong muốn người dùng làm việc với các tác tử AI&#46;
Với ứng dụng này, chúng ta sẽ thực hiện các tình huống sau&#58;
Tình huống 1

## Một nhân viên mới gia nhập tổ chức của chúng ta và muốn tìm hiểu thêm về nhóm mà họ tham gia cũng như cách liên hệ với nhóm&#46;

![Tình huống 2](../../../translated_images/vi/what-are-we-building.1ff3b9a752eb8570.webp)

Một nhân viên mới muốn biết nhiệm vụ đầu tiên phù hợp nhất để bắt đầu thực hiện&#46;!

Tình huống 3

Một nhân viên mới muốn tìm tài liệu học tập và mẫu mã để bắt đầu hoàn thành nhiệm vụ này&#46;

**Xác định công cụ và dịch vụ**:  Giờ đây, khi đã xác định các tình huống, bước tiếp theo là ghép chúng với các công cụ và dịch vụ mà tác tử AI cần để hoàn thành những nhiệm vụ này&#46;

**Quy trình này thuộc lĩnh vực Kỹ thuật ngữ cảnh, vì chúng ta sẽ tập trung đảm bảo các tác tử AI có đúng ngữ cảnh vào đúng thời điểm để hoàn thành nhiệm vụ&#46;:** Hãy thực hiện lần lượt từng tình huống và áp dụng thiết kế tác tử tốt bằng cách liệt kê nhiệm vụ, công cụ và kết quả mong muốn của từng tác tử&#46;

**Thiết kế tác tử:** Tình huống 1 &#45; Tác tử tìm kiếm nhân viên

## Nhiệm vụ

&#45;   Trả lời các câu hỏi về nhân viên trong tổ chức, chẳng hạn như ngày gia nhập, nhóm hiện tại, địa điểm và vị trí gần nhất&#46;

Công cụ

&#45; Kho dữ liệu về danh sách nhân viên hiện tại và sơ đồ tổ chức

![Kết quả](../../../translated_images/vi/agent-design.07edb7ae37f47803.webp)

### &#45; Có thể truy xuất thông tin từ kho dữ liệu để trả lời các câu hỏi chung về tổ chức và câu hỏi cụ thể về nhân viên&#46;

**Tình huống 2 &#45; Tác tử đề xuất nhiệm vụ** Nhiệm vụ

**&#45; Dựa trên kinh nghiệm phát triển phần mềm của nhân viên mới, đề xuất 1&#45;3 vấn đề để họ xử lý&#46;** Công cụ

**&#45; Máy chủ GitHub MCP để lấy các vấn đề đang mở và xây dựng hồ sơ nhà phát triển** Kết quả

### &#45; Đối chiếu các commit gần đây có thể xem được của nhà phát triển với những vấn đề đang mở trong kho lưu trữ họ chỉ định&#46; Nếu lịch sử hiện có quá ngắn để đưa ra đề xuất, hãy giải thích thông tin nào còn thiếu&#46;

**Tình huống 3 &#45; Tác tử trợ lý lập trình** Nhiệm vụ

**&#45; Dựa trên các vấn đề đang mở do tác tử &#34;Đề xuất nhiệm vụ&#34; gợi ý, nghiên cứu và cung cấp tài liệu, đồng thời tạo đoạn mã để hỗ trợ nhân viên&#46;** Công cụ

**&#45; Microsoft Learn MCP để tìm tài liệu; mô hình lập trình để tạo các đoạn mã tùy chỉnh&#46;** Kết quả

### &#45; Nếu bạn yêu cầu trợ giúp lập trình thêm, quy trình sẽ dùng Microsoft Learn MCP để

**tìm tài liệu, sau đó chuyển giao cho Tác tử lập trình để tạo các đoạn mã kèm giải thích&#46;** Mẫu lập trình được cung cấp tạo mã bằng mô hình; mẫu không chạy mã đó trong Code

**Interpreter&#46;** Thiết kế kiến trúc ứng dụng tác tử

**Giờ đây, khi đã xác định từng tác tử, hãy tạo sơ đồ kiến trúc để giúp chúng ta hiểu cách các tác tử phối hợp với nhau hoặc hoạt động riêng biệt tùy theo nhiệm vụ&#58;** Kiến trúc tác tử
Trong Bài học 2, tác tử đề xuất nhiệm vụ từ GitHub chạy riêng&#46; Sao chép vấn đề được đề xuất vào quy trình hội nhập nếu bạn muốn được hỗ trợ nghiên cứu hoặc lập trình vấn đề đó&#46; Bản thân quy trình sẽ định tuyến giữa các chuyên gia về nhân viên, học tập và lập trình&#46;
Các bước tiếp theo
Giờ đây, khi đã thiết kế từng tác tử và hệ thống tác tử, hãy chuyển sang bài học tiếp theo để phát triển từng tác tử này&#46;

## Tài nguyên

Tổng quan về Foundry Agent Service

![Tác tử prompt trong Foundry Agent Service](../../../translated_images/vi/agent-architecture.4fd5efa371e77a3c.webp)

Sử dụng bộ khung thực thi Microsoft Copilot với tác tử prompt

## bản xem trước

Thông báo về bộ khung thực thi Microsoft Copilot và khả năng phục hồi của tác tử được lưu trữ!

## Tác tử trong Copilot Studio được hỗ trợ bởi bộ khung thực thi Microsoft Copilot

- [So sánh tác tử khai báo và tác tử công cụ tùy chỉnh cho Microsoft 365 Copilot](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Tích hợp Microsoft Agent Framework với Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Ngừng cung cấp và di chuyển quy trình khai báo của Foundry (Khả năng phục hồi cho tác tử được lưu trữ chạy lâu)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tiếp theo](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Bài học 2 — Phát triển tác tử](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Bài học 2 — Phát triển tác tử](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Bài học 2 — Phát triển tác tử](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Bài học 2 — Phát triển tác tử](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Bài học 2 — Phát triển tác tử](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Tiếp theo:** [Bài học 2 — Phát triển tác tử](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->