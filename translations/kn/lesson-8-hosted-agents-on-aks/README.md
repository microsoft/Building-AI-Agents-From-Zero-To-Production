# ಪಾಠ 8: ನಿಮ್ಮದೇ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳು (ಪೂರ್ವವೀಕ್ಷಣೆ)

ರಲ್ಲಿ [Lesson 4](../lesson-4-agentdeployment/README.md) ನೀವು ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್ ಅನ್ನು ನಿಯೋಜಿಸಿದ್ದೀರಿ ಮತ್ತು Microsoft
ರಲ್ಲಿ [Lesson 5](../lesson-5-hosted-agents-production/README.md) ನೀವು
ಅದನ್ನು ಹೇಗೆ ನಿಯಂತ್ರಿಸಬೇಕೆಂದು ಕಲಿತಿದ್ದೀರಿ. ಅನೇಕ ತಂಡಗಳಿಗೆ ಅಲ್ಲಿ ನಿಲ್ಲುವುದೇ ಸರಿಯಾದ ಆಯ್ಕೆ.

ಕೆಲವು ಸಂಸ್ಥೆಗಳಿಗೆ ಇನ್ನೊಂದು ಅವಶ್ಯಕತೆಯಿದೆ: **ಏಜೆಂಟ್ ಕೆಲಸದಭಾರಗಳು ಅವರು ಈಗಾಗಲೇ ನಿರ್ವಹಿಸುತ್ತಿರುವ
Kubernetes ಗಡಿಯೊಳಗೆ**, ತಮ್ಮದೇ ನೆಟ್‌ವರ್ಕಿಂಗ್, ನೀತಿಗಳು, ಮೇಲ್ವಿಚಾರಣೆ ಮತ್ತು
ಸಾಮರ್ಥ್ಯ ಯೋಜನೆಯೊಂದಿಗೆ ಕಾರ್ಯನಿರ್ವಹಿಸಬೇಕು. Foundryಯ **ನಿಮ್ಮದೇ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್** ಎಂದೂ ಕರೆಯಲ್ಪಡುವ
**ನಿಮ್ಮದೇ AKS ಬಳಸಿ (BYO AKS)**, ಸೌಲಭ್ಯವು ಈ ಸಂದರ್ಭಕ್ಕಾಗಿ ರೂಪಿಸಲಾಗಿದೆ. ನಿಮ್ಮದೇ ಆದ Azure
Kubernetes Service (AKS) ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ನಿಮ್ಮ ಏಜೆಂಟ್ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತದೆ ಮತ್ತು **Foundry Agent Service ಅದನ್ನು ನಿಯೋಜಿಸುವ, ಆವೃತ್ತಿ ನಿರ್ವಹಿಸುವ ಮತ್ತು ಆಹ್ವಾನಿಸುವ ಸ್ಥಳವಾಗಿಯೇ ಉಳಿಯುತ್ತದೆ
.**.

> **ಪೂರ್ವವೀಕ್ಷಣೆ.** ನಿಮ್ಮದೇ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್ ಸೌಲಭ್ಯವು **ಸಾರ್ವಜನಿಕ ಪೂರ್ವವೀಕ್ಷಣೆಯಲ್ಲಿದೆ**. ಇದಕ್ಕೆ
> [Microsoft Azure ಪೂರ್ವವೀಕ್ಷಣೆಗಳ ಪೂರಕ ಬಳಕೆಯ ನಿಯಮಗಳು](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ಅನ್ವಯಿಸುತ್ತವೆ, ಸೌಲಭ್ಯಗಳ ಸಮೂಹ ಬದಲಾಗಬಹುದು ಮತ್ತು Microsoftನದೇ ಮಾದರಿಯನ್ನು ಹೀಗೆ ವಿವರಿಸಲಾಗಿದೆ: *ಅಲ್ಲ* ಒಂದು
> ಉತ್ಪಾದನೆಗೆ ಸಿದ್ಧವಾದ ಟೆಂಪ್ಲೇಟ್. ಇದಕ್ಕೆ ಪೂರ್ವವೀಕ್ಷಣೆಗೆ ಸಕ್ರಿಯಗೊಳಿಸಿದ ಚಂದಾದಾರಿಕೆ ಮತ್ತು ಪ್ರದೇಶವೂ ಬೇಕಾಗುತ್ತದೆ. AKS ನೋಡ್‌ಗಳು, ಮಾದರಿ ನಿಯೋಜನೆ, ಕಂಟೇನರ್ ರಿಜಿಸ್ಟ್ರಿ, ಸಂಗ್ರಹಣೆ ಮತ್ತು ಟೆಲಿಮೆಟ್ರಿ ಎಲ್ಲಕ್ಕೂ
> ಪೂರ್ವವೀಕ್ಷಣೆಯೂ ಸಕ್ರಿಯಗೊಳಿಸಬೇಕು. AKS ನೋಡ್‌ಗಳು, ಮಾದರಿ ನಿಯೋಜನೆ, ಕಂಟೇನರ್ ರಿಜಿಸ್ಟ್ರಿ, ಸಂಗ್ರಹಣೆ ಮತ್ತು ಟೆಲಿಮೆಟ್ರಿ ಎಲ್ಲಕ್ಕೂ
> **Azure ಶುಲ್ಕಗಳು ವಿಧಿಸಲಾಗುತ್ತವೆ**.

> **ಈ ರೆಪೊಸಿಟರಿಯಲ್ಲಿ ಮೌಲ್ಯೀಕರಿಸಿರುವುದು.** ಪೂರ್ವಪರಿಶೀಲನಾ ಸಾಧನ, ಮಾದರಿ ಏಜೆಂಟ್,
> ಮ್ಯಾನಿಫೆಸ್ಟ್ ಮತ್ತು ಈ ಪಾಠದ ಪರೀಕ್ಷೆಗಳನ್ನು Azure ಖಾತೆಯ ಅಗತ್ಯವಿಲ್ಲದೆ ಆಫ್‌ಲೈನ್ CI ಪರಿಶೀಲನೆಗಳಿಂದ ಪರಿಶೀಲಿಸಲಾಗುತ್ತದೆ.
> ಕಂಟೇನರ್ ಇಮೇಜ್ ಅನ್ನು ಸ್ಥಳೀಯವಾಗಿ ನಿರ್ಮಿಸಲಾಗಿದೆ: `/readiness` HTTP 200 ಹಿಂತಿರುಗಿಸಿತು ಮತ್ತು Docker ಆರೋಗ್ಯ
> ಪರಿಶೀಲನೆ ಯಶಸ್ವಿಯಾಯಿತು. GitHub-ಹೋಸ್ಟ್ ಮಾಡಿದ ವರ್ಕ್‌ಫ್ಲೋ ಇನ್ನೂ ಚಾಲನೆಯಾಗಿಲ್ಲ.
> ವ್ಯವಸ್ಥೆ ಒದಗಿಸುವಿಕೆ, ನಿಯೋಜನೆ ಮತ್ತು ಕ್ಲಸ್ಟರ್-ಪರಿಶೀಲನಾ ಹಂತಗಳು Microsoft Learn ಮತ್ತು
> ಅಧಿಕೃತ ಮಾದರಿಯನ್ನು ಅನುಸರಿಸುತ್ತವೆ, ಆದರೆ ಈ ಕೋರ್ಸ್ ಅವುಗಳನ್ನು **ಆರಂಭದಿಂದ ಕೊನೆಯವರೆಗೆ ನಡೆಸಿಲ್ಲ**: ಅವುಗಳಿಗೆ ಪೂರ್ವವೀಕ್ಷಣೆಗೆ ಸಕ್ರಿಯಗೊಳಿಸಿದ
> ಚಂದಾದಾರಿಕೆ ಮತ್ತು ಶುಲ್ಕ ವಿಧಿಸುವ AKS ನೋಡ್‌ಗಳು ಬೇಕಾಗುತ್ತವೆ. ವಿಶೇಷವಾಗಿ, `gpt-5.1` ಇದರೊಂದಿಗೆ ನಿಯೋಜನೆ
> `FoundryChatClient` ಈ ಕೋರ್ಸ್‌ನ ಆಯ್ಕೆಯಾಗಿದೆ; ಅಧಿಕೃತ ಮಾದರಿಯು `gpt-oss-120b`ಅನ್ನು ಬಳಸುತ್ತದೆ. ಸೌಲಭ್ಯವನ್ನು ಅವಲಂಬಿಸಿ ಯೋಜಿಸುವ ಮೊದಲು ಪ್ರಸ್ತುತ ಸ್ಥಿತಿಗಾಗಿ
> [ಸೌಲಭ್ಯ ಲಭ್ಯತೆ ಲೇಖನವನ್ನು](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> ಪರಿಶೀಲಿಸಿ.

## ಕಲಿಕೆಯ ಉದ್ದೇಶಗಳು

ಈ ಪಾಠದ ಕೊನೆಯಲ್ಲಿ ನೀವು ಹೀಗೆ ಮಾಡಲು ಸಾಧ್ಯವಾಗುತ್ತದೆ:

- ಏಜೆಂಟ್ ಅನ್ನು ಹೋಸ್ಟ್ ಮಾಡಬೇಕಾದ ಸಂದರ್ಭವನ್ನು ನಿರ್ಧರಿಸಿ **ನಿಮ್ಮದೇ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ** Foundry ನಿರ್ವಹಿಸುವ ಹೋಸ್ಟಿಂಗ್‌ನಲ್ಲಿ ಮಾಡುವ ಬದಲು.
- ವಿವರಿಸಿ **ಯಾರು ಯಾವುದನ್ನು ನಿರ್ವಹಿಸುತ್ತಾರೆ** (Foundry, ನೀವು ಮತ್ತು Azure) ಮತ್ತು ಯಾವ **ಗುರುತುಗಳು** ಒಳಗೊಂಡಿವೆ.
- ಪೂರ್ವವೀಕ್ಷಣೆಯ **ಮಿತಿಗಳನ್ನು** ನಿರ್ಮಾಣ ಆರಂಭಿಸುವ ಮೊದಲು ನಿಮ್ಮ ವಿನ್ಯಾಸದ ಮೇಲೆ ಪರಿಣಾಮ ಬೀರುವವುಗಳನ್ನು ಪಟ್ಟಿ ಮಾಡಿ.
- **AKS ಕ್ಲಸ್ಟರ್ ಅನ್ನು** ಚಾಲನೆಯಾಗಿಸಬಹುದಾದ ಪೂರ್ವಪರಿಶೀಲನಾ ಸಾಧನದ ಮೂಲಕ ದಾಖಲಿತ ಅವಶ್ಯಕತೆಗಳಿಗೆ ಹೋಲಿಸಿ ಪರಿಶೀಲಿಸಿ.
- ಓದಿ `azure.yaml` Foundry ಪ್ರಾಜೆಕ್ಟ್ ಅನ್ನು ಕ್ಲಸ್ಟರ್‌ಗೆ ಸಂಪರ್ಕಿಸಿ, **ಕಂಟೇನರ್**
  ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್ ಅನ್ನು ನಿಯೋಜಿಸುವುದನ್ನು ಸಂಪರ್ಕಿಸುವ
- ಏಜೆಂಟ್ ಅನ್ನು ನಿಯೋಜಿಸಿ, ಆಹ್ವಾನಿಸಿ ಮತ್ತು ಮೇಲ್ವಿಚಾರಣೆ ಮಾಡಿ; ಯಾವ ಭಾಗಗಳನ್ನು ನೀವೇ ಮೇಲ್ವಿಚಾರಣೆ ಮಾಡಬೇಕು ಎಂಬುದನ್ನು ತಿಳಿಯಿರಿ.

---

## ಪೂರ್ವಾಪೇಕ್ಷಿತಗಳು

1. ಪೂರ್ಣಗೊಳಿಸಿರುವ [Lesson 4](../lesson-4-agentdeployment/README.md) (ರಲ್ಲಿ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್ ಎಂದರೇನು ಎಂದು ನಿಮಗೆ ತಿಳಿದಿದೆ)
   ಮತ್ತು ಓದಿದ್ದೀರಿ [Lesson 5](../lesson-5-hosted-agents-production/README.md).
2. BYO AKS ಪೂರ್ವವೀಕ್ಷಣೆಗೆ ಸಕ್ರಿಯಗೊಳಿಸಿದ **Azure ಚಂದಾದಾರಿಕೆ ಮತ್ತು ಪ್ರದೇಶ**. Foundry ತನ್ನ ಬೆಂಬಲ
   ಗುರುತುಗಳು ಮತ್ತು ಪಾತ್ರ ನಿಯೋಜನೆಗಳನ್ನು ರಚಿಸಲು, ನಿಮ್ಮ ಖಾತೆಗೆ **Owner**, ಅಥವಾ
   **Contributor** ಜೊತೆಗೆ **Role Based Access Control Administrator**, ಚಂದಾದಾರಿಕೆಯಲ್ಲಿ ಅಗತ್ಯವಿದೆ.
   ನಿರ್ವಾಹಕರು ಇವುಗಳನ್ನು ಮುಂಚಿತವಾಗಿ ಒದಗಿಸಬಹುದು; ನೋಡಿ
   [ಸಂಪನ್ಮೂಲಗಳನ್ನು ಕೈಯಾರೆ ಸಿದ್ಧಪಡಿಸುವುದು](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. ಒಂದು `gpt-5.1` Global Standard ನಿಯೋಜನೆ ಮತ್ತು AKS ಏಜೆಂಟ್ ನೋಡ್ ಪೂಲ್‌ಗಾಗಿ ಕೋಟಾ.
4. ಸ್ಥಳೀಯ ಸಾಧನಗಳು: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 ಅಥವಾ ನಂತರದ ಆವೃತ್ತಿ**, Python 3.13,
   `kubectl` ಮತ್ತು Azure `kubelogin`.
5. ಪೂರ್ವವೀಕ್ಷಣೆ ಬಳಸುವ ವಿಸ್ತರಣೆಗಳು:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

ಈ ಪಾಠದ ಆಫ್‌ಲೈನ್ ಭಾಗಗಳಿಗೆ (ಪೂರ್ವಪರಿಶೀಲನಾ ಸಾಧನ ಮತ್ತು ಪರೀಕ್ಷೆಗಳಿಗೆ) ನಿಮಗೆ ಕೋರ್ಸ್‌ನ
ರೆಪೊಸಿಟರಿಯ ರೂಟ್‌ನಲ್ಲಿರುವ ಅವಲಂಬನೆಗಳು ಮಾತ್ರ ಬೇಕು (`python -m pip install -r requirements.txt`).

---

## 1. ನಿಮ್ಮದೇ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಏಜೆಂಟ್‌ಗಳನ್ನು ಏಕೆ ಹೋಸ್ಟ್ ಮಾಡಬೇಕು?

ಇದನ್ನು ಆಯ್ಕೆಮಾಡುವಂತೆ ಪರಿಗಣಿಸಿ **ಕಂಪ್ಯೂಟ್ ಎಲ್ಲಿ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತದೆ ಎಂಬುದನ್ನು**. ಏಜೆಂಟ್ ಕೋಡ್, Responses ಪ್ರೋಟೋಕಾಲ್ ಮತ್ತು
ಏಜೆಂಟ್ ಅನ್ನು ಕರೆಯುವ ವಿಧಾನ ಒಂದೇ ಆಗಿರುತ್ತವೆ. ಕೆಳಗಿರುವ ಯಂತ್ರಗಳ ಮಾಲೀಕರು ಮಾತ್ರ ಬದಲಾಗುತ್ತಾರೆ.

| ಆಯ್ಕೆಮಾಡಿ... | ಯಾವಾಗ |
|---|---|
| **Foundry ನಿರ್ವಹಿಸುವ ಹೋಸ್ಟಿಂಗ್** (ಪಾಠಗಳು 4 ಮತ್ತು 5) | ನೀವು ಸಾಧ್ಯವಾದಷ್ಟು ಕಡಿಮೆ ಕಾರ್ಯಾಚರಣಾ ಕೆಲಸ ಬಯಸುತ್ತೀರಿ. Microsoft ಹೋಸ್ಟಿಂಗ್ ಮೂಲಸೌಕರ್ಯವನ್ನು ನಡೆಸುತ್ತದೆ. ಇದು ಡೀಫಾಲ್ಟ್ ಆಯ್ಕೆಯಾಗಿದ್ದು, ಹೆಚ್ಚಿನ ಸೌಲಭ್ಯಗಳನ್ನು ಹೊಂದಿದೆ. |
| **ನಿಮ್ಮದೇ AKS ಕ್ಲಸ್ಟರ್** (ಈ ಪಾಠ) | ನೀತಿಯ ಪ್ರಕಾರ ಕೆಲಸದಭಾರಗಳು ನಿಮ್ಮ Kubernetes ಗಡಿಯೊಳಗೆ ಕಾರ್ಯನಿರ್ವಹಿಸಬೇಕು; ನೀವು ಈಗಾಗಲೇ AKS ಆಡಳಿತ, ನೆಟ್‌ವರ್ಕಿಂಗ್, ಮೇಲ್ವಿಚಾರಣೆ ಮತ್ತು ಸಾಮರ್ಥ್ಯ ಅಭ್ಯಾಸಗಳನ್ನು ಹೊಂದಿದ್ದೀರಿ; ಅಥವಾ ಏಜೆಂಟ್ ಕಂಪ್ಯೂಟ್‌ಗಾಗಿ ಗ್ರಾಹಕ-ನಿರ್ವಹಿತ ನೆಟ್‌ವರ್ಕಿಂಗ್, ಗುರುತುಗಳು, ಸಂಗ್ರಹಣೆ ಮತ್ತು ರಿಜಿಸ್ಟ್ರಿ ಅಗತ್ಯವಿದೆ. |

ಜವಾಬ್ದಾರಿಯನ್ನು **ಹಂಚಿಕೊಳ್ಳಲಾಗುತ್ತದೆ**:

| Microsoft ನಿರ್ವಹಿಸುವುದು | ನೀವು ನಿರ್ವಹಿಸುವುದು |
|---|---|
| Foundry Agent Service ಮತ್ತು ಅದರ APIಗಳು | AKS ಕ್ಲಸ್ಟರ್, ನೋಡ್ ಪೂಲ್‌ಗಳು, Kubernetes ಆವೃತ್ತಿಗಳು ಮತ್ತು ನೋಡ್ ಇಮೇಜ್‌ಗಳು |
| ನಿಮ್ಮ ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಸ್ಥಾಪಿಸಲಾದ Foundry ಘಟಕಗಳನ್ನು ನಿಯೋಜಿಸುವುದು ಮತ್ತು ನವೀಕರಿಸುವುದು | ವರ್ಚುವಲ್ ನೆಟ್‌ವರ್ಕ್‌ಗಳು, DNS, ರೂಟ್‌ಗಳು, ಫೈರ್‌ವಾಲ್‌ಗಳು ಮತ್ತು ಖಾಸಗಿ ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳು |
| ಏಜೆಂಟ್ ಆರ್ಕೆಸ್ಟ್ರೇಷನ್ ಮತ್ತು ದೃಢೀಕೃತ ಆಹ್ವಾನ ರೂಟಿಂಗ್ | ನಿರ್ವಹಿತ ಗುರುತುಗಳು, ಪಾತ್ರ ನಿಯೋಜನೆಗಳು, ಸಂಗ್ರಹಣೆ ಮತ್ತು Azure Container Registry |
| Foundry ಸೇವೆಯ ಆರೋಗ್ಯ | ಏಜೆಂಟ್ ಕೋಡ್, ಕಂಟೇನರ್ ಇಮೇಜ್‌ಗಳು, ಕ್ಲಸ್ಟರ್ ಸಾಮರ್ಥ್ಯ ಮತ್ತು ನಿಮ್ಮದೇ ಮೇಲ್ವಿಚಾರಣೆ |

> **ಮುಖ್ಯ ಅಂಶ:** BYO AKS **ಕಾರ್ಯಾಚರಣೆಗಳನ್ನು** ನಿಮ್ಮ ಪಾಲಿಗೆ ವರ್ಗಾಯಿಸುತ್ತದೆ. ನಿಮ್ಮ ತಂಡದಲ್ಲಿ ನೋಡ್
> ಇಮೇಜ್‌ಗಳಿಗೆ ಪ್ಯಾಚ್ ಹಾಕಲು ಮತ್ತು ನೋಡ್ ಪೂಲ್‌ಗಳ ಗಾತ್ರ ನಿರ್ಧರಿಸಲು ಯಾರೂ ಬಯಸದಿದ್ದರೆ, Foundry ನಿರ್ವಹಿಸುವ ಹೋಸ್ಟಿಂಗ್‌ನಲ್ಲೇ ಇರಿ.

---

## 2. ಇದು ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ

Foundryಯೇ **ಸೇವೆಯ ಪ್ರವೇಶ ಬಿಂದುವಾಗಿ ಉಳಿಯುತ್ತದೆ**. ಏಜೆಂಟ್ ನಿಮ್ಮ ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿರುವ
ಮೀಸಲಾದ, ಸ್ಯಾಂಡ್‌ಬಾಕ್ಸ್ ಮಾಡಿದ ನೋಡ್ ಪೂಲ್‌ನಲ್ಲಿ Kubernetes ಕೆಲಸದಭಾರವಾಗಿ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತದೆ. Foundry ಸ್ಥಾಪಿಸಿದ ಘಟಕಗಳು (ಒಂದು AKS ವಿಸ್ತರಣೆ)
ಏಜೆಂಟ್ ನಿಯೋಜನೆಗಳನ್ನು Kubernetes ಸಂಪನ್ಮೂಲಗಳಾಗಿ ಪರಿವರ್ತಿಸಿ, ಅವುಗಳಿಗೆ ವಿನಂತಿಗಳನ್ನು ರೂಟ್ ಮಾಡುತ್ತವೆ.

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

ಐದು ಗುರುತುಗಳು ಜವಾಬ್ದಾರಿಗಳನ್ನು ಪ್ರತ್ಯೇಕವಾಗಿರಿಸುತ್ತವೆ. ಯಾವುದು ಯಾವುದು ಎಂದು ತಿಳಿದಿದ್ದರೆ
ದೋಷನಿವಾರಣೆಗೆ ಗಂಟೆಗಳು ಉಳಿಯುತ್ತವೆ:

| ಗುರುತು | ಉದ್ದೇಶ |
|---|---|
| **ನೀವು (ನಿರ್ವಾಹಕರು)** | ಹೋಸ್ಟಿಂಗ್ ಕಾನ್ಫಿಗರೇಶನ್ ರಚಿಸಿ ಏಜೆಂಟ್‌ಗಳನ್ನು ನಿಯೋಜಿಸುತ್ತಾರೆ. ಚಾಲನೆಯಲ್ಲಿರುವ ಏಜೆಂಟ್ ಇದನ್ನು ಬಳಸುವುದಿಲ್ಲ. |
| **ಹೋಸ್ಟಿಂಗ್ ನಿರ್ವಹಿತ ಗುರುತು** | ನಿಮ್ಮ ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ Foundry ಘಟಕಗಳನ್ನು ಸ್ಥಾಪಿಸಲು ಮತ್ತು ನಿರ್ವಹಿಸಲು Foundry ಇದನ್ನು ಬಳಸುತ್ತದೆ. |
| **ವರ್ಕ್‌ಲೋಡ್ ನಿರ್ವಹಿತ ಗುರುತು** | ಸೆಷನ್ ಸ್ನ್ಯಾಪ್‌ಶಾಟ್ ಸಂಗ್ರಹಣೆಯನ್ನು ಪ್ರವೇಶಿಸಲು ಏಜೆಂಟ್ ಕೆಲಸದಭಾರಗಳು ಬಳಸುತ್ತವೆ. |
| **AKS kubelet ಗುರುತು** | Azure Container Registryಯಿಂದ ನಿಮ್ಮ ಏಜೆಂಟ್ ಇಮೇಜ್ ಅನ್ನು ಪಡೆಯುವಾಗ ನೋಡ್ ದೃಢೀಕರಿಸಲು ಬಳಸುತ್ತದೆ. ಏಜೆಂಟ್ ಕಂಟೇನರ್ ತನ್ನದೇ ಇಮೇಜ್ ಅನ್ನು ಪಡೆಯುವುದಿಲ್ಲ. |
| **ಏಜೆಂಟ್ ಇನ್‌ಸ್ಟನ್ಸ್ ಗುರುತು** | ನಿಯೋಜಿಸಿದ ಏಜೆಂಟ್‌ನದೇ ಗುರುತು. ಇದಕ್ಕೆ ನಿಮ್ಮ **ಮಾದರಿಯ**. |

ಏಜೆಂಟ್ ಸೆಷನ್‌ಗಳನ್ನು ತಾತ್ಕಾಲಿಕವಾಗಿ ಸ್ಥಗಿತಗೊಳಿಸಿ ಪುನರಾರಂಭಿಸುವಾಗ, ಪ್ರತಿ ಸೆಷನ್‌ನ ಹೋಮ್ ಡೈರೆಕ್ಟರಿಯನ್ನು ಆರ್ಕೈವ್ ಮಾಡುವ ಮೂಲಕ
ಸಂಗ್ರಹಣಾ ಖಾತೆಗೆ **ಆದರೆ ನೀವು ಮಾಲೀಕರಾಗಿರುತ್ತೀರಿ**. ಅದರ ವಿಷಯಗಳನ್ನು Microsoft ನಿರ್ವಹಿಸುತ್ತದೆ; ಅವುಗಳನ್ನು ಬದಲಾಯಿಸಬಹುದು ಅಥವಾ ಅಳಿಸಬಹುದು
ಮುನ್ನೆಚ್ಚರಿಕೆಯಿಲ್ಲದೆ. ಅದನ್ನು ನಿಮ್ಮ ಸ್ವಂತ ಡೇಟಾ ಇಡುವ ಸ್ಥಳವೆಂದು ಅಲ್ಲ, ಪ್ಲಾಟ್‌ಫಾರ್ಮ್ ಸ್ಥಿತಿಯೆಂದು ಪರಿಗಣಿಸಿ.

ಪೂರ್ಣ [ಆರ್ಕಿಟೆಕ್ಚರ್ ಲೇಖನವನ್ನು](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
ನೆಟ್‌ವರ್ಕ್ ಹರಿವುಗಳು, ಆಂತರಿಕ TLS ಮತ್ತು ಪ್ರಮಾಣಪತ್ರ ನಿರ್ವಹಣೆಯ ಕುರಿತು ಓದಿ.

---

## 3. ನಿರ್ಮಿಸುವ ಮೊದಲು ಮಿತಿಗಳನ್ನು ಪರಿಶೀಲಿಸಿ

ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ನ ಹಲವು ಸೌಲಭ್ಯಗಳು ಎರಡೂ ಹೋಸ್ಟಿಂಗ್ ಆಯ್ಕೆಗಳಲ್ಲಿ ಒಂದೇ ರೀತಿಯಾಗಿ ಕೆಲಸ ಮಾಡುತ್ತವೆ, ಆದರೆ ಎಲ್ಲವೂ ಅಲ್ಲ. ಈ ವ್ಯತ್ಯಾಸಗಳನ್ನು ಗಮನದಲ್ಲಿಟ್ಟುಕೊಂಡು
ಯೋಜಿಸಿ (ಡಿಸೆಂಬರ್ 2026ರ ಪೂರ್ವವೀಕ್ಷಣೆಯ ಸ್ಥಿತಿ; ಯಾವಾಗಲೂ
[ಸೌಲಭ್ಯ ಲಭ್ಯತೆ ಲೇಖನವನ್ನು](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**ಪೂರ್ವವೀಕ್ಷಣೆಯಲ್ಲಿ ಬೆಂಬಲಿತವಲ್ಲ:**

- **ಮೂಲ ಕೋಡ್‌ನಿಂದ ನಿಯೋಜಿಸುವುದು.** Lesson 4ರ `azure.yaml` ಇದನ್ನು ಬಳಸುತ್ತದೆ `codeConfiguration`. AKSನಲ್ಲಿ ನೀವು
  ಒದಗಿಸಬೇಕು **ಕಂಟೇನರ್ ಇಮೇಜ್ ಅನ್ನು** ಬದಲಿಗೆ; ಅದಕ್ಕಾಗಿಯೇ ಈ ಪಾಠಕ್ಕೆ ತನ್ನದೇ ಆದ
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot ಮತ್ತು Teamsಗೆ ನೇರವಾಗಿ ಪ್ರಕಟಿಸುವುದು.
- ಸೆಷನ್ ಕಂಪ್ಯೂಟ್ ಕಮಾಂಡ್‌ಗಳು ಮತ್ತು ಬಹಿರಂಗಪಡಿಸಿದ ಸೆಷನ್ ಪೋರ್ಟ್‌ಗಳು.
- ಹೊರಗামী ಸಂಪರ್ಕ, ಪ್ರಾರಂಭಿಕ ಮೆಮೊರಿ ಸ್ನ್ಯಾಪ್‌ಶಾಟ್‌ಗಳು ಮತ್ತು ಖಾಸಗಿ ಕೌಶಲ್ಯ ಕ್ಯಾಟಲಾಗ್‌ಗಾಗಿ Azure Policy ಆಡಳಿತ.
- ಇದು **Microsoft Copilot harness**. ಪ್ರಾಂಪ್ಟ್ ಏಜೆಂಟ್‌ಗಳ ರನ್‌ಟೈಮ್ ಆಗಿದೆ (ನೋಡಿ
  [Lesson 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ಆದ್ದರಿಂದ ಇದು ಇಲ್ಲಿ ಅನ್ವಯಿಸುವುದಿಲ್ಲ.

**ವ್ಯತ್ಯಾಸಗಳೊಂದಿಗೆ ಲಭ್ಯ:**

- ಸಮಕಾಲೀನ ಸೆಷನ್‌ಗಳ ಸಂಖ್ಯೆ ಅವಲಂಬಿತವಾಗಿರುವುದು **ನಿಮ್ಮ ನೋಡ್ ಪೂಲ್‌ನ ಸಾಮರ್ಥ್ಯದ ಮೇಲೆ**, ನಿಗದಿತ ಪ್ಲಾಟ್‌ಫಾರ್ಮ್ ಮಿತಿಯ ಮೇಲೆ ಅಲ್ಲ.
- ರಹಸ್ಯ-ಆಧಾರಿತ ಹೆಡರ್‌ಗಳನ್ನು ಹೊರತುಪಡಿಸಿ, ನೆಟ್‌ವರ್ಕ್ ಹೊರಹೋಗುವಿಕೆ ನೀತಿ ಲಭ್ಯವಿದೆ.
- Terraform ಕೆಲಸ ಮಾಡುತ್ತದೆ **ಸ್ವತಂತ್ರ** Terraform ಆಗಿ, ಆದರೆ ಇದರ ಮೂಲಕವಲ್ಲ `azd`.
- ಮೂರನೇ-ಪಕ್ಷದ ರಿಜಿಸ್ಟ್ರಿಗಳು (JFrog, Harbor) Kubernetes ಕ್ರೆಡೆನ್ಷಿಯಲ್ ಪ್ರೊವೈಡರ್ ಮೂಲಕ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತವೆ; ಅದನ್ನು ನೀವು
  ನೋಡ್‌ಗಳಲ್ಲಿ ಸ್ಥಾಪಿಸಬೇಕು.

**ತಿಳಿದಿರುವ ಸಮಸ್ಯೆ:** Japan West, Poland Central, Switzerland West, UK West ಮತ್ತು West Central US ಪ್ರದೇಶಗಳಲ್ಲಿ,
Foundryಯಿಂದ ನಿಮ್ಮ ಕ್ಲಸ್ಟರ್‌ಗೆ ಹೋಗುವ ಟ್ರಾಫಿಕ್ **ಸಾರ್ವಜನಿಕ** ನೆಟ್‌ವರ್ಕ್ ಮೂಲಕ ಸಾಗುತ್ತದೆ; ಕಸ್ಟಮ್ ವರ್ಚುವಲ್
ನೆಟ್‌ವರ್ಕ್ ಇದ್ದರೂ ಸಹ.

---

## 4. ಹಂತ 1: ನಿಮ್ಮ ಕ್ಲಸ್ಟರ್ ಪರಿಶೀಲಿಸಿ

ಬಹುತೇಕ ಸರಿಯಾಗಿರುವ ಕ್ಲಸ್ಟರ್ ಕೂಡ ಕೊನೆಯ ಹಂತದಲ್ಲಿ ನಿಧಾನವಾಗಿ ವಿಫಲವಾಗಬಹುದು. ಪೂರ್ವವೀಕ್ಷಣೆಗೆ ನಿರ್ದಿಷ್ಟ ಸೆಟ್ಟಿಂಗ್‌ಗಳು ಬೇಕಾಗಿರುವುದರಿಂದ,
ಮೊದಲು ಅವನ್ನು ಪರಿಶೀಲಿಸಿ. ಈ ಪಾಠದಲ್ಲಿ [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)ಒಂದು ಚಿಕ್ಕ ಸಾಧನವಿದೆ; ಅದು
ಇದರ ಔಟ್‌ಪುಟ್ ಓದಿ `az aks show` ದಾಖಲಿತ ಪ್ರತಿಯೊಂದು ಅವಶ್ಯಕತೆಯನ್ನು ಹೀಗೆ ವರದಿ ಮಾಡುತ್ತದೆ: **PASS**, **FAIL**
ಅಥವಾ **WARN**.

| ವಿಭಾಗ | ಅವಶ್ಯಕತೆ |
|---|---|
| ಕ್ಲಸ್ಟರ್ | AKS **Standard** (Automatic ಅಲ್ಲ), Kubernetes **1.31 ಅಥವಾ ನಂತರದ ಆವೃತ್ತಿ**, ನಿರ್ವಹಿತ ಗುರುತು (ಸೇವಾ ಪ್ರಿನ್ಸಿಪಲ್ ಅಲ್ಲ) |
| ನೆಟ್‌ವರ್ಕಿಂಗ್ | **Azure CNI Overlay** ಅಥವಾ **Azure CNI Pod Subnet**, ಜೊತೆಗೆ **ನೆಟ್‌ವರ್ಕ್ ನೀತಿ** ಸಕ್ರಿಯಗೊಳಿಸಿರಬೇಕು (kubenet ಮತ್ತು Azure CNI Node Subnet ವಿಫಲವಾಗುತ್ತವೆ) |
| ಗುರುತು | **OIDC issuer** ಮತ್ತು **Workload Identity** ಸಕ್ರಿಯಗೊಳಿಸಿರಬೇಕು |
| ಏಜೆಂಟ್ ಪೂಲ್ | ಮೀಸಲಾದ **User** ಪೂಲ್, **Azure Linux** ನಲ್ಲಿ ಇರಬೇಕು; ಜೊತೆಗೆ **`KataVmIsolation`**, ಕನಿಷ್ಠ ಒಂದು ನೋಡ್, ನೋಡ್ ಇಮೇಜ್ `AKSAzureLinux-V3katagen2-202608.14.0` ಅಥವಾ ನಂತರದ ಆವೃತ್ತಿ ಮತ್ತು ಲೇಬಲ್ `agents.ai.azure.com/sandbox-node=true` |
| ಸ್ಥಿತಿ | ಕ್ಲಸ್ಟರ್ **ಮತ್ತು** ಏಜೆಂಟ್ ಪೂಲ್ ಎರಡೂ ವರದಿ ಮಾಡಬೇಕು `Succeeded` |
| ಪ್ರದೇಶ | ಕ್ಲಸ್ಟರ್ **ಅದೇ ಪ್ರದೇಶದಲ್ಲಿರಬೇಕು** Foundry ಖಾತೆಯ ಪ್ರದೇಶದಂತೆಯೇ, ಅದೇ ಚಂದಾದಾರಿಕೆಯಲ್ಲಿರಬೇಕು |

ನಿಮ್ಮ ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಇದನ್ನು ಚಲಾಯಿಸಿ (ಓದಲು ಮಾತ್ರ; ಇದು ಕೇವಲ ಕರೆಗಳನ್ನು ಮಾಡುತ್ತದೆ `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

ಅಥವಾ Azure ಪ್ರವೇಶವಿಲ್ಲದೆ, ಉಳಿಸಿದ ಔಟ್‌ಪುಟ್‌ನಲ್ಲಿ ಇದನ್ನು ಚಲಾಯಿಸಿ:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

ಕೆಲವು ತಪ್ಪುಗಳಿರುವ ಕ್ಲಸ್ಟರ್ ಹೀಗಿರುತ್ತದೆ (ಇದು ಕೃತಕ ಉದಾಹರಣೆ):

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

ಯಾವುದೂ ವಿಫಲವಾಗದಿದ್ದರೆ ನಿರ್ಗಮನ ಕೋಡ್ `0` ವೈಫಲ್ಯವಿಲ್ಲದಾಗ, `1` ಅವಶ್ಯಕತೆ ವಿಫಲವಾದಾಗ ಮತ್ತು `2` ಕ್ಲಸ್ಟರ್
ಓದಲು ಸಾಧ್ಯವಾಗದಾಗ ಹೀಗಿರುತ್ತದೆ; ಆದ್ದರಿಂದ ಇದನ್ನು ಪೈಪ್‌ಲೈನ್‌ನಲ್ಲಿ ಬಳಸಬಹುದು. ಇದು ಚಂದಾದಾರಿಕೆ ಅಥವಾ ಸಂಪನ್ಮೂಲ IDಗಳನ್ನು ಎಂದಿಗೂ ಮುದ್ರಿಸುವುದಿಲ್ಲ.

> **ಯಶಸ್ವಿ ಫಲಿತಾಂಶ ಅಗತ್ಯ, ಆದರೆ ಅದೊಂದೇ ಸಾಕಾಗುವುದಿಲ್ಲ.** ಈ ಸಾಧನವು ನೆಟ್‌ವರ್ಕಿಂಗ್ ಮತ್ತು
> ಫೈರ್‌ವಾಲ್ ನಿಯಮಗಳು, ಅನುಮತಿಗಳು, ಕೋಟಾ ಅಥವಾ ಪೂರ್ವವೀಕ್ಷಣೆ ಸಕ್ರಿಯಗೊಳಿಸುವಿಕೆಯನ್ನು ಪರಿಶೀಲಿಸುವುದಿಲ್ಲ.

ಹೊಂದಾಣಿಕೆಯ ಕ್ಲಸ್ಟರ್ ಇಲ್ಲವೇ? ಅಧಿಕೃತ ಮಾದರಿ ರೆಪೊಸಿಟರಿ,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
ಒಂದು `provision_aks` ಕ್ಲಸ್ಟರ್ ರಚಿಸುವ ಸ್ಕ್ರಿಪ್ಟ್ ಅನ್ನು (Azure CNI Overlay, OIDC, Workload Identity
ಮತ್ತು Kata ಸ್ಯಾಂಡ್‌ಬಾಕ್ಸ್ ಪೂಲ್‌ನೊಂದಿಗೆ)ಯೋಜನೆಯನ್ನು ಮೊದಲು ಪರಿಶೀಲಿಸಲು `-Apply` ಇಲ್ಲದೆ ಒಮ್ಮೆ ಚಲಾಯಿಸಿ, ನಂತರ
ಫಲಿತಾಂಶದಲ್ಲಿ ಪೂರ್ವಪರಿಶೀಲನೆ ನಡೆಸಿ.

---

## 5. ಹಂತ 2: ನೆಟ್‌ವರ್ಕಿಂಗ್ ಮತ್ತು ಅನುಮತಿಗಳನ್ನು ಯೋಜಿಸಿ

Foundry ನಿಮ್ಮ ಕ್ಲಸ್ಟರ್ ಅನ್ನು ತಲುಪಬೇಕು ಮತ್ತು ನಿಮ್ಮ ಏಜೆಂಟ್‌ಗಳು ತಮ್ಮ ಅವಲಂಬನೆಗಳನ್ನು ತಲುಪಬೇಕು. ಇವುಗಳನ್ನು ಪರಿಶೀಲಿಸಿ
[ನೆಟ್‌ವರ್ಕ್ ಮತ್ತು ಫೈರ್‌ವಾಲ್ ನಿಯಮಗಳನ್ನು](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**ಸಂಪನ್ಮೂಲಗಳನ್ನು ಒದಗಿಸುವ** ಮೊದಲು. ಹೆಚ್ಚಾಗಿ ಮುಖ್ಯವಾಗುವ ಅಂಶಗಳು:

- **ಒಳಬರುವ ಸಂಪರ್ಕ.** Foundry ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿರುವ `foundry-router` ಸೇವೆಯನ್ನು ತಲುಪುತ್ತದೆ. ಖಾಸಗಿ
  ನೆಟ್‌ವರ್ಕಿಂಗ್‌ನೊಂದಿಗೆ, Foundry ನಿಯೋಜಿತ ಸಬ್‌ನೆಟ್‌ನಿಂದ TCP 443 ಅನ್ನು ಅನುಮತಿಸಿ (ಒಂದು `/27` ಅಥವಾ ಅದಕ್ಕಿಂತ ದೊಡ್ಡ ಸಬ್‌ನೆಟ್ ಅನ್ನು
  ನಿಯೋಜಿಸಿ `Microsoft.App/environments`) ಅದರ ಆಂತರಿಕ ಲೋಡ್ ಬ್ಯಾಲೆನ್ಸರ್‌ಗೆ. ನಿಮ್ಮ Foundry
  ಖಾತೆಯು ಖಾಸಗಿ ವರ್ಚುವಲ್ ನೆಟ್‌ವರ್ಕ್ ಇಂಜೆಕ್ಷನ್ ಬಳಸದೇ ಇದ್ದರೆ (ಮತ್ತು ಕೆಳಗಿನ ತಿಳಿದಿರುವ ಸಮಸ್ಯೆಯ ಪ್ರದೇಶಗಳಲ್ಲಿದ್ದರೆ,),
  Foundry **ಸಾರ್ವಜನಿಕ** ಲೋಡ್ ಬ್ಯಾಲೆನ್ಸರ್ ಬಳಸುತ್ತದೆ: ಈ IPಗೆ TCP 443 ಅನ್ನು ಅನುಮತಿಸಿ; ಅದಕ್ಕೆ ಮೂಲವಾಗಿ
  `AzureMachineLearning` ಸೇವಾ ಟ್ಯಾಗ್ (`AzureCloud` East US 2 ಮತ್ತು Sweden Centralನಲ್ಲಿ)ಬಳಸಿ, ಮತ್ತು ಅದರ ಮುಂದೆ TLS ಅನ್ನು ಕೊನೆಗೊಳಿಸುವ
  ಪ್ರಾಕ್ಸಿ ಅಥವಾ ವೆಬ್ ಅಪ್ಲಿಕೇಶನ್ ಫೈರ್‌ವಾಲ್ ಇರಿಸಬೇಡಿ.
- **ಹೊರಹೋಗುವ ಸಂಪರ್ಕ.** AKS ವಿಸ್ತರಣೆ, Microsoft Container Registry, Microsoft Entra ID,
  ನಿಮ್ಮ ರಿಜಿಸ್ಟ್ರಿ, ಸೆಷನ್ ಸ್ನ್ಯಾಪ್‌ಶಾಟ್ ಸಂಗ್ರಹಣೆ, ಟೆಲಿಮೆಟ್ರಿ ಮತ್ತು ನಿಮ್ಮ Foundry ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳಿಗೆ ಅನುಮತಿ ನೀಡಿ. ಇವುಗಳ ಮೇಲೆ
  TLS ಪರಿಶೀಲನೆ ನಡೆಸಬೇಡಿ: AKS ನಿಯಂತ್ರಣ ಪ್ಲೇನ್, Microsoft Container Registry ಅಥವಾ Entra ಸೈನ್-ಇನ್.
- **ಈ ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳನ್ನು ನಿರ್ಬಂಧಿಸಿದರೆ ಸಂಪನ್ಮೂಲ ಒದಗಿಸುವಿಕೆ ಅಥವಾ ವಿಸ್ತರಣೆ ನವೀಕರಣಗಳು ಸಮಯ ಮೀರಬಹುದು**, ಆದ್ದರಿಂದ
  ಸ್ಥಗಿತಗೊಂಡ `azd provision` ಸಾಮಾನ್ಯವಾಗಿ ಫೈರ್‌ವಾಲ್ ಸಮಸ್ಯೆಯಾಗಿರುತ್ತದೆ.

---

## 6. ಹಂತ 3: ಏಜೆಂಟ್ ಮತ್ತು ಮ್ಯಾನಿಫೆಸ್ಟ್ ಓದಿ

ಮಾದರಿಯನ್ನು ಉದ್ದೇಶಪೂರ್ವಕವಾಗಿ ಸರಳವಾಗಿ ಇಡಲಾಗಿದೆ; ಹೀಗೆ **ಹೋಸ್ಟಿಂಗ್** ಪಾಠದ ವಿಷಯವಾಗುತ್ತದೆ, ಏಜೆಂಟ್ ಅಲ್ಲ.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** ಇದು ಸಾಮಾನ್ಯ Microsoft Agent Framework ಏಜೆಂಟ್ ಆಗಿದ್ದು, ಇದನ್ನು
`ResponsesHostServer`ಮೂಲಕ ಒದಗಿಸಲಾಗುತ್ತದೆ; Lesson 4ರಂತೆಯೇ. ಇದಕ್ಕೆ ಸೇರಿಸಿರುವುದು ಒಂದೇ ಸಾಧನ,
`describe_runtime`ಇದು ಉತ್ತರಿಸುವ ಪ್ರಕ್ರಿಯೆಯ ಕುರಿತು ಮಾಹಿತಿಯನ್ನು ವರದಿ ಮಾಡುತ್ತದೆ: (ಹೋಸ್ಟ್ ಹೆಸರು, Python ಆವೃತ್ತಿ
ಮತ್ತು Kubernetes ಸೇವಾ ವೇರಿಯೇಬಲ್‌ಗಳು ಲಭ್ಯವಿವೆಯೇ ಎಂಬುದು). ವರದಿ ಮಾಡಲು ಮಾದರಿಗೆ ಸೂಚನೆಗಳು ತಿಳಿಸುತ್ತವೆ
ಉಪಕರಣವು ಹಿಂತಿರುಗಿಸುವುದನ್ನಷ್ಟೇ, ಆದ್ದರಿಂದ ಏಜೆಂಟ್ ಎಂದಿಗೂ *ಎಂದು ಹೇಳಿಕೊಳ್ಳುವುದಿಲ್ಲ* ಸಾಕ್ಷ್ಯವಿಲ್ಲದೆ AKS‌ನಲ್ಲಿ ಚಲಾಯಿಸುವುದಾಗಿ.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** ಚಿತ್ರವನ್ನು ನಿರ್ಮಿಸುತ್ತದೆ. ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ನ ಚಿತ್ರವು ಆಲಿಸಬೇಕು
ಪೋರ್ಟ್‌ನಲ್ಲಿ **8088** ಮತ್ತು ಪ್ರತಿಕ್ರಿಯಿಸಬೇಕು `/readiness`, Lesson 4 ರಂತೆ.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** BYO AKS ಕಾಣಿಸಿಕೊಳ್ಳುವ ಸ್ಥಳ. ಮೂರು ಭಾಗಗಳು ಮುಖ್ಯ:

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

- `agentHosting.clusterResourceId` ತಿಳಿಸುತ್ತದೆ `azd` Foundry ಪ್ರಾಜೆಕ್ಟ್ ಅನ್ನು ಯಾವ ಕ್ಲಸ್ಟರ್‌ಗೆ ಸಂಪರ್ಕಿಸಬೇಕು ಎಂದು.
  ಇಲ್ಲದಿದ್ದರೆ, `azd` ಆ ಸಂಪರ್ಕವನ್ನು ಸೃಷ್ಟಿಸುವುದಿಲ್ಲ. (ನೀವು Foundry ಸಂಪನ್ಮೂಲವನ್ನು
  Azure portal ನಲ್ಲಿ ರಚಿಸಿ, ಆಯ್ಕೆ ಮಾಡಿದರೆ **Connected AKS cluster**, portal ಸಂಪರ್ಕವನ್ನು ಮಾಡುತ್ತದೆ ಮತ್ತು ನೀವು
  ಈ ಬ್ಲಾಕ್ ಅನ್ನು ತೆಗೆದುಹಾಕಬಹುದು.)
- `docker` ಇದರೊಂದಿಗೆ `remoteBuild: true` ಒಂದು **ಕಂಟೇನರ್ ಅನ್ನು ನಿಯೋಜಿಸುತ್ತದೆ**. ಇಲ್ಲ `codeConfiguration`,
  ಏಕೆಂದರೆ AKS‌ನಲ್ಲಿ ಮೂಲ ಕೋಡ್‌ನಿಂದ ನಿಯೋಜನೆಗೆ ಬೆಂಬಲವಿಲ್ಲ.
- ಮಾದರಿ ನಿಯೋಜನೆಯು `gpt-5.1`ಆಗಿದೆ, ಇದು ಕೋರ್ಸ್‌ನ ಮಾನದಂಡ. ಅಧಿಕೃತ Microsoft ಮಾದರಿಯು ಬಳಸುವುದು
  `gpt-oss-120b` ಮತ್ತು ಅದಕ್ಕಾಗಿ ಕ್ಲೈಂಟ್ ಲೈಬ್ರರಿಗಳನ್ನು ಬದಲಿಸುತ್ತದೆ; ಈ ಮಾದರಿಯು ಅದೇ
  `FoundryChatClient` ಕೋರ್ಸ್‌ನ ಉಳಿದ ಭಾಗದಲ್ಲಿರುವುದನ್ನು ಬಳಸುತ್ತದೆ.

> **ಗಮನಿಸಿ.** Foundry ಖಾತೆ ಮತ್ತು AKS ಕ್ಲಸ್ಟರ್ **ಒಂದೇ ಪ್ರದೇಶದಲ್ಲಿರಬೇಕು** ಮತ್ತು ಒಂದೇ
> ಚಂದಾದಾರಿಕೆಯಲ್ಲಿರಬೇಕು. ಹೊಂದಿಸಿ `AZURE_LOCATION` ಕ್ಲಸ್ಟರ್‌ನ ಪ್ರದೇಶಕ್ಕೆ.

---

## 7. ಹಂತ 4: ಒದಗಿಸುವಿಕೆ ಮತ್ತು ನಿಯೋಜನೆ

ಇವುಗಳನ್ನು `lesson-8-hosted-agents-on-aks`ನಿಂದ ಚಲಾಯಿಸಿ. ಇವುಗಳಿಗೆ ಶುಲ್ಕ ವಿಧಿಸಲಾಗುತ್ತದೆ. ಬದಲಾಯಿಸಿ
ಸ್ಥಾನಪಲ್ಲಟಗಳನ್ನು ನಿಮ್ಮ ಸ್ವಂತ ಮೌಲ್ಯಗಳಿಂದ ತುಂಬಿ, ಅವುಗಳನ್ನು **ಎಂದಿಗೂ ಕಮಿಟ್ ಮಾಡಬೇಡಿ**; `azd` ಪರಿಸರದ ಮೌಲ್ಯಗಳನ್ನು ಸಂಗ್ರಹಿಸುತ್ತದೆ
git ನಿರ್ಲಕ್ಷಿಸುವ `.azure/` ಫೋಲ್ಡರ್‌ನಲ್ಲಿ.

**ಚಲಾಯಿಸುವ ಶೆಲ್‌ನಲ್ಲಿ ಪೂರ್ವವೀಕ್ಷಣೆಯನ್ನು ಸಕ್ರಿಯಗೊಳಿಸಿ `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**ಪರಿಸರವನ್ನು ರಚಿಸಿ, ಅದನ್ನು ನಿಮ್ಮ ಕ್ಲಸ್ಟರ್‌ಗೆ ಜೋಡಿಸಿ:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**Foundry ಒದಗಿಸಿ (ಖಾತೆ, ಪ್ರಾಜೆಕ್ಟ್, ಮಾದರಿ ಮತ್ತು AKS ಸಂಪರ್ಕ)ಮಾಡಿ, ನಂತರ ಏಜೆಂಟ್ ಅನ್ನು ನಿಯೋಜಿಸಿ:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSON ನಲ್ಲಿ `instance_identity.principal_id`ಇರುವಾಗ ಮುಂದುವರಿಯಿರಿ. ಅದು **ಏಜೆಂಟ್ ನಿದರ್ಶನದ
ಗುರುತು** ಹಂತ 2 ರದ್ದು.

**ಏಜೆಂಟ್‌ಗೆ ಮಾದರಿಯ ಪ್ರವೇಶ ನೀಡಿ.** ವಿಸ್ತರಣೆಯು ಈ ಪಾತ್ರವನ್ನು ನಿಮಗಾಗಿ ನಿಯೋಜಿಸುವುದಿಲ್ಲ. ಬಳಸಿ
ನ **ಏಜೆಂಟ್ ನಿದರ್ಶನದ** ಪ್ರಿನ್ಸಿಪಾಲ್ ಅನ್ನು; ಹೋಸ್ಟಿಂಗ್ ಅಥವಾ ವರ್ಕ್‌ಲೋಡ್ ಗುರುತನ್ನು ಅಲ್ಲ. ಅದರ ವ್ಯಾಪ್ತಿಯನ್ನು
ಮಾದರಿ ನಿಯೋಜನೆ ಇರುವ Foundry ಖಾತೆಗೆ ಸೀಮಿತಗೊಳಿಸಿ:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. ಸಿದ್ಧತೆಯನ್ನು ಪರಿಶೀಲಿಸಿ, ಏಜೆಂಟ್‌ನೊಂದಿಗೆ ಮಾತನಾಡಿ:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

ಎರಡನೇ ಉತ್ತರದಲ್ಲಿ `ORCHID`ಇರಬೇಕು; ಇದು Foundry ಸೆಷನ್
ಸಂವಾದವನ್ನು ಉಳಿಸಿಕೊಂಡಿದೆ ಎಂಬುದನ್ನು ತೋರಿಸುತ್ತದೆ. `azd ai agent doctor` ಮಾದರಿ ಕರೆಗಳನ್ನು ಪರೀಕ್ಷಿಸುವುದಿಲ್ಲ, ಆದ್ದರಿಂದ invoke ನಿಜವಾದ ಪರೀಕ್ಷೆಯಾಗಿದೆ.
ಪಾತ್ರ ನಿಯೋಜನೆಗಳು ಜಾರಿಗೆ ಬರಲು ಕೆಲವು ನಿಮಿಷಗಳು ಬೇಕಾಗಬಹುದು; ಮೊದಲ ಕರೆಯಲ್ಲಿ
ಅಧಿಕಾರ ದೋಷ ಬಂದರೆ, ಕಾಯಿರಿ ಮತ್ತು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.

---

## 8. ಹಂತ 5: ಪರಿಶೀಲಿಸಿ ಮತ್ತು ನಿರ್ವಹಿಸಿ

ಬಳಸಿ **ಓದಲು ಮಾತ್ರದ** ಆಜ್ಞೆಗಳನ್ನು ಬಳಸಿ Foundry ನಿಮ್ಮ ಏಜೆಂಟ್ ಅನ್ನು ಹೇಗೆ ಇರಿಸಿದೆ ಎಂದು ನೋಡಿ. Foundry ಈ
ಸಂಪನ್ಮೂಲಗಳನ್ನು ನಿರ್ವಹಿಸುತ್ತದೆ, ಆದ್ದರಿಂದ ನೋಡಿ; ಬದಲಾಯಿಸಬೇಡಿ.

ಮೂರು Kubernetes ಉಪಕರಣಗಳು (`az aks get-credentials`, `kubelogin` ಮತ್ತು `kubectl`) ಎಲ್ಲವೂ ಬಳಸಬೇಕು
ಅದೇ **kubeconfig ಫೈಲ್ ಅನ್ನು**. ಈ ಪಾಠವು ಮೀಸಲಾದ ಫೈಲ್ ಬಳಸುವುದರಿಂದ ಆಜ್ಞೆಗಳು ನಿಮ್ಮ
ಇತರ ಕ್ಲಸ್ಟರ್ ಸಂದರ್ಭಗಳನ್ನು ಬದಲಾಯಿಸುವುದಿಲ್ಲ. ಹಾಗೆಯೇ ಹೊಂದಿಸಿ `KUBECONFIG` ಎಲ್ಲ ಉಪಕರಣಗಳಿಗೂ ಅದನ್ನು ಪತ್ತೆಹಚ್ಚಲು. ಪರಿಸರ ಚರ
ಪ್ರಸ್ತುತ ಶೆಲ್‌ಗೆ ಮಾತ್ರ ಅನ್ವಯಿಸುತ್ತದೆ; ಆದ್ದರಿಂದ ಈ ಎಲ್ಲಾ ಆಜ್ಞೆಗಳನ್ನು ಒಂದೇ ಸೆಷನ್‌ನಲ್ಲಿ ಚಲಾಯಿಸಿ.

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

ನೇಮ್‌ಸ್ಪೇಸ್ ಪಟ್ಟಿಯಲ್ಲಿ ಹುಡುಕಿ `foundry-system` ಮತ್ತು ನಿಮ್ಮ ಪ್ರಾಜೆಕ್ಟ್‌ನ ನೇಮ್‌ಸ್ಪೇಸ್. ಅದರ
`foundry-router` ಸೇವೆಯಲ್ಲಿ ಲೋಡ್ ಬ್ಯಾಲೆನ್ಸರ್ IP ಇರಬೇಕು (ಇರಬಾರದು `<pending>`) ಮತ್ತು ಅದರ ಪಾಡ್
ಇರಬೇಕು `Ready`. `.azure/` ಫೋಲ್ಡರ್ git ನಿರ್ಲಕ್ಷಿಸುವುದರಿಂದ kubeconfig ಎಂದಿಗೂ ಕಮಿಟ್‌ನಲ್ಲಿ ಸೇರದು.

ಮುದ್ರಿತ ಸೆಷನ್ ID ಬಳಸಿ Foundry ಮೂಲಕ ಏಜೆಂಟ್‌ನ ಸ್ವಂತ ಲಾಗ್‌ಗಳನ್ನು ಓದಿ `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS‌ನಲ್ಲಿ ವೀಕ್ಷಣೀಯತೆಗೆ ಎರಡು ಪದರಗಳಿವೆ. Foundry ದಾಖಲಿಸುವುದು **ಸೇವೆಯ ಬದಿಯ ಆಹ್ವಾನ ಟ್ರೇಸ್‌ಗಳನ್ನು** ಗೆ
ನಿಮ್ಮ ಪ್ರಾಜೆಕ್ಟ್‌ಗೆ ಸಂಪರ್ಕಿಸಿದ Application Insights ಸಂಪನ್ಮೂಲ. **ನೀವು** ನೋಡ್,
Kubernetes, ನೆಟ್‌ವರ್ಕ್, ರಿಜಿಸ್ಟ್ರಿ ಮತ್ತು ಸಂಗ್ರಹಣೆಯ ಆರೋಗ್ಯ ಹಾಗೂ ನೀವು ಚಲಾಯಿಸುವ ಯಾವುದೇ OpenTelemetry ಸಂಗ್ರಾಹಕದ ಜವಾಬ್ದಾರರಾಗಿರುತ್ತೀರಿ.

**ದೋಷನಿವಾರಣೆ**

| ಲಕ್ಷಣ | ಪರಿಶೀಲಿಸಿ |
|---|---|
| `azd provision` ಅಥವಾ ವಿಸ್ತರಣೆಯ ಸ್ಥಾಪನೆ ಸಮಯ ಮೀರಿದೆ | AKS ವಿಸ್ತರಣೆ ಮತ್ತು Microsoft Container Registry ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳಿಗೆ ಹೊರಹೋಗುವ ನಿಯಮಗಳು |
| `azd provision` ಅನುಮತಿ ದೋಷದೊಂದಿಗೆ ವಿಫಲವಾಗುತ್ತದೆ | ನಿಮಗೆ Owner, ಅಥವಾ Role Based Access Control Administrator ಜೊತೆಯ Contributor ಬೇಕು. ಇಲ್ಲದಿದ್ದರೆ ನಿರ್ವಾಹಕರಿಗೆ [ಸಂಪನ್ಮೂಲಗಳನ್ನು ಕೈಯಾರೆ ಸಿದ್ಧಪಡಿಸಲು ಹೇಳಿ](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| ಮಾದರಿ ಅನುಮತಿ ದೋಷದಿಂದ Invoke ವಿಫಲವಾಗುತ್ತದೆ | ಪಾತ್ರವು **ಏಜೆಂಟ್ ನಿದರ್ಶನದ** ಪ್ರಿನ್ಸಿಪಾಲ್‌ಗೆ ನೀಡಲ್ಪಟ್ಟಿದೆ ಮತ್ತು ವ್ಯಾಪ್ತಿಯನ್ನು **ಮಾದರಿ ಹೋಸ್ಟ್ ಮಾಡುವ ಖಾತೆಗೆ ಸೀಮಿತಗೊಳಿಸಲಾಗಿದೆ**; ಜಾರಿಗೆ ಬರಲು ಕಾಯಿರಿ |
| ಇನ್ನೂ `instance_identity.principal_id` ಇಲ್ಲ | ನಿಯೋಜನೆ ಪೂರ್ಣಗೊಂಡಿಲ್ಲ. ಕಾಯಿರಿ, ನಂತರ ಮತ್ತೆ ಚಲಾಯಿಸಿ `azd ai agent show --output json` ಮತ್ತು `azd ai agent doctor` |
| Foundry ಗೆ ಕ್ಲಸ್ಟರ್ ತಲುಪಲು ಸಾಧ್ಯವಾಗುತ್ತಿಲ್ಲ | `foundry-router` ಲೋಡ್ ಬ್ಯಾಲೆನ್ಸರ್ IP ಹೊಂದಿದೆ, ಒಳಬರುವ ನಿಯಮವು ಅದಕ್ಕೆ ಹೊಂದಿಕೆಯಾಗುತ್ತದೆ ಮತ್ತು ಪ್ರದೇಶವು ತಿಳಿದಿರುವ ಸಮಸ್ಯೆಗಳ ಪಟ್ಟಿಯಲ್ಲಿಲ್ಲವೇ ಎಂದು ಪರಿಶೀಲಿಸಿ |
| AKS ಸೆಟ್ಟಿಂಗ್ ಅನ್ನು ಗುರುತಿಸಿಲ್ಲ `azd` | ನೀವು ಹೊಂದಿಸಿದ್ದೀರಿ `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` ಇನ್ **ಆ** ಶೆಲ್‌ನಲ್ಲಿ; ನಿಮ್ಮ `microsoft.foundry` ವಿಸ್ತರಣೆಯು BYO AKS ಅನ್ನು ಬೆಂಬಲಿಸುತ್ತದೆ (ಅಧಿಕೃತ ಮಾದರಿಯ ಟಿಪ್ಪಣಿಯ ಪ್ರಕಾರ, ಸಾಮಾನ್ಯ ಬಂಡಲ್‌ನಲ್ಲಿ ಪೂರ್ವವೀಕ್ಷಣೆ ಸಾಮರ್ಥ್ಯ ಇನ್ನೂ ಇರದಿರಬಹುದು) |
| `kubectl` ತಪ್ಪಾದ ಕ್ಲಸ್ಟರ್ ತೋರಿಸುತ್ತದೆ ಅಥವಾ ಸೈನ್ ಇನ್ ಮಾಡಲು ಕೇಳುತ್ತದೆ | `KUBECONFIG` ಈ ಶೆಲ್‌ನಲ್ಲಿ ಪಾಠದ ಫೈಲ್‌ಗೆ ಸೂಚಿಸುತ್ತದೆ **ಈ ಶೆಲ್‌ನಲ್ಲಿ**. ಚಲಾಯಿಸಿ `kubectl config current-context`, ನಂತರ ಚಲಾಯಿಸಿ `kubelogin convert-kubeconfig -l azurecli` ಮತ್ತೆ |

ಅಧಿಕೃತ
[ದೋಷನಿವಾರಣೆ ಮಾರ್ಗದರ್ಶಿ](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
ಯಿಂದ ಇನ್ನಷ್ಟು ಆಳವಾದ ರೋಗನಿರ್ಣಯ ನೋಡಿ.

ಪುಲ್ ರಿಕ್ವೆಸ್ಟ್ ಮೌಲ್ಯಮಾಪನ ಗೇಟ್‌ಗಳು, ಸ್ಮೋಕ್ ಪರೀಕ್ಷೆಗಳು ಮತ್ತು ಏಜೆಂಟ್ ಆವೃತ್ತಿಗಳ ಹಂತ ಹಂತದ ಪ್ರಚಾರಕ್ಕಾಗಿ ನೋಡಿ
[ಪಾಠ 13: ಏಜೆಂಟ್‌ಗಳಿಗಾಗಿ CI/CD](../lesson-13-agent-cicd/README.md).

ಪುಲ್ ರಿಕ್ವೆಸ್ಟ್ ಮೌಲ್ಯಮಾಪನ ಗೇಟ್‌ಗಳು, ಸ್ಮೋಕ್ ಪರೀಕ್ಷೆಗಳು ಮತ್ತು ಏಜೆಂಟ್ ಆವೃತ್ತಿಗಳ ಹಂತ ಹಂತದ ಪ್ರಚಾರಕ್ಕಾಗಿ ನೋಡಿ
[ಪಾಠ 13: ಏಜೆಂಟ್‌ಗಳಿಗಾಗಿ CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. ಸ್ವಚ್ಛಗೊಳಿಸಿ

ನೀವು ಅಳಿಸುವವರೆಗೆ AKS ನೋಡ್‌ಗಳು, ರಿಜಿಸ್ಟ್ರಿ, ಸಂಗ್ರಹಣೆ ಮತ್ತು ಮಾದರಿ ನಿಯೋಜನೆಗೆ ವೆಚ್ಚವಾಗುತ್ತಲೇ ಇರುತ್ತದೆ
ಅವುಗಳನ್ನು. ಮುಗಿಸಿದಾಗ, ಉದಾಹರಣೆಗೆ
Foundry ಸಂಪನ್ಮೂಲಗಳನ್ನು ಹೊಂದಿರುವ ಸಂಪನ್ಮೂಲ ಗುಂಪನ್ನು ಅಳಿಸುವ ಮೂಲಕ, ನಿಮ್ಮ ಸಂಸ್ಥೆಯ ಅನುಮೋದಿತ ಪ್ರಕ್ರಿಯೆಯನ್ನು ಅನುಸರಿಸಿ:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

ಈ ಪಾಠಕ್ಕಾಗಿ ನೀವು AKS ಕ್ಲಸ್ಟರ್ ರಚಿಸಿದ್ದರೆ ಅದನ್ನು ಪ್ರತ್ಯೇಕವಾಗಿ ಅಳಿಸಿ, ಸ್ಥಳೀಯ
kubeconfig ಅನ್ನು ತೆಗೆದುಹಾಕಿ; ಹೀಗಾಗಿ ಯಾವುದೇ ಕ್ಲಸ್ಟರ್ ರುಜುವಾತುಗಳು ಉಳಿಯುವುದಿಲ್ಲ. ನಿಮಗೆ ಸೇರದ ಸಂಪನ್ಮೂಲಗಳನ್ನು ಅಳಿಸಬೇಡಿ.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## ಆಫ್‌ಲೈನ್ ಭಾಗಗಳನ್ನು ಪರೀಕ್ಷಿಸಿ

ರಿಪೊಸಿಟರಿಯ ಮೂಲದಿಂದ:

```bash
python -m unittest -v tests.test_aks_hosting
```

ಪರೀಕ್ಷೆಗಳು ಪ್ರತಿಯೊಂದು ಪೂರ್ವಪರಿಶೀಲನಾ ಅಗತ್ಯವನ್ನು ಪರಿಶೀಲಿಸುತ್ತವೆ (ಮತ್ತು ಪ್ರತಿಯೊಂದೂ ವಿಫಲವಾಗಬಹುದೇ ಎಂಬುದನ್ನು), Azure CLI ಮತ್ತು
ARM REST ಗುಣಲಕ್ಷಣಗಳ ಬರವಣಿಗೆ, ವರದಿಯು ಸಂಪನ್ಮೂಲ ID ಗಳನ್ನು ಎಂದಿಗೂ ಮುದ್ರಿಸುವುದಿಲ್ಲ ಎಂಬುದನ್ನು, ಮ್ಯಾನಿಫೆಸ್ಟ್‌ನ ನಿಯಮಗಳನ್ನು
(AKS ಅನ್ನು ಸಂಪರ್ಕಿಸುತ್ತದೆ, ಕಂಟೇನರ್ ನಿಯೋಜಿಸುತ್ತದೆ, ಇಲ್ಲ `codeConfiguration`), ಮತ್ತು ಏಜೆಂಟ್ ಪ್ರಾರಂಭವಾಗಿ ಉತ್ತರಿಸುತ್ತದೆ ಎಂಬುದನ್ನು
`/readiness` ಇನ್-ಪ್ರೊಸೆಸ್‌ನಲ್ಲಿ. CI ಸಹ ಚಲಾಯಿಸುತ್ತದೆ `azd ai agent doctor --local-only` ಮ್ಯಾನಿಫೆಸ್ಟ್‌ನಲ್ಲಿ.

---

## ಪ್ರಾಯೋಗಿಕ ಅಭ್ಯಾಸಗಳು

1. **ತಪ್ಪನ್ನು ಗುರುತಿಸಿ.** ಔಟ್‌ಪುಟ್ ಅನ್ನು ಉಳಿಸಿ `az aks show` ಪರೀಕ್ಷಾ ಕ್ಲಸ್ಟರ್‌ಗಾಗಿ ಮತ್ತು ಪೂರ್ವಪರಿಶೀಲನೆ ಚಲಾಯಿಸಿ.
   ಪ್ರತಿ ವಿಫಲ ಪರಿಶೀಲನೆಯನ್ನು ಸರಿಪಡಿಸಿ, ಅಥವಾ ಈಗಾಗಲೇ ಇರುವ ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಅದನ್ನು ಏಕೆ ಬದಲಾಯಿಸಲಾಗುವುದಿಲ್ಲ ಎಂದು ವಿವರಿಸಿ.
2. **ಹೋಸ್ಟ್ ಆಯ್ಕೆಮಾಡಿ.** ಇವುಗಳಿಗಾಗಿ (a) ಹ್ಯಾಕಥಾನ್ ಡೆಮೊ, (b) ಎಲ್ಲ ಕಂಪ್ಯೂಟ್ ತಮ್ಮದೇ
   ಚಂದಾದಾರಿಕೆಯ Kubernetes ಒಳಗೆ ಇರಬೇಕೆಂದು ನೀತಿ ಅಗತ್ಯವಿರುವ ಬ್ಯಾಂಕ್, ಮತ್ತು (c) Kubernetes ಪರಿಣತಿ ಇಲ್ಲದ ತಂಡ; ಇವುಗಳಿಗೆ
   Foundry ನಿರ್ವಹಿಸುವ ಹೋಸ್ಟಿಂಗ್ ಮತ್ತು ನಿಮ್ಮ ಸ್ವಂತ AKS ಕ್ಲಸ್ಟರ್ ನಡುವೆ ಆಯ್ಕೆಮಾಡಿ, ಕಾರಣವನ್ನು ಸಮರ್ಥಿಸಿ.
3. **ಮ್ಯಾನಿಫೆಸ್ಟ್ ಓದಿ.** ನಲ್ಲಿ `azure.yaml`, ಏಜೆಂಟ್ ಎಲ್ಲಿ ಚಲಿಸುತ್ತದೆ ಎಂದು ನಿರ್ಧರಿಸುವ ಸಾಲನ್ನು ಹುಡುಕಿ. ಅದನ್ನು
   ಅದೇ `azure.yaml` ಅಳಿಸಿದರೆ ಏನಾಗುತ್ತದೆ?
4. **ಗುರುತುಗಳನ್ನು ನಕ್ಷೆಗೊಳಿಸಿ.** ಪ್ರತಿಯೊಂದು ಹಂತಕ್ಕೂ (ಚಿತ್ರವನ್ನು ಎಳೆಯುವುದು, ಸೆಷನ್ ಸ್ನ್ಯಾಪ್‌ಶಾಟ್, ಮಾದರಿ ಕರೆ,
   Foundry ವಿಸ್ತರಣೆಯನ್ನು ಸ್ಥಾಪಿಸುವುದು), ಅದನ್ನು ನಿರ್ವಹಿಸುವ ಗುರುತನ್ನು ಹೆಸರಿಸಿ.
5. **Lesson 4 ಏಜೆಂಟ್ ಅನ್ನು ಪರಿವರ್ತಿಸಿ.** Lesson 4 ರಲ್ಲಿ ನೀವು ಏನನ್ನು ಬದಲಾಯಿಸಬೇಕು `azure.yaml` ನಿಯೋಜಿಸಲು
   ಅದರ ಏಜೆಂಟ್ ಅನ್ನು AKS‌ನಲ್ಲಿ, ಮತ್ತು Lesson 4 ರ ಯಾವ ವೈಶಿಷ್ಟ್ಯಗಳನ್ನು ಕಳೆದುಕೊಳ್ಳುತ್ತೀರಿ?

---

## ಸಂಪನ್ಮೂಲಗಳು

- [ನಿಮ್ಮ ಸ್ವಂತ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್ (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [ತ್ವರಿತ ಪ್ರಾರಂಭ: ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್ ಅನ್ನು AKS‌ಗೆ ನಿಯೋಜಿಸಿ (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [ಪೂರ್ವಾಪೇಕ್ಷಿತಗಳು ಮತ್ತು AKS ಅಗತ್ಯಗಳು (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [ಆರ್ಕಿಟೆಕ್ಚರ್ ಮತ್ತು ಸಂಪನ್ಮೂಲಗಳು (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [ವೈಶಿಷ್ಟ್ಯಗಳ ಲಭ್ಯತೆ ಮತ್ತು ಮಿತಿಗಳು (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS ಗಾಗಿ ನೆಟ್‌ವರ್ಕ್ ಮತ್ತು ಫೈರ್‌ವಾಲ್ ನಿಯಮಗಳನ್ನು ಕಾನ್ಫಿಗರ್ ಮಾಡಿ (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [ನಿಮ್ಮ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳಿಗಾಗಿ ಸಂಪನ್ಮೂಲಗಳನ್ನು ಕೈಯಾರೆ ಸಿದ್ಧಪಡಿಸಿ](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [ನಿಮ್ಮ ಸ್ವಂತ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳ ದೋಷನಿವಾರಣೆ](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [ಅಧಿಕೃತ ಮಾದರಿ: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service ನಲ್ಲಿ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳು](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service ದಸ್ತಾವೇಜು](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ಅಸ್ವೀಕಾರ**:
ಈ ದಸ್ತಾವೇಜು AI ಅನುವಾದ ಸೇವೆ [Co-op Translator](https://github.com/Azure/co-op-translator) ಬಳಸಿ ಅನುವಾದಿಸಲಾಗಿದೆ. ನಾವು ನಿಖರತೆಯನ್ನು ಸಾಧಿಸಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದರೂ, ದಯವಿಟ್ಟು ಗಮನಿಸಿ, ಸ್ವಯಂಚಾಲಿತ ಅನುವಾದಗಳಲ್ಲಿ ದೋಷಗಳು ಅಥವಾ ಅಸಡ್ಡೆಗಳು ಇರಬಹುದು. ಮೂಲ ಭಾಷೆಯಲ್ಲಿರುವ ಮೂಲ ದಸ್ತಾವೇಜು ಪ್ರಾಮಾಣಿಕ ಮೂಲವೆಂದು ಪರಿಗಣಿಸಬೇಕು. ಪ್ರಮುಖ ಮಾಹಿತಿಗಾಗಿ, ವೃತ್ತಿಪರ ಮಾನವ ಅನುವಾದವನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗುತ್ತದೆ. ಈ ಅನುವಾದವನ್ನು ಬಳಸುವ ಮೂಲಕ ಉಂಟಾಗುವ ಯಾವುದೇ ತಪ್ಪು ಅರ್ಥಗಳ ಅಥವಾ ತಪ್ಪು ವ್ಯಾಖ್ಯಾನಗಳ ಬಗ್ಗೆ ನಾವು ಹೊಣೆಗಾರರಲ್ಲ.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->