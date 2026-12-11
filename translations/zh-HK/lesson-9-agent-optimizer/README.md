# 第 9 課：使用 Agent Optimizer 最佳化代理程式 (預覽版)

在 [第 3 課](../lesson-3-agent-evals/README.md) 中，你評估了代理程式。現在讓 Microsoft
Foundry <strong>替你改善它</strong>. 「 **agent optimizer** 會使用小型測試集執行代理程式，
為答案評分、提出更好的設定、為這些設定評分，並告訴你哪個勝出。
你檢視勝出設定、套用並重新部署。

> **預覽版.** agent optimizer 和 `azd ai agent optimize` 命令均處於 <strong>預覽版</strong>
> (Microsoft Learn 於 2026 年 12 月 10 日核實)。對你而言，這表示命令、旗標和輸出可能會
> 在不同版本之間
> [Microsoft Azure 預覽版補充使用條款](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> 適用，而你的訂用帳戶可能需要獲准使用 (Learn 列出 HTTP 400 錯誤，原因是
> `optimize` 為「訂用帳戶不在允許清單上」)。在依賴任何旗標前，請固定工具版本並重新閱讀
> `azd ai agent optimize --help` 。每次執行都會 **呼叫你的模型和
> 代理程式，**, 因此會產生費用。

> **本存放庫中已驗證的內容.** 於 2026 年 12 月 10 日使用 `azd` 1.40.2 和
> `azure.ai.agents` 1.3.1 執行：init、deploy、invoke、 `optimize` (直接旗標、 `gpt-5.1` 兩種
> 模型、2 個候選項目), `status`, `status --candidate`, `list`, `download`, `apply`，一個
> 重新部署並呼叫勝出者，以及清理命令 (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **未經實際執行驗證:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`，以及 `cancel` 正在執行的作業上
> (對已完成的作業執行 cancel 會傳回錯誤)。離線測試會檢查命令、旗標和範例檔案。

## 學習目標

完成本課後，你將能夠：

- 說明 agent optimizer 會變更哪些內容 (指示、工具描述、模型) 以及它
  絕不會變更的內容 (你的程式碼、工具邏輯、參數類型).
- 建立可供 **optimizer 最佳化** 的代管代理程式，並包含 `load_config()` 和 `.agent_configs/baseline/` 資料夾。
- 撰寫含有工作層級準則的小型評估資料集，並執行整個流程：基準、資料集、
  評估器、目標、候選項目、狀態、套用或部署、下載、取消和列出。
- 閱讀結果表，並判斷分數提升是否真實。
- 在 **最佳化、**, <strong>自行編輯指示</strong> 和 **執行第 3 課評估之間作出選擇**.

---

## 先決條件

1. [第 3 課](../lesson-3-agent-evals/README.md) (評估) 以及
   [第 4 課](../lesson-4-agentdeployment/README.md) (你已從原始碼部署代管代理程式).
2. 位於
   [可使用代管代理程式的區域中的 Microsoft Foundry 專案](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   除挪威東部外，所有提供代管代理程式的區域均可使用代管代理程式最佳化。
3. 角色： **Foundry User** 在專案上的 (可部署、呼叫和執行最佳化)建立
   專案或模型部署需要更高權限 (Owner，或 Contributor 加上角色指派角色).
4. 一個 **`gpt-5.1` 部署** 位於專案中。本課會將它用於代理程式、 <em>評估模型</em>
   (為答案評分) 和 <em>最佳化模型</em> (撰寫候選項目)。三者均使用 `gpt-5.1` 。
   請查看 [模型退役時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   再以某個模型作規劃。
5. 工具：Azure CLI、 (`az login`), **Azure Developer CLI (`azd`) 1.40.2** 和
   **`azure.ai.agents` 1.3.1** 擴充功能 (`azd extension install azure.ai.agents`)、Python 3.12 以上版本。
6. **費用.** 使用 8 項工作、1 個評估器和 2 個候選項目執行一次，會對代理程式進行評估，涉及
   (1 個基準 + 2 個候選項目) x 8 列，而且評判模型會為每個答案評分。Learn 的估算公式
   位於 [Agent optimizer 費用和 Token 用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   估算值和入口網站顯示的數字都不是支出上限。請刪除你建立的資源 (請參閱
   [清理](#clean-up)).

> **安全第一.** 執行期間，optimizer 會 **真正呼叫代理程式的工具，**, 並使用
> 代理程式的權限。切勿最佳化會在任何真實系統中寫入、傳送或刪除資料的代理程式。
> 本課中的工具只會讀取虛構的記憶體內資料。

---

## 1. optimizer 的功能 (及其不會做的事)

你會向 optimizer 提供 <strong>基準</strong> (即代理程式目前載入的設定)、一個 <strong>資料集</strong>
(含有檢查條件的工作), <strong>評估器</strong> (評分方式) 和一個 <strong>目標</strong>. 然後它會循環執行：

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
| <strong>指示</strong> (`instructions.md`) | 你的 Python 程式碼、架構或代管介面卡 |
| <strong>工具描述</strong> 及參數描述 (`tools.json`) | 工具邏輯、參數類型、預設值和必要欄位 |
| <strong>技能</strong> (一個 `skills/` 資料夾；僅限代管代理程式，本課不會使用) | 你的資料、知識來源或基礎結構 |
| <strong>模型</strong> (只有在你提供其他部署供它搜尋時才會變更 `--target-model`) | 資料集和評估器 |

你的代理程式會呼叫 `load_config()` 在啟動時。沒有執行中的工作時，它會傳回基準；執行期間
服務會將 <em>同一份程式碼</em> 指向候選項目，因此你毋須修改程式碼便可嘗試候選項目。

### 應使用哪種代理程式類型？

Learn 概覽指出 <strong>提示代理程式</strong> 會透過 Foundry 入口網站最佳化 (，而 **Optimize**
索引標籤) 以及 <strong>代管代理程式</strong> 則透過 Azure Developer CLI 最佳化。本課使用 CLI，因此目標是
一個小型 <strong>代管代理程式</strong>. 提示代理程式毋須修改程式碼，而入口網站會在你提交前顯示費用估算
因此日後嘗試透過入口網站最佳化提示代理程式是個好理由
([快速入門：最佳化提示代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### 最佳化、手動編輯，還是評估？

| 情況 | 使用 |
| --- | --- |
| 你尚未確定代理程式是否良好 | 先進行 [第 3 課](../lesson-3-agent-evals/README.md) 評估。沒有可信基準便進行最佳化，只會浪費金錢。 |
| 一個明確的錯誤 (語氣不當、缺少規則) | 自行編輯指示。這樣更快而且免費。 |
| 多項工作上有許多小問題，或你想公平地嘗試多個改寫版本和模型 | 使用 optimizer：它會以相同資料集測試每個候選項目。 |
| 弱點出在工具程式碼、資料或擷取 | 修正程式碼或資料。optimizer 只會變更模型讀取的內容。 |
| 代理程式的分數已接近最高 | 沒有改善空間：Learn 將低於 0.03 的提升視為「雜訊」。 |

---

## 2. 範例：刻意設計得較弱的入職引導代理程式

`onboarding-agent/` 是虛構公司的小型代管代理程式 (Contoso)。它有三個
唯讀工具 (搜尋同事、尋找學習路徑、取得檢查清單)。它的基準在
方面刻意較弱，讓 optimizer 有內容可以修正：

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

`main.py` 是整個整合：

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

由於基準指示寫着「十個字或以下」，代理程式無法列出檢查清單或
傳回可執行的程式碼，因此針對每項工作的完整性 `ground_truth` 分數偏低。這正是 optimizer 要彌補的差距。

### 資料集

資料集是 **JSONL**: 每行一項工作，並附有唯一的 `name`、一個 `query`，以及可選的工作層級
`criteria` (每項都是一個 `name` 再加上具體、可測試的 `instruction`)。你選擇的評估器會對每項
工作執行；準則會加入每項工作的檢查項目。

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

學習期間，請將資料集維持在 3 至 10 項工作。加入邊緣案例 (例如不明確的主題、超出範圍的
要求)，因為弱指示往往會在這些情況下失效。

---

## 3. 實作

在 `lesson-9-agent-optimizer`中執行所有操作。使用一個 <strong>全新且唯一的代理程式名稱</strong>. Foundry 代理程式
在專案內名稱必須唯一，因此重用名稱會建立該代理程式的新版本。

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

*觀察結果：基準回答簡短，不超過十個字.*

> 如果 `init` 顯示你尚未登入，或嘗試從 GitHub 複製範本，請在
> git 存放庫 (（即本課程的複本）) 中執行，然後重試；使用 `--debug` 時，我們成功執行，但
> 單獨呼叫則未能成功。這是我們環境中登入不穩定所致，並非有文件記載的行為。

### 步驟 2：執行 optimizer

最簡單的形式是直接傳入資料集和評估器。 `builtin.task_adherence` 會評判
代理程式是否完成要求；而 `builtin.response_completeness` 會將每個答案與
該列的 `ground_truth`比較，從而揭示基準回答過於簡短的問題。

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
| `--evaluator` | 內置或自訂評估器。重複使用此旗標即可加入更多評估器。 |
| `--eval-model` | 用來 <strong>評分</strong> 答案的模型。 |
| `--optimize-model` | 用來 <strong>撰寫</strong> 候選項目的模型 (`gpt-5.1` 在本課程中)必要。 |
| `--goal` | `improve_quality` (預設值) 或 `reduce_cost`. |
| `--max-candidates` | 要產生的候選項目數量。Learn：2 個約需 5 至 10 分鐘；預設值為 5。 |
| `--target-model` | 可搜尋的其他部署，作為服務模型。請搭配 `--goal reduce_cost`使用。與代理程式目前模型相同的模型會被排除。 |
| `--no-wait` | 提交並傳回作業 ID，而非等待作業完成。 |

> `azd` 使用 `azure.ai.agents` 1.3.1 **1.40.2 時，會拒絕舊版代理程式 `eval.yaml`**. 如果你的
> 舊筆記提到它，請使用 `azd ai eval init` (請參閱
> [建立評估資料集和評估器](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> 並傳入 `--eval <name>`，或使用 `--config` 搭配最佳化要求檔案。

### 步驟 3：監察執行

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

使用 8 項工作執行 2 個候選項目，約需 8 至 16 分鐘。如果搜尋在完成驗證前停滯，候選項目可能會顯示 `-`
，但執行仍會成功。

### 步驟 4：檢視候選項目

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 步驟 5：套用勝出者、檢視差異，然後重新部署

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` 會將候選項目寫入 `.agent_configs/<candidate-id>/` ，並 `azd deploy` 部署。
`azd ai agent optimize deploy --candidate <candidate-id>` 會直接透過
API 建立版本，而不會修改你的檔案。Learn 建議使用 `apply` 然後 `deploy` 用於快速
測試以外的情況，因為這樣的變更可供檢視並納入原始碼控制。

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 步驟 6：比較基準與最佳化版本

再次呼叫相同問題，並與步驟 1 比較。

### 步驟 7：管理執行

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` 只適用於排隊中或進行中的工作。 `download` 會擷取候選項目所
宣告的檔案 (例如追蹤分析報告)；可從
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. 閱讀結果

來自驗證的實際執行 (8 項工作、2 個評估器、 `--max-candidates 2`，約 16 分鐘):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

如何閱讀：

- 分數是由 0.0 至 1.0 的綜合分數。Learn 將低於 0.03 的增幅視為雜訊。這次增幅
  (+0.28) 幅度很大，但只在 **8 項任務上**, 因此應視為訊號，而非證明。
- <strong>每項任務的成本</strong> 也很重要。勝出者每項任務的成本約為基準的 2.7 倍。
- **部署前先檢視差異.** 勝出的指示由一行增至約 66 行
  並引用了從資料集擷取的名稱和答案。這就是 <strong>對測試集過度擬合</strong>.
  在最佳化器未見過的任務上重新測試已套用的代理程式 (保留檔案，或 Lesson 3 的
  評估) 再發布。
- 如果所有候選項目的分數都低於基準，請勿部署。這是合理的結果。
- 如果基準的分數已是 1.0，工作便會提早停止 (「所有候選項目都已達到
  滿分」)。兩次驗證都顯示了這一點：基準已符合評判器的要求
  最佳化器便無從改進，因此應令資料集更具挑戰性，或略過最佳化。

驗證中的實際發現：

- `builtin.task_adherence` 單獨使用便令簡短的基準得分達 1.0，因為代理程式確實遵循了自己的
  加入 `builtin.response_completeness` 再加上每列一個 `ground_truth` 才是
  暴露弱點的方法。請選擇能衡量你想改善事項的評估器。
- 在下載的每項任務結果中，評判理由並沒有引用任務層級的
  `criteria`，所以不要單靠它們；請使用 `ground_truth` 和評估器。
- 其中一次執行的純工具候選項目得分低於基準。候選項目可能更差。
- `apply` 會寫入 `.agent_configs/<candidate>/`、一個 `baseline_opt_<job>` 備份資料夾，並在服務底下設定
  `OPTIMIZATION_CANDIDATE_ID` ，位於 `env` 之下的 `azure.yaml`，這就是
  `load_config()` 在 `azd deploy <service-name>`.
- CLI 會改寫 `metadata.yaml` ，使用鍵 `tool_file` (的單數形式).
- `azd ai agent init` 將專案端點寫入 `azure.yaml`；請勿將該檔案納入版本控制。

---

## 清理

最佳化器執行會在專案中留下資源。完成後請將它們刪除：

```bash
azd ai agent delete <service-name> --force --no-prompt
```

請在 azd 專案資料夾中執行。 `<service-name>` 是位於 `services:` 之下的鍵 `azure.yaml`,
，可能與已部署代理程式的 `name:`不同。azd 不接受並非同時也是
服務名稱的代理程式名稱。請保留 `--force` ，以便在代理程式已被呼叫後使用：沒有它，服務可能會回覆
HTTP 409，因為工作階段會阻止刪除。

建立的並非只有代理程式。每項工作亦會註冊一個 <strong>評估</strong>
(`agent_optimization_eval_...`)、一個 `opt-inline-...` <strong>資料集</strong>, 以及一個 `eval-data-<timestamp>`
資料集。在本課程的驗證中，三項工作留下了 3 個評估和
43 個資料集 (40 次評估執行)。評估命令來自 `azure.ai.evaluations`
擴充功能，而資料集命令則來自另一個 `azure.ai.dataset` 擴充功能。兩者均為
**Beta 版**, ，而 `microsoft.foundry` 套件兩者皆不包含。請先安裝，再刪除
azd 專案資料夾中的剩餘項目：

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

刪除評估會移除其執行記錄，但不會移除其資料集，因此兩者都要刪除。 `eval-data-`
前綴亦會用於其他 `azd ai eval` 工作流程留下的資料集，例如
[Lesson 13](../lesson-13-agent-cicd/README.md)，因此請先開啟資料集並檢查其資料列和建立
時間，再按前綴刪除。1.3.1 中沒有 `optimize delete` 命令，因此工作會保留在
`optimize list` 記錄中。

---

## 疑難排解

| 症狀 | 可能原因 | 解決方法 |
| --- | --- | --- |
| `optimize` 傳回 HTTP 400 | 訂閱不允許使用預覽版 | 向你的 Microsoft 聯絡人申請存取權 (Learn). |
| `legacy optimization/eval configuration is not supported` | 舊版代理程式 `eval.yaml` 或含有頂層 `--config` 鍵的 `agent` 檔案 | 使用旗標、 `--eval`或現行的最佳化要求檔案。 |
| `a dataset is required` / `at least one evaluator is required` | 缺少 `--dataset` 或 `--evaluator` | 兩者都要傳入。 |
| `optimization_model ... required` | 沒有 `--optimize-model` | 傳入已部署的 `gpt-5.1` 模型。 |
| 啟動時找不到設定 | `.agent_configs/baseline` 尚未部署 | 請將資料夾放在 `main.py` 旁邊，並排除於 `.agentignore`. |
| 工作卡住 | 服務問題 | `azd ai agent optimize cancel <operation-id>` 然後重試。 |
| HTTP 429 | 共用模型配額 | 稍後重試；減少資料列和候選項目數量。 |

---

## 來源

- [甚麼是代理程式最佳化器？](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [令代理程式準備好使用最佳化器](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [最佳化代理程式指示、技能、工具和模型](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [建立評估資料集和評估器](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [代理程式最佳化器的成本和 Token 用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [快速入門：最佳化託管代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## 後續步驟

- 返回 [Lesson 3：代理程式評估](../lesson-3-agent-evals/README.md) 以建立更強大的評估器。
- 繼續前往 [Lesson 12：生產環境監控](../lesson-12-production-monitoring/README.md) 以監察在生產環境中運作的最佳化代理程式。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->