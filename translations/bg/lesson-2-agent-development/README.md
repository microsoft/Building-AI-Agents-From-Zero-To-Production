# Урок 2 Разработка на агенти

В Урок 1 съпоставихте въпросите при въвеждане на нови служители с инструментите. Тук ще конфигурирате първия си локален агент, ще проверите отговор спрямо служебния указател и ще видите как координаторът предава заявка на специалист.

## Инструменти и инструкции за настройка

### Microsoft Foundry

Примерите се изпълняват във вашия процес на Python и използват [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) за инференция на модели и хоствани инструменти. Отварянето на техния DevUI не внедрява агент. Изпращането на съобщения и съхраняването на файлове може да доведе до такси.

### OpenAI модели

Примерите с код за агенти в този курс са настроени да използват модели на OpenAI чрез [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Следвайте [Настройте ресурсите на Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) за да разположите `gpt-5.1` за чат. За заявки за програмиране разположете също `gpt-5-codex` в същия проект. Запишете **имената на внедряванията**, които не е задължително да съвпадат с имената на моделите.

### Microsoft Agent Framework

Както беше споменато по-рано, ще използваме [Microsoft Agent Framework](https://github.com/microsoft/agent-framework), за да създаваме и оркестрираме нашите AI агенти.

От корена на хранилището създайте виртуална среда с **Python 3.12 или по-нова версия** и я активирайте. След това инсталирайте пакетите за курса с фиксирани версии:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Аутентикация в Azure

Агентите се аутентикират в Microsoft Foundry с вашите Azure CLI идентификационни данни
(`AzureCliCredential`), затова е необходимо да влезете в системата преди да стартирате някой примерен код:

```bash
az login
# Ако имате повече от един абонамент, изберете този с вашия Foundry проект:
az account set --subscription "<your-subscription-id>"
```

Уверете се, че акаунтът ви има **Foundry User** роля в проекта Foundry, за да може да изгражда
и тества агенти. Преди тази роля се наричаше **Azure AI User**; идентификаторът на ролята и основните ѝ
разрешения остават непроменени. Вижте [Контрол на достъпа на Foundry въз основа на роли](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ако порталът все още показва старото име по време на внедряването на промяната на името.

### Настройка на променливи в .env

За да стартирате примерните кодове от курса, трябва да създадете файл `.env` в главната директория на този проект.

За да улесните това, можете да копирате предоставения `.env.example` файл:

```bash
cp .env.example .env
``` 

Попълнете тези настройки за внедряване:

| Променлива | Какво представлява | Къде да го намерите |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Вашият Foundry **проект** крайна точка, завършваща на `/api/projects/<project>` | Порталът на Foundry → вашият проект → **Общ преглед** → *Крайни точки* |
| `FOUNDRY_MODEL` | Името на внедряването на модела, на който работят вашите агенти (например `gpt-5.1`) | Порталът на Foundry → **Модели + крайни точки** |
| `FOUNDRY_CODING_MODEL` | Внедряване, използвано за програмиране (по подразбиране е `gpt-5-codex`) | Същият проект → **Модели + крайни точки** |

### Създаване на векторно хранилище за служителите

Агентът за служители, работният процес за предаване и Урок 3 търсят в директория със служители, съхранявана в платформата
Microsoft Foundry **за векторно съхранение**. Създайте го веднъж и копирайте отпечатания от него идентификатор във вашия `.env`
като `VECTOR_STORE_ID` (изпълнете от корена на хранилището, за да използва вашия `.env`):

```bash
python setup_vector_store.py
```

И двата начина за настройка качват един и същ [`data/employees.md`](../data/employees.md) в ново хранилище; изпълнете само единия. Ако използвате собствен акаунт за съхранение, проверете [разрешенията за търсене на файлове](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), включително **Storage Blob Data Contributor** за качване.

### Стартиране на пример

Всеки агент стартира собствен локален DevUI. Например:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Отворете `http://localhost:8090`. Ако DevUI поиска bearer token, поставете **локалния токен на DevUI** от терминала, а не вашите идентификационни данни за Azure или GitHub. Опитайте „Кой ръководи екипа по AI инженерство?“ и проверете отговора спрямо [`data/employees.md`](../data/employees.md). Спрете сървъра с Ctrl+C. Използвайте повторно векторното хранилище за Урок 3; премахнете го и качения файл от проекта, когато завършите курса.

## Агентите в този урок

Всеки пример е самостоятелен агент, създаден с Microsoft Agent Framework. Заедно те
реализират сценариите, които проектирахте в [Урок 1](../lesson-1-agent-design/README.md):

| Пример | Сценарий от урок 1 | Използван инструмент | Порт |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Сценарий 1 — Търсене на служители | хоствано във Foundry **търсене във файлове** във векторно хранилище | 8090 |
| `task-recommendation-agent.py` | Сценарий 2 — Препоръка на задачи | **GitHub MCP** сървър (хостван MCP инструмент) | 8095 |
| `azure-learning-agent.py` | Сценарий 3 — Асистент за програмиране (проучване) | **Microsoft Learn MCP** сървър (хостван MCP инструмент) | 8092 |
| `coding-agent.py` | Сценарий 3 — Асистент за програмиране (програмиране) | Директно използване на модел за програмиране; без инструмент Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Поддържащ агент | Learn MCP + разсъждение | 8091 |
| `agent-orchestration.py` | Насочва въпроси за хора, обучение и програмиране (не извиква GitHub) | Многоагентна **координация на** предаването | 8094 |

За да изпробвате прехвърляне, стартирайте `python lesson-2-agent-development/agent-orchestration.py` и отворете порт 8094. Попитайте „Покажи ми пример на Python за Azure Function, задействана от HTTP заявка.“ Потърсете как триажът прехвърля задачата към агента за обучение за документация, а след това към агента за програмиране за откъс от код. Прегледайте генерирания код, преди сами да го изпълните.

> **Бележка относно агента за препоръки на задачи.** `task-recommendation-agent.py` има нужда от
> `GITHUB_PERSONAL_ACCESS_TOKEN` във вашия `.env` (създайте такъв на
> <https://github.com/settings/personal-access-tokens/new>). Той чете скорошните
> комити в GitHub и отворени проблеми в посоченото от вас хранилище. Използвайте фино настроен, краткотраен
> токен с достъп само за четене до **Contents** и **Issues** с достъп само до желаните хранилища.
> Агентът препраща токена през Foundry към GitHub. Не го поставяйте в DevUI.

За да сравните тези агенти, изпълнявани в процеса, с ресурс с версии във Foundry, продължете към [примерите за агент със запазена подкана и тестова рамка на Microsoft Copilot](./saved-agents/README.md). За да позволите на потребителя да разговаря с агент, вместо да пише, вижте [Урок 11: гласови агенти](../lesson-11-voice-agents/README.md).

## Ресурси

- [Общ преглед на Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Агенти с подкани във Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Използване на Microsoft Copilot harness с агенти с подкани (предварителен преглед)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Съобщение за Microsoft Copilot harness и устойчивост на хоствани агенти](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Агенти, задвижвани от Microsoft Copilot harness в Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Сравнение на декларативни агенти и агенти с персонализиран енджин за Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Интеграция на Microsoft Agent Framework с Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Контрол на достъпа въз основа на роли в Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от отговорност**:
Този документ е преведен с помощта на AI преводачески услуга [Co-op Translator](https://github.com/Azure/co-op-translator). Въпреки че се стремим към точност, моля имайте предвид, че автоматизираните преводи могат да съдържат грешки или неточности. Оригиналният документ на неговия роден език трябва да се счита за авторитетен източник. За критична информация се препоръчва професионален човешки превод. Ние не носим отговорност за каквито и да е недоразумения или неправилни тълкувания, произтичащи от използването на този превод.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->