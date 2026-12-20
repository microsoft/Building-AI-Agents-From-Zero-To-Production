# בניית סוכני AI מאפס ועד לייצור

![בניית סוכני AI מאפס ועד לייצור](../../translated_images/he/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 תמיכה בשפות רבות

#### תרגומים המתוחזקים באמצעות [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[ערבית](../ar/README.md) | [בנגלית](../bn/README.md) | [בולגרית](../bg/README.md) | [בורמזית (מיאנמר)](../my/README.md) | [סינית (מפושטת)](../zh-CN/README.md) | [סינית (מסורתית, הונג קונג)](../zh-HK/README.md) | [סינית (מסורתית, מקאו)](../zh-MO/README.md) | [סינית (מסורתית, טייוואן)](../zh-TW/README.md) | [קרואטית](../hr/README.md) | [צ'כית](../cs/README.md) | [דנית](../da/README.md) | [הולנדית](../nl/README.md) | [אסטונית](../et/README.md) | [פינית](../fi/README.md) | [צרפתית](../fr/README.md) | [גרמנית](../de/README.md) | [יוונית](../el/README.md) | [עברית](./README.md) | [הינדית](../hi/README.md) | [הונגרית](../hu/README.md) | [אינדונזית](../id/README.md) | [איטלקית](../it/README.md) | [יפנית](../ja/README.md) | [קנאדה](../kn/README.md) | [חמרית](../km/README.md) | [קוריאנית](../ko/README.md) | [ליטאית](../lt/README.md) | [מלאית](../ms/README.md) | [מלאיאלאם](../ml/README.md) | [מראטהית](../mr/README.md) | [נפאלית](../ne/README.md) | [פידג'ין ניגרי](../pcm/README.md) | [נורווגית](../no/README.md) | [פרסית (פרסית)](../fa/README.md) | [פולנית](../pl/README.md) | [פורטוגזית (ברזיל)](../pt-BR/README.md) | [פורטוגזית (פורטוגל)](../pt-PT/README.md) | [פנג'אבית (גורמוקהי)](../pa/README.md) | [רומנית](../ro/README.md) | [רוסית](../ru/README.md) | [סרבית (קירילית)](../sr/README.md) | [סלובקית](../sk/README.md) | [סלובנית](../sl/README.md) | [ספרדית](../es/README.md) | [סווהילית](../sw/README.md) | [שוודית](../sv/README.md) | [טגלוג (פיליפינית)](../tl/README.md) | [טמילית](../ta/README.md) | [טלוגו](../te/README.md) | [תאית](../th/README.md) | [טורקית](../tr/README.md) | [אוקראינית](../uk/README.md) | [אורדו](../ur/README.md) | [וייטנאמית](../vi/README.md)

> **מעדיפים לשכפל למחשב המקומי?**
>
> מאגר זה כולל תרגומים ליותר מ-50 שפות, מה שמגדיל משמעותית את גודל ההורדה. כדי לשכפל ללא התרגומים, השתמשו ב-sparse checkout:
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
> כך תקבלו את כל הדרוש להשלמת הקורס, עם הורדה מהירה בהרבה.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## קורס המלמד את יסודות מחזור החיים של פיתוח סוכני AI

[![רישיון GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![תורמי GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![בעיות ב-GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![בקשות משיכה ב-GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![נשמח לקבל בקשות משיכה](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord של Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 תחילת העבודה

בקורס הזה יש שיעורים העוסקים ביסודות הבנייה והפריסה של סוכני AI.

כל שיעור מתבסס על קודמו, לכן מומלץ להתחיל מההתחלה ולהתקדם עד הסוף.

אם תרצו להעמיק בנושאים הקשורים לסוכני AI, תוכלו לעיין ב [קורס סוכני AI למתחילים](https://aka.ms/ai-agents-beginners).

### הכירו לומדים אחרים וקבלו תשובות לשאלותיכם

אם נתקעתם או שיש לכם שאלות על בניית סוכני AI, הצטרפו לערוץ Discord הייעודי שלנו בשרת [Discord של Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### מה דרוש לכם

שיעורים 1 ו-5 מתמקדים בהחלטות תכנון והחלטות הנוגעות לייצור. בשאר השיעורים יש דוגמאות שניתן להריץ. תוכלו [ליצור fork למאגר הזה](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) כדי ליצור עותק משלכם.

הקורס הזה משתמש כרגע ברכיבים הבאים:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — פרויקט עם פריסה של **סדרת GPT-5** מודל (לדוגמה `gpt-5.1`). אל **תשתמשו** במודלים שהוצאו משימוש GPT-4o / ו-GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — התחברו באמצעות `az login` לפני הרצת דוגמה כלשהי
- **Python 3.12 ואילך**

ודאו שיש לכם גישה לשירותים האלה לפני תחילת העבודה.

**מחזור החיים של מודלים:** מודלים ב-Foundry יוצאים משימוש לפי לוח זמנים שפורסם. נכון ל-10 בדצמבר 2026, Microsoft Learn מציין כי `gpt-5-codex` (המודל של סוכן הקוד) יוצא משימוש ב- **17 במרץ 2027** ו- `gpt-5.1` ב- **13 ביולי 2027**; מודלים חדשים יותר מסדרות GPT-5 ו-GPT-6 זמינים כעת בדרך כלל. רוב הדוגמאות של סוכני טקסט קוראות את שם הפריסה ממשתנה סביבה כגון `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` או `MODEL_DEPLOYMENT`; בחלקן המשתנה נדרש, ובאחרות מוגדר ערך ברירת מחדל. כדי לעבור למודל חדש יותר, פרסו אותו ושנו את המשתנה בדוגמה או את תצורת הסוכן השמורה. כמה מניפסטים מציינים מודל ישירות, כולל זה של שיעור 8: `azure.yaml`. בדקו את [לוח הזמנים להוצאת מודלים משימוש](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) לפני שתתחילו. בדיקת CI שבועית מזהירה כאשר מודל שמוזכר בקורס עומד לצאת משימוש.

### פיתוח בתוך קונטיינר

תצורת ה- [devcontainer](../../.devcontainer/devcontainer.json) משתמשת ב-
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` תמונה ומספקת Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI, ותוספים של Python ו-Bicep
עבור VS Code. היא פועלת גם ב-GitHub Codespaces. הקידומת `3-` מקבעת את הגרסה הראשית של תמונת ה-
; `3.12` מקבע את Python לגרסה שבה משתמש CI של הקורס.
הגדרת הקונטיינר אינה דורשת גישה לרישום פרטי או התחברות ל-Azure.

1. לפיתוח מקומי, התקינו את Docker Desktop (או סביבת ריצה אחרת התואמת ל-Docker) ואת התוסף של VS Code **Dev Containers** , ולאחר מכן הפעילו את Docker.
2. פתחו את המאגר הזה ב-VS Code והפעילו את הפקודה **Dev Containers: Reopen in Container** מתוך לוח הפקודות, או צרו Codespace עבור המאגר.
3. המתינו עד שההתקנה תתקין את דרישות Python שבספריית השורש ב- `/home/vscode/.venvs/course`, שנבחר אוטומטית עבור Python ומסופים חדשים. אל תפעילו סביבה וירטואלית שנוצרה במערכת ההפעלה של המחשב שלכם.
4. צרו קובץ `.env` בשורש המאגר מתוך [`.env.example`](../../.env.example), תוך שמירה על ערכים קיימים, ומלאו את הגדרות הפרויקט והמודל של Microsoft Foundry שלכם.
5. במסוף של הקונטיינר, התחברו באמצעות `az login --use-device-code`. עבור שיעורי הפריסה, הריצו גם את `azd auth login --use-device-code`.

פעלו לפי הוראות השיעור כדי להריץ את הדוגמאות. הפורטים של DevUI **8090-8096**, של A2A
פורט השרת **9000**, ופורטי ChatKit **3000** ו- **8001** מועברים אוטומטית.
לא מופעלים סוכנים ולא מוקצים משאבי Azure במהלך הגדרת הקונטיינר.

לשיעור 4 יש תלויות נוספות של שרת עורפי, סוכן מתארח וממשק קצה. פעלו לפי
[הוראות ההגדרה](./lesson-4-agentdeployment/README.md), והשתמשו בסביבות
וירטואליות נפרדות עבור רכיבי Python שלו, כך שכל אחד מהם ישתמש בדרישות משלו.
התקינו חבילות ממשק קצה באמצעות `npm ci`
מתוך ספריית ממשק הקצה שלו.

Python 3.12 שבקונטיינר הפיתוח יכול להריץ את דוגמאות הקורס ואת ChatKit. עבור
סביבת הריצה המתארחת עצמה, השתמשו ב-Dockerfile שלה עבור Python 3.13 או ב `azd` מקור
הפריסה של השיעור; בשניהם סביבת הריצה נבחרת בנפרד מקונטיינר הפיתוח.

בעת שימוש ב-GitHub Codespaces דרך הדפדפן, הפעילו את ממשק הקצה מתוך הספרייה שלו
תוך ציון מפורש של שם המארח שהועבר, באמצעות הפקודה
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

הקונטיינר יכול לגשת לדמון Docker של המחשב המארח כדי לבנות תמונות עבור שיעור 4. פתחו רק
מאגרי קוד מהימנים בקונטיינר, מכיוון שגישה ל-Docker מעניקה שליטה על הדמון במחשב המארח.
פרטי הכניסה של Azure אינם מותקנים מהמחשב המארח; התחברו שוב בתוך הקונטיינר
לאחר בנייה מחדש שלו. קובצי `.env` קיימים לעולם אינם מוחלפים במהלך הגדרת הקונטיינר.

> **💰 עלויות וניקוי.** השיעורים המעשיים יוצרים משאבי Azure אמיתיים — פרויקט של Microsoft Foundry,
> פריסת מודל, מאגר וקטורים ו- (בשיעורים 4–6) סוכנים מתארחים וארגזי כלים.
> המשאבים האלה עלולים לצבור עלויות כל עוד הם קיימים. כשתסיימו שיעור — או את הקורס — מחקו את
> המשאבים שאינכם צריכים עוד. הדרך הפשוטה ביותר היא לרכז הכול בקבוצת משאבים ייעודית
> ולמחוק את הקבוצה כולה כשתסיימו:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> אפשר גם למחוק סוכנים, מאגרי וקטורים וארגזי כלים בנפרד דרך פורטל Foundry.

> **הערה על מודלים.** הקורס הזה מספק גישה לכל המודלים דרך **Microsoft Foundry**. הוא **אינו**
> משתמש ב- *GitHub Models*, שיצא משימוש ב- **30 ביולי 2026** — Microsoft Foundry הוא נתיב ההעברה
> הרשמי. אם יש לכם קוד ישן יותר שקורא ל-GitHub Models, הפנו אותו לפריסת מודל של Foundry
> במקום זאת.

התחילו ב- [בחירת סוג סוכן](./lesson-1-agent-design/README.md#choosing-an-agent-type)
כדי להשוות בין סוכני prompt וסוכנים מתארחים של Foundry, לרתמת Microsoft Copilot **(בתצוגה מקדימה)** ב-
Foundry, ובין סוכני Microsoft 365 Copilot. הקורס משאיר את
הלוגיקה של סוכן הקליטה למפתחים בקוד שלכם, בעוד Foundry מנהל את האירוח שלו בסביבת ייצור.

כדי לראות את ההבדל בקוד, הריצו את מעבדת [סוכן ה-prompt השמור והרתמה המנוהלת](./lesson-2-agent-development/saved-agents/README.md). סוכן ה-prompt שמוגדר כברירת מחדל מחזיר רשימת בדיקה לקליטה. דוגמת הרתמה שומרת אותה בסביבת שיחה וקוראת אותה שוב בתור הבא. השתמשו ב- [שיעור 4](./lesson-4-agentdeployment/README.md) במקום זאת, כשתרצו ש-Foundry יריץ תהליך Python משלכם. בדקו את [טבלת הזמינות של Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) לפני בחירת מודל, כלי או סביבת ריצה בתצוגה מקדימה.

## 🗃️ שיעורים

| **שיעור**         | **תיאור**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [תכנון סוכן](./lesson-1-agent-design/README.md)       | מבוא לתרחיש השימוש שלנו, סוכן "קליטה למפתחים", ולאופן תכנון סוכנים יעילים  |
| [פיתוח סוכן](./lesson-2-agent-development/README.md)  | באמצעות Microsoft Agent Framework (MAF), בנו קבוצה של סוכנים ייעודיים שיסייעו למפתחים חדשים בתהליך הקליטה.       |
| [הערכת סוכנים](./lesson-3-agent-evals/README.md)  | באמצעות Microsoft Foundry, בדקו עד כמה סוכני ה-AI שלנו מתפקדים היטב וכיצד ניתן לשפר אותם. |
| [פריסת סוכן](./lesson-4-agentdeployment/README.md)   | באמצעות סוכנים מתארחים של Microsoft Foundry ו-OpenAI ChatKit, למדו כיצד לפרוס סוכן AI בסביבת ייצור.       |
| [סוכנים מתארחים בסביבת ייצור](./lesson-5-hosted-agents-production/README.md)   | העבירו סוכן מתארח לסביבת ייצור ארגונית: סוכנים מתארחים לעומת מארחי יכולות, אחסון משלכם, זיכרון וממשל.       |
| [ארגז הכלים של Microsoft](./lesson-6-toolbox/README.md)   | הגדירו כלים פעם אחת ונהלו אותם באופן מרכזי: בנו ארגז כלים, השתמשו בו מתוך סוכן דרך נקודת קצה אחת של MCP, נהלו גרסאות של כלים בבטחה.       |
| [ריבוי סוכנים ו-A2A](./lesson-7-multi-agent-a2a/README.md)   | הרכיבו סוכנים כשירותים המחוברים לרשת: חשפו סוכן באמצעות פרוטוקול Agent-to-Agent הפתוח (A2A) והשתמשו בסוכן מרוחק כשותף.       |
| [סוכנים מתארחים ב-AKS שלכם (תצוגה מקדימה)](./lesson-8-hosted-agents-on-aks/README.md)   | הפעילו סוכן מתארח באשכול Kubernetes שבניהולכם: השתמשו ב-AKS משלכם, במודל תפעולי משותף, בבדיקת קדם-טיסה לאשכול ובמדריך פריסה.       |
| [ממטב סוכנים (תצוגה מקדימה)](./lesson-9-agent-optimizer/README.md)   | שפרו סוכן באמצעות מחזור עבודה המבוסס על הערכה: דרגו קו בסיס, תנו לממטב הסוכנים להציע מועמדים, ואז בדקו והחילו את המועמד המנצח.       |
| [שגרות (תצוגה מקדימה)](./lesson-10-routines/README.md)   | הפעילו סוכן לפי לוח זמנים או בתגובה לאירוע, קראו את היסטוריית ההרצות ומחקו שגרות כדי להפסיק את צריכת האסימונים שלהן.       |
| [סוכני קול](./lesson-11-voice-agents/README.md)   | תנו לסוכן קול: צרו סוכן קול מנוהל, שוחחו איתו באמצעות Python ללא מיקרופון, וכסו את זרימת האירועים, ההשהיה והאבטחה.       |
| [ניטור בסביבת ייצור](./lesson-12-production-monitoring/README.md)   | תפעלו סוכן לאחר השקתו: שלחו מעקבים אל Application Insights, שאילתות באמצעות KQL ודרגו תעבורה בזמן אמת בעזרת הערכה רציפה (תצוגה מקדימה).       |
| [CI/CD לסוכנים](./lesson-13-agent-cicd/README.md)   | מנעו נסיגה בביצועי סוכנים: הריצו הערכות ובדיקות עשן ב-GitHub Actions וקדמו גרסה שנבדקה לסביבת ייצור.       |
| [זיכרון ומיומנויות (תצוגה מקדימה)](./lesson-14-memory-and-skills/README.md)   | הוסיפו לסוכן זיכרון לטווח ארוך בין שיחות, וארזו מיומנויות רב-פעמיות עם ניהול גרסאות שאפשר לצרף לסוכנים.       |


## אימות הדוגמאות

תהליך [אימות הקורס](../../.github/workflows/smoke-test-hosted-agent.yml) פועל בבקשות משיכה, בדחיפות אל `main`ובאופן שבועי. ההרצה השבועית מזהה שינויים מחוץ למאגר הזה, לרבות תלויות, גרסאות חדשות של הרחבות azd או Foundry ושינויים בתיעוד. המשימות האלה זקוקות לגישה לרשת כדי להתקין חבילות, אך **לא לחשבון Azure, לפריסת מודל, לאסימון PAT או ל `.env`**.

| בדיקה | שחזור מקומי |
| --- | --- |
| התנהגות של דוגמאות Python ותאימות SDK | השתמשו ב **סביבה וירטואלית נפרדת** בשורש המאגר (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, בהתאם לסביבת זמן הריצה שלהן), וגם `lesson-4-agentdeployment/chatkit-server` (3.12). בכל אחת מהן, הריצו `python -m pip install -r requirements.txt`, `python -m pip check`, ולאחר מכן `python -m unittest discover -v -s tests`. |
| מכולת הפיתוח | CI בונה את כל תצורת `.devcontainer` כולל התכונות שלה ו `postCreateCommand`, ולאחר מכן מריץ את `python -m pip check` ואת חבילת הבדיקות שבשורש המאגר כ `vscode` בסביבה הווירטואלית של הקורס. כדי לשחזר, בנו מחדש את מכולת הפיתוח ב-VS Code או ב-Codespaces והריצו את הבדיקות האלה במסוף שלה. גם בדיקות החוזים של המאגר דורשות שגרסת Python שלו תתאים למטריצת ה-CI של הקורס. |
| חוזי המאגר | חלק מחבילת הבדיקות שבשורש המאגר (`tests/test_repository_contracts.py`). הבדיקה נכשלת כאשר הגדרת azd מפנה לנקודת כניסה, ל-Dockerfile או לתיקיית פרויקט חסרים, קוראת משתנה שלא תועד, או כוללת חבילת בדיקות ש-CI אינו מריץ. היא גם סורקת את המקורות לאיתור מודלים שיצאו משימוש, לקוחות מדור קודם ומזהים או סודות פעילים. |
| ממשק הקצה של ChatKit | מתוך `lesson-4-agentdeployment/chatkit-server/frontend`, הריצו את `npm ci` ואת `npm run build` עם Node.js 22. |
| אריזת פריסה | CI מהדר את Bicep האופציונלי של המרשם, בונה את תמונות Docker של הסוכן המתארח בשיעור 4 ושל סוכן AKS בשיעור 8 מתוך דרישות התלויות המקובעות שלהם, ובודק את `/readiness` בכל אחד מהם. הוא מריץ את `azd ai agent doctor --local-only` עם נקודת קצה לבדיקה שאינה ניתנת לניתוב בכל `azure.yaml` במסגרת הקורס (מתארח, סביבת הרצה מנוהלת ו [מתארח ב-AKS](./lesson-8-hosted-agents-on-aks/README.md) כיום). בקשות משיכה משתמשות בגרסאות מקובעות של azd ושל ההרחבות (`.github/azd-extensions.txt`); ההרצה השבועית גם מתקינה את הגרסאות העדכניות ביותר באמצעות `azd ext install microsoft.foundry`. היא אינה פורסה סוכן. |
| תחביר תהליכי העבודה | CI מריץ את actionlint על תהליך העבודה של הקורס ועל תבניות הפריסה וההערכה של שיעור 13. להפעלה מקומית, הריצו את `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| פקודות azd המתועדות | `python .github/scripts/check_azd_docs.py` בודק דוגמאות Markdown ובלוקים של GitHub Actions `run:` , ונכשל כאשר פקודת `azd` פקודת משנה או דגל אינם קיימים ב-CLI המותקן. הפעילו אותו לאחר התקנת ההרחבות המפורטות ב `.github/azd-extensions.txt`; אין צורך להתחבר. |
| מחזור החיים של מודלים | בהרצה השבועית, `python .github/scripts/check_model_lifecycle.py` משווה כל מודל שהמקורות מציינים ללוח הזמנים של הוצאת מודלים משימוש ב [לוח הזמנים של הוצאת מודלים משימוש ב-Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). הוא מציג אזהרה 180 יום לפני ההוצאה משימוש ונכשל 60 יום לפני כן. |
| תיעוד ותחביר | CI מהדר קובצי Python שנמצאים במעקב ובודק נתיבים מקומיים, עוגנים וקישורים ציבוריים בקובצי Markdown של המקור. תרגומים שנוצרו אוטומטית אינם נערכים. |

**מה דורש Azure:** בדיקות מקומיות אינן יכולות לקבוע אם מודל זמין באזור שלכם, אם זהות יכולה לקרוא את הנתונים שלכם או אם סוכן נותן תשובה מועילה. כדי להריץ בדיקת עשן על פריסה **קיימת** , הריצו את **אימות קורס Foundry ← הפעלת תהליך עבודה** ב `main`. בחרו `hosted`, `prompt`, או `harness` והזינו את שם הסוכן המתאים. הנחיית/בדיקת רתמת הבדיקה מאמתת את סביבת זמן הריצה השמורה, שולחת הנחיה דרך נקודת הקצה Responses המשויכת לסוכן, דורשת טקסט שהושלם ואינו ריק ומנקה את השיחה שלה. הבדיקה של הסוכן המתארח משתמשת ב [מקרי בדיקת העשן של שיעור 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). אף אחת מהמשימות אינה פורסה סוכן.

הגדירו את משתנה המאגר `FOUNDRY_PROJECT_ENDPOINT`, ואת הסודות `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` ו `AZURE_SUBSCRIPTION_ID` עבור זהות GitHub מאוחדת באמצעות OIDC עם [זהות GitHub מאוחדת באמצעות OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) ועם **תפקיד Foundry User** וגישה לפרויקט הבדיקה. קריאות למודלים ולכלים עשויות להיות כרוכות בחיובים. השתמשו ב [שיעור 3](./lesson-3-agent-evals/README.md) להערכת איכות; בדיקת עשן מוצלחת אינה ציון איכות.

## 🎒 קורסים נוספים

הצוות שלנו יוצר קורסים נוספים! כדאי לבדוק:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j למתחילים](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js למתחילים](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain למתחילים](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / סוכנים
[![AZD למתחילים](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI למתחילים](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP למתחילים](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![סוכני AI למתחילים](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### סדרת בינה מלאכותית גנרטיבית
[![בינה מלאכותית גנרטיבית למתחילים](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![בינה מלאכותית גנרטיבית (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![בינה מלאכותית גנרטיבית (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![בינה מלאכותית גנרטיבית (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### לימודי יסוד
[![למידת מכונה למתחילים](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![מדעי הנתונים למתחילים](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![בינה מלאכותית למתחילים](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![אבטחת סייבר למתחילים](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![פיתוח אתרים למתחילים](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![האינטרנט של הדברים למתחילים](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![פיתוח XR למתחילים](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### סדרת Copilot
[![Copilot לתכנות בזוגות בסיוע בינה מלאכותית](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot עבור C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![הרפתקת Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## תרומה לפרויקט

הפרויקט הזה מקבל בברכה תרומות והצעות. לרוב התרומות נדרש להסכים ל
הסכם רישיון לתורמים (CLA) המצהיר שיש לכם זכות להעניק לנו, ושאתם אכן מעניקים לנו,
את הזכויות להשתמש בתרומה שלכם. לפרטים, בקרו ב <https://cla.opensource.microsoft.com>.

כשאתם שולחים בקשת משיכה, בוט CLA יקבע אוטומטית אם עליכם לספק
CLA ויעדכן את בקשת המשיכה בהתאם (למשל, בדיקת מצב או תגובה). פשוט פעלו לפי ההוראות
שהבוט מספק. תצטרכו לעשות זאת פעם אחת בלבד בכל המאגרים שמשתמשים ב-CLA שלנו.

הפרויקט הזה אימץ את [קוד ההתנהגות של Microsoft למקור פתוח](https://opensource.microsoft.com/codeofconduct/).
למידע נוסף, ראו את [השאלות הנפוצות על קוד ההתנהגות](https://opensource.microsoft.com/codeofconduct/faq/) או
פנו אל [opencode@microsoft.com](mailto:opencode@microsoft.com) עם שאלות או הערות נוספות.

## סימני מסחר

ייתכן שהפרויקט הזה כולל סימני מסחר או סמלי לוגו של פרויקטים, מוצרים או שירותים. שימוש מורשה בסימני המסחר או בסמלי הלוגו של Microsoft
כפוף ל
[הנחיות סימני המסחר והמותג של Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
שימוש בסימני המסחר או בסמלי הלוגו של Microsoft בגרסאות ששונו של הפרויקט הזה לא ייצור בלבול ולא ירמוז על חסות של Microsoft.
כל שימוש בסימני מסחר או בסמלי לוגו של צדדים שלישיים כפוף למדיניות של אותם צדדים שלישיים.

## קבלת עזרה

אם נתקעתם או יש לכם שאלות על בניית יישומי AI, הצטרפו אלינו:

[שרת Discord של Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

אם יש לכם משוב על המוצר או נתקלים בשגיאות במהלך הפיתוח, בקרו בכתובת:

[![פורום המפתחים של Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->