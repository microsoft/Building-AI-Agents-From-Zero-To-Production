# Изграждане на AI агенти от нулата до продукционна среда

![Изграждане на AI агенти от нулата до продукционна среда](../../translated_images/bg/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Поддръжка на множество езици

#### Преводи, поддържани от [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Арабски](../ar/README.md) | [Бенгалски](../bn/README.md) | [Български](./README.md) | [Бирмански (Мианмар)](../my/README.md) | [Китайски (Опростен)](../zh-CN/README.md) | [Китайски (Традиционен, Хонконг)](../zh-HK/README.md) | [Китайски (Традиционен, Макао)](../zh-MO/README.md) | [Китайски (Традиционен, Тайван)](../zh-TW/README.md) | [Хърватски](../hr/README.md) | [Чешки](../cs/README.md) | [Датски](../da/README.md) | [Нидерландски](../nl/README.md) | [Естонски](../et/README.md) | [Фински](../fi/README.md) | [Френски](../fr/README.md) | [Немски](../de/README.md) | [Гръцки](../el/README.md) | [Иврит](../he/README.md) | [Хинди](../hi/README.md) | [Унгарски](../hu/README.md) | [Индонезийски](../id/README.md) | [Италиански](../it/README.md) | [Японски](../ja/README.md) | [Каннада](../kn/README.md) | [Кхмерски](../km/README.md) | [Корейски](../ko/README.md) | [Литовски](../lt/README.md) | [Малайски](../ms/README.md) | [Малаялам](../ml/README.md) | [Маратхи](../mr/README.md) | [Непалски](../ne/README.md) | [Нигерийски пиджин](../pcm/README.md) | [Норвежки](../no/README.md) | [Персийски (Фарси)](../fa/README.md) | [Полски](../pl/README.md) | [Португалски (Бразилия)](../pt-BR/README.md) | [Португалски (Португалия)](../pt-PT/README.md) | [Пенджабски (Гурмукхи)](../pa/README.md) | [Румънски](../ro/README.md) | [Руски](../ru/README.md) | [Сръбски (Кирилица)](../sr/README.md) | [Словашки](../sk/README.md) | [Словенски](../sl/README.md) | [Испански](../es/README.md) | [Суахили](../sw/README.md) | [Шведски](../sv/README.md) | [Тагалог (Филипински)](../tl/README.md) | [Тамилски](../ta/README.md) | [Телугу](../te/README.md) | [Тайски](../th/README.md) | [Турски](../tr/README.md) | [Украински](../uk/README.md) | [Урду](../ur/README.md) | [Виетнамски](../vi/README.md)

> **Предпочитате да клонирате локално?**
>
> Това хранилище включва преводи на над 50 езика, което значително увеличава размера за изтегляне. За да клонирате без преводите, използвайте частично извличане:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> Така ще получите всичко необходимо, за да завършите курса, като изтеглянето ще бъде значително по-бързо.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Курс, който ви учи на основите на жизнения цикъл на разработване на AI агенти

[![Лиценз в GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Сътрудници в GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Проблеми в GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Заявки за сливане в GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Приемаме заявки за сливане](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord на Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 Първи стъпки

Този курс включва уроци, посветени на основите на изграждането и внедряването на AI агенти.

Всеки урок надгражда предходния, затова препоръчваме да започнете отначало и да преминете през целия курс.

Ако искате да научите повече за темите, свързани с AI агентите, разгледайте [Курс за начинаещи: AI агенти](https://aka.ms/ai-agents-beginners).

### Запознайте се с други курсисти и получете отговори на въпросите си

Ако срещнете затруднение или имате въпроси за изграждането на AI агенти, присъединете се към специалния ни Discord канал в [Discord на Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### Какво ви е необходимо

Уроци 1 и 5 са съсредоточени върху решенията за проектиране и продукционна среда. Останалите уроци включват изпълними примери. Можете да [създадете разклонение на това хранилище](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) и да направите свое собствено копие.

В момента в този курс се използват следните инструменти:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — проект с внедрен модел от серията **GPT-5** модел (например `gpt-5.1`). Не **използвайте** моделите GPT-4o, чиято поддръжка е прекратена, нито / GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — влезте с `az login` преди да изпълните който и да е пример
- **Python 3.12 или по-нова версия**

Преди да започнете, уверете се, че имате достъп до тези услуги.

**Жизнен цикъл на моделите:** Моделите на Foundry се извеждат от употреба по обявен график. Към 10 декември 2026 г. Microsoft Learn посочва, че моделът на `gpt-5-codex` (агента за програмиране) ще бъде изведен от употреба на **17 март 2027 г.** и `gpt-5.1` на **13 юли 2027 г.**; По-новите модели GPT-5 и GPT-6 са общодостъпни. Повечето примери с текстови агенти четат името на внедряването от променлива на средата, например `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` или `MODEL_DEPLOYMENT`; някои изискват тази променлива, а други задават стойност по подразбиране. За да преминете към по-нов модел, внедрете го и променете променливата в примера или запазената конфигурация на агента. Няколко манифеста задават модела директно, включително този за урок 8: `azure.yaml`. Преди да започнете, проверете [графика за извеждане на моделите от употреба](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) . Ежеседмична CI проверка предупреждава, когато посочен в курса модел наближава извеждането си от употреба.

### Разработка в контейнер

Конфигурацията на [devcontainer](../../.devcontainer/devcontainer.json) използва публичния образ
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` и предоставя Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI, както и разширения за Python и Bicep
за VS Code. Работи и в GitHub Codespaces. Префиксът `3-` фиксира основната версия на
образа; `3.12` фиксира версията на Python към тази, използвана от CI на курса.
За настройване на контейнера не са необходими частен регистър или влизане в Azure.

1. За локална разработка инсталирайте Docker Desktop (или друга среда за изпълнение, съвместима с Docker,) и разширението за VS Code **Dev Containers** , след което стартирайте Docker.
2. Отворете това хранилище във VS Code и изпълнете командата **Dev Containers: Reopen in Container** от палитрата с команди или създайте Codespace за хранилището.
3. Изчакайте настройката да инсталира изискванията за Python в основната директория в `/home/vscode/.venvs/course`, избран автоматично за Python и новите терминали. Не активирайте виртуална среда, създадена в хост операционната ви система.
4. Създайте в основната директория файл `.env` от [`.env.example`](../../.env.example), като запазите всички съществуващи стойности, и попълнете настройките за проекта и модела в Microsoft Foundry.
5. Влезте в профила си от терминала на контейнера с `az login --use-device-code`. За уроците по внедряване изпълнете и `azd auth login --use-device-code`.

Следвайте инструкциите в урока, за да изпълните примерите. Портовете на DevUI **8090-8096**, , портът на A2A
сървъра **9000**, и портовете на ChatKit **3000** и **8001** се препращат автоматично.
По време на настройването на контейнера не се стартират агенти и не се създават ресурси в Azure.

Урок 4 изисква допълнителни зависимости за бекенда, хоствания агент и фронтенда. Следвайте неговите
[инструкции за настройване](./lesson-4-agentdeployment/README.md), като използвате отделни
виртуални среди за компонентите на Python, така че всеки от тях да използва собствените си изисквания.
Инсталирайте пакетите за фронтенда с `npm ci`
от неговата директория.

Python 3.12 в контейнера за разработка може да изпълнява примерите от курса и ChatKit. За
самата хоствана среда за изпълнение използвайте неговия Dockerfile за Python 3.13 или `azd` изходния код
на урока за внедряване; и двата независимо от контейнера за разработка избират средата за изпълнение.

Когато използвате GitHub Codespaces през браузъра, стартирайте фронтенда от съответната директория
като изрично разрешите препратеното му име на хост, изпълнявайки
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Контейнерът има достъп до Docker демона на хоста, за да изгражда образи за урок 4. Отваряйте в него само
надеждни хранилища, тъй като достъпът до Docker предоставя контрол над демона на хоста.
Удостоверенията за Azure не се монтират от хоста; след като изградите контейнера отново, влезте
в профила си отново. Съществуващите файлове `.env` никога не се презаписват при настройването на контейнера.

> **💰 Разходи и почистване.** Практическите уроци създават реални ресурси в Azure — проект в Microsoft Foundry,
> внедряване на модел, векторно хранилище и (в уроци 4–6 —) хоствани агенти и кутии с инструменти.
> Те могат да генерират разходи, докато съществуват. Когато приключите с даден урок — или с курса — изтрийте
> ресурсите, от които вече нямате нужда. Най-лесно е да поставите всичко в специална група ресурси
> и да изтриете цялата група, когато приключите:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Можете също да изтриете отделни агенти, векторни хранилища и кутии с инструменти от портала на Foundry.

> **Бележка за моделите.** В този курс всички модели се предоставят чрез **Microsoft Foundry**. Той **не**
> използва *GitHub Models,*, чиято поддръжка беше прекратена на **30 юли 2026 г.** — Microsoft Foundry е
> официалният начин за миграция. Ако имате стар код, който използва GitHub Models, насочете го към внедряване на модел в Foundry
> вместо това.

Започнете с [Избор на тип агент](./lesson-1-agent-design/README.md#choosing-an-agent-type)
за сравнение на агентите с подкани и хостваните агенти във Foundry, средата за изпълнение Microsoft Copilot **(в предварителен преглед)** в
Foundry и агентите на Microsoft 365 Copilot. Логиката на Developer Onboarding Agent остава
във вашия код, а Foundry управлява хостването му в продукционна среда.

За да видите разликата в кода, изпълнете лабораторното упражнение за [запазен агент с подкани и управлявана среда](./lesson-2-agent-development/saved-agents/README.md). Агентът с подкани по подразбиране връща списък за въвеждане в работата. Примерът с управлявана среда го запазва в работно пространство за разговори и го прочита при следващия ход. Използвайте [урок 4](./lesson-4-agentdeployment/README.md) вместо това, когато искате Foundry да изпълнява ваш собствен процес на Python. Проверете [таблицата за наличност на Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) преди да изберете модел, инструмент или среда за изпълнение в предварителен преглед.

## 🗃️ Уроци

| **Урок**         | **Описание**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Проектиране на агенти](./lesson-1-agent-design/README.md)       | Представяне на нашия пример за употреба „Developer Onboarding“ и на начина за проектиране на ефективни агенти  |
| [Разработване на агенти](./lesson-2-agent-development/README.md)  | С помощта на Microsoft Agent Framework (MAF)изградете набор от специализирани агенти, които помагат на новите разработчици да започнат работа.       |
| [Оценяване на агенти](./lesson-3-agent-evals/README.md)  | С помощта на Microsoft Foundry разберете колко добре се представят нашите AI агенти и как да ги подобрите. |
| [Внедряване на агенти](./lesson-4-agentdeployment/README.md)   | С помощта на хоствани агенти в Microsoft Foundry и OpenAI ChatKit вижте как да внедрите AI агент в продукционна среда.       |
| [Хоствани агенти в продукционна среда](./lesson-5-hosted-agents-production/README.md)   | Подгответе хостван агент за корпоративна продукционна среда: хоствани агенти срещу хостове на възможности, собствено хранилище, памет и управление.       |
| [Набор инструменти на Microsoft](./lesson-6-toolbox/README.md)   | Дефинирайте инструментите веднъж и управлявайте ги централизирано: създайте набор от инструменти, използвайте го от агент чрез една крайна точка на MCP и управлявайте безопасно версиите на инструментите.       |
| [Многоагентни системи и A2A](./lesson-7-multi-agent-a2a/README.md)   | Комбинирайте агенти като мрежови услуги: предоставете агент чрез отворения протокол Agent-to-Agent (A2A) и използвайте отдалечен агент като равноправен участник.       |
| [Хоствани агенти във ваш собствен AKS (Предварителен преглед)](./lesson-8-hosted-agents-on-aks/README.md)   | Изпълнете хостван агент в клъстер на Kubernetes, който управлявате: използвайте собствен AKS, споделения оперативен модел, предварителна проверка на клъстера и инструкции за внедряване.       |
| [Оптимизатор на агенти (Предварителен преглед)](./lesson-9-agent-optimizer/README.md)   | Подобрете агент чрез цикъл, ръководен от оценяване: оценете базовата версия, оставете оптимизатора на агенти да предложи кандидати, след което прегледайте и приложете най-добрия.       |
| [Рутини (Предварителен преглед)](./lesson-10-routines/README.md)   | Изпълнявайте агент по график или в отговор на събитие, преглеждайте хронологията на изпълненията и изтривайте рутините, за да спрете изразходването на токени.       |
| [Гласови агенти](./lesson-11-voice-agents/README.md)   | Дайте глас на агент: създайте управляван гласов агент, разговаряйте с него от Python без микрофон и разгледайте потока от събития, закъснението и сигурността.       |
| [Наблюдение в продукционна среда](./lesson-12-production-monitoring/README.md)   | Управлявайте агент след пускането му: изпращайте следи към Application Insights, правете заявки към тях с KQL и оценявайте трафика в реално време чрез непрекъснато оценяване (предварителен преглед).       |
| [CI/CD за агенти](./lesson-13-agent-cicd/README.md)   | Не допускайте регресии при агентите: изпълнявайте оценки и бързи тестове в GitHub Actions и популяризирайте тествана версия до продукционна среда.       |
| [Памет и умения (Предварителен преглед)](./lesson-14-memory-and-skills/README.md)   | Осигурете на агент дългосрочна памет между разговорите и пакетирайте повторно използваеми умения с версии, които прикачвате към агентите.       |


## Проверка на примерите

Процесът за [валидиране на курса](../../.github/workflows/smoke-test-hosted-agent.yml) се изпълнява при заявки за изтегляне, изпращания на промени към `main`, както и всяка седмица. Седмичното изпълнение открива промени извън това хранилище, включително зависимости, нови версии на разширенията azd или Foundry и променена документация. Тези задачи се нуждаят от мрежов достъп за инсталиране на пакети, но **не изискват акаунт в Azure, внедряване на модел, PAT или реален `.env`**.

| Проверка | Възпроизвеждане локално |
| --- | --- |
| Поведение на примерите на Python и съвместимост на SDK | Използвайте **отделна виртуална среда** в основната директория на хранилището (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, в съответствие с изпълнителната им среда), а `lesson-4-agentdeployment/chatkit-server` (3.12). Във всяка от тях изпълнете `python -m pip install -r requirements.txt`, `python -m pip check`, след това `python -m unittest discover -v -s tests`. |
| Контейнер за разработка | CI изгражда пълната `.devcontainer` конфигурация, включително нейните функции и `postCreateCommand`, след което изпълнява `python -m pip check` и набора от тестове в основната директория като `vscode` във виртуалната среда на курса. За да възпроизведете проверките, изградете отново контейнера за разработка във VS Code или Codespaces и ги изпълнете в неговия терминал. Договорните тестове на хранилището също изискват версията на Python да съответства на матрицата на CI за курса. |
| Договори на хранилището | Част от основния набор от тестове (`tests/test_repository_contracts.py`). Тестът се проваля, когато дефиниция на azd сочи към липсваща входна точка, Dockerfile или папка на проект, използва недокументирана променлива или има набор от тестове, който CI не изпълнява. Освен това сканира изходния код за остарели модели, наследени клиенти и реални идентификатори или тайни. |
| Фронтенд на ChatKit | От `lesson-4-agentdeployment/chatkit-server/frontend`, изпълнете `npm ci` и `npm run build` с Node.js 22. |
| Пакетиране за внедряване | CI компилира незадължителния Bicep на регистъра, изгражда Docker образите за агента от Урок 4 (хостван) и Урок 8 (AKS) с фиксираните им изисквания и проверява `/readiness` при всяко изпълнение. Изпълнява `azd ai agent doctor --local-only` с непосочваща към маршрутизируем адрес тестова крайна точка при всяко `azure.yaml` в курса (хостваната, управлявана тестова среда и [хостваната в AKS](./lesson-8-hosted-agents-on-aks/README.md) днес). Заявките за изтегляне използват фиксирани версии на azd и разширенията (`.github/azd-extensions.txt`); седмичното изпълнение също инсталира най-новите версии с `azd ext install microsoft.foundry`. Агент не се внедрява. |
| Синтаксис на работния поток | CI изпълнява actionlint върху работния поток на курса и шаблоните за внедряване и оценяване от Урок 13. Локално изпълнете `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Документирани команди azd | `python .github/scripts/check_azd_docs.py` проверява примери в Markdown и блокове на GitHub Actions `run:` , като не успява, ако дадена `azd` команда, подкоманда или флаг липсва в инсталирания CLI. Изпълнете го след инсталирането на разширенията, посочени в `.github/azd-extensions.txt`; влизане в системата не е необходимо. |
| Жизнен цикъл на моделите | При седмичното изпълнение `python .github/scripts/check_model_lifecycle.py` сравнява всеки модел, споменат в изходния код, с [графика за извеждане на модели от употреба в Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Извежда предупреждение 180 дни преди извеждането от употреба и се проваля 60 дни преди него. |
| Документация и синтаксис | CI компилира проследяваните Python файлове и проверява локалните пътища, котвите и публичните връзки в Markdown изходния код. Генерираните преводи не се редактират. |

**Какво изисква Azure:** локалните проверки не могат да установят дали даден модел е наличен във вашия регион, дали дадена самоличност може да чете данните ви или дали агентът дава полезен отговор. За да изпълните бърз тест на **съществуващо** внедряване, изпълнете **Валидиране на курса Foundry → Изпълнение на работния поток** в `main`. Изберете `hosted`, `prompt`, или `harness` и посочете съответното име на агента. Тестовият/набор проверява запазената среда за изпълнение, изпраща подкана през крайната точка Responses, ограничена до агента, изисква завършен непразен текстов отговор и изтрива разговора. Проверката за хоствана среда използва [бързите тестови случаи от Урок 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Нито една от задачите не внедрява агент.

Конфигурирайте променливата на хранилището `FOUNDRY_PROJECT_ENDPOINT`, а тайните `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` и `AZURE_SUBSCRIPTION_ID` за [федеративна чрез OIDC самоличност в GitHub](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) с достъп от типа **Потребител на Foundry** до тестовия проект. Извикванията на модели и инструменти може да доведат до такси. Използвайте [Урок 3](./lesson-3-agent-evals/README.md) за оценка на качеството; успешният бърз тест не е оценка на качеството.

## 🎒 Други курсове

Екипът ни създава и други курсове! Разгледайте:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j за начинаещи](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js за начинаещи](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain за начинаещи](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Агенти
[![AZD за начинаещи](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI за начинаещи](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP за начинаещи](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI агенти за начинаещи](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Поредица за генеративен AI
[![Генеративен AI за начинаещи](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Генеративен AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Генеративен AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Генеративен AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Основи на обучението
[![Машинно обучение за начинаещи](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Наука за данните за начинаещи](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI за начинаещи](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Киберсигурност за начинаещи](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Уеб разработка за начинаещи](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT за начинаещи](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Разработка за XR за начинаещи](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Поредица за Copilot
[![Copilot за програмиране с помощта на AI](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot за C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Приключение с Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Принос към проекта

Приветстваме приноси и предложения за този проект. За повечето приноси е необходимо да се съгласите с
Споразумение за лиценз за принос (CLA) с което декларирате, че имате право да предоставите и действително предоставяте
правата за използване на вашия принос. За подробности посетете <https://cla.opensource.microsoft.com>.

Когато изпратите заявка за изтегляне, бот за CLA автоматично ще определи дали трябва да предоставите
CLA и ще маркира съответно заявката за изтегляне (например чрез проверка на състоянието или коментар). Просто следвайте инструкциите
на бота. Ще трябва да направите това само веднъж за всички хранилища, които използват нашия CLA.

Този проект е приел [Кодекса за поведение при разработка на софтуер с отворен код на Microsoft](https://opensource.microsoft.com/codeofconduct/).
За повече информация вижте [често задаваните въпроси за Кодекса за поведение](https://opensource.microsoft.com/codeofconduct/faq/) или
се свържете с [opencode@microsoft.com](mailto:opencode@microsoft.com) при допълнителни въпроси или коментари.

## Търговски марки

Този проект може да съдържа търговски марки или лога на проекти, продукти или услуги. Разрешеното използване на
търговски марки или лога на Microsoft подлежи на и трябва да спазва
[Насоките на Microsoft за търговски марки и бранд](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Използването на търговски марки или лога на Microsoft в модифицирани версии на този проект не трябва да води до объркване или да внушава спонсорство от Microsoft.
Всяко използване на търговски марки или лога на трети страни подлежи на правилата на съответните трети страни.

## Получаване на помощ

Ако срещнете затруднения или имате въпроси относно създаването на AI приложения, присъединете се към:

[Discord на Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

Ако имате отзиви за продукта или срещнете грешки при създаването, посетете:

[![Форум за разработчици на Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Отказ от отговорност**:
Този документ е преведен с помощта на AI преводачески услуга [Co-op Translator](https://github.com/Azure/co-op-translator). Въпреки че се стремим към точност, моля имайте предвид, че автоматизираните преводи могат да съдържат грешки или неточности. Оригиналният документ на неговия роден език трябва да се счита за авторитетен източник. За критична информация се препоръчва професионален човешки превод. Ние не носим отговорност за каквито и да е недоразумения или неправилни тълкувания, произтичащи от използването на този превод.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->