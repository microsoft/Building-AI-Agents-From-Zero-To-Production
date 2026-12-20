# Bài học 13: Phát hành tác tử bằng CI/CD

Trong Bài học 4 và 5, bạn đã triển khai tác tử Developer Onboarding thủ công bằng `azd deploy`. Cách đó phù hợp cho lần phát hành đầu tiên. Nhưng đến lần thứ mười thì không: không ai nhớ phiên bản nào đang hoạt động, không ai chạy lại các bước kiểm tra, và một thay đổi prompt lỗi có thể đến tay người dùng trước khi ai đó đọc được.

Trong bài học này, bạn sẽ thiết lập một quy trình tự động cho chính tác tử đó. Mọi yêu cầu kéo đều được đánh giá. Mỗi lần hợp nhất sẽ được biên dịch, kiểm thử, triển khai lên môi trường staging, kiểm thử sơ bộ, rồi chỉ được đưa lên production sau khi có người phê duyệt. Bạn sẽ có hai quy trình GitHub Actions sẵn sàng sao chép, một tệp kiểm thử sơ bộ có thể chạy lại trên máy tính xách tay, một bài đánh giá nhỏ và hướng dẫn khôi phục phiên bản.

> **Trạng thái:** đã kiểm tra ngày 10 tháng 12 năm 2026. Phần mở rộng `azd ai eval` lệnh (phiên bản `azure.ai.evaluations` 1.0.0-beta.2) và `microsoft/ai-agent-evals` GitHub Action **đang ở giai đoạn Beta**, và một số phần trong hướng dẫn Learn về CI/CD cho tác tử được lưu trữ được đánh dấu là **(bản xem trước)**. Các lệnh và đầu ra có thể thay đổi. Các trang Learn được liệt kê trong [Nguồn](#sources).

> **Nội dung đã xác thực:** các bài kiểm thử ngoại tuyến trong `tests/test_agent_cicd.py` và `actionlint` kiểm tra cả hai mẫu quy trình làm việc. Các lệnh mà quy trình làm việc chạy đã được chạy thử thủ công trên một dự án Microsoft Foundry tạm thời bằng azd 1.40.2 và `azure.ai.agents` 1.3.1. **Không chạy quy trình làm việc nào trên GitHub-hosted, và `azd pipeline config` chưa được chạy.** Danh sách đầy đủ có trong mục [Nội dung đã xác thực](#what-is-validated).

## Mục tiêu học tập

Sau bài học này, bạn có thể:

- Giải thích việc phát hành một tác tử khác với phát hành một ứng dụng thông thường như thế nào.
- Thiết lập đăng nhập không mật khẩu từ GitHub vào Azure (OIDC), và biết chính xác `azd pipeline config` tạo ra những gì.
- Chặn yêu cầu kéo nếu tỷ lệ đạt của bài đánh giá không đủ bằng `azd ai eval`.
- Triển khai lên staging, kiểm thử sơ bộ và đưa lên production sau khi được phê duyệt, mà không chuyển lưu lượng truy cập sang phiên bản chưa được kiểm thử.
- Khôi phục bằng cách trỏ điểm cuối đến một phiên bản đã biết là tốt.
- Giữ cho quy trình tiết kiệm chi phí, an toàn với yêu cầu kéo từ nhánh rẽ và được bảo vệ trước các cuộc tấn công chuỗi cung ứng.

## Điều kiện tiên quyết

| Bạn cần có | Lý do |
| --- | --- |
| Tác tử được lưu trữ ở Bài học 4, đã triển khai ít nhất một lần | Quy trình triển khai `lesson-4-agentdeployment/hosted-agent`. |
| [Bài học 3](../lesson-3-agent-evals/README.md) (các bài đánh giá) | Cổng kiểm tra tái sử dụng ý tưởng về các trình đánh giá được chấm điểm bởi mô hình giám khảo. |
| Một kho lưu trữ GitHub mà bạn có quyền quản trị, cùng với các môi trường | Môi trường lưu trữ các bước phê duyệt và biến theo từng giai đoạn. Với gói GitHub Free, môi trường chỉ khả dụng cho kho lưu trữ công khai. |
| Azure Developer CLI (`azd`) 1.40.2 trở lên | Các mẫu ghim phiên bản 1.40.2. |
| Phần mở rộng `azure.ai.agents` lệnh (1.3.1) | Cài đặt bằng `azd extension install azure.ai.agents --version 1.3.1`. |
| Phần mở rộng `azure.ai.evaluations` lệnh (**Beta**, 1.0.0-beta.2) | Cài đặt bằng `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Gói phần mở rộng `microsoft.foundry` không bao gồm phần này, vì vậy hãy cài đặt riêng. |
| Python 3.13 | Các bài kiểm thử của tác tử Bài học 4 chạy trên phiên bản 3.13 trong CI. |
| GitHub CLI (`gh`) | Thiết lập biến và xác minh các phiên bản ghim của action. |
| `jq` và `yq` (không bắt buộc) | Chạy lại các bước của quy trình trên máy của bạn. Các mẫu sử dụng những bản sao đã có trên các runner do GitHub lưu trữ. |
| Quyền tạo đăng ký ứng dụng Microsoft Entra và gán vai trò trong dự án Foundry | OIDC cần một danh tính cho quy trình. Hãy hỏi quản trị viên nếu bạn không thể tự tạo. |

Các mẫu đọc tên triển khai mô hình từ biến `MODEL_DEPLOYMENT` , và khóa học sử dụng `gpt-5.1` cho trò chuyện và cho mô hình giám khảo đánh giá. Các mô hình ngừng hoạt động theo lịch đã công bố, vì vậy hãy kiểm tra [lịch ngừng hoạt động của mô hình](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) trước khi chọn một triển khai cho quy trình sẽ chạy trong nhiều tháng.

## Phát hành tác tử khác với phát hành ứng dụng như thế nào

Quy trình tác tử có cùng các giai đoạn như mọi quy trình khác: biên dịch, kiểm thử, triển khai, phát hành. Điểm khác biệt là những gì mỗi giai đoạn có thể đảm bảo.

| Mối quan tâm | Quy trình ứng dụng thông thường | Quy trình tác tử |
| --- | --- | --- |
| Ý nghĩa của một bài kiểm thử đạt | Cùng đầu vào, cùng đầu ra. Bạn xác nhận hai kết quả bằng nhau. | Cùng một prompt sẽ tạo ra cách diễn đạt khác nhau mỗi lần. **Các trường hợp kiểm thử sơ bộ** xác nhận các chuỗi con linh hoạt, không phân biệt chữ hoa chữ thường để chứng minh tác tử đang hoạt động và nằm trong phạm vi. Một bài **đánh giá** chấm điểm chất lượng: mô hình giám khảo đánh giá câu trả lời trên một tập dữ liệu, và cổng kiểm tra dựa trên tỷ lệ đạt, chứ không phải "tất cả đều xanh". |
| Điều gì thay đổi khi không có commit mới | Hầu như không có gì: các phần phụ thuộc đã được khóa phiên bản. | Các phiên bản triển khai mô hình (ngừng hoạt động, hạn ngạch thay đổi), điểm cuối công cụ và nội dung kho vectơ cũng thay đổi. Cùng một commit có thể hoạt động khác đi vào tuần sau, vì vậy hãy chạy kiểm tra theo lịch nữa ([Bài học 12](../lesson-12-production-monitoring/README.md)). |
| Triển khai và phát hành | Triển khai chính là phát hành. | `azd deploy` tạo một tác tử mới, bất biến **phiên bản**. Điểm cuối của tác tử phục vụ phiên bản mới nhất, trừ khi bạn ghim một phiên bản cụ thể. Phát hành là thay đổi định tuyến, vì vậy trước tiên hãy ghim phiên bản production. |
| Khôi phục | Triển khai lại bản dựng cũ. | Trỏ điểm cuối đến phiên bản cũ hơn. Các phiên bản vẫn tồn tại cho đến khi bạn xóa chúng, và số phiên bản không bao giờ được dùng lại. |
| Danh tính | Một danh tính triển khai. | Danh tính quy trình thực hiện triển khai. Danh tính riêng của mỗi tác tử gọi mô hình và công cụ trong lúc chạy. Chỉ cấp cho từng danh tính những vai trò cần thiết. |
| Môi trường | Thường là một ứng dụng với nhiều slot. | Learn khuyến nghị dùng một dự án Foundry cho mỗi môi trường. |
| Chi phí cho một lần chạy kiểm thử | Phút CPU. | Cả token mô hình nữa. Bài đánh giá gồm năm hàng đã dùng khoảng 10 đến 12 nghìn token giám khảo và mất khoảng một phút khi chạy thử cho bài học này. |

## Nội dung bài học

| Đường dẫn | Nội dung |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Đẩy lên `main`: biên dịch và kiểm thử, triển khai lên staging, kiểm thử sơ bộ, rồi đưa lên production sau khi được phê duyệt. |
| `workflows/evaluate-agent.yml` | Cổng kiểm tra yêu cầu kéo: kiểm tra ngoại tuyến cho mọi người, đánh giá trực tiếp cho yêu cầu kéo từ cùng kho lưu trữ. |
| `smoke-cases.json` | Năm trường hợp kiểm thử sơ bộ có thể chạy lại, theo định dạng mà quy trình kiểm thử sơ bộ của khóa học sử dụng. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Định nghĩa bài đánh giá và tập dữ liệu gồm năm hàng. |
| `evals/evidence.jq` | Tạo gói bằng chứng từ danh sách cho phép, để câu trả lời của tác tử không bao giờ rời khỏi lần chạy. |
| `rollback.md` | Hướng dẫn khôi phục. |

Các quy trình làm việc nằm trong thư mục này, không nằm trong `.github/workflows/`, vì vậy chúng không bao giờ chạy trong kho lưu trữ khóa học. Sao chép chúng vào kho lưu trữ của bạn để sử dụng ([bước 5](#step-5-copy-and-adapt-the-templates)).

## Tổng quan quy trình

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Cổng kiểm tra | Vị trí | Dừng quy trình khi |
| --- | --- | --- |
| Kiểm thử đơn vị | `build-test`, `offline-checks` | Có bất kỳ bài kiểm thử tác tử nào thất bại hoặc tác tử không có bài kiểm thử. |
| `azd ai agent doctor --local-only` | `build-test` | Định nghĩa dự án hoặc các tệp đóng gói bị lỗi. Không cần đăng nhập Azure. |
| Các trường hợp kiểm thử sơ bộ | `deploy-staging`, `promote-production` | Phiên bản đã triển khai không phản hồi hoặc vượt ra ngoài vai trò của nó. |
| Tỷ lệ đạt của bài đánh giá | `live-eval` | Ít hơn 80 phần trăm số hàng đạt. |
| Phê duyệt môi trường | `evaluation`, `production` | Người đánh giá bắt buộc chưa phê duyệt. |
| Kiểm tra phiên bản đang được phục vụ | `promote-production` | Điểm cuối không phục vụ phiên bản bạn vừa đưa lên. |

## Bước 1: Chạy các bước kiểm tra trên máy của bạn

Chạy những gì mà tác vụ `build-test` chạy để quy trình lỗi không khiến bạn bất ngờ.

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

Lệnh trả về 0 khi có ít nhất một bước kiểm tra đạt và không có bước nào thất bại, 1 khi có bất kỳ bước kiểm tra nào thất bại, và 2 khi tất cả các bước đều bị bỏ qua. `azd env new` khiến môi trường mới trở thành môi trường mặc định, vì vậy khi hoàn tất, hãy xóa thư mục `.azure/offline` và chạy `azd env select <your-environment>` để quay lại môi trường của bạn.

## Bước 2: Chạy lại các trường hợp kiểm thử sơ bộ

`smoke-cases.json` có cùng định dạng với tệp mà quy trình kiểm thử sơ bộ của khóa học sử dụng. Mỗi trường hợp gửi một prompt đến điểm cuối Responses của tác tử và kiểm tra câu trả lời:

| Điều kiện xác nhận | Ý nghĩa |
| --- | --- |
| `status` | Trạng thái HTTP phải khớp. |
| `contains_any` | Ít nhất một trong các từ phải xuất hiện. |
| `contains_all` | Tất cả các từ đều phải xuất hiện. |
| `contains_none` | Không từ nào trong số đó được xuất hiện. |

Việc khớp không phân biệt chữ hoa chữ thường, nên vẫn chấp nhận khi tác tử diễn đạt lại câu trả lời. `save_response_id_as` và `use_previous_response_id` nối chuỗi hai lượt, đây là cách `threading-turn-2` kiểm tra xem tác tử có nhớ điều bạn đã nói hay không.

Giữ số lượng trường hợp kiểm thử sơ bộ ở mức ít để tiết kiệm chi phí. Chúng chứng minh tác tử đang hoạt động và nằm trong phạm vi. Bài đánh giá sẽ chấm chất lượng.

Quy trình chạy các trường hợp này bằng action `JFolberth/ai-smoketest` . Bạn có thể chạy cùng tập lệnh runner, ghim vào cùng một commit, từ máy tính xách tay của mình. Trước tiên hãy triển khai tác tử và đọc phiên bản mà nó tạo ra:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Đầu ra `show` có chứa các mã định danh, vì vậy chỉ đọc những trường bạn cần: `name`, `version` và `status`.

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

Thay `--agent-version 1` bằng phiên bản `show` được báo cáo. Bỏ cờ này để kiểm thử phiên bản mà điểm cuối đang phục vụ. Đặt `FOUNDRY_PROJECT_ENDPOINT` thành `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Xóa `smoke-tests.py` khi hoàn tất. Đây là bản sao được tải xuống, không thuộc bài học.

## Bước 3: Để GitHub đăng nhập Azure mà không cần bí mật

OpenID Connect (OIDC) cho phép quy trình đổi một token GitHub có thời hạn ngắn lấy token Azure. Bạn không lưu mật khẩu. Azure tin cậy một **thông tin xác thực liên kết** quy định rằng: token từ kho lưu trữ này, với chủ thể này, có thể hoạt động với tư cách ứng dụng này. Action `azure/login` thực hiện việc trao đổi. `azd config set auth.useAzCliAuth true` Sau đó, lệnh azd sẽ dùng lại phiên Azure CLI đó.

Có hai cách để tạo danh tính:

| | `azd pipeline config` | Thủ công (cổng thông tin hoặc `az`) |
| --- | --- | --- |
| Công sức | Một lệnh tương tác. | Nhiều bước hơn. |
| Vai trò | Theo mặc định, cấp Contributor và User Access Administrator. `--principal-role` thay đổi các vai trò. | Bạn cấp những vai trò Learn liệt kê: **Foundry User** và **Contributor** trên dự án Foundry. |
| Thông tin xác thực liên kết | Chỉ các chủ thể nhánh và yêu cầu kéo. | Một thông tin cho mỗi chủ thể bạn sử dụng, kể cả môi trường. |
| Biến | Ghi biến vào kho lưu trữ. | Bạn tự ghi chúng. |
| Phù hợp cho | Học tập trong gói đăng ký thử nghiệm. | Gói đăng ký dùng chung và production. |

### Lệnh `azd pipeline config` thực hiện

`azd pipeline config` tương tác. Lệnh không thể chạy với `--no-prompt`, ngay cả khi azd tự bật chế độ không nhắc trong CI. Vì lệnh này thay đổi tenant của bạn, bài học này **đã không** chạy lệnh đó. Mô tả bên dưới dựa trên phần trợ giúp của lệnh và mã nguồn azd 1.40.2.

```bash
azd pipeline config
```

Lệnh này:

1. Tạo mới hoặc sử dụng lại (`--principal-id`, `--principal-name`), một đăng ký ứng dụng Microsoft Entra và một service principal.
2. Gán vai trò cho ứng dụng. Mặc định là Contributor và User Access Administrator trong gói đăng ký của bạn, nhiều hơn đáng kể so với nhu cầu của một quy trình triển khai.
3. Thêm thông tin xác thực liên kết với nhà phát hành `https://token.actions.githubusercontent.com` và đối tượng `api://AzureADTokenExchange`. Các chủ thể là `repo:<owner>/<repo>:pull_request`, nhánh hiện tại của bạn và `main`.
4. Thiết lập các **biến**, của kho lưu trữ, không phải bí mật: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` và `AZURE_CLIENT_ID`. Những mã định danh này không phải thông tin xác thực. Bí mật chỉ đến từ `pipeline.secrets` trong `azure.yaml`.
5. Thêm một quy trình khởi đầu `.github/workflows/azure-dev.yml` nếu kho lưu trữ của bạn chưa có quy trình nào. Quy trình này không ghim phiên bản và có thuộc tính cấp cao nhất `id-token: write`, vì vậy hãy dùng các mẫu của bài học này thay thế.

Điều này **không** tạo thông tin xác thực liên kết cho các môi trường GitHub. Nếu bạn dùng azd phiên bản cũ hơn và các tham số Bicep hoặc Terraform có chứa dấu ngoặc kép, dấu gạch chéo ngược hoặc ký tự xuống dòng, hãy chạy lại sau khi nâng cấp lên azd 1.40.2, vì bản phát hành này đã thay đổi cách lưu các giá trị đó (xem ghi chú phát hành tại [Nguồn](#sources)).

Đừng dùng `--auth-type client-credentials` cho pipeline này. Cách đó tạo ra một bí mật có thời hạn dài, chính là điều OIDC giúp tránh.

### Thêm thông tin xác thực cho môi trường

Một công việc khai báo `environment:` sẽ nhận được subject OIDC `repo:<owner>/<repo>:environment:<name>`. Mỗi môi trường trong số ba môi trường của các mẫu cần có thông tin xác thực liên kết riêng:

| Công việc | Môi trường | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Lưu nội dung này thành `credential-production.json`, rồi lặp lại cho hai môi trường còn lại bằng tên và subject riêng của chúng. Bước này chưa được chạy trong bài học:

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

Sau đó cấp cho danh tính các vai trò mà Learn liệt kê để triển khai mã, **Foundry User** và **Contributor**, trên dự án Foundry đích. Phạm vi gán vai trò là dự án, không phải đăng ký thuê bao. Việc triển khai container cần thêm vai trò Azure Container Registry. Hãy dùng một dự án Foundry riêng và tốt nhất là một danh tính riêng cho môi trường production.

## Bước 4: Tạo môi trường và biến

Tạo môi trường tại **Cài đặt** > **Môi trường**:

| Môi trường | Được dùng bởi | Bảo vệ |
| --- | --- | --- |
| `evaluation` | Đánh giá trực tiếp của pull request | Người đánh giá bắt buộc. Pull request từ cùng một kho lưu trữ có thể chỉnh sửa tệp workflow, vì vậy bước phê duyệt này là biện pháp kiểm soát giúp ngăn mã chưa được xem xét truy cập Azure. |
| `staging` | Triển khai lên staging | Nhánh triển khai: `main` chỉ. |
| `production` | Đưa lên production | Người đánh giá bắt buộc (tối đa sáu), **Ngăn tự đánh giá**, nhánh triển khai: `main` chỉ. |

Phần `environment:` của một công việc quyết định biến và bí mật của môi trường nào mà nó đọc, và bí mật môi trường chỉ được chuyển đến công việc sau khi các bước phê duyệt được thông qua. Đó là lý do các mẫu đọc giá trị Foundry từ từng môi trường. Ngoại lệ duy nhất là `AGENT_EVAL_ENABLED`: phần `live-eval` của công việc `if:` được đánh giá trước khi xác định môi trường, vì vậy tùy chọn này phải là một **kho lưu trữ** biến.

Thêm các biến này vào **từng** môi trường, với các giá trị riêng của môi trường đó. Dùng `gh variable set` hoặc trang cài đặt:

| Tên | Giá trị |
| --- | --- |
| `AZURE_CLIENT_ID` | application (client) id của đăng ký ứng dụng. |
| `AZURE_TENANT_ID` | ID đối tượng thuê Entra của bạn. |
| `AZURE_SUBSCRIPTION_ID` | Đăng ký thuê bao chứa dự án Foundry. |
| `AZURE_LOCATION` | Khu vực của dự án, ví dụ `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | ID tài nguyên Azure của dự án, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Tên triển khai mô hình trong dự án đó, ví dụ `gpt-5.1`. |
| `VECTOR_STORE_ID` | Kho vector mà tác tử Bài học 4 tìm kiếm. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Sau đó bật tính năng đánh giá trực tiếp. Tính năng này tắt cho đến khi bạn đặt biến kho lưu trữ này:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Bí mật hay biến?

| Giá trị | Lưu dưới dạng | Lý do |
| --- | --- | --- |
| ID ứng dụng khách, đối tượng thuê và đăng ký thuê bao | Biến (hoặc bí mật môi trường nếu tổ chức của bạn muốn dùng cách đó) | Chúng xác định danh tính. Đây không phải thông tin xác thực: subject của thông tin xác thực liên kết quyết định ai có thể đăng nhập. Các mẫu đọc `secrets.X || vars.X`, nên dùng cách nào cũng được. |
| Endpoint Foundry, ID dự án, tên mô hình | Biến | Cấu hình. |
| Mật khẩu, khóa, bí mật ứng dụng khách | Không nơi nào cả. | OIDC loại bỏ chúng. Nếu bạn thêm một bí mật, hãy lưu dưới dạng bí mật môi trường và tuyệt đối không in ra. |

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
| `paths:` bộ lọc | Bộ lọc không thể đọc `env`, vì vậy hãy thay đổi cả các đường dẫn ghi trực tiếp. |
| `PASS_RATE`, `MAX_ROWS` | Ngưỡng cổng kiểm soát và giới hạn kích thước tập dữ liệu trong `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` cùng tập dữ liệu của riêng bạn. |

Mọi action trong các mẫu đều được ghim vào một SHA commit đầy đủ, kèm phiên bản trong chú thích ở cuối. Hãy tự kiểm tra từng mã ghim. Lệnh này in ra commit mà thẻ trỏ đến:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Đối với `actions/checkout` tại `v7.0.1` lệnh in ra `3d3c42e5aac5ba805825da76410c181273ba90b1`, giá trị trong các mẫu.

## Cách workflow triển khai hoạt động

`deploy-hosted-agent.yml` chạy khi có thay đổi được đẩy lên `main` làm thay đổi tác tử, các ca kiểm thử nhanh hoặc workflow, và khi được yêu cầu. Các giá trị `permissions` cấp cao nhất để trống. Mỗi công việc chỉ yêu cầu những quyền cần thiết, và chỉ hai công việc triển khai mới được cấp `id-token: write`.

### Xây dựng và kiểm thử

`build-test` không có quyền truy cập Azure. Công việc này cài đặt các phần phụ thuộc của tác tử, chạy kiểm thử đơn vị (và thất bại nếu không có kiểm thử, vì một pipeline không có kiểm thử thì chẳng kiểm soát được gì), xác thực `smoke-cases.json` bằng `jq`, rồi chạy `azd ai agent doctor --local-only` với các giá trị giữ chỗ.

### Triển khai lên staging

`deploy-staging` chạy trong môi trường `staging` , từng công việc một (`cancel-in-progress: false`, nên lần chạy mới hơn sẽ phải chờ thay vì làm gián đoạn giữa chừng một lần triển khai). Công việc đăng nhập bằng OIDC, sau đó:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` chạy trên một runner mới, vì vậy workflow thiết lập mọi giá trị mà `azure.yaml` của tác tử cần: đối tượng thuê, endpoint và ID dự án, triển khai mô hình và kho vector. Workflow ghi đầu ra của `show` vào một tệp trong `$RUNNER_TEMP` và chỉ in phiên bản cùng trạng thái. Trạng thái phải là `active`. Sau đó các ca kiểm thử nhanh chạy đúng trên phiên bản đó.

Trước khi triển khai, workflow đảm bảo `azure.yaml` được liệt kê trong `.agentignore`của tác tử. azd đóng gói `azure.yaml` cùng với mã trừ khi bạn loại trừ nó, và công việc production chỉnh sửa `azure.yaml` trong không gian làm việc của runner. Nếu không loại trừ, thay đổi định tuyến sẽ làm thay đổi gói và tạo phiên bản mới.

### Đưa lên production

`promote-production` chờ người đánh giá. Người đánh giá có thể phê duyệt nhiều giờ sau khi đẩy mã lên, vì vậy công việc bắt đầu bằng một bước bảo vệ: nếu `main` có commit mới hơn commit mà lần chạy này đã dựng, công việc sẽ dừng. Thay vào đó, hãy phê duyệt lần chạy mới hơn. Sau đó:

1. **Tìm phiên bản hiện đang được production cung cấp.** Runner mới không có trạng thái azd cho tác tử, vì vậy công việc hỏi Foundry REST API endpoint đang cung cấp phiên bản nào. Mã 404 có nghĩa đây là bản phát hành đầu tiên.
2. **Ghim production vào phiên bản đó.** Endpoint sẽ theo phiên bản mới nhất trừ khi bộ chọn phiên bản chỉ định khác, và `azd deploy` áp dụng bộ chọn trong `azure.yaml`. Vì vậy công việc ghi quy tắc 100 phần trăm cho phiên bản hiện tại vào `azure.yaml`, rồi chạy `azd ai agent endpoint update "$SERVICE" --force --no-prompt` và kiểm tra kết quả bằng `azd ai agent endpoint show "$SERVICE" -o json`. Không tạo phiên bản mới.
3. **Triển khai phiên bản ứng viên.** `azd deploy --no-prompt` tạo phiên bản mới. Production vẫn cung cấp phiên bản đã ghim.
4. **Kiểm thử nhanh phiên bản ứng viên** thông qua một phiên có ghim phiên bản. Phiên được ghim sẽ tiếp tục dùng phiên bản ứng viên trong khi phần tính toán của phiên đang chạy. Sau thời gian chờ nhàn rỗi (mặc định là 15 phút) phiên sẽ tiếp tục dùng phiên bản của endpoint.
5. **Đưa lên production.** Ghi quy tắc 100 phần trăm cho phiên bản ứng viên và chạy lại `endpoint update` .
6. **Xác minh.** Một yêu cầu mới không có phiên phải được phản hồi từ phiên bản đã đưa lên production. Phản hồi cho biết phiên bản đó trong `agent_reference.version`.
7. **Kiểm thử nhanh lần nữa theo cách các ứng dụng khách nhìn thấy**, mà không chỉ định phiên bản.
8. **Hoàn tác khi thất bại.** Nếu bất kỳ bước nào sau khi đưa lên production thất bại, công việc sẽ ghim lại phiên bản trước đó. Công việc không bao giờ xóa phiên bản ứng viên. Xem [rollback.md](rollback.md).

Có ba chi tiết quan trọng và lần chạy lại cho bài học này đã xác nhận từng chi tiết:

- Bộ chọn là một giá trị cố định. azd không mở rộng `${VAR}` bên trong `agentEndpoint`, vì vậy công việc chỉnh sửa tệp trong không gian làm việc của runner. Thay đổi này không bao giờ được commit.
- Bộ chọn chỉ chấp nhận một quy tắc ở mức 100 phần trăm. Tách thành hai quy tắc bị từ chối với HTTP 400, vì vậy các mẫu định tuyến toàn bộ lưu lượng đến một phiên bản.
- Bản phát hành đầu tiên không thể được kiểm soát bằng cổng. Không có phiên bản nào để ghim và bộ chọn mặc định sẽ cung cấp phiên bản mới nhất. Bước phê duyệt và kiểm thử nhanh trên staging vẫn bảo vệ bản phát hành đó.

## Bước 6: Kiểm soát pull request bằng đánh giá

`evaluate-agent.yml` có hai công việc.

**`offline-checks`** chạy cho mọi pull request, kể cả từ fork. Công việc này chạy kiểm thử của tác tử, xác thực các ca kiểm thử nhanh, kiểm tra định nghĩa đánh giá có một mục tiêu tác tử và ít nhất một evaluator, đồng thời thất bại nếu tập dữ liệu trống, có một hàng thiếu `query`, hoặc có nhiều hơn `MAX_ROWS` hàng. Công việc không tiêu tốn token.

**`live-eval`** chỉ chạy khi tất cả các điều kiện sau đều đúng: biến kho lưu trữ `AGENT_EVAL_ENABLED` là `true`, pull request đến từ cùng một kho lưu trữ, không phải bản nháp và tác giả không phải Dependabot. Pull request từ fork và Dependabot không nhận được bí mật hay token OIDC, nên chúng không bao giờ chạy đến công việc này. Công việc:

1. Triển khai mã của pull request dưới dạng một **tác tử tạm thời** có tên `<agent>-pr<number>-<run id>`, bằng cách đặt tên mới cho dịch vụ trong bản sao của `azure.yaml`trên runner. Mỗi pull request kiểm thử mã của chính nó và không bao giờ tác động đến tác tử thực.
2. Kiểm thử nhanh tác tử tạm thời. Năm yêu cầu ít tốn kém xác nhận việc triển khai hoạt động trước khi đánh giá tiêu tốn token chấm điểm.
3. Đăng ký đánh giá với tên duy nhất cho lần chạy, khởi chạy và chờ:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Tạo một gói bằng chứng **bằng chứng** với `evals/evidence.jq`, ghi bảng tóm tắt vào công việc và làm bước kiểm tra thất bại nếu cổng kiểm soát không đạt.
5. Luôn luôn, kể cả khi thất bại hoặc bị hủy, xóa đánh giá và tác tử tạm thời:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Cách tính tỷ lệ đạt

`--fail-on "pass-rate=0.8"` lấy số hàng đạt chia cho tổng số hàng. Các hàng thất bại, gặp lỗi và bị bỏ qua đều bị tính vào kết quả, vì vậy một hàng bị lỗi ảnh hưởng đến lần chạy nhiều ngang một câu trả lời sai.

Định nghĩa trong `evals/azure.eval.yaml` dùng evaluator tích hợp sẵn `builtin.relevance` , chấm mỗi câu trả lời từ 1 đến 5. Một hàng đạt khi điểm của nó bằng hoặc cao hơn ngưỡng của evaluator, mặc định là 3 trừ khi bạn đặt `initializationParameters.threshold`. Lần chạy lại xác nhận ngưỡng theo từng evaluator được áp dụng. Mô hình chấm điểm lấy từ `MODEL_DEPLOYMENT`, nên lần chạy không cần triển khai nào khác.

Hai chi tiết đã làm mất thời gian trong lần chạy lại:

- **Ánh xạ phản hồi sang `{{sample.output_text}}`.** Ánh xạ mặc định gửi `sample.output_items`, dẫn đến lỗi ở những hàng mà tác tử gọi công cụ MCP được lưu trữ. Các hàng gặp lỗi đều bị tính vào tỷ lệ đạt.
- **Dùng tên đánh giá, không phải ID, cho lần chạy đầu tiên.** `azd ai eval run start` cần `--eval <name>` và `--path`. Lệnh `create` của runner mới luôn tạo một nhóm đánh giá mới, đó là lý do mỗi lần chạy có tên riêng và xóa nhóm đó.

### Mã thoát

Learn cho biết lệnh thoát với mã 1 khi vi phạm chất lượng và khi xảy ra lỗi vận hành. Trong lần chạy lại, azd 1.40.2 với `azure.ai.evaluations` 1.0.0-beta.2 thoát với mã **2** khi vi phạm chất lượng và mã **1** khi có lỗi vận hành. Workflow xem mọi mã thoát khác 0 là thất bại, nên không phụ thuộc vào sự khác biệt này. Các tập lệnh của bạn cũng nên làm như vậy.

### Nội dung bằng chứng

Bản xuất thô chứa toàn bộ câu trả lời của tác nhân, liên kết báo cáo và tên người dùng, vì vậy quy trình không bao giờ tải nó lên. `evals/evidence.jq` chỉ sao chép danh sách cho phép: cài đặt cổng kiểm tra, trạng thái và số lượng lượt chạy, mức sử dụng token; và với mỗi hàng là truy vấn, phiên bản tác nhân, bộ đánh giá, điểm số, ngưỡng, nhãn và lý do của giám khảo được cắt còn 300 ký tự. Lý do có thể trích vài từ từ câu trả lời, vì vậy hãy xem tạo phẩm này là dữ liệu nhạy cảm. Tệp được lưu giữ trong 14 ngày. Các tệp thô sẽ bị xóa ở bước dọn dẹp.

### Tự chạy cổng kiểm tra

Trước khi tin tưởng CI, hãy chạy cổng kiểm tra trên các tác nhân đã triển khai của bạn. `evals/azure.eval.yaml` đích `dev-onboarding`.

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

Lấy `<run-id>` từ đầu ra `run start` Truyền mã thoát của cổng kiểm tra cho `--arg gate_exit`. `export.json` chứa toàn bộ câu trả lời và liên kết báo cáo, vì vậy tệp đã được thêm vào git-ignored. Hãy xóa tệp khi bạn dùng xong. Trong PowerShell, thay `"$FOUNDRY_PROJECT_ENDPOINT"` bằng `$env:FOUNDRY_PROJECT_ENDPOINT` và dùng `cd lesson-13-agent-cicd\evals`.

### Các lựa chọn khác (Beta)

Learn cũng mô tả `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)nhận các ID tác nhân làm `name:version`. Đây là **Beta**, thẻ có thể thay đổi, và bài học này chưa chạy thử nó. Nếu sử dụng, hãy ghim nó vào một commit đã được rà soát như mọi action khác ở đây.

### Lưu ý về Evals API

OpenAI Python SDK hiển thị thông báo rằng Evals API của nền tảng OpenAI đã bị ngừng hỗ trợ, với ngày đóng cửa là 30 tháng 11 năm 2026. Các lượt chạy đánh giá trong bài học này vẫn thành công vào ngày 10 tháng 12 năm 2026, và các trang Learn về `azd ai eval` và GitHub Action, được kiểm tra vào ngày đó, không đề cập đến việc ngừng hỗ trợ. Bài học này sử dụng `azd ai eval`, đường dẫn mà Learn hướng dẫn cho các pipeline. Hãy đọc lại các trang Learn trong [Nguồn](#sources) trước khi dựa vào nó, và chú ý mọi thay đổi.

## Bảo vệ nhánh

Bảo vệ `main` trong **Settings** > **Branches** (hoặc một bộ quy tắc):

- Yêu cầu pull request trước khi hợp nhất, đồng thời yêu cầu Code Owners phê duyệt. Thêm một mục `CODEOWNERS` cho `.github/workflows/` để các thay đổi quy trình làm việc cần được những người phụ trách pipeline rà soát.
- Yêu cầu các kiểm tra trạng thái **Kiểm tra ngoại tuyến** và **Đánh giá tác nhân của pull request**.
- Yêu cầu các nhánh được cập nhật trước khi hợp nhất.
- Chặn force push và xóa nhánh.

Một công việc bắt buộc bị **bỏ qua** sẽ báo cáo `Success` và không chặn việc hợp nhất. Đó là cách pull request từ fork, pull request ở trạng thái nháp và trường hợp chưa thiết lập `AGENT_EVAL_ENABLED` vẫn vượt qua cổng kiểm tra trực tiếp. Với đóng góp từ fork, hãy rà soát thay đổi, sau đó đẩy nhánh lên kho lưu trữ của bạn để pull request đến từ cùng kho lưu trữ và chạy cổng kiểm tra. Hãy xem trạng thái `AGENT_EVAL_ENABLED` bị thiếu là cổng kiểm tra đã tắt, chứ không phải đã vượt qua.

## Kiểm soát chi phí

| Biện pháp | Cách các mẫu áp dụng |
| --- | --- |
| Bộ lọc đường dẫn | Cả hai quy trình chỉ chạy khi tác nhân, phần đánh giá, các trường hợp kiểm tra nhanh hoặc tệp quy trình làm việc thay đổi. |
| Tính đồng thời | Phần đánh giá hủy lượt chạy cũ hơn của cùng một pull request. Các công việc triển khai được xếp hàng thay thế, để việc triển khai không bị ngắt giữa chừng. |
| Quy tắc bỏ qua | Pull request ở trạng thái nháp, pull request từ fork và pull request của Dependabot không bao giờ khởi chạy công việc trực tiếp. |
| Một công tắc | Công việc trực tiếp vẫn tắt cho đến khi `AGENT_EVAL_ENABLED` được `true`. |
| Giới hạn số hàng | `MAX_ROWS` (25) khiến công việc ngoại tuyến thất bại trước khi tiêu tốn token. |
| Tập dữ liệu nhỏ | Một lượt đánh giá gồm năm hàng sử dụng khoảng 10 đến 12 nghìn token của giám khảo và mất 50 đến 75 giây. |

Các lượt gọi giám khảo được tính vào hạn mức token mỗi phút của bản triển khai, vì vậy hai pull request cùng đánh giá có thể gặp HTTP 429 trên một bản triển khai nhỏ. Nếu vậy, hãy dùng một bản triển khai riêng cho CI. Nếu runner dừng trước bước dọn dẹp, tác nhân và phần đánh giá tạm thời sẽ còn sót lại. Thỉnh thoảng hãy tìm và dọn các mục còn sót: tên tác nhân là `<agent>-pr<number>-<run id>`, phần đánh giá là `pr<number>-<run id>-<attempt>`. Xóa một phần đánh giá không xóa tập dữ liệu mà nó đã đọc: sau khi chạy lại các lệnh trong bài học này, những tập dữ liệu có tên `eval-data-<timestamp>` và có các hàng khớp với `evals/dataset.jsonl` vẫn còn trong dự án, vì vậy hãy dọn cả chúng (xem [Dọn dẹp](#clean-up)). Đừng chạy lại các cổng kiểm tra pull request theo lịch. Đánh giá liên tục trong môi trường production được trình bày ở [Bài học 12](../lesson-12-production-monitoring/README.md).

## Khôi phục phiên bản trước

`rollback.md` là sổ tay vận hành. Nói ngắn gọn: khôi phục là thay đổi định tuyến, không phải triển khai lại. Ghim endpoint vào phiên bản tốt gần nhất bằng `azd ai agent endpoint update`, sau đó xác minh phiên bản nào đang trả lời. Đừng vội xóa phiên bản lỗi. Learn nói rõ rằng xóa không phải là khôi phục.

## Tăng cường bảo mật pipeline

| Thực hành | Lý do |
| --- | --- |
| Ghim mọi action vào SHA commit đầy đủ, kèm phiên bản trong chú thích ở cuối | Thẻ có thể thay đổi. Thẻ bị xâm phạm sẽ chạy trong pipeline với quyền của bạn. |
| Để Dependabot cập nhật các mục ghim | Xem đoạn mã bên dưới. Nó cập nhật SHA và chú thích cùng lúc. |
| Bật chính sách kho lưu trữ yêu cầu action phải dùng SHA commit đầy đủ | Sau đó, nền tảng sẽ từ chối action chưa được ghim thay vì phụ thuộc vào việc rà soát. |
| `permissions: {}` ở đầu, rồi đặt riêng cho từng công việc | Một công việc không được cấp quyền nào mà nó không yêu cầu. `id-token: write` chỉ xuất hiện ở các công việc đăng nhập vào Azure. |
| `persist-credentials: false` khi checkout | Token của công việc không bị để lại trong kho lưu trữ đã checkout. |
| Không bao giờ dùng `pull_request_target` với mã từ pull request | Mã này chạy cùng các bí mật. Các mẫu này dùng `pull_request`. |
| Không bao giờ đặt `${{ github.event.* }}` văn bản bên trong `run:` | Tiêu đề và tên nhánh không đáng tin cậy sẽ trở thành mã shell. Hãy truyền chúng qua `env:`. |
| Đừng in `azd env get-values` hoặc `azd ai agent show` đầu ra thô | Chúng chứa ID và endpoint. Chỉ in hai trường bạn cần. |
| Giữ ID bên ngoài các khối `env:` của bước mà bạn không thể ẩn | GitHub in các giá trị `env:` của một bước ở đầu nhật ký, vì vậy các mẫu truyền ID lượt chạy qua các tệp trong `$RUNNER_TEMP`. |
| Rà soát các thay đổi đối với `.github/workflows/` thông qua Code Owners | Một pull request cùng kho lưu trữ có thể chỉnh sửa quy trình làm việc được cấp quyền truy cập Azure. Phê duyệt của `evaluation` môi trường là biện pháp kiểm soát thứ hai. |

Dependabot chỉ đọc các quy trình làm việc trong `.github/workflows/`, vì vậy hãy sao chép các mẫu trước. Lưu nội dung này thành `.github/dependabot.yml`:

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
| `azure/login` không thành công với `AADSTS70021`, không có bản ghi danh tính liên kết nào khớp | Chủ thể OIDC của công việc không có thông tin xác thực liên kết. Các công việc có `environment:` dùng chủ thể môi trường, còn `azd pipeline config` không tạo ra các chủ thể đó. | Thêm thông tin xác thực cho `repo:<owner>/<repo>:environment:<name>` ([bước 3](#add-the-environment-credentials)). |
| `azure/login` không thể lấy ID token | Công việc thiếu `id-token: write`. | Chỉ thêm quyền đó vào công việc này. |
| `azd deploy` hoặc `azd ai agent delete` không thành công do lỗi cấp quyền (thường là HTTP 403) | Danh tính thiếu vai trò Foundry User hoặc Contributor trong dự án. | Gán cả hai vai trò ở phạm vi dự án. |
| `azd ai agent show` không thành công trên môi trường azd mới | `show` đọc các giá trị mà `azd deploy` ghi vào môi trường azd, còn runner mới chưa có các giá trị đó. | Chạy `show` sau `azd deploy` trong cùng một công việc. `azd ai agent endpoint show` hoạt động trên môi trường mới. |
| `azd ai agent doctor` (không có `--local-only`) không thành công trên **Các tác nhân được lưu trữ đang hoạt động** | Tác nhân chưa được triển khai vào dự án đó. | Chạy `azd deploy`. Pipeline chỉ dùng `--local-only` trước khi triển khai. |
| “Dừng nếu có commit mới hơn” | Bạn đã phê duyệt hoặc chạy lại một lượt cũ hơn. | Phê duyệt lượt chạy mới nhất. Khôi phục là ghim lại phiên bản, không phải chạy lại ([rollback.md](rollback.md)). |
| Một trường hợp kiểm tra nhanh không thành công ở `contains_any` | Hoặc có hồi quy thực sự, hoặc cách diễn đạt đã thay đổi. | Đọc câu trả lời trong nhật ký công việc, chạy cùng trường hợp đó trên máy của bạn ([bước 2](#step-2-replay-the-smoke-cases)), rồi sửa hướng dẫn hoặc mở rộng các từ được chấp nhận. |
| Phần đánh giá có `errored` hàng | Ánh xạ phản hồi mặc định gây lỗi với các hàng gọi công cụ. | Ánh xạ `response` thành `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` không thành công | Lượt chạy đầu tiên cần tên phần đánh giá và `--path`. | Truyền tên vào như quy trình làm việc thực hiện. |
| Bước cổng kiểm tra thoát với mã 2 | Vi phạm chất lượng (xem [Mã thoát](#exit-codes)). | Đọc bảng tóm tắt công việc, rồi sửa tác nhân hoặc ngưỡng. |
| `azd ai eval` cảnh báo rằng không thể đọc trạng thái tiện ích mở rộng | `delete` đã chạy bên ngoài dự án azd. Cảnh báo này vô hại. | Bỏ qua. Kiểm tra xem phần đánh giá đã bị xóa chưa. |
| Phần đánh giá gặp HTTP 429 | Hạn mức của bản triển khai giám khảo đã cạn. | Chờ rồi chạy lại, tăng hạn mức hoặc dùng bản triển khai riêng cho CI. |
| Lỗi “Không có kiểm thử/test_*.py” | Tác nhân không có kiểm thử đơn vị. | Hãy thêm kiểm thử. Pipeline không có kiểm thử thì chẳng kiểm soát được gì. |
| Tác nhân còn sót có tên `<agent>-pr<number>-<run id>` | Bước dọn dẹp đã không chạy. | Xóa chúng trong cổng Foundry. |

## Dọn dẹp

Nếu bạn đã tạo một pipeline thực tế để thực hành, hãy xóa những gì đã tạo:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Lệnh đầu tiên xóa tác nhân mà dịch vụ `dev-onboarding` trong `azure.yaml` mô tả, cùng với mọi phiên bản của nó. Chạy lệnh trong thư mục tác nhân: azd tra cứu tên dịch vụ trong `azure.yaml`, vì vậy tên tác nhân khác tên dịch vụ sẽ bị từ chối. Thêm `--version <number>` để xóa một phiên bản. `azd ai eval delete` xóa phần đánh giá và các lượt chạy của nó, chứ không xóa tập dữ liệu đã đọc. Các tập dữ liệu có tên `eval-data-<timestamp>` với các hàng khớp với `evals/dataset.jsonl` vẫn còn trong dự án, vì vậy hãy liệt kê và xóa chúng nữa. Các lệnh tập dữ liệu đến từ tiện ích mở rộng Beta riêng, còn `azure.ai.dataset` và [Bài học 9](../lesson-9-agent-optimizer/README.md#clean-up) hướng dẫn cách cài đặt, các lệnh và lý do cần kiểm tra các hàng trong tập dữ liệu trước khi xóa theo tiền tố. Sau đó, xóa các môi trường trong **Settings** > **Environments** và biến `AGENT_EVAL_ENABLED` , đồng thời xóa các quy trình làm việc đã sao chép. Xóa đăng ký ứng dụng sẽ xóa các thông tin xác thực liên kết của nó.

## Những gì đã được xác thực

Đã kiểm tra vào ngày 10 tháng 12 năm 2026 với azd 1.40.2, `azure.ai.agents` 1.3.1 và `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Chạy trực tiếp** trên một dự án Microsoft Foundry dùng để thử nghiệm, bằng cách chạy thủ công các lệnh mà quy trình làm việc sử dụng với danh tính nhà phát triển:

- Áp dụng `azure.yaml` của Bài học 4 vào một thư mục tạm bằng `azd ai agent init --template`, sau đó `azd deploy --no-prompt`.
- Năm trường hợp kiểm tra nhanh (5 trên 5 đã đạt), cả qua tập lệnh runner trong [Bước 2](#step-2-replay-the-smoke-cases) và dưới dạng yêu cầu thuần trong [`rollback.md`](rollback.md), bằng bash và PowerShell.
- Ghim endpoint vào một phiên bản, triển khai phiên bản mới, đưa phiên bản đó vào sử dụng, kiểm tra phiên bản đang được phục vụ qua `agent_reference.version`, khôi phục phiên bản trước, và `azd ai agent delete --version`.
- Thay đổi `.agentignore` : với chính `.agentignore`, `azd package` của Bài học 4, đặt `azure.yaml` trong gói mã. Khi `azure.yaml` bị loại trừ, thay đổi bộ chọn phiên bản rồi chạy lại `azd deploy --no-prompt` không tạo phiên bản mới.
- Cổng đánh giá: `create`, `run start`, `run show --wait --fail-on`, `run output export`, và `delete`, bao gồm bộ lọc bằng chứng, ngưỡng riêng cho từng bộ đánh giá và mã thoát.
- Luồng tạo tác nhân tạm thời cho mỗi pull request, kèm bước dọn dẹp.
- `azd ai agent doctor --local-only` (7 đạt, 0 không đạt, 8 bị bỏ qua).

**Đã kiểm tra ngoại tuyến:** `tests/test_agent_cicd.py` phân tích cú pháp cả hai quy trình làm việc và kiểm tra các phiên bản cố định, quyền, trình kích hoạt, các trường hợp kiểm thử nhanh, tệp đánh giá, bộ lọc bằng chứng cũng như các lệnh và cờ trong README này. `actionlint` ShellCheck phiên bản 1.7.12 không báo lỗi nào cho cả hai mẫu.

**Chưa chạy:**

- Một lần chạy quy trình làm việc trên GitHub-hosted, vì vậy chưa kiểm thử phê duyệt môi trường, đăng nhập OIDC từ runner, hành vi đồng thời khi một công việc chờ phê duyệt và việc tải lên cấu phần.
- `azd pipeline config` và `az ad app federated-credential create`. Mô tả của chúng được lấy từ văn bản trợ giúp và mã nguồn azd.
- Tác vụ `microsoft/ai-agent-evals` Action.
- Bộ vai trò Azure tối thiểu. Lần chạy lại sử dụng danh tính nhà phát triển.
- Việc xóa một agent có đồng thời xóa danh tính agent Entra của nó hay không.
- Các dự án staging và production riêng biệt. Lần chạy lại sử dụng một dự án cho cả hai giai đoạn.

## Nguồn

- [Thiết lập CI/CD cho các agent được lưu trữ bằng Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (bản xem trước)
- [Thiết lập CI/CD cho một agent được lưu trữ](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Cách chạy đánh giá trong GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (bản xem trước)
- [Chạy đánh giá agent bằng CLI azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (bản xem trước)
- [Tổng quan về tiện ích mở rộng đánh giá Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Đưa các agent được lưu trữ lên production bằng Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Quản lý các agent được lưu trữ](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Vòng đời phát triển agent trong Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Các agent được lưu trữ trong Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Lịch ngừng cung cấp mô hình](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Xác thực với Azure từ GitHub Actions bằng OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Khám phá khả năng hỗ trợ CI của Azure Developer CLI/quy trình CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Ghi chú phát hành azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Giới thiệu về tăng cường bảo mật bằng OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Quản lý môi trường triển khai](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Tài liệu tham khảo về sử dụng an toàn](https://docs.github.com/en/actions/reference/security/secure-use)
- [Luôn cập nhật các action của bạn bằng Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Sử dụng điều kiện để kiểm soát việc thực thi công việc](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) và [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Các bước tiếp theo

- Theo dõi agent sau khi phát hành: [Bài học 12: giám sát production](../lesson-12-production-monitoring/README.md).
- Cải thiện agent từ các dấu vết của nó trước lần phát hành tiếp theo: [Bài học 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Chạy công việc theo lịch với agent của bạn: [Bài học 10: quy trình thường lệ](../lesson-10-routines/README.md).
- Trang bị cho agent bộ nhớ và kỹ năng: [Bài học 14: bộ nhớ và kỹ năng](../lesson-14-memory-and-skills/README.md).
- Xem lại chính quá trình triển khai: [Bài học 4](../lesson-4-agentdeployment/README.md) và [Bài học 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->