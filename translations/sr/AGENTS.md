# AGENTS.md

Упутство за АИ агенте за кодање (и људске сараднике) који раде у овом репозиторијуму. Ако сте
аутоматизовани агент који прави измене овде, прво прочитајте овај фајл и пратите га.

## Шта је овај репозиторијум

**Изградња АИ агената од почетка до производње** је микрософт курс за учење. Он учи програмере
како да дизајнирају, праве, процењују, распоређују и управљају АИ агентима на **Microsoft Foundry**
користећи **Microsoft Agent Framework (MAF)**. Садржај је организован као низ лекција, свака са
`README.md` и извршним Python примерима.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Основна документација: `README.md` (почните овде), `MIGRATION-GUIDE.md` (појединости о миграцији SDK), `CHANGELOG.md`.

## Златна правила

1. **Никада не комитујте тајне податке.** Само `*.env.example` фајлови се прате; прави `.env` фајлови
   се игноришу од стране гита. Немојте у примерима или документацији хардкодирати крајње тачке, кључеве, токене или низове за конекцију.
2. **Не дирајте `translations/` или `translated_images/`.** Они се аутоматски генеришу од стране GitHub акције за превођење.
   Никада их немојте ручно мењати; измене правите у изворном фајлу на највишем нивоу лекције.
   само датотеке.
3. **Без застарелих модела.** Користите **`gpt-5.1`** за ћаскање/ералуацију и **`gpt-5-codex`** за програмирање.
   Не уводити **не** `gpt-4o`, `gpt-4.1`, или било који повучен модел, и не користити *GitHub Models*
   (повлачење 30. јула 2026) — сви модели се обављају путем Microsoft Foundry.
4. **Користити тренутни SDK интерфејс.** Примери циљају `agent-framework` (закачен у `requirements.txt`)
   са `FoundryChatClient` и **Responses API**. Не враћајте старије
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` шаблоне.
5. **Држите терминологију ажурном**: *Microsoft Foundry* (не "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Подешавање

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Захтеви: **Python 3.12+**, **Azure CLI**, и приступ пројекту **Microsoft Foundry**
са имплементираним GPT-5 серијским моделом. Свака лекција README листа своје претходне захтеве и env varove
који су потребни (погледајте ниво лекције `.env.example` где постоји).

## Покретање примера

Већина примера лекције 2 покреће локални **DevUI** на посебном порту (на пример 8090–8096); A2A
сервер у лекцији 7 слуша на порту 9000. Проверите README/dokumentaciju сваког примера за тачну команду
и порт. Пошто примери позивају живе Foundry ендпоинте, потребан им је валидан `.env` и `az login`.

## Валидација измена

Не постоји скуп јединичних тестова; верификација је статична + жива:

- **Статичка провера (мора проћи пре комита):** бајт-компајлирајте сваки пример.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  На Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown линкови:** CI `static` посао покреће `markdown-link-check`
  (конфигурација: `.github/workflows/markdown-link-check-config.json`). Проверите да ли сви нови спољни линкови
  раде (HTTP 200).
- **Smoke тест:** `.github/workflows/smoke-test-hosted-agent.yml` покреће AI Smoke Test акцију
  против постављеног хостованог агента (`workflow_dispatch`, OIDC). За покретање живог агента потребан је приступ Azure-у.

CI (`static` посао) аутоматски проналази `.py` датотеке, тако да су нови примери обухваћени без уређивања
workflow-а. Немојте комитовати код који не пролази `py_compile`.

## Конвенције за комитовање

- Пишите фокусиране комите са јасним, императивним порукама.
- Укључите co-author trailer за комите уз помоћ агента:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Немојте комитовати генерисане кешеве, виртуелна окружења, или `.env` фајлове (сви су игнорисани од стране гита).

## Где направити конкретна измене

| Измена | Локација |
|--------|----------|
| Текст курса / лекцијa | `lesson-*/README.md` (само извор — никад `translations/`) |
| Извршиви код | `lesson-*/**.py`, `setup_vector_store.py` |
| Зависности | `requirements.txt` (држите верзије фиксиране) |
| Документација за Env var-ове | `.env.example`, ниво лекције `.env.example` |
| CI / статичка провера | `.github/workflows/` |
| Вештине курса за AI помоћнике | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Изјава о одрицању одговорности**:
Овај документ је преведен коришћењем услуге за аутоматски превод [Co-op Translator](https://github.com/Azure/co-op-translator). Иако тежимо тачности, имајте у виду да аутоматски преводи могу садржати грешке или нетачности. Оригинални документ на његовом изворном језику треба сматрати ауторитативним извором. За критичне информације препоручује се професионални људски превод. Нисмо одговорни за било каква неспоразума или погрешна тумачења која произилазе из коришћења овог превода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->