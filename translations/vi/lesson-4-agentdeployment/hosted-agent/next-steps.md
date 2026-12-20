# Sau khi triển khai

Hãy kiểm tra phiên bản tác tử của bạn đang **hoạt động** trong cổng Foundry trước khi bắt đầu
[backend ChatKit của Bài học 4](../README.md#3-start-the-chatkit-backend). Việc tạo một phiên bản sẽ bắt đầu
quá trình cấp phát; không có `start` lệnh riêng.

Lộ trình được khuyến nghị `azd` triển khai mã lên một **hiện có** dự án. Tùy chọn `infra/`
Các tệp Bicep chỉ cấp phát một registry và nhóm tài nguyên; chúng **không** tạo dự án Foundry
hoặc gán quyền cho registry hay triển khai mã tác tử. Chúng không được dùng bởi `azure.yaml`.

Khi hoàn tất, hãy xóa các phiên bản tác tử dùng trong bài tập và mọi ảnh bạn đã tạo. Chỉ xóa một nhóm tài
nguyên nếu nhóm đó chỉ dành riêng cho bài tập này. Không xóa dự án Foundry dùng chung, bản triển khai mô hình
hoặc kho vectơ của nhân viên.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->