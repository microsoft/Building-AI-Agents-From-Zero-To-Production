# שיעור 11&#58; העניקו לסוכן שלכם קול באמצעות סוכני הקול של Foundry

> **מצב (נבדק מול Microsoft Learn ב&#45;10 בדצמבר 2026).** סוכני הקול של Microsoft Foundry **הם
> זמינים באופן כללי (GA)**. כמה רכיבים סביבם עדיין נמצאים ב **תצוגה מקדימה**: סוכני הקול GPT&#45;Live
> (`sub_protocol: live`), ה `microsoft-realtime-flash-1` מודל, קישורי SIP, קמפיינים טלפוניים,
> מסירה לאחר שיחה, סוכני משנה מוטמעים ו&#45;WebRTC&#46; השיעור הזה משתמש רק במסלול הזמין באופן כללי ומסמן כל רכיב של
> תצוגה מקדימה&#46; *תצוגה מקדימה* פירושה שאין הסכם רמת שירות, התכונות עשויות להשתנות, ו&#45;Microsoft אינה
> ממליצה להשתמש בכך בסביבת ייצור&#46;

> **מה אומת.** הורץ באופן חי ב&#45;10 בדצמבר 2026 מול פרויקט Foundry זמני&#58;
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), יצירת סוכן הקול המנוהל, ו
> באמצעות `voice_client.py` ו `--text` ו `--wav` (ברכה, הפעלת כלי, תמליל ושמע
> בחזרה). **לא הורץ:** `azd deploy` עד להשלמה (ראו את הסעיף האחרון), לקוח המיקרופון, הנתיב של העוטף המתארח ומגרש המשחקים&#46; הבדיקות הלא מקוונות רצות ב&#45;CI ללא חשבון Azure&#46;
> הגדרת Python מתיקיית השיעור&#58;

ב [שיעור 2](../lesson-2-agent-development/README.md) בניתם סוכני טקסט&#46; משתמשים רבים בעולם האמיתי לא
רוצים להקליד&#58; הם רוצים לדבר, בלי להשתמש בידיים, ולשמוע תשובה בתוך פחות משנייה&#46; סוכן **קול**
עושה בדיוק את זה&#46; בשיעור הזה תיצרו אחד באמצעות `azd` פקודה אחת, תפרסו אותו ותנהלו
איתו שיחה מ&#45;Python **ללא מיקרופון**.

## מה תלמדו

- במה שונה סוכן קול מסוכני הטקסט שבניתם קודם&#46;
- שתי הדרכים להפעיל אותו&#58; **מנוהל** (Foundry מארח את הכול) או **עוטף מתארח** (הקוד שלכם
  מייצר את התשובות).
- מה עושים המודל בזמן אמת, הקול, זיהוי התורות והגדרות התמלול&#46;
- איך לקוח מתחבר דרך WebSocket, ומהו סדר האירועים שמופיעים במהלך שיחה&#46;
- איך לבדוק באמצעות טקסט מוקלד או קובץ שמע מוקלט, ו (באופן אופציונלי) באמצעות מיקרופון&#46;
- עקרונות בסיסיים של השהיה, עלות, אזור ואבטחה&#46;

## דרישות מוקדמות

1. [שיעור 2](../lesson-2-agent-development/README.md) (אתם יודעים מה הם סוכן, הוראות וכלי).
2. פרויקט Microsoft Foundry באזור שבו סוכני קול זמינים (ראו
   [אזורים נתמכים](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   ואת דף **המודלים** של הפרויקט שלכם).
3. תפקיד **משתמש Foundry** בפרויקט (הוא מאפשר ליצור סוכנים ולהפעיל אותם).
4. כניסה ל&#45;Azure CLI (`az login`), **Azure Developer CLI (`azd`) גרסה 1&#46;37&#46;0 ואילך** עם התוסף
   `azure.ai.agents` ה **גרסה 1&#46;0&#46;0 ואילך** (השיעור הורץ עם azd 1&#46;40&#46;2 ועם התוסף בגרסה 1&#46;3&#46;1), ו
   **Python 3&#46;12 ואילך**.
5. **הערה על עלויות.** סוכני קול מחויבים לפי קלט ופלט של המודל בזמן אמת (אסימוני שמע), זיהוי
   דיבור עבור התמליל, וכן כל תכונת טלפון או אווטאר שתוסיפו&#46; שיחת בדיקה קצרה
   עולה סנטים; השארת הפעלה פתוחה אינה כרוכה בעלות כזו&#46; ראו
   [תמחור לסוכנים מבוססי קול](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

1&#46; סוכן קול או סוכן טקסט?

```powershell
cd lesson-11-voice-agents
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
cd lesson-11-voice-agents
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 1&#46; סוכן קול או סוכן טקסט?

סוכן **קול** הוא סוכן Foundry שסביבת הריצה שלו היא הפעלה חיה של **דיבור לדיבור** במקום מודל
בקשה ותגובה&#46; שמע זורם לשני הכיוונים דרך חיבור פתוח אחד&#46; Foundry מפעיל את
ההפעלה באמצעות **Voice Live**, השירות שמטפל בזיהוי דיבור, **ניהול תורות** (כלומר זיהוי
מתי הפסקתם לדבר), במודל ובסינתזת דיבור&#46;

| | סוכן טקסט (שיעור 2) | סוכן קול |
|---|---|---|
| קלט ופלט | טקסט, בקשה אחת ותגובה אחת | הזרמת שמע בשני הכיוונים (גם טקסט עובד) |
| חיבור | HTTPS (Responses API) | WebSocket אחד לכל שיחה |
| מי מחליט מתי תור מסתיים | אתם (אתם שולחים הודעה) | השירות (זיהוי תורות) |
| האם המשתמש יכול לקטוע? | לא | כן (השתלבות בדיבור) |
| בדיקה באמצעות `azd ai agent invoke` | כן | **לא.** זה לא לקוח קולי&#46; השתמשו במגרש המשחקים או בלקוח Voice Live, כמו זה שבשיעור הזה |
| מצב אינטראקציה | ניתן לשינוי | **קבוע בעת היצירה.** כדי לשנות, צרו סוכן נוסף |

קיימות שתי **ארכיטקטורות** &#46; השירות בוחר אחת בהתאם למודל שבחרתם&#58;

| ארכיטקטורה | זרימה | בחרו בה כאשר |
|---|---|---|
| **דיבור טבעי לדיבור** (מודל בזמן אמת) | שמע נכנס, מודל, שמע יוצא | אתם רוצים שיחה טבעית ככל האפשר ובזמן השהיה מינימלי&#46; השיעור הזה משתמש בה |
| **מדורג** | זיהוי דיבור, מודל טקסט, סינתזת דיבור | אתם זקוקים למודל טקסט, לשליטה מלאה בתמלול או בקולות Azure, ומוכנים לקבל השהיה ארוכה יותר |

## 2&#46; עוטף מנוהל או מתארח?

| אפשרות | היכן הלוגיקה שלכם פועלת | מצב | השתמשו בה כאשר |
|---|---|---|---|
| **סוכן קול מנוהל** (`kind: prompt-voice`, `modelType: managed`) | Foundry&#46; ללא קוד, ללא קונטיינר, **וללא פריסת מודל משלכם** | זמין באופן כללי | הוראות וכלים מספיקים&#46; **השיעור הזה** |
| סוכן קול מנוהל עם מודל משלכם (`modelType: self_deployed`) | Foundry, בפריסה שיצרתם | זמין באופן כללי | עליכם להשתמש בפריסה משלכם (מכסה, תאימות, מודל טקסט מדורג) |
| **עוטף קול מתארח** (`conversationEngine: { type: hosted_agent }`) | הסוכן המתארח שלכם ([שיעור 4](../lesson-4-agentdeployment/README.md)) מייצר את טקסט התשובה; עוטף קולי מוסיף דיבור | עיינו במאמר Learn&#58; חלקים ממנו מסומנים כתצוגה מקדימה | הלוגיקה שלכם זקוקה לקוד מותאם אישית, למשל מסגרת עבודה או גישה לנתונים פרטיים |

שתי האפשרויות המנוהלות מספקות לכם אותה חוויית לקוח&#46; העוטף המתארח מוסיף שני שירותים ב
`azure.yaml` (היעד המתארח ועוטף קולי שמצביע עליו באמצעות `conversationEngine`)&#46; השיעור הזה
לא פורס אותו; התחילו ב
[מדריך ב&#45;Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3&#46; ההגדרות שמעצבות שיחה

| הגדרה | מה היא עושה | בשיעור הזה |
|---|---|---|
| **מודל** (`model.id`) | מודל הדיבור בזמן אמת&#46; עם `modelType: managed`, ה **שירות** מארח אותו | `gpt-realtime-2.1` |
| **קול** (`voice`, או `audio.output.voice`) | איך הסוכן נשמע&#46; קולות Azure סטנדרטיים כגון `en-US-AvaNeural` | `en-US-AvaNeural` |
| **זיהוי תורות** (`audio.input.turnDetection`) | מתי המתקשר סיים לדבר&#46; מופעל כברירת מחדל&#46; הסוגים כוללים `server_vad` (מבוסס שתיקה), `semantic_vad` ואת הסוגים הסמנטיים של Azure | ברירת מחדל |
| **תמלול** (`audio.input.transcription`) | טקסט של דברי המתקשר, לצורך רישום והצגה&#46; שם של מודל *כגון* כמו `azure-speech`, ולא של פריסה | ברירת מחדל |
| **ברכה** (`greeting`) | מה שהסוכן אומר כאשר הפעלה מתחילה | תבנית |
| **הוראות** | הנחיות קוליות הן קצרות&#58; אישיות, סביבה (&#34;בשיחה&#34;), טון, יעד, כללי הגנה | ראו `azure.yaml` |
| **כלים** (`tools`) | פונקציות שהסוכן יכול להפעיל&#46; הלקוח שלכם מפעיל `function` כלי ומחזיר את התוצאה | `get_onboarding_checklist` |
| **פורמט שמע** | ברירת מחדל של PCM מונו, 16 סיביות, 24 קילו־הרץ | זהה |

פתחו `azure.yaml` בתיקייה הזאת&#46; כל מה שהגדרתם לעיל נמצא בבלוק שירות אחד, ללא קוד&#46;
Learn מציג את הרשימה המלאה של השדות המתקדמים
[הגדרת סוכן קול](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **בחרו את המודל כשפרטי לוח הזמנים להוצאה משימוש פתוחים.** מודלים בזמן אמת יוצאים משימוש לפי
> לוח זמנים שפורסם&#46; ב&#45;10 בדצמבר 2026, Learn ציין את `gpt-realtime` (2025-08-28) כמועמד להוצאה משימוש ב&#45;2 במרץ 2027 (מחליף
> `gpt-realtime-2.1`), `gpt-realtime-mini` ב&#45;15 ביוני 2027 (מחליף `gpt-realtime-2.1-mini`) ו
> `gpt-live-1` ב&#45;10 בספטמבר 2027 (מחליף `gpt-live-1.1`)&#46; ה `azd` עזרה עדיין מציגה את
> `gpt-realtime` כברירת מחדל, ולכן בשיעור הזה ההגדרה נקבעת `gpt-realtime-2.1` במפורש&#46; בדקו את
> [לוח הזמנים להוצאה משימוש של המודל](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> לפני שתבנו&#46; מדיניות הקורס בנושא `gpt-5.1` לסוכני טקסט אינה חלה על מודלים בזמן אמת&#46; אלה
> משפחות מודלים נפרדות, עם תאריכים משלהן&#46;

## 4&#46; יצירה ופריסה של סוכן הקול

`azd ai agent init --kind prompt-voice` יוצר עבורכם את המניפסט&#46; המאגר הזה כבר כולל את
התוצאה, עם ההוראות, הברכה והכלי של Dev Buddy, כך שאפשר לדלג על `init` ולהשתמש ב `azure.yaml` כפי שהוא&#46;
כדי לראות מה `init` יוצר, הריצו אותו בתיקיית עבודה ריקה וזמנית&#58;

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

הפקודה כותבת את `kind: prompt-voice`, `modelType: managed`, `model.id` ואת `voice`&#46; ה `--voice`
דגל מיועד רק ל **סוכני קול חדשים&#58; כדי לשנות קול בהמשך, ערכו את** &#46; שימו לב ש `azure.yaml`מול `init` פרויקט קיים כותב גם את נקודת הקצה של הפרויקט אל
&#46; אל תבצעו commit לקובץ הזה כשהוא מכיל את נקודת הקצה האמיתית שלכם `azure.yaml`בתוכו&#46;
כדי לפרוס את הסוכן שבשיעור הזה, העתיקו את

לתיקייה ריקה, ואז הריצו `azure.yaml` ובחרו את הפרויקט שלכם, או ציינו פרויקט קיים&#46; השלבים הבאים מניחים שאתם נמצאים בתוך תיקייה `azd ai agent init`
שה
בה מגדיר את `azure.yaml` השירות ואת סביבת azd&#58; `dev-onboarding-voice` נחוץ רק כאשר הפרויקט עדיין לא קיים; אם משתמשים מחדש בפרויקט קיים,

```powershell
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

```bash
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

`azd provision` דלגו עליו&#46; בפלט של נקודת הקצה חפשו כתובת
שמסתיימת ב `endpoints.voice` זו כתובת ה&#45;WebSocket של פרוטוקול הקול&#46; `/endpoint/protocols/voice?api-version=v1`.
5&#46; התחברות מ&#45;Python ללא מיקרופון

## פותח WebSocket של Voice Live אל הסוכן שלכם באמצעות ערכת הפיתוח של Foundry

`voice_client.py` ובאמצעות פרטי הכניסה שלכם
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) &#46; נחוצים רק נקודת הקצה של הפרויקט ושם הסוכן&#58;
(`DefaultAzureCredential`)הלקוח מדפיס את הברכה, שולח את השאלה שלכם, משיב מקומית לכל קריאה לכלי, ומדפיס את התמליל,

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:VOICE_AGENT_NAME = "dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export VOICE_AGENT_NAME="dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

את כמות השמע שהתקבלה, את הזמן עד להגעת השמע הראשון ואת סוגי האירועים שהתקבלו&#46; כדי לשלוח לו הקלטה
כשאלה כאילו הגיעה ממיקרופון, העבירו קובץ WAV מונו, 16 סיביות, 24 קילו־הרץ באמצעות
; הלקוח `--wav question.wav`מזרים אותו במהירות בזמן אמת, ולאחריו שנייה של שקט כדי שזיהוי התורות יבחין שהפסקתם לדבר&#46;
רצף האירועים

### אין צורך לשנן את הפרוטוקול, אבל הכרת הסדר תעזור לכם לאתר ולפתור בעיות&#58;

שלב

| אירוע | משרת ללקוח, אלא אם צוין אחרת (משמעות) | ההפעלה נפתחה עם ההגדרות של הסוכן שלכם |
|---|---|---|
| 1 | `session.created`, `session.updated` | , ואז |
| 2 | `response.created`ו `response.output_audio.delta` הברכה מושמעת `response.output_audio_transcript.*` | ו |
| 3 | `conversation.item.create` מלקוח לשרת `response.create` (אתם שולחים תור מוקלד&#46; עם שמע, אתם שולחים במקום זאת) | במקום זאת `input_audio_buffer.append` זיהוי התורות הבחין שהתחלתם לדבר ושעצרתם |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | שמע בלבד (הטקסט של מה שאמרתם) |
| 5 | `conversation.item.input_audio_transcription.completed` | הסוכן מבקש להפעיל את הכלי שלכם&#46; אתם משיבים באמצעות פריט |
| 6 | `response.function_call_arguments.done` | ו `function_call_output` רבים `response.create` |
| 7 | `response.output_audio.delta` (התשובה המדוברת, בקטעים קטנים שאותם משמיעים עם הגעתם), `response.output_audio_transcript.done` | התור הסתיים&#46; |
| 8 | `response.done` | הוא `status` , או מסביר מדוע לא `completed`&#46; |

כל התוכן הוא טקסט JSON ב-WebSocket אחד; האודיו מקודד ב-base64 בתוכו `delta`.
אותם אירועים, ולכן ה-SDK חושף אותם כאובייקטים מטיפוסים מוגדרים.

## 6. אופציונלי: שימוש במיקרופון

`voice_mic.py` מזרים את המיקרופון שלך לסוכן ומשמיע את התשובה, עם אפשרות לקטוע אותו (כשאתה מדבר,
האודיו שבתור מושמט). השתמש באוזניות כדי שהסוכן לא ישמע את עצמו.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> השלב הזה **אופציונלי ולא נבדק** בקורס הזה: למחשב הבדיקה לא הייתה חומרת שמע. אם
> משהו לא פועל כראוי, בדוק את אותו סוכן במגרש המשחקים של פורטל Foundry (**בנה > סוכנים >** את הסוכן שלך **> פתח
> במגרש המשחקים**) כדי להבחין בין בעיה בלקוח לבעיה בסוכן.

## 7. השהיה, עלות, אזורים ואבטחה

- **השהיה.** שיחה טבעית מחייבת שהאודיו הראשון יגיע בתוך פחות משנייה. הלקוח מדפיס את
  *הזמן עד לאודיו הראשון*. קריאות לכלים מוסיפות זמן, לכן הקפד שהכלים יהיו מהירים והשתמש בתגובה ביניים (קצרה כמו
  "רגע אחד") עבור פעולות איטיות. ארכיטקטורה מדורגת מוסיפה שלב נוסף בכל שלב.
- **עלות.** החיובים נקבעים לפי אסימוני אודיו ושירותי הדיבור, כך שגם הפעלה ארוכה ושקטה עדיין
  עולה כסף. סגור הפעלות שכבר אינך זקוק להן. האירוע `response.done` יכול לכלול עלות משוערת שה
  לקוח מדפיס. התייחס אליה כהערכה, לא כחשבון.
- **אזורים ומודלים.** הזמינות תלויה באזור הפרויקט, במודל, בקול ובמינוי.
  בדוק את דף **המודלים** בפורטל, ולא רק את השיעור הזה.
- **אבטחה.** לעולם אל תכלול מפתחות או אסימונים בדף אינטרנט או באפליקציה לנייד. לקוח Python מתחבר באמצעות
  זהות Microsoft Entra ID שלך. אפליקציית דפדפן צריכה לקבל פרטי התחברות קצרי-תוקף מ **השרת
  האחורי שלך**, שמחזיק בזהות ובתפקיד Foundry User. אל תרשום ביומן אודיו מלא או תמלילים:
  קול יכול לזהות אדם, ולכן `.gitignore` מחריג `*.wav`.
- **אמצעי הגנה.** ציין בהוראות שלך שהסוכן לא צריך לבקש סיסמאות או אסימונים, כפי שנעשה בהוראות של
  השיעור הזה, והוסף מדיניות בטיחות תוכן כמו בשיעור [5](../lesson-5-hosted-agents-production/README.md).

## 8. ניקוי

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

הוסף `--force` מכיוון שסוכן עם הפעלות פעילות או מהזמן האחרון לא יימחק אחרת. מחק את הקבצים המקומיים
`reply.wav` . אם `azd` יצרת עבורך פרויקט ייעודי, `azd down` מסיר את **כל קבוצת
המשאבים**: לעולם אל תריץ זאת מול פרויקט שמשותף לך עם אחרים.

## פתרון בעיות

| תסמין | סיבה | תיקון |
|---|---|---|
| `azd ai agent invoke` מציג הודעה שאינו יכול להתחיל שיחת קול | סוכני קול אינם סוכני טקסט | השתמש ב `voice_client.py` או במגרש המשחקים |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | המשתנה חסר | הגדר אותו לנקודת הקצה של הפרויקט (באמצעות `/api/projects/<project>`) |
| `Could not get an access token` | לא מחובר | הרץ `az login` |
| `403` או שמתקבלת שגיאת הרשאה בעת החיבור | התפקיד חסר | בקש הקצאה של התפקיד **Foundry User** בפרויקט |
| המודל או הקול נדחים בעת הפריסה | אינם זמינים באזור שלך | בחר מודל או קול אחר בדף **המודלים** בפורטל, או בחר אזור אחר |
| `needs 24 kHz, 16-bit, mono PCM` | פורמט WAV שגוי | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| הסוכן מסיים בלי אודיו | הוסרה מודליות פלט האודיו | השאר את `outputModalities` כברירת מחדל או כלול את `audio` |
| אין תמליל של מה שאמרת | התמלול מושבת | הגדר את `audio.input.transcription.model` ל `azure-speech` |
| הסוכן ממשיך לענות לעצמו | הרמקולים משמיעים קול למיקרופון | השתמש באוזניות |
| `Timed out waiting for the agent` | כלי איטי או חוסר בקיבולת | הגדל את `--timeout`, ובדוק את הכלי |

## מה נבדק

נבדק בפועל, עם `azure-ai-projects` 2.11.0 והמודל המנוהל `gpt-realtime-2.1` (לא נדרש מודל
משלך שנפרס):

- **`azd ai agent init`** עם `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  נוצר מבנה המניפסט שבו נעשה שימוש כאן (`modelType: managed`, `model.id`, ברמה העליונה `voice`). הוא כותב את
  נקודת הקצה האמיתית של הפרויקט שלך בקובץ שנוצר `azure.yaml`, לכן אל תכלול את הקובץ הזה במאגר הקוד.
- **`azd deploy`** קיבל את המניפסט והגיע לשלב "Deploying voice agent", אך במחשב הבדיקה הוא
  נכשל שלוש פעמים עם השגיאה `AzureDeveloperCLICredential: exit status 1`: בקשת אסימון איטית `az` חרגה ממגבלת הזמן הקצרה להתחברות של azd. יצרנו את אותה גרסת סוכן באמצעות Python SDK במקום זאת
  עם אותו מודל, אותן הוראות, אותה ברכה ואותו כלי
  (`agents.create_version` עם אותם מודל, הוראות, ברכה וכלי). אם נתקלת בשגיאה הזו,
  חמם את החיבור באמצעות `az account get-access-token`, ואז נסה שוב. הקורס הזה לא אישר פריסה נקייה באמצעות azd.
- **`--text "What should I do on day two?"`**: הברכה התקבלה כאודיו (לאחר כ-9 שניות), הסוכן קרא ל
  `get_onboarding_checklist` באמצעות `{"day": 2}`, הקריא בחזרה את שלושת הפריטים והזרים כ-14 שניות של אודיו
  עם תמליל. הזמן עד לאודיו הראשון היה 0.78 שניות, כולל קריאת הכלי. כ-120 אירועים, בעיקר
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` ו `response.output_item.added`. השירות דיווח על כ-
  0.013 דולר עבור התור (כהערכה).
- **`--wav`** עם קובץ מונו בקצב 24 kHz שהוזרם בזמן אמת: הסוכן השיב וקרא לכלי
  (האודיו הראשון התקבל לאחר 1.5 שניות), אבל הלקוח הדפיס `Heard: (nothing)`, ולכן לא התקבל תמליל של הקלט
  באותה הפעלה. התייחס לתמליל של הדיבור שלך כאל מידע שלא אומת.
- ניקוי: הסוכן נמחק באמצעות force, ולאחר מכן רשימה הראתה שלא נותרו סוכנים.

## מקורות

- [מדריך להתחלה מהירה: יצירת סוכן prompt מבוסס קול](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [הגדרת סוכן קול](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [סוכנים ב-Microsoft Foundry (סוכני קול, תכונות זמינות כללית ותצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [פריסת סוכן קול מתארח](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [תמחור לסוכנים מבוססי קול](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [אזורים ומגבלות נתמכים](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [לוח הזמנים להוצאת מודלים משימוש](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## השלבים הבאים

- חזרה אל [שיעור 2: בניית סוכנים](../lesson-2-agent-development/README.md).
- הבא, [שיעור 12: ניטור סוכנים בסביבת ייצור](../lesson-12-production-monitoring/README.md). תרשימי קול
  כמו השהיית החיבור דורשים את Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->