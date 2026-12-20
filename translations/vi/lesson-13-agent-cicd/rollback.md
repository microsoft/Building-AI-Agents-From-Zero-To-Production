# Khôi phục phiên bản trước cho tác tử được lưu trữ

Phiên bản của tác tử được lưu trữ là bất biến và số phiên bản không bao giờ được dùng lại. Vì vậy, khôi phục phiên bản trước là một thay đổi **định tuyến**: để trỏ endpoint của tác tử đến phiên bản gần nhất hoạt động tốt. Không có gì được dựng lại hoặc triển khai lại, và phiên bản lỗi vẫn khả dụng để chẩn đoán.

> **Trạng thái:** đã kiểm tra ngày 10 tháng 12 năm 2026 với azd 1.40.2 và `azure.ai.agents` extension 1.3.1. Một số phần trong hướng dẫn Learn về CI/CD cho tác tử được lưu trữ được đánh dấu là **(bản xem trước)**, nên các lệnh và kết quả có thể thay đổi. Runbook này thuộc [Bài học 13](README.md).

## Trước khi bắt đầu

Bạn cần ba thứ:

- Tên **tác tử** (tên `name` của dịch vụ trong `azure.yaml`) và **tên dịch vụ** (khóa bên dưới `services:`). Trong bài học, chúng là `dev-onboarding` cho cả hai. Các `azd ai agent` lệnh sử dụng tên dịch vụ. azd dừng với thông báo `no azure.ai.agent service named '<agent-name>' found in azure.yaml` khi bạn cung cấp tên tác tử khác với tên dịch vụ. Các URL yêu cầu bên dưới sử dụng tên tác tử.
- Số **phiên bản gần nhất hoạt động tốt**. Tóm tắt công việc của lần chạy thất bại liệt kê phiên bản đó dưới dạng `Previous version`. Bạn cũng có thể xem phiên bản này trong cổng Foundry.
- Môi trường azd dành cho giai đoạn bạn đang khắc phục, được tạo bằng `azd env new` hoặc được chọn bằng `azd env select <environment>`, cùng thông tin xác thực đã đăng nhập cho dự án.

## 1. Ghim endpoint vào phiên bản tốt

Endpoint phục vụ phiên bản mới nhất, trừ khi có bộ chọn phiên bản quy định khác. Thêm bộ chọn vào dịch vụ trong `azure.yaml`. Dùng số phiên bản cụ thể, một quy tắc duy nhất và 100 phần trăm lưu lượng. azd không thay thế các tham chiếu `${VAR}` bên trong khối này.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

Áp dụng cấu hình. Thao tác này không tạo phiên bản mới:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Bước **Khôi phục phiên bản trước** của pipeline tự động thực hiện việc tương tự nếu một bước sau khi đưa phiên bản lên thất bại, đồng thời đưa ra cảnh báo. Bước đó chỉ khôi phục phiên bản trước. Bước này không bao giờ xóa phiên bản ứng viên.

## 2. Kiểm tra endpoint đang phục vụ phiên bản nào

Đọc lại bộ chọn. Kết quả phải hiển thị một quy tắc cho phiên bản tốt, với 100 phần trăm lưu lượng:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Sau đó xác nhận bằng một yêu cầu thực tế. Gửi một yêu cầu **không có** phiên, vì phiên đã được ghim vào một phiên bản sẽ tiếp tục dùng phiên bản đó trong khi tài nguyên tính toán của phiên còn chạy. Phản hồi cho biết phiên bản đã trả lời trong `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

Cuối cùng, chạy lại các trường hợp kiểm thử smoke giống như pipeline thực hiện ([Bước 2 của bài học](README.md#step-2-replay-the-smoke-cases)). Chúng không gửi phiên bản nào, nên kiểm thử tuyến mà ứng dụng khách của bạn sử dụng.

## 3. Tìm hiểu những ai vẫn đang dùng phiên bản lỗi

- **Các yêu cầu mới** đi theo endpoint, nên chúng sẽ đến phiên bản tốt ngay khi cập nhật thành công.
- **Các phiên được ghim vào một phiên bản** tiếp tục chạy trên phiên bản đó. Sau thời gian chờ không hoạt động (mặc định là 15 phút) phiên như vậy sẽ tiếp tục trên phiên bản của endpoint.

## 4. Khắc phục triệt để

Ghim lại chỉ là giải pháp tạm thời. Khi đã biết nguyên nhân, hãy triển khai bản sửa lỗi qua pipeline:

1. Hoàn tác hoặc sửa thay đổi trên `main`. Sau đó pipeline triển khai một phiên bản **mới** , ghim môi trường production vào phiên bản hiện đang hoạt động, kiểm thử smoke phiên bản ứng viên và đưa phiên bản đó lên sau khi được phê duyệt.
2. Không chạy lại quy trình làm việc của một lần chạy gắn với commit cũ. Bước đầu tiên của quy trình sẽ dừng có chủ đích khi `main` có commit mới hơn, vì vậy một lần chạy cũ không bao giờ có thể ghi đè bản phát hành mới hơn.
3. Ghi số phiên bản và lý do vào bản ghi phát hành (yêu cầu kéo hoặc vấn đề). Việc ghim lại thủ công không được lưu trong git, vì pipeline chỉ chỉnh sửa `azure.yaml` trong bản sao trên runner.

## Chỉ xóa phiên bản lỗi để dọn dẹp

Xóa phiên bản không phải là khôi phục phiên bản trước, vì thao tác này không thay đổi phiên bản mà endpoint phục vụ. Sau khi endpoint đã được ghim an toàn và không còn cần phiên bản đó, chỉ xóa phiên bản ấy:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Nếu không có `--version`, lệnh này sẽ xóa toàn bộ tác tử và tất cả phiên bản của nó. `--force` kết thúc các phiên đang hoạt động và là yêu cầu xác nhận khi bạn chạy với `--no-prompt`.

## Khi tuyến không thay đổi

| Triệu chứng | Nguyên nhân có thể | Cách xử lý |
| --- | --- | --- |
| `endpoint update` yêu cầu bạn xác nhận một thay đổi | azd yêu cầu xác nhận cho một thay đổi có thể gây lỗi tương thích. `--force` bỏ qua bước xác nhận. | Đọc thông báo, rồi truyền `--force` nếu đó là thay đổi bạn định thực hiện. |
| `endpoint show` vẫn liệt kê phiên bản lỗi | Quy tắc chưa được lưu trong `azure.yaml` mà azd đã đọc. | Kiểm tra xem bạn đang ở trong thư mục của tác tử và tên dịch vụ có khớp không, rồi cập nhật lại. |
| Các yêu cầu vẫn đến từ phiên bản lỗi | Bên gọi đang sử dụng một phiên đã được ghim vào phiên bản đó. | Bắt đầu phiên mới hoặc chờ hết thời gian chờ không hoạt động. |
| `azd ai agent show` thất bại | Lệnh đọc các giá trị mà `azd deploy` ghi vào môi trường azd, nhưng môi trường này chưa có giá trị nào. | Dùng `azd ai agent endpoint show`. Cách này hoạt động trên môi trường mới. |
| Pipeline không khôi phục phiên bản | Lỗi xảy ra trước khi đưa phiên bản lên, nên production chưa bao giờ được chuyển đổi. | Không cần làm gì. Kiểm tra endpoint để chắc chắn. |

## Xem thêm

- [Bài học 13: Triển khai tác tử bằng CI/CD](README.md)
- [Quản lý tác tử được lưu trữ](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Đưa tác tử được lưu trữ lên production bằng Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->