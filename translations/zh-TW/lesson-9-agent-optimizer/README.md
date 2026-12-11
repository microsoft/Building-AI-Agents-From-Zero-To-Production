# 課程 9：使用 Agent Optimizer 最佳化代理程式 (預覽版)

在 [第 3 課](../lesson-3-agent-evals/README.md) 中，你已評估代理程式。現在讓 Microsoft
Foundry <strong>為你改進它</strong>. 「 **agent optimizer** 」會使用小型測試集執行代理程式，
為答案評分、提出更佳設定、為這些設定評分，並告訴你哪個勝出。
你檢視勝出者、套用設定，然後重新部署。

> **預覽版.** agent optimizer 和 `azd ai agent optimize` 指令都處於 <strong>預覽版</strong>
> (Microsoft Learn 於 2026 年 12 月 10 日查閱)。對你而言，這代表指令、旗標和輸出可能會
> 隨版本更新而改變；
> [Microsoft Azure 預覽版補充使用條款](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> 適用，而且你的訂用帳戶可能需要獲准使用此功能 (Learn 列出的 HTTP 400 錯誤為
> `optimize` 「訂用帳戶不在允許清單中」)。在依賴某個旗標之前，請固定工具版本並重新閱讀
> `azd ai agent optimize --help` 。每次執行都會 **呼叫你的模型和
> 代理程式**, ，因此會產生費用。

> **本儲存庫驗證的內容.** 於 2026 年 12 月 10 日使用 `azd` 1.40.2 和
> `azure.ai.agents` 1.3.1 實際執行：init、deploy、invoke、 `optimize` (直接旗標、 `gpt-5.1` 兩個
> 模型、2 個候選項目), `status`, `status --candidate`, `list`, `download`, `apply`，以及
> 重新部署並呼叫勝出者，還有清除指令 (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **未經實際執行驗證:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`，以及 `cancel` 在執行中的作業上
> (對已完成的作業執行 cancel 會傳回錯誤)。離線測試會檢查指令、旗標和範例檔案。

## 學習目標

完成本課程後，你將能夠：

- 說明 agent optimizer 會變更哪些內容 (指示、工具描述、模型) 以及哪些內容
  絕不會變更 (你的程式碼、工具邏輯、參數類型).
- 讓託管代理程式 <strong>符合最佳化條件</strong> 使用 `load_config()` 和一個 `.agent_configs/baseline/` 資料夾。
- 撰寫含有工作層級準則的小型評估資料集，並執行整個流程：基準、資料集、
  評估器、目標、候選項目、狀態、套用或部署、下載、取消和列出。
- 閱讀結果表格，並判斷分數提升是否真實。
- 選擇 **最佳化、**, <strong>自行編輯指示</strong> 或 **執行第 3 課的評估**.

---

## 先備條件

1. [第 3 課](../lesson-3-agent-evals/README.md) (評估) 和
   [第 4 課](../lesson-4-agentdeployment/README.md) (你已從原始碼部署託管代理程式).
2. 位於支援
   [託管代理程式的區域中的 Microsoft Foundry 專案](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   除挪威東部以外，所有支援託管代理程式的區域都可使用託管代理程式最佳化。
3. 角色： **Foundry User** 指派給專案 (以部署、呼叫和執行最佳化)專案
   或模型部署需要更多權限： (Owner，或 Contributor 加上角色指派角色).
4. 專案中的 **`gpt-5.1` 部署** 。本課程會將它用於代理程式、 <em>評估模型</em>
   (為答案評分) 以及 <em>最佳化模型</em> (撰寫候選項目)。三者都使用 `gpt-5.1` 。
   請先查看 [模型淘汰時程](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   再以特定模型為規劃依據。
5. 工具：Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** 和
   **`azure.ai.agents` 1.3.1** 擴充功能 (`azd extension install azure.ai.agents`)、Python 3.12 以上版本。
6. **費用.** 使用 8 個工作、1 個評估器和 2 個候選項目執行一次，會對代理程式進行
   (1 個基準加上 2 個候選項目) x 8 個資料列的評估，而且裁判會為每個答案評分。Learn 的估算公式
   位於 [Agent Optimizer 費用與權杖用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   估算值和入口網站顯示的數字都不是支出上限。刪除你建立的資源； (請參閱
   [清除](#clean-up)).

> **安全第一.** 執行期間，optimizer 會 <strong>實際呼叫代理程式的工具</strong>, 並使用
> 代理程式的權限。絕不要最佳化其工具會在
> 實際系統中寫入、傳送或刪除資料的代理程式。本課程中的工具只會讀取虛構的記憶體內資料。

---

## 1. Optimizer 的功能 (與不會執行的操作)

你會提供給 optimizer 一個 <strong>基準</strong> (也就是代理程式目前載入的設定)、一個 <strong>資料集</strong>
(內含附有檢查項目的工作), <strong>評估器</strong> (說明評分方式) 以及一個 <strong>目標</strong>. 接著它會反覆執行下列流程：

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| 它會變更 | 它不會變更 |
| --- | --- |
| <strong>指示</strong> (`instructions.md`) | 你的 Python 程式碼、架構或託管介接器 |
| <strong>工具描述</strong> 和參數描述 (`tools.json`) | 工具邏輯、參數類型、預設值和必填欄位 |
| <strong>技能</strong> (一個 `skills/` 資料夾，僅適用於託管代理程式；本課程不會使用) | 你的資料、知識來源或基礎結構 |
| <strong>模型</strong> (僅當你提供其他部署供它搜尋時 `--target-model`) | 資料集和評估器 |

你的代理程式會在啟動時呼叫 `load_config()` 。沒有執行中的作業時，它會傳回基準；執行
期間，服務會讓 <em>相同的程式碼</em> 使用某個候選項目，因此你不必編輯程式碼來測試候選項目。

### 要使用哪種代理程式類型？

Learn 概觀指出， <strong>提示詞代理程式</strong> 會在 Foundry 入口網站中進行最佳化 (：使用 **Optimize**
索引標籤) ；而 <strong>託管代理程式</strong> 則使用 Azure Developer CLI。本課程使用 CLI，因此目標是
一個小型 <strong>託管代理程式</strong>. 提示詞代理程式不需要變更程式碼，而且入口網站會在你提交前顯示費用估算
因此，之後嘗試使用入口網站最佳化提示詞代理程式也是很好的選擇
([快速入門：最佳化提示詞代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### 最佳化、手動編輯，還是評估？

| 情況 | 使用方式 |
| --- | --- |
| 你還不確定代理程式的表現是否良好 | 先進行 [第 3 課](../lesson-3-agent-evals/README.md) 的評估。沒有可信的基準就進行最佳化，只會浪費金錢。 |
| 一個明確的錯誤 (語氣不對、缺少規則) | 自行編輯指示。這樣更快，而且免費。 |
| 多項工作都有一些小缺點，或你想公平地嘗試多種改寫和模型 | 使用 optimizer：它會在相同資料集上測試每個候選項目。 |
| 弱點出在工具程式碼、資料或擷取功能 | 修正程式碼或資料。Optimizer 只會變更模型讀取的內容。 |
| 代理程式的分數已接近頂標 | 沒有可改善之處：Learn 將低於 0.03 的增益視為「雜訊」。 |

---

## 2. 範例：刻意設計得不理想的入門引導代理程式

`onboarding-agent/` 是一個小型託管代理程式，服務對象是虛構的公司 (Contoso)。它有三個
唯讀工具 (：尋找同事、尋找學習路徑、取得檢查清單)。它的基準表現較弱，
因此 optimizer 有改善空間：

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

`main.py` 是整合的全部內容：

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

由於基準指示要求「十個字以內」，代理程式無法列出檢查清單或
傳回可用的程式碼，因此它在各項工作的完整性 `ground_truth` 偏低。這正是 optimizer 要彌補的差距。

### 資料集

資料集是 **JSONL**: 檔案，每行一項工作，並包含唯一的 `name`、一個 `query`，以及選用的工作層級
`criteria` (；每項都是一個 `name` ，加上具體且可測試的 `instruction`)。你選擇的評估器會套用至每一項
工作；準則則會新增各工作的檢查項目。

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

學習期間請將資料集控制在 3 到 10 項工作。加入邊界案例 (例如未知主題、不在範圍內的
要求)，因為指示不佳的問題通常會在這些情況下暴露。

---

## 3. 實作練習

從 `lesson-9-agent-optimizer`執行所有操作。使用 <strong>全新且唯一的代理程式名稱</strong>. Foundry 代理程式
在專案中名稱必須唯一，因此重複使用名稱會建立該代理程式的新版本。

### 步驟 1：建立 azd 專案並部署基準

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

*實際觀察結果：基準代理程式的回答很簡短，最多十個字.*

> 如果 `init` 指出你尚未登入，或嘗試從 GitHub 複製範本，請在
> Git 存放庫 (（也就是本課程的複本）中執行它) ，然後重試；使用 `--debug` 時，我們成功執行了
> ，但直接呼叫時沒有成功。這是我們環境中不穩定的登入問題，並非有文件記載的行為。

### 步驟 2：執行 optimizer

最簡單的方式是直接傳入資料集和評估器。 `builtin.task_adherence` 會判斷
代理程式是否完成要求； `builtin.response_completeness` 則會將每個答案與
資料列的 `ground_truth`進行比較，藉此揭露基準代理程式回答過於簡短的問題。

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| 旗標 | 意義 |
| --- | --- |
| `--dataset` | 本機 JSONL 檔案，或已註冊的資料集，例如 `name:version`. |
| `--evaluator` | 內建或自訂評估器。重複使用此旗標即可新增更多評估器。 |
| `--eval-model` | 用來為答案 <strong>評分</strong> 的模型。 |
| `--optimize-model` | 用來撰寫 <strong>候選項目</strong> 的模型 (`gpt-5.1` （本課程使用）)。必要。 |
| `--goal` | `improve_quality` (預設值) 或 `reduce_cost`. |
| `--max-candidates` | 要產生的候選項目數量。Learn：2 個約需 5 到 10 分鐘；預設值為 5。 |
| `--target-model` | 要搜尋並作為服務模型的其他部署。請搭配 `--goal reduce_cost`使用。若模型與代理程式目前使用的模型相同，就會予以排除。 |
| `--no-wait` | 提交作業並傳回作業 ID，而非等待作業完成。 |

> `azd` 在 1.40.2 版中， `azure.ai.agents` 1.3.1 **會拒絕舊版代理程式 `eval.yaml`**. 如果你的
> 舊筆記提到該版本，請使用 `azd ai eval init` (建立評估；請參閱
> [建立評估資料集和評估器](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ，並傳入 `--eval <name>`；或者使用 `--config` 搭配最佳化要求檔案。

### 步驟 3：監看執行狀態

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

8 個工作、2 個候選項目的執行約需 8 到 16 分鐘。若搜尋在完成驗證前停滯，候選項目可能會顯示 `-`
；但執行作業仍會成功。

### 步驟 4：檢視候選項目

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 步驟 5：套用勝出者、檢視差異並重新部署

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` 會將候選項目寫入 `.agent_configs/<candidate-id>/` 並 `azd deploy` 將其部署。
`azd ai agent optimize deploy --candidate <candidate-id>` 會直接透過 API 建立版本，不會修改你的檔案。Learn 建議先執行
，然後再執行 `apply` ； `deploy` 快速
測試以外的操作，因為這樣就能檢視變更並將其納入原始碼控制。

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 步驟 6：比較基準與最佳化結果

再次呼叫相同問題，並與步驟 1 的結果比較。

### 步驟 7：管理執行作業

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` 只有在作業處於佇列中或正在進行時才能使用。 `download` 會擷取候選項目宣告的檔案，
例如 (追蹤分析報告)；請從
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. 閱讀結果

驗證期間的實際執行結果 (8 個工作、2 個評估器、 `--max-candidates 2`，約 16 分鐘):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

閱讀方式：

- 分數是介於 0.0 到 1.0 之間的綜合分數。Learn 會將低於 0.03 的增益視為雜訊。這次增益
  (+0.28) 幅度很大，但只出現在 **8 項任務**, 因此應視為一項訊號，而非證明。
- <strong>每項任務的成本</strong> 也很重要。勝出者每項任務的成本約為基準的 2.7 倍。
- **部署前請先檢閱差異.** 勝出指示從一行增加到約 66 行
  並引用從資料集中取得的名稱和答案。這就是 <strong>對測試集過度擬合</strong>.
  將套用後的代理程式重新用最佳化工具未看過的任務進行測試 (保留檔案，或 Lesson 3 的
  評估) 再進行部署。
- 如果所有候選項目的分數都低於基準，請勿部署。這是有效的結果。
- 如果基準的分數已經是 1.0，工作就會提早停止 (「所有候選項目都已達到
  滿分」)。兩次驗證都顯示了這一點：如果基準已符合評審的要求
  最佳化工具就沒有可改善之處，因此請提高資料集的難度，或略過最佳化。

驗證時的實務發現：

- `builtin.task_adherence` 單獨使用時，簡短的基準指示就得到 1.0 分，因為代理程式確實遵循了自己的
  指示。加入 `builtin.response_completeness` 再加上 `ground_truth` 每列一個項目，才
  暴露出弱點。請選擇能衡量你想改善之項目的評估器。
- 下載的逐項任務結果中，評審的理由沒有引用任務層級的
  `criteria`，因此不要只依賴這些理由；請使用 `ground_truth` 和評估器。
- 有一次執行中，僅使用工具的候選項目分數低於基準。候選項目可能更差。
- `apply` 會寫入 `.agent_configs/<candidate>/`、一個 `baseline_opt_<job>` 備份資料夾，並設定
  `OPTIMIZATION_CANDIDATE_ID` 在服務 `env` 之下 `azure.yaml`，這就是
  `load_config()` 挑選候選項目的方式，會在 `azd deploy <service-name>`.
- CLI 會改寫 `metadata.yaml` ，使用金鑰 `tool_file` (單數).
- `azd ai agent init` 將專案端點寫入 `azure.yaml`；請勿將該檔案納入原始碼控管。

---

## 清理

最佳化工作會在專案中留下資源。完成後請將其刪除：

```bash
azd ai agent delete <service-name> --force --no-prompt
```

請在 azd 專案資料夾中執行。 `<service-name>` 是位於 `services:` 底下的金鑰 `azure.yaml`,
這可能與已部署代理程式的 `name:`不同。azd 不接受未同時作為
服務名稱的代理程式名稱。請保留 `--force` 代理程式呼叫後：若未保留該項，服務可能會回應
HTTP 409，因為工作階段會阻止刪除。

建立的項目不只有代理程式。每項工作也會註冊一個 <strong>評估</strong>
(`agent_optimization_eval_...`)、一個 `opt-inline-...` <strong>資料集</strong>, 以及一個 `eval-data-<timestamp>`
每次評估執行都會有一個資料集。在本課程的驗證中，三項工作留下了 3 個評估和
43 個資料集 (40 次評估執行)。評估命令來自 `azure.ai.evaluations`
擴充功能，而資料集命令則來自另一個 `azure.ai.dataset` 擴充功能。兩者皆為
**Beta**, 版，而且 `microsoft.foundry` 套件兩者皆未包含。請先安裝，再從 azd 專案資料夾刪除
剩餘項目：

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

刪除評估會移除其執行結果，但不會刪除資料集，因此兩者都要刪除。 `eval-data-`
前綴也會用於其他 `azd ai eval` 工作流程留下的資料集，例如
[Lesson 13](../lesson-13-agent-cicd/README.md)；因此，請先開啟資料集並檢查其列和建立
時間，再依前綴刪除。1.3.1 中沒有 `optimize delete` 命令，因此工作會留在
`optimize list` 歷程記錄中。

---

## 疑難排解

| 症狀 | 可能原因 | 修正方式 |
| --- | --- | --- |
| `optimize` 會傳回 HTTP 400 | 訂用帳戶不允許使用預覽版 | 請洽詢 Microsoft 聯絡人以取得存取權 (Learn). |
| `legacy optimization/eval configuration is not supported` | 舊版代理程式 `eval.yaml` 或包含頂層 `--config` 金鑰的 `agent` 檔案 | 請使用旗標、 `--eval`，或目前版本的最佳化要求檔案。 |
| `a dataset is required` / `at least one evaluator is required` | 缺少 `--dataset` 或 `--evaluator` | 請同時傳入兩者。 |
| `optimization_model ... required` | 未找到 `--optimize-model` | 請傳入已部署的 `gpt-5.1` 模型。 |
| 啟動時找不到設定 | `.agent_configs/baseline` 尚未部署 | 請將資料夾放在 `main.py` 旁邊，且不要放在 `.agentignore`. |
| 工作卡住 | 服務問題 | `azd ai agent optimize cancel <operation-id>` 並重試。 |
| HTTP 429 | 共用模型配額 | 請稍候並重試；減少列數和候選項目。 |

---

## 來源

- [什麼是代理程式最佳化工具？](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [讓代理程式做好使用最佳化工具的準備](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [最佳化代理程式指示、技能、工具和模型](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [建立評估資料集和評估器](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [代理程式最佳化工具的成本與 Token 使用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [快速入門：最佳化代管代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## 後續步驟

- 返回 [Lesson 3：代理程式評估](../lesson-3-agent-evals/README.md) 以建立更完善的評估器。
- 繼續前往 [Lesson 12：正式環境監控](../lesson-12-production-monitoring/README.md) 以監控正式環境中的最佳化代理程式。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->