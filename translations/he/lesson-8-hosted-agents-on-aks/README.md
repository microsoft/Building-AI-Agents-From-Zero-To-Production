# שיעור 8: סוכנים מתארחים באשכול AKS משלכם (תצוגה מקדימה)

ב [שיעור 4](../lesson-4-agentdeployment/README.md) פרסתם סוכן מתארח ו-Microsoft
Foundry הפעילה אותו עבורכם. ב [שיעור 5](../lesson-5-hosted-agents-production/README.md) למדתם
כיצד למשול בו. עבור צוותים רבים, זה המקום הנכון לעצור בו.

לחלק מהארגונים יש דרישה נוספת: **עומסי העבודה של הסוכן חייבים לפעול בתוך גבול ה
Kubernetes שהם כבר מפעילים**, עם הרשת, המדיניות, הניטור ותכנון הקיבולת שלהם. התכונה של Foundry,
הסוכן המתארח של Foundry ב **אשכול AKS משלכם** המכונה גם
**הביאו את AKS שלכם (BYO AKS)**, מיועדת למקרה הזה. הסוכן שלכם פועל באשכול Azure
Kubernetes Service (AKS) שבבעלותכם, ו **Foundry Agent Service נשארת המקום שבו
אתם פורסים אותו, מנהלים גרסאות ומפעילים אותו**.

> **תצוגה מקדימה.** התכונה סוכן מתארח באשכול AKS משלכם נמצאת ב **תצוגה מקדימה ציבורית**. התנאים של
> [Supplemental Terms of Use for Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> חלים, קבוצת התכונות עשויה להשתנות, והדוגמה של Microsoft עצמה מתוארת כ *לא* כ
> תבנית המוכנה לשימוש בייצור. בנוסף, נדרשים מנוי ואזור שבהם התצוגה המקדימה זמינה. צומתי AKS, פריסת המודל, רישום הקונטיינרים, האחסון והטלמטריה כרוכים כולם ב
> חיובי Azure
> **עלויות**.

> **מה אומת במאגר הזה.** כלי הבדיקה המקדימה, הסוכן לדוגמה, ה
> מניפסט והבדיקות בשיעור הזה מכוסים בבדיקות CI לא מקוונות שאינן דורשות חשבון Azure.
> תמונת הקונטיינר נבנתה באופן מקומי: `/readiness` החזיר HTTP 200 ובדיקת התקינות של Docker
> עברה. תהליך העבודה המתארח ב-GitHub עדיין לא הופעל. שלבי ה
> הקצאת המשאבים, הפריסה ואימות האשכול מבוססים על Microsoft Learn ועל
> הדוגמה הרשמית, אך הקורס הזה **לא הפעיל אותם מתחילתם ועד סופם**: הם דורשים מנוי שבו התצוגה המקדימה זמינה
> וצומתי AKS הכרוכים בתשלום. בפרט, ה `gpt-5.1` פריסה באמצעות
> `FoundryChatClient` היא הבחירה של הקורס הזה; הדוגמה הרשמית משתמשת ב `gpt-oss-120b`. בדקו את
> [המאמר בנושא זמינות התכונה](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> כדי לברר מהו המצב העדכני לפני שתתכננו על סמך תכונה זו.

## יעדי הלמידה

בסוף השיעור תוכלו:

- להחליט מתי לארח סוכן ב **אשכול AKS משלכם** במקום באירוח המנוהל של Foundry.
- להסביר **מי מפעיל מה** (Foundry, אתם ו-Azure) ואילו **זהויות** מעורבות.
- למנות את מגבלות ה **תצוגה המקדימה** המשפיעות על התכנון שלכם לפני הבנייה.
- **לבדוק אשכול AKS** מול הדרישות המתועדות באמצעות כלי בדיקה מקדימה שניתן להריץ.
- לקרוא `azure.yaml` שמחבר פרויקט Foundry לאשכול ופורס בו **קונטיינר**
  וסוכן מתארח.
- לפרוס את הסוכן, להפעיל אותו ולנטר אותו, ולהבין אילו חלקים עליכם לנטר בעצמכם.

---

## דרישות מוקדמות

1. השלמתם את [שיעור 4](../lesson-4-agentdeployment/README.md) (ואתם יודעים מהו סוכן מתארח)
   וקראתם את [שיעור 5](../lesson-5-hosted-agents-production/README.md).
2. מנוי Azure ואזור **שבהם תצוגת BYO AKS המקדימה זמינה**. כדי לאפשר ל-Foundry ליצור
   את הזהויות התומכות ואת הקצאות התפקידים, החשבון שלכם צריך הרשאת **Owner**, או
   **Contributor** ובנוסף **Role Based Access Control Administrator**, ברמת המנוי.
   מנהל מערכת יכול להקצות אותם מראש במקום זאת; ראו
   [הכנה ידנית של משאבים](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. מכסה עבור פריסת `gpt-5.1` Global Standard ועבור מאגר צומתי הסוכן של AKS.
4. כלים מקומיים: Azure CLI, **Azure Developer CLI (`azd`) גרסה 1.27.1 ואילך**, Python 3.13,
   `kubectl` ו-Azure `kubelogin`.
5. ההרחבות שבהן משתמשת התצוגה המקדימה:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

עבור החלקים הלא מקוונים של השיעור הזה (כלי הבדיקה המקדימה והבדיקות) נדרשות לכם רק
התלויות של הקורס מתיקיית הבסיס של המאגר (`python -m pip install -r requirements.txt`).

---

## 1. למה לארח סוכנים באשכול AKS משלכם?

חשבו על כך כעל בחירה של **המקום שבו נמצאים משאבי המחשוב**. קוד הסוכן, פרוטוקול Responses ו
האופן שבו אתם קוראים לסוכן נשארים זהים. רק הבעלות על המכונות שמתחת משתנה.

| בחרו... | מתי |
|---|---|
| **אירוח מנוהל של Foundry** (שיעורים 4 ו-5) | כשאתם רוצים לצמצם למינימום את העבודה התפעולית. Microsoft מפעילה את תשתית האירוח. זוהי ברירת המחדל, והיא כוללת את מגוון התכונות הרחב ביותר. |
| **אשכול AKS משלכם** (השיעור הזה) | כשמדיניות מחייבת שעומסי עבודה יפעלו בגבול Kubernetes שלכם; כבר יש לכם נהלי ממשל, רשת, ניטור וקיבולת עבור AKS; או כשנדרשת לכם רשת, זהויות, אחסון ורישום בניהול הלקוח עבור משאבי המחשוב של הסוכן. |

האחריות היא **משותפת**:

| Microsoft מנהלת | אתם מנהלים |
|---|---|
| את Foundry Agent Service ואת ממשקי ה-API שלה | את אשכול AKS, מאגרי הצמתים, גרסאות Kubernetes ותמונות הצמתים |
| את פריסת רכיבי Foundry המותקנים באשכול ועדכונם | את הרשתות הווירטואליות, DNS, הנתיבים, חומות האש ונקודות הקצה הפרטיות |
| את תזמור הסוכנים ואת ניתוב ההפעלות המאומתות | זהויות מנוהלות, הקצאות תפקידים, אחסון ו-Azure Container Registry |
| את תקינות שירות Foundry | את קוד הסוכן, תמונות הקונטיינרים, קיבולת האשכול והניטור שלכם |

> **נקודה חשובה:** BYO AKS מעבירה את **התפעול** אליכם. אם אף אחד בצוות שלכם לא רוצה לתקן את תמונות
> הצמתים ולהתאים את גודל מאגרי הצמתים, הישארו עם האירוח המנוהל של Foundry.

---

## 2. איך זה עובד

Foundry נשארת **נקודת הכניסה לשירות**. הסוכן פועל כעומס עבודה של Kubernetes ב
מאגר צמתים ייעודי ומבודד באשכול שלכם. רכיבים המותקנים על ידי Foundry (הרחבת AKS)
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

חמש זהויות מפרידות בין תחומי האחריות. הידיעה איזו היא איזו חוסכת שעות של
ניפוי שגיאות:

| זהות | מטרה |
|---|---|
| **אתם (המפעילים)** | יוצרים את תצורת האירוח ופורסים סוכנים. הזהות אינה משמשת את הסוכן בזמן ריצה. |
| **זהות מנוהלת של האירוח** | Foundry משתמשת בה כדי להתקין ולנהל את רכיבי Foundry באשכול שלכם. |
| **זהות מנוהלת של עומס העבודה** | עומסי העבודה של הסוכן משתמשים בה כדי לגשת לאחסון תמונות המצב של ההפעלות. |
| **זהות kubelet של AKS** | מאמתת את הצומת כשהוא מושך את תמונת הסוכן שלכם מ-Azure Container Registry. קונטיינר הסוכן אינו מושך את התמונה שלו בעצמו. |
| **זהות מופע הסוכן** | זוהי הזהות של הסוכן שנפרס. היא זקוקה לגישה אל **המודל שלכם**. |

הפעלות של סוכנים מושהות ומתחדשות באמצעות אחסון ספריית הבית של כל הפעלה בארכיון אל
חשבון אחסון **שבבעלותכם**. Microsoft מנהלת את התוכן שלו, שעשוי להשתנות או להימחק
ללא הודעה מוקדמת. התייחסו אליו כאל מצב פלטפורמה, ולא כמקום לנתונים משלכם.

קראו את מאמר ה [ארכיטקטורה המלא](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
למידע על זרימת הרשת, TLS פנימי וניהול אישורים.

---

## 3. בדקו את המגבלות לפני הבנייה

תכונות רבות של סוכנים מתארחים פועלות באותו אופן בשתי אפשרויות האירוח, אך לא כולן. תכננו
בהתאם להבדלים האלה (לפי המצב בתצוגה המקדימה של דצמבר 2026; הקפידו לבדוק שוב את
[המאמר בנושא זמינות התכונה](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**לא נתמך בתצוגה המקדימה:**

- **פריסה מקוד מקור.** ה `azure.yaml` של שיעור 4 משתמש ב `codeConfiguration`. ב-AKS עליכם
  לספק **תמונת קונטיינר** במקום זאת, ולכן לשיעור הזה יש
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- פרסום ישיר אל Microsoft 365 Copilot ו-Teams.
- פקודות מחשוב להפעלות ויציאות חשופות של הפעלות.
- ממשל Azure Policy עבור תעבורה יוצאת, תמונות מצב של זיכרון בעת ההפעלה וקטלוג המיומנויות הפרטי.
- ה **סביבת ההפעלה של Microsoft Copilot**. היא סביבת ריצה לסוכני הנחיות (ראו
  [שיעור 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ולכן היא אינה רלוונטית כאן.

**זמין, עם הבדלים:**

- ההפעלות במקביל תלויות ב **קיבולת מאגר הצמתים שלכם**, ולא במגבלה קבועה של הפלטפורמה.
- מדיניות תעבורה יוצאת ברשת זמינה, למעט כותרות המבוססות על סודות.
- Terraform נתמך כ **עצמאי** Terraform, אך לא באמצעות `azd`.
- רישומי צד שלישי (JFrog, Harbor) פועלים דרך ספק אישורי Kubernetes שאתם
  מתקינים בצמתים.

**בעיה ידועה:** ב-Japan West, Poland Central, Switzerland West, UK West ו-West Central US,
התעבורה מ-Foundry אל האשכול שלכם עוברת דרך ה **רשת** הציבורית, גם עם רשת
וירטואלית מותאמת אישית.

---

## 4. שלב 1: בדקו את האשכול שלכם

אשכול שכמעט עומד בדרישות ייכשל בשלב מאוחר ואיטי. התצוגה המקדימה דורשת הגדרות ספציפיות, לכן
בדקו אותן תחילה. השיעור הזה כולל [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)כלי קטן ש
קורא את הפלט של `az aks show` ומדווח על כל דרישה מתועדת בתור **PASS**, **FAIL**
או **WARN**.

| תחום | דרישה |
|---|---|
| אשכול | AKS **Standard** (ולא Automatic), Kubernetes **1.31 ואילך**, זהות מנוהלת (ולא מנהל שירות) |
| רשת | **Azure CNI Overlay** או **Azure CNI Pod Subnet**, עם **מדיניות רשת** מופעלת (kubenet ו-Azure CNI Node Subnet נכשלים בבדיקה) |
| זהות | **מנפיק OIDC** ו **Workload Identity** מופעלים |
| מאגר סוכנים | מאגר **משתמש** ייעודי ב **Azure Linux** עם **`KataVmIsolation`**, צומת אחד לפחות, תמונת צומת `AKSAzureLinux-V3katagen2-202608.14.0` ואילך, והתווית `agents.ai.azure.com/sandbox-node=true` |
| מצב | האשכול **וגם** מאגר הסוכנים מציגים שניהם `Succeeded` |
| אזור | האשכול נמצא ב **אותו אזור** כמו חשבון Foundry, באותו מנוי |

הריצו אותו מול האשכול שלכם (הכלי לקריאה בלבד, והוא רק קורא ל `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

לחלופין, הפעילו אותו על פלט שמור, ללא גישה ל-Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

כך נראה אשכול שיש בו כמה טעויות (זו דוגמה סינתטית):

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

קוד היציאה הוא `0` כשאין כשלים, `1` כשדרישה נכשלת, ו `2` כשהאשכול
אינו ניתן לקריאה, כך שתוכלו להשתמש בכלי בצינור. הוא לעולם אינו מציג מזהי מנוי או משאבים.

> **תוצאה תקינה היא תנאי הכרחי, אך לא מספיק.** הכלי אינו בודק רשת ו
> כללי חומת אש, הרשאות, מכסה או זמינות של התצוגה המקדימה.

אין לכם אשכול תואם? מאגר הדוגמאות הרשמי,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
כולל `provision_aks` סקריפט שיוצר אשכול כזה (Azure CNI Overlay, OIDC, Workload Identity
ומאגר צמתים של Kata sandbox). הפעילו אותו פעם אחת ללא `-Apply` כדי לעיין תחילה בתוכנית, ואז הפעילו את
בדיקת הקדם על התוצאה.

---

## 5. שלב 2: תכננו את הרשת ואת ההרשאות

Foundry חייבת להגיע אל האשכול שלכם, והסוכנים שלכם חייבים להגיע אל התלויות שלהם. עברו על
[כללי הרשת וחומת האש](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**לפני** הקצאת המשאבים. הנקודות החשובות ביותר בדרך כלל:

- **תעבורה נכנסת.** Foundry מגיעה אל ה `foundry-router` שירות באשכול. ברשת פרטית, אפשרו TCP 443 מרשת המשנה המוקצית של Foundry
  רשת פרטית, אפשרו TCP 443 מרשת המשנה המוקצית של Foundry (ב `/27` או רשת משנה גדולה יותר
  המוקצית אל `Microsoft.App/environments`) מאזן העומסים הפנימי שלו. אם חשבון Foundry שלכם
  אינו משתמש בהזרקה לרשת וירטואלית פרטית (או נמצא באחד האזורים שבהם ידועה הבעיה המפורטת בהמשך),
  Foundry משתמשת במאזן עומסים **ציבורי** במקום זאת: אפשרו TCP 443 לכתובת ה-IP שלו מתג השירות
  `AzureMachineLearning` service tag (`AzureCloud` ב-East US 2 וב-Sweden Central), ואל
  תציבו לפניו שרת proxy או חומת אש של יישומי אינטרנט שמסיימים TLS.
- **תעבורה יוצאת.** אפשרו גישה להרחבת AKS, ל-Microsoft Container Registry, ל-Microsoft Entra ID,
  לרישום שלכם, לאחסון תמונות המצב של ההפעלות, לטלמטריה ולנקודות הקצה של Foundry. אל תחילו
  בדיקת TLS על מישור הבקרה של AKS, על Microsoft Container Registry או על הכניסה ל-Entra.
- **חסימת נקודות הקצה האלה עלולה לגרום להקצאת משאבים או לעדכוני הרחבה להיתקע**, ולכן
  תקיעה של `azd provision` נובעת לעיתים קרובות מבעיה בחומת האש.

---

## 6. שלב 3: קראו את הסוכן ואת המניפסט

הדוגמה קטנה במכוון, כדי ש **האירוח** יהיה נושא השיעור, ולא הסוכן.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** הוא סוכן רגיל של Microsoft Agent Framework שמוגש באמצעות
`ResponsesHostServer`, בדיוק כמו בשיעור 4. התוספת היחידה היא כלי אחד,
`describe_runtime`, שמדווח עובדות על התהליך שמגיב עם (שם מארח, גרסת Python
והאם קיימים משתני שירות של Kubernetes). ההנחיות מורות למודל לדווח
רק את מה שהכלי מחזיר, כך שהסוכן לעולם אינו *טוען* שהוא פועל ב-AKS ללא ראיות.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** בונה את התמונה. תמונה של סוכן מתארח חייבת להאזין
ביציאה **8088** ולהשיב `/readiness`, כפי שעושה זו של שיעור 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** הוא המקום שבו מופיע BYO AKS. שלושה חלקים חשובים:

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
  בלעדיו, `azd` לא יוצר את החיבור הזה. (אם יצרת את משאב Foundry ב
  פורטל Azure ובחרת באפשרות **Connected AKS cluster**, הפורטל יוצר את החיבור, ואתה
  מסיר את המקטע הזה.)
- `docker` עם `remoteBuild: true` פורס **מכולה**. אין `codeConfiguration`,
  כי פריסה ממקור אינה נתמכת ב-AKS.
- פריסת המודל היא `gpt-5.1`, תקן הקורס. הדוגמה הרשמית של Microsoft משתמשת ב
  `gpt-oss-120b` ומחליפה עבורה את ספריות הלקוח; בדוגמה הזאת נשמר אותו
  `FoundryChatClient` כמו בשאר הקורס.

> **הערה.** חשבון Foundry ואשכול AKS חייבים להיות באותו **אזור** ובאותו
> מנוי. הגדר את `AZURE_LOCATION` לאזור של האשכול.

---

## 7. שלב 4: הקצאה ופריסה

הרץ את הפקודות האלה מתוך `lesson-8-hosted-agents-on-aks`. הן יוצרות משאבים שכרוכים בתשלום. החלף את
מצייני המיקום בערכים משלך ו **לעולם אל תכלול אותם במאגר הקוד**; `azd` מאחסן ערכי סביבה ב
תיקייה שמוחרגת מ-Git `.azure/` .

**1. הפעל את התצוגה המקדימה במעטפת שמריצה את `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. צור סביבה והפנה אותה לאשכול שלך:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. הקצה משאבי Foundry (חשבון, פרויקט, מודל וחיבור AKS), ואז פרוס את הסוכן:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

המשך כשה-JSON מכיל את `instance_identity.principal_id`. זהו **המופע של הסוכן
זהות** משלב 2.

**4. הענק לסוכן גישה למודל.** התוסף אינו מקצה עבורך את התפקיד הזה. השתמש ב
ב **מופע הסוכן** ולא בזהות האירוח או עומס העבודה, והגדר את היקף ההרשאה לחשבון
Foundry שמארח את פריסת המודל:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. בדוק את המוכנות ושוחח עם הסוכן:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

התשובה השנייה אמורה לכלול את `ORCHID`, שמראה שהפעלת Foundry שמרה את ה
שיחה. `azd ai agent doctor` אינו בודק קריאות למודל, ולכן הקריאה היא הבדיקה האמיתית.
הקצאות תפקידים עשויות להימשך כמה דקות עד להתפשטותן; אם הקריאה הראשונה נכשלת עם שגיאת
הרשאה, המתן ונסה שוב.

---

## 8. שלב 5: אימות ותפעול

השתמש בפקודות **לקריאה בלבד** כדי לראות כיצד Foundry פרס את הסוכן שלך. Foundry מנהל את
המשאבים האלה, לכן רק בדוק אותם ואל תשנה אותם.

שלושת כלי Kubernetes (`az aks get-credentials`, `kubelogin` ו `kubectl`) חייבים להשתמש כולם ב
אותו **קובץ kubeconfig**. בשיעור הזה משתמשים בקובץ ייעודי, כדי שהפקודות לא יוכלו לשנות את ההקשרים של
אשכולות אחרים, ומגדירים את `KUBECONFIG` כך שכל כלי ימצא אותו. משתנה סביבה
תקף רק למעטפת הנוכחית, לכן הרץ את כל הפקודות האלה באותה הפעלה.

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

ברשימת מרחבי השמות, חפש את `foundry-system` ואת מרחב השמות של הפרויקט. ה
`foundry-router` שירות אמור לקבל כתובת IP של מאזן עומסים (ולא `<pending>`) והפוד שלו אמור להיות
במצב `Ready`. התיקייה `.azure/` מוחרגת מ-Git, כך שקובץ kubeconfig לעולם לא ייכלל בהתחייבות למאגר.

קרא את היומנים של הסוכן עצמו דרך Foundry, באמצעות מזהה ההפעלה שהודפס על ידי `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

ב-AKS, לתצפיתיות יש שתי שכבות. Foundry מתעדת **עקבות הפעלה בצד השירות** אל משאב
Application Insights שמחובר לפרויקט שלך. **אתה** אחראי על תקינות הצומת,
Kubernetes, הרשת, הרישום והאחסון, וכן על כל אוסף OpenTelemetry שתפעיל.

**פתרון בעיות**

| תסמין | בדיקה |
|---|---|
| `azd provision` או שהתקנת התוסף מסתיימת לאחר זמן קצוב | כללי יציאה עבור התוסף של AKS ונקודות הקצה של Microsoft Container Registry |
| `azd provision` נכשל עם שגיאת הרשאה | דרושה לך הרשאת Owner, או Contributor יחד עם Role Based Access Control Administrator. אחרת, בקש ממנהל מערכת [להכין את המשאבים באופן ידני](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| ההפעלה נכשלת עם שגיאת הרשאה למודל | התפקיד מוקצה ל **מופע הסוכן** שלו, והיקפו מוגדר ל **חשבון שמארח את המודל**; המתן להתפשטות ההרשאה |
| עדיין אין `instance_identity.principal_id` עדיין | הפריסה טרם הסתיימה. המתן ואז הרץ שוב את `azd ai agent show --output json` ואת `azd ai agent doctor` |
| ל-Foundry אין גישה לאשכול | `foundry-router` יש כתובת IP של מאזן עומסים, כלל הכניסה תואם לה, והאזור אינו מופיע ברשימת הבעיות המוכרות |
| הגדרת AKS אינה מזוהה על ידי `azd` | הגדרת את `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` ב **מעטפת הזאת, ו** שלך `microsoft.foundry` התוסף תומך ב-BYO AKS (הדוגמה הרשמית מציינת שייתכן שהחבילה הסטנדרטית עדיין לא כוללת יכולת תצוגה מקדימה) |
| `kubectl` מציג את האשכול הלא נכון או מבקש ממך להיכנס | `KUBECONFIG` מצביע על הקובץ של השיעור **במעטפת הזאת**. הרץ את `kubectl config current-context`, ואז הרץ את `kubelogin convert-kubeconfig -l azurecli` שוב |

לעיון ב
[מדריך פתרון הבעיות](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
לקבלת אבחון מעמיק יותר.

לשערי הערכה של בקשות משיכה, לבדיקות עשן ולקידום מדורג של גרסאות סוכנים, עיין ב
[שיעור 13: CI/ו-CD לסוכנים](../lesson-13-agent-cicd/README.md).

לשערי הערכה של בקשות משיכה, לבדיקות עשן ולקידום מדורג של גרסאות סוכנים, עיין ב
[שיעור 13: CI/ו-CD לסוכנים](../lesson-13-agent-cicd/README.md).

---

## 9. ניקוי

הצמתים של AKS, הרישום, האחסון ופריסת המודל ממשיכים לעלות כסף עד שתמחק
אותם. כשתסיים, פעל לפי התהליך המאושר של הארגון שלך, למשל מחיקת
קבוצת המשאבים שמכילה את משאבי Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

מחק בנפרד את אשכול AKS אם יצרת אותו עבור השיעור הזה, והסר את קובץ
kubeconfig המקומי כדי שלא יישארו פרטי כניסה לאשכול. אל תמחק משאבים שאינם בבעלותך.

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

מתיקיית הבסיס של המאגר:

```bash
python -m unittest -v tests.test_aks_hosting
```

הבדיקות מאמתות כל דרישת קדם (וגם שניתן לגרום לכל אחת מהן להיכשל), הן את Azure CLI והן את
שמות המאפיינים של ARM REST, שהדוח לעולם אינו מדפיס מזהי משאבים, ואת אינווריאנטי המניפסט
(מחבר את AKS, פורס מכולה, אין `codeConfiguration`), ושהסוכן מופעל ומשיב
`/readiness` בתהליך. CI מריץ גם את `azd ai agent doctor --local-only` על המניפסט.

---

## תרגילים מעשיים

1. **זהה את הטעות.** שמור את הפלט של `az aks show` עבור אשכול בדיקה והרץ את בדיקת הקדם.
   תקן כל בדיקה שנכשלה, או הסבר מדוע אינך יכול לשנות אותה באשכול קיים.
2. **בחר מארח.** עבור (א) הדגמה בהאקתון, (ב) בנק שהמדיניות שלו מחייבת שכל משאבי המחשוב יהיו בתוך
   Kubernetes שבמנוי שלו, ו (ג) צוות ללא מומחיות ב-Kubernetes, החלט אם לבחור ב
   אירוח מנוהל על ידי Foundry או באשכול AKS משלך, והצדק את הבחירה.
3. **קרא את המניפסט.** ב `azure.yaml`, מצא את השורה שקובעת היכן הסוכן פועל. מה
   קורה לאותו `azure.yaml` אם תמחק אותה?
4. **מפה את הזהויות.** עבור כל שלב (משיכת תמונה, תמונת מצב של הפעלה, קריאה למודל, התקנת התוסף של
   Foundry), ציין איזו זהות מבצעת אותו.
5. **המר סוכן משיעור 4.** מה עליך לשנות ב `azure.yaml` של שיעור 4 כדי לפרוס את
   הסוכן שלו ב-AKS, ועל אילו תכונות של שיעור 4 תצטרך לוותר?

---

## משאבים

- [סוכן מתארח באשכול AKS משלך (תצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [מדריך התחלה מהירה: פריסת סוכן מתארח ב-AKS (תצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [דרישות קדם ודרישות AKS (תצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [ארכיטקטורה ומשאבים (תצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [זמינות תכונות ומגבלות (תצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [הגדרת כללי רשת וחומת אש עבור BYO-AKS (תצוגה מקדימה)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [הכנה ידנית של משאבים עבור סוכנים מתארחים באשכול AKS שלך](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [פתרון בעיות בסוכנים מתארחים באשכול AKS משלך](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [דוגמה רשמית: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [סוכנים מתארחים ב-Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [תיעוד Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**כתב ויתור**:
מסמך זה תורגם באמצעות שירות תרגום אוטומטי [Co-op Translator](https://github.com/Azure/co-op-translator). למרות שאנו שואפים לדיוק, יש לקחת בחשבון שתרגומים אוטומטיים עלולים להכיל שגיאות או אי-דיוקים. יש להחשיב את המסמך המקורי בשפתו הטבעית כמקור הסמכות. למידע קריטי מומלץ להשתמש בתרגום מקצועי על ידי מתרגם אדם. אנו לא אחראים לכל אי-הבנה או פירוש שגוי הנובע מהשימוש בתרגום זה.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->