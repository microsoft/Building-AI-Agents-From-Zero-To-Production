# שיעור 8: סוכנים מתארחים באשכול AKS משלכם (תצוגה מקדימה)

ב [שיעור 4](../lesson-4-agentdeployment/README.md) פרסתם סוכן מתארח, ו-Microsoft
Foundry הפעילה אותו עבורכם. ב [שיעור 5](../lesson-5-hosted-agents-production/README.md) למדתם
איך לפקח עליו. עבור צוותים רבים, זה המקום הנכון לעצור בו.

לחלק מהארגונים יש דרישה נוספת: **עומסי העבודה של הסוכנים חייבים לפעול בתוך גבול
Kubernetes שהם כבר מפעילים**, עם הרשת, המדיניות, הניטור ותכנון הקיבולת שלהם. תכונת
הסוכן המתארח של Foundry באשכול AKS משלכם **הסוכן המתארח של Foundry באשכול AKS משלכם** המכונה גם
**הביאו AKS משלכם (BYO AKS)**, נועדה למקרה הזה. הסוכן שלכם פועל באשכול Azure
Kubernetes Service (AKS) שבבעלותכם, ו **Foundry Agent Service נשארת המקום שבו
אתם פורסים, מנהלים גרסאות ומפעילים אותו**.

> **תצוגה מקדימה.** הסוכן המתארח באשכול AKS משלכם נמצא ב **תצוגה מקדימה ציבורית**. התנאים
> [תנאי השימוש המשלימים עבור תצוגות מקדימות של Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> חלים; ערכת התכונות עשויה להשתנות, והדוגמה של Microsoft עצמה מתוארת כ *לא* תבנית
> מוכנה לשימוש בייצור. נדרשים גם מנוי ואזור שבהם התכונה
> זמינה בתצוגה המקדימה. צומתי AKS, פריסת המודל, מאגר המכולות, האחסון והטלמטריה כרוכים כולם בעלויות של Azure
> **כרוכים בעלויות של Azure**.

> **מה אומת במאגר הזה.** כלי הבדיקה המקדימה, הסוכן לדוגמה, ה
> מניפסט והבדיקות בשיעור הזה מכוסים בבדיקות CI לא מקוונות ללא חשבון Azure.
> תמונת המכולה נבנתה באופן מקומי: `/readiness` החזיר HTTP 200 ובדיקת התקינות של Docker
> עברה. תהליך העבודה המתארח ב-GitHub עדיין לא רץ. שלבי ה
> ההקצאה, הפריסה ואימות האשכול פועלים לפי Microsoft Learn וה
> דוגמה הרשמית, אבל הקורס הזה לא **הריץ אותם מקצה לקצה**: הם דורשים מנוי שמופעל בו תצוגה מקדימה ו
> צומתי AKS בתשלום. בפרט, `gpt-5.1` הפריסה עם
> `FoundryChatClient` היא הבחירה של הקורס הזה; בדוגמה הרשמית משתמשים ב `gpt-oss-120b`. עיינו ב
> [מאמר זמינות התכונות](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> כדי לבדוק את המצב הנוכחי לפני שתתכננו על סמך תכונה כלשהי.

## יעדי למידה

בסוף השיעור הזה תוכלו:

- להחליט מתי לארח סוכן ב **אשכול AKS משלכם** במקום להשתמש באירוח המנוהל של Foundry.
- להסביר **מי מפעיל מה** (Foundry, אתם ו-Azure) ואילו **זהויות** מעורבות.
- למנות את מגבלות **התצוגה המקדימה** שמשפיעות על התכנון שלכם לפני שתתחילו לבנות.
- **לבדוק אשכול AKS** מול הדרישות המתועדות באמצעות כלי בדיקה מקדימה שניתן להריץ.
- לקרוא `azure.yaml` שמחבר פרויקט Foundry לאשכול ופורס **מכולה**
  של סוכן מתארח.
- לפרוס, להפעיל ולנטר את הסוכן, ולדעת על אילו חלקים עליכם לפקח בעצמכם.

---

## דרישות מוקדמות

1. השלמתם את [שיעור 4](../lesson-4-agentdeployment/README.md) (ואתם יודעים מהו סוכן מתארח)
   וקראתם את [שיעור 5](../lesson-5-hosted-agents-production/README.md).
2. מנוי Azure ואזור **שבהם תצוגת BYO AKS המקדימה זמינה**. כדי לאפשר ל-Foundry ליצור
   את הזהויות התומכות והקצאות התפקידים שלו, החשבון שלכם זקוק להרשאת **בעלים**, או
   **תורם** וכן ל **מנהל בקרת גישה מבוססת תפקידים**, במנוי.
   מנהל מערכת יכול להקצות אותם מראש; ראו
   [הכנה ידנית של משאבים](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. מכסה לפריסת `gpt-5.1` Global Standard ולמאגר הצמתים של סוכני AKS.
4. כלים מקומיים: Azure CLI, **Azure Developer CLI (`azd`) גרסה 1.27.1 ואילך**, Python 3.13,
   `kubectl` ו-Azure `kubelogin`.
5. ההרחבות שבהן משתמשת התצוגה המקדימה:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

עבור החלקים הלא מקוונים של השיעור הזה (כלי הבדיקה המקדימה והבדיקות) נחוצות לכם רק
התלויות של הקורס מספריית השורש של המאגר (`python -m pip install -r requirements.txt`).

---

## 1. למה לארח סוכנים באשכול AKS משלכם?

חשבו על כך כבחירה **היכן נמצא כוח המחשוב**. קוד הסוכן, פרוטוקול Responses ו
האופן שבו אתם קוראים לסוכן נשארים זהים. רק הבעלות על המכונות שמתחת משתנה.

| בחרו... | מתי |
|---|---|
| **אירוח מנוהל של Foundry** (שיעורים 4 ו-5) | אתם רוצים למזער את העבודה התפעולית. Microsoft מפעילה את תשתית האירוח. זו ברירת המחדל, והיא כוללת את מירב התכונות. |
| **אשכול AKS משלכם** (השיעור הזה) | המדיניות דורשת שעומסי העבודה יפעלו בתוך גבול Kubernetes שלכם; כבר יש לכם נוהלי ממשל, רשת, ניטור וקיבולת עבור AKS; או שאתם זקוקים לרשת, זהויות, אחסון ומאגר בניהול הלקוח עבור כוח המחשוב של הסוכן. |

האחריות היא **משותפת**:

| Microsoft מנהלת | אתם מנהלים |
|---|---|
| את Foundry Agent Service ואת ממשקי ה-API שלה | את אשכול AKS, מאגרי הצמתים, גרסאות Kubernetes ותמונות הצמתים |
| פריסה ועדכון של רכיבי Foundry שמותקנים באשכול שלכם | רשתות וירטואליות, DNS, נתיבים, חומות אש ונקודות קצה פרטיות |
| תזמור הסוכנים וניתוב קריאות מאומתות | זהויות מנוהלות, הקצאות תפקידים, אחסון ו-Azure Container Registry |
| את תקינות השירות של Foundry | את קוד הסוכן, תמונות המכולות, קיבולת האשכול והניטור שלכם |

> **נקודה חשובה:** BYO AKS מעביר את **התפעול** אליכם. אם אף אחד בצוות שלכם לא מעוניין לעדכן את תמונות ה
> צמתים ולכוונן את גודל מאגרי הצמתים, הישארו עם האירוח המנוהל של Foundry.

---

## 2. איך זה עובד

Foundry נשארת **נקודת הכניסה לשירות**. הסוכן פועל כעומס עבודה של Kubernetes ב
מאגר צמתים ייעודי ומבודד באשכול שלכם. רכיבים שמותקנים על ידי Foundry (הרחבת AKS)
מתרגמים פריסות של סוכנים למשאבי Kubernetes ומנתבים אליהם בקשות.

```mermaid
flowchart LR
    Client[Your app or azd] -->|invoke| FAS[Foundry Agent Service]
    subgraph YOURS["Your Azure subscription"]
        subgraph AKS["Your AKS cluster"]
            Router[foundry-router]
            Pool["Agent node pool<br/>(Kata sandbox)"]
        end
        ACR[(Container Registry)]
        Store[(Session snapshot storage)]
        Model[(Model deployment)]
    end
    FAS -->|authenticated request| Router --> Pool
    Pool -->|workload identity| Model
    Pool --> Store
    ACR -->|kubelet pulls image| Pool
```

חמש זהויות מפרידות בין תחומי האחריות. אם תדעו מהי כל אחת, תחסכו שעות של
ניפוי שגיאות:

| זהות | מטרה |
|---|---|
| **אתם (המפעיל)** | יוצרים את תצורת האירוח ופורסים סוכנים. הזהות אינה משמשת את הסוכן בזמן הריצה. |
| **זהות מנוהלת של האירוח** | Foundry משתמשת בה כדי להתקין ולנהל את רכיבי Foundry באשכול שלכם. |
| **זהות מנוהלת של עומס העבודה** | משמשת עומסי עבודה של סוכנים כדי לגשת לאחסון תמונות המצב של ההפעלות. |
| **זהות kubelet של AKS** | מאמתת את הצומת כשהוא מושך את תמונת הסוכן שלכם מ-Azure Container Registry. מכולת הסוכן אינה מושכת את התמונה שלה בעצמה. |
| **זהות מופע הסוכן** | זהות הסוכן עצמו לאחר הפריסה. דרושה לה גישה ל **מודל**. |

הפעלות של סוכנים מושעות ומתחדשות באמצעות אחסון תיקיית הבית של כל הפעלה ב
חשבון אחסון **שבבעלותכם**. Microsoft מנהלת את התוכן שלו, והוא עשוי להשתנות או להימחק
ללא הודעה. התייחסו אליו כאל מצב של הפלטפורמה, לא כמקום לנתונים משלכם.

קראו את [מאמר הארכיטקטורה](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
המלא לקבלת מידע על זרימות רשת, TLS פנימי וטיפול באישורים.

---

## 3. בדקו את המגבלות לפני שתתחילו לבנות

תכונות רבות של סוכנים מתארחים פועלות באותו אופן בשתי אפשרויות האירוח, אך לא כולן. תכננו
בהתאם להבדלים האלה (לפי המצב בתצוגה המקדימה של דצמבר 2026; בדקו שוב תמיד את
[מאמר זמינות התכונות](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**לא נתמך בתצוגה המקדימה:**

- **פריסה מקוד מקור.** האפשרות של שיעור 4 `azure.yaml` משתמשת ב `codeConfiguration`. ב-AKS אתם
  חייבים לספק **תמונת מכולה** במקום זאת, ולכן לשיעור הזה יש משלו
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- פרסום ישיר ל-Microsoft 365 Copilot ול-Teams.
- פקודות מחשוב של הפעלות ויציאות חשופות של הפעלות.
- ממשל של Azure Policy עבור תעבורת יציאה, תמונות מצב של זיכרון בעת ההפעלה וקטלוג המיומנויות הפרטי.
- ה **סביבת ההפעלה של Microsoft Copilot**. היא סביבת ריצה לסוכני הנחיות (ראו
  [שיעור 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ולכן היא אינה רלוונטית כאן.

**זמין, עם הבדלים:**

- מספר ההפעלות המקבילות תלוי ב **קיבולת מאגר הצמתים שלכם**, ולא במגבלת פלטפורמה קבועה.
- מדיניות תעבורת רשת יוצאת זמינה, למעט כותרות שמבוססות על סודות.
- Terraform פועל כ **Terraform עצמאי** אך לא באמצעות `azd`.
- מאגרי צד שלישי (JFrog, Harbor) פועלים באמצעות ספק אישורי Kubernetes שאתם
  מתקינים בצמתים.

**בעיה ידועה:** ב-Japan West, Poland Central, Switzerland West, UK West ו-West Central US,
התעבורה מ-Foundry אל האשכול שלכם משתמשת ב **רשת** ציבורית, גם עם רשת וירטואלית מותאמת אישית
.

---

## 4. שלב 1: בדקו את האשכול שלכם

אשכול שכמעט מוגדר נכון נכשל בשלב מאוחר ובאיטיות. התצוגה המקדימה דורשת הגדרות מסוימות, לכן
בדקו אותן קודם. השיעור הזה כולל את [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), כלי קטן ש
קורא את הפלט של `az aks show` ומדווח על כל דרישה מתועדת כ **PASS**, **FAIL**
או **WARN**.

| תחום | דרישה |
|---|---|
| אשכול | AKS מסוג **Standard** (ולא Automatic), Kubernetes **1.31 ואילך**, זהות מנוהלת (ולא service principal) |
| רשת | **Azure CNI Overlay** או **Azure CNI Pod Subnet**, עם **מדיניות רשת** מופעלת (kubenet ו-Azure CNI Node Subnet אינם עומדים בדרישות) |
| זהות | **מנפיק OIDC** ו **Workload Identity** מופעלים |
| מאגר סוכנים | מאגר **User** ייעודי ב **Azure Linux** עם **`KataVmIsolation`**, צומת אחד לפחות, תמונת צומת בגרסה `AKSAzureLinux-V3katagen2-202608.14.0` ואילך והתווית `agents.ai.azure.com/sandbox-node=true` |
| מצב | גם האשכול **וגם** מאגר הסוכנים מדווחים על `Succeeded` |
| אזור | האשכול נמצא באותו **אזור** כמו חשבון Foundry, באותו מנוי |

הריצו אותו מול האשכול שלכם (במצב קריאה בלבד; הוא רק קורא ל `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

או הריצו אותו על פלט שמור, ללא גישה כלשהי ל-Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

כך נראה אשכול עם כמה טעויות (זו דוגמה סינתטית):

```text
AKS preflight for cluster 'aks-demo'
[PASS] Kubernetes version: 1.36.3 meets the 1.31 minimum
[PASS] AKS Standard: SKU Base is supported
[FAIL] Network plugin: kubenet isn't supported; use Azure CNI Overlay or Azure CNI Pod Subnet (kubenet and Azure CNI Node Subnet fail)
[FAIL] Network policy: Network policy is not enabled on the cluster
[PASS] Cluster identity: Managed identity (SystemAssigned)
[FAIL] OIDC issuer: Enable the OIDC issuer (--enable-oidc-issuer)
[PASS] Workload Identity: Enabled
[PASS] Cluster provisioning: Succeeded
[PASS] Agent pool 'sandbox': mode: User mode
[PASS] Agent pool 'sandbox': OS: Azure Linux
[PASS] Agent pool 'sandbox': Kata isolation: workloadRuntime KataVmIsolation
[PASS] Agent pool 'sandbox': nodes: 1 node(s)
[FAIL] Agent pool 'sandbox': node image: AKSAzureLinux-V3katagen2-202607.30.1 is older than AKSAzureLinux-V3katagen2-202608.14.0; upgrade the node image
[PASS] Agent pool 'sandbox': provisioning: Succeeded
[PASS] Region match: Cluster and Foundry account are both in westus2
11 passed, 4 failed, 0 warning(s)
```

קוד היציאה הוא `0` כשאין כשלים, `1` כשדרישה נכשלת ו `2` כשלא ניתן לקרוא את האשכול
כך שתוכלו להשתמש בו בצינור עיבוד. הוא לעולם אינו מדפיס מזהי מנוי או משאבים.

> **תוצאה תקינה היא תנאי הכרחי, אך לא מספיק.** הכלי אינו בודק רשת ו
> כללי חומת אש, הרשאות, מכסה או זמינות של התצוגה המקדימה.

אין לכם אשכול תואם? מאגר הדוגמאות הרשמי,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
כולל `provision_aks` סקריפט שיוצר אשכול כזה (Azure CNI Overlay, OIDC, Workload Identity
ומאגר צמתים מסוג Kata sandbox). הריצו אותו פעם אחת בלי `-Apply` כדי לעיין תחילה בתוכנית, ואז הריצו את
הבדיקה המקדימה על התוצאה.

---

## 5. שלב 2: תכננו את הרשת וההרשאות

Foundry חייבת להגיע לאשכול שלכם, והסוכנים שלכם חייבים להגיע לתלויות שלהם. עברו על
[כללי הרשת וחומת האש](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**לפני** שתקצו משאבים. אלה הנקודות החשובות ביותר בדרך כלל:

- **תעבורה נכנסת.** Foundry מגיעה אל ה `foundry-router` שירות באשכול. ברשת
  פרטית, אפשרו TCP 443 מרשת המשנה המואצלת של Foundry (בגודל `/27` של רשת משנה או יותר
  שמואצלת ל `Microsoft.App/environments`) מאזן העומסים הפנימי שלו. אם חשבון Foundry שלכם
  אינו משתמש בהזרקה של רשת וירטואלית פרטית (וגם באזורים עם בעיה ידועה המפורטים להלן),
  Foundry משתמשת במאזן עומסים **ציבורי** במקום זאת: אפשרו TCP 443 אל כתובת ה-IP שלו מתוך
  `AzureMachineLearning` תג השירות (`AzureCloud` ב-East US 2 וב-Sweden Central), ואל
  תציבו מולו שרת proxy או חומת אש של יישומי אינטרנט שמסיימים TLS.
- **תעבורה יוצאת.** אפשרו את הרחבת AKS, את Microsoft Container Registry, את Microsoft Entra ID,
  את המאגר שלכם, את אחסון תמונות המצב של ההפעלות, את הטלמטריה ואת נקודות הקצה של Foundry. אל תפעילו
  בדיקת TLS למישור הבקרה של AKS, ל-Microsoft Container Registry או לכניסה ל-Entra.
- **חסימת נקודות הקצה האלה עלולה לגרום להקצאה או לעדכוני ההרחבה להיתקע**, ולכן
  תקוע `azd provision` מצביע לעיתים קרובות על בעיה בחומת האש.

---

## 6. שלב 3: קראו את הסוכן ואת המניפסט

הדוגמה קטנה בכוונה כדי ש **האירוח** יהיה הנושא של השיעור, ולא הסוכן.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** הוא סוכן רגיל של Microsoft Agent Framework שמוגש באמצעות
`ResponsesHostServer`, בדיוק כמו בשיעור 4. התוספת היחידה היא כלי אחד,
`describe_runtime`, שמדווח עובדות על התהליך שעונה (שם המארח, גרסת Python
והאם קיימים משתני שירות של Kubernetes). ההנחיות אומרות למודל לדווח
רק את מה שהכלי מחזיר, כך שהסוכן לעולם אינו *טוען* שהוא פועל ב-AKS ללא ראיות.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** בונה את התמונה. תמונת סוכן שמתארחת חייבת להאזין
ביציאה **8088** ולענות `/readiness`, כפי שעושה Lesson 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** זה המקום שבו מופיע BYO AKS. יש חשיבות לשלושה חלקים:

```yaml
services:
  ai-project:
    host: azure.ai.project
    agentHosting:
      clusterResourceId: ${AKS_RESOURCE_ID}   # connects the Foundry project to your cluster
    deployments:
      - name: gpt-5.1                         # azd creates the model deployment
        ...
  aks-agent:
    host: azure.ai.agent
    kind: hosted
    project: agent
    docker:
      path: Dockerfile
      remoteBuild: true                       # build the image in ACR, not on your machine
```

- `agentHosting.clusterResourceId` מציין `azd` לאיזה אשכול יש לחבר את פרויקט Foundry.
  בלעדיו, `azd` לא יוצר את החיבור הזה. (אם יוצרים את משאב Foundry ב-
  Azure portal ובוחרים באפשרות **אשכול AKS מחובר**, הפורטל מבצע את החיבור, ואתם
  מסירים את המקטע הזה.)
- `docker` עם `remoteBuild: true` פורס **מכולה**. אין `codeConfiguration`,
  מכיוון שפריסה ממקור אינה נתמכת ב-AKS.
- פריסת המודל היא `gpt-5.1`, תקן הקורס. הדוגמה הרשמית של Microsoft משתמשת ב-
  `gpt-oss-120b` ומחליפה עבורה את ספריות הלקוח; הדוגמה הזו שומרת על אותו
  `FoundryChatClient` כמו בשאר הקורס.

> **הערה.** חשבון Foundry ואשכול AKS חייבים להיות באותו **אזור** ובאותו
> מינוי. הגדירו את `AZURE_LOCATION` לאזור של האשכול.

---

## 7. שלב 4: הקצאה ופריסה

הריצו את הפקודות האלה מתוך `lesson-8-hosted-agents-on-aks`. הן יוצרות משאבים כרוכים בעלות. החליפו את
מצייני המיקום בערכים משלכם ו **לעולם אל תבצעו להם commit**; `azd` מאחסן ערכי סביבה ב-
תיקייה שמוחרגת מ-git `.azure/` .

**1. הפעלת התצוגה המקדימה במעטפת שמריצה את `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. יצירת סביבה והפנייתה לאשכול:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. הקצאת משאבי Foundry (חשבון, פרויקט, מודל וחיבור AKS), ולאחר מכן פריסת הסוכן:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

המשיכו כאשר ה-JSON מכיל את `instance_identity.principal_id`. זו **מופע הסוכן
זהות** משלב 2.

**4. מתן גישה לסוכן למודל.** התוסף לא מקצה עבורכם את התפקיד הזה. השתמשו ב-
ה- **מופע הסוכן** ישות אבטחה, ולא בזהות האירוח או עומס העבודה, והגדירו את היקף ההרשאה לחשבון
Foundry שמארח את פריסת המודל:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. בדיקת המוכנות ושיחה עם הסוכן:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

התשובה השנייה אמורה לכלול את `ORCHID`, שמראה שהפעלת Foundry שמרה את ה-
שיחה. `azd ai agent doctor` לא בודק קריאות למודל, לכן הקריאה בפועל היא הבדיקה האמיתית.
הקצאות תפקידים עשויות להימשך כמה דקות עד שהן נכנסות לתוקף; אם הקריאה הראשונה נכשלת עם
שגיאת הרשאה, המתינו ונסו שוב.

---

## 8. שלב 5: אימות ותפעול

השתמשו בפקודות **לקריאה בלבד** כדי לראות כיצד Foundry הציב את הסוכן שלכם. Foundry מנהל את המשאבים האלה, לכן עיינו בהם אך אל תשנו אותם.
המשאבים האלה, לכן עיינו בהם אך אל תשנו אותם.

שלושת כלי Kubernetes (`az aks get-credentials`, `kubelogin` ו- `kubectl`) חייבים כולם להשתמש באותו
קובץ kubeconfig **אותו קובץ kubeconfig**. בשיעור הזה נעשה שימוש בקובץ ייעודי כדי שהפקודות לא יוכלו לשנות הקשרים של אשכולות אחרים שלכם, ומוגדר
כדי שכל הכלים ימצאו אותו. משתנה סביבה `KUBECONFIG` מוגדר
רק למשך המעטפת הנוכחית, לכן הריצו את כל הפקודות האלה באותה הפעלה.

```powershell
New-Item -ItemType Directory -Path .azure -Force | Out-Null
$env:KUBECONFIG = Join-Path $PWD.Path '.azure/lesson-kubeconfig'
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file $env:KUBECONFIG
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

```bash
mkdir -p .azure
export KUBECONFIG="$PWD/.azure/lesson-kubeconfig"
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file "$KUBECONFIG"
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

ברשימת מרחבי השמות, חפשו את `foundry-system` ואת מרחב השמות של הפרויקט שלכם. ה-
`foundry-router` שירות אמור לקבל כתובת IP של מאזן עומסים, (ולא `<pending>`) וה-pod שלו אמור להיות
במצב `Ready`. התיקייה `.azure/` מוחרגת מ-git, כך שקובץ kubeconfig לא ייכלל לעולם ב-commit.

קראו את היומנים של הסוכן עצמו דרך Foundry, באמצעות מזהה ההפעלה שהודפס על ידי `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

ב-AKS, לניטור יש שתי שכבות. Foundry מתעד **עקבות הפעלה בצד השירות** אל משאב
Application Insights המחובר לפרויקט שלכם. **אתם** אחראים לתקינות הצומת,
Kubernetes, הרשת, הרישום והאחסון, וכן לכל אספן OpenTelemetry שאתם מפעילים.

**פתרון בעיות**

| תסמין | בדיקה |
|---|---|
| `azd provision` או התקנת התוסף מסתיימים בפקיעת זמן | כללי תעבורה יוצאת עבור התוסף של AKS ונקודות הקצה של Microsoft Container Registry |
| `azd provision` נכשל עם שגיאת הרשאה | דרושים לכם Owner, או Contributor יחד עם Role Based Access Control Administrator. אחרת, בקשו ממנהל מערכת [להכין את המשאבים באופן ידני](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| ההפעלה נכשלת עם שגיאת הרשאה למודל | התפקיד מוקצה ל- **מופע הסוכן** ישות אבטחה, והיקף ההרשאה מוגדר לחשבון **שמארח את המודל**; המתינו עד שההקצאה תיכנס לתוקף |
| עדיין אין `instance_identity.principal_id` כתובת IP | הפריסה עדיין לא הסתיימה. המתינו ואז הריצו שוב את `azd ai agent show --output json` ואת `azd ai agent doctor` |
| Foundry לא מצליח להתחבר לאשכול | `foundry-router` יש כתובת IP של מאזן עומסים, כלל הכניסה תואם לה, והאזור אינו מופיע ברשימת הבעיות הידועות |
| הגדרת AKS אינה מזוהה על ידי `azd` | הגדרתם את `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` ב- **המעטפת הזו, ו-** התוסף שלכם תומך ב-BYO AKS `microsoft.foundry` הדוגמה הרשמית מציינת שייתכן שהחבילה הסטנדרטית עדיין אינה כוללת יכולת תצוגה מקדימה (הדוגמה הרשמית מציינת שייתכן שהחבילה הסטנדרטית עדיין אינה כוללת יכולת תצוגה מקדימה) |
| `kubectl` מציג את האשכול הלא נכון או מבקש מכם להיכנס | `KUBECONFIG` מצביע על הקובץ של השיעור **במעטפת הזו**. הריצו את `kubectl config current-context`, ואז הריצו את `kubelogin convert-kubeconfig -l azurecli` שוב |

עיינו ב-
[מדריך לפתרון בעיות](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
לקבלת אבחון מעמיק יותר.

לשערי הערכה של בקשות משיכה, לבדיקות עשן ולקידום מדורג של גרסאות סוכן, עיינו ב-
[שיעור 13: CI/CD לסוכנים](../lesson-13-agent-cicd/README.md).

לשערי הערכה של בקשות משיכה, לבדיקות עשן ולקידום מדורג של גרסאות סוכן, עיינו ב-
[שיעור 13: CI/CD לסוכנים](../lesson-13-agent-cicd/README.md).

---

## 9. ניקוי

הצמתים של AKS, הרישום, האחסון ופריסת המודל ממשיכים לעלות כסף עד שמוחקים
אותם. כשתסיימו, פעלו לפי התהליך המאושר בארגון שלכם, למשל מחיקת
קבוצת המשאבים שמכילה את משאבי Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

מחקו את אשכול AKS בנפרד אם יצרתם אותו עבור השיעור הזה, והסירו את קובץ
kubeconfig המקומי כדי שלא יישארו פרטי כניסה לאשכול. אל תמחקו משאבים שאינם בבעלותכם.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## בדיקת החלקים הלא מקוונים

מתיקיית השורש של המאגר:

```bash
python -m unittest -v tests.test_aks_hosting
```

הבדיקות מוודאות כל דרישת קדם (ושכל אחת מהן יכולה להיכשל), גם את Azure CLI וגם את
איותי המאפיינים של ARM REST, שהדוח לעולם אינו מדפיס מזהי משאבים, את אינווריאנטים של המניפסט
(מחבר את AKS, פורס מכולה, אין `codeConfiguration`), ושהסוכן מופעל ומשיב
`/readiness` בתוך התהליך. CI מריץ גם את `azd ai agent doctor --local-only` על המניפסט.

---

## תרגילים מעשיים

1. **מצאו את הטעות.** שמרו את הפלט של `az aks show` עבור אשכול בדיקה והריצו את בדיקת הקדם.
   תקנו כל בדיקה שנכשלה, או הסבירו למה אינכם יכולים לשנות אותה באשכול קיים.
2. **בחרו סביבת אירוח.** עבור (א) הדגמה בהאקתון, (ב) בנק שהמדיניות שלו מחייבת שכל משאבי המחשוב יהיו בתוך
   Kubernetes של המינוי שלו, ו- (ג) צוות ללא מומחיות ב-Kubernetes, החליטו בין
   אירוח בניהול Foundry לבין אשכול AKS משלכם, ונמקו את הבחירה.
3. **קראו את המניפסט.** ב- `azure.yaml`, מצאו את השורה שקובעת היכן הסוכן פועל. מה
   יקרה לאותו `azure.yaml` אם תמחקו אותו?
4. **מפו את הזהויות.** עבור כל שלב (משיכת התמונה, תמונת מצב של ההפעלה, קריאה למודל, התקנת התוסף של
   Foundry), ציינו איזו זהות מבצעת אותו.
5. **הסבת סוכן משיעור 4.** מה צריך לשנות ב- `azure.yaml` של שיעור 4 כדי לפרוס את
   הסוכן שלו ב-AKS, ועל אילו תכונות של שיעור 4 תצטרכו לוותר?

---

## משאבים

- [סוכן מתארח באשכול AKS משלכם (תצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [מדריך להתחלה מהירה: פריסת סוכן מתארח ב-AKS (תצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [דרישות קדם ודרישות AKS (תצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [ארכיטקטורה ומשאבים (תצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [זמינות תכונות ומגבלות (תצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [הגדרת כללי רשת וחומת אש עבור BYO-AKS (תצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [הכנה ידנית של משאבים עבור סוכנים מתארחים באשכול AKS משלכם](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [פתרון בעיות בסוכנים מתארחים באשכול AKS משלכם](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [דוגמה רשמית: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [סוכנים מתארחים ב-Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [תיעוד Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->