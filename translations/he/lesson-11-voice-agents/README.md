# שיעור 11: תנו לסוכן שלכם קול עם סוכני הקול של Foundry

> **מצב (נבדק מול Microsoft Learn ב־10 בדצמבר 2026).** Microsoft Foundry **סוכני הקול זמינים
> באופן כללי (GA)**. כמה רכיבים סביבם עדיין נמצאים ב **תצוגה מקדימה**: סוכני קול GPT-Live
> (`sub_protocol: live`), ה `microsoft-realtime-flash-1` המודל, קישורי SIP, קמפיינים טלפוניים,
> מסירה לאחר שיחה, תתי־סוכנים מוטמעים ו־WebRTC. בשיעור הזה נעשה שימוש רק במסלול הזמין באופן כללי, וכל רכיב
> בתצוגה מקדימה מסומן. *תצוגה מקדימה* פירושו שאין הסכם רמת שירות, התכונות עשויות להשתנות, ו־Microsoft אינה
> ממליצה להשתמש בו בסביבת ייצור.

> **מה אומת.** הופעל בזמן אמת ב־10 בדצמבר 2026 מול פרויקט Foundry זמני:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), יצירת סוכן הקול המנוהל
> סוכן קול, וכן `voice_client.py` עם `--text` ועם `--wav` (ברכה, קריאת כלי, תמליל ושמע
> בחזרה). **לא הורץ:** `azd deploy` עד להשלמה (עיינו בסעיף האחרון), לקוח המיקרופון, נתיב
> המעטפת המתארחת וה־playground. הבדיקות הלא־מקוונות רצות ב־CI ללא חשבון Azure.

ב [שיעור 2](../lesson-2-agent-development/README.md) בניתם סוכני טקסט. משתמשים רבים בעולם האמיתי לא
רוצים להקליד: הם רוצים לדבר, ללא ידיים, ולשמוע תשובה בתוך פחות משנייה. סוכן **קולי**
עושה בדיוק את זה. בשיעור הזה תיצרו אחד באמצעות `azd` פקודה, תפרסו אותו ותנהלו
איתו שיחה מ־Python **ללא מיקרופון**.

## מה תלמדו

- במה סוכן קולי שונה מסוכני הטקסט שבניתם קודם.
- שתי הדרכים להפעיל אותו: **מנוהל** (Foundry מארח הכול) או **מעטפת מתארחת** (הקוד שלכם
  יוצר את התשובות).
- מה עושים הגדרות המודל בזמן אמת, הקול, זיהוי התורות והתמלול.
- איך לקוח מתחבר דרך WebSocket, ובאיזה סדר מופיעים האירועים בשיחה.
- איך לבדוק באמצעות טקסט מוקלד או קובץ שמע מוקלט, ו (באופן אופציונלי) באמצעות מיקרופון.
- יסודות השהיה, עלות, אזור ואבטחה.

## דרישות מוקדמות

1. [שיעור 2](../lesson-2-agent-development/README.md) (אתם יודעים מה הם סוכן, הוראות וכלי).
2. פרויקט Microsoft Foundry באזור שבו סוכני קול זמינים (עיינו ב
   [אזורים נתמכים](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   ובדף **מודלים** של הפרויקט שלכם).
3. תפקיד **משתמש Foundry** בפרויקט (מאפשר לכם ליצור סוכנים ולקרוא להם).
4. התחברות ל־Azure CLI (`az login`), **Azure Developer CLI (`azd`) בגרסה 1.37.0 ואילך** עם
   `azure.ai.agents` התוסף **בגרסה 1.0.0 ואילך** (השיעור הורץ עם azd 1.40.2 ועם התוסף 1.3.1), וכן
   **Python 3.12 ואילך**.
5. **הערת עלות.** סוכני קול מחויבים לפי קלט ופלט של מודל בזמן אמת (אסימוני שמע), זיהוי
   דיבור עבור התמליל, וכל תכונות טלפון או אווטאר שתוסיפו. שיחת בדיקה קצרה
   עולה סנטים; השארת הפעלה פתוחה אינה עולה. ראו
   [תמחור לסוכנים מבוססי קול](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

הגדירו Python מתיקיית השיעור:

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

## 1. סוכן קול או סוכן טקסט?

סוכן **קולי** הוא סוכן Foundry שסביבת הריצה שלו היא הפעלת **דיבור־לדיבור** בזמן אמת במקום
בקשה ותגובה. השמע זורם בשני הכיוונים דרך חיבור פתוח אחד. Foundry מפעילה את
ההפעלה באמצעות **Voice Live**, השירות שמטפל בזיהוי דיבור, **בניהול תורות** (כלומר, יודע
מתי הפסקתם לדבר), במודל ובסינתזת דיבור.

| | סוכן טקסט (שיעור 2) | סוכן קול |
|---|---|---|
| קלט ופלט | טקסט, בקשה אחת ותגובה אחת | הזרמת שמע לשני הכיוונים (גם טקסט עובד) |
| חיבור | HTTPS (Responses API) | WebSocket אחד לכל שיחה |
| מי קובע מתי תור מסתיים | אתם (אתם שולחים הודעה) | השירות (זיהוי תורות) |
| האם המשתמש יכול להפריע? | לא | כן (קטיעה באמצע דיבור) |
| בדיקה באמצעות `azd ai agent invoke` | כן | **לא.** הוא אינו לקוח קולי. השתמשו ב־playground או בלקוח Voice Live כמו זה שב |
| מצב האינטראקציה | ניתן לשינוי | **קבוע בעת היצירה.** כדי לעבור, צרו סוכן נוסף |

שתי **ארכיטקטורות** קיימות. השירות בוחר אחת בהתאם למודל שבחרתם:

| ארכיטקטורה | זרימה | בחרו בה כאשר |
|---|---|---|
| **דיבור־לדיבור מקורי** (מודל בזמן אמת) | שמע נכנס, מודל, שמע יוצא | אתם רוצים שיחה טבעית ככל האפשר ובעלת השהיה נמוכה ביותר. בשיעור הזה משתמשים באפשרות זו |
| **מדורג** | זיהוי דיבור, מודל טקסט, סינתזת דיבור | אתם זקוקים למודל טקסט, לשליטה מלאה בתמלול או בקולות Azure, ומוכנים לקבל השהיה גבוהה יותר |

## 2. מעטפת מנוהלת או מתארחת?

| אפשרות | היכן הלוגיקה שלכם פועלת | מצב | מתי להשתמש |
|---|---|---|---|
| **סוכן קול מנוהל** (`kind: prompt-voice`, `modelType: managed`) | Foundry. ללא קוד, ללא מכל, **וללא פריסת מודל משלכם** | GA | הוראות וכלים מספיקים. **השיעור הזה** |
| סוכן קול מנוהל עם מודל משלכם (`modelType: self_deployed`) | Foundry, בפריסה שיצרתם | GA | עליכם להשתמש בפריסה משלכם (מכסה, תאימות, מודל טקסט מדורג) |
| **מעטפת קול מתארחת** (`conversationEngine: { type: hosted_agent }`) | הסוכן המתארח שלכם ([שיעור 4](../lesson-4-agentdeployment/README.md)) יוצר את טקסט התשובה; מעטפת קול מוסיפה דיבור | בדקו את המאמר ב־Learn: חלקים ממנו מסומנים כתצוגה מקדימה | הלוגיקה שלכם זקוקה לקוד מותאם אישית, כגון מסגרת עבודה או גישה לנתונים פרטיים |

שתי האפשרויות המנוהלות מספקות אותה חוויית לקוח. המעטפת המתארחת מוסיפה שני שירותים ב
`azure.yaml` (היעד המתארח ומעטפת קול שמצביעה אליו באמצעות `conversationEngine`). בשיעור הזה
לא פורסים אותה; התחילו ב
[המדריך ב־Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. ההגדרות שמעצבות שיחה

| הגדרה | מה היא עושה | בשיעור הזה |
|---|---|---|
| **מודל** (`model.id`) | מודל הדיבור בזמן אמת. עם `modelType: managed`, ה **שירות** מארח אותו | `gpt-realtime-2.1` |
| **קול** (`voice`, או `audio.output.voice`) | איך הסוכן נשמע. קולות Azure סטנדרטיים כגון `en-US-AvaNeural` | `en-US-AvaNeural` |
| **זיהוי תורות** (`audio.input.turnDetection`) | מתי המתקשר סיים לדבר. מופעל כברירת מחדל. הסוגים כוללים `server_vad` (מבוסס שתיקה), `semantic_vad` ואת הסוגים הסמנטיים של Azure | ברירת מחדל |
| **תמלול** (`audio.input.transcription`) | טקסט של דברי המתקשר, עבור יומנים ותצוגה. שם מודל *כגון* כמו `azure-speech`, ולא פריסה | ברירת מחדל |
| **ברכה** (`greeting`) | מה שהסוכן אומר עם תחילת הפעלה | תבנית |
| **הוראות** | הנחיות קוליות קצרות: אישיות, סביבה (״בשיחה״), טון, מטרה, כללי הגנה | ראו `azure.yaml` |
| **כלים** (`tools`) | פונקציות שהסוכן יכול לקרוא להן. הלקוח שלכם מפעיל `function` כלי ומחזיר את התוצאה | `get_onboarding_checklist` |
| **פורמט שמע** | PCM מונו, 16-bit, 24 kHz כברירת מחדל | זהה |

פתחו `azure.yaml` בתיקייה הזו. כל מה שהגדרתם לעיל נמצא בבלוק שירות אחד, ללא קוד.
Learn מפרט את הרשימה המלאה של שדות מתקדמים
[הגדרת סוכן קול](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **בחרו מודל כשפרטי לוח הזמנים להוצאה משימוש פתוחים.** מודלים בזמן אמת יוצאים משימוש לפי לוח זמנים שפורסם
> . ב־10 בדצמבר 2026, Learn הציג את `gpt-realtime` (2025-08-28) כמוצא משימוש ב־2 במרץ 2027 (תחליף
> `gpt-realtime-2.1`), `gpt-realtime-mini` ב־15 ביוני 2027 (תחליף `gpt-realtime-2.1-mini`) וכן
> `gpt-live-1` ב־10 בספטמבר 2027 (תחליף `gpt-live-1.1`). ה `azd` עזרה עדיין מציגה את
> `gpt-realtime` כברירת המחדל שלו, לכן השיעור הזה מגדיר את `gpt-realtime-2.1` במפורש. בדקו את
> [לוח הזמנים להוצאה משימוש של המודל](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> לפני שתתחילו. מדיניות הקורס לגבי `gpt-5.1` סוכני טקסט אינה חלה על מודלים בזמן אמת. אלה
> משפחות מודלים נפרדות עם תאריכים משלהן.

## 4. יצירה ופריסה של סוכן הקול

`azd ai agent init --kind prompt-voice` יוצר עבורכם את המניפסט. המאגר הזה כבר כולל את
התוצאה עם ההוראות, הברכה והכלי של Dev Buddy, כך שתוכלו לדלג על `init` ולהשתמש ב `azure.yaml` כפי שהוא.
כדי לראות מה `init` יוצר, הפעילו אותו בתיקיית טיוטה ריקה:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

הפקודה כותבת את `kind: prompt-voice`, `modelType: managed`, `model.id` ואת `voice`. ה `--voice`
הדגל מיועד רק ל **סוכני קול** חדשים: כדי לשנות קול מאוחר יותר, ערכו את `azure.yaml`. שימו לב ש `init` מול
פרויקט קיים גם כותב את נקודת הקצה של הפרויקט אל `azure.yaml`. אל תבצעו commit לקובץ הזה כאשר מופיעה בו נקודת הקצה האמיתית שלכם
.

כדי לפרוס את הסוכן של השיעור הזה, העתיקו את `azure.yaml` לתיקייה ריקה ואז הריצו `azd ai agent init`
ובחרו את הפרויקט שלכם, או הצביעו על פרויקט שכבר יש לכם. השלבים שלהלן מניחים שאתם נמצאים בתוך
תיקייה ש `azure.yaml` מגדיר בה את `dev-onboarding-voice` השירות וסביבת azd:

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

`azd provision` נדרש רק כאשר הפרויקט עדיין לא קיים; אם משתמשים בפרויקט קיים,
דלגו עליו. בפלט נקודת הקצה חפשו `endpoints.voice` שמסתיימת ב `/endpoint/protocols/voice?api-version=v1`.
זו כתובת ה־WebSocket של פרוטוקול הקול.

## 5. התחברות מ־Python ללא מיקרופון

`voice_client.py` פותח WebSocket של Voice Live אל הסוכן שלכם באמצעות SDK של Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) וההתחברות שלכם
(`DefaultAzureCredential`). הוא זקוק רק לנקודת הקצה של הפרויקט ולשם הסוכן:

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

הלקוח מדפיס את הברכה, מריץ את השאלה שלכם, עונה לכל קריאת כלי באופן מקומי ומדפיס את התמליל,
כמה שמע התקבל, הזמן עד לשמע הראשון וסוגי האירועים שהתקבלו. כדי שישמע הקלטה
כאילו היא מגיעה ממיקרופון, העבירו קובץ WAV מונו של 24 kHz, 16-bit באמצעות `--wav question.wav`; הלקוח
מזרים אותו במהירות אמת, ולאחר מכן מוסיף שנייה של שקט כדי שזיהוי התורות יבחין שהפסקתם לדבר.

### זרימת האירועים

אין צורך לשנן את הפרוטוקול, אבל הכרת הסדר תעזור לכם לאתר באגים:

| שלב | אירוע (מהשרת ללקוח, אלא אם צוין אחרת) | משמעות |
|---|---|---|
| 1 | `session.created`, `session.updated` | ההפעלה נפתחה עם ההגדרות של הסוכן שלכם |
| 2 | `response.created`, לאחר מכן `response.output_audio.delta` ו `response.output_audio_transcript.*` | הברכה מושמעת |
| 3 | `conversation.item.create` ו `response.create` (מהלקוח לשרת) | אתם שולחים תור מוקלד. עם שמע שולחים במקום זאת את `input_audio_buffer.append` במקום זאת |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | זיהוי התורות זיהה שהתחלתם והפסקתם לדבר (שמע בלבד) |
| 5 | `conversation.item.input_audio_transcription.completed` | הטקסט של מה שאמרתם |
| 6 | `response.function_call_arguments.done` | הסוכן מבקש להפעיל את הכלי שלכם. אתם משיבים עם `function_call_output` פריט ו `response.create` |
| 7 | `response.output_audio.delta` (רבים), `response.output_audio_transcript.done` | התשובה המדוברת, במקטעים קטנים שמנגנים כשהם מגיעים |
| 8 | `response.done` | התור הסתיים. `status` הוא `completed`, או מציין מדוע לא |

הכול הוא טקסט JSON ב-WebSocket אחד; השמע הוא בקידוד base64 בתוך `delta`.
אותם אירועים, ולכן ה-SDK חושף אותם כאובייקטים מטיפוסים מוגדרים.

## 6. אפשרות: שימוש במיקרופון

`voice_mic.py` מזרים את המיקרופון שלך לסוכן ומשמיע את התשובה, עם אפשרות להפריע (כשאתה מדבר,
השמע שבתור מושמט). השתמש באוזניות כדי שהסוכן לא ישמע את עצמו.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> השלב הזה **אופציונלי ולא אומת** בקורס הזה: למחשב הבדיקה לא הייתה חומרת שמע. אם
> הוא מתנהג באופן לא צפוי, בדוק את אותו סוכן במגרש המשחקים של פורטל Foundry (**בנה > סוכנים >** את הסוכן שלך **> פתח
> במגרש המשחקים**) כדי להבחין בין בעיה בלקוח לבעיה בסוכן.

## 7. השהיה, עלות, אזורים ואבטחה

- **השהיה.** שיחה טבעית דורשת שהשמע הראשון יגיע תוך פחות משנייה בהרבה. הלקוח מדפיס
  *זמן עד לקבלת שמע ראשון*. קריאות לכלים מאריכות את הזמן, לכן הקפד שהכלים יהיו מהירים והשתמש בתגובה ביניים (קצרה
  ״רק רגע״) עבור פעולות איטיות. ארכיטקטורה מדורגת מוסיפה מעבר אחד בכל שלב.
- **עלות.** החיובים מחושבים לפי אסימוני שמע ושירותי הדיבור, לכן גם הפעלה ארוכה ושקטה עדיין
  עולה כסף. סגור הפעלות שכבר אינך זקוק להן. האירוע `response.done` יכול לכלול עלות משוערת שה
  לקוח מדפיס. התייחס אליה כאומדן, לא כאל חשבון.
- **אזורים ומודלים.** הזמינות תלויה באזור הפרויקט, במודל, בקול ובמינוי.
  בדוק את דף **המודלים** בפורטל, ולא רק את השיעור הזה.
- **אבטחה.** לעולם אל תכלול מפתחות או אסימונים בדף אינטרנט או באפליקציה לנייד. לקוח Python מתחבר באמצעות
  זהות Microsoft Entra ID שלך. אפליקציה בדפדפן צריכה לקבל פרטי אימות קצרי־תוקף מ **השרת העורפי
  שלך**, שמחזיק בזהות ובתפקיד Foundry User. אל תרשום ביומן הקלטות שמע מלאות או תמלולים:
  קול יכול לזהות אדם, ולכן `.gitignore` מחריג `*.wav`.
- **אמצעי הגנה.** ציין בהוראות שלך שהסוכן לא ידרוש סיסמאות או אסימונים, כפי שנעשה בהוראות של השיעור הזה, והוסף מדיניות בטיחות תוכן כמו זו שב
  שיעור 5 [שיעור 5](../lesson-5-hosted-agents-production/README.md).

## 8. ניקוי

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

הוסף `--force` כי אחרת סוכן עם הפעלות פעילות או אחרונות לא יימחק. מחק את הקבצים המקומיים
`reply.wav` אם `azd` יצרת עבורך פרויקט ייעודי, `azd down` מסיר את **קבוצת המשאבים
כולה: אל תריץ אותו לעולם מול פרויקט משותף.**: לעולם אל תריץ אותו מול פרויקט שאתה משתף.

## פתרון בעיות

| תסמין | סיבה | פתרון |
|---|---|---|
| `azd ai agent invoke` מציג הודעה שאי אפשר להתחיל שיחת קול | סוכני קול אינם סוכני טקסט | השתמש ב `voice_client.py` או במגרש המשחקים |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | המשתנה חסר | הגדר אותו לנקודת הקצה של הפרויקט (עם `/api/projects/<project>`) |
| `Could not get an access token` | לא מחובר | הרץ `az login` |
| `403` או שגיאת הרשאות בעת ההתחברות | התפקיד חסר | בקש להקצות את התפקיד **Foundry User** בפרויקט |
| המודל או הקול נדחים בזמן הפריסה | אינם זמינים באזור שלך | בחר מודל או קול אחרים בדף **המודלים** של הפורטל, או בחר אזור אחר |
| `needs 24 kHz, 16-bit, mono PCM` | פורמט WAV שגוי | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| הסוכן מסיים בלי שמע | אופן פלט השמע הוסר | השאר את `outputModalities` כברירת מחדל, או כלול את `audio` |
| אין תמלול של מה שאמרת | התמלול מושבת | הגדר את `audio.input.transcription.model` ל `azure-speech` |
| הסוכן ממשיך לענות לעצמו | הרמקולים מזינים את המיקרופון | השתמש באוזניות |
| `Timed out waiting for the agent` | כלי איטי או קיבולת מוגבלת | הגדל את `--timeout`, בדוק את הכלי |

## מה אומת

נבדק בזמן אמת עם `azure-ai-projects` 2.11.0 והמודל המנוהל `gpt-realtime-2.1` (לא נדרש מודל
משלך לפריסה):

- **`azd ai agent init`** עם `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  נוצר מבנה המניפסט שבו נעשה שימוש כאן (`modelType: managed`, `model.id`, ברמה העליונה `voice`). הוא כותב את
  נקודת הקצה האמיתית של הפרויקט שלך בקובץ שנוצר `azure.yaml`, לכן אל תכלול את הקובץ הזה במאגר הקוד.
- **`azd deploy`** קיבל את המניפסט והגיע לשלב ״פריסת סוכן קול״, אך במחשב הבדיקה הוא
  נכשל שלוש פעמים עם `AzureDeveloperCLICredential: exit status 1`: בקשת אסימון איטית `az` חרגה ממגבלת הזמן הקצרה של azd להתחברות. יצרנו את אותה גרסת סוכן באמצעות ה-SDK של Python במקום זאת
  עם אותו מודל, אותן הוראות, אותה ברכה ואותו כלי
  (`agents.create_version` . אם תיתקל בשגיאה הזאת,)חמם תחילה את
  , ואז נסה שוב. הקורס הזה לא אימת פריסה תקינה באמצעות azd. `az account get-access-token`הברכה התקבלה כשמע
- **`--text "What should I do on day two?"`**: כעבור כ-9 שניות (, הסוכן קרא ל)עם
  `get_onboarding_checklist` , הקריא בחזרה את שלושת הפריטים והזרים כ-14 שניות של שמע `{"day": 2}`עם תמלול. הזמן עד לקבלת שמע ראשון היה 0.78 שניות, כולל קריאת הכלי. התקבלו כ-120 אירועים, בעיקר
  ו
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` . השירות דיווח על כ `response.output_item.added`0.013 דולר עבור התור
  אומדן (עם קובץ מונו של 24 kHz שהוזרם בזמן אמת: הסוכן ענה וקרא לכלי).
- **`--wav`** השמע הראשון הגיע אחרי 1.5 שניות
  (, אך הלקוח הדפיס), ולכן לא התקבל תמלול של הקלט `Heard: (nothing)`בהרצה הזאת. אין לראות בתמלול של הדיבור שלך עצמך דבר מאומת.
  ניקוי: הסוכן נמחק באמצעות force, וברשימה שהוצגה לאחר מכן לא הופיעו סוכנים שנותרו.
- ניקוי: הסוכן נמחק באמצעות force, וברשימה שהוצגה לאחר מכן לא הופיעו סוכנים שנותרו.

## מקורות

- [מדריך התחלה מהירה: יצירת סוכן הנחיה מבוסס קול](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [הגדרת סוכן קול](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [סוכנים ב-Microsoft Foundry (סוכני קול, זמינות כללית ותכונות בתצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [פריסת סוכן קול מתארח](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [תמחור של סוכנים מבוססי קול](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [אזורים ומגבלות נתמכים](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [לוח הזמנים להוצאה משימוש של מודלים](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## השלבים הבאים

- חזרה אל [שיעור 2: בניית סוכנים](../lesson-2-agent-development/README.md).
- הבא, [שיעור 12: ניטור סוכנים בסביבת ייצור](../lesson-12-production-monitoring/README.md). קול
  תרשימים כגון השהיית החיבור דורשים את Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->