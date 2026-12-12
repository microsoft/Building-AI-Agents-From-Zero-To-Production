# הריצו את אותה משימת קליטה עם שתי סביבות הרצה של הנחיות Foundry

ל [סוכן הנחיות שמור](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) יש שם וגרסה בפרויקט Foundry שלך. Foundry מפעילה את ההוראות שלו. הדבר שונה מדוגמת DevUI של שיעור 2, שבה Python מתזמר קריאות למודל, וגם מ [הסוכן המתארח של שיעור 4](../../lesson-4-agentdeployment/README.md), שבו Foundry מפעילה **את הקוד שלך**.

| נסו זאת | למה לצפות |
| --- | --- |
| [סביבת ברירת המחדל להרצת הנחיות](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | סוכן עם גרסה עונה על שאלה מתוך רשימת בדיקה. אין צורך במכולה, בתזמור מותאם אישית או בכלי מעטפת. |
| [מעטפת Microsoft Copilot (תצוגה מקדימה)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | עדיין מדובר בסוכן הנחיות. הוא יכול לכתוב את רשימת הבדיקה לסביבת העבודה המנוהלת שלו ולקרוא אותה בתור הבא. אין צורך להפעיל תמונת Docker או מעטפת מקומית. |

## 1. יצירת סוכן הנחיות ברירת מחדל

התקן את [התלויות שבספריית השורש](../../../../requirements.txt), היכנס באמצעות `az login`, והעתק את [`.env.example`](../../../../.env.example) אל `.env` בשורש המאגר. הגדר את `FOUNDRY_PROJECT_ENDPOINT` ואת `FOUNDRY_MODEL` ל **הפרויקט** נקודת הקצה ואת **שם הפריסה**. לזהות שלך דרושה הרשאת **Foundry User** לפרויקט הזה.

מתיקיית השורש של המאגר:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

חפש `Created onboarding-…, version …` שאחריה מופיעה רשימת בדיקה שאינה ריקה. הסקריפט יוצר סוכן בעל שם ייחודי, מתחיל שיחה, קורא לנקודת הקצה Responses של הסוכן ומוחק את השיחה ואת סוכן הדוגמה בעת היציאה. ה-SDK `allow_preview=True` מאפשר את **הלקוח שתחום לסוכן**; אך הוא אינו מפעיל את מעטפת Copilot. הקריאה הזו כרוכה בשימוש במודל. אם תפסיק את התהליך לפני הניקוי, מחק ב-Foundry רק את סוכן הדוגמה ששמו הודפס.

## 2. התנסות במעטפת Copilot המנוהלת (תצוגה מקדימה ציבורית)

השתמש ב **שם חדש לסוכן**: אי אפשר להוסיף את המעטפת או להסיר אותה באמצעות שינוי גרסה קיימת של סוכן במהלך התצוגה המקדימה הזו. בדוק תחילה את [האזורים והמודלים הנתמכים](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) הפריסה חייבת לתמוך בהסקה ובקריאה לכלים; פריסות של מודל משלך אינן נתמכות. לתצוגה המקדימה הזו אין SLA לייצור.

השתמש ב **פרויקט למידה קיים** ובפריסת מודל. התקן את [azd ואת ההרחבות של Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), היכנס באמצעות `azd auth login`, ופתח `managed-harness` במסוף. הפעל את התצוגה המקדימה עבור מעטפת זו:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

ב-Bash, השתמש ב `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. הגדר במפורש את סביבת azd: היא נפרדת מסביבת ה-Python של המאגר `.env`. החלף את מצייני המיקום שלמטה בערכים הקיימים שלך. אם `onboarding-checklist` כבר נמצא בשימוש, שנה את `name` של השירות ב `azure.yaml` לשם חדש לפני הפריסה.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

בדוק את הגרסה שפורסמה: ההגדרה שלה צריכה לכלול `kind: prompt`, `harness.type: microsoft_copilot_preview`, ולאפשר רק קריאת קבצים/וכתיבה בערכת הכלים של המעטפת.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

חפש את פעולות הקבצים במעקב התגובה, ולא רק טענה שנכתב קובץ. בפלט ה-SDK הן `function_call` פריטים כגון `create` ו `view`, כשאחרי כל אחד מהם מופיע `function_call_output`. התור השני חייב להשתמש באותה **שיחה**. שיחה חדשה מקבלת סביבת עבודה נפרדת ואינה יכולה לראות את הקובץ; זו אינה אחסון מסמכים קבוע. בקוד SDK, השתמש בנקודת הקצה Responses של **הסוכן** ובשיחה מפורשת בכל בקשה. נקודת הקצה Responses ברמת הפרויקט אינה חלופה שקולה במקרה הזה.

קריאה של רשימת הבדיקה בחזרה כטקסט שונה מהחזרת קובץ להורדה. כדי להחזיר קבצים שנוצרו או להשתמש ב-Toolbox, זהות **הסוכן** זקוקה גם היא להרשאת Foundry User בפרויקט; הענקת ההרשאה למפתח בלבד אינה מספיקה. המעבדה הזו אינה זקוקה לאף אחת מהיכולות האלה.

בסיום, הפעל את `azd ai agent delete` בתיקייה של הדוגמה הזו. בדוק את שם היעד בהודעת האישור; אל **ת** מחק את הפרויקט או את קבוצת המשאבים המשותפים. בסקריפט, `--no-prompt` נדרשת גם `--force` כהסכמה מפורשת. ראה [שימוש במעטפת Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) לקבלת המידע העדכני על מגבלות הכלים, הקבצים, הזהויות והתצוגה המקדימה.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->