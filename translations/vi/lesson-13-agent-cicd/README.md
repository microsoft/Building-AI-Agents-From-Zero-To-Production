# Bài học 13: Phát hành tác nhân bằng CI/CD/CD

Trong Bài học 4 và 5, bạn đã triển khai tác nhân Developer Onboarding thủ công bằng `azd deploy`. Cách đó ổn cho bản phát hành đầu tiên. Nhưng đến lần thứ mười thì không: không ai nhớ phiên bản nào đang hoạt động, không ai chạy lại các bước kiểm tra, và thay đổi prompt lỗi đến tay người dùng trước khi có ai đọc nó.

Trong bài học này, bạn thiết lập một quy trình cho cùng tác nhân. Mọi pull request đều được đánh giá. Mọi lần hợp nhất đều được build, kiểm thử, triển khai lên staging, kiểm tra smoke test và chỉ phát hành lên production sau khi có người phê duyệt. Bạn nhận được hai workflow GitHub Actions sẵn sàng sao chép, một tệp smoke test có thể chạy lại trên máy tính, một bài đánh giá nhỏ và quy trình rollback.

> **Trạng thái:** đã kiểm tra ngày 10 tháng 12 năm 2026. Lệnh `azd ai eval` lệnh (phần mở rộng `azure.ai.evaluations` 1.0.0-beta.2) và `microsoft/ai-agent-evals` GitHub Action **Beta**, và một số phần trong hướng dẫn CI/CD của Learn dành cho tác nhân được lưu trữ được đánh dấu là **(bản xem trước)**. Lệnh và đầu ra có thể thay đổi. Các trang Learn được liệt kê trong [Nguồn](#sources).

> **Nội dung đã xác thực:** các bài kiểm thử ngoại tuyến trong `tests/test_agent_cicd.py` và `actionlint` kiểm tra cả hai mẫu workflow. Các lệnh mà workflow chạy đã được chạy lại thủ công trên một dự án Microsoft Foundry dùng thử với azd 1.40.2 và `azure.ai.agents` 1.3.1. **Không chạy workflow nào trên GitHub-hosted, và `azd pipeline config` chưa được chạy.** Danh sách đầy đủ nằm trong [Nội dung đã xác thực](#what-is-validated).

## Mục tiêu học tập

Sau bài học này, bạn có thể:

- Giải thích cách phát hành một tác nhân khác với phát hành một ứng dụng thông thường.
- Thiết lập đăng nhập không cần mật khẩu từ GitHub vào Azure (OIDC), và biết chính xác lệnh `azd pipeline config` tạo ra.
- Chặn pull request dựa trên tỷ lệ đạt của bài đánh giá bằng `azd ai eval`.
- Triển khai lên staging, chạy smoke test và phát hành lên production sau khi được phê duyệt, mà không gửi lưu lượng đến phiên bản chưa được kiểm thử.
- Rollback bằng cách trỏ endpoint đến một phiên bản đã biết là tốt.
- Giữ cho quy trình tiết kiệm chi phí, an toàn với pull request từ fork và được bảo vệ trước các cuộc tấn công chuỗi cung ứng.

## Điều kiện tiên quyết

| Bạn cần | Lý do |
| --- | --- |
| Tác nhân được lưu trữ của Bài học 4, đã được triển khai ít nhất một lần | Quy trình triển khai `lesson-4-agentdeployment/hosted-agent`. |
| [Bài học 3](../lesson-3-agent-evals/README.md) (các bài đánh giá) | Cổng kiểm tra dùng lại ý tưởng về các bộ đánh giá được chấm điểm bởi mô hình giám khảo. |
| Một kho lưu trữ GitHub mà bạn có quyền quản trị, cùng các môi trường | Môi trường lưu trữ phê duyệt và biến theo từng giai đoạn. Với gói GitHub Free, môi trường chỉ dành cho kho lưu trữ công khai. |
| Azure Developer CLI (`azd`) 1.40.2 trở lên | Các mẫu ghim phiên bản 1.40.2. |
| Phần mở rộng `azure.ai.agents` phần mở rộng (1.3.1) | Cài đặt bằng `azd extension install azure.ai.agents --version 1.3.1`. |
| Phần mở rộng `azure.ai.evaluations` phần mở rộng (**Beta**, 1.0.0-beta.2) | Cài đặt bằng `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Phần mở rộng `microsoft.foundry` không bao gồm gói này, vì vậy hãy cài đặt riêng. |
| Python 3.13 | Các bài kiểm thử của tác nhân Bài học 4 chạy trên 3.13 trong CI. |
| GitHub CLI (`gh`) | Thiết lập biến và xác minh các ghim phiên bản action. |
| `jq` và `yq` (không bắt buộc) | Chạy lại các bước workflow trên máy của bạn. Các mẫu dùng những bản sao đã có trên GitHub-hosted runner. |
| Quyền tạo đăng ký ứng dụng Microsoft Entra và gán vai trò trên dự án Foundry | OIDC cần một danh tính cho quy trình. Hãy hỏi quản trị viên nếu bạn không thể tự tạo. |

Các mẫu đọc tên triển khai mô hình từ biến `MODEL_DEPLOYMENT` , và khóa học sử dụng `gpt-5.1` cho chat và cho mô hình giám khảo đánh giá. Mô hình ngừng hoạt động theo lịch đã công bố, vì vậy hãy kiểm tra [lịch ngừng hoạt động của mô hình](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) trước khi chọn một triển khai cho quy trình sẽ chạy trong nhiều tháng.

## Phát hành tác nhân khác với phát hành ứng dụng như thế nào

Quy trình tác nhân có các giai đoạn giống mọi quy trình khác: build, kiểm thử, triển khai, phát hành. Điểm khác biệt là điều mỗi giai đoạn có thể đảm bảo.

| Mối quan tâm | Quy trình ứng dụng thông thường | Quy trình tác nhân |
| --- | --- | --- |
| Ý nghĩa của việc kiểm thử đạt | Cùng đầu vào, cùng đầu ra. Bạn xác nhận sự trùng khớp. | Cùng một prompt nhưng mỗi lần lại có cách diễn đạt khác nhau. **Các trường hợp smoke test** xác nhận các chuỗi con không phân biệt chữ hoa chữ thường, không quá khắt khe để chứng minh tác nhân đang hoạt động và đúng phạm vi. Một bài **đánh giá** chấm điểm chất lượng: mô hình giám khảo chấm câu trả lời trên một tập dữ liệu, và cổng kiểm tra dựa trên tỷ lệ đạt chứ không phải "tất cả đều xanh". |
| Điều thay đổi mà không cần commit | Hầu như không có gì: các phần phụ thuộc được khóa phiên bản. | Phiên bản triển khai mô hình (ngừng hoạt động, hạn mức thay đổi), endpoint công cụ và nội dung kho vector cũng thay đổi. Cùng một commit có thể hoạt động khác đi vào tuần sau, vì vậy hãy chạy kiểm tra theo lịch nữa ([Bài học 12](../lesson-12-production-monitoring/README.md)). |
| Triển khai và phát hành | Triển khai cũng chính là phát hành. | `azd deploy` tạo một phiên bản tác nhân mới, bất biến **phiên bản**. Endpoint của tác nhân phục vụ phiên bản mới nhất, trừ khi bạn ghim một phiên bản cụ thể. Phát hành là một thay đổi định tuyến, vì vậy trước tiên hãy ghim phiên bản production. |
| Rollback | Triển khai lại bản build cũ. | Trỏ endpoint đến một phiên bản cũ hơn. Các phiên bản vẫn còn đó cho đến khi bạn xóa chúng, và số phiên bản không bao giờ được dùng lại. |
| Danh tính | Một danh tính triển khai. | Danh tính của quy trình thực hiện triển khai. Danh tính riêng của mỗi tác nhân gọi mô hình và công cụ khi chạy. Chỉ cấp cho từng danh tính những vai trò cần thiết. |
| Môi trường | Thường là một ứng dụng với nhiều slot. | Learn khuyến nghị dùng một dự án Foundry cho mỗi môi trường. |
| Chi phí cho một lần chạy kiểm thử | Phút CPU. | Cả token mô hình nữa. Bài đánh giá gồm năm hàng dùng khoảng 10 đến 12 nghìn token của mô hình giám khảo và mất khoảng một phút khi chạy lại cho bài học này. |

## Nội dung bài học

| Đường dẫn | Nội dung |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push lên `main`: build và kiểm thử, triển khai lên staging, chạy smoke test, rồi phát hành lên production sau khi được phê duyệt. |
| `workflows/evaluate-agent.yml` | Cổng kiểm tra pull request: kiểm tra ngoại tuyến cho mọi người, đánh giá trực tiếp cho pull request từ cùng kho lưu trữ. |
| `smoke-cases.json` | Năm trường hợp smoke test có thể chạy lại, theo định dạng mà workflow smoke test của khóa học sử dụng. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Định nghĩa bài đánh giá và tập dữ liệu gồm năm hàng. |
| `evals/evidence.jq` | Tạo tạo phẩm bằng chứng từ danh sách cho phép, để câu trả lời của tác nhân không bao giờ rời khỏi lần chạy. |
| `rollback.md` | Quy trình rollback. |

Các workflow nằm trong thư mục này, không nằm trong `.github/workflows/`, nên chúng không bao giờ chạy trong kho lưu trữ của khóa học. Sao chép chúng vào kho lưu trữ của bạn để sử dụng ([bước 5](#step-5-copy-and-adapt-the-templates)).

## Tổng quan quy trình

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Cổng kiểm tra | Vị trí | Điều kiện khiến quy trình dừng |
| --- | --- | --- |
| Kiểm thử đơn vị | `build-test`, `offline-checks` | Bất kỳ bài kiểm thử nào của tác nhân thất bại hoặc tác nhân không có bài kiểm thử. |
| `azd ai agent doctor --local-only` | `build-test` | Định nghĩa dự án hoặc các tệp đóng gói bị lỗi. Không cần đăng nhập Azure. |
| Các trường hợp smoke test | `deploy-staging`, `promote-production` | Phiên bản đã triển khai không phản hồi hoặc vượt khỏi phạm vi vai trò. |
| Tỷ lệ đạt của bài đánh giá | `live-eval` | Dưới 80 phần trăm số hàng đạt. |
| Phê duyệt môi trường | `evaluation`, `production` | Người đánh giá bắt buộc chưa phê duyệt. |
| Kiểm tra phiên bản đang được phục vụ | `promote-production` | Endpoint không phục vụ phiên bản bạn vừa phát hành. |

## Bước 1: Chạy các bước kiểm tra trên máy của bạn

Chạy những gì `build-test` job chạy, để quy trình đỏ không làm bạn bất ngờ.

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

Sau đó chạy kiểm tra dự án ngoại tuyến. Không cần đăng nhập: các giá trị giữ chỗ thay cho dự án Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Lệnh trả về 0 khi có ít nhất một bước kiểm tra đạt và không có bước nào thất bại, 1 khi có bất kỳ bước nào thất bại, và 2 khi tất cả bước kiểm tra đều bị bỏ qua. `azd env new` đặt môi trường mới làm môi trường mặc định, vì vậy khi hoàn tất, hãy xóa thư mục `.azure/offline` và chạy `azd env select <your-environment>` để quay lại môi trường của bạn.

## Bước 2: Chạy lại các trường hợp smoke test

`smoke-cases.json` có cùng định dạng với tệp mà workflow smoke test của khóa học sử dụng. Mỗi trường hợp gửi một prompt đến endpoint Responses của tác nhân và kiểm tra câu trả lời:

| Điều kiện xác nhận | Ý nghĩa |
| --- | --- |
| `status` | Mã trạng thái HTTP phải khớp. |
| `contains_any` | Ít nhất một trong các từ phải xuất hiện. |
| `contains_all` | Tất cả các từ phải xuất hiện. |
| `contains_none` | Không từ nào được xuất hiện. |

Đối chiếu không phân biệt chữ hoa chữ thường, nên chấp nhận được khi tác nhân diễn đạt lại câu trả lời. `save_response_id_as` và `use_previous_response_id` nối chuỗi hai lượt, đó là cách `threading-turn-2` kiểm tra xem tác nhân có nhớ điều bạn đã nói hay không.

Giữ số lượng trường hợp smoke test ít và chi phí thấp. Chúng chứng minh tác nhân đang hoạt động và đúng phạm vi. Bài đánh giá mới chấm chất lượng.

Quy trình chạy các trường hợp này bằng action `JFolberth/ai-smoketest` . Bạn có thể chạy cùng tập lệnh runner, ghim vào cùng commit, trên máy tính của mình. Trước tiên hãy triển khai tác nhân và đọc phiên bản vừa được tạo:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Đầu ra của `show` bao gồm các ID, vì vậy chỉ đọc những trường bạn cần: `name`, `version` và `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

Thay `--agent-version 1` bằng phiên bản `show` được báo cáo. Bỏ cờ này để kiểm thử phiên bản mà endpoint đang phục vụ. Đặt `FOUNDRY_PROJECT_ENDPOINT` thành `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Xóa `smoke-tests.py` khi hoàn tất. Đây là bản sao đã tải xuống, không thuộc bài học.

## Bước 3: Cho phép GitHub đăng nhập Azure mà không cần bí mật

OpenID Connect (OIDC) cho phép workflow đổi một token GitHub có thời hạn ngắn lấy một token Azure. Bạn không lưu mật khẩu nào. Azure tin cậy một **thông tin xác thực liên kết** quy định rằng: token từ kho lưu trữ này, với chủ thể này, có thể hoạt động với tư cách ứng dụng này. Action `azure/login` thực hiện việc trao đổi. `azd config set auth.useAzCliAuth true` sau đó khiến azd dùng lại phiên Azure CLI đó.

Có hai cách tạo danh tính:

| | `azd pipeline config` | Thủ công (cổng thông tin hoặc `az`) |
| --- | --- | --- |
| Công sức | Một lệnh tương tác. | Nhiều bước hơn. |
| Vai trò | Theo mặc định, cấp Contributor và User Access Administrator. `--principal-role` thay đổi các vai trò. | Bạn tự cấp các vai trò Learn liệt kê: **Foundry User** và **Contributor** trên dự án Foundry. |
| Thông tin xác thực liên kết | Chỉ có chủ thể nhánh và pull request. | Một thông tin cho mỗi chủ thể bạn sử dụng, bao gồm cả môi trường. |
| Biến | Ghi các biến của kho lưu trữ. | Bạn tự ghi chúng. |
| Phù hợp với | Học tập trong gói đăng ký sandbox. | Gói đăng ký dùng chung và production. |

### Lệnh `azd pipeline config` thực hiện

`azd pipeline config` có tương tác. Lệnh không thể chạy với `--no-prompt`, ngay cả khi azd tự bật chế độ không nhắc trong CI. Vì lệnh này làm thay đổi tenant của bạn, bài học này **đã không** chạy lệnh đó. Phần mô tả dưới đây dựa trên trợ giúp của lệnh và mã nguồn azd 1.40.2.

```bash
azd pipeline config
```

Lệnh này:

1. Tạo hoặc dùng lại (`--principal-id`, `--principal-name`), một đăng ký ứng dụng Microsoft Entra và service principal.
2. Gán vai trò cho ứng dụng. Mặc định là Contributor và User Access Administrator trên gói đăng ký của bạn, nhiều hơn rất nhiều so với nhu cầu của một quy trình triển khai.
3. Thêm thông tin xác thực liên kết với issuer `https://token.actions.githubusercontent.com` và audience `api://AzureADTokenExchange`. Các chủ thể là `repo:<owner>/<repo>:pull_request`, nhánh hiện tại của bạn và `main`.
4. Thiết lập các biến của kho lưu trữ **biến**, không phải bí mật: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` và `AZURE_CLIENT_ID`. Các ID này không phải thông tin xác thực. Bí mật chỉ đến từ `pipeline.secrets` trong `azure.yaml`.
5. Thêm một tệp khởi đầu `.github/workflows/azure-dev.yml` nếu kho lưu trữ của bạn chưa có tệp nào. Tệp đó không ghim phiên bản và có mục `id-token: write`ở cấp cao nhất, vì vậy hãy dùng các mẫu của bài học này thay thế.

Điều này **không** tạo thông tin xác thực liên kết cho các môi trường GitHub. Nếu bạn dùng azd phiên bản cũ hơn và các tham số Bicep hoặc Terraform có chứa dấu ngoặc kép, dấu gạch chéo ngược hoặc ký tự xuống dòng, hãy chạy lại sau khi nâng cấp lên azd 1.40.2, vì bản phát hành này đã thay đổi cách lưu các giá trị đó (xem ghi chú phát hành tại [Nguồn](#sources)).

Không sử dụng `--auth-type client-credentials` cho quy trình CI/CD này. Cách đó tạo ra một bí mật có thời hạn dài, chính là điều OIDC giúp tránh.

### Thêm thông tin xác thực cho môi trường

Một công việc khai báo `environment:` sẽ nhận được chủ thể OIDC `repo:<owner>/<repo>:environment:<name>`. Mỗi môi trường trong ba môi trường của các mẫu cần có thông tin xác thực liên kết riêng:

| Công việc | Môi trường | Chủ thể |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Lưu nội dung này thành `credential-production.json`, rồi lặp lại cho hai môi trường còn lại với tên và chủ thể riêng. Bước này chưa được thực hiện trong bài học:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

Sau đó cấp cho danh tính các vai trò Learn liệt kê để triển khai mã, **Foundry User** và **Contributor**, trên dự án Foundry đích. Giới hạn phạm vi gán vai trò ở cấp dự án, không phải cấp đăng ký. Việc triển khai vùng chứa cần thêm các vai trò Azure Container Registry. Hãy dùng một dự án Foundry riêng và tốt nhất là một danh tính riêng cho môi trường production.

## Bước 4: Tạo môi trường và biến

Tạo các môi trường trong **Settings** > **Environments**:

| Môi trường | Được dùng bởi | Bảo vệ |
| --- | --- | --- |
| `evaluation` | Đánh giá trực tiếp của yêu cầu kéo | Người đánh giá bắt buộc. Yêu cầu kéo từ cùng một kho lưu trữ có thể chỉnh sửa tệp quy trình, vì vậy bước phê duyệt này giúp ngăn mã chưa được đánh giá truy cập Azure. |
| `staging` | Triển khai lên staging | Nhánh triển khai: `main` chỉ. |
| `production` | Đưa lên production | Người đánh giá bắt buộc (tối đa sáu), **Ngăn tự đánh giá**, nhánh triển khai: `main` chỉ. |

Giá trị `environment:` của một công việc quyết định biến và bí mật của môi trường nào được đọc; bí mật môi trường chỉ được chuyển đến công việc sau khi vượt qua các bước phê duyệt. Vì vậy, các mẫu đọc giá trị Foundry từ từng môi trường. Ngoại lệ duy nhất là `AGENT_EVAL_ENABLED`: công việc `live-eval` có `if:` được đánh giá trước khi xác định môi trường, nên tùy chọn đó phải là một **của kho lưu trữ** .

Thêm các biến này vào **từng** môi trường, với các giá trị riêng của môi trường đó. Dùng `gh variable set` hoặc trang cài đặt:

| Tên | Giá trị |
| --- | --- |
| `AZURE_CLIENT_ID` | định danh ứng dụng của đăng ký ứng dụng (máy khách) . |
| `AZURE_TENANT_ID` | ID đối tượng thuê Entra của bạn. |
| `AZURE_SUBSCRIPTION_ID` | Đăng ký chứa dự án Foundry. |
| `AZURE_LOCATION` | Khu vực của dự án, ví dụ `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | ID tài nguyên Azure của dự án, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Tên triển khai mô hình trong dự án đó, ví dụ `gpt-5.1`. |
| `VECTOR_STORE_ID` | Kho vector mà tác tử Bài học 4 tìm kiếm. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Sau đó bật đánh giá trực tiếp. Tính năng này tắt cho đến khi bạn đặt biến kho lưu trữ sau:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Bí mật hay biến?

| Giá trị | Lưu dưới dạng | Lý do |
| --- | --- | --- |
| ID máy khách, đối tượng thuê và đăng ký | Biến (hoặc bí mật môi trường nếu tổ chức của bạn muốn dùng cách đó) | Chúng xác định danh tính. Đây không phải thông tin xác thực: chủ thể của thông tin xác thực liên kết quyết định ai có thể đăng nhập. Các mẫu đọc `secrets.X || vars.X`, nên cách nào cũng được. |
| Điểm cuối Foundry, ID dự án, tên mô hình | Biến | Cấu hình. |
| Mật khẩu, khóa, bí mật máy khách | Không lưu ở đâu cả. | OIDC loại bỏ chúng. Nếu bạn thêm một bí mật, hãy lưu dưới dạng bí mật môi trường và không bao giờ in ra. |

## Bước 5: Sao chép và điều chỉnh các mẫu

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

Thay đổi những mục này trước khi đẩy mã lên:

| Vị trí | Nội dung |
| --- | --- |
| `env:` ở đầu mỗi tệp | `AGENT_DIR`, `SERVICE` (tên dịch vụ trong `azure.yaml`), `SMOKE_CASES`, và các phiên bản được ghim. |
| `paths:` bộ lọc | Bộ lọc không thể đọc `env`, nên hãy thay đổi cả các đường dẫn được ghi trực tiếp. |
| `PASS_RATE`, `MAX_ROWS` | Ngưỡng chặn và giới hạn kích thước tập dữ liệu trong `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` cùng tập dữ liệu của riêng bạn. |

Mỗi hành động trong các mẫu đều được ghim vào SHA commit đầy đủ, kèm phiên bản trong chú thích ở cuối. Hãy tự kiểm tra từng mã ghim. Lệnh này in ra commit mà thẻ trỏ đến:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Đối với `actions/checkout` tại `v7.0.1` lệnh in ra `3d3c42e5aac5ba805825da76410c181273ba90b1`, giá trị được dùng trong các mẫu.

## Cách hoạt động của quy trình triển khai

`deploy-hosted-agent.yml` chạy khi có thay đổi được đẩy lên `main` ảnh hưởng đến tác tử, các trường hợp kiểm tra smoke hoặc quy trình, và khi được kích hoạt theo yêu cầu. Các quyền ở cấp cao nhất `permissions` đều để trống. Mỗi công việc chỉ yêu cầu những quyền cần thiết, và chỉ hai công việc triển khai mới có `id-token: write`.

### Xây dựng và kiểm thử

`build-test` không có quyền truy cập Azure. Công việc này cài đặt các phần phụ thuộc của tác tử, chạy kiểm thử đơn vị (và thất bại nếu không có kiểm thử nào, vì quy trình không có kiểm thử sẽ chẳng chặn được gì), xác thực `smoke-cases.json` bằng `jq`, rồi chạy `azd ai agent doctor --local-only` với các giá trị giữ chỗ.

### Triển khai lên staging

`deploy-staging` chạy trong `staging` môi trường, lần lượt từng lượt (`cancel-in-progress: false`, để lượt chạy mới hơn phải chờ thay vì cắt ngang quá trình triển khai). Công việc này đăng nhập bằng OIDC, rồi:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` chạy trên một runner mới, vì vậy quy trình thiết lập mọi giá trị mà `azure.yaml` của tác tử cần: đối tượng thuê, điểm cuối và ID dự án, mô hình triển khai cùng kho vector. Quy trình ghi đầu ra của `show` vào một tệp trong `$RUNNER_TEMP` và chỉ in phiên bản cùng trạng thái. Trạng thái phải là `active`. Sau đó, các trường hợp kiểm tra smoke chạy chính xác trên phiên bản đó.

Trước khi triển khai, quy trình bảo đảm rằng `azure.yaml` được liệt kê trong `.agentignore`của tác tử. azd đóng gói `azure.yaml` cùng với mã trừ khi bạn loại trừ nó, còn công việc production chỉnh sửa `azure.yaml` trong không gian làm việc của runner. Nếu không loại trừ, thay đổi định tuyến sẽ làm thay đổi gói và tạo phiên bản mới.

### Đưa lên production

`promote-production` chờ người đánh giá. Người đánh giá có thể phê duyệt vài giờ sau khi đẩy mã, nên công việc bắt đầu bằng một bước kiểm tra: nếu `main` có commit mới hơn commit mà lượt chạy này đã xây dựng, công việc sẽ dừng. Thay vào đó, hãy phê duyệt lượt chạy mới hơn. Sau đó:

1. **Tìm phiên bản hiện đang được production phục vụ.** Runner mới không có trạng thái azd cho tác tử, nên công việc truy vấn Foundry REST API để biết điểm cuối đang phục vụ phiên bản nào. Mã 404 có nghĩa đây là bản phát hành đầu tiên.
2. **Ghim production vào phiên bản đó.** Điểm cuối sẽ dùng phiên bản mới nhất trừ khi có bộ chọn phiên bản chỉ định khác, và `azd deploy` áp dụng bộ chọn trong `azure.yaml`. Vì vậy, công việc ghi quy tắc 100 phần trăm cho phiên bản hiện tại vào `azure.yaml`, rồi chạy `azd ai agent endpoint update "$SERVICE" --force --no-prompt` và kiểm tra kết quả bằng `azd ai agent endpoint show "$SERVICE" -o json`. Không tạo phiên bản mới.
3. **Triển khai phiên bản ứng viên.** `azd deploy --no-prompt` tạo phiên bản mới. Production vẫn phục vụ phiên bản đã ghim.
4. **Kiểm tra smoke phiên bản ứng viên** thông qua một phiên làm việc ghim vào phiên bản. Phiên làm việc đã ghim sẽ tiếp tục dùng phiên bản ứng viên trong khi phần tính toán chạy. Sau thời gian chờ không hoạt động (mặc định là 15 phút) phiên làm việc tiếp tục trên phiên bản của điểm cuối.
5. **Đưa lên production.** Ghi quy tắc 100 phần trăm cho phiên bản ứng viên rồi chạy `endpoint update` một lần nữa.
6. **Xác minh.** Một yêu cầu mới không có phiên làm việc phải được trả về từ phiên bản đã đưa lên production. Phản hồi báo phiên bản đó trong `agent_reference.version`.
7. **Kiểm tra smoke lần nữa theo cách khách hàng nhìn thấy**, không chỉ định phiên bản.
8. **Hoàn tác khi thất bại.** Nếu bất kỳ bước nào sau khi đưa lên production thất bại, công việc sẽ ghim lại phiên bản trước đó. Công việc không bao giờ xóa phiên bản ứng viên. Xem [rollback.md](rollback.md).

Có ba chi tiết quan trọng, và lần chạy lại cho bài học này đã xác nhận từng chi tiết:

- Bộ chọn là một giá trị cố định. azd không mở rộng `${VAR}` bên trong `agentEndpoint`, nên công việc chỉnh sửa tệp trong không gian làm việc của runner. Thay đổi này không bao giờ được commit.
- Bộ chọn chấp nhận một quy tắc ở mức 100 phần trăm. Một phương án chia thành hai quy tắc bị từ chối với HTTP 400, vì vậy các mẫu định tuyến toàn bộ lưu lượng đến một phiên bản.
- Không thể áp dụng bước chặn cho bản phát hành đầu tiên. Không có phiên bản nào để ghim, và bộ chọn mặc định phục vụ phiên bản mới nhất. Bước phê duyệt và kiểm tra smoke trên staging vẫn bảo vệ bản phát hành đó.

## Bước 6: Chặn yêu cầu kéo dựa trên đánh giá

`evaluate-agent.yml` có hai công việc.

**`offline-checks`** chạy cho mọi yêu cầu kéo, kể cả từ các bản sao rẽ nhánh. Công việc này chạy kiểm thử của tác tử, xác thực các trường hợp kiểm tra smoke, kiểm tra định nghĩa đánh giá có một mục tiêu tác tử và ít nhất một bộ đánh giá hay không, đồng thời thất bại nếu tập dữ liệu trống, có hàng không chứa `query`, hoặc có nhiều hơn `MAX_ROWS` hàng. Công việc này không tiêu tốn token.

**`live-eval`** chỉ chạy khi tất cả điều kiện sau đều đúng: biến kho lưu trữ `AGENT_EVAL_ENABLED` là `true`, yêu cầu kéo đến từ cùng một kho lưu trữ, không phải bản nháp và tác giả không phải Dependabot. Các yêu cầu kéo từ bản sao rẽ nhánh và Dependabot không nhận được bí mật hay token OIDC, nên không bao giờ chạy đến công việc này. Công việc:

1. Triển khai mã của yêu cầu kéo dưới dạng một tác tử **tạm thời** có tên `<agent>-pr<number>-<run id>`, bằng cách đặt tên mới cho dịch vụ trong bản sao của `azure.yaml`trên runner. Mỗi yêu cầu kéo kiểm thử mã của chính nó và không bao giờ tác động đến tác tử thật.
2. Kiểm tra smoke tác tử tạm thời. Năm yêu cầu ít tốn kém xác nhận việc triển khai hoạt động trước khi đánh giá tiêu tốn token của bộ chấm.
3. Đăng ký đánh giá bằng tên duy nhất cho lượt chạy, khởi chạy và chờ:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Tạo một tạo phẩm **bằng chứng** với `evals/evidence.jq`, ghi bảng tóm tắt vào công việc và đánh dấu kiểm tra thất bại nếu bước đánh giá không đạt.
5. Luôn luôn, kể cả khi thất bại hoặc bị hủy, xóa đánh giá và tác tử tạm thời:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Cách tính tỷ lệ đạt

`--fail-on "pass-rate=0.8"` lấy số hàng đạt chia cho tổng số hàng. Các hàng thất bại, gặp lỗi và bị bỏ qua đều bị tính là không đạt trong lượt chạy, vì vậy một hàng lỗi gây ảnh hưởng ngang với một câu trả lời sai.

Định nghĩa trong `evals/azure.eval.yaml` dùng bộ đánh giá tích hợp sẵn `builtin.relevance` , chấm mỗi câu trả lời từ 1 đến 5. Một hàng đạt khi điểm của nó bằng hoặc cao hơn ngưỡng của bộ đánh giá, mặc định là 3 trừ khi bạn đặt `initializationParameters.threshold`. Lần chạy lại xác nhận rằng ngưỡng riêng cho từng bộ đánh giá được áp dụng. Mô hình chấm điểm lấy từ `MODEL_DEPLOYMENT`, nên lượt chạy không cần triển khai nào khác.

Hai chi tiết đã làm tốn thời gian trong lần chạy lại:

- **Ánh xạ phản hồi sang `{{sample.output_text}}`.** Ánh xạ mặc định gửi `sample.output_items`, gây lỗi ở những hàng mà tác tử gọi công cụ MCP được lưu trữ. Các hàng gặp lỗi làm giảm tỷ lệ đạt.
- **Dùng tên đánh giá, không dùng ID, cho lượt chạy đầu tiên.** `azd ai eval run start` cần `--eval <name>` và `--path`. Lệnh `create` trên runner mới luôn tạo một nhóm đánh giá mới, đó là lý do mỗi lượt chạy có tên riêng và xóa nhóm đó.

### Mã thoát

Learn cho biết lệnh thoát với mã 1 khi vi phạm chất lượng và khi xảy ra lỗi vận hành. Trong lần chạy lại, azd 1.40.2 với `azure.ai.evaluations` 1.0.0-beta.2 thoát với mã **2** khi vi phạm chất lượng và mã **1** khi xảy ra lỗi vận hành. Quy trình xem mọi mã thoát khác 0 là thất bại, nên không phụ thuộc vào sự khác biệt này. Các tập lệnh của bạn cũng nên làm như vậy.

### Nội dung bằng chứng

Bản xuất thô chứa toàn bộ câu trả lời của tác tử, liên kết đến báo cáo và tên người dùng, nên quy trình không bao giờ tải bản này lên. `evals/evidence.jq` chỉ sao chép danh sách cho phép: cài đặt của gate, trạng thái và số liệu của lần chạy, mức sử dụng token, cùng với truy vấn, phiên bản tác tử, bộ đánh giá, điểm số, ngưỡng, nhãn và lý do của giám khảo được cắt còn 300 ký tự cho mỗi hàng. Lý do có thể trích một vài từ trong câu trả lời, vì vậy hãy coi tạo phẩm này là thông tin nhạy cảm. Tệp được giữ lại trong 14 ngày. Các tệp thô sẽ bị xóa ở bước dọn dẹp.

### Tự chạy gate

Trước khi tin cậy CI, hãy chạy gate trên tác tử đã triển khai của bạn. `evals/azure.eval.yaml` các mục tiêu `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

Lấy `<run-id>` từ `run start` đầu ra. Truyền mã thoát của gate cho `--arg gate_exit`. `export.json` chứa toàn bộ câu trả lời và liên kết đến báo cáo, vì vậy tệp này bị git bỏ qua. Hãy xóa tệp khi dùng xong. Trong PowerShell, thay `"$FOUNDRY_PROJECT_ENDPOINT"` bằng `$env:FOUNDRY_PROJECT_ENDPOINT` và dùng `cd lesson-13-agent-cicd\evals`.

### Các lựa chọn thay thế (Beta)

Learn cũng mô tả `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), nhận các ID tác tử làm `name:version`. Đây là **Beta**, và thẻ này có thể thay đổi; bài học này chưa chạy thử nó. Nếu áp dụng, hãy ghim vào một commit đã được xem xét như mọi action khác ở đây.

### Lưu ý về Evals API

OpenAI Python SDK hiển thị thông báo rằng Evals API của nền tảng OpenAI đã bị ngừng hỗ trợ, với ngày ngừng hoạt động là 30 tháng 11 năm 2026. Các lần chạy đánh giá trong bài học này vẫn thành công vào ngày 10 tháng 12 năm 2026, và các trang Learn về `azd ai eval` và GitHub Action, được kiểm tra vào ngày đó, không đề cập đến việc ngừng hỗ trợ. Bài học này sử dụng `azd ai eval`, đường dẫn mà Learn hướng dẫn cho các pipeline. Hãy đọc lại các trang Learn trong [Nguồn](#sources) trước khi dựa vào đó để xây dựng, và chú ý nếu có thay đổi.

## Bảo vệ nhánh

Bảo vệ `main` trong **Cài đặt** > **Nhánh** (hoặc một bộ quy tắc):

- Yêu cầu pull request trước khi hợp nhất và yêu cầu Code Owners phê duyệt. Thêm một mục `CODEOWNERS` cho `.github/workflows/` để các thay đổi quy trình làm việc cần được những người phụ trách pipeline xem xét.
- Yêu cầu các kiểm tra trạng thái **Kiểm tra ngoại tuyến** và **Đánh giá tác tử trong pull request**.
- Yêu cầu các nhánh phải cập nhật trước khi hợp nhất.
- Chặn force push và xóa nhánh.

Một công việc bắt buộc bị **bỏ qua** sẽ báo trạng thái `Success` và không chặn việc hợp nhất. Đó là lý do pull request từ fork, pull request ở trạng thái bản nháp và trường hợp chưa đặt `AGENT_EVAL_ENABLED` vẫn vượt qua gate trực tiếp. Với đóng góp từ fork, hãy xem xét thay đổi, sau đó đẩy nhánh lên kho lưu trữ của bạn để pull request đến từ cùng một kho lưu trữ và chạy gate. Hãy coi việc thiếu `AGENT_EVAL_ENABLED` là gate đã bị tắt, không phải đã vượt qua.

## Kiểm soát chi phí

| Biện pháp | Cách các mẫu sử dụng biện pháp này |
| --- | --- |
| Bộ lọc đường dẫn | Cả hai quy trình chỉ chạy khi tác tử, phần đánh giá, các trường hợp kiểm tra nhanh hoặc tệp quy trình làm việc thay đổi. |
| Tính đồng thời | Phần đánh giá hủy lần chạy cũ hơn của cùng một pull request. Thay vào đó, các công việc triển khai được xếp hàng đợi, để quá trình triển khai không bao giờ bị ngắt giữa chừng. |
| Quy tắc bỏ qua | Pull request ở trạng thái bản nháp, pull request từ fork và pull request của Dependabot không bao giờ khởi chạy công việc trực tiếp. |
| Công tắc | Công việc trực tiếp vẫn tắt cho đến khi `AGENT_EVAL_ENABLED` được `true`. |
| Giới hạn số hàng | `MAX_ROWS` (25) làm công việc ngoại tuyến thất bại trước khi tiêu tốn bất kỳ token nào. |
| Tập dữ liệu nhỏ | Một lần đánh giá gồm năm hàng dùng khoảng 10 đến 12 nghìn token giám khảo và mất 50 đến 75 giây. |

Các lệnh gọi giám khảo được tính vào hạn mức token mỗi phút của bản triển khai, nên hai pull request đánh giá cùng lúc có thể gặp HTTP 429 trên một bản triển khai nhỏ. Nếu điều đó xảy ra, hãy dùng một bản triển khai riêng cho CI. Nếu runner dừng trước bước dọn dẹp, tác tử tạm thời và phần đánh giá vẫn còn lại. Thỉnh thoảng hãy quét các mục còn sót: tác tử có tên `<agent>-pr<number>-<run id>`, các phần đánh giá có tên `pr<number>-<run id>-<attempt>`. Xóa một phần đánh giá không xóa tập dữ liệu mà nó đã đọc: sau khi chạy lại các lệnh trong bài học này, các tập dữ liệu có tên `eval-data-<timestamp>` và có các hàng khớp với `evals/dataset.jsonl` vẫn còn trong dự án, vì vậy hãy quét cả những tập dữ liệu đó (xem [Dọn dẹp](#clean-up)). Đừng lên lịch chạy lại các gate của pull request. Đánh giá liên tục môi trường production là [Bài học 12](../lesson-12-production-monitoring/README.md).

## Khôi phục phiên bản trước

`rollback.md` là sổ tay vận hành. Tóm tắt ngắn gọn: khôi phục là thay đổi định tuyến, không phải triển khai lại. Ghim endpoint vào phiên bản gần nhất hoạt động tốt bằng `azd ai agent endpoint update`, rồi xác minh phiên bản nào đang phản hồi. Đừng vội xóa phiên bản lỗi. Learn nói rõ rằng xóa không phải là khôi phục.

## Tăng cường bảo mật pipeline

| Thực hành | Lý do |
| --- | --- |
| Ghim mọi action vào SHA commit đầy đủ, kèm phiên bản trong chú thích ở cuối | Thẻ có thể thay đổi. Một thẻ bị xâm phạm sẽ chạy trong pipeline với quyền của bạn. |
| Để Dependabot cập nhật các ghim | Xem đoạn mã bên dưới. Nó cập nhật SHA và chú thích cùng lúc. |
| Bật chính sách kho lưu trữ yêu cầu SHA commit đầy đủ cho các action | Khi đó, nền tảng sẽ từ chối action chưa được ghim thay vì phụ thuộc vào việc xem xét. |
| `permissions: {}` ở đầu, sau đó cho từng công việc | Một công việc không được cấp bất cứ thứ gì mà nó không yêu cầu. `id-token: write` chỉ xuất hiện trong các công việc đăng nhập vào Azure. |
| `persist-credentials: false` khi checkout | Token của công việc không bị lưu lại trong kho lưu trữ đã checkout. |
| Không bao giờ dùng `pull_request_target` với mã từ pull request | Mã đó chạy cùng các bí mật. Các mẫu này sử dụng `pull_request`. |
| Không bao giờ đặt `${{ github.event.* }}` văn bản bên trong `run:` | Tiêu đề và tên nhánh không đáng tin cậy có thể trở thành mã shell. Hãy truyền chúng qua `env:`. |
| Không in `azd env get-values` hoặc `azd ai agent show` đầu ra thô | Chúng bao gồm ID và endpoint. Chỉ in hai trường bạn cần. |
| Giữ ID bên ngoài các bước `env:` có khối mà bạn không thể ẩn | GitHub in các giá trị `env:` của một bước ở đầu nhật ký, vì vậy các mẫu truyền ID lần chạy qua các tệp trong `$RUNNER_TEMP`. |
| Xem xét các thay đổi đối với `.github/workflows/` thông qua Code Owners | Một pull request từ cùng kho lưu trữ có thể chỉnh sửa quy trình làm việc được cấp quyền truy cập Azure. Môi trường `evaluation` là lớp kiểm soát thứ hai. |

Dependabot chỉ đọc các quy trình làm việc trong `.github/workflows/`, vì vậy trước tiên hãy sao chép các mẫu. Lưu nội dung này thành `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Khắc phục sự cố

| Triệu chứng | Nguyên nhân | Cách khắc phục |
| --- | --- | --- |
| `azure/login` không thành công với `AADSTS70021`, không có bản ghi danh tính liên kết nào khớp | Chủ thể OIDC của công việc không có thông tin xác thực liên kết. Các công việc sử dụng `environment:` dùng chủ thể môi trường, còn `azd pipeline config` không tạo ra các chủ thể đó. | Thêm thông tin xác thực cho `repo:<owner>/<repo>:environment:<name>` ([bước 3](#add-the-environment-credentials)). |
| `azure/login` không lấy được ID token | Công việc thiếu `id-token: write`. | Chỉ thêm quyền đó vào công việc này. |
| `azd deploy` hoặc `azd ai agent delete` không thành công với lỗi cấp quyền (thường là HTTP 403) | Danh tính thiếu vai trò Foundry User hoặc Contributor trong dự án. | Gán cả hai vai trò ở phạm vi dự án. |
| `azd ai agent show` không thành công với môi trường azd mới | `show` đọc các giá trị mà `azd deploy` ghi vào môi trường azd, và runner mới chưa có các giá trị đó. | Chạy `show` sau `azd deploy` trong cùng một công việc. `azd ai agent endpoint show` hoạt động trong môi trường mới. |
| `azd ai agent doctor` (không có `--local-only`) không thành công trên **Các tác tử được lưu trữ đang hoạt động** | Tác tử chưa được triển khai vào dự án đó. | Chạy `azd deploy`. Pipeline chỉ sử dụng `--local-only` trước khi triển khai. |
| "Dừng nếu có commit mới hơn" | Bạn đã phê duyệt hoặc chạy lại một lần chạy cũ hơn. | Phê duyệt lần chạy mới nhất. Khôi phục là ghim lại phiên bản, không phải chạy lại ([rollback.md](rollback.md)). |
| Một trường hợp kiểm tra nhanh không thành công ở `contains_any` | Có thể là lỗi hồi quy thực sự hoặc câu chữ đã thay đổi. | Đọc câu trả lời trong nhật ký công việc, chạy cùng trường hợp đó trên máy tính của bạn ([bước 2](#step-2-replay-the-smoke-cases)), rồi sửa hướng dẫn hoặc nới rộng các từ cần khớp. |
| Phần đánh giá có `errored` hàng | Ánh xạ phản hồi mặc định báo lỗi với các hàng gọi công cụ. | Ánh xạ `response` thành `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` không thành công | Lần chạy đầu tiên cần tên phần đánh giá và `--path`. | Truyền tên vào như quy trình làm việc thực hiện. |
| Bước gate thoát với mã 2 | Vi phạm chất lượng (xem [Mã thoát](#exit-codes)). | Đọc bảng tóm tắt công việc, sau đó sửa tác tử hoặc ngưỡng. |
| `azd ai eval` cảnh báo rằng không thể đọc trạng thái phần mở rộng | `delete` đã chạy bên ngoài dự án azd. Cảnh báo này vô hại. | Bỏ qua cảnh báo. Xác nhận rằng phần đánh giá đã được xóa. |
| Phần đánh giá gặp HTTP 429 | Hạn mức của bản triển khai giám khảo đã cạn. | Chờ rồi chạy lại, tăng hạn mức hoặc dùng một bản triển khai riêng cho CI. |
| "Không có bài kiểm tra/test_*.py" lỗi | Tác tử không có bài kiểm tra đơn vị. | Thêm bài kiểm tra. Pipeline không có bài kiểm tra thì chẳng kiểm soát được gì. |
| Tác tử còn sót có tên `<agent>-pr<number>-<run id>` | Bước dọn dẹp đã không chạy. | Xóa chúng trong cổng Foundry. |

## Dọn dẹp

Nếu bạn đã tạo một pipeline thực tế để thực hành, hãy xóa những gì bạn đã tạo:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Lệnh đầu tiên xóa tác tử mà dịch vụ `dev-onboarding` trong `azure.yaml` mô tả, cùng với tất cả các phiên bản của nó. Chạy lệnh trong thư mục tác tử: azd tra cứu tên dịch vụ trong `azure.yaml`, vì vậy tên tác tử khác với tên dịch vụ sẽ bị từ chối. Thêm `--version <number>` để xóa một phiên bản. `azd ai eval delete` xóa phần đánh giá và các lần chạy của nó, chứ không xóa tập dữ liệu mà nó đã đọc. Các tập dữ liệu có tên `eval-data-<timestamp>` và có các hàng khớp với `evals/dataset.jsonl` vẫn còn trong dự án, nên hãy liệt kê và xóa chúng nữa. Các lệnh về tập dữ liệu đến từ phần mở rộng Beta riêng biệt, và `azure.ai.dataset` còn [Bài học 9](../lesson-9-agent-optimizer/README.md#clean-up) chỉ cách cài đặt phần mở rộng, dùng các lệnh và lý do cần kiểm tra các hàng trong tập dữ liệu trước khi xóa theo tiền tố. Sau đó xóa các môi trường trong **Cài đặt** > **Môi trường** cùng `AGENT_EVAL_ENABLED` biến này, rồi xóa các quy trình làm việc đã sao chép. Xóa đăng ký ứng dụng sẽ xóa các thông tin xác thực liên kết của nó.

## Những gì đã được xác thực

Đã kiểm tra vào ngày 10 tháng 12 năm 2026 với azd 1.40.2, `azure.ai.agents` 1.3.1 và `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Chạy trực tiếp** trên một dự án Microsoft Foundry dùng riêng cho thử nghiệm, bằng cách chạy thủ công các lệnh mà quy trình làm việc chạy, với danh tính nhà phát triển:

- Áp dụng `azure.yaml` của Bài học 4 vào một thư mục thử nghiệm với `azd ai agent init --template`, rồi `azd deploy --no-prompt`.
- Năm trường hợp kiểm tra nhanh (5 trên 5 trường hợp đạt), cả qua tập lệnh runner trong [Bước 2](#step-2-replay-the-smoke-cases) và dưới dạng yêu cầu thông thường trong [`rollback.md`](rollback.md), bằng bash và PowerShell.
- Ghim endpoint vào một phiên bản, triển khai phiên bản mới, đưa phiên bản đó vào sử dụng, kiểm tra phiên bản đang được phục vụ qua `agent_reference.version`, khôi phục phiên bản trước và `azd ai agent delete --version`.
- Phần `.agentignore` thay đổi: với chính `.agentignore`, `azd package` của Bài học 4, đặt `azure.yaml` trong gói mã. Khi `azure.yaml` bị loại trừ, thay đổi bộ chọn phiên bản rồi chạy lại `azd deploy --no-prompt` không tạo phiên bản mới nào.
- Gate đánh giá: `create`, `run start`, `run show --wait --fail-on`, `run output export`, và `delete`, bao gồm bộ lọc bằng chứng, ngưỡng riêng cho từng bộ đánh giá và các mã thoát.
- Luồng tạo tác tử tạm thời cho mỗi pull request, kèm bước dọn dẹp.
- `azd ai agent doctor --local-only` (7 đạt, 0 không đạt, 8 bị bỏ qua).

**Đã kiểm tra ngoại tuyến:** `tests/test_agent_cicd.py` phân tích cú pháp cả hai quy trình làm việc và kiểm tra các ghim phiên bản, quyền, trình kích hoạt, các trường hợp kiểm thử nhanh, tệp đánh giá, bộ lọc bằng chứng, cùng các lệnh và cờ trong README này. `actionlint` Phiên bản 1.7.12 cùng ShellCheck không báo cáo vấn đề nào với cả hai mẫu.

**Chưa chạy:**

- Một lần chạy quy trình làm việc do GitHub lưu trữ, vì vậy chưa kiểm thử phê duyệt môi trường, đăng nhập OIDC từ runner, hành vi đồng thời khi một công việc đang chờ phê duyệt và tải cấu phần lên.
- `azd pipeline config` và `az ad app federated-credential create`. Mô tả của chúng được lấy từ văn bản trợ giúp và mã nguồn azd.
- Tác vụ `microsoft/ai-agent-evals` Hành động.
- Bộ vai trò Azure tối thiểu. Lần chạy thử sử dụng danh tính nhà phát triển.
- Liệu việc xóa một agent có đồng thời xóa danh tính agent trong Entra hay không.
- Các dự án dàn dựng và sản xuất riêng biệt. Lần chạy thử sử dụng một dự án cho cả hai giai đoạn.

## Nguồn

- [Thiết lập CI/CD cho các agent được lưu trữ bằng Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (bản xem trước)
- [Thiết lập CI/CD cho một agent được lưu trữ](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Cách chạy đánh giá trong GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (bản xem trước)
- [Chạy đánh giá agent bằng azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (bản xem trước)
- [Tổng quan về tiện ích mở rộng đánh giá của Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Đưa các agent được lưu trữ vào môi trường sản xuất bằng Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Quản lý các agent được lưu trữ](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Vòng đời phát triển agent trong Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Các agent được lưu trữ trong Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Lịch ngừng hỗ trợ mô hình](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Xác thực với Azure từ GitHub Actions bằng OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Khám phá khả năng hỗ trợ CI của Azure Developer CLI/quy trình CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Ghi chú phát hành azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Giới thiệu về tăng cường bảo mật bằng OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Quản lý môi trường triển khai](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Tài liệu tham khảo về sử dụng an toàn](https://docs.github.com/en/actions/reference/security/secure-use)
- [Luôn cập nhật các action bằng Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Dùng điều kiện để kiểm soát việc thực thi công việc](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) và [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Các bước tiếp theo

- Theo dõi agent sau khi phát hành: [Bài học 12: giám sát môi trường sản xuất](../lesson-12-production-monitoring/README.md).
- Cải thiện agent dựa trên dấu vết của nó trước lần phát hành tiếp theo: [Bài học 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Chạy các tác vụ theo lịch trên agent của bạn: [Bài học 10: quy trình thường lệ](../lesson-10-routines/README.md).
- Cung cấp bộ nhớ và kỹ năng cho agent: [Bài học 14: bộ nhớ và kỹ năng](../lesson-14-memory-and-skills/README.md).
- Xem lại chính quá trình triển khai: [Bài học 4](../lesson-4-agentdeployment/README.md) và [Bài học 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->