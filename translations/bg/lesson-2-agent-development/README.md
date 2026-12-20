# Разработка на агенти — урок 2

В урок 1 свързахте въпросите при въвеждането на нови служители с инструменти. Тук ще конфигурирате първия си локален агент, ще проверите отговор в справочника на служителите и ще видите как координаторът препраща заявка към специализиран агент.

## Инструменти и инструкции за настройка

### Microsoft Foundry

Примерите се изпълняват във вашия Python процес и използват [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) за изводи на модела и хоствани инструменти. Отварянето на DevUI на агентите не разгръща агент. Изпращането на съобщения и съхраняването на файлове може да доведе до такси.

### Модели на OpenAI

Примерите с код за агенти в този курс са конфигурирани да използват модели на OpenAI чрез [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Следвайте инструкциите в [Настройване на ресурсите в Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) за разгръщане на `gpt-5.1` за чат. За заявки за програмиране разположете също `gpt-5-codex` в същия проект. Запишете имената на **разгръщанията**, които не е задължително да съвпадат с имената на моделите.

### Microsoft Agent Framework

Както споменахме по-рано, ще използваме [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) както за създаване, така и за оркестриране на нашите AI агенти.

От корена на хранилището създайте виртуална среда с **Python 3.12 или по-нова версия** и я активирайте. След това инсталирайте фиксираните версии на пакетите за курса:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Удостоверяване в Azure

Агентите се удостоверяват в Microsoft Foundry с помощта на идентификационните данни от Azure CLI
(`AzureCliCredential`), затова трябва да влезете, преди да изпълните пример:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Уверете се, че на вашия акаунт е зададена ролята **Foundry User** в проекта Foundry, за да може да създава
и тества агенти. По-рано тази роля се наричаше **Azure AI User**; ; нейният идентификатор и основните
разрешения не са променени. Вижте [Контрол на достъпа въз основа на роли в Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ако порталът все още показва старото име по време на постепенното преименуване.

### Настройване на променливите в .env

За да изпълните примерите с код в този курс, ще трябва да създадете `.env` файл в основната директория на този проект. 

За по-лесно можете да копирате предоставения `.env.example` файл:

```bash
cp .env.example .env
``` 

Попълнете тези настройки за разгръщане:

| Променлива | Какво представлява | Къде да я намерите |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Крайна точка на проекта ви във Foundry, **проекта** завършваща на `/api/projects/<project>` | Портал Foundry → вашият проект → **Общ преглед** → *Крайни точки* |
| `FOUNDRY_MODEL` | Името на разгръщането на модела, на който работят агентите ви (например `gpt-5.1`) | Портал Foundry → **Модели + крайни точки** |
| `FOUNDRY_CODING_MODEL` | Разгръщане, използвано за програмиране (по подразбиране е `gpt-5-codex`) | Същият проект → **Модели + крайни точки** |

### Създаване на векторното хранилище за служители

Агентът за служители, работният процес за предаване и търсенето в урок 3 използват директория на служителите, съхранена във
векторно хранилище на **Microsoft Foundry**. Създайте го веднъж и копирайте отпечатания от него идентификатор във вашия `.env`
като `VECTOR_STORE_ID` (изпълните от корена на хранилището, за да зареди вашия `.env`):

```bash
python setup_vector_store.py
```

И двата метода за настройка качват един и същ [`data/employees.md`](../data/employees.md) в ново хранилище; изпълнете само единия. Ако използвате собствен акаунт за съхранение, проверете [разрешенията за търсене във файлове](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), включително **Storage Blob Data Contributor** за качване.

### Изпълнение на пример

Всеки агент работи със собствен локален DevUI. Например:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Отворете `http://localhost:8090`. Ако DevUI поиска токен за bearer удостоверяване, поставете **локалния токен на DevUI** от терминала, а не вашите идентификационни данни за Azure или GitHub. Опитайте „Кой е ръководителят на екипа по AI инженерство?“ и проверете отговора спрямо [`data/employees.md`](../data/employees.md). Спрете сървъра с Ctrl+C. Използвайте повторно векторното хранилище за урок 3; след като завършите курса, премахнете го и качения файл от проекта.

## Агентите в този урок

Всеки пример е самостоятелен агент, създаден с Microsoft Agent Framework. Заедно те
изпълняват сценариите, които проектирахте в [урок 1](../lesson-1-agent-design/README.md):

| Пример | Сценарий от урок 1 | Използван инструмент | Порт |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Сценарий 1 — Търсене на служители | Хостван във Foundry **търсене във файлове** във векторно хранилище | 8090 |
| `task-recommendation-agent.py` | Сценарий 2 — Препоръка на задача | **GitHub MCP** сървър (хостван MCP инструмент) | 8095 |
| `azure-learning-agent.py` | Сценарий 3 — Помощник за код (проучване) | **Microsoft Learn MCP** сървър (хостван MCP инструмент) | 8092 |
| `coding-agent.py` | Сценарий 3 — Помощник за код (код) | Директно използване на модел за програмиране; без инструмент Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Поддържащ агент | Learn MCP + разсъждение | 8091 |
| `agent-orchestration.py` | Насочва въпроси за хора, обучение и програмиране (не извиква GitHub) | Многоагентна **оркестрация** с предаване | 8094 |

За да изпробвате предаване, стартирайте `python lesson-2-agent-development/agent-orchestration.py` и отворете порт 8094. Попитайте „Покажи ми пример на Python за функция на Azure, задействана чрез HTTP.“ Проверете дали триажът предава заявката на агента за обучение за документация, а след това на агента за програмиране за примерен фрагмент. Прегледайте генерирания код, преди да го изпълните сами.

> **Забележка за агента за препоръка на задачи.** `task-recommendation-agent.py` е необходим
> `GITHUB_PERSONAL_ACCESS_TOKEN` във вашия `.env` (създайте такъв на адрес
> <https://github.com/settings/personal-access-tokens/new>). Той чете скорошните
> комити в GitHub и отворените проблеми в посоченото от вас хранилище. Използвайте краткотраен токен с ограничени права
> само за четене за **съдържание** и **проблеми** само за желаните хранилища.
> Агентът препраща токена през Foundry към GitHub. Не го поставяйте в DevUI.

За да сравните тези агенти, изпълнявани в процеса, с версиониран ресурс във Foundry, продължете към примерите за [агент със запазена подкана и Microsoft Copilot harness](./saved-agents/README.md). За да може потребител да разговаря с агент, вместо да пише, вижте [урок 11: гласови агенти](../lesson-11-voice-agents/README.md).

## Ресурси

- [Общ преглед на Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Агенти с подкани в Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Използване на Microsoft Copilot harness с агенти с подкани (предварителна версия)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Съобщение за Microsoft Copilot harness и устойчивостта на хостваните агенти](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Агенти, задвижвани от Microsoft Copilot harness в Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Сравнение на декларативни агенти и агенти с персонализирана машина за Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Интеграция на Microsoft Agent Framework с Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Контрол на достъпа въз основа на роли в Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от отговорност**:
Този документ е преведен с помощта на AI преводачески услуга [Co-op Translator](https://github.com/Azure/co-op-translator). Въпреки че се стремим към точност, моля имайте предвид, че автоматизираните преводи могат да съдържат грешки или неточности. Оригиналният документ на неговия роден език трябва да се счита за авторитетен източник. За критична информация се препоръчва професионален човешки превод. Ние не носим отговорност за каквито и да е недоразумения или неправилни тълкувания, произтичащи от използването на този превод.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->