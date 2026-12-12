# Изпълнете същата задача за въвеждане с два Foundry runtime-а за подкани

Един [запазен агент с подкана](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) има име и версия във вашия проект във Foundry. Foundry изпълнява инструкциите му. Това се различава от пример в DevUI от Урок 2, където Python оркестрира извикванията на модела, както и от [хостван агент от Урок 4](../../lesson-4-agentdeployment/README.md), при който Foundry изпълнява **вашия код**.

| Изпробвайте това | Какво да наблюдавате |
| --- | --- |
| [Среда за изпълнение на подкани по подразбиране](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Версиониран агент отговаря на въпрос от контролен списък. Не са нужни контейнер, персонализирана оркестрация или инструменти за harness. |
| [Среда за оркестрация Microsoft Copilot (предварителна версия)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Все така е агент с подкана. Той може да запише контролния списък в управляваното си работно пространство и да го прочете при следващия ход. Не са нужни Docker образ или локален harness. |

## 1. Създайте агент с подкана по подразбиране

Инсталирайте [зависимостите от основната директория](../../../../requirements.txt), влезте с `az login`, и копирайте [`.env.example`](../../../../.env.example) в `.env` в основната директория на хранилището. Задайте `FOUNDRY_PROJECT_ENDPOINT` и `FOUNDRY_MODEL` като ваши **проект** endpoint и **име на deployment**. Вашата самоличност трябва да има достъп **Foundry User** до този проект.

От основната директория на хранилището:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Потърсете `Created onboarding-…, version …` последвано от непразен контролен списък. Скриптът създава агент с уникално име, започва разговор, извиква Responses endpoint на агента и при излизане изтрива разговора и примерния агент. SDK `allow_preview=True` активира **клиент с обхват на агента**; ; това не активира harness на Copilot. Това извикване води до потребление на модела. Ако прекъснете процеса преди почистването, изтрийте във Foundry само отпечатания примерен агент.

## 2. Изпробвайте управлявания harness на Copilot (публична предварителна версия)

Използвайте **ново име на агент**: по време на тази предварителна версия не можете да добавяте или премахвате harness, като променяте версия на съществуващ агент. Първо проверете [поддържаните региони и модели](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . Deployment-ът трябва да поддържа reasoning и извикване на инструменти; deployment-и с ваш собствен модел не се поддържат. Тази предварителна версия няма SLA за продукционна среда.

Използвайте **съществуващ учебен проект** и deployment на модел. Инсталирайте [azd и разширенията на Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), влезте с `azd auth login`, и отворете `managed-harness` в терминал. Активирайте предварителната версия за тази обвивка:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

В Bash използвайте `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Задайте изрично средата на azd: тя е отделна от Python `.env`. Заменете запазените места по-долу със съществуващите си стойности. Ако `onboarding-checklist` вече се използва, променете `name` на услугата в `azure.yaml` на ново име преди deployment.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Проверете публикуваната версия: дефиницията ѝ трябва да има `kind: prompt`, `harness.type: microsoft_copilot_preview`, като е разрешено само четене на файлове и/записът е активиран в набора от инструменти на harness-а. Примерът не се нуждае от обвивка, достъп до уеб, подагенти или връзка към инструмент.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Потърсете файловите операции в следата на отговора, а не само твърдение, че е записан файл. В изхода на SDK те са `function_call` елементи като `create` и `view`, всеки от които е последван от `function_call_output`. Вторият ход трябва да използва **същия разговор**. Нов разговор получава отделно работно пространство и няма достъп до файла; това не е трайно хранилище на документи. В SDK кода използвайте **на агента** Responses endpoint и изрично задавайте разговор при всяка заявка. Тук не може да се използва вместо него Responses endpoint на ниво проект.

Прочитането на контролния списък като текст е различно от връщането му като файл за изтегляне. За да връщате генерирани файлове или да използвате Toolbox, на **самоличността на агента** също ѝ е необходима роля Foundry User в проекта; предоставянето ѝ само на разработчика не е достатъчно. Тази лабораторна работа не изисква нито една от тези възможности.

Когато приключите, изпълнете `azd ai agent delete` в директорията на този пример. Проверете името на целта в подкана за потвърждение; **не** изтривайте споделения проект или група ресурси. В скрипт `--no-prompt` също изисква `--force` като изрично съгласие. Вижте [Използване на harness-а на Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) за актуалните ограничения за инструменти, файлове, самоличност и предварителна версия.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от отговорност**:
Този документ е преведен с помощта на AI преводачески услуга [Co-op Translator](https://github.com/Azure/co-op-translator). Въпреки че се стремим към точност, моля имайте предвид, че автоматизираните преводи могат да съдържат грешки или неточности. Оригиналният документ на неговия роден език трябва да се счита за авторитетен източник. За критична информация се препоръчва професионален човешки превод. Ние не носим отговорност за каквито и да е недоразумения или неправилни тълкувания, произтичащи от използването на този превод.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->