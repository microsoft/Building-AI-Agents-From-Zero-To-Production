# Bài 11: Tạo giọng nói cho tác tử của bạn bằng tác tử giọng nói Foundry

> **Trạng thái (đã đối chiếu với Microsoft Learn vào ngày 10 tháng 12 năm 2026).** Microsoft Foundry **tác tử giọng nói hiện
> được cung cấp rộng rãi (GA)**. Một số thành phần liên quan vẫn đang ở **bản xem trước**: tác tử giọng nói GPT-Live
> (`sub_protocol: live`), mô hình `microsoft-realtime-flash-1` , liên kết SIP, chiến dịch điện thoại,
> chuyển giao sau cuộc gọi, tác tử phụ nội tuyến và WebRTC. Bài học này chỉ dùng lộ trình GA và đánh dấu mọi thành phần
> xem trước. *Bản xem trước* có nghĩa là không có thỏa thuận mức dịch vụ, các tính năng có thể thay đổi và Microsoft
> không khuyến nghị sử dụng trong môi trường production.

> **Những gì đã được xác thực.** Chạy trực tiếp vào ngày 10 tháng 12 năm 2026 với một dự án Foundry dùng tạm:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), tạo tác tử giọng nói được quản lý
> và `voice_client.py` với `--text` và `--wav` (lời chào, lệnh gọi công cụ, bản chép lời và âm thanh
> trở lại). **Chưa chạy:** `azd deploy` đến khi hoàn tất (xem phần cuối), ứng dụng khách micrô, lộ trình trình bao bọc được lưu trữ và sân chơi. Các kiểm thử ngoại tuyến chạy trong CI mà không cần tài khoản Azure.
> lộ trình trình bao bọc được lưu trữ và sân chơi. Các kiểm thử ngoại tuyến chạy trong CI mà không cần tài khoản Azure.

Trong [Bài 2](../lesson-2-agent-development/README.md) bạn đã xây dựng các tác tử văn bản. Nhiều người dùng thực tế không
muốn nhập: họ muốn trò chuyện rảnh tay và nghe câu trả lời trong chưa đầy một giây. Một **tác tử giọng nói**
thực hiện chính xác điều đó. Trong bài này, bạn tạo một tác tử bằng một `azd` lệnh, triển khai tác tử và thực hiện một
cuộc hội thoại với nó từ Python **mà không cần micrô**.

## Bạn sẽ học được gì

- Tác tử giọng nói khác với các tác tử văn bản bạn đã xây dựng trước đây như thế nào.
- Hai cách chạy tác tử: **được quản lý** (Foundry lưu trữ mọi thứ) hoặc **trình bao bọc được lưu trữ** (mã của bạn
  tạo ra câu trả lời).
- Chức năng của mô hình thời gian thực, giọng nói, phát hiện lượt nói và các cài đặt phiên âm.
- Cách ứng dụng khách kết nối qua WebSocket và thứ tự các sự kiện bạn thấy trong cuộc hội thoại.
- Cách kiểm thử bằng văn bản đã nhập hoặc tệp âm thanh đã ghi, và (nếu muốn,) bằng micrô.
- Những điều cơ bản về độ trễ, chi phí, khu vực và bảo mật.

## Điều kiện tiên quyết

1. [Bài 2](../lesson-2-agent-development/README.md) (bạn đã biết tác tử, chỉ dẫn và công cụ là gì).
2. Một dự án Microsoft Foundry ở khu vực có hỗ trợ tác tử giọng nói (xem
   [các khu vực được hỗ trợ](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   và trang **Mô hình** của dự án).
3. Vai trò **Người dùng Foundry** trong dự án (cho phép bạn tạo và gọi tác tử).
4. Đã đăng nhập Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 trở lên** cùng phần mở rộng
   `azure.ai.agents` phần mở rộng **1.0.0 trở lên** (bài học chạy với azd 1.40.2 và phần mở rộng 1.3.1), và
   **Python 3.12 trở lên**.
5. **Lưu ý về chi phí.** Tác tử giọng nói tính phí đầu vào và đầu ra của mô hình thời gian thực (token âm thanh), nhận dạng tiếng nói
   cho bản chép lời và mọi tính năng điện thoại hoặc hình đại diện bạn thêm. Một cuộc hội thoại kiểm thử ngắn
   tốn vài xu; để phiên mở thì không. Xem
   [Định giá cho tác tử dựa trên giọng nói](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Thiết lập Python từ thư mục bài học:

```powershell
cd lesson-11-voice-agents
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
cd lesson-11-voice-agents
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 1. Tác tử giọng nói hay tác tử văn bản?

Một **tác tử giọng nói** là tác tử Foundry có thời gian chạy là một **phiên thoại và âm thanh** trực tiếp thay vì một
yêu cầu và phản hồi. Âm thanh truyền theo cả hai chiều qua một kết nối mở. Foundry chạy
phiên thông qua **Voice Live**, dịch vụ xử lý nhận dạng tiếng nói, **lượt nói** (xác định
khi nào bạn ngừng nói), mô hình và tổng hợp tiếng nói.

| | Tác tử văn bản (Bài 2) | Tác tử giọng nói |
|---|---|---|
| Đầu vào và đầu ra | Văn bản, một yêu cầu và một phản hồi | Âm thanh truyền liên tục theo cả hai chiều (cũng dùng được văn bản) |
| Kết nối | HTTPS (Responses API) | Một WebSocket cho mỗi cuộc hội thoại |
| Ai quyết định khi nào lượt nói kết thúc | Bạn (bạn gửi một tin nhắn) | Dịch vụ (phát hiện lượt nói) |
| Người dùng có thể ngắt lời không? | Không | Có (ngắt lời) |
| Kiểm thử bằng `azd ai agent invoke` | Có | **Không.** Đây không phải ứng dụng khách thoại. Hãy dùng sân chơi hoặc ứng dụng khách Voice Live, chẳng hạn như ứng dụng trong bài học này |
| Chế độ tương tác | Có thể thay đổi | **Cố định khi tạo.** Để chuyển đổi, hãy tạo tác tử khác |

Có hai **kiến trúc** khác nhau. Dịch vụ chọn một kiến trúc dựa trên mô hình bạn chọn:

| Kiến trúc | Luồng | Chọn khi |
|---|---|---|
| **Thoại và âm thanh tự nhiên** (mô hình thời gian thực) | âm thanh đầu vào, mô hình, âm thanh đầu ra | Bạn muốn cuộc hội thoại tự nhiên nhất và có độ trễ thấp nhất. Bài học này sử dụng kiến trúc này |
| **Theo chuỗi** | nhận dạng tiếng nói, mô hình văn bản, tổng hợp tiếng nói | Bạn cần một mô hình văn bản, toàn quyền kiểm soát việc phiên âm hoặc giọng nói Azure, và chấp nhận độ trễ cao hơn |

## 2. Được quản lý hay trình bao bọc được lưu trữ?

| Tùy chọn | Logic của bạn chạy ở đâu | Trạng thái | Dùng khi |
|---|---|---|---|
| **Tác tử giọng nói được quản lý** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Không cần mã, không cần bộ chứa, **không cần tự triển khai mô hình** | GA | Chỉ cần chỉ dẫn và công cụ. **Bài học này** |
| Tác tử giọng nói được quản lý với mô hình của riêng bạn (`modelType: self_deployed`) | Foundry, trên một bản triển khai do bạn tạo | GA | Bạn phải dùng bản triển khai của riêng mình (hạn mức, tuân thủ, mô hình văn bản theo chuỗi) |
| **Trình bao bọc giọng nói được lưu trữ** (`conversationEngine: { type: hosted_agent }`) | Tác tử được lưu trữ của bạn ([Bài 4](../lesson-4-agentdeployment/README.md)) tạo văn bản câu trả lời; trình bao bọc giọng nói bổ sung khả năng phát ngôn | Xem bài viết trên Learn: một số phần được đánh dấu là bản xem trước | Logic của bạn cần mã tùy chỉnh, chẳng hạn như khung làm việc hoặc quyền truy cập dữ liệu riêng tư |

Cả hai tùy chọn được quản lý đều mang lại trải nghiệm ứng dụng khách giống nhau. Trình bao bọc được lưu trữ thêm hai dịch vụ trong cùng một
`azure.yaml` (đích được lưu trữ và một trình bao bọc giọng nói trỏ đến đích đó bằng `conversationEngine`). Bài học này
không triển khai trình bao bọc đó; hãy bắt đầu từ
[hướng dẫn trên Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Các cài đặt định hình cuộc hội thoại

| Cài đặt | Chức năng | Trong bài học này |
|---|---|---|
| **Mô hình** (`model.id`) | Mô hình giọng nói thời gian thực. Với `modelType: managed`, **dịch vụ** lưu trữ mô hình | `gpt-realtime-2.1` |
| **Giọng nói** (`voice`, hoặc `audio.output.voice`) | Cách tác tử phát âm. Các giọng nói tiêu chuẩn của Azure như `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Phát hiện lượt nói** (`audio.input.turnDetection`) | Khi người gọi nói xong. Được bật theo mặc định. Các loại bao gồm `server_vad` (dựa trên khoảng lặng), `semantic_vad` và các loại ngữ nghĩa của Azure | Mặc định |
| **Phiên âm** (`audio.input.transcription`) | Văn bản những gì người gọi đã nói, dùng cho nhật ký và hiển thị. Một *tên* mô hình `azure-speech`, không phải bản triển khai | Mặc định |
| **Lời chào** (`greeting`) | Những gì tác tử nói khi bắt đầu phiên | Một mẫu |
| **Chỉ dẫn** | Lời nhắc bằng giọng nói ngắn gọn: tính cách, môi trường (“trong cuộc gọi”), giọng điệu, mục tiêu, các giới hạn | Xem `azure.yaml` |
| **Công cụ** (`tools`) | Các hàm mà tác tử có thể gọi. Ứng dụng khách của bạn chạy `function` công cụ rồi trả về kết quả | `get_onboarding_checklist` |
| **Định dạng âm thanh** | PCM đơn âm 24 kHz, 16 bit theo mặc định | Không đổi |

Mở `azure.yaml` trong thư mục này. Mọi nội dung ở trên mà bạn thiết lập đều nằm trong một khối dịch vụ, không cần mã.
Learn gọi toàn bộ danh sách trường nâng cao
[Cấu hình tác tử giọng nói](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Chọn mô hình khi đã mở lịch ngừng hỗ trợ.** Các mô hình thời gian thực ngừng hỗ trợ theo
> lịch đã công bố. Vào ngày 10 tháng 12 năm 2026, Learn liệt kê `gpt-realtime` (2025-08-28) sẽ ngừng hỗ trợ vào ngày 2 tháng 3 năm 2027 (mô hình thay thế
> `gpt-realtime-2.1`), `gpt-realtime-mini` vào ngày 15 tháng 6 năm 2027 (mô hình thay thế `gpt-realtime-2.1-mini`) và
> `gpt-live-1` vào ngày 10 tháng 9 năm 2027 (mô hình thay thế `gpt-live-1.1`). Tài liệu `azd` trợ giúp vẫn hiển thị
> `gpt-realtime` là mô hình mặc định, vì vậy bài học này đặt `gpt-realtime-2.1` một cách tường minh. Hãy kiểm tra
> [lịch ngừng hỗ trợ mô hình](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> trước khi xây dựng. Chính sách khóa học về `gpt-5.1` dành cho tác tử văn bản không áp dụng cho mô hình thời gian thực. Đây là
> các dòng mô hình riêng biệt, có lịch riêng.

## 4. Tạo và triển khai tác tử giọng nói

`azd ai agent init --kind prompt-voice` tạo tệp kê khai cho bạn. Kho lưu trữ này đã có sẵn
kết quả cùng với chỉ dẫn, lời chào và công cụ của Dev Buddy, vì vậy bạn có thể bỏ qua `init` và dùng `azure.yaml` nguyên trạng.
Để xem `init` tạo ra những gì, hãy chạy lệnh trong một thư mục tạm trống:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Lệnh ghi `kind: prompt-voice`, `modelType: managed`, `model.id` và `voice`. `--voice`
cờ **mới** dành riêng cho tác tử giọng nói: để đổi giọng nói sau này, hãy chỉnh sửa `azure.yaml`. Lưu ý rằng `init` với một
dự án hiện có cũng ghi điểm cuối của dự án vào `azure.yaml`. Đừng cam kết tệp đó cùng với
điểm cuối thực của bạn trong đó.

Để triển khai tác tử trong bài học này, hãy sao chép `azure.yaml` vào một thư mục trống, rồi chạy `azd ai agent init`
và chọn dự án của bạn, hoặc trỏ đến dự án bạn đã có. Các bước bên dưới giả định bạn đang ở trong một
thư mục có `azure.yaml` xác định `dev-onboarding-voice` dịch vụ và môi trường azd:

```powershell
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

```bash
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

`azd provision` chỉ cần dùng khi dự án chưa tồn tại; nếu dùng lại một dự án hiện có,
hãy bỏ qua. Trong đầu ra điểm cuối, hãy tìm `endpoints.voice` kết thúc bằng `/endpoint/protocols/voice?api-version=v1`.
Đó là địa chỉ WebSocket của giao thức thoại.

## 5. Kết nối từ Python mà không cần micrô

`voice_client.py` mở WebSocket Voice Live đến tác tử của bạn bằng SDK Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) và thông tin đăng nhập của riêng bạn
(`DefaultAzureCredential`). Chỉ cần điểm cuối dự án và tên tác tử:

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:VOICE_AGENT_NAME = "dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export VOICE_AGENT_NAME="dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

Ứng dụng khách in lời chào, thực hiện câu hỏi của bạn, xử lý mọi lệnh gọi công cụ cục bộ rồi in bản chép lời,
lượng âm thanh nhận được, thời gian đến âm thanh đầu tiên và các loại sự kiện mà ứng dụng nhận được. Để gửi cho tác tử một câu hỏi đã ghi
như thể câu hỏi được nói qua micrô, hãy truyền tệp WAV đơn âm 24 kHz, 16 bit bằng `--wav question.wav`; ứng dụng khách
truyền tệp theo thời gian thực, sau đó gửi thêm một giây im lặng để tính năng phát hiện lượt nói nhận biết bạn đã ngừng nói.

### Luồng sự kiện

Bạn không cần ghi nhớ giao thức, nhưng biết thứ tự sự kiện sẽ giúp bạn gỡ lỗi:

| Bước | Sự kiện (từ máy chủ đến ứng dụng khách, trừ khi ghi chú khác) | Ý nghĩa |
|---|---|---|
| 1 | `session.created`, `session.updated` | Phiên đã mở bằng các cài đặt của tác tử |
| 2 | `response.created`, sau đó `response.output_audio.delta` và `response.output_audio_transcript.*` | Lời chào được phát |
| 3 | `conversation.item.create` và `response.create` (từ ứng dụng khách đến máy chủ) | Bạn gửi một lượt bằng văn bản. Với âm thanh, bạn gửi `input_audio_buffer.append` thay vào đó |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Tính năng phát hiện lượt nói nhận thấy bạn bắt đầu và ngừng nói (chỉ dành cho âm thanh) |
| 5 | `conversation.item.input_audio_transcription.completed` | Văn bản những gì bạn đã nói |
| 6 | `response.function_call_arguments.done` | Tác tử muốn dùng công cụ của bạn. Bạn phản hồi bằng một mục `function_call_output` và `response.create` |
| 7 | `response.output_audio.delta` (nhiều), `response.output_audio_transcript.done` | Câu trả lời được nói thành tiếng, chia thành các đoạn nhỏ để bạn phát ngay khi chúng đến |
| 8 | `response.done` | Lượt nói đã kết thúc. `status` là `completed`, hoặc cho biết lý do không làm được. |

Mọi thứ đều là văn bản JSON trên một WebSocket; âm thanh được mã hóa base64 bên trong `delta`.
cùng các sự kiện đó, vì vậy SDK hiển thị chúng dưới dạng các đối tượng có kiểu.

## 6. Tùy chọn: dùng micrô

`voice_mic.py` truyền âm thanh từ micrô của bạn đến tác tử và phát câu trả lời, đồng thời cho phép ngắt lời (khi bạn nói,
âm thanh đang chờ sẽ bị loại bỏ). Hãy dùng tai nghe để tác tử không nghe thấy chính nó.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Bước này **là tùy chọn và chưa được xác thực** trong khóa học này: máy kiểm thử không có phần cứng âm thanh. Nếu
> nó hoạt động không đúng, hãy thử cùng tác tử đó trong sân chơi trên cổng Foundry (**Tạo > Tác tử >** tác tử của bạn **> Mở
> trong sân chơi**) để phân biệt sự cố ở máy khách với sự cố ở tác tử.

## 7. Độ trễ, chi phí, khu vực và bảo mật

- **Độ trễ.** Để cuộc trò chuyện tự nhiên, âm thanh đầu tiên cần đến trong chưa đầy một giây. Máy khách in ra
  *thời gian đến âm thanh đầu tiên*. Các lệnh gọi công cụ làm tăng thời gian này, vì vậy hãy giữ cho công cụ hoạt động nhanh và dùng phản hồi tạm thời (ngắn như
  "chờ một chút") cho những tác vụ chậm. Kiến trúc phân tầng làm tăng thêm một chặng ở mỗi giai đoạn.
- **Chi phí.** Phí được tính theo token âm thanh và các dịch vụ giọng nói, vì vậy ngay cả một phiên dài không có tiếng
  vẫn tốn phí. Hãy đóng các phiên không còn cần thiết. Sự kiện `response.done` có thể bao gồm chi phí ước tính mà
  máy khách in ra. Hãy xem đó là mức ước tính, không phải hóa đơn.
- **Khu vực và mô hình.** Tính khả dụng phụ thuộc vào khu vực dự án, mô hình, giọng nói và gói đăng ký.
  Hãy kiểm tra trang **Mô hình** trên cổng thông tin, không chỉ dựa vào bài học này.
- **Bảo mật.** Tuyệt đối không đưa khóa hoặc token vào trang web hay ứng dụng di động. Máy khách Python đăng nhập bằng
  danh tính Microsoft Entra ID của bạn. Ứng dụng trình duyệt nên nhận thông tin xác thực có thời hạn ngắn từ **chính
  dịch vụ phụ trợ**, của bạn, nơi lưu giữ danh tính và vai trò Foundry User. Đừng ghi nhật ký toàn bộ âm thanh hoặc bản chép lời:
  giọng nói có thể nhận dạng một người, vì vậy `.gitignore` loại trừ `*.wav`.
- **Biện pháp bảo vệ.** Hãy ghi rõ trong hướng dẫn rằng tác tử không được yêu cầu mật khẩu hoặc token, giống như
  hướng dẫn của bài học này, và thêm chính sách an toàn nội dung như trong [Bài học 5](../lesson-5-hosted-agents-production/README.md).

## 8. Dọn dẹp

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Thêm `--force` vì nếu không, tác tử có phiên đang hoạt động hoặc mới đây sẽ không bị xóa. Xóa các tệp cục bộ
`reply.wav` . Nếu `azd` bạn đã tạo một dự án riêng cho mình, `azd down` sẽ xóa **toàn bộ nhóm
tài nguyên**: đừng bao giờ chạy lệnh đó trên một dự án được dùng chung.

## Khắc phục sự cố

| Triệu chứng | Nguyên nhân | Cách khắc phục |
|---|---|---|
| `azd ai agent invoke` báo rằng không thể bắt đầu cuộc trò chuyện bằng giọng nói | Tác tử giọng nói không phải là tác tử văn bản | Dùng `voice_client.py` hoặc sân chơi |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Thiếu biến | Đặt biến thành điểm cuối của dự án (với `/api/projects/<project>`) |
| `Could not get an access token` | Chưa đăng nhập | Chạy `az login` |
| `403` hoặc gặp lỗi quyền khi kết nối | Thiếu vai trò | Yêu cầu cấp **Foundry User** cho dự án |
| Mô hình hoặc giọng nói bị từ chối khi triển khai | Không khả dụng ở khu vực của bạn | Chọn một mô hình hoặc giọng nói khác trên trang **Mô hình** của cổng thông tin, hoặc chọn khu vực khác |
| `needs 24 kHz, 16-bit, mono PCM` | Định dạng WAV không đúng | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Tác tử kết thúc mà không có âm thanh | Đã xóa phương thức đầu ra âm thanh | Giữ `outputModalities` làm mặc định hoặc thêm `audio` |
| Không có bản chép lời về những gì bạn đã nói | Đã tắt tính năng chuyển giọng nói thành văn bản | Đặt `audio.input.transcription.model` thành `azure-speech` |
| Tác tử liên tục tự trả lời chính mình | Loa phát âm thanh vào micrô | Đeo tai nghe |
| `Timed out waiting for the agent` | Công cụ chậm hoặc thiếu năng lực xử lý | Tăng `--timeout`, kiểm tra công cụ |

## Những gì đã được xác thực

Đã kiểm tra trực tiếp bằng `azure-ai-projects` 2.11.0 và mô hình được quản lý `gpt-realtime-2.1` (không cần mô hình
riêng do bạn triển khai):

- **`azd ai agent init`** với `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  đã tạo ra cấu trúc manifest được dùng ở đây (`modelType: managed`, `model.id`, ở cấp cao nhất `voice`). Nó ghi
  điểm cuối dự án thực tế của bạn vào `azure.yaml`, vì vậy đừng commit tệp đó.
- **`azd deploy`** đã chấp nhận manifest và chuyển đến "Deploying voice agent", nhưng trên máy kiểm thử, thao tác
  đã thất bại ba lần với lỗi `AzureDeveloperCLICredential: exit status 1`: một yêu cầu `az` token chậm đã vượt quá
  thời gian chờ đăng nhập ngắn của azd. Thay vào đó, chúng tôi đã tạo phiên bản tác tử tương tự bằng SDK Python
  (`agents.create_version` với cùng mô hình, hướng dẫn, lời chào và công cụ). Nếu gặp lỗi này,
  hãy khởi động trước bằng `az account get-access-token`, rồi thử lại. Khóa học này chưa xác nhận được một lần triển khai azd thành công.
- **`--text "What should I do on day two?"`**: lời chào được phát dưới dạng âm thanh (sau khoảng 9 giây), tác tử đã gọi
  `get_onboarding_checklist` bằng `{"day": 2}`, đọc lại ba mục và truyền phát khoảng 14 giây âm thanh
  kèm bản chép lời. Thời gian đến âm thanh đầu tiên là 0,78 giây, tính cả lần gọi công cụ. Khoảng 120 sự kiện, chủ yếu là
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` và `response.output_item.added`. Dịch vụ báo cáo khoảng
  0,013 USD cho lượt tương tác (theo ước tính).
- **`--wav`** với tệp đơn âm 24 kHz được truyền phát theo thời gian thực: tác tử trả lời và gọi công cụ
  (âm thanh đầu tiên xuất hiện sau 1,5 giây), nhưng máy khách in ra `Heard: (nothing)`, vì vậy không có bản chép lời đầu vào nào được trả về trong
  lần chạy đó. Hãy xem bản chép lời giọng nói của chính bạn là chưa được xác nhận.
- Dọn dẹp: tác tử đã bị xóa bằng tùy chọn force và lệnh liệt kê sau đó cho thấy không còn tác tử nào.

## Nguồn

- [Hướng dẫn bắt đầu nhanh: Tạo tác tử nhắc lệnh dựa trên giọng nói](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Cấu hình tác tử giọng nói](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Tác tử trong Microsoft Foundry (tác tử giọng nói, tính năng GA và tính năng xem trước)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Triển khai tác tử giọng nói được lưu trữ](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Định giá cho tác tử dựa trên giọng nói](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Khu vực và giới hạn được hỗ trợ](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Lịch ngừng hỗ trợ mô hình](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Các bước tiếp theo

- Quay lại [Bài học 2: xây dựng tác tử](../lesson-2-agent-development/README.md).
- Tiếp theo, [Bài học 12: giám sát tác tử trong môi trường sản xuất](../lesson-12-production-monitoring/README.md). Các
  biểu đồ giọng nói, chẳng hạn như độ trễ kết nối, cần Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->