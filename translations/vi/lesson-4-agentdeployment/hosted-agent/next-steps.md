# Sau khi triển khai

Hãy kiểm tra xem phiên bản tác tử của bạn đã **hoạt động** trong cổng Foundry trước khi bắt đầu
[Phần phụ trợ ChatKit của Bài học 4](../README.md#3-start-the-chatkit-backend). Việc tạo phiên bản sẽ bắt đầu
quá trình cấp phát; không có lệnh `start` riêng.

Được khuyến nghị `azd` đường dẫn triển khai mã đến một **hiện có** dự án. Tùy chọn `infra/`
các tệp Bicep chỉ cấp phát một registry và nhóm tài nguyên; chúng **không** tạo một Foundry
dự án, gán quyền cho registry hoặc triển khai mã tác tử. Chúng không được sử dụng bởi `azure.yaml`.

Khi hoàn tất, hãy xóa các phiên bản tác tử đào tạo và mọi hình ảnh bạn đã tạo. Xóa một nhóm tài nguyên
chỉ khi nhóm đó được dành riêng cho bài tập này. Không xóa dự án Foundry dùng chung, mô hình
triển khai hoặc kho lưu trữ vector nhân viên.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->