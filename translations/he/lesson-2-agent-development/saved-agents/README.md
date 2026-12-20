# הריצו את אותה משימת קליטה באמצעות שתי סביבות זמן ריצה של הנחיות ב-Foundry

ל [סוכן הנחיות שמור](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) יש שם וגרסה בפרויקט Foundry שלך. Foundry מריץ את ההוראות שלו. הדבר שונה מדוגמת DevUI בשיעור 2, שבה Python מתזמר קריאות למודל, וכן מ־ [הסוכן המתארח של שיעור 4](../../lesson-4-agentdeployment/README.md), שבו Foundry מריץ את **הקוד שלך**.

| נסו זאת | למה לצפות |
| --- | --- |
| [סביבת זמן ריצה של הנחיות ברירת מחדל](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | סוכן בעל גרסה עונה על שאלה מתוך רשימת בדיקה. אין צורך במכולה, בתזמור מותאם אישית או בכלי רתמה. |
| [רתמת Microsoft Copilot (תצוגה מקדימה)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | עדיין מדובר בסוכן הנחיות. הוא יכול לכתוב את רשימת הבדיקה לסביבת העבודה המנוהלת שלו ולקרוא אותה בתור הבא. אין צורך להריץ תמונת Docker או רתמה מקומית. |

## 1. יצירת סוכן הנחיות ברירת מחדל

התקינו את [התלויות שבספריית השורש](../../../../requirements.txt), התחברו באמצעות `az login`, והעתיקו את [`.env.example`](../../../../.env.example) אל `.env` בשורש המאגר. הגדירו את `FOUNDRY_PROJECT_ENDPOINT` ואת `FOUNDRY_MODEL` לפי **הפרויקט** נקודת הקצה של הפרויקט ואת **שם הפריסה**. לזהות שלכם דרושה הרשאת **Foundry User** לפרויקט הזה.

משורש המאגר:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

חפשו את `Created onboarding-…, version …` ואחריו רשימת בדיקה שאינה ריקה. הסקריפט יוצר סוכן בשם ייחודי, מתחיל שיחה, קורא לנקודת הקצה Responses של הסוכן ומוחק את השיחה ואת סוכן הדוגמה עם סיום הפעולה. ה־SDK של `allow_preview=True` מאפשר את **הלקוח המשויך לסוכן**; אך אינו מאפשר את רתמת Copilot. בקריאה זו נעשה שימוש במודל. אם תפסיקו את התהליך לפני הניקוי, מחקו ב-Foundry רק את סוכן הדוגמה ששמו הודפס.

## 2. נסו את רתמת Copilot המנוהלת (תצוגה מקדימה ציבורית)

השתמשו ב־ **שם סוכן חדש**: אי אפשר להוסיף את הרתמה לסוכן קיים או להסיר אותה ממנו באמצעות שינוי של גרסת סוכן קיימת במהלך התצוגה המקדימה הזו. בדקו תחילה את [האזורים והמודלים הנתמכים](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) הפריסה חייבת לתמוך בהסקה ובקריאה לכלים; פריסות של מודל משלכם אינן נתמכות. לתצוגה המקדימה הזו אין SLA לייצור.

השתמשו ב־ **פרויקט למידה קיים** ובפריסת מודל. התקינו את [azd ואת ההרחבות של Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), התחברו באמצעות `azd auth login`, ופתחו את `managed-harness` במסוף. הפעילו את התצוגה המקדימה עבור אותה מעטפת:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

ב-Bash, השתמשו ב־ `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. הגדירו במפורש את סביבת azd: היא נפרדת מסביבת Python של המאגר, `.env`. החליפו את מצייני המיקום שלמטה בערכים הקיימים שלכם. אם `onboarding-checklist` כבר בשימוש, שנו את ה־ `name` של השירות בתוך `azure.yaml` לשם חדש לפני הפריסה.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

בדקו את הגרסה שפורסמה: ההגדרה שלה צריכה לכלול את `kind: prompt`, `harness.type: microsoft_copilot_preview`, ורק פעולות קריאה וכתיבה של קבצים צריכות להיות מופעלות בערכת הכלים של הרתמה. הדוגמה אינה זקוקה למעטפת, לגישה לאינטרנט, לסוכני משנה או לחיבור לכלי./מופעלות בערכת הכלים של הרתמה. הדוגמה אינה זקוקה למעטפת, לגישה לאינטרנט, לסוכני משנה או לחיבור לכלי.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

חפשו את פעולות הקבצים במעקב התגובה, ולא רק טענה שנכתב קובץ. בפלט של ה-SDK הן מופיעות כ־ `function_call` פריטים כגון `create` ו־ `view`, כשכל אחד מהם מלווה ב־ `function_call_output`. בתור השני יש להשתמש באותה **שיחה**. לשיחה חדשה יש סביבת עבודה נפרדת, והיא אינה יכולה לראות את הקובץ; אין זו אחסון מסמכים קבוע. בקוד SDK השתמשו בנקודת הקצה Responses של **הסוכן** ובשיחה מפורשת בכל בקשה. נקודת הקצה Responses ברמת הפרויקט אינה חלופית מתאימה כאן.

קריאה של רשימת הבדיקה כטקסט שונה מהחזרת קובץ להורדה. כדי להחזיר קבצים שנוצרו או להשתמש ב-Toolbox, גם לזהות **הסוכן** דרושה הרשאת Foundry User בפרויקט; הענקת ההרשאה למפתח בלבד אינה מספיקה. המעבדה הזו אינה זקוקה לאף אחת מהיכולות האלה.

כשתסיימו, הריצו את `azd ai agent delete` בתיקייה של הדוגמה הזו. בדקו את שם היעד בהודעת האישור; אל **ת** מחקו את הפרויקט המשותף או את קבוצת המשאבים. בסקריפט, `--no-prompt` נדרשת גם `--force` כהסכמה מפורשת. ראו [שימוש ברתמת Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) למידע עדכני על מגבלות הכלים, הקבצים, הזהויות והתצוגה המקדימה.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->