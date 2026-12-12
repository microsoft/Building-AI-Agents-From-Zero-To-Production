# בניית סוכני AI מאפס ועד לייצור

![בניית סוכני AI מאפס ועד לייצור](../../translated_images/he/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 תמיכה רב־לשונית

#### התרגומים מתוחזקים באמצעות [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[ערבית](../ar/README.md) | [בנגלית](../bn/README.md) | [בולגרית](../bg/README.md) | [בורמזית (מיאנמר)](../my/README.md) | [סינית (מפושטת)](../zh-CN/README.md) | [סינית (מסורתית, הונג קונג)](../zh-HK/README.md) | [סינית (מסורתית, מקאו)](../zh-MO/README.md) | [סינית (מסורתית, טאיוואן)](../zh-TW/README.md) | [קרואטית](../hr/README.md) | [צ׳כית](../cs/README.md) | [דנית](../da/README.md) | [הולנדית](../nl/README.md) | [אסטונית](../et/README.md) | [פינית](../fi/README.md) | [צרפתית](../fr/README.md) | [גרמנית](../de/README.md) | [יוונית](../el/README.md) | [עברית](./README.md) | [הינדית](../hi/README.md) | [הונגרית](../hu/README.md) | [אינדונזית](../id/README.md) | [איטלקית](../it/README.md) | [יפנית](../ja/README.md) | [קנאדה](../kn/README.md) | [חמרית](../km/README.md) | [קוריאנית](../ko/README.md) | [ליטאית](../lt/README.md) | [מלאית](../ms/README.md) | [מלאיאלאם](../ml/README.md) | [מרטהית](../mr/README.md) | [נפאלית](../ne/README.md) | [פידג׳ין ניגרי](../pcm/README.md) | [נורווגית](../no/README.md) | [פרסית (פארסי)](../fa/README.md) | [פולנית](../pl/README.md) | [פורטוגזית (ברזיל)](../pt-BR/README.md) | [פורטוגזית (פורטוגל)](../pt-PT/README.md) | [פנג׳אבית (גורמוקי)](../pa/README.md) | [רומנית](../ro/README.md) | [רוסית](../ru/README.md) | [סרבית (קירילית)](../sr/README.md) | [סלובקית](../sk/README.md) | [סלובנית](../sl/README.md) | [ספרדית](../es/README.md) | [סווהילית](../sw/README.md) | [שוודית](../sv/README.md) | [טגלוג (פיליפינית)](../tl/README.md) | [טמילית](../ta/README.md) | [טלוגו](../te/README.md) | [תאית](../th/README.md) | [טורקית](../tr/README.md) | [אוקראינית](../uk/README.md) | [אורדו](../ur/README.md) | [וייטנאמית](../vi/README.md)

> **העדיפו לשכפל באופן מקומי?**
>
> מאגר זה כולל תרגומים ליותר מ־50 שפות, דבר שמגדיל משמעותית את נפח ההורדה. כדי לשכפל ללא תרגומים, השתמשו ב־sparse checkout:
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
> כך תקבלו את כל הדרוש להשלמת הקורס, בהורדה מהירה הרבה יותר.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## קורס המלמד את יסודות מחזור החיים של פיתוח סוכני AI

[![רישיון GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![תורמי GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![בעיות ב-GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![בקשות משיכה ב-GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![נשמח לקבל בקשות משיכה](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord של Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 תחילת העבודה

הקורס כולל שיעורים העוסקים ביסודות הבנייה והפריסה של סוכני AI.

כל שיעור מתבסס על קודמו, לכן מומלץ להתחיל מההתחלה ולהתקדם עד הסוף.

אם תרצו ללמוד עוד על נושאים הקשורים לסוכני AI, תוכלו לעיין ב־ [קורס סוכני AI למתחילים](https://aka.ms/ai-agents-beginners).

### הכירו לומדים אחרים וקבלו תשובות לשאלותיכם

אם נתקעתם או שיש לכם שאלות על בניית סוכני AI, הצטרפו לערוץ Discord הייעודי שלנו ב־ [Discord של Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### מה צריך

שיעורים 1 ו־5 מתמקדים בהחלטות תכנון וייצור. בשאר השיעורים יש דוגמאות שניתן להריץ. תוכלו [ליצור fork למאגר הזה](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) כדי ליצור עותק משלכם.

הקורס משתמש כרגע ברכיבים הבאים:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — פרויקט עם פריסת מודל של **סדרת GPT-5** מודל (לדוגמה `gpt-5.1`). אל **תשתמשו** במודלים GPT-4o שיצאו משימוש / ובמודלים GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — התחברו באמצעות `az login` לפני הפעלת דוגמה כלשהי
- **Python 3.12 ואילך**

ודאו שיש לכם גישה לשירותים האלה לפני שתתחילו.

**מחזור החיים של מודלים:** המודלים של Foundry יוצאים משימוש לפי לוח זמנים שפורסם. נכון ל־10 בדצמבר 2026, Microsoft Learn מציג את `gpt-5-codex` (המודל של סוכן הקוד) כמודל שייצא משימוש ב־ **17 במרץ 2027** ואת `gpt-5.1` ב־ **13 ביולי 2027**; מודלים חדשים יותר מסדרות GPT-5 ו־GPT-6 זמינים באופן כללי. רוב הדוגמאות של סוכני טקסט קוראות את שם הפריסה ממשתנה סביבה כגון `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` או `MODEL_DEPLOYMENT`; בחלקן הוא נדרש, ואילו אחרות משתמשות בערך ברירת מחדל. כדי לעבור למודל חדש יותר, פרסו אותו ושנו את המשתנה בדוגמה או את תצורת הסוכן השמורה. כמה מניפסטים מגדירים מודל ישירות, כולל זה של שיעור 8, שבו מופיע `azure.yaml`. בדקו את [לוח הזמנים להוצאת מודלים משימוש](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) לפני תחילת העבודה. בדיקת CI שבועית מתריעה כשמודל שמוזכר בקורס מתקרב למועד הוצאתו משימוש.

### פיתוח בתוך קונטיינר

תצורת ה־ [devcontainer](../../.devcontainer/devcontainer.json) מספקת Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`),‏ Docker CLI והרחבות Python ו־Bicep
עבור VS Code. היא פועלת גם ב־GitHub Codespaces.

1. לפיתוח מקומי, התקינו את Docker Desktop (או סביבת ריצה אחרת שתואמת ל-Docker) ואת ההרחבה **Dev Containers** של VS Code, ואז הפעילו את Docker.
2. פתחו את המאגר הזה ב־VS Code והפעילו את הפקודה **Dev Containers: Reopen in Container** מתוך לוח הפקודות, או צרו Codespace עבור המאגר.
3. המתינו לסיום התקנת דרישות Python שבשורש המאגר ב־ `/home/vscode/.venvs/course`, שנבחר אוטומטית עבור Python ומסופים חדשים. אל תפעילו סביבה וירטואלית שנוצרה במערכת ההפעלה המארחת שלכם.
4. צרו קובץ root `.env` מתוך [`.env.example`](../../.env.example), תוך שמירה על הערכים הקיימים, ומלאו את פרטי פרויקט Microsoft Foundry והגדרות המודל שלכם.
5. התחברו מתוך מסוף הקונטיינר באמצעות `az login --use-device-code`. לשיעורי הפריסה, הריצו גם את `azd auth login --use-device-code`.

פעלו לפי הוראות השיעור כדי להריץ דוגמאות. הפורטים של DevUI **8090-8096**, של A2A,
פורט השרת **9000**, והפורטים של ChatKit **3000** ו־ **8001** מועברים אוטומטית.
במהלך הגדרת הקונטיינר לא מופעלים סוכנים ולא מוקצים משאבי Azure.

לשיעור 4 דרושות תלויות נוספות עבור backend, סוכן מתארח ו-frontend. פעלו לפי
[הוראות ההתקנה](./lesson-4-agentdeployment/README.md), והשתמשו בסביבות
וירטואליות נפרדות עבור רכיבי Python שלו, כך שכל אחד ישתמש בדרישות משלו.
התקינו את חבילות ה-frontend באמצעות `npm ci`
מתוך תיקיית ה-frontend שלו.

Python 3.12 שבקונטיינר הפיתוח יכול להריץ את דוגמאות הקורס ואת ChatKit. עבור
סביבת הריצה המתארחת עצמה, השתמשו ב-Dockerfile שלה ל-Python 3.13 או ב־ `azd` קוד המקור של
הפריסה; בשני המקרים סביבת הריצה נבחרת בנפרד מקונטיינר הפיתוח.

בעת שימוש ב-GitHub Codespaces מבוסס דפדפן, הפעילו את ה-frontend מתוך התיקייה הזאת
תוך ציון מפורש של שם המארח שהועבר, באמצעות הפקודה
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

הקונטיינר יכול לגשת ל-daemon של Docker במחשב המארח כדי לבנות תמונות לשיעור 4. פתחו רק
מאגרי קוד מהימנים, כי גישת Docker מאפשרת שליטה ב-daemon של המחשב המארח.
פרטי הכניסה ל-Azure אינם מותקנים מתוך המחשב המארח; התחברו שוב בתוך הקונטיינר
לאחר בנייתו מחדש. קובצי `.env` קיימים לעולם אינם מוחלפים במהלך הגדרת הקונטיינר.

> **💰 עלויות וניקוי.** השיעורים המעשיים יוצרים משאבי Azure אמיתיים — פרויקט Microsoft Foundry,
> פריסת מודל, מאגר וקטורים ו־ (בשיעורים 4–6,) סוכנים מתארחים וארגזי כלים.
> השימוש בהם עלול לעלות כסף כל עוד הם קיימים. כשתסיימו שיעור — או את הקורס — מחקו את
> המשאבים שאינכם צריכים עוד. הדרך הפשוטה ביותר היא לרכז הכול בקבוצת משאבים ייעודית
> ולמחוק את הקבוצה כולה כשתסיימו:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> אפשר גם למחוק סוכנים, מאגרי וקטורים וארגזי כלים בנפרד דרך פורטל Foundry.

> **הערה על מודלים.** הקורס משתמש ב־ **Microsoft Foundry**. כדי לספק את כל המודלים. הוא **אינו**
> משתמש ב־ *GitHub Models*, שיצא משימוש ב־ **30 ביולי 2026** — Microsoft Foundry הוא נתיב ההעברה
> הרשמי. אם יש לכם קוד ישן שקורא ל-GitHub Models, הפנו אותו לפריסת מודל של Foundry
> במקום זאת.

התחילו ב־ [בחירת סוג סוכן](./lesson-1-agent-design/README.md#choosing-an-agent-type)
כדי להשוות בין סוכני prompt ו-agents מתארחים של Foundry, סביבת ההרצה של Microsoft Copilot **(בתצוגה מקדימה)** ב־
Foundry, ובין סוכני Microsoft 365 Copilot. הקורס משאיר את הלוגיקה של Developer Onboarding Agent
בקוד שלכם, בעוד Foundry מנהלת את האירוח שלו בסביבת ייצור.

כדי לראות את ההבדל בקוד, הריצו את המעבדה של [סוכן prompt שמור וסביבת הרצה מנוהלת](./lesson-2-agent-development/saved-agents/README.md). סוכן ה-prompt שמוגדר כברירת מחדל מחזיר רשימת משימות לקליטה. דוגמת סביבת ההרצה שומרת אותה בסביבת שיחה וקוראת אותה שוב בתור הבא. השתמשו ב־ [שיעור 4](./lesson-4-agentdeployment/README.md) במקום זאת, אם אתם רוצים ש-Foundry תריץ תהליך Python משלכם. בדקו את [טבלת הזמינות של Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) לפני בחירת מודל, כלי או סביבת ריצה בתצוגה מקדימה.

## 🗃️ שיעורים

| **שיעור**         | **תיאור**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [תכנון סוכנים](./lesson-1-agent-design/README.md)       | מבוא לתרחיש השימוש שלנו ב־"Developer Onboarding" Agent ולתכנון סוכנים יעילים  |
| [פיתוח סוכנים](./lesson-2-agent-development/README.md)  | באמצעות Microsoft Agent Framework (MAF), בנו מערך של סוכנים ייעודיים שיעזרו למפתחים חדשים בתהליך הקליטה.       |
| [הערכות סוכנים](./lesson-3-agent-evals/README.md)  | באמצעות Microsoft Foundry, בדקו את ביצועי סוכני ה-AI שלנו ולמדו כיצד לשפר אותם. |
| [פריסת סוכנים](./lesson-4-agentdeployment/README.md)   | באמצעות סוכנים מתארחים של Microsoft Foundry ו-OpenAI ChatKit, למדו כיצד לפרוס סוכן AI בסביבת ייצור.       |
| [סוכנים מתארחים בסביבת ייצור](./lesson-5-hosted-agents-production/README.md)   | הביאו סוכן מתארח לייצור ארגוני: סוכנים מתארחים לעומת מארחי יכולות, אחסון משלכם, זיכרון וממשל.       |
| [ארגז הכלים של Microsoft](./lesson-6-toolbox/README.md)   | הגדירו כלים פעם אחת ונהלו אותם באופן מרכזי: בנו ארגז כלים, השתמשו בו מסוכן דרך נקודת קצה אחת של MCP, ונהלו גרסאות של כלים בבטחה.       |
| [ריבוי סוכנים ו-A2A](./lesson-7-multi-agent-a2a/README.md)   | הרכיבו סוכנים כשירותים המחוברים ברשת: חשפו סוכן באמצעות פרוטוקול Agent-to-Agent הפתוח (A2A) וצרכו סוכן מרוחק כעמית.       |
| [סוכנים מתארחים ב-AKS שלכם (תצוגה מקדימה)](./lesson-8-hosted-agents-on-aks/README.md)   | הפעילו סוכן מתארח באשכול Kubernetes שאתם מפעילים: הביאו AKS משלכם, מודל תפעולי משותף, בדיקת מוכנות לאשכול ומדריך פריסה.       |
| [מיטוב סוכנים (תצוגה מקדימה)](./lesson-9-agent-optimizer/README.md)   | שפרו סוכן באמצעות מחזור עבודה מבוסס הערכה: חשבו ציון בסיס, תנו ל-Agent Optimizer להציע מועמדים, ואז בדקו והחילו את המועמד הטוב ביותר.       |
| [שגרות (תצוגה מקדימה)](./lesson-10-routines/README.md)   | הפעילו סוכן לפי לוח זמנים או בתגובה לאירוע, קראו את היסטוריית ההרצות ומחקו שגרות כדי להפסיק את צריכת האסימונים שלהן.       |
| [סוכני קול](./lesson-11-voice-agents/README.md)   | תנו לסוכן קול: צרו סוכן קול מנוהל, שוחחו איתו מ-Python ללא מיקרופון, ולמדו על זרימת האירועים, ההשהיה והאבטחה.       |
| [ניטור בסביבת ייצור](./lesson-12-production-monitoring/README.md)   | תפעלו סוכן לאחר השקתו: שלחו עקבות אל Application Insights, בצעו שאילתות באמצעות KQL ותנו ציונים לתעבורה חיה באמצעות הערכה רציפה (תצוגה מקדימה).       |
| [CI/CD לסוכנים](./lesson-13-agent-cicd/README.md)   | מנעו נסיגה בביצועי הסוכנים: הריצו הערכות ובדיקות עשן ב-GitHub Actions, וקידמו לסביבת הייצור גרסה שנבדקה.       |
| [זיכרון ומיומנויות (תצוגה מקדימה)](./lesson-14-memory-and-skills/README.md)   | העניקו לסוכן זיכרון לטווח ארוך בין שיחות, וארזו מיומנויות רב-פעמיות ומנוהלות בגרסאות שאפשר לצרף לסוכנים.       |


## אימות הדוגמאות

תהליך העבודה של [אימות הקורס](../../.github/workflows/smoke-test-hosted-agent.yml) פועל בבקשות משיכה, בדחיפות אל `main`ובאופן שבועי. ההרצה השבועית מזהה שינויים שמחוץ למאגר הזה, כולל תלויות, גרסאות חדשות של azd או של הרחבות Foundry, ותיעוד שהועבר. המשימות האלה זקוקות לגישה לרשת כדי להתקין חבילות, אך **לא לחשבון Azure, לפריסת מודל, ל-PAT או ל- `.env`**.

| בדיקה | שחזור מקומי |
| --- | --- |
| התנהגות דוגמאות Python ותאימות SDK | השתמשו בסביבת **סביבה וירטואלית נפרדת** בשורש המאגר (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, בהתאם לסביבת הריצה שלו), וגם ב- `lesson-4-agentdeployment/chatkit-server` (3.12). בכל אחת מהן הריצו `python -m pip install -r requirements.txt`, `python -m pip check`, ואז `python -m unittest discover -v -s tests`. |
| חוזים של המאגר | חלק מחבילת הבדיקות בשורש (`tests/test_repository_contracts.py`). הבדיקה נכשלת כאשר הגדרת azd מפנה לנקודת כניסה, לקובץ Dockerfile או לתיקיית פרויקט חסרים, קוראת משתנה שאינו מתועד, או כוללת חבילת בדיקות ש-CI אינו מריץ. היא גם סורקת את המקורות כדי לזהות מודלים שהוצאו משימוש, לקוחות ישנים ומזהים או סודות פעילים. |
| ממשק הקצה של ChatKit | מתוך `lesson-4-agentdeployment/chatkit-server/frontend`, הריצו `npm ci` ואת `npm run build` עם Node.js 22. |
| אריזת פריסה | CI מקמפל את Bicep האופציונלי של המרשם, בונה את תמונות Docker של הסוכן המתארח בשיעור 4 ושל סוכן AKS בשיעור 8 מתוך דרישות התלויות המקובעות שלהן, ובודק את `/readiness` בכל אחת מהן. הוא מריץ `azd ai agent doctor --local-only` עם נקודת קצה לבדיקה שאינה ניתנת לניתוב בכל `azure.yaml` בקורס (סביבת הרצה מתארחת ומנוהלת ו- [מתארח ב-AKS](./lesson-8-hosted-agents-on-aks/README.md) כרגע). בקשות משיכה משתמשות בגרסאות azd וההרחבות המקובעות (`.github/azd-extensions.txt`); ההרצה השבועית מתקינה גם את הגרסאות העדכניות באמצעות `azd ext install microsoft.foundry`. היא אינה פורסה סוכן. |
| תחביר תהליכי העבודה | CI מריץ את actionlint על תהליך העבודה של הקורס ועל תבניות הפריסה וההערכה של שיעור 13. להרצה מקומית, הריצו `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| פקודות azd המתועדות | `python .github/scripts/check_azd_docs.py` בודק דוגמאות Markdown ובלוקים של GitHub Actions `run:` ונכשל כאשר `azd` פקודה, פקודת משנה או דגל אינם קיימים ב-CLI המותקן. הריצו אותו לאחר התקנת ההרחבות המפורטות ב- `.github/azd-extensions.txt`; אין צורך להתחבר. |
| מחזור החיים של המודל | בהרצה השבועית, `python .github/scripts/check_model_lifecycle.py` משווה כל מודל שמופיע במקורות ללוח הזמנים של הוצאת המודלים משימוש ב- [Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). הוא מזהיר 180 יום לפני ההוצאה משימוש ונכשל 60 יום לפניה. |
| תיעוד ותחביר | CI מקמפל קובצי Python שנכללו במעקב ובודק נתיבים מקומיים, עוגנים וקישורים ציבוריים בקובצי Markdown של המקור. תרגומים שנוצרו אוטומטית אינם נערכים. |

**מה דורש Azure:** בדיקות מקומיות אינן יכולות לקבוע אם מודל זמין באזור שלכם, אם זהות יכולה לקרוא את הנתונים שלכם או אם סוכן מספק תשובה מועילה. כדי להריץ בדיקת עשן על פריסה **קיימת** הריצו את **אימות הקורס של Foundry ← הפעלת תהליך עבודה** ב- `main`. בחרו `hosted`, `prompt`, או `harness` וספקו את שם הסוכן המתאים. בדיקת/סביבת ההרצה מוודאת את סביבת הריצה השמורה, שולחת הנחיה דרך נקודת הקצה Responses של הסוכן, דורשת טקסט שהושלם ואינו ריק ומנקה את השיחה. הבדיקה של הסוכן המתארח משתמשת ב- [מקרי בדיקת העשן של שיעור 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). אף אחת מהמשימות אינה פורסה סוכן.

הגדירו את משתנה המאגר `FOUNDRY_PROJECT_ENDPOINT`, ואת הסודות `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` ו- `AZURE_SUBSCRIPTION_ID` עבור זהות GitHub מאוחדת באמצעות OIDC [עם](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) הרשאת **Foundry User** לפרויקט הבדיקה. שימוש במודלים ובכלים עשוי להיות כרוך בחיובים. השתמשו ב- [שיעור 3](./lesson-3-agent-evals/README.md) להערכת איכות; בדיקת עשן מוצלחת אינה ציון איכות.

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
[![בינה מלאכותית בקצה למתחילים](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP למתחילים](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![סוכני AI למתחילים](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### סדרת הבינה המלאכותית היוצרת
[![בינה מלאכותית יוצרת למתחילים](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![בינה מלאכותית יוצרת (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![בינה מלאכותית יוצרת (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![בינה מלאכותית יוצרת (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### למידה בסיסית
[![למידת מכונה למתחילים](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![מדעי הנתונים למתחילים](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![בינה מלאכותית למתחילים](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![אבטחת סייבר למתחילים](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![פיתוח אתרים למתחילים](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![האינטרנט של הדברים למתחילים](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![פיתוח XR למתחילים](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### סדרת Copilot
[![Copilot לתכנות בזוג עם AI](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot ל-C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![הרפתקת Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## תרומה לפרויקט

הפרויקט הזה מקבל בברכה תרומות והצעות. רוב התרומות מחייבות אתכם להסכים ל-
הסכם רישיון לתורמים (CLA) המצהיר שיש לכם את הזכות להעניק לנו, ושאתם אכן מעניקים לנו,
את הזכויות להשתמש בתרומה שלכם. לפרטים, בקרו בכתובת <https://cla.opensource.microsoft.com>.

כשאתם שולחים בקשת משיכה, בוט CLA יקבע באופן אוטומטי אם עליכם לספק
CLA ויעדכן את בקשת המשיכה בהתאם (למשל, בדיקת סטטוס או תגובה). פשוט פעלו לפי ההוראות
שסיפק הבוט. יהיה עליכם לעשות זאת פעם אחת בלבד עבור כל המאגרים שלנו המשתמשים ב-CLA.

הפרויקט הזה אימץ את [קוד ההתנהגות למיזמי קוד פתוח של Microsoft](https://opensource.microsoft.com/codeofconduct/).
למידע נוסף, ראו את [השאלות הנפוצות על קוד ההתנהגות](https://opensource.microsoft.com/codeofconduct/faq/) או
פנו אל [opencode@microsoft.com](mailto:opencode@microsoft.com) אם יש לכם שאלות או הערות נוספות.

## סימני מסחר

הפרויקט הזה עשוי לכלול סימני מסחר או סמלי לוגו של פרויקטים, מוצרים או שירותים. שימוש מורשה בסימני המסחר או בסמלי הלוגו של Microsoft
כפוף להנחיות ועליו לפעול בהתאם ל-
[הנחיות Microsoft לסימני מסחר ולמותג](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
שימוש בסימני מסחר או בסמלי לוגו של Microsoft בגרסאות ששונו של הפרויקט הזה אינו רשאי ליצור בלבול או לרמוז על חסות של Microsoft.
כל שימוש בסימני מסחר או בסמלי לוגו של צדדים שלישיים כפוף למדיניות של אותם צדדים שלישיים.

## קבלת עזרה

אם נתקעתם או שיש לכם שאלות על פיתוח אפליקציות AI, הצטרפו אלינו:

[Discord של Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

אם יש לכם משוב על המוצר או נתקלתם בשגיאות במהלך הפיתוח, בקרו בכתובת:

[![פורום המפתחים של Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->