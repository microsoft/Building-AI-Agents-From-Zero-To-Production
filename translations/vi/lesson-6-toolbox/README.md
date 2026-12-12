# Bài học 6: Bộ công cụ Microsoft — Công cụ được quản trị dành cho tác tử

Từ [Bài học 5](../lesson-5-hosted-agents-production/README.md) tác tử được lưu trữ của bạn chạy trong
môi trường sản xuất với phương thức lưu trữ và quản trị mà tổ chức của bạn cần. Nhưng hãy nhìn lại tác tử trong
Bài học 4: mọi công cụ đều được **mã hóa cứng** vào `main.py` — URL MCP của Microsoft Learn, kho vector tìm kiếm tệp, v.v. Cách này hiệu quả với một tác tử. Nhưng
không **thể** mở rộng quy mô cho một
tổ chức có hàng chục tác tử và nhóm.

Bài học này giới thiệu **Microsoft Toolbox**: cách Foundry cho phép bạn xác định một tập hợp tuyển chọn gồm các
công cụ **một lần,**, quản lý chúng **tập trung**, và cung cấp chúng cho mọi tác tử thông qua một điểm cuối **duy nhất,
được quản trị**. Dịch vụ [Toolbox hiện đã được cung cấp rộng rãi](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
từng công cụ và tích hợp ứng dụng có thể có trạng thái phát hành khác nhau.

## Mục tiêu học tập

Sau khi hoàn thành bài học này, bạn sẽ có thể:

- Giải thích vấn đề bùng phát số lượng công cụ mà Toolbox giải quyết.
- Mô tả cách tạo, khám phá, sử dụng và quản trị các công cụ trong toolbox.
- **Tạo** phiên bản toolbox bằng Foundry SDK.
- **Sử dụng** toolbox từ một tác tử Microsoft Agent Framework chạy cục bộ thông qua một điểm cuối MCP.
- Dùng **quản lý phiên bản** để triển khai các thay đổi công cụ mà không cần thay đổi mã tác tử hay triển khai lại.
- Áp dụng **quản trị**: RBAC, chèn thông tin xác thực và chính sách rào chắn (RAI) .

---

## Điều kiện tiên quyết

1. Đã hoàn thành [Bài học 4](../lesson-4-agentdeployment/README.md) và tốt nhất là cả
   [Bài học 5](../lesson-5-hosted-agents-production/README.md).
2. Một **dự án Microsoft Foundry** có quyền tạo và quản lý tài nguyên toolbox.
3. **Azure CLI** đã xác thực: `az login`. Mẫu này yêu cầu mã thông báo bằng
   `https://ai.azure.com/.default` danh tính nhà phát triển của bạn.
4. **Python 3.12+** đã cài đặt các phần phụ thuộc của khóa học (`python -m pip install -r requirements.txt`
   từ thư mục gốc của kho lưu trữ).
5. Một bản triển khai mô hình (ví dụ: `gpt-5.1`). Trong thư mục gốc `.env`, đặt `FOUNDRY_PROJECT_ENDPOINT`
   thành điểm cuối dự án của bạn và `FOUNDRY_MODEL` thành **tên bản triển khai**.

---

## 1. Vấn đề: bùng phát số lượng công cụ

Một tác tử có thể phụ thuộc vào nhiều công cụ — API REST, máy chủ MCP, trình kết nối và luồng — mỗi công cụ
có mô hình xác thực và nhóm phụ trách riêng. Khi mở rộng trên toàn tổ chức:

- Các nhóm **triển khai lại cùng một công cụ** một cách độc lập.
- **Thông tin xác thực bị sao chép** giữa các tác tử và kho mã.
- **Việc quản trị trở nên thiếu nhất quán** — mỗi tác tử tự thực thi (hoặc bỏ quên) chính sách.
- Các nhà phát triển **ít có khả năng quan sát** những công cụ nào tồn tại hoặc ai đang sử dụng chúng.

Quá trình phát triển bị đình trệ — không phải vì mô hình không đủ năng lực, mà vì **việc tích hợp công cụ trở thành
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

Doanh nghiệp vốn đã có cơ sở hạ tầng — cổng kết nối, kho thông tin xác thực, chính sách, khả năng quan sát.
Điều còn thiếu là trải nghiệm dành cho nhà phát triển, đóng gói cơ sở hạ tầng đó thành thứ có thể **tái sử dụng,
khám phá và được quản trị theo mặc định**. Đó chính là Toolbox.

---

## 2. Toolbox là gì

Một **Toolbox** là một **tài nguyên Foundry được quản lý**. Bạn xác định một tập hợp công cụ được tuyển chọn một lần, quản lý
tập trung trong Foundry và cung cấp chúng thông qua **một điểm cuối tương thích MCP** mà mọi
tác tử đều có thể sử dụng. Khi chạy, nền tảng xử lý **việc chèn thông tin xác thực, làm mới mã thông báo và
thực thi chính sách doanh nghiệp**.

Vì toolbox là một tài nguyên được quản lý, bạn có thể thêm, xóa hoặc cấu hình lại công cụ **mà không cần
thay đổi mã trong tác tử** — tác tử luôn kết nối đến cùng một điểm cuối.

Tài liệu [Tổng quan về Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
mô tả bốn cách làm việc với công cụ:

| Trụ cột | Tính năng |
|--------|-----------------|
| **Tạo** | Chọn công cụ, cấu hình kết nối và phát hành phiên bản. |
| **Khám phá** | Dùng tính năng tìm kiếm công cụ để tìm công cụ phù hợp mà không cần liệt kê mọi định nghĩa trong từng yêu cầu gửi đến mô hình. |
| **Sử dụng** | Kết nối tác tử với một điểm cuối tương thích MCP duy nhất để khám phá và gọi công cụ. |
| **Quản trị** | Quản lý quyền truy cập, chính sách và việc nâng cấp phiên bản tập trung. |

Giao diện sử dụng **mở**: mọi môi trường chạy hoặc ứng dụng khách tương thích MCP đều có thể dùng toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio hoặc
mã tùy chỉnh.

Toolbox có thể được dùng chung giữa các loại tác tử, không dành riêng cho tác tử được lưu trữ.
Một tác tử prompt sử dụng bộ điều phối Microsoft Copilot **(bản xem trước)** có thể gọi toolbox, nhưng
danh tính phiên bản của chính nó cần có vai trò **Foundry User** trên dự án, độc lập với vai trò người dùng của bạn.
Chỉ gán vai trò đó sau khi tác tử tồn tại; xem
[các điều kiện tiên quyết về danh tính của bộ điều phối](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Các loại công cụ có thể chứa trong toolbox

Tìm kiếm trên web · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Tác tử với tác tử
(A2A)** · Fabric IQ · Tool Search · Work IQ · Tự động hóa trình duyệt · Tham chiếu kỹ năng (bản xem trước), cùng với chính sách
**rào chắn (RAI) được** áp dụng ở lớp toolbox.

> **Mẹo:** Dùng tên riêng biệt và mô tả rõ ràng để mô hình có thể phân biệt các công cụ tương tự nhau.
> Xem [hướng dẫn về toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> để biết khả năng hỗ trợ theo công cụ, khu vực, mô hình và ứng dụng khách.

---

## 3. Tạo toolbox

Với `azure-ai-projects` gói `project.toolboxes.create_version` của khóa học, hãy dùng
lớp công cụ dành riêng cho toolbox. Ví dụ sau phát hành một phiên bản chứa tính năng tìm kiếm tài liệu
Microsoft Learn chỉ đọc. **Khi chạy, thao tác này sẽ ghi vào dự án Foundry của bạn**. Nếu bạn đã
có toolbox, hãy bỏ qua bước này và dùng điểm cuối dành cho ứng dụng khách của toolbox.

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

Máy chủ MCP công khai của Learn không cần thông tin xác thực cho dịch vụ phía sau. Với máy chủ được bảo vệ,
hãy cấu hình một kết nối Foundry **kết nối** và tham chiếu đến nó bằng `project_connection_id`; đừng đưa API
key vào tác tử. Bạn cũng có thể quản lý toolbox bằng REST API, `azd`hoặc Foundry Toolkit.

---

## 4. Sử dụng toolbox từ tác tử của bạn

Toolbox cung cấp một **điểm cuối MCP**. Có hai kiểu sử dụng:

| Vai trò | Điểm cuối | Khi nào nên dùng |
|------|----------|-------------|
| **Ứng dụng khách toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Kết nối tác tử. Luôn cung cấp **phiên bản mặc định**. |
| **Nhà phát triển toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Kiểm thử một phiên bản cụ thể trước khi nâng cấp. |

> **Kết nối tác tử với điểm cuối *dành cho ứng dụng khách* Vì điểm cuối này luôn cung cấp phiên bản mặc định, bạn.** có thể nâng cấp phiên bản mới
> mà không cần thay đổi mã tác tử hay triển khai lại **Kết nối tác tử cục bộ**.

### sử dụng

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) , được cung cấp trong gói `FoundryToolbox`tiền phát hành
. Không giống công cụ MCP được lưu trữ và do dịch vụ mô hình gọi, `agent-framework-foundry-hosting` bộ điều hợp này chạy trong tiến trình tác tử của bạn. Nó xác thực
cả **việc khám phá công cụ lẫn các lệnh gọi công cụ** và ánh xạ cài đặt phê duyệt theo từng công cụ của toolbox thành các yêu cầu phê duyệt của Agent Framework.
Đặt các biến này trong thư mục gốc

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

. Dùng điểm cuối HTTPS đáng tin cậy của toolbox của chính bạn: `.env`bộ điều hợp gửi mã thông báo bearer Foundry đến URL đó.
Trước tiên, hãy xác minh

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Dùng ứng dụng khách MCP đã xác thực với điểm cuối.** theo từng phiên bản **và** để kiểm tra tên công cụ. Việc liệt kê chứng minh khả năng khám phá, chứ không chứng minh quyền truy cập dịch vụ phía sau: hãy kiểm thử một
> `tools/list` lệnh gọi công cụ chỉ đọc trước khi nâng cấp phiên bản.
> Chạy mẫu sử dụng

### Từ thư mục gốc của kho lưu trữ:

Mở URL DevUI cục bộ được in ra cho cổng

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Nếu được nhắc, hãy dùng mã thông báo DevUI được in trong **8096**. terminal của bạn; mã này chỉ dành cho phiên cục bộ hiện tại. Với ví dụ trên, hãy yêu cầu “Tìm kiếm trong Microsoft
Learn các điều kiện tiên quyết cho toolbox Foundry.” Xem lại tên và đối số của công cụ trước khi
phê duyệt tìm kiếm. Nếu việc khám phá hoặc lệnh gọi trả về
hoặc `401` , hãy kiểm tra danh tính nào `403`truy cập toolbox và, riêng biệt, kết nối nào truy cập dịch vụ phía sau của toolbox.
Để kiểm tra cấu hình kết nối của mẫu

mà không cần Azure **hãy chạy**, Mẫu này dùng máy chủ MCP loopback và mã thông báo giả lập, không dùng dự án Foundry. `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
5. Quản lý phiên bản: triển khai thay đổi công cụ an toàn

---

## Tính năng quản lý phiên bản của Toolbox cho phép bạn chủ động kiểm soát thời điểm các thay đổi có hiệu lực:

Tạo

1. **phiên bản toolbox mới với bộ công cụ đã cập nhật.** Kiểm thử
2. **phiên bản đó qua điểm cuối dành riêng cho phiên bản** nhà phát triển (.) Nâng cấp
3. **phiên bản đó lên** khi bạn đã sẵn sàng. `default_version` Mọi tác tử trỏ đến điểm cuối

dành cho ứng dụng khách **đều tự động nhận phiên bản đã nâng cấp —** không cần **thay đổi mã, không cần triển khai lại
Phiên bản đầu tiên bạn tạo sẽ tự động được nâng cấp thành mặc định.**. (Đây là cách triển khai blue)

green tương đương trong quản trị công cụ: bạn xác thực thay đổi riêng biệt,/sau đó chuyển phiên bản mặc định cho mọi ứng dụng khách cùng lúc.
6. Quản trị: Toolbox cải thiện khả năng kiểm soát như thế nào

---

## Toolbox được

quản trị theo mặc định **Các biện pháp quản trị bạn cần biết:**. RBAC

- **Cấp vai trò.** Foundry User **trên dự án chứa toolbox cho** nhà phát triển **quản lý phiên bản và, với quy trình OAuth, từng** người dùng cuối
  có danh tính được ủy quyền. **Tác tử prompt cũng cần được gán vai trò này cho danh tính phiên bản của chính chúng. Với tác tử được lưu trữ,** hãy xác minh danh tính gọi và các yêu cầu xác thực của kết nối, thay vì mặc định rằng
  quyền của nhà phát triển sẽ được chuyển sang môi trường chạy.
  Thông tin xác thực tập trung
  Thông tin xác thực của công cụ được lưu trong các
- **kết nối.** Foundry, không nằm trong mã tác tử **hay**, tệp. Nền tảng chèn thông tin xác thực và làm mới mã thông báo khi chạy.
  Rào chắn `.env` Chính sách RAI
- **Đính kèm chính sách AI có trách nhiệm được đặt tên vào phiên bản toolbox thông qua (. Chính sách này chạy ở).** lớp toolbox
  `policies.rai_config.rai_policy_name`độc lập với mọi **bộ lọc nội dung ở cấp mô hình, sàng lọc đầu vào và đầu ra của công cụ.**, Phê duyệt MCP
  báo cáo chính sách theo từng công cụ. Điểm cuối toolbox
- **không.** `tools/list` chặn **các lệnh gọi công cụ**
  : môi trường chạy tác tử `tools/call` phải tạm dừng và chờ `require_approval="always"`quyết định của người dùng trước mỗi lần gọi. Đừng ghi đè chính sách siêu dữ liệu của bộ điều hợp bằng tùy chọn “không bao giờ yêu cầu” áp dụng cho tất cả. Xem **Thực thi yêu cầu phê duyệt công cụ** Kết nối mạng riêng
  Toolbox hỗ trợ cấu hình mạng riêng ảo cho doanh nghiệp muốn
  giữ lưu lượng truy cập bên trong mạng của mình. [Khả năng quan sát](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Vì các công cụ được lập danh mục tập trung, cuối cùng bạn có được danh mục những gì.** đang tồn tại và ai đang sử dụng chúng.
  Bài tập thực hành
- **Tái cấu trúc Bài học 4.** Tác tử trong Bài học 4 mã hóa cứng công cụ MCP của Microsoft Learn. Phác thảo cách bạn
  chuyển công cụ đó vào một

---

## toolbox và trỏ lại

1. **đến điểm cuối dành cho ứng dụng khách của toolbox. Những gì thay đổi trong.** ? Những gì không còn nằm ở đó?
   Lên kế hoạch nâng phiên bản `agent-tools` Bạn cần thêm công cụ Tìm kiếm trên web vào một toolbox đang hoạt động được năm `main.py` tác tử sử dụng. Mô tả quy trình tạo → kiểm thử → nâng cấp và giải thích vì sao không tác tử nào trong số năm tác tử cần
   triển khai lại. `main.py`Chọn danh tính xác thực
2. **Với một tác tử được lưu trữ gọi công cụ MCP dựa trên OAuth thông qua.** toolbox, hãy liệt kê những danh tính nào cần vai trò
   Foundry User
   và lý do.
3. **Vị trí đặt rào chắn.** Giải thích sự khác nhau giữa bộ lọc nội dung ở cấp mô hình và
   rào chắn của toolbox, đồng thời nêu một tình huống cụ thể cần đến rào chắn của toolbox. **Liên quan: kỹ năng** Toolbox chia sẻ
4. **công cụ.** những thứ mà tác tử có thể gọi
   . Một

---

## kỹ năng

chia sẻ **hướng dẫn** (một gói kiến thức có phiên bản mà tác tử làm theo)Bài học 14 **bản xem trước** so sánh hai khái niệm này và hướng dẫn cách tạo cũng như quản lý phiên bản kỹ năng. **Tài nguyên** (Tạo, kiểm thử và triển khai toolbox trong Foundry). [Danh mục công cụ — Foundry Agent Service](../lesson-14-memory-and-skills/README.md) (Microsoft Agent Framework — nhà cung cấp Microsoft Foundry) công cụ

---

## Tổng quan về rào chắn

- [Bắt đầu với Foundry trong VS Code](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Foundry Toolkit](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Model Context Protocol (Tổng quan về Foundry Agent Service)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Tác tử prompt trong Foundry Agent Service](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Dùng bộ điều phối Microsoft Copilot với tác tử prompt (bản xem trước)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Thông báo về bộ điều phối Microsoft Copilot và khả năng phục hồi của tác tử được lưu trữ](https://modelcontextprotocol.io/)
- [Tác tử được cung cấp bởi bộ điều phối Microsoft Copilot trong Copilot Studio](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Tác tử được hỗ trợ bởi Microsoft Copilot harness trong Copilot Studio](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Dùng bộ điều phối Microsoft Copilot với tác tử prompt (bản xem trước)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Thông báo về Microsoft Copilot harness và khả năng phục hồi của tác tử được lưu trữ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Tác tử được hỗ trợ bởi Microsoft Copilot harness trong Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [So sánh các tác nhân khai báo và tác nhân công cụ tùy chỉnh dành cho Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Tích hợp Microsoft Agent Framework với Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Trước:** [Bài học 5 — Tác nhân được lưu trữ trong môi trường sản xuất](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Tiếp:** [Bài học 7 — Đa tác nhân & A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Tuyên bố miễn trừ trách nhiệm**:
Tài liệu này đã được dịch bằng dịch vụ dịch thuật AI [Co-op Translator](https://github.com/Azure/co-op-translator). Mặc dù chúng tôi cố gắng đảm bảo độ chính xác, xin lưu ý rằng bản dịch tự động có thể chứa lỗi hoặc sai sót. Tài liệu gốc bằng ngôn ngữ gốc nên được coi là nguồn tin chính thức. Đối với thông tin quan trọng, nên sử dụng dịch vụ dịch thuật chuyên nghiệp bởi con người. Chúng tôi không chịu trách nhiệm về bất kỳ hiểu lầm hoặc giải thích sai nào phát sinh từ việc sử dụng bản dịch này.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->