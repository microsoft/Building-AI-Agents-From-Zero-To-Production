# Лекција 2: Развој агената

У лекцији 1 повезали сте питања о увођењу у посао са алатима. Овде ћете подесити свог првог локалног агента, проверити одговор у односу на директоријум запослених и видети како координатор прослеђује захтев специјалисти.

## Алати и упутства за подешавање

### Microsoft Foundry

Примери се покрећу у вашем Python процесу и користе [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) за закључивање модела и хостоване алате. Отварање њиховог DevUI-ја не поставља агента. Слање порука и складиштење датотека може да доведе до трошкова.

### OpenAI модели

Примери кода агената у овом курсу подешени су да користе OpenAI моделе преко [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Пратите упутства за [подешавање ресурса Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) да бисте поставили `gpt-5.1` за ћаскање. За захтеве за кодирање поставите и `gpt-5-codex` у истом пројекту. Забележите **називе поставки**, који не морају бити исти као називи модела.

### Microsoft Agent Framework

Као што је раније поменуто, користићемо [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) и за креирање и за оркестрацију наших AI агената.

Из корена репозиторијума направите виртуелно окружење помоћу **Python 3.12 или новије верзије** и активирајте га. Затим инсталирајте закључане пакете курса:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Аутентификација помоћу Azure-а

Агенти се аутентификују у Microsoft Foundry помоћу акредитива из Azure CLI-ја
(`AzureCliCredential`), зато морате да се пријавите пре покретања било ког примера:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Уверите се да ваш налог има улогу **Foundry User** у пројекту Foundry да би могао да прави
и тестира агенте. Ова улога се раније звала **Azure AI User**; ; њен ID и основне
дозволе су непромењени. Погледајте [контролу приступа засновану на улогама у Foundry-ју](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ако портал и даље приказује стари назив током увођења преименовања.

### Подешавање променљивих .env

Да бисте покренули примере кода из овог курса, треба да направите `.env` датотеку у основном директоријуму овог пројекта. 

Да бисте то олакшали, можете да копирате приложену `.env.example` датотеку:

```bash
cp .env.example .env
``` 

Попуните ове поставке за примену:

| Променљива | Шта је то | Где је пронаћи |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Крајња тачка вашег **пројекта** Foundry-ја, која се завршава са `/api/projects/<project>` | Портал Foundry → ваш пројекат → **Преглед** → *Крајње тачке* |
| `FOUNDRY_MODEL` | Назив примене модела на ком се покрећу агенти (на пример `gpt-5.1`) | Портал Foundry → **Модели + крајње тачке** |
| `FOUNDRY_CODING_MODEL` | Примена која се користи за кодирање (подразумевано је `gpt-5-codex`) | Исти пројекат → **Модели + крајње тачке** |

### Креирање векторске базе запослених

Агент за запослене, ток рада са прослеђивањем и претрага у лекцији 3 користе директоријум запослених смештен у
Microsoft Foundry **векторској бази**. Креирајте је једном и копирајте ID који испише у свој `.env`
као `VECTOR_STORE_ID` (покрените из корена репозиторијума да би преузео ваш `.env`):

```bash
python setup_vector_store.py
```

Обе тачке за подешавање отпремају исту [`data/employees.md`](../data/employees.md) у нову базу; покрените само једну. Ако користите сопствени налог за складиштење, проверите [дозволе за претрагу датотека](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), укључујући **Storage Blob Data Contributor** за отпремање.

### Покретање примера

Сваки агент покреће сопствени локални DevUI. На пример:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Отворите `http://localhost:8090`. Ако DevUI затражи токен за пренос, налепите **локални DevUI токен** из терминала, а не своје Azure или GitHub акредитиве. Питајте „Ко руководи тимом за AI инжењеринг?“ и проверите одговор у односу на [`data/employees.md`](../data/employees.md). Зауставите сервер помоћу Ctrl+C. Поново користите векторску базу у лекцији 3; када завршите курс, уклоните је и отпремљену датотеку из пројекта.

## Агенти у овој лекцији

Сваки пример је самосталан агент направљен помоћу Microsoft Agent Framework-а. Заједно
остварују сценарије које сте осмислили у [лекцији 1](../lesson-1-agent-design/README.md):

| Пример | Сценарио из лекције 1 | Коришћени алат | Порт |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Сценарио 1 — Претрага запослених | Хостована услуга Foundry-ја **претрага датотека** у векторској бази | 8090 |
| `task-recommendation-agent.py` | Сценарио 2 — Препорука задатака | **GitHub MCP** сервер (хостовани MCP алат) | 8095 |
| `azure-learning-agent.py` | Сценарио 3 — Помоћник за кодирање (истраживање) | **Microsoft Learn MCP** сервер (хостовани MCP алат) | 8092 |
| `coding-agent.py` | Сценарио 3 — Помоћник за кодирање (кодирање) | Модел за кодирање директно; без алата Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Помоћни агент | Learn MCP + резоновање | 8091 |
| `agent-orchestration.py` | Усмерава питања о људима, учењу и кодирању (не позива GitHub) | предају између агената **предају** оркестрацију | 8094 |

Да бисте испробали предају, покрените `python lesson-2-agent-development/agent-orchestration.py` и отворите порт 8094. Питајте „Покажи ми Python пример Azure функције која се активира HTTP захтевом.“ Проверите да ли тријажа прослеђује захтев агенту за учење ради документације, а затим агенту за кодирање ради исечка кода. Прегледајте генерисани код пре него што га сами покренете.

> **Напомена о агенту за препоруку задатака.** `task-recommendation-agent.py` захтева
> `GITHUB_PERSONAL_ACCESS_TOKEN` у вашем `.env` (направите га на адреси
> <https://github.com/settings/personal-access-tokens/new>). Он чита недавне
> GitHub комите и отворене проблеме у репозиторијуму који наведете. Користите краткотрајни токен са детаљним дозволама
> који има само приступ за читање за **Contents** и **Issues** само у жељеним репозиторијумима.
> Агент прослеђује токен преко Foundry-ја GitHub-у. Немојте га лепити у DevUI.

Да бисте упоредили ове агенте унутар процеса са ресурсом са верзијама у Foundry-ју, наставите на примере за [сачувани агент са упитом и Microsoft Copilot harness](./saved-agents/README.md). Да бисте омогућили кориснику да разговара са агентом уместо да куца, погледајте [лекцију 11: гласовни агенти](../lesson-11-voice-agents/README.md).

## Ресурси

- [Преглед услуге Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Агенти са упитом у Foundry Agent Service-у](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Коришћење Microsoft Copilot harness-а са агентима са упитом (преглед)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Најава Microsoft Copilot harness-а и отпорност хостованих агената](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Агенти које покреће Microsoft Copilot harness у Copilot Studio-у](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Поређење декларативних агената и агената са прилагођеним механизмом за Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Интеграција Microsoft Agent Framework-а са Foundry Agent Service-ом](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Контрола приступа заснована на улогама у Microsoft Foundry-ју](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Изјава о одрицању одговорности**:
Овај документ је преведен коришћењем услуге за аутоматски превод [Co-op Translator](https://github.com/Azure/co-op-translator). Иако тежимо тачности, имајте у виду да аутоматски преводи могу садржати грешке или нетачности. Оригинални документ на његовом изворном језику треба сматрати ауторитативним извором. За критичне информације препоручује се професионални људски превод. Нисмо одговорни за било каква неспоразума или погрешна тумачења која произилазе из коришћења овог превода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->