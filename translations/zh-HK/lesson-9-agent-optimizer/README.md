# 課堂 9：使用 Agent Optimizer 最佳化你的代理程式 (預覽版)

在 [課堂 3](../lesson-3-agent-evals/README.md) 中，你評估了代理程式。現在讓 Microsoft
Foundry <strong>替你改善它</strong>. 此 <strong>代理程式最佳化工具</strong> 會使用一組小型測試集執行你的代理程式，
為答案評分、提出更佳設定、為新設定評分，並告訴你哪個設定勝出。
你檢視勝出的設定、套用，然後重新部署。

> **預覽版.** 代理程式最佳化工具和 `azd ai agent optimize` 命令目前處於 <strong>預覽版</strong>
> (Microsoft Learn 的資料查核日期為 2026 年 12 月 10 日)。這代表命令、旗標和輸出可能會
> 隨版本更新而改變，並適用
> [Microsoft Azure 預覽版補充使用條款](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ，而且你的訂用帳戶可能需要獲准使用此功能 (Learn 列出 HTTP 400 錯誤，指出
> `optimize` 「訂用帳戶不在允許清單上」)。固定工具版本，並在依賴某個旗標之前重新查看
> `azd ai agent optimize --help` 。每次執行 **都會呼叫你的模型和
> 代理程式**, ，因此會產生費用。

> **此存放庫已驗證的內容.** 於 2026 年 12 月 10 日使用 `azd` 1.40.2 和
> `azure.ai.agents` 1.3.1 實際執行驗證：init、deploy、invoke、 `optimize` (直接旗標、 `gpt-5.1` 適用於兩個
> 模型、2 個候選設定), `status`, `status --candidate`, `list`, `download`, `apply`，以及
> 重新部署勝出設定並呼叫它，還有清理命令 (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **未經實際執行驗證:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`，以及 `cancel` 在執行中的作業上
> (對已完成的作業執行 cancel 會傳回錯誤)。離線測試會檢查命令、旗標和範例檔案。

## 學習目標

完成本課後，你將能夠：

- 解釋代理程式最佳化工具會更改甚麼 (指示、工具描述、模型) 以及它
  絕不會更改甚麼 (你的程式碼、工具邏輯、參數類型).
- 讓託管代理程式 <strong>符合最佳化條件</strong> 使用 `load_config()` 和一個 `.agent_configs/baseline/` 資料夾。
- 撰寫含有任務層級準則的小型評估資料集，並執行整個流程：基準、資料集、
  評估器、目標、候選設定、狀態、套用或部署、下載、取消和列出。
- 閱讀結果表格，並判斷分數提升是否真實。
- 在以下兩者之間作出選擇： <strong>最佳化</strong>, <strong>自行編輯指示</strong> 和 **執行課堂 3 的評估**.

---

## 先決條件

1. [課堂 3](../lesson-3-agent-evals/README.md) (中的評估) 以及
   [課堂 4](../lesson-4-agentdeployment/README.md) (中，你已從原始碼部署託管代理程式).
2. 位於支援
   [託管代理程式的區域中的 Microsoft Foundry 專案](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   除了挪威東部以外，所有支援託管代理程式的區域都提供託管代理程式最佳化功能。
3. 角色： **Foundry User** 專案上的 (角色，用於部署、呼叫和執行最佳化)。建立
   專案或模型部署需要更高權限： (Owner，或 Contributor 加上角色指派角色).
4. 一個 **`gpt-5.1` 部署** 位於專案中。本課使用它來提供代理程式、 <em>評估模型</em>
   (為答案評分) 和 <em>最佳化模型</em> (撰寫候選設定)。三者都使用 `gpt-5.1` 。
   請先查看 [模型淘汰時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   ，再決定是否以某個模型為基礎進行規劃。
5. 工具：Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** 以及
   **`azure.ai.agents` 1.3.1** 擴充功能 (`azd extension install azure.ai.agents`)、Python 3.12 或更新版本。
6. **費用.** 一次執行包含 8 個任務、1 個評估器和 2 個候選設定，會對代理程式進行以下評估：
   (1 個基準設定 + 2 個候選設定) x 8 個資料列，而且評審會為每個答案評分。Learn 的估算公式
   載於 [代理程式最佳化工具費用和權杖使用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   估算值和入口網站顯示的數字都不是支出上限。請刪除你建立的資源 (請參閱
   [清理](#clean-up)).

> **安全第一.** 執行期間，最佳化工具會 <strong>實際呼叫代理程式的工具</strong>, 並使用
> 代理程式的權限。絕不可最佳化其工具會在
> 真實系統中寫入、傳送或刪除資料的代理程式。本課的工具只會讀取虛構的記憶體內資料。

---

## 1. 最佳化工具會做甚麼 (以及不會做甚麼)

你要提供最佳化工具 <strong>基準設定</strong> (即代理程式目前載入的設定)、一個 <strong>資料集</strong>
(內含附有檢查項目的任務), <strong>評估器</strong> (用來評分的方式) 以及一個 <strong>目標</strong>. 然後它會反覆執行以下流程：

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| 它會更改 | 它不會更改 |
| --- | --- |
| <strong>指示</strong> (`instructions.md`) | 你的 Python 程式碼、架構或代管介面 |
| <strong>工具描述</strong> 和參數描述 (`tools.json`) | 工具邏輯、參數類型、預設值和必要欄位 |
| <strong>技能</strong> (一個 `skills/` 資料夾；只適用於託管代理程式，本課不會用到) | 你的資料、知識來源或基礎結構 |
| <strong>模型</strong> (只會在你提供其他部署供它搜尋時才會更改 `--target-model`) | 資料集和評估器 |

你的代理程式會在啟動時 `load_config()` 呼叫。沒有執行作業時，會傳回基準設定；在
執行期間，服務會將 <em>相同程式碼</em> 套用至候選設定，因此你無須編輯程式碼來試用候選設定。

### 該使用哪種代理程式類型？

Learn 概覽指出， <strong>提示代理程式</strong> 會在 Foundry 入口網站中進行最佳化 (即 **Optimize**
索引標籤) ，而 <strong>託管代理程式</strong> 則透過 Azure Developer CLI 進行。本課使用 CLI，因此目標是
一個小型 <strong>託管代理程式</strong>. 提示代理程式無須更改程式碼，而且入口網站會在你提交前顯示費用估算
，因此日後嘗試透過入口網站最佳化提示代理程式是個不錯的做法
([快速入門：最佳化提示代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### 要最佳化、手動編輯，還是進行評估？

| 情況 | 採用 |
| --- | --- |
| 你尚未確定代理程式的表現是否良好 | 先進行 [課堂 3](../lesson-3-agent-evals/README.md) 的評估。若沒有可信的基準設定就進行最佳化，只會浪費金錢。 |
| 只有一個明確的錯誤 (語氣不對、缺少規則) | 自行編輯指示。這樣更快，而且免費。 |
| 多個任務都存在許多小問題，或者你想公平地測試多種改寫和模型 | 使用最佳化工具：它會在相同資料集上測試每個候選設定。 |
| 問題出在工具程式碼、資料或擷取功能 | 修正程式碼或資料。最佳化工具只會更改模型讀取的內容。 |
| 代理程式的分數已接近最高 | 沒有可改善的空間：Learn 將低於 0.03 的提升視為「雜訊」。 |

---

## 2. 範例：刻意設計得較弱的入職引導代理程式

`onboarding-agent/` 是一個為虛構公司設計的小型託管代理程式 (Contoso)。它有三個
唯讀工具 (，可尋找同事、尋找學習路徑和取得檢查清單)。它的基準設定在以下方面表現較弱
，目的是讓最佳化工具有改善空間：

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` 是整個整合所需的全部內容：

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

由於基準設定的指示寫着「十個字或以下」，代理程式無法列出檢查清單或
傳回可運作的程式碼，因此它在各項任務準則上的完整度 `ground_truth` 偏低。最佳化工具會彌補這個差距。

### 資料集

資料集是 **JSONL**: 檔案，每行一個任務，並附有唯一的 `name`、一個 `query`以及可選的任務層級
`criteria` (，每個都是一個 `name` ，並附有具體且可測試的 `instruction`)。你選擇的評估器會用於每個
任務；準則則會加入每項任務的檢查。

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

學習期間，將資料集控制在 3 至 10 個任務。加入邊界案例 (，例如未知主題或超出範圍的
要求)，因為指示較弱的問題往往會在這些情況下浮現。

---

## 3. 動手操作

從 `lesson-9-agent-optimizer`執行所有操作。請使用 <strong>全新且唯一的代理程式名稱</strong>. Foundry 代理程式
在專案內以名稱識別，因此重用名稱會建立該代理程式的新版本。

### 步驟 1. 建立 azd 專案並部署基準設定

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*觀察結果：基準設定的回答簡短，不超過十個字.*

> 如果 `init` 顯示你尚未登入，或嘗試從 GitHub 複製範本，請在以下環境中執行
> git 存放庫 (即你複製的本課程存放庫) ，然後重試；使用 `--debug` 時，我們成功執行了命令
> ，但直接執行則不成功。這是我們環境中不穩定的登入問題，並非已記錄的行為。

### 步驟 2. 執行最佳化工具

最簡單的方式是直接傳入資料集和評估器。 `builtin.task_adherence` 會評估
代理程式是否完成要求； `builtin.response_completeness` 則會將每個答案與
資料列的 `ground_truth`進行比較，藉此揭示基準設定過於簡短的問題。

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| 旗標 | 含義 |
| --- | --- |
| `--dataset` | 本機 JSONL 檔案，或已註冊的資料集，例如 `name:version`. |
| `--evaluator` | 內建或自訂評估器。重複使用此旗標可加入更多評估器。 |
| `--eval-model` | 用來為答案 <strong>評分</strong> 的模型。 |
| `--optimize-model` | 用來 <strong>撰寫</strong> 候選設定 (`gpt-5.1` 的模型)。必要。 |
| `--goal` | `improve_quality` (預設值) 或 `reduce_cost`. |
| `--max-candidates` | 要產生的候選設定數量。Learn：2 個候選設定約需 5 至 10 分鐘；預設值為 5。 |
| `--target-model` | 可供搜尋並作為服務模型的其他部署。與 `--goal reduce_cost`搭配使用。若模型與代理程式目前使用的模型相同，便會予以排除。 |
| `--no-wait` | 提交作業並傳回作業 ID，而不等待作業完成。 |

> `azd` 在 1.40.2 中， `azure.ai.agents` 1.3.1 **會拒絕舊版代理程式 `eval.yaml`**. 如果你的
> 舊筆記提到此功能，請使用以下方法建立評估： `azd ai eval init` (請參閱
> [建立評估資料集和評估器](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ，並傳入 `--eval <name>`；或者使用 `--config` 搭配最佳化要求檔案。

### 步驟 3. 監看執行狀態

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

使用 8 個任務和 2 個候選設定執行一次約需 8 至 16 分鐘。如果搜尋在完成驗證前停滯，候選設定可能會顯示 `-`
；但執行作業仍會成功。

### 步驟 4. 檢視候選設定

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 步驟 5. 套用勝出設定、檢視差異，然後重新部署

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` 會將候選設定寫入 `.agent_configs/<candidate-id>/` 並 `azd deploy` 部署。
`azd ai agent optimize deploy --candidate <candidate-id>` 會直接透過
API 建立版本，而不會修改你的檔案。Learn 建議使用 `apply` 然後再 `deploy` 進行任何並非快速
測試的操作，因為這樣便能檢視變更，並將其納入原始碼控制。

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 步驟 6. 比較基準設定和最佳化設定

再次呼叫同一個問題，並與步驟 1 的結果比較。

### 步驟 7. 管理執行作業

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` 只適用於佇列中或進行中的作業。 `download` 會擷取候選設定宣告
的檔案 (，例如追蹤分析報告)；請從
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. 閱讀結果

驗證期間的實際執行結果 (8 個任務、2 個評估器、 `--max-candidates 2`，約 16 分鐘):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

如何解讀：

- 分數是 0.0 至 1.0 的綜合分數。Learn 將低於 0.03 的增幅視為雜訊。這次增幅
  (+0.28) 很大，但只基於 **8 項工作**, 因此應視為訊號，而非證明。
- <strong>每項工作的成本</strong> 也很重要。勝出方案每項工作的成本約為基準方案的 2.7 倍。
- **部署前請先檢閱差異.** 勝出指示由一行增至約 66 行
  並引用從資料集取得的名稱和答案。這就是 <strong>對測試集過度擬合</strong>.
  將套用後的代理程式在優化器從未看過的工作上重新測試 (一個保留檔案，或第 3 課的
  評估) 然後才推出。
- 如果所有候選方案的分數都低於基準方案，請勿部署。這是有效的結果。
- 當基準方案的分數已是 1.0 時，工作會提早停止 (「所有候選方案都已取得
  完美分數」)。兩次驗證執行都顯示這一點：基準方案已符合評審器的要求
  優化器便無從改進，因此請提高資料集的難度，或略過優化。

驗證所得的實用結果：

- `builtin.task_adherence` 單獨使用時，便為簡潔的基準方案評得 1.0，因為代理程式確實遵循了自己的
  指示。加入 `builtin.response_completeness` 加上 `ground_truth` 每列的話，才
  揭示了弱點。請選用能衡量你想改進事項的評估器。
- 在下載的逐項工作結果中，評審器的評語沒有引用工作層級的
  `criteria`，因此不要只依賴它們；請使用 `ground_truth` 和評估器。
- 一次執行中的僅工具候選方案，得分低於基準方案。候選方案可能更差。
- `apply` 會寫入 `.agent_configs/<candidate>/`、一個 `baseline_opt_<job>` 備份資料夾，並在
  `OPTIMIZATION_CANDIDATE_ID` 服務下設定 `env` 中的 `azure.yaml`，而這正是
  `load_config()` 在 `azd deploy <service-name>`.
- CLI 會重寫 `metadata.yaml` ，使用金鑰 `tool_file` (「singular」).
- `azd ai agent init` 將你的專案端點寫入了 `azure.yaml`；請勿將該檔案納入版本控制。

---

## 清理

優化器執行會在你的專案中留下資源。完成後請將它們刪除：

```bash
azd ai agent delete <service-name> --force --no-prompt
```

請在 azd 專案資料夾中執行。 `<service-name>` 是 `services:` 中的金鑰 `azure.yaml`,
，而且可能與已部署代理程式的 `name:`。azd 不接受不是同時也是一個
服務名稱。請保留 `--force` 在代理程式呼叫後：若沒有它，服務可能會因工作階段阻止刪除而傳回
HTTP 409，因為工作階段會阻止刪除。

建立的項目不只有代理程式。每項工作亦會註冊一個 <strong>評估</strong>
(`agent_optimization_eval_...`)、一個 `opt-inline-...` <strong>資料集</strong>, 及一個 `eval-data-<timestamp>`
每次評估執行各自的資料集。在本課程的驗證中，三項工作留下了 3 個評估及
43 個資料集 (40 次評估執行)。評估命令來自 `azure.ai.evaluations`
擴充功能，而資料集命令則來自另一個 `azure.ai.dataset` 擴充功能。兩者均為
**Beta 版**, ，而 `microsoft.foundry` 套件並未包含它們。請先安裝，然後從 azd 專案資料夾刪除
遺留項目：

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

刪除評估會移除其執行項目，但不會移除資料集，因此兩者都要刪除。 `eval-data-`
前綴亦會用於其他 `azd ai eval` 工作流程留下的資料集，例如
[第 13 課](../lesson-13-agent-cicd/README.md)，因此請開啟資料集，檢查其資料列及建立
時間，然後才按前綴刪除。1.3.1 中沒有 `optimize delete` 命令，因此工作會保留在
`optimize list` 記錄中。

---

## 疑難排解

| 徵狀 | 可能原因 | 修正方法 |
| --- | --- | --- |
| `optimize` 傳回 HTTP 400 | 訂閱未獲准使用預覽版 | 請向你的 Microsoft 聯絡人索取存取權限 (Learn). |
| `legacy optimization/eval configuration is not supported` | 舊版代理程式 `eval.yaml` 或一個 `--config` 檔案，內含頂層 `agent` 金鑰 | 使用旗標、 `--eval`，或使用目前版本的優化請求檔案。 |
| `a dataset is required` / `at least one evaluator is required` | 缺少 `--dataset` 或 `--evaluator` | 請同時傳入兩者。 |
| `optimization_model ... required` | 沒有 `--optimize-model` | 請傳入已部署的 `gpt-5.1` 模型。 |
| 啟動時找不到設定 | `.agent_configs/baseline` 尚未部署 | 請將資料夾放在 `main.py` 旁邊，並且不要放入 `.agentignore`. |
| 工作卡住 | 服務問題 | `azd ai agent optimize cancel <operation-id>` 然後重試。 |
| HTTP 429 | 共用模型配額 | 等候後重試；減少資料列和候選方案數量。 |

---

## 資料來源

- [甚麼是代理程式優化器？](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [令你的代理程式做好使用優化器的準備](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [優化代理程式指示、技能、工具和模型](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [建立評估資料集和評估器](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [代理程式優化器成本及 Token 用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [快速入門：優化託管代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## 下一步

- 返回 [第 3 課：代理程式評估](../lesson-3-agent-evals/README.md) 以建立更強大的評估器。
- 前往 [第 12 課：正式環境監控](../lesson-12-production-monitoring/README.md) 以監察正式環境中的優化代理程式。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->