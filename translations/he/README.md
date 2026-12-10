# בניית סוכני בינה מלאכותית מאפס ועד לייצור

![בניית סוכני בינה מלאכותית מאפס ועד לייצור](../../translated_images/he/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 תמיכה בריבוי שפות

#### התרגומים מתוחזקים בעזרת [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[ערבית](../ar/README.md) | [בנגלית](../bn/README.md) | [בולגרית](../bg/README.md) | [בורמזית (מיאנמר)](../my/README.md) | [סינית (מפושטת)](../zh-CN/README.md) | [סינית (מסורתית, הונג קונג)](../zh-HK/README.md) | [סינית (מסורתית, מקאו)](../zh-MO/README.md) | [סינית (מסורתית, טאיוואן)](../zh-TW/README.md) | [קרואטית](../hr/README.md) | [צ׳כית](../cs/README.md) | [דנית](../da/README.md) | [הולנדית](../nl/README.md) | [אסטונית](../et/README.md) | [פינית](../fi/README.md) | [צרפתית](../fr/README.md) | [גרמנית](../de/README.md) | [יוונית](../el/README.md) | [עברית](./README.md) | [הינדית](../hi/README.md) | [הונגרית](../hu/README.md) | [אינדונזית](../id/README.md) | [איטלקית](../it/README.md) | [יפנית](../ja/README.md) | [קנאדה](../kn/README.md) | [חמרית](../km/README.md) | [קוריאנית](../ko/README.md) | [ליטאית](../lt/README.md) | [מלאית](../ms/README.md) | [מלאיאלאם](../ml/README.md) | [מראטהית](../mr/README.md) | [נפאלית](../ne/README.md) | [פידג׳ין ניגרי](../pcm/README.md) | [נורווגית](../no/README.md) | [פרסית (פרסית)](../fa/README.md) | [פולנית](../pl/README.md) | [פורטוגזית (ברזיל)](../pt-BR/README.md) | [פורטוגזית (פורטוגל)](../pt-PT/README.md) | [פונג׳אבית (גורמוקי)](../pa/README.md) | [רומנית](../ro/README.md) | [רוסית](../ru/README.md) | [סרבית (קירילית)](../sr/README.md) | [סלובקית](../sk/README.md) | [סלובנית](../sl/README.md) | [ספרדית](../es/README.md) | [סווהילית](../sw/README.md) | [שוודית](../sv/README.md) | [טגלוג (פיליפינית)](../tl/README.md) | [טמילית](../ta/README.md) | [טלוגו](../te/README.md) | [תאית](../th/README.md) | [טורקית](../tr/README.md) | [אוקראינית](../uk/README.md) | [אורדו](../ur/README.md) | [וייטנאמית](../vi/README.md)

> **העדיפו לשכפל למחשב המקומי?**
>
> המאגר הזה כולל תרגומים ליותר מ־50 שפות, מה שמגדיל משמעותית את נפח ההורדה. כדי לשכפל את המאגר בלי התרגומים, השתמשו ב־sparse checkout:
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
> כך תקבלו את כל מה שדרוש להשלמת הקורס, בהורדה מהירה הרבה יותר.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## קורס שמלמד את יסודות מחזור החיים של פיתוח סוכני בינה מלאכותית

[![רישיון GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![תורמי GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![בעיות ב-GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![בקשות משיכה ב-GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![נשמח לקבל בקשות משיכה](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Discord של Microsoft Foundry](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 תחילת העבודה

הקורס כולל שיעורים המכסים את היסודות של בנייה ופריסה של סוכני בינה מלאכותית.

כל שיעור מתבסס על קודמו, לכן מומלץ להתחיל מההתחלה ולהתקדם עד הסוף.

אם תרצו ללמוד עוד על נושאים הקשורים לסוכני בינה מלאכותית, תוכלו לעיין ב [קורס סוכני בינה מלאכותית למתחילים](https://aka.ms/ai-agents-beginners).

### הכירו לומדים אחרים וקבלו תשובות לשאלותיכם

אם נתקעתם או שיש לכם שאלות על בניית סוכני בינה מלאכותית, הצטרפו לערוץ Discord הייעודי שלנו בשרת [Discord של Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### מה צריך

לכל שיעור יש דוגמת קוד משלו שאפשר להריץ באופן מקומי. תוכלו [ליצור fork למאגר הזה](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) כדי ליצור עותק משלכם.

הקורס משתמש כרגע ברכיבים הבאים:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — פרויקט עם פריסה של מודל מסדרת **GPT-5** מודל (לדוגמה `gpt-5.1`). אל **תשתמשו** במודלים שיצאו משימוש, GPT-4o ו-GPT-4.1 / במודלים.
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — התחברו באמצעות `az login` לפני הרצת דוגמאות כלשהן
- **Python 3.12 ואילך**

ודאו שיש לכם גישה לשירותים האלה לפני תחילת העבודה.

> **💰 💰 עלויות וניקוי.** השיעורים המעשיים יוצרים משאבי Azure אמיתיים — פרויקט של Microsoft Foundry
> פריסת מודל, מאגר וקטורים וגם (בשיעורים 4–6) סוכנים וארגזי כלים שמתארחים.
> השימוש בהם עלול להיות כרוך בעלויות כל עוד הם קיימים. כשתסיימו שיעור — או את הקורס — מחקו את
> המשאבים שאינכם זקוקים להם עוד. הדרך הפשוטה ביותר היא לרכז הכול בקבוצת משאבים ייעודית
> ולמחוק את הקבוצה כולה בסיום:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> אפשר גם למחוק סוכנים, מאגרי וקטורים וארגזי כלים בנפרד בפורטל Foundry.

> **הערה לגבי מודלים.** בקורס הזה כל המודלים מסופקים דרך **Microsoft Foundry**. הוא **אינו**
> משתמש ב־ *GitHub Models*, שייצא משימוש ב־ **30 ביולי 2026** — Microsoft Foundry הוא נתיב ההעברה
> הרשמי. אם יש לכם קוד ישן שמשתמש ב-GitHub Models, הפנו אותו לפריסת מודל של Foundry
> במקום זאת.

אפשרויות נוספות לאירוח מודלים ולשירותים יגיעו בקרוב. 

## 🗃️ שיעורים

| **שיעור**         | **תיאור**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [תכנון סוכנים](./lesson-1-agent-design/README.md)       | מבוא לתרחיש השימוש של הסוכן שלנו, "קליטת מפתחים חדשים", ולתכנון סוכנים יעילים  |
| [פיתוח סוכנים](./lesson-2-agent-development/README.md)  | בעזרת Microsoft Agent Framework (MAF), נבנה מערך של סוכנים ייעודיים שיעזרו למפתחים חדשים בתהליך הקליטה.       |
| [הערכת סוכנים](./lesson-3-agent-evals/README.md)  | נשתמש ב-Microsoft Foundry כדי לבדוק את ביצועי סוכני הבינה המלאכותית שלנו ולגלות כיצד לשפר אותם. |
| [פריסת סוכנים](./lesson-4-agentdeployment/README.md)   | נשתמש בסוכנים המתארחים של Microsoft Foundry וב-OpenAI ChatKit כדי ללמוד כיצד לפרוס סוכן בינה מלאכותית בסביבת ייצור.       |
| [סוכנים מתארחים בסביבת ייצור](./lesson-5-hosted-agents-production/README.md)   | נביא סוכן מתארח לסביבת ייצור ארגונית: סוכנים מתארחים לעומת מארחי יכולות, אחסון משלכם, זיכרון וממשל.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | נגדיר כלים פעם אחת וננהל אותם באופן מרכזי: נבנה ארגז כלים, נצרוך אותו מסוכן דרך נקודת קצה אחת של MCP וננהל בבטחה גרסאות של כלים.       |
| [ריבוי סוכנים ו-A2A](./lesson-7-multi-agent-a2a/README.md)   | נרכיב סוכנים כשירותים ברשת: נחשוף סוכן באמצעות פרוטוקול Agent-to-Agent הפתוח (A2A) ונצרוך סוכן מרוחק כשותף.       |


## 🎒 קורסים נוספים

הצוות שלנו מפיק קורסים נוספים! כדאי לעיין ב:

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
[![סוכני בינה מלאכותית למתחילים](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### סדרת בינה מלאכותית יוצרת
[![בינה מלאכותית יוצרת למתחילים](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![בינה מלאכותית יוצרת (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![בינה מלאכותית יוצרת (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![בינה מלאכותית יוצרת (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### לימודי יסוד
[![למידת מכונה למתחילים](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![מדע הנתונים למתחילים](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![בינה מלאכותית למתחילים](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![אבטחת סייבר למתחילים](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![פיתוח אתרים למתחילים](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![האינטרנט של הדברים למתחילים](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![פיתוח XR למתחילים](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### סדרת Copilot
[![Copilot לתכנות בזוג עם בינה מלאכותית](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot ל-C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![הרפתקת Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## תרומה לפרויקט

הפרויקט הזה מקדם בברכה תרומות והצעות. עבור רוב התרומות נדרש להסכים ל
הסכם רישיון לתורמים (CLA) המצהיר שיש לכם את הזכות להעניק לנו, ושאתם אכן מעניקים לנו, את
הזכויות להשתמש בתרומה שלכם. לפרטים, בקרו בכתובת <https://cla.opensource.microsoft.com>.

כשתגישו בקשת משיכה, בוט CLA יקבע באופן אוטומטי אם עליכם לספק
CLA ויתייג את בקשת המשיכה בהתאם (למשל, בדיקת סטטוס או תגובה). פשוט פעלו לפי ההוראות
שסיפק הבוט. תצטרכו לעשות זאת פעם אחת בלבד בכל המאגרים שמשתמשים ב-CLA שלנו.

הפרויקט הזה אימץ את [קוד ההתנהגות למיזמי קוד פתוח של Microsoft](https://opensource.microsoft.com/codeofconduct/).
למידע נוסף, עיינו ב [שאלות הנפוצות על קוד ההתנהגות](https://opensource.microsoft.com/codeofconduct/faq/) או
פנו אל [opencode@microsoft.com](mailto:opencode@microsoft.com) אם יש לכם שאלות או הערות נוספות.

## סימני מסחר

ייתכן שהפרויקט הזה מכיל סימני מסחר או סמלי לוגו של פרויקטים, מוצרים או שירותים. שימוש מורשה בסימני מסחר או בסמלי לוגו של Microsoft
כפוף להנחיות המותג של Microsoft ויש לציית ל
[הנחיות סימני המסחר והמותג של Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
שימוש בסימני המסחר או בלוגואים של Microsoft בגרסאות ששונו של הפרויקט הזה לא חייב לגרום לבלבול או לרמוז על חסות מצד Microsoft.
כל שימוש בסימני מסחר או בלוגואים של צדדים שלישיים כפוף למדיניות של אותם צדדים שלישיים.

## קבלת עזרה

אם נתקעתם או שיש לכם שאלות לגבי בניית אפליקציות AI, הצטרפו אל:

[![Discord של Microsoft Foundry](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

אם יש לכם משוב על המוצר או שנתקלתם בשגיאות במהלך הבנייה, בקרו ב:

[![פורום המפתחים של Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->