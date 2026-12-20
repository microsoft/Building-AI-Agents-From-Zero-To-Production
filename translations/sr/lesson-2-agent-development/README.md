# Развој агента — лекција 2

У лекцији 1 повезали сте питања током увођења у посао са алатима. Овде ћете конфигурисати свог првог локалног агента, проверити одговор помоћу директоријума запослених и видети како координатор прослеђује захтев специјалисти.

## Алати и упутства за подешавање

### Microsoft Foundry

Примери се покрећу у вашем Python процесу и користе [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) за закључивање модела и хостоване алате. Отварање њиховог DevUI-ја не поставља агента. Слање порука и чување датотека може да доведе до трошкова.

### OpenAI модели

Примери кода агента у овом курсу подешени су да користе OpenAI моделе преко услуге [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Пратите упутства за [подешавање ресурса у Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) да бисте поставили `gpt-5.1` за ћаскање. За захтеве за програмирање поставите и `gpt-5-codex` у истом пројекту. Забележите **називе постављених модела**, који не морају да буду исти као називи модела.

### Microsoft Agent Framework

Као што је раније поменуто, користићемо [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) и за креирање и за оркестрацију наших AI агената.

У кореном директоријуму спремишта направите виртуелно окружење помоћу верзије **Python 3.12 или новије** и активирајте га. Затим инсталирајте закључане верзије пакета за курс:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Аутентификација у Azure-у

Агенти се аутентификују у Microsoft Foundry-ју помоћу ваших акредитива за Azure CLI
(`AzureCliCredential`), па морате да се пријавите пре покретања било ког примера:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Уверите се да ваш налог има улогу **Foundry User** у пројекту Foundry, како би могао да прави
и тестира агенте. Ова улога се раније звала **Azure AI User**; ; њен ID и основне
дозволе су непромењени. Погледајте [контролу приступа засновану на улогама у Foundry-ју](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ако портал током увођења новог назива и даље приказује стари.

### Подешавање променљивих у .env датотеци

Да бисте покренули примере кода у овом курсу, потребно је да направите `.env` датотеку 

Да бисте то лакше урадили, можете да копирате приложену `.env.example` датотеку:

```bash
cp .env.example .env
``` 

Попуните ове поставке за постављене моделе:

| Променљива | Опис | Где је пронаћи |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Крајња тачка вашег **пројекта** у Foundry-ју, која се завршава са `/api/projects/<project>` | Foundry portal → ваш пројекат → **Overview** → *Endpoints* |
| `FOUNDRY_MODEL` | Назив постављеног модела на ком се покрећу ваши агенти (на пример `gpt-5.1`) | Foundry portal → **Models + endpoints** |
| `FOUNDRY_CODING_MODEL` | Поставка модела која се користи за програмирање (подразумевана вредност је `gpt-5-codex`) | Исти пројекат → **Models + endpoints** |

### Направите векторску базу запослених

Агент за запослене, ток рада за прослеђивање и претрага у лекцији 3 користе директоријум запослених смештен у
векторској бази **у Microsoft Foundry-ју**. Направите је једном и копирајте њен ID у `.env`
као `VECTOR_STORE_ID` (покрените из кореног директоријума спремишта како би пронашао ваш `.env`):

```bash
python setup_vector_store.py
```

Обе опције за почетно подешавање отпремају исту [`data/employees.md`](../data/employees.md) у нову базу; покрените само једну. Ако користите сопствени налог за складиштење, проверите [дозволе за претрагу датотека](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), укључујући улогу **Storage Blob Data Contributor** за отпремање.

### Покрените пример

Сваки агент има сопствени локални DevUI. На пример:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Отворите `http://localhost:8090`. Ако DevUI затражи bearer token, налепите **локални DevUI токен** из терминала, а не акредитиве за Azure или GitHub. Питајте „Ко руководи тимом AI Engineering?“ и упоредите одговор са [`data/employees.md`](../data/employees.md). Зауставите сервер помоћу Ctrl+C. Поново користите векторску базу у лекцији 3; када завршите курс, уклоните је и отпремљену датотеку из пројекта.

## Агенти у овој лекцији

Сваки пример је самосталан агент направљен помоћу Microsoft Agent Framework-а. Заједно
остварују сценарије које сте осмислили у [лекцији 1](../lesson-1-agent-design/README.md):

| Пример | Сценарио из лекције 1 | Коришћени алат | Порт |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Сценарио 1 — претрага запослених | Хостована услуга у Foundry-ју **претрага датотека** у векторској бази | 8090 |
| `task-recommendation-agent.py` | Сценарио 2 — препорука задатака | **GitHub MCP** сервер (хостовани MCP алат) | 8095 |
| `azure-learning-agent.py` | Сценарио 3 — помоћник за кодирање (истраживање) | **Microsoft Learn MCP** сервер (хостовани MCP алат) | 8092 |
| `coding-agent.py` | Сценарио 3 — помоћник за кодирање (кодирање) | Модел за програмирање директно; без алата Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Помоћни агент | Learn MCP + резоновање | 8091 |
| `agent-orchestration.py` | Прослеђује питања о људима, учењу и програмирању (не позива GitHub) | Оркестрација **прослеђивања** више агената | 8094 |

Да бисте испробали прослеђивање, покрените `python lesson-2-agent-development/agent-orchestration.py` и отворите порт 8094. Питајте „Покажи ми пример HTTP окидача за Azure функцију у Python-у.“ Проверите да ли се захтев прво прослеђује агенту за учење ради документације, а затим агенту за програмирање ради исечка кода. Прегледајте генерисани код пре него што га сами покренете.

> **Напомена о агенту за препоруку задатака.** `task-recommendation-agent.py` потребан је
> `GITHUB_PERSONAL_ACCESS_TOKEN` у вашем `.env` (направите га на
> <https://github.com/settings/personal-access-tokens/new>). Он чита недавне
> GitHub комите и отворене проблеме у спремишту које наведете. Користите краткотрајни токен са прецизно дефинисаним дозволама
> које омогућавају само читање **Contents** и **Issues** само за жељена спремишта.
> Агент прослеђује токен преко Foundry-ја до GitHub-а. Немојте да га налепите у DevUI.

Да бисте упоредили ове агенте који се извршавају у процесу са верзионисаним ресурсом у Foundry-ју, пређите на примере за [сачуваног prompt агента и Microsoft Copilot harness-а](./saved-agents/README.md). Да бисте омогућили кориснику да разговара са агентом уместо да куца, погледајте [лекцију 11: гласовни агенти](../lesson-11-voice-agents/README.md).

## Ресурси

- [Преглед услуге Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt агенти у услузи Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Коришћење Microsoft Copilot harness-а са prompt агентима (преглед)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Најава Microsoft Copilot harness-а и отпорност хостованих агената](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Агенти у Copilot Studio-ју засновани на Microsoft Copilot harness-у](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Поређење декларативних агената и агената са прилагођеним механизмом за Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Интеграција Microsoft Agent Framework-а са услугом Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Контрола приступа заснована на улогама у Microsoft Foundry-ју](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Изјава о одрицању одговорности**:
Овај документ је преведен коришћењем услуге за аутоматски превод [Co-op Translator](https://github.com/Azure/co-op-translator). Иако тежимо тачности, имајте у виду да аутоматски преводи могу садржати грешке или нетачности. Оригинални документ на његовом изворном језику треба сматрати ауторитативним извором. За критичне информације препоручује се професионални људски превод. Нисмо одговорни за било каква неспоразума или погрешна тумачења која произилазе из коришћења овог превода.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->