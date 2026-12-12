# שיעור 6: ארגז הכלים של Microsoft — כלים מנוהלים לסוכנים

מאת [שיעור 5](../lesson-5-hosted-agents-production/README.md) הסוכן המתארח שלך פועל ב
ייצור, עם אחסון וממשל התואמים לצורכי הארגון שלך. אבל נחזור אל
הסוכן משיעור 4: כל כלי היה **מקודד קשיח** לתוך `main.py` — כתובת ה-URL של Microsoft Learn MCP, מאגר הווקטורים לחיפוש קבצים, וכן הלאה. זה עובד עבור סוכן אחד. זה
פשוט **לא** מתרחב לארגון עם עשרות סוכנים וצוותים.
בשיעור הזה נציג את

ארגז הכלים של Microsoft **הדרך שבה Foundry מאפשרת לך להגדיר אוסף מובחר של**: כלים
פעם אחת **לנהל אותם**, באופן מרכזי **ולחשוף אותם לכל סוכן דרך נקודת קצה**, יחידה, **מנוהלת
שירות**. ארגז הכלים זמין באופן כללי [לכלים נפרדים ולאינטגרציות של לקוחות עשוי להיות מצב הפצה שונה.](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
יעדי הלמידה

## בסוף השיעור תוכלו:

להסביר את בעיית ריבוי הכלים ש-Toolbox פותר.

- לתאר כיצד ליצור, לאתר, לצרוך ולנהל כלי toolbox.
- לבנות
- **גרסת toolbox באמצעות Foundry SDK.** לצרוך
- **toolbox מסוכן Microsoft Agent Framework מקומי דרך נקודת קצה יחידה של MCP.** להשתמש
- בניהול גרסאות **כדי לפרסם שינויים בכלים בלי לשנות את קוד הסוכן או לפרוס אותו מחדש.** להחיל
- ממשל **RBAC, הזרקת פרטי כניסה ואמצעי הגנה**: RAI (דרישות מקדימות) השלמת

---

## שיעור 4

1. ורצוי גם את [שיעור 5](../lesson-4-agentdeployment/README.md) פרויקט
   [Microsoft Foundry](../lesson-5-hosted-agents-production/README.md).
2. עם הרשאה ליצור משאבי toolbox ולנהל אותם. **Azure CLI** מאומת:
3. **. הדוגמה מבקשת אסימונים עבור** באמצעות זהות המפתח שלך. `az login`Python 3.12
   `https://ai.azure.com/.default` כאשר תלויות הקורס מותקנות
4. **מתיקיית השורש של המאגר+** פריסת מודל (`python -m pip install -r requirements.txt`
   לדוגמה).
5. . בשורש (, הגדר `gpt-5.1`)לנקודת הקצה של הפרויקט שלך ואת `.env`לשם `FOUNDRY_PROJECT_ENDPOINT`
   הפריסה `FOUNDRY_MODEL` 1. הבעיה: ריבוי כלים **סוכן יחיד יכול להיות תלוי בכלים רבים — ממשקי REST API, שרתי MCP, מחברים וזרימות — ולכל אחד**.

---

## מודל אימות וצוות אחראי משלו. כשמתרחבים בארגון:

צוותים
מממשים מחדש את אותם הכלים

- באופן עצמאי. **פרטי כניסה משוכפלים** בין סוכנים ומאגרים.
- **הממשל נעשה לא עקבי** — כל סוכן אוכף
- **או שוכח** את המדיניות בעצמו. (יש) מעט נראות
- לגבי הכלים הקיימים או מי משתמש בהם. **המפתחים נתקעים — לא מפני שהמודלים אינם מסוגלים, אלא מפני ש** שילוב הכלים הופך

לצוואר הבקבוק **לארגונים כבר יש את התשתית — שערים, כספות פרטי כניסה, מדיניות וכלי נראות.
מה שהיה חסר הוא חוויית מפתחים שאורזת אותה למשהו**.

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

שניתן לשימוש חוזר,
שניתן לגלות, ומנוהל כברירת מחדל **זהו Toolbox.
2. מהו Toolbox**. ‏

---

## Toolbox

הוא משאב מנוהל של Foundry **מגדירים אוסף מובחר של כלים פעם אחת, מנהלים** אותם באופן מרכזי ב-Foundry וחושפים אותם דרך **נקודת קצה יחידה התואמת ל-MCP**. שכל
סוכן יכול לצרוך. בזמן ריצה, הפלטפורמה מטפלת ב **הזרקת פרטי כניסה, רענון אסימונים ואכיפת מדיניות ארגונית** מכיוון ש-toolbox הוא משאב מנוהל, אפשר להוסיף כלים, להסיר אותם או להגדיר אותם מחדש
בלי **לשנות את הקוד בסוכן שלך
— הסוכן תמיד מתחבר לאותה נקודת קצה.**.

הסקירה הכללית של **Toolbox
מתארת ארבע דרכים לעבוד עם כלים:** תחום

מה הוא מאפשר [בנייה](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
בחירת כלים, הגדרת החיבורים שלהם ופרסום גרסה.

| גילוי | שימוש בחיפוש כלים כדי למצוא כלים רלוונטיים בלי לרשום כל הגדרה בכל בקשה למודל. |
|--------|-----------------|
| **צריכה** | חיבור סוכן לנקודת קצה אחת התואמת ל-MCP כדי לגלות כלים ולקרוא להם. |
| **ממשל** | ניהול גישה, מדיניות וקידום גרסאות באופן מרכזי. |
| **ממשק הצריכה הוא** | פתוח |
| **כל סביבת ריצה או לקוח התואמים ל-MCP יכולים להשתמש ב-toolbox —** | Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio או |

קוד מותאם אישית. **Toolbox משותף בין סוגי סוכנים, ואינו שמור לסוכנים מתארחים.**: סוכן הנחיה שמשתמש ב-Microsoft Copilot harness
בתצוגה מקדימה
יכול לקרוא ל-toolbox, אבל זהות המופע שלו

זקוקה לתפקיד
Foundry User **(בפרויקט, בנפרד מתפקיד המשתמש שלך.)** הקצה את התפקיד הזה רק לאחר יצירת הסוכן; ראו את
דרישות המוקדמות לזהות של ה-harness **סוגי כלים ש-toolbox יכול להכיל** חיפוש באינטרנט · MCP · Azure AI Search · Code Interpreter · חיפוש קבצים · OpenAPI ·
Agent-to-Agent
[‏A2A](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### · Fabric IQ · חיפוש כלים · Work IQ · אוטומציית דפדפן · הפניות למיומנויות

תצוגה מקדימה **, וכן
(אמצעי הגנה)** RAI (מדיניות)שמוחלת בשכבת ה-toolbox.
**טיפ (השתמשו בשמות ייחודיים ובתיאורים ברורים כדי שהמודל יוכל להבחין בין כלים דומים.) בדקו את** מדריך toolbox

> **למידע על תמיכה לפי כלי, אזור, מודל ולקוח.:** 3. בניית toolbox
> עם ה [חבילה של הקורס, השתמשו ב-](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> ובמחלקת כלים ייעודית ל-toolbox. הדוגמה הבאה מפרסמת גרסה הכוללת את החיפוש לקריאה בלבד בתיעוד של

---

## Microsoft Learn.

ההרצה כותבת לפרויקט Foundry שלך `azure-ai-projects` אם כבר `project.toolboxes.create_version` יש לך toolbox, דלג על השלב הזה והשתמש בנקודת הקצה לצרכנים שלו.
שרת Learn MCP הציבורי אינו זקוק לפרטי כניסה לשירות בהמשך הדרך. עבור שרת מוגן,
הגדר חיבור של Foundry **והפנה אליו באמצעות**. ; אל תכניס מפתח API לסוכן שלך. אפשר גם לנהל toolboxes באמצעות REST API,
, או Foundry Toolkit.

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

4. צריכת toolbox מהסוכן שלך
‏toolbox חושף **נקודת קצה של MCP** יש שתי תבניות: `project_connection_id`תפקיד
נקודת קצה `azd`מתי להשתמש

---

## צרכן toolbox

חיבור סוכנים. תמיד מגיש את **גרסת ברירת המחדל**. מפתח toolbox

| בדיקת גרסה מסוימת לפני קידומה. | חברו סוכנים אל | נקודת הקצה לצרכנים |
|------|----------|-------------|
| **מכיוון שהיא תמיד מגישה את גרסת ברירת המחדל, אפשר** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | לקדם גרסאות חדשות **בלי לשנות את קוד הסוכן או לפרוס אותו מחדש**. |
| **חיבור הסוכן המקומי** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | משתמש ב |

> **, שמסופקת על ידי חבילת *קדם-הפצה* . בניגוד לכלי MCP מתארח שמופעל על ידי שירות המודל,.** המתאם הזה פועל בתהליך של הסוכן שלך. הוא מאמת
> גם **את גילוי הכלים וגם את הקריאות אליהם**.

### וממפה את הגדרות האישור לכל כלי ב-toolbox לבקשות אישור של Agent Framework.

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) הגדר את המשתנים האלה בשורש ה `FoundryToolbox`. השתמש בנקודת הקצה המהימנה ב-HTTPS של ה-toolbox שלך:
המתאם שולח אסימון bearer של Foundry לכתובת ה-URL הזאת. `agent-framework-foundry-hosting` אמת תחילה
השתמש בלקוח MCP מאומת עם נקודת הקצה **הספציפית לגרסה** כדי לבדוק את שמות הכלים. הצגת רשימה מוכיחה גילוי, לא גישה לשירות בהמשך הדרך: בדוק קריאה של כלי
לקריאה בלבד לפני קידום הגרסה.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

הרץ את דוגמת הצריכה `.env`מתיקיית השורש של המאגר:
פתח את כתובת ה-URL המקומית של DevUI שמודפסת עבור יציאה

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **אם תתבקש, השתמש באסימון DevUI שמודפס ב.** מסוף שלך; הוא מיועד להפעלה המקומית הזאת בלבד. בדוגמה שלמעלה, בקש: “חפש ב-Microsoft **Learn את הדרישות המוקדמות ל-toolbox של Foundry.” בדוק את שם הכלי ואת הארגומנטים לפני** אישור החיפוש. אם הגילוי או הקריאה מחזירים
> `tools/list` או
> , בדוק איזו זהות ניגשת ל-toolbox, ובנפרד איזו התחברות ניגשת לשירות שבהמשך הדרך.

### כדי לבדוק את החיווט של הדוגמה

ללא Azure

```bash
python lesson-6-toolbox/toolbox_agent.py
```

הרץ **8096**. הוא משתמש בשרת MCP בלולאה מקומית ובאסימון סינתטי, ולא בפרויקט Foundry.
5. ניהול גרסאות: פרסום בטוח של שינויים בכלים
ניהול גרסאות של Toolbox מעניק לך שליטה מפורשת במועד כניסת השינויים לתוקף:
יצירת `401` גרסת toolbox חדשה עם ערכת הכלים המעודכנת. `403`בדיקה
מולה דרך נקודת הקצה למפתחים הספציפית לגרסה.

מפתחים **קידום שלה ל-**, כשתהיו מוכנים. `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
כל סוכן שמכוון אל נקודת הקצה ל

---

## צרכנים

יקבל אוטומטית את הגרסה שקודמה —

1. **ללא** שינויים בקוד וללא פריסה מחדש
2. **הגרסה הראשונה שיוצרים מקודמת אוטומטית לגרסת ברירת המחדל.** זהו המקבילה של ממשל כלים לפריסה כחולה- (ירוקה: מאמתים שינוי בבידוד,) ואז מחליפים את ברירת המחדל עבור כל הצרכנים בבת אחת.
3. **6. ממשל: כיצד Toolbox משפר את הבקרה** ‏Toolbox הוא `default_version` מנוהל כברירת מחדל

אמצעי הממשל שכדאי להכיר: **RBAC** הענק את תפקיד **Foundry User
בפרויקט של ה-toolbox ל**. (מפתח)

ש/מנהל גרסאות, ובזרימות OAuth גם לכל
משתמש קצה

---

## שזהותו משמשת כמתווכת.

גם סוכני הנחיה זקוקים להקצאה בזהות המופע שלהם. עבור סוכנים מתארחים, **ודא את דרישות האימות של הזהות המתקשרת ושל החיבור, במקום להניח**. שהרשאות המפתח שלך חלות גם בזמן ריצה.

- **פרטי כניסה מרכזיים.** פרטי הכניסה של הכלי נשמרים ב **חיבורים** של Foundry, ולא בקוד של הסוכן **או בקבצים. הפלטפורמה מזריקה אותם ומרעננת אסימונים בזמן ריצה.** אמצעי הגנה
  מדיניות RAI **צרף מדיניות בינה מלאכותית אחראית בעלת שם לגרסת toolbox באמצעות** . היא פועלת ב
  שכבת ה-toolbox
  בנפרד מכל מסנן תוכן ברמת המודל, ובודקת את הקלטים והפלטים של הכלים.
  אישור MCP
- **מדווח על המדיניות לכל כלי. נקודת הקצה של toolbox.** אינה **חוסמת**, עבור
  : סביבת הריצה של הסוכן `.env` חייבת להשהות ולהמתין
- **להחלטת המשתמש לפני כל קריאה. אל תעקוף את מדיניות המטא-נתונים של המתאם באמצעות הגדרה גורפת של “לעולם לא לדרוש”. ראו (אכיפת אישור לכלים).** רשת פרטית
  `policies.rai_config.rai_policy_name`Toolbox תומך בתצורות של רשתות וירטואליות עבור ארגונים ש **שומרים את התעבורה בתוך הרשת שלהם.**, נראות
  מכיוון שהכלים מקוטלגים באופן מרכזי, סוף סוף מקבלים מלאי של מה ש
- **קיים ומי משתמש בו..** `tools/list` תרגילים מעשיים **ארגון מחדש של שיעור 4**
  הסוכן משיעור 4 מקודד קשיח את כלי MCP של Microsoft Learn. תאר בקווים כלליים כיצד היית `tools/call` מעביר את הכלי הזה ל `require_approval="always"`toolbox ומפנה מחדש את **לנקודת הקצה לצרכנים של toolbox. מה משתנה ב** ? מה כבר לא נמצא שם?
  תכנון העלאת גרסה
  עליך להוסיף כלי חיפוש באינטרנט ל-toolbox פעיל שמשמש חמישה [סוכנים. תאר את הרצף יצירה ← בדיקה ← קידום והסבר מדוע אין צורך לפרוס מחדש אף אחד מחמשת הסוכנים.](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **בחירת זהויות האימות.** עבור סוכן מתארח שקורא לכלי MCP מבוסס OAuth דרך
  toolbox, פרט אילו זהויות זקוקות לתפקיד
- **Foundry User.** ומדוע.
  מיקום אמצעי ההגנה

---

## הסבר את ההבדל בין מסנן תוכן ברמת המודל לבין

1. **אמצעי הגנה של toolbox, ותן תרחיש אחד שבו יש צורך ספציפי באמצעי ההגנה של toolbox..** קשור: מיומנויות
   ‏toolbox משתף `agent-tools` כלים `main.py` דברים שסוכן יכול לקרוא להם
   . ‏ `main.py`מיומנות
2. **משתפת.** הוראות
   חבילה מנוהלת בגרסאות של ידע מקצועי שהסוכן פועל לפיו
   שיעור 14
3. **תצוגה מקדימה.** משווה בין השניים ומראה כיצד ליצור מיומנות ולנהל את הגרסאות שלה.
   משאבים **יצירה, בדיקה ופריסה של toolbox ב-Foundry** קטלוג כלים — Foundry Agent Service
4. **Microsoft Agent Framework — ספק Microsoft Foundry.** כלים
   סקירה כללית של אמצעי הגנה

---

## תחילת העבודה עם Foundry ב-VS Code

Foundry Toolkit **Model Context Protocol** (סקירה כללית של Foundry Agent Service)סוכני הנחיה ב-Foundry Agent Service **שימוש ב-Microsoft Copilot harness עם סוכני הנחיה** תצוגה מקדימה **הכרזה על Microsoft Copilot harness ועל עמידות של סוכנים מתארחים** (סוכנים המופעלים באמצעות Microsoft Copilot harness ב-Copilot Studio). [שיעור 6: ארגז הכלים של Microsoft — כלים מנוהלים לסוכנים](../lesson-14-memory-and-skills/README.md) (מאת) שיעור 5

---

## הסוכן המתארח שלך פועל ב

- [ייצור, עם אחסון וממשל התואמים לצורכי הארגון שלך. אבל נחזור אל](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [הסוכן משיעור 4: כל כלי היה](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [מקודד קשיח (לתוך)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [— כתובת ה-URL של Microsoft Learn MCP, מאגר הווקטורים לחיפוש קבצים, וכן הלאה. זה עובד עבור סוכן אחד. זה](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [פשוט (לא)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [מתרחב לארגון עם עשרות סוכנים וצוותים.](https://modelcontextprotocol.io/)
- [בשיעור הזה נציג את](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [ארגז הכלים של Microsoft](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [הדרך שבה Foundry מאפשרת לך להגדיר אוסף מובחר של (כלים)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [פעם אחת](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [לנהל אותם באופן מרכזי ולחשוף אותם לכל סוכן דרך נקודת קצה יחידה ומנוהלת](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [השוואה בין סוכנים הצהרתיים לסוכנים עם מנוע מותאם אישית עבור Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [שילוב Microsoft Agent Framework עם Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**הקודם:** [שיעור 5 — סוכנים מתארחים בסביבת ייצור](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **הבא:** [שיעור 7 — ריבוי סוכנים ו-A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->