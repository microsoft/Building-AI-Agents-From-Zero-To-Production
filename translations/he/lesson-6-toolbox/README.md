# שיעור 6: ארגז הכלים של Microsoft — כלים מנוהלים לסוכנים

מאת [שיעור 5](../lesson-5-hosted-agents-production/README.md) הסוכן המתארח שלך פועל ב
סביבת ייצור עם הגדרות האחסון והממשל שהארגון שלך זקוק להן. אבל חזור והסתכל על סוכן
שיעור 4: כל כלי היה **מקודד בקשיחות** בתוך `main.py` — כתובת ה-URL של Microsoft Learn MCP, ה-
מאגר הווקטורים של חיפוש הקבצים וכן הלאה. זה עובד עבור סוכן אחד. אבל זה **לא** ניתן להרחבה ל
ארגון עם עשרות סוכנים וצוותים.

בשיעור הזה נציג את **Microsoft Toolbox**: הדרך שבה Foundry מאפשרת לך להגדיר קבוצה מסודרת של
כלים **פעם אחת**, לנהל אותם **באופן מרכזי**, ולחשוף אותם לכל סוכן דרך נקודת קצה **יחידה ומנוהלת
שליטה**. השירות [של Toolbox זמין באופן כללי](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
לכלים בודדים ולאינטגרציות של לקוחות עשוי להיות סטטוס הפצה שונה.

## יעדי הלמידה

בסוף השיעור הזה תוכל:

- להסביר את בעיית ריבוי הכלים ש-Toolbox פותר.
- לתאר כיצד לבנות, לגלות, לצרוך ולנהל כלים של Toolbox.
- **לבנות** גרסה של toolbox באמצעות Foundry SDK.
- **לצרוך** toolbox מסוכן מקומי של Microsoft Agent Framework דרך נקודת קצה אחת של MCP.
- להשתמש **בנִיהול גרסאות** כדי להפיץ שינויים בכלים בלי לשנות קוד של סוכן או לפרוס אותו מחדש.
- להחיל **ממשל**: RBAC, הזרקת פרטי כניסה ואמצעי הגנה (RAI) של מדיניות.

---

## דרישות קדם

1. השלמת את [שיעור 4](../lesson-4-agentdeployment/README.md) ורצוי גם את
   [שיעור 5](../lesson-5-hosted-agents-production/README.md).
2. פרויקט **Microsoft Foundry** עם הרשאה ליצור ולנהל משאבי toolbox.
3. **Azure CLI** מאומת: `az login`. הדוגמה מבקשת אסימונים עבור
   `https://ai.azure.com/.default` באמצעות זהות המפתחים שלך.
4. **Python 3.12+** עם יחסי התלות של הקורס מותקנים (`python -m pip install -r requirements.txt`
   מתיקיית השורש של המאגר).
5. פריסת מודל (לדוגמה `gpt-5.1`). בתיקיית השורש `.env`הגדר את `FOUNDRY_PROJECT_ENDPOINT`
   לנקודת הקצה של הפרויקט שלך ואת `FOUNDRY_MODEL` לשם ה **פריסה**.

---

## 1. הבעיה: ריבוי כלים

סוכן יחיד עשוי להיות תלוי בכלים רבים — ממשקי REST API, שרתי MCP, מחברים וזרימות — ולכל אחד
מודל אימות משלו וצוות אחראי משלו. כאשר מרחיבים את השימוש לרוחב הארגון:

- צוותים **מממשים מחדש את אותם הכלים** באופן עצמאי.
- **פרטי הכניסה משוכפלים** בין סוכנים ומאגרים.
- **הממשל אינו עקבי** — כל סוכן אוכף (או שוכח) את המדיניות בעצמו.
- יש **מעט נראות** לגבי הכלים שקיימים או מי משתמש בהם.

המפתחים נתקעים — לא משום שהמודלים אינם מסוגלים, אלא משום ש **האינטגרציה של הכלים הופכת ל
צוואר הבקבוק**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

לארגונים כבר יש את התשתית — שערים, כספות פרטי כניסה, מדיניות ויכולת צפייה.
מה שהיה חסר הוא חוויית מפתחים שאורזת את כל אלה למשהו **שאפשר לעשות בו שימוש חוזר,
לגלות ולנהל כברירת מחדל**. זהו Toolbox.

---

## 2. מהו Toolbox

‏ **Toolbox** הוא משאב **מנוהל של Foundry**. אתה מגדיר פעם אחת קבוצה מסודרת של כלים ומנהל
אותם באופן מרכזי ב-Foundry, וחושף אותם דרך **נקודת קצה יחידה התואמת ל-MCP** שכל
סוכן יכול לצרוך. בזמן ריצה הפלטפורמה מטפלת ב **הזרקת פרטי כניסה, רענון אסימונים ואכיפת
מדיניות ארגונית**.

מכיוון ש-toolbox הוא משאב מנוהל, באפשרותך להוסיף, להסיר או להגדיר מחדש כלים **בלי
לשנות קוד בסוכן שלך** — הסוכן תמיד מתחבר לאותה נקודת קצה.

ה [סקירה כללית של Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
מתארת ארבע דרכים לעבוד עם כלים:

| עמוד תווך | מה הוא מאפשר |
|--------|-----------------|
| **בנייה** | בחירת כלים, הגדרת החיבורים שלהם ופרסום גרסה. |
| **גילוי** | שימוש בחיפוש כלים כדי למצוא כלים רלוונטיים בלי לפרט כל הגדרה בכל בקשה למודל. |
| **צריכה** | חיבור סוכן לנקודת קצה יחידה התואמת ל-MCP כדי לגלות כלים ולהפעיל אותם. |
| **ממשל** | ניהול מרכזי של גישה, מדיניות וקידום גרסאות. |

ממשק הצריכה הוא **פתוח**: כל סביבת ריצה או לקוח התואמים ל-MCP יכולים להשתמש ב-toolbox —
Microsoft Agent Framework,‏ LangGraph,‏ GitHub Copilot,‏ Claude Code,‏ Microsoft Copilot Studio או
קוד מותאם אישית.

Toolbox משותף בין סוגי סוכנים ואינו מוגבל לסוכנים מתארחים.
סוכן prompt המשתמש במעטפת Microsoft Copilot **(בתצוגה מקדימה)** יכול להפעיל toolbox, אך זהות המופע שלו עצמו זקוקה לתפקיד
של **Foundry User** בפרויקט, בנפרד מתפקיד המשתמש שלך.
הקצה את התפקיד הזה רק לאחר יצירת הסוכן; עיין ב
[דרישות הקדם לזהות של המעטפת](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### סוגי כלים ש-toolbox יכול להכיל

חיפוש באינטרנט · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **סוכן לסוכן
(A2A)** · Fabric IQ · Tool Search · Work IQ · אוטומציה של דפדפן · הפניות למיומנויות (בתצוגה מקדימה), וכן
**אמצעי הגנה (RAI) של מדיניות** המוחל בשכבת ה-toolbox.

> **טיפ:** השתמש בשמות ייחודיים ובתיאורים ברורים כדי שהמודל יוכל להבחין בין כלים דומים.
> עיין ב [מדריך toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> כדי לבדוק תמיכה לפי כלי, אזור, מודל ולקוח.

---

## 3. בניית toolbox

בעזרת ה `azure-ai-projects` חבילה של הקורס, השתמש ב- `project.toolboxes.create_version` ובמחלקת כלים ייעודית ל-
toolbox. הדוגמה הבאה מפרסמת גרסה המכילה חיפוש לקריאה בלבד בתיעוד של
Microsoft Learn. **ההרצה כותבת לפרויקט Foundry שלך**. אם כבר
יש לך toolbox, דלג על השלב הזה והשתמש בנקודת הקצה לצרכנים שלו.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

שרת ה-MCP הציבורי של Learn אינו זקוק לפרטי כניסה לשירות במורד הזרם. לשרת מוגן,
הגדר ב-Foundry **חיבור** והפנה אל ה- `project_connection_id`שלו; אל תכלול מפתח API
בסוכן שלך. אפשר לנהל toolboxes גם באמצעות REST API,‏ `azd`או באמצעות Foundry Toolkit.

---

## 4. צריכת toolbox מהסוכן שלך

‏Toolbox חושף נקודת קצה של **MCP**. יש שתי תבניות:

| תפקיד | נקודת קצה | מתי להשתמש |
|------|----------|-------------|
| **צרכן toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | חיבור סוכנים. תמיד מגיש את **גרסת ברירת המחדל**. |
| **מפתח toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | בדיקת גרסה ספציפית לפני קידומה. |

> **חבר סוכנים לנקודת הקצה של *הצרכן* ‏.** מכיוון שהיא תמיד מגישה את גרסת ברירת המחדל, באפשרותך
> לקדם גרסאות חדשות **בלי לשנות את קוד הסוכן או לפרוס אותו מחדש**.

### חיבור הסוכן המקומי

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) משתמש ב `FoundryToolbox`שסופק על ידי חבילת
טרום-הפצה `agent-framework-foundry-hosting` . בניגוד לכלי MCP מתארח שמופעל על ידי שירות המודל,
המתאם הזה פועל בתהליך של הסוכן שלך. הוא מאמת **גם את** גילוי הכלים וגם את הפעלתם
וממפה את הגדרות האישור לכל כלי ב-toolbox לבקשות אישור של Agent Framework.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

הגדר את המשתנים האלה בתיקיית השורש שלך `.env`. השתמש בנקודת הקצה המאובטחת ב-HTTPS של ה-toolbox שלך:
המתאם שולח אסימון bearer של Foundry לכתובת ה-URL הזאת.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **תחילה יש לאמת.** השתמש בלקוח MCP מאומת עם נקודת הקצה הספציפית ל **גרסה** כדי לבדוק את שמות הכלים. הצגת הרשימה מוכיחה גילוי, לא גישה לשירות במורד הזרם: בדוק קריאה ל
> `tools/list` כלי לקריאה בלבד לפני קידום הגרסה.
> ‏

### הרצת הדוגמה לצריכה

מתיקיית השורש של המאגר:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

פתח את כתובת ה-URL המקומית של DevUI המודפסת עבור יציאה **8096**. אם תתבקש, השתמש באסימון DevUI המודפס ב
מסוף שלך; הוא מיועד להפעלה המקומית הזאת בלבד. בדוגמה שלמעלה, בקש: חפש ב-Microsoft
Learn את דרישות הקדם עבור toolbox של Foundry. בדוק את שם הכלי ואת הארגומנטים לפני
אישור החיפוש. אם הגילוי או הקריאה מחזירים `401` או `403`, בדוק איזו זהות
ניגשת ל-toolbox, ובנפרד איזו זהות וחיבור ניגשו לשירות שלו במורד הזרם.

כדי לבדוק את החיווט של הדוגמה **ללא Azure**, הרץ `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
היא משתמשת בשרת MCP בלולאת החזרה ובאסימון סינתטי, לא בפרויקט Foundry.

---

## 5. ניהול גרסאות: הפצת שינויים בכלים בבטחה

ניהול הגרסאות של Toolbox מעניק לך שליטה מפורשת על מועד כניסת השינויים לתוקף:

1. **צור** גרסת toolbox חדשה עם קבוצת הכלים המעודכנת.
2. **בדוק** אותה מול נקודת הקצה הספציפית לגרסת (המפתח) .
3. **קדם** אותה ל `default_version` כשתהיה מוכן.

כל סוכן שמחובר לנקודת הקצה של **הצרכן** יקבל אוטומטית את הגרסה שקודמה — **בלי
שינויי קוד ובלי פריסה מחדש**. (הגרסה הראשונה שתיצור מקודמת אוטומטית לגרסת ברירת המחדל.)

זהו המקביל, בתחום הממשל של כלים, לפריסה/כחולה-ירוקה: מאמתים שינוי בבידוד,
ואז מחליפים את ברירת המחדל עבור כל הצרכנים בבת אחת.

---

## 6. ממשל: כיצד Toolbox משפר את הבקרה

‏Toolbox מנוהל **כברירת מחדל**. אלה מנופי הממשל שכדאי להכיר:

- **RBAC.** הענק את התפקיד **Foundry User** בפרויקט של ה-toolbox ל **מפתח** שמנהל גרסאות, ובתהליכי OAuth גם לכל
  משתמש קצה **שהזהות שלו מועברת כפרוקסי.** ‏
  סוכני prompt זקוקים גם להקצאה לזהות המופע שלהם. עבור סוכנים מתארחים,
  ודא את דרישות האימות של הזהות המתקשרת ושל החיבור, במקום להניח
  שהרשאות המפתח שלך עוברות גם לסביבת הריצה.
- **פרטי כניסה מרכזיים.** פרטי הכניסה של הכלים נמצאים ב **חיבורים**, של Foundry, ולא בקוד של הסוכן
  או ב `.env` קבצים. הפלטפורמה מזריקה אותם ומרעננת אסימונים בזמן ריצה.
- **אמצעי הגנה (מדיניות RAI).** צרף מדיניות בינה מלאכותית אחראית בעלת שם לגרסת toolbox באמצעות
  `policies.rai_config.rai_policy_name`. היא פועלת בשכבת **ה-toolbox**, באופן בלתי תלוי בכל
  מסנן תוכן ברמת המודל, ובודקת קלט ופלט של כלים.
- **אישור MCP.** `tools/list` מדווח על המדיניות לכל כלי. נקודת הקצה של toolbox **אינה**
  חוסמת `tools/call` קריאות `require_approval="always"`: סביבת הריצה של **הסוכן** חייבת להשהות את הפעולה ולהמתין
  להחלטת המשתמש לפני כל קריאה. אל תעקוף את מדיניות המטא-נתונים של המתאם באמצעות הגדרה גורפת של לעולם לא לדרוש אישור. ראה
  את [אכיפת אישור לכלים](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **רשת פרטית.** ‏Toolbox תומך בהגדרות רשת וירטואלית עבור ארגונים ש
  שומרים את התעבורה בתוך הרשת שלהם.
- **נראות.** מכיוון שהכלים מקוטלגים באופן מרכזי, סוף סוף אפשר לקבל רשימה של מה ש
  קיים ומי צורך אותו.

---

## תרגילים מעשיים

1. **ארגון מחדש של שיעור 4.** סוכן שיעור 4 מקודד בקשיחות את כלי ה-MCP של Microsoft Learn. תכנן כיצד
   תעביר את הכלי הזה אל `agent-tools` toolbox ותחבר מחדש את `main.py` לנקודת הקצה של צרכן ה-toolbox. מה ישתנה ב
   ? מה כבר לא יימצא שם? `main.py`‏
2. **תכנון העלאת גרסה.** עליך להוסיף כלי חיפוש באינטרנט ל-toolbox פעיל שמשמש חמישה
   סוכנים. תאר את הרצף יצירה ← בדיקה ← קידום והסבר מדוע אף אחד מחמשת הסוכנים
   אינו זקוק לפריסה מחדש.
3. **בחירת זהויות האימות.** עבור סוכן מתארח שמפעיל כלי MCP המבוסס על OAuth דרך
   toolbox, פרט אילו זהויות זקוקות לתפקיד **Foundry User** ומדוע.
4. **מיקום אמצעי ההגנה.** הסבר את ההבדל בין מסנן תוכן ברמת המודל לבין אמצעי הגנה של
   toolbox, ותן תרחיש אחד שבו דרוש לך במיוחד אמצעי ההגנה של toolbox.

---

## קשור: מיומנויות

‏Toolbox משתף **כלים** (דברים שסוכן יכול להפעיל). לעומת זאת, **מיומנות** משתפת **הוראות** (חבילה עם גרסאות של ידע מעשי שסוכן פועל לפיו). [שיעור 14](../lesson-14-memory-and-skills/README.md) (בתצוגה מקדימה) משווה בין השניים ומראה כיצד ליצור מיומנות ולנהל את גרסאותיה.

---

## משאבים

- [יצירה, בדיקה ופריסה של toolbox ב-Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [קטלוג הכלים — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [‏Microsoft Agent Framework — ספק Microsoft Foundry (כלים)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [סקירה כללית של אמצעי הגנה](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [תחילת העבודה עם Foundry ב-VS Code (‏Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [‏Model Context Protocol](https://modelcontextprotocol.io/)
- [סקירה כללית של Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [סוכני prompt ב-Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [שימוש במעטפת Microsoft Copilot עם סוכני prompt (בתצוגה מקדימה)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [הכרזה על מעטפת Microsoft Copilot ועל עמידות של סוכנים מתארחים](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [סוכנים המופעלים באמצעות מעטפת Microsoft Copilot ב-Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [השוואה בין סוכנים הצהרתיים לסוכני מנוע מותאם אישית עבור Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [שילוב Microsoft Agent Framework עם Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**הקודם:** [שיעור 5 — סוכנים מתארחים בסביבת ייצור](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **הבא:** [שיעור 7 — ריבוי סוכנים ו-A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->