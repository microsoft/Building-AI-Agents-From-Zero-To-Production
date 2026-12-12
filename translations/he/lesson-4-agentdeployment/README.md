# שיעור 4: פריסת סוכן עם Microsoft Foundry Hosted Agents ו-ChatKit

בשיעור זה מודגם כיצד לפרוס ב-Microsoft Foundry סוכן שמשתמש בכלים כסוכן מתארח, וליצור ממשק קצה מבוסס ChatKit לאינטראקציה איתו.

## ארכיטקטורה

הסוכן המתארח הוא **יחיד `DevOnboardingAgent`** (שרץ על `gpt-5.1`) ומשיב על שאלות הקשורות לקליטת מפתחים חדשים באמצעות שני כלים מתארחים: כלי **File Search** מול מאגר הווקטורים של מדריך העובדים, וכלי **Microsoft Learn MCP** . ממשק קצה ב-React ו-ChatKit מתקשר עם שרת עורפי של FastAPI, שקורא לסוכן דרך ה- **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## דרישות מוקדמות

1. **פרויקט Microsoft Foundry** באזור שתומך בסוכנים מתארחים ובכלים שבהם תשתמשו
   (בדוגמה בקורס נעשה שימוש ב-North Central US; בדקו את [הזמינות העדכנית](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** מאומת (`az login`)
3. **Azure Developer CLI** (`azd`) עם ההרחבה של Microsoft Foundry, לפריסה המומלצת
4. **Python 3.13** עבור סביבת הריצה המתארחת (ChatKit תומך גם ב-Python 3.12), וכן ב- **Node.js 22.12+** עבור Vite
5. פריסת `gpt-5.1` ווקטור סטור של מדריך העובדים **באותו פרויקט**. השתמשו ב- [סקריפט הגדרת מאגר הווקטורים של הקורס](../../../setup_vector_store.py) במידת הצורך.
6. תפקיד **Foundry Project Manager** כדי לפרוס, וכן גישה מתאימה למודל ולכלים עבור הזהות של הסוכן. ראו [הרשאות של סוכן מתארח](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## התחלה מהירה

> **למה להשתמש בסוכן מתארח??** סוכן הנחיות מאפשר ל-Foundry להריץ תצורה של מודל, הוראות
> וכלים נתמכים; סוכן מתארח מריץ קוד ומסגרת עבודה משלכם.
> בקורס זה נשארים בידיכם השליטה בתזמור של Microsoft Agent Framework, בתלויות ובהעברות עתידיות
> בעוד Foundry מנהלת את האירוח.
> הפריסה שלהלן מתחילה בסוכן יחיד לקליטת עובדים חדשים, המשתמש בכלים, ולא בתהליך העבודה המלא מרובה הסוכנים
> משיעורים 2–3.
> עיינו שוב ב- [בחירת סוג סוכן בשיעור 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> לפני בחירת סביבת ריצה לתרחיש שלכם.

### 1. הגדרת משתני סביבה

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. פריסת הסוכן המתארח

**אפשרות א׳: פריסת קוד המקור באמצעות `azd` (מומלץ; אין צורך ב-Docker או במרשם).** התחילו ב-
`lesson-4-agentdeployment`. המניפסט משתמש בפרויקט ובמודל הקיימים; אל תקימו
פרויקט חדש רק כדי להריץ את הדוגמה הזו. עם `azd` 1.40.2 וה- `azure.ai.agents` 1.3.1
הרחבה, שלד Python לא אינטראקטיבי מוגדר כברירת מחדל לפריסת קוד. כאן התבנית
כבר בוחרת באפשרות הזו: `codeConfiguration` מציין Python 3.13 ו- `main.py`. `azd deploy` מעלה
את קוד המקור לבנייה מרוחקת; הוא **אינו** בונה את קובץ ה-Dockerfile הסמוך. השירות
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) מחריג את הסביבה הווירטואלית, קובצי `.env` ואת
שאר הקבצים המקומיים מההעלאה. פריסות והפעלות עשויות להיות כרוכות בחיובים.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

השתמשו בספריית יעד חדשה עבור `init`; הריצו את הפקודות הבאות `azd` וערכו את הסוכן בעותק הזה שאותחל. השתמשו במזהה המשאב של הפרויקט
resource ID **עבור** ולא `--project-id`בנקודת הקצה של ממשק ה-API ב-HTTPS שלו.
הפריסה קוראת את `azd` הסביבה, **לא** את השיעור שלכם `.env`. Foundry מזריקה `FOUNDRY_PROJECT_ENDPOINT`;
המניפסט מספק את ערכי המודל ומאגר הווקטורים. המתינו עד שהגרסה שלכם תדווח על מצב
**פעיל**, ואז הגדירו `HOSTED_AGENT_NAME` בשיעור `.env` לשם הסוכן **שנפרס**
מתוך `show`. שימוש חוזר בשם של סוכן של מישהו אחר ייצור גרסה של הסוכן שלו.
לפרטים על בדיקת נקודת הקצה, קובצי ההפעלה והיומנים, ראו [תפעול סוכן מתארח שנפרס
סוכן](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
ראו [אירוח באמצעות Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**אפשרות ב׳: רישום של קונטיינר Linux משלכם.** השתמשו במרשם קיים. דרושה לכם הרשאת דחיפה
וזהות מנוהלת של פרויקט Foundry צריכה לקבל הרשאת **AcrPull** (או **Container Registry Repository
Reader** במרשם שתומך ב-ABAC). ראו [דרישות והרשאות של קונטיינר](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
הגדירו את `IMAGE_URI` בשיעור `.env` לשרת הכניסה למרשם, למאגר ולתג ייחודי.
מתוך `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry מקצה כל גרסה רשומה באופן אוטומטי. קובץ ה-Bicep האופציונלי של [המרשם](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
יוצר רק ACR וקבוצת משאבים; הוא אינו מגדיר את Foundry או מקצה תפקידים במרשם.

### 3. הפעלת השרת העורפי של ChatKit

בחלון **מסוף חדש בשורש המאגר**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

השרת טוען את `../.env`. בקרו ב- `http://127.0.0.1:8001/health` כדי לבדוק את מוכנות השירות המקומי
בלי לקרוא ל-Foundry. בעת שליחת הודעה, הוא משתמש בזהות המפתח שלכם ובגרסת ברירת המחדל של הסוכן ששמו צוין
. ChatKit שומר תמליל מקומי משלו ב-SQLite ושולח את ההודעות האחרונות
בכל תור.

### 4. הפעלת ממשק הקצה של ChatKit

בחלון **מסוף חדש נוסף בשורש המאגר**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

פתחו את `http://localhost:3000`. Vite מנתב בקשות דרך פרוקסי אל `/chatkit` ; אם תשנו את יציאת `127.0.0.1:8001`השרת העורפי, הגדירו את
בעת הפעלת Vite. שני השרתים הם `BACKEND_URL` הדגמות מקומיות למשתמש יחיד **.**.
אל תחשפו את הפרוקסי או את השרת העורפי למשתמשים אחרים. סביבת ייצור דורשת אימות, הקשר מאגר ייחודי למשתמש, נתיב
מאותו מקור `/chatkit` ורישום של כתובת ציבורית מסוג `VITE_CHATKIT_API_DOMAIN_KEY`
בזמן בניית ממשק הקצה. הדפדפן זקוק גם לגישה ל-CDN של OpenAI ChatKit.

### 5. בדיקת היישום

פתחו את `http://localhost:3000` בדפדפן ונסו את השאילתות הבאות:

**חיפוש עובדים:**
- "אני חדש כאן! האם מישהו עבד ב-Microsoft?"
- "למי יש ניסיון עם Azure Functions?"

**משאבי למידה:**
- "צרו מסלול למידה עבור Kubernetes"
- "לאילו הסמכות כדאי לי לגשת בתחום ארכיטקטורת הענן?"

**עזרה בתכנות:**
- "עזרו לי לכתוב קוד Python להתחברות ל-CosmosDB"
- "הראו לי כיצד ליצור Azure Function"

**שאלות שמשלבות שני כלים:**
- "אני מתחיל לעבוד כמהנדס ענן. עם מי כדאי לי ליצור קשר ומה כדאי לי ללמוד?"

## מבנה הפרויקט

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## הסוכן והכלים שלו

הסוכן המתארח הוא **סוכן יחיד** (`DevOnboardingAgent`, שמוגדר ב- `hosted-agent/main.py`) ומטפל בשלושה תחומי קליטה לעובדים חדשים. במקום לתזמר תתי-סוכנים נפרדים, הוא חושף כל יכולת ככלי (או מסתמך ישירות על המודל):

| יכולת | אופן הטיפול | כלי |
|-----------|------------------|------|
| **חיפוש עובדים ויצירת קשרים** | File Search המתארח ב-Foundry מול מאגר הווקטורים של מדריך העובדים | `client.get_file_search_tool(vector_store_ids=[...])` |
| **למידה והכשרה** | שרת Microsoft Learn MCP (כלי MCP מתארח) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **סיוע בתכנות** | מטופל ישירות על ידי ה- `gpt-5.1` מודל — ללא כלי חיצוני | — |

הסוכן נוצר באמצעות `Agent(client=client, ...)` ומוגש ביציאה 8088 עם
`ResponsesHostServer(agent).run()`. מתאם המארח מטפל בהיסטוריית Responses; מודל ה-
לקוח הפנימי אינו שומר גם תמליל כפול.

> **הערת תכנון.** בטיוטות מוקדמות של השיעור נעשה שימוש ב- `HandoffBuilder` תהליך עבודה מרובה סוכנים (מיון → מומחים). הסוכן שסופק הוא סוכן יחיד שמשתמש בכלים, ופשוט יותר לפריסה ולהבנה עבור שאלות ותשובות בסגנון קליטת עובדים חדשים. לדוגמה לתזמור ולהעברות בין סוכנים, ראו את שיעורים 2 ו-3.

## בדיקת עשן של הסוכן המתארח (שער CI)

פריסה מוצלחת של סוכן מתארח מוכיחה רק שמישור הבקרה קיבל את ה-
ההגדרה — היא **אינה** מוכיחה שהסוכן אכן משיב. תלות חסרה,
ניתוב שגוי למודל או חיבור שפג תוקפו עלולים לגרום לסוכן להציג מצב תקין אך לא להשיב.

בשיעור זה כלולה בדיקת **עשן** קלה, המשמשת כשער מהיר וזול לאחר הפריסה
. היא משתמשת ב- [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action כדי לשלוח בקשות POST עם הנחיות לנקודת הקצה של Foundry **Responses** של הסוכן
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ולאמת את הטקסט שהוחזר. היא מזהה פריסות פגומות, נסיגות באימות,
סטייה בהנחיות המערכת ותקלות בשרשור בתוך שניות.

> בדיקות עשן **אינן** תחליף להערכות המלאות שב-
> [שיעור 3](../lesson-3-agent-evals/README.md) — הן משלימות אותן. בדיקות עשן
> משיבות על השאלה: *"האם הסוכן נגיש, מגיב ופועל לפי ציפיות בסיסיות מההנחיות?"*;
> הערכות בודקות: *"מה איכות התשובה?"*. הריצו את השער הזול בכל פריסה.

### מה נבדק

הקטלוג נמצא ב- [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ובודק את שלושת התחומים של הסוכן, וכן היצמדות להנחיות ושרשור של כמה תורות:

| בדיקה | מה היא מאמתת |
|------|------------------|
| `reachability` | הסוכן משיב בטקסט שאינו ריק ורלוונטי לנושא |
| `employee-search` | תחום חיפוש הקבצים מחזיר תשובה תקינה `200` (התשובה תלויה בנתונים) |
| `learning-path` | תחום הלמידה מתייחס לנושא ומפיק תשובה בסגנון מסלול לימוד |
| `coding-assistance` | תחום התכנות מחזיר תשובת Python במבנה של קוד |
| `prompt-adherence-offtopic` | התשובה נמנעת ממונחים ספציפיים של מתכוני עוגות; זהו מדד עקיף, לא הערכת איכות |
| `threading-turn-1/2` | מצב השיחה נשמר בין תורות באמצעות `previous_response_id` |

### הרצה ב-CI

תהליך העבודה של [אימות הקורס של Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
בודק התנהגות Python, בנייה של ממשק הקצה, אריזת הפריסה ותיעוד ללא חשבון Azure. ראו
את [אימות הדוגמאות](../README.md#validate-the-samples) לקבלת הפקודות המקומיות.
בדיקת העשן שמחוברת ל-Azure היא נפרדת: ב-Actions, בחרו **אימות הקורס של Foundry → Run
workflow** ב- `main`, בחרו `hosted` והפנו אותה לסוכן קיים. היא שולחת הנחיות הכרוכות בחיוב;
היא אינה פורסה משאבים.

הגדירו במאגר את ה- **משתנים** ואת ה- **סודות** הבאים עבור משימת בדיקת העשן:

| סוג | שם | ערך |
|------|------|-------|
| משתנה | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| משתנה | `HOSTED_AGENT_NAME` | שם הסוכן שנפרס (לדוגמה, `dev-onboarding` — חייב להתאים לפריסה שלכם) |
| סוד | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | זהות מאוחדת של OIDC עבור `azure/login` |

זהות ההרצה זקוקה לתפקיד **Foundry User** בהיקף של **פרויקט Foundry** עבור פעולות
Responses והשיחה של הדוגמה הזו. בעבר נקרא תפקיד זה **Azure AI User**;
מזהה התפקיד שלו לא השתנה. השתמשו במזהה התפקיד במהלך פריסת שינוי השם:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### הרצה מקומית

אפשר להריץ את אותו קטלוג לפני הדחיפה. השיגו אסימון למישור הנתונים, המוגבל ל-
`https://ai.azure.com/` והפנו את הכלי לפריסה שלכם:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

קודי יציאה: `0` הכול עבר, `1` טענה נכשלה, `2` שגיאה בכלי ההרצה (קטלוג פגום / אסימון).

## מה אומת

נבדק ב-10 בדצמבר 2026 מול פרויקט Microsoft Foundry זמני עם פריסת `gpt-5.1` .

| שלב | תוצאה |
|------|--------|
| `setup_vector_store.py` ממתין לאינדוקס, ואז הסוכן משיב על שאלות לגבי מדריך העובדים | הרצה חיה |
| הסוכן המתארח הורץ מקומית: תשובה מבוססת ממדריך העובדים ותשובת תכנות | הרצה חיה |
| פריסת קוד מקור, אפשרות א׳, `show`, `doctor`, שתי הפעלות באותה הפעלה שמזכירות את התור הראשון | הרצה חיה עם גרסה מוקדמת יותר של הרחבת `azure.ai.agents` ה- (beta.22) ושוב עם `azd` 1.40.2 ו- `azure.ai.agents` 1.3.1 |
| מקרי בדיקת העשן ב- `hosted-agent/tests/smoke-tests.json` מול הסוכן שנפרס | בהרצה הראשונה עברו 6 מתוך 7, משום שהסוכן השיב לבקשה שאינה קשורה לנושא. הוראות תחום הפעולה ב- `main.py` הודקו, ובהרצה החוזרת עברו כל 7 הבדיקות בשתי שרשראות הכלים |
| שרת ChatKit העורפי מול הסוכן שנפרס: תשובה מוזרמת ושחזור השיחה לאחר הפעלה מחדש | הרצה חיה רק עם גרסת ההרחבה המוקדמת. ממשק הקצה נבנה, אך לא נבדק באמצעות דפדפן |
| `azd ai agent delete --force` | הרצה חיה; הסוכן והגרסאות שלו הוסרו |
| בדיקות לא מקוונות (`hosted-agent` 2, `chatkit-server` 4), בניית קונטיינר ו `/readiness` בדיקת תקינות | הבדיקות ובניית הקונטיינר עוברות בהצלחה באופן מקומי; `/readiness` מחזירה HTTP 200 ובדיקת התקינות של Docker עוברת. אלה מוגדרים כבדיקות CI לבקשות משיכה; תהליך העבודה ששוכתב עדיין לא הופעל ב-GitHub |

**לא הופעל:** אפשרות ב׳ (`deploy.py` דחיפת התמונה לרישום משלכם ורישום התמונה), את
משימת בדיקת העשן הידנית של GitHub Actions, ובניית הקונטיינר של CI שמתארחת ב-GitHub.

## פתרון בעיות

### הסוכן אינו מגיב
- ודאו שהסוכן המתארח נפרס ופועל ב-Microsoft Foundry
- בדקו ש- `HOSTED_AGENT_NAME` תואם לפריסה שלכם ושגרסת הפצה היא **פעילה**

### שגיאות במאגר הווקטורים
- ודאו ש- `VECTOR_STORE_ID` מוגדר כראוי
- ודאו שמאגר הווקטורים מכיל את נתוני העובדים

### שגיאות אימות
- הריצו את `az login` כדי לרענן את פרטי הכניסה
- ודאו שיש לכם גישה לפרויקט Microsoft Foundry

## משאבים

- [סוכנים מתארחים של Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [דוגמאות לאירוח עצמי של OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [פעולת GitHub לבדיקת עשן של בינה מלאכותית](https://github.com/marketplace/actions/ai-smoke-test)
- [בדיקת עשן של סוכני Microsoft Foundry באמצעות GitHub Actions (בלוג)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [סקירה כללית של Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [סוכני הנחיות ב-Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [שימוש בערכת הכלים של Microsoft Copilot עם סוכני הנחיות (תצוגה מקדימה)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [הכרזה על ערכת הכלים של Microsoft Copilot ועל עמידות של סוכנים מתארחים](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [סוכנים המבוססים על ערכת הכלים של Microsoft Copilot ב-Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [השוואה בין סוכנים הצהרתיים לסוכני מנוע מותאם אישית עבור Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [שילוב Microsoft Agent Framework עם Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [בקרת גישה מבוססת תפקידים ב-Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## השלבים הבאים

עבור **סוכן בדיקה ייעודי**, הריצו `azd ai agent show --output json` בעותק שאותחל
וודאו את השם לפני ההרצה `azd ai agent delete --force`. פעולה זו מוחקת **את כל הגרסאות**
ומסיימת את ההפעלות של הסוכן. הסירו שיחות בדיקה, את מאגר הווקטורים של ספריית העובדים
מאגר הווקטורים **ואת קובץ המקור שהועלה בנפרד** רק אם יצרתם אותם לצורך התרגיל הזה.
הסירו את התמונות שיצרתם. מחקו קבוצת משאבים ייעודית של סביבת המעבדה
רק לאחר שתוודאו שאין בה פרויקטים, מודלים או נתונים משותפים. עצרו את
השרתים המקומיים ומחקו את `chatkit-server/chatkit_onboarding.db` אם אינכם זקוקים עוד לתמליל שלו.

הסוכן שלכם פועל בתשתית המנוהלת של Microsoft. כדי להעביר אותו לסביבת ייצור ארגונית —
תוך שליטה במקום שבו הנתונים שלו מאוחסנים (ריבונות נתונים, רשת פרטית ושימוש ב-Azure משלכם
Cosmos DB / Storage / AI Search) וממשל על הכלים שלו — המשיכו אל
**[שיעור 5: סוכנים מתארחים בסביבת ייצור](../lesson-5-hosted-agents-production/README.md)**, שבו
מוסבר ההבדל המהותי בין **סוכנים מתארחים** לבין **מארחי יכולות**.

לאחר פריסת הסוכן, תוכלו גם [להריץ אותו לפי לוח זמנים באמצעות שגרות](../lesson-10-routines/README.md)
(תצוגה מקדימה) וגם [לנטר אותו בסביבת ייצור](../lesson-12-production-monitoring/README.md).
כדי לחסום שינויים באמצעות בדיקות עשן והערכות, ואז לקדם גרסה שנבדקה, ראו
[שיעור 13: CI/CD לסוכנים](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->