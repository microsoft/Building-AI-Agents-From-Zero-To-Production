# Bài học 6: Bộ công cụ Microsoft — Công cụ được quản trị cho các tác tử

Do [Bài học 5](../lesson-5-hosted-agents-production/README.md) tác tử được lưu trữ của bạn chạy trong
môi trường production với trạng thái lưu trữ và quản trị mà tổ chức của bạn cần. Nhưng hãy nhìn lại
tác tử của Bài học 4: mọi công cụ đều được **mã hóa cứng** vào `main.py` — URL MCP Microsoft Learn,
kho vector tìm kiếm tệp, v.v. Cách đó hiệu quả với một tác tử. Nhưng cách đó **không** mở rộng
được cho một tổ chức có hàng chục tác tử và nhóm.

Bài học này giới thiệu **Microsoft Toolbox**: cách Foundry cho phép bạn xác định một bộ công cụ được tuyển chọn
công cụ **một lần**, quản lý chúng **tập trung**, và cung cấp cho mọi tác tử thông qua một **điểm cuối duy nhất,
được quản trị**. Dịch vụ [Toolbox được cung cấp rộng rãi](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
các công cụ riêng lẻ và tích hợp máy khách có thể có trạng thái phát hành khác nhau.

## Mục tiêu học tập

Kết thúc bài học này, bạn sẽ có thể:

- Giải thích vấn đề bùng phát số lượng công cụ mà Toolbox giải quyết.
- Mô tả cách xây dựng, khám phá, sử dụng và quản trị các công cụ trong toolbox.
- **Xây dựng** một phiên bản toolbox bằng Foundry SDK.
- **Sử dụng** toolbox từ một tác tử Microsoft Agent Framework chạy cục bộ thông qua một điểm cuối MCP.
- Dùng **quản lý phiên bản** để triển khai thay đổi công cụ mà không cần sửa mã tác tử hoặc triển khai lại.
- Áp dụng **quản trị**: RBAC, chèn thông tin xác thực và các chính sách (RAI) .

---

## Điều kiện tiên quyết

1. Đã hoàn thành [Bài học 4](../lesson-4-agentdeployment/README.md) và lý tưởng nhất là
   [Bài học 5](../lesson-5-hosted-agents-production/README.md).
2. Một **dự án Microsoft Foundry** có quyền tạo và quản lý tài nguyên toolbox.
3. **Azure CLI** đã xác thực: `az login`. Mẫu yêu cầu token cho
   `https://ai.azure.com/.default` bằng danh tính nhà phát triển của bạn.
4. **Python 3.12+** đã cài đặt các phần phụ thuộc của khóa học (`python -m pip install -r requirements.txt`
   từ thư mục gốc của kho lưu trữ).
5. Một bản triển khai mô hình (ví dụ `gpt-5.1`). Trong thư mục gốc `.env`, đặt `FOUNDRY_PROJECT_ENDPOINT`
   thành điểm cuối dự án của bạn và `FOUNDRY_MODEL` thành **tên bản triển khai**.

---

## 1. Vấn đề: bùng phát số lượng công cụ

Một tác tử có thể phụ thuộc vào nhiều công cụ — API REST, máy chủ MCP, bộ kết nối và luồng — mỗi công cụ
có mô hình xác thực riêng và nhóm phụ trách riêng. Khi mở rộng trong một tổ chức:

- Các nhóm **tái triển khai cùng một công cụ** một cách độc lập.
- **Thông tin xác thực bị nhân bản** giữa các tác tử và kho mã.
- **Việc quản trị trở nên thiếu nhất quán** — mỗi tác tử tự thực thi (hoặc quên) chính sách.
- Có **ít khả năng quan sát** những công cụ nào tồn tại hoặc ai đang sử dụng chúng.

Nhà phát triển bị đình trệ — không phải vì mô hình không đủ khả năng, mà vì **tích hợp công cụ trở thành
nút thắt cổ chai**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

Doanh nghiệp vốn đã có hạ tầng — cổng kết nối, kho lưu trữ thông tin xác thực, chính sách, khả năng quan sát.
Điều còn thiếu là trải nghiệm dành cho nhà phát triển, giúp đóng gói các thành phần đó thành thứ **có thể tái sử dụng,
dễ khám phá và được quản trị theo mặc định**. Đó chính là Toolbox.

---

## 2. Toolbox là gì

Một **Toolbox** là một **tài nguyên Foundry được quản lý**. Bạn định nghĩa một bộ công cụ được tuyển chọn một lần, quản lý
chúng tập trung trong Foundry và cung cấp thông qua **một điểm cuối tương thích MCP duy nhất** mà bất kỳ
tác tử nào cũng có thể sử dụng. Khi chạy, nền tảng xử lý **việc chèn thông tin xác thực, làm mới token và
thực thi chính sách doanh nghiệp**.

Vì toolbox là một tài nguyên được quản lý, bạn có thể thêm, xóa hoặc cấu hình lại công cụ **mà không cần
thay đổi mã trong tác tử** — tác tử luôn kết nối đến cùng một điểm cuối.

Tổng quan về [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
mô tả bốn cách làm việc với công cụ:

| Trụ cột | Chức năng |
|--------|-----------------|
| **Xây dựng** | Chọn công cụ, cấu hình kết nối và phát hành một phiên bản. |
| **Khám phá** | Dùng tính năng tìm kiếm công cụ để tìm công cụ phù hợp mà không cần liệt kê mọi định nghĩa trong từng yêu cầu gửi đến mô hình. |
| **Sử dụng** | Kết nối tác tử với một điểm cuối tương thích MCP duy nhất để khám phá và gọi công cụ. |
| **Quản trị** | Quản lý quyền truy cập, chính sách và việc nâng cấp phiên bản một cách tập trung. |

Bề mặt sử dụng **mở**: bất kỳ môi trường chạy hoặc máy khách tương thích MCP nào cũng có thể dùng toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio hoặc
mã tùy chỉnh.

Toolbox được dùng chung giữa các loại tác tử, không chỉ dành riêng cho tác tử được lưu trữ.
Một tác tử prompt sử dụng bộ điều phối Microsoft Copilot **(bản xem trước)** có thể gọi toolbox, nhưng
danh tính phiên bản riêng của nó cần có vai trò **Foundry User** trên dự án, tách biệt với vai trò người dùng của bạn.
Chỉ gán vai trò đó sau khi tác tử đã tồn tại; xem
[các điều kiện tiên quyết về danh tính của bộ điều phối](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Các loại công cụ mà toolbox có thể chứa

Tìm kiếm trên web · MCP · Azure AI Search · Trình thông dịch mã · Tìm kiếm tệp · OpenAPI · **Tác tử với tác tử
(A2A)** · Fabric IQ · Tìm kiếm công cụ · Work IQ · Tự động hóa trình duyệt · Tham chiếu kỹ năng (bản xem trước), cùng với một
**hàng rào bảo vệ (RAI) chính sách** được áp dụng ở lớp toolbox.

> **Mẹo:** Dùng tên riêng biệt và mô tả rõ ràng để mô hình có thể phân biệt các công cụ tương tự nhau.
> Xem [hướng dẫn về toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> để biết khả năng hỗ trợ theo công cụ, khu vực, mô hình và máy khách.

---

## 3. Xây dựng toolbox

Với `azure-ai-projects` gói `project.toolboxes.create_version` và một
lớp công cụ dành riêng cho toolbox của khóa học, hãy dùng. Ví dụ sau phát hành một phiên bản có chứa chức năng chỉ đọc
tìm kiếm tài liệu Microsoft Learn. **Chạy lệnh này sẽ ghi vào dự án Foundry của bạn**. Nếu bạn đã
có toolbox, hãy bỏ qua bước này và dùng điểm cuối dành cho bên sử dụng.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

Máy chủ MCP công khai của Learn không cần thông tin xác thực cho dịch vụ hạ nguồn. Với máy chủ được bảo vệ,
hãy cấu hình một **kết nối** Foundry và tham chiếu đến nó bằng `project_connection_id`; đừng đưa khóa API vào tác tử. Bạn cũng có thể quản lý toolbox bằng REST API,
hoặc Foundry Toolkit. `azd`hoặc Foundry Toolkit.

---

## 4. Sử dụng toolbox từ tác tử

Toolbox cung cấp một **điểm cuối MCP**. Có hai mô hình:

| Vai trò | Điểm cuối | Khi nào nên dùng |
|------|----------|-------------|
| **Bên sử dụng toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Kết nối các tác tử. Luôn cung cấp **phiên bản mặc định**. |
| **Nhà phát triển toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Kiểm tra một phiên bản cụ thể trước khi nâng cấp. |

> **Kết nối các tác tử với điểm cuối *dành cho bên sử dụng* điểm cuối.** Vì điểm cuối này luôn cung cấp phiên bản mặc định, bạn
> có thể nâng cấp phiên bản mới **mà không cần thay đổi mã tác tử hoặc triển khai lại**.

### Kết nối tác tử cục bộ

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) sử dụng `FoundryToolbox`, được cung cấp bởi gói
tiền phát hành `agent-framework-foundry-hosting` . Khác với công cụ MCP được mô hình gọi thông qua dịch vụ,
bộ điều hợp này chạy trong tiến trình tác tử của bạn. Nó xác thực **cả** việc khám phá công cụ lẫn các lệnh gọi công cụ
và ánh xạ cài đặt phê duyệt theo từng công cụ của toolbox sang các yêu cầu phê duyệt của Agent Framework.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Đặt các biến này trong thư mục gốc `.env`. Dùng điểm cuối HTTPS đáng tin cậy của toolbox của riêng bạn:
bộ điều hợp gửi token bearer Foundry đến URL đó.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Trước tiên hãy xác minh.** Dùng một máy khách MCP đã xác thực với **điểm cuối dành riêng cho phiên bản** để
> `tools/list` kiểm tra tên công cụ. Việc liệt kê chứng minh khả năng khám phá, chứ không chứng minh quyền truy cập dịch vụ hạ nguồn: hãy thử gọi một công cụ
> chỉ đọc trước khi nâng cấp phiên bản.

### Chạy mẫu sử dụng

Từ thư mục gốc của kho lưu trữ:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Mở URL DevUI cục bộ được in ra cho cổng **8096**. Nếu được nhắc, hãy dùng token DevUI được in trong
thiết bị đầu cuối của bạn; token này chỉ dùng cho phiên cục bộ hiện tại. Với ví dụ trên, hãy yêu cầu “Tìm kiếm trên Microsoft
Learn để biết các điều kiện tiên quyết cho toolbox Foundry.” Xem lại tên và đối số của công cụ trước khi
phê duyệt tìm kiếm. Nếu việc khám phá hoặc lệnh gọi trả về `401` hoặc `403`, hãy kiểm tra danh tính nào
truy cập toolbox và, riêng biệt, kết nối nào truy cập dịch vụ hạ nguồn của nó.

Để kiểm tra cách mẫu được kết nối **mà không cần Azure**, hãy chạy `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
Lệnh này dùng một máy chủ MCP loopback và token giả lập, không dùng dự án Foundry.

---

## 5. Quản lý phiên bản: triển khai thay đổi công cụ an toàn

Quản lý phiên bản toolbox giúp bạn kiểm soát rõ thời điểm thay đổi có hiệu lực:

1. **Tạo** một phiên bản toolbox mới với bộ công cụ đã cập nhật.
2. **Kiểm tra** phiên bản đó thông qua điểm cuối (nhà phát triển) riêng cho phiên bản.
3. **Nâng cấp** phiên bản đó lên `default_version` khi bạn đã sẵn sàng.

Mọi tác tử trỏ đến điểm cuối **dành cho bên sử dụng** đều tự động nhận phiên bản đã nâng cấp — **không
cần thay đổi mã, không cần triển khai lại**. (Phiên bản đầu tiên bạn tạo sẽ tự động được nâng cấp thành phiên bản mặc định.)

Đây là cách triển khai xanh lam/xanh lục tương đương trong quản trị công cụ: bạn xác thực thay đổi trong môi trường biệt lập,
sau đó chuyển phiên bản mặc định cho tất cả bên sử dụng cùng lúc.

---

## 6. Quản trị: cách Toolbox cải thiện khả năng kiểm soát

Toolbox được **quản trị theo mặc định**. Các biện pháp quản trị bạn cần biết:

- **RBAC.** Cấp vai trò **Foundry User** trên dự án của toolbox cho **nhà phát triển** là người
  quản lý phiên bản và, với luồng OAuth, cho mỗi **người dùng cuối** có danh tính được ủy quyền.
  Tác tử prompt cũng cần được gán vai trò trên danh tính phiên bản của chính chúng. Với tác tử được lưu trữ,
  hãy xác minh danh tính gọi và các yêu cầu xác thực của kết nối, thay vì cho rằng
  quyền của nhà phát triển sẽ được kế thừa trong thời gian chạy.
- **Thông tin xác thực tập trung.** Thông tin xác thực của công cụ được lưu trong các **kết nối**, Foundry, không nằm trong mã tác tử
  hoặc `.env` tệp. Nền tảng chèn thông tin xác thực và làm mới token trong thời gian chạy.
- **Hàng rào bảo vệ (chính sách RAI).** Đính kèm chính sách AI có trách nhiệm được đặt tên vào một phiên bản toolbox thông qua
  `policies.rai_config.rai_policy_name`. Chính sách này chạy ở **lớp toolbox**, độc lập với mọi
  bộ lọc nội dung cấp mô hình, sàng lọc đầu vào và đầu ra của công cụ.
- **Phê duyệt MCP.** `tools/list` báo cáo chính sách theo từng công cụ. Điểm cuối toolbox **không**
  chặn `tools/call` các lệnh gọi `require_approval="always"`; **môi trường chạy tác tử** phải tạm dừng và chờ
  quyết định của người dùng trước mỗi lệnh gọi. Đừng ghi đè chính sách siêu dữ liệu của bộ điều hợp bằng tùy chọn chung “không bao giờ yêu cầu”. Xem
  hướng dẫn [Thực thi phê duyệt công cụ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Mạng riêng.** Toolbox hỗ trợ cấu hình mạng ảo cho các doanh nghiệp
  muốn giữ lưu lượng truy cập trong mạng của mình.
- **Khả năng quan sát.** Vì các công cụ được lập danh mục tập trung, cuối cùng bạn có được danh mục những gì
  đang tồn tại và ai đang sử dụng chúng.

---

## Bài tập thực hành

1. **Tái cấu trúc Bài học 4.** Tác tử trong Bài học 4 mã hóa cứng công cụ MCP Microsoft Learn. Phác thảo cách bạn
   sẽ chuyển công cụ đó vào một `agent-tools` toolbox và chuyển hướng `main.py` đến điểm cuối dành cho bên sử dụng toolbox. Điều gì thay đổi trong
   ? Điều gì không còn nằm ở đó? `main.py`? Điều gì không còn nằm ở đó?
2. **Thiết kế lần tăng phiên bản.** Bạn cần thêm công cụ Tìm kiếm trên web vào một toolbox đang hoạt động được năm
   tác tử sử dụng. Mô tả trình tự tạo → kiểm tra → nâng cấp và giải thích vì sao không tác tử nào trong số năm tác tử
   cần triển khai lại.
3. **Chọn danh tính xác thực.** Với một tác tử được lưu trữ gọi công cụ MCP dựa trên OAuth thông qua một
   toolbox, hãy liệt kê những danh tính nào cần có vai trò **Foundry User** và lý do.
4. **Vị trí áp dụng hàng rào bảo vệ.** Giải thích sự khác biệt giữa bộ lọc nội dung cấp mô hình và
   hàng rào bảo vệ của toolbox, đồng thời đưa ra một tình huống cụ thể cần có hàng rào bảo vệ của toolbox.

---

## Liên quan: kỹ năng

Toolbox chia sẻ **công cụ** (những thứ mà tác tử có thể gọi). Một **kỹ năng** chia sẻ **hướng dẫn** (một gói kiến thức có phiên bản mà tác tử làm theo). [Bài học 14](../lesson-14-memory-and-skills/README.md) (bản xem trước) so sánh hai khái niệm và hướng dẫn cách tạo cũng như quản lý phiên bản kỹ năng.

---

## Tài nguyên

- [Tạo, kiểm tra và triển khai toolbox trong Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Danh mục công cụ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — nhà cung cấp Microsoft Foundry (công cụ)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Tổng quan về hàng rào bảo vệ](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Bắt đầu với Foundry trong VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Tổng quan về Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Tác tử prompt trong Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Sử dụng bộ điều phối Microsoft Copilot với tác tử prompt (bản xem trước)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Thông báo về bộ điều phối Microsoft Copilot và khả năng phục hồi của tác tử được lưu trữ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Tác tử được hỗ trợ bởi bộ điều phối Microsoft Copilot trong Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [So sánh tác tử khai báo và tác tử công cụ tùy chỉnh cho Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Tích hợp Microsoft Agent Framework với Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Trước:** [Bài học 5 — Tác tử được lưu trữ cho môi trường sản xuất](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Tiếp:** [Bài học 7 — Đa tác tử & A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->