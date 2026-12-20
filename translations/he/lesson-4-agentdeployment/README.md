# שיעור 4: פריסת סוכנים עם Microsoft Foundry Hosted Agents ו-ChatKit

בשיעור הזה נלמד לפרוס ב-Microsoft Foundry סוכן המשתמש בכלים כסוכן מתארח, וליצור ממשק קצה מבוסס ChatKit שמאפשר לתקשר איתו.

## ארכיטקטורה

הסוכן המתארח הוא **יחיד `DevOnboardingAgent`** (הפועל על `gpt-5.1`) ומשיב על שאלות בנושא קליטת מפתחים חדשים באמצעות שני כלים מתארחים: כלי **File Search** מעל מאגר הווקטורים של ספריית העובדים, וכלי **Microsoft Learn MCP** ממשק קצה ב-React עם ChatKit מתקשר עם שרת עורפי של FastAPI, אשר קורא לסוכן דרך Foundry **Responses API**.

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

1. **פרויקט Microsoft Foundry** באזור התומך בסוכנים מתארחים ובכלים שבהם אתם משתמשים
   (North Central US היא הדוגמה בקורס; בדקו את [הזמינות העדכנית](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** מאומת (`az login`)
3. **Azure Developer CLI** (`azd`) עם ההרחבה Microsoft Foundry לפריסה המומלצת
4. **Python 3.13** לסביבת הריצה המתארחת (ChatKit תומך גם ב-Python 3.12), ו- **Node.js 22.12+** עבור Vite
5. פריסה `gpt-5.1` ומאגר וקטורים של ספריית עובדים **באותו פרויקט**. השתמשו ב- [סקריפט ההגדרה של מאגר הווקטורים של הקורס](../../../setup_vector_store.py) אם צריך.
6. תפקיד **Foundry Project Manager** לפריסה, וכן גישה מתאימה למודל ולכלים עבור זהות הסוכן. ראו [הרשאות לסוכנים מתארחים](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## התחלה מהירה

> **למה סוכן מתארח?** סוכן הנחיות מאפשר ל-Foundry להריץ תצורה של מודל, הוראות
> וכלים נתמכים; סוכן מתארח מריץ את הקוד והמסגרת שלכם.
> בקורס הזה נשארים בבעלותכם התזמור של Microsoft Agent Framework, התלויות והעברות עתידיות
> לסוכנים אחרים, ואילו Foundry מנהלת את האירוח.
> הפריסה שלהלן מתחילה בסוכן יחיד לקליטת עובדים חדשים המשתמש בכלים, ולא בתהליך העבודה המלא מרובה-הסוכנים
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

**אפשרות א׳: פריסת קוד המקור באמצעות `azd` (מומלצת; אין צורך ב-Docker או ברישום מאגר).** התחילו ב-
`lesson-4-agentdeployment`. המניפסט משתמש בפרויקט ובמודל הקיימים; אל תקימו
פרויקט חדש רק כדי להריץ את הדוגמה. עם `azd` 1.40.2 וה- `azure.ai.agents` 1.3.1
ההרחבה, שלד Python לא אינטראקטיבי מוגדר כברירת מחדל לפריסת קוד. במקרה הזה התבנית
כבר בוחרת בה: `codeConfiguration` מציינת Python 3.13 ו- `main.py`. `azd deploy` מעלה
את קוד המקור לבנייה מרוחקת; היא אינה **בונה** את ה-Dockerfile הסמוך. קובץ ה-
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) מחריג את הסביבה הווירטואלית, `.env` הקבצים ו-
ארטיפקטים מקומיים אחרים מההעלאה. פריסות והפעלות עשויות להיות כרוכות בחיובים.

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

השתמשו בספריית יעד חדשה עבור `init`; הריצו את הפקודות הבאות ובצעו שינויים בסוכן בתוך העותק `azd` הזה שאותחל. השתמשו במזהה המשאב של הפרויקט
עבור **מזהה משאב** של `--project-id`, ולא בנקודת הקצה שלו מסוג HTTPS API.
הפריסה קוראת את `azd` הסביבה, **ולא** את השיעור שלכם `.env`. Foundry מזריקה `FOUNDRY_PROJECT_ENDPOINT`;
המניפסט מספק את ערכי המודל ומאגר הווקטורים. המתינו עד שהגרסה שלכם תדווח על מצב
**פעיל**, ואז הגדירו את `HOSTED_AGENT_NAME` בשיעור `.env` ל- **שם הסוכן שנפרס**
מתוך `show`. שימוש חוזר בשם של סוכן של מישהו אחר ייצור גרסה של הסוכן שלו.
לבדיקת נקודת הקצה, קובצי ההפעלה והיומנים, ראו [תפעול סוכן מתארח שנפרס
סוכן](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
ראו [אירוח באמצעות Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**אפשרות ב׳: רישום מכל Linux משלכם.** השתמשו במאגר קיים. דרושה לכם הרשאת דחיפה
וזהות מנוהלת של פרויקט Foundry זקוקה ל- **AcrPull** (או ל- **Container Registry Repository
Reader** במאגר שבו מופעל ABAC). ראו [דרישות והרשאות למכולה](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
הגדירו את `IMAGE_URI` בשיעור `.env` לשרת הכניסה של המאגר, למאגר ולתג ייחודי.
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

Foundry מקצה משאבים אוטומטית לכל גרסה רשומה. קובץ ה- [Bicep של המאגר](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
האופציונלי יוצר רק ACR וקבוצת משאבים; הוא אינו מגדיר את Foundry או מקצה תפקידי מאגר.

### 3. הפעלת שרת ChatKit העורפי

ב- **מסוף חדש בשורש המאגר**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

השרת טוען את `../.env`. היכנסו אל `http://127.0.0.1:8001/health` כדי לבדוק מוכנות מקומית
בלי לקרוא ל-Foundry. בעת שליחת הודעה, הוא משתמש בזהות המפתח שלכם ובמהדורת ברירת המחדל של הסוכן שצוין
. ChatKit שומר תמליל מקומי משלו ב-SQLite ושולח את ההודעות האחרונות
בכל תור.

### 4. הפעלת ממשק הקצה של ChatKit

ב- **מסוף חדש נוסף בשורש המאגר**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

פתחו את `http://localhost:3000`. Vite מעביר בקשות אל `/chatkit` ל- `127.0.0.1:8001`; אם משנים את
יציאת השרת העורפי, הגדירו את `BACKEND_URL` בעת הפעלת Vite. שני השרתים הם **הדגמות מקומיות למשתמש יחיד**.
השרת העורפי מקבל בקשות `/chatkit` רק ממקור הדפדפן המדויק
`http://localhost:3000` עם כותרת מסוג `application/json` content type. בקשות שחסרה בהן כותרת Origin,
`null`או שיש להן ערך Origin שונה, נדחות, כולל קריאות API משורת הפקודה ללא Origin.
בדיקות הבקשות של הדפדפן אינן מהוות אימות.
אל תחשפו את שרת ה-proxy או את השרת העורפי למשתמשים אחרים. בסביבת ייצור נדרשים אימות, הקשר מאגר ייחודי למשתמש,
נתיב מאותו מקור, `/chatkit` ו- `VITE_CHATKIT_API_DOMAIN_KEY`
ציבורי רשום בזמן בניית ממשק הקצה. הדפדפן זקוק גם לגישה ל-CDN של OpenAI ChatKit.

### 5. בדיקת היישום

פתחו את `http://localhost:3000` בדפדפן ונסו את השאילתות הבאות:

**חיפוש עובדים:**
- "אני חדש כאן! האם מישהו עבד ב-Microsoft?"
- "למי יש ניסיון עם Azure Functions?"

**משאבי למידה:**
- "צרו מסלול למידה ל-Kubernetes"
- "לאילו הסמכות כדאי לי לגשת בתחום ארכיטקטורת ענן?"

**עזרה בתכנות:**
- "עזרו לי לכתוב קוד Python להתחברות ל-CosmosDB"
- "הראו לי איך ליצור Azure Function"

**שאלות המשתמשות בשני כלים:**
- "אני מתחיל לעבוד כמהנדס ענן. עם מי כדאי לי להתחבר ומה כדאי לי ללמוד?"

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

הסוכן המתארח הוא **סוכן יחיד** (`DevOnboardingAgent`, המוגדר בתוך `hosted-agent/main.py`) ומטפל בשלושה תחומים הנוגעים לקליטת עובדים חדשים. במקום לתזמר סוכני משנה נפרדים, הוא חושף כל יכולת ככלי (או מסתמך ישירות על המודל):

| יכולת | אופן הטיפול | כלי |
|-----------|------------------|------|
| **חיפוש עובדים וקשרים** | File Search המתארח ב-Foundry מעל מאגר הווקטורים של ספריית העובדים | `client.get_file_search_tool(vector_store_ids=[...])` |
| **למידה והכשרה** | שרת Microsoft Learn MCP (כלי MCP מתארח) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **סיוע בתכנות** | מטופל על ידי `gpt-5.1` המודל ישירות — ללא כלי חיצוני | — |

הסוכן נוצר באמצעות `Agent(client=client, ...)` ומוגש ביציאה 8088 באמצעות
`ResponsesHostServer(agent).run()`. מתאם המארח מטפל בהיסטוריית Responses; מודל ה-
לקוח הפנימי אינו שומר בנוסף תמליל כפול.

> **הערת תכנון.** בטיוטות קודמות של השיעור נעשה שימוש ב- `HandoffBuilder` תהליך עבודה מרובה-סוכנים (מיון → מומחים). הסוכן שסופק הוא סוכן יחיד המשתמש בכלים, שקל יותר לפרוס ולהבין עבור שאלות ותשובות בסגנון קליטת עובדים. לדוגמה לתזמור מרובה-סוכנים ולהעברות בין סוכנים, ראו שיעור 2 ושיעור 3.

## בדיקת עשן של הסוכן המתארח (שער CI)

פריסה מוצלחת של סוכן מתארח מוכיחה רק שמישור הבקרה קיבל את
ההגדרה — היא **אינה** מוכיחה שהסוכן אכן משיב. תלות חסרה,
ניתוב שגוי של המודל או חיבור שפג תוקפו עלולים להשאיר סוכן שמצבו ירוק אך אינו מגיב.

השיעור הזה כולל **בדיקת עשן** קלה, המשמשת כשער מהיר וזול לאחר הפריסה. היא משתמשת ב-
ומפעילה את [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action כדי לשלוח בקשות POST עם הנחיות לסוכן דרך נקודת הקצה של Foundry **Responses** ולבדוק את הטקסט שהוחזר. היא מזהה פריסות תקולות, נסיגות באימות,
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
שינויים לא רצויים בהנחיית המערכת ותקלות בשרשור בתוך שניות.
בדיקות העשן הן

> אינן **תחליף להערכות המלאות שב-** שיעור 3
> [— הן משלימות אותן. בדיקות עשן](../lesson-3-agent-evals/README.md) בודקות
> האם הסוכן נגיש, מגיב ועומד בציפיות בסיסיות מההנחיות *"ואילו הערכות בודקות?"*;
> עד כמה התשובה טובה *"הריצו את השער הזול בכל פריסה.?"*. מה נבדק

### הקטלוג נמצא ב-

ומתרגל את שלושת התחומים של הסוכן, כמו גם היצמדות להנחיות ושרשור של כמה תורות: [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
בדיקה

| מה היא מאמתת | הסוכן משיב בטקסט שאינו ריק ונוגע לנושא |
|------|------------------|
| `reachability` | תחום חיפוש הקבצים מחזיר תשובה תקינה מסוג |
| `employee-search` | התשובה תלויה בנתונים `200` (תחום הלמידה חוזר על הנושא ומפיק תשובה בסגנון של מסלול) |
| `learning-path` | תחום התכנות מחזיר תשובת Python במבנה דמוי-קוד |
| `coding-assistance` | התשובה נמנעת ממונחים מסוימים הקשורים למתכוני עוגות; זהו מדד עקיף, לא הערכת איכות |
| `prompt-adherence-offtopic` | מצב השיחה נשמר בין תורות באמצעות |
| `threading-turn-1/2` | הרצה ב-CI `previous_response_id` |

### ה-

תהליך העבודה לאימות הקורס ב-Foundry [בודק התנהגות Python, בניות של ממשק הקצה, אריזת פריסה ותיעוד, ללא חשבון Azure](../../../.github/workflows/smoke-test-hosted-agent.yml)
. ראו
אימות הדוגמאות [עבור הפקודות המקומיות.](../README.md#validate-the-samples) בדיקת העשן המחוברת ל-Azure נפרדת: ב-Actions, בחרו
אימות הקורס ב-Foundry → Run **workflow
ב-** , בחרו `main`והגדירו סוכן קיים. הבדיקה שולחת הנחיות הכרוכות בתשלום; `hosted` היא אינה פורסה משאבים.
הגדירו את מאגר ה-

משתנים **וה-** סודות **האלה עבור משימת בדיקת העשן:** סוג

| שם | ערך | משתנה |
|------|------|-------|
| משתנה | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| שם הסוכן שנפרס | `HOSTED_AGENT_NAME` | לדוגמה (— חייב להתאים לפריסה שלכם `dev-onboarding` סוד) |
| זהות מאוחדת מסוג OIDC עבור | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | זהות מפעיל הריצה זקוקה לתפקיד `azure/login` |

Foundry User **בהיקף של** פרויקט Foundry **עבור פעולות Responses והשיחה של** הדוגמה הזאת. שם התפקיד הזה בעבר היה
Azure AI User **מזהה התפקיד שלו לא השתנה. השתמשו במזהה התפקיד במהלך השקת שינוי השם:**;
הרצה מקומית

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### אפשר להריץ את אותו קטלוג לפני הדחיפה. השיגו אסימון למישור הנתונים בהיקף של

והפנו את מפעיל הבדיקות לפריסה שלכם:
`https://ai.azure.com/` קודי יציאה:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

הכול עבר, `0` טענה נכשלה, `1` שגיאת מפעיל `2` קטלוג פגום (אסימון / מה מאומת).

## נבדק ב-10 בדצמבר 2026 מול פרויקט Microsoft Foundry זמני עם פריסה של

. `gpt-5.1` שלב

| תוצאה | ממתין לסיום האינדוקס, ואז הסוכן משיב על שאלות לגבי ספריית העובדים |
|------|--------|
| `setup_vector_store.py` הרצה פעילה | הרצת סוכן מתארח באופן מקומי: תשובה מבוססת על הספרייה ותשובת תכנות |
| הרצה פעילה | פריסת קוד מקור באפשרות א׳, |
| , שתי הפעלות באותה שיחה שזוכרות את התור הראשון `show`, `doctor`הרצה פעילה עם גרסה קודמת של ההרחבה | בטא.22 `azure.ai.agents` ושוב באמצעות (1.40.2 ו-) מקרי בדיקת העשן ב- `azd` מול הסוכן שנפרס `azure.ai.agents` 1.3.1 |
| בהרצה הראשונה עברו 6 מתוך 7 בדיקות, משום שהסוכן השיב לבקשה שאינה בנושא. ההוראות להגבלת תחום הפעולה ב- `hosted-agent/tests/smoke-tests.json` הוחמרו, ובהרצה החוזרת עברו 7 מתוך 7 בשתי ערכות הכלים | תהליך העבודה לאימות הקורס ב-Foundry → Run `main.py` המשתנים והסודות האלה |
| בדיקת הקצה העורפי של ChatKit מול הסוכן הפרוס: תגובה בזרימה, שחזור שיחה לאחר הפעלה מחדש | הפעלה חיה רק עם גרסת ההרחבה הקודמת. הממשק הקדמי נבנה, אך לא הופעל דרך דפדפן |
| `azd ai agent delete --force` | הפעלה חיה; הסוכן והגרסאות שלו הוסרו |
| בדיקות לא מקוונות (`hosted-agent` 2, `chatkit-server` 4), בניית קונטיינר ו `/readiness` בדיקת תקינות | הבדיקות ובניית הקונטיינר עוברות מקומית; `/readiness` מחזיר HTTP 200 ובדיקת התקינות של Docker עוברת. אלה מוגדרים כבדיקות CI לבקשות משיכה; תהליך העבודה שנכתב מחדש עדיין לא רץ ב-GitHub |

**לא הופעל:** אפשרות ב׳ (`deploy.py` דחיפת התמונה לרישום משלך ורישום התמונה), את
משימת הבדיקה הידנית ב-GitHub Actions ובניית קונטיינר ה-CI שמתארחת ב-GitHub.

## פתרון בעיות

### הסוכן אינו מגיב
- ודאו שהסוכן המתארח נפרס ופועל ב-Microsoft Foundry
- בדקו ש- `HOSTED_AGENT_NAME` תואם לפריסה שלכם ושגרסת הפצה היא **פעילה**

### שגיאות במאגר הווקטורי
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
- [פעולת GitHub לבדיקת עשן של AI](https://github.com/marketplace/actions/ai-smoke-test)
- [בדיקת עשן של סוכני Microsoft Foundry באמצעות GitHub Actions (מאמר בבלוג)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [סקירה כללית של Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [סוכני הנחיות ב-Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [שימוש במעטפת Microsoft Copilot עם סוכני הנחיות (תצוגה מקדימה)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [הכרזה על מעטפת Microsoft Copilot ועל חוסן הסוכנים המתארחים](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [סוכנים המופעלים באמצעות מעטפת Microsoft Copilot ב-Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [השוואה בין סוכנים הצהרתיים לסוכנים עם מנוע מותאם אישית עבור Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [שילוב Microsoft Agent Framework עם Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [בקרת גישה מבוססת תפקידים ב-Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## השלבים הבאים

עבור **סוכן בדיקה ייעודי**, הריצו `azd ai agent show --output json` בעותק שאותחל
ואשרו את השם לפני ההרצה `azd ai agent delete --force`. פעולה זו מוחקת את **כל הגרסאות**
ומסיימת את ההפעלות של הסוכן. הסירו שיחות בדיקה, את
מאגר הווקטורים **ואת קובץ המקור שהועלה בנפרד** רק אם יצרתם אותם לצורך התרגיל הזה.
הסירו את כל התמונות שיצרתם. מחקו קבוצת משאבים ייעודית למעבדה
רק לאחר שתוודאו שאין בה פרויקטים, מודלים או נתונים משותפים. עצרו את
השרתים המקומיים ומחקו את `chatkit-server/chatkit_onboarding.db` אם אינכם זקוקים עוד לתמליל שלו.

הסוכן שלכם פועל בתשתית המנוהלת בידי Microsoft. כדי להעביר אותו לייצור ארגוני —
ולשלוט במיקום שבו הנתונים שלו נשמרים (ריבונות נתונים, רשת פרטית, שימוש במשאבי Azure משלכם
Cosmos DB / Storage / AI Search) וממשל על הכלים שלו — המשיכו אל
**[שיעור 5: סוכנים מתארחים לייצור](../lesson-5-hosted-agents-production/README.md)**, שבו
מוסבר ההבדל המהותי בין **סוכנים מתארחים** לבין **מארחי יכולות**.

לאחר פריסת הסוכן, תוכלו גם [להריץ אותו לפי לוח זמנים באמצעות שגרות](../lesson-10-routines/README.md)
(בתצוגה מקדימה) וגם [לנטר אותו בסביבת ייצור](../lesson-12-production-monitoring/README.md).
כדי להגן על שינויים באמצעות בדיקות עשן והערכות, ואז לקדם גרסה שנבדקה, ראו
[שיעור 13: CI/CD לסוכנים](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->