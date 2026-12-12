# ಪಾಠ 8: ನಿಮ್ಮ ಸ್ವಂತ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳು (ಪೂರ್ವವೀಕ್ಷಣೆ)

ನಲ್ಲಿ [ಪಾಠ 4](../lesson-4-agentdeployment/README.md) ನೀವು ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್ ಅನ್ನು ನಿಯೋಜಿಸಿದ್ದೀರಿ ಮತ್ತು Microsoft
Foundry ಅದನ್ನು ನಿಮಗಾಗಿ ಚಲಾಯಿಸಿತು. [ಪಾಠ 5](../lesson-5-hosted-agents-production/README.md) ರಲ್ಲಿ ನೀವು
ಅದನ್ನು ಹೇಗೆ ನಿರ್ವಹಿಸಬೇಕು ಎಂದು ಕಲಿತಿರಿ. ಅನೇಕ ತಂಡಗಳಿಗೆ ಅಷ್ಟರಲ್ಲೇ ನಿಲ್ಲುವುದು ಸರಿಯಾದ ಆಯ್ಕೆಯಾಗಿದೆ.

ಕೆಲವು ಸಂಸ್ಥೆಗಳಿಗೆ ಇನ್ನೊಂದು ಅವಶ್ಯಕತೆಯಿದೆ: **ಏಜೆಂಟ್ ಕೆಲಸದಭಾರಗಳು ತಾವು ಈಗಾಗಲೇ ನಿರ್ವಹಿಸುತ್ತಿರುವ
Kubernetes ಗಡಿಯೊಳಗೆ**, ತಮ್ಮದೇ ಆದ ನೆಟ್‌ವರ್ಕಿಂಗ್, ನೀತಿಗಳು, ಮೇಲ್ವಿಚಾರಣೆ ಮತ್ತು
ಸಾಮರ್ಥ್ಯ ಯೋಜನೆಯೊಂದಿಗೆ ಚಲಿಸಬೇಕು. Foundryಯ **ನಿಮ್ಮ ಸ್ವಂತ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್** ಎಂದೂ ಕರೆಯಲಾಗುವ ಈ ವೈಶಿಷ್ಟ್ಯ
**ನಿಮ್ಮದೇ AKS ಅನ್ನು ಬಳಸಿ (BYO AKS)**, ಆ ಸಂದರ್ಭಕ್ಕಾಗಿಯೇ ರೂಪಿಸಲಾಗಿದೆ. ನಿಮ್ಮದೇ ಆದ Azure
Kubernetes Service (AKS) ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ನಿಮ್ಮ ಏಜೆಂಟ್ ಚಲಿಸುತ್ತದೆ ಮತ್ತು **Foundry Agent Service ಅದನ್ನು ನಿಯೋಜಿಸುವ, ಆವೃತ್ತಿಗಳನ್ನು ನಿರ್ವಹಿಸುವ ಮತ್ತು ಆಹ್ವಾನಿಸುವ ಸ್ಥಳವಾಗಿಯೇ
ಉಳಿಯುತ್ತದೆ**.

> **ಪೂರ್ವವೀಕ್ಷಣೆ.** ನಿಮ್ಮ ಸ್ವಂತ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್ **ಸಾರ್ವಜನಿಕ ಪೂರ್ವವೀಕ್ಷಣೆಯಲ್ಲಿದೆ**. ಇದಕ್ಕೆ
> [Microsoft Azure ಪೂರ್ವವೀಕ್ಷಣೆಗಳ ಪೂರಕ ಬಳಕೆಯ ನಿಯಮಗಳು](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ಅನ್ವಯಿಸುತ್ತವೆ; ವೈಶಿಷ್ಟ್ಯಗಳ ಸಮೂಹ ಬದಲಾಗಬಹುದು ಮತ್ತು Microsoftನ ಸ್ವಂತ ಮಾದರಿಯನ್ನು *ಅಲ್ಲ* ಒಂದು
> ಉತ್ಪಾದನೆಗೆ ಸಿದ್ಧವಾದ ಟೆಂಪ್ಲೇಟ್ ಎಂದು ವಿವರಿಸಲಾಗಿದೆ. ಇದಕ್ಕೆ ಪೂರ್ವವೀಕ್ಷಣೆಗೆ ಸಕ್ರಿಯಗೊಳಿಸಿದ ಚಂದಾದಾರಿಕೆ ಮತ್ತು ಪ್ರದೇಶವೂ ಅಗತ್ಯ. AKS ನೋಡ್‌ಗಳು, ಮಾದರಿ ನಿಯೋಜನೆ, ಕಂಟೇನರ್ ರಿಜಿಸ್ಟ್ರಿ, ಸಂಗ್ರಹಣೆ ಮತ್ತು ಟೆಲಿಮೆಟ್ರಿ ಎಲ್ಲವೂ
> Azure ಶುಲ್ಕಗಳನ್ನು
> **ವಿಧಿಸುತ್ತವೆ.**.

> **ಈ ರೆಪೊಸಿಟರಿಯಲ್ಲಿ ಪರಿಶೀಲಿಸಲಾದವು.** ಪೂರ್ವಪರಿಶೀಲನಾ ಸಾಧನ, ಮಾದರಿ ಏಜೆಂಟ್,
> ಮ್ಯಾನಿಫೆಸ್ಟ್ ಮತ್ತು ಈ ಪಾಠದ ಪರೀಕ್ಷೆಗಳನ್ನು Azure ಖಾತೆಯಿಲ್ಲದ ಆಫ್‌ಲೈನ್ CI ಪರಿಶೀಲನೆಗಳ ಮೂಲಕ ಒಳಗೊಂಡಿದ್ದೇವೆ.
> ಕಂಟೇನರ್ ಇಮೇಜ್ ಅನ್ನು ಸ್ಥಳೀಯವಾಗಿ ನಿರ್ಮಿಸಲಾಗಿದೆ: `/readiness` HTTP 200 ಅನ್ನು ಹಿಂತಿರುಗಿಸಿತು ಮತ್ತು Docker ಆರೋಗ್ಯ
> ಪರಿಶೀಲನೆ ಯಶಸ್ವಿಯಾಯಿತು. GitHub-ಹೋಸ್ಟ್ ಮಾಡಿದ ವರ್ಕ್‌ಫ್ಲೋ ಇನ್ನೂ ಚಲಿಸಿಲ್ಲ.
> ಒದಗಿಸುವಿಕೆ, ನಿಯೋಜನೆ ಮತ್ತು ಕ್ಲಸ್ಟರ್-ಪರಿಶೀಲನೆಯ ಹಂತಗಳು Microsoft Learn ಮತ್ತು
> ಅಧಿಕೃತ ಮಾದರಿಯನ್ನು ಅನುಸರಿಸುತ್ತವೆ, ಆದರೆ ಈ ಕೋರ್ಸ್ ಅವುಗಳನ್ನು **ಆರಂಭದಿಂದ ಕೊನೆಯವರೆಗೆ ಚಲಾಯಿಸಿಲ್ಲ**: ಅವುಗಳಿಗೆ ಪೂರ್ವವೀಕ್ಷಣೆ-ಸಕ್ರಿಯಗೊಳಿಸಿದ
> ಚಂದಾದಾರಿಕೆ ಮತ್ತು ಶುಲ್ಕ ವಿಧಿಸುವ AKS ನೋಡ್‌ಗಳು ಬೇಕಾಗುತ್ತವೆ. ವಿಶೇಷವಾಗಿ, `gpt-5.1` ಇದರೊಂದಿಗೆ ನಿಯೋಜನೆ
> `FoundryChatClient` ಈ ಕೋರ್ಸ್‌ನ ಆಯ್ಕೆ; ಅಧಿಕೃತ ಮಾದರಿ ಬಳಸುವುದು `gpt-oss-120b`. ವೈಶಿಷ್ಟ್ಯದ ಪ್ರಸ್ತುತ ಸ್ಥಿತಿಯನ್ನು ತಿಳಿದುಕೊಳ್ಳಲು
> [ವೈಶಿಷ್ಟ್ಯ ಲಭ್ಯತೆ ಲೇಖನವನ್ನು](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> ಆಧರಿಸಿ ಯೋಜನೆ ಮಾಡುವ ಮೊದಲು ಪರಿಶೀಲಿಸಿ.

## ಕಲಿಕೆಯ ಉದ್ದೇಶಗಳು

ಈ ಪಾಠದ ಅಂತ್ಯದ ವೇಳೆಗೆ ನೀವು ಇವುಗಳನ್ನು ಮಾಡಲು ಸಾಧ್ಯವಾಗುತ್ತದೆ:

- ಏಜೆಂಟ್ ಅನ್ನು ಹೋಸ್ಟ್ ಮಾಡಬೇಕಾದ ಸಂದರ್ಭವನ್ನು ನಿರ್ಧರಿಸಿ **ನಿಮ್ಮ ಸ್ವಂತ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ** Foundry ನಿರ್ವಹಿಸುವ ಹೋಸ್ಟಿಂಗ್ ಬದಲಿಗೆ.
- ವಿವರಿಸಿ, **ಯಾರು ಯಾವುದನ್ನು ನಿರ್ವಹಿಸುತ್ತಾರೆ** (Foundry, ನೀವು ಮತ್ತು Azure) ಮತ್ತು ಯಾವ **ಗುರುತುಗಳು** ಒಳಗೊಂಡಿವೆ.
- ನಿಮ್ಮ ವಿನ್ಯಾಸವನ್ನು ನಿರ್ಮಿಸುವ ಮೊದಲು ಅದರ ಮೇಲೆ ಪರಿಣಾಮ ಬೀರುವ ಪೂರ್ವವೀಕ್ಷಣೆಯ **ಮಿತಿಗಳನ್ನು** ಪಟ್ಟಿಮಾಡಿ.
- **AKS ಕ್ಲಸ್ಟರ್ ಅನ್ನು** ಚಲಾಯಿಸಬಹುದಾದ ಪೂರ್ವಪರಿಶೀಲನಾ ಸಾಧನದ ಮೂಲಕ ದಾಖಲಿತ ಅವಶ್ಯಕತೆಗಳಿಗೆ ಹೋಲಿಸಿ ಪರಿಶೀಲಿಸಿ.
- Foundry ಪ್ರಾಜೆಕ್ಟ್ ಅನ್ನು ಕ್ಲಸ್ಟರ್‌ಗೆ ಸಂಪರ್ಕಿಸಿ ಮತ್ತು `azure.yaml` ಒಂದು **ಕಂಟೇನರ್**
  ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್ ಅನ್ನು ನಿಯೋಜಿಸುವುದನ್ನು ಸಂಪರ್ಕಿಸುವುದನ್ನು ಓದಿ.
- ಏಜೆಂಟ್ ಅನ್ನು ನಿಯೋಜಿಸಿ, ಆಹ್ವಾನಿಸಿ ಮತ್ತು ಮೇಲ್ವಿಚಾರಣೆ ಮಾಡಿ; ಯಾವ ಭಾಗಗಳನ್ನು ನೀವೇ ಮೇಲ್ವಿಚಾರಣೆ ಮಾಡಬೇಕು ಎಂದು ತಿಳಿದುಕೊಳ್ಳಿ.

---

## ಪೂರ್ವಾಪೇಕ್ಷಿತಗಳು

1. ಪೂರ್ಣಗೊಳಿಸಿದ [ಪಾಠ 4](../lesson-4-agentdeployment/README.md) (ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್ ಎಂದರೇನು ಎಂದು ನಿಮಗೆ ತಿಳಿದಿದೆ)
   ಮತ್ತು ಓದಿದ್ದೀರಿ [ಪಾಠ 5](../lesson-5-hosted-agents-production/README.md).
2. BYO AKS ಪೂರ್ವವೀಕ್ಷಣೆಗೆ **ಸಕ್ರಿಯಗೊಳಿಸಿದ Azure ಚಂದಾದಾರಿಕೆ ಮತ್ತು ಪ್ರದೇಶ**. Foundry ತನ್ನ ಸಹಾಯಕ
   ಗುರುತುಗಳು ಮತ್ತು ಪಾತ್ರ ನಿಯೋಜನೆಗಳನ್ನು ರಚಿಸಲು, ನಿಮ್ಮ ಖಾತೆಗೆ **ಮಾಲೀಕ**, ಅಥವಾ
   **ಕೊಡುಗೆದಾರ** ಜೊತೆಗೆ **ಪಾತ್ರ-ಆಧಾರಿತ ಪ್ರವೇಶ ನಿಯಂತ್ರಣ ನಿರ್ವಾಹಕ**, ಚಂದಾದಾರಿಕೆಯಲ್ಲಿ ಅನುಮತಿ ಬೇಕಾಗುತ್ತದೆ.
   ನಿರ್ವಾಹಕರು ಇವುಗಳನ್ನು ಮುಂಚಿತವಾಗಿ ಒದಗಿಸಬಹುದು; ನೋಡಿ
   [ಸಂಪನ್ಮೂಲಗಳನ್ನು ಕೈಯಾರೆ ಸಿದ್ಧಪಡಿಸುವುದು](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. ಒಂದು `gpt-5.1` Global Standard ನಿಯೋಜನೆ ಮತ್ತು AKS ಏಜೆಂಟ್ ನೋಡ್ ಪೂಲ್‌ಗಾಗಿ ಕೋಟಾ.
4. ಸ್ಥಳೀಯ ಪರಿಕರಗಳು: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 ಅಥವಾ ನಂತರದ ಆವೃತ್ತಿ**, Python 3.13,
   `kubectl` ಮತ್ತು Azure `kubelogin`.
5. ಪೂರ್ವವೀಕ್ಷಣೆ ಬಳಸುವ ವಿಸ್ತರಣೆಗಳು:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

ಈ ಪಾಠದ ಆಫ್‌ಲೈನ್ ಭಾಗಗಳಿಗಾಗಿ (ಪೂರ್ವಪರಿಶೀಲನಾ ಸಾಧನ ಮತ್ತು ಪರೀಕ್ಷೆಗಳು) ನಿಮಗೆ ಕೋರ್ಸ್‌ನ
ರೆಪೊಸಿಟರಿ ಮೂಲದಲ್ಲಿರುವ ಅವಲಂಬನೆಗಳು ಮಾತ್ರ ಬೇಕು (`python -m pip install -r requirements.txt`).

---

## 1. ನಿಮ್ಮ ಸ್ವಂತ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಏಜೆಂಟ್‌ಗಳನ್ನು ಏಕೆ ಹೋಸ್ಟ್ ಮಾಡಬೇಕು?

ಇದನ್ನು ಆಯ್ಕೆಮಾಡುವಂತೆ ಪರಿಗಣಿಸಿ: **ಕಂಪ್ಯೂಟ್ ಎಲ್ಲಿ ಚಲಿಸುತ್ತದೆ**. ಏಜೆಂಟ್ ಕೋಡ್, Responses ಪ್ರೋಟೋಕಾಲ್ ಮತ್ತು
ಏಜೆಂಟ್ ಅನ್ನು ನೀವು ಕರೆಯುವ ವಿಧಾನ ಒಂದೇ ಆಗಿರುತ್ತದೆ. ಕೆಳಗಿರುವ ಯಂತ್ರಗಳ ಮಾಲೀಕತ್ವ ಮಾತ್ರ ಬದಲಾಗುತ್ತದೆ.

| ಆಯ್ಕೆಮಾಡಿ... | ಯಾವಾಗ |
|---|---|
| **Foundry ನಿರ್ವಹಿಸುವ ಹೋಸ್ಟಿಂಗ್** (ಪಾಠಗಳು 4 ಮತ್ತು 5) | ನೀங்கள் ಕಾರ್ಯಾಚರಣೆಯ ಕೆಲಸವನ್ನು ಸಾಧ್ಯವಾದಷ್ಟು ಕಡಿಮೆ ಬಯಸುತ್ತೀರಿ. Microsoft ಹೋಸ್ಟಿಂಗ್ ಮೂಲಸೌಕರ್ಯವನ್ನು ನಿರ್ವಹಿಸುತ್ತದೆ. ಇದು ಡೀಫಾಲ್ಟ್ ಆಯ್ಕೆಯಾಗಿದ್ದು, ಅತ್ಯಧಿಕ ವೈಶಿಷ್ಟ್ಯಗಳನ್ನು ಹೊಂದಿದೆ. |
| **ನಿಮ್ಮದೇ AKS ಕ್ಲಸ್ಟರ್** (ಈ ಪಾಠ) | ನೀತಿಯ ಪ್ರಕಾರ ಕೆಲಸದಭಾರಗಳು ನಿಮ್ಮ Kubernetes ಗಡಿಯೊಳಗೆ ಚಲಿಸಬೇಕು; ನೀವು ಈಗಾಗಲೇ AKS ಆಡಳಿತ, ನೆಟ್‌ವರ್ಕಿಂಗ್, ಮೇಲ್ವಿಚಾರಣೆ ಮತ್ತು ಸಾಮರ್ಥ್ಯ ನಿರ್ವಹಣಾ ಕ್ರಮಗಳನ್ನು ಹೊಂದಿದ್ದೀರಿ; ಅಥವಾ ಏಜೆಂಟ್ ಕಂಪ್ಯೂಟ್‌ಗಾಗಿ ಗ್ರಾಹಕ-ನಿರ್ವಹಿತ ನೆಟ್‌ವರ್ಕಿಂಗ್, ಗುರುತುಗಳು, ಸಂಗ್ರಹಣೆ ಮತ್ತು ರಿಜಿಸ್ಟ್ರಿ ಅಗತ್ಯವಿದೆ. |

ಜವಾಬ್ದಾರಿಯನ್ನು **ಹಂಚಿಕೊಳ್ಳಲಾಗುತ್ತದೆ**:

| Microsoft ನಿರ್ವಹಿಸುವುದು | ನೀವು ನಿರ್ವಹಿಸುವುದು |
|---|---|
| Foundry Agent Service ಮತ್ತು ಅದರ APIಗಳು | AKS ಕ್ಲಸ್ಟರ್, ನೋಡ್ ಪೂಲ್‌ಗಳು, Kubernetes ಆವೃತ್ತಿಗಳು ಮತ್ತು ನೋಡ್ ಇಮೇಜ್‌ಗಳು |
| ನಿಮ್ಮ ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಸ್ಥಾಪಿಸಲಾದ Foundry ಘಟಕಗಳನ್ನು ನಿಯೋಜಿಸುವುದು ಮತ್ತು ನವೀಕರಿಸುವುದು | ವರ್ಚುವಲ್ ನೆಟ್‌ವರ್ಕ್‌ಗಳು, DNS, ಮಾರ್ಗಗಳು, ಫೈರ್‌ವಾಲ್‌ಗಳು ಮತ್ತು ಖಾಸಗಿ ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳು |
| ಏಜೆಂಟ್ ಸಂಯೋಜನೆ ಮತ್ತು ದೃಢೀಕೃತ ಆಹ್ವಾನ ಮಾರ್ಗೀಕರಣ | ನಿರ್ವಹಿತ ಗುರುತುಗಳು, ಪಾತ್ರ ನಿಯೋಜನೆಗಳು, ಸಂಗ್ರಹಣೆ ಮತ್ತು Azure Container Registry |
| Foundry ಸೇವೆಯ ಆರೋಗ್ಯ | ಏಜೆಂಟ್ ಕೋಡ್, ಕಂಟೇನರ್ ಇಮೇಜ್‌ಗಳು, ಕ್ಲಸ್ಟರ್ ಸಾಮರ್ಥ್ಯ ಮತ್ತು ನಿಮ್ಮದೇ ಮೇಲ್ವಿಚಾರಣೆ |

> **ಮುಖ್ಯ ಅಂಶ:** BYO AKS **ಕಾರ್ಯಾಚರಣೆಯ ಜವಾಬ್ದಾರಿಯನ್ನು** ನಿಮ್ಮ ಕಡೆಗೆ ವರ್ಗಾಯಿಸುತ್ತದೆ. ನಿಮ್ಮ ತಂಡದಲ್ಲಿ ಯಾರೂ ನೋಡ್
> ಇಮೇಜ್‌ಗಳನ್ನು ಪ್ಯಾಚ್ ಮಾಡಲು ಮತ್ತು ನೋಡ್ ಪೂಲ್‌ಗಳ ಗಾತ್ರ ಹೊಂದಿಸಲು ಬಯಸದಿದ್ದರೆ, Foundry ನಿರ್ವಹಿಸುವ ಹೋಸ್ಟಿಂಗ್‌ನಲ್ಲೇ ಇರಿ.

---

## 2. ಇದು ಹೇಗೆ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತದೆ

Foundry **ಸೇವೆಯ ಪ್ರವೇಶ ಬಿಂದುವಾಗಿಯೇ**. ಉಳಿಯುತ್ತದೆ. ಏಜೆಂಟ್ ನಿಮ್ಮ ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿರುವ
ಪ್ರತ್ಯೇಕ, ಸ್ಯಾಂಡ್‌ಬಾಕ್ಸ್ ಮಾಡಲಾದ ನೋಡ್ ಪೂಲ್‌ನಲ್ಲಿ Kubernetes ಕೆಲಸದಭಾರವಾಗಿ ಚಲಿಸುತ್ತದೆ. Foundry ಸ್ಥಾಪಿಸಿದ ಘಟಕಗಳು (AKS ವಿಸ್ತರಣೆ)
ಏಜೆಂಟ್ ನಿಯೋಜನೆಗಳನ್ನು Kubernetes ಸಂಪನ್ಮೂಲಗಳಾಗಿ ಪರಿವರ್ತಿಸಿ, ಅವುಗಳಿಗೆ ವಿನಂತಿಗಳನ್ನು ಮಾರ್ಗೀಕರಿಸುತ್ತವೆ.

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

ಜವಾಬ್ದಾರಿಗಳನ್ನು ಪ್ರತ್ಯೇಕವಾಗಿಡಲು ಐದು ಗುರುತುಗಳನ್ನು ಬಳಸಲಾಗುತ್ತದೆ. ಯಾವುದು ಯಾವುದು ಎಂದು ತಿಳಿದಿದ್ದರೆ, ಡೀಬಗ್ ಮಾಡಲು
ತಗಲುವ ಗಂಟೆಗಳು ಉಳಿಯುತ್ತವೆ:

| ಗುರುತು | ಉದ್ದೇಶ |
|---|---|
| **ನೀವು (ನಿರ್ವಾಹಕರು)** | ಹೋಸ್ಟಿಂಗ್ ಸಂರಚನೆಯನ್ನು ರಚಿಸಿ ಏಜೆಂಟ್‌ಗಳನ್ನು ನಿಯೋಜಿಸುತ್ತೀರಿ. ಚಲಿಸುತ್ತಿರುವ ಏಜೆಂಟ್ ಇದನ್ನು ಬಳಸುವುದಿಲ್ಲ. |
| **ಹೋಸ್ಟಿಂಗ್ ನಿರ್ವಹಿತ ಗುರುತು** | ನಿಮ್ಮ ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ Foundry ಘಟಕಗಳನ್ನು ಸ್ಥಾಪಿಸಲು ಮತ್ತು ನಿರ್ವಹಿಸಲು Foundry ಇದನ್ನು ಬಳಸುತ್ತದೆ. |
| **ವರ್ಕ್‌ಲೋಡ್ ನಿರ್ವಹಿತ ಗುರುತು** | ಸೆಷನ್ ಸ್ನ್ಯಾಪ್‌ಶಾಟ್ ಸಂಗ್ರಹಣೆಯನ್ನು ಪ್ರವೇಶಿಸಲು ಏಜೆಂಟ್ ಕೆಲಸದಭಾರಗಳು ಇದನ್ನು ಬಳಸುತ್ತವೆ. |
| **AKS kubelet ಗುರುತು** | Azure Container Registryಯಿಂದ ನಿಮ್ಮ ಏಜೆಂಟ್ ಇಮೇಜ್ ಅನ್ನು ಪಡೆಯುವಾಗ ನೋಡ್ ದೃಢೀಕರಣಕ್ಕಾಗಿ ಬಳಸಲಾಗುತ್ತದೆ. ಏಜೆಂಟ್ ಕಂಟೇನರ್ ತನ್ನದೇ ಇಮೇಜ್ ಅನ್ನು ಪಡೆಯುವುದಿಲ್ಲ. |
| **ಏಜೆಂಟ್ ಇನ್‌ಸ್ಟನ್ಸ್ ಗುರುತು** | ನಿಯೋಜಿತ ಏಜೆಂಟ್‌ನ ಗುರುತು. ಇದಕ್ಕೆ ನಿಮ್ಮ **ಮಾದರಿಯ**. |

ಸೆಷನ್‌ನ ಹೋಮ್ ಡೈರೆಕ್ಟರಿಯನ್ನು ಆರ್ಕೈವ್ ಮಾಡುವ ಮೂಲಕ ಏಜೆಂಟ್ ಸೆಷನ್‌ಗಳನ್ನು ಸ್ಥಗಿತಗೊಳಿಸಿ ಪುನರಾರಂಭಿಸಲಾಗುತ್ತದೆ; ಇದಕ್ಕಾಗಿ
ಸಂಗ್ರಹ ಖಾತೆಯನ್ನು **ನೀವು ಹೊಂದಿರುತ್ತೀರಿ**. Microsoft ಅದರ ವಿಷಯಗಳನ್ನು ನಿರ್ವಹಿಸುತ್ತದೆ; ಅವುಗಳನ್ನು ಬದಲಾಯಿಸಬಹುದು ಅಥವಾ ಅಳಿಸಬಹುದು
ಯಾವುದೇ ಸೂಚನೆಯಿಲ್ಲದೆ. ಅದನ್ನು ನಿಮ್ಮದೇ ಡೇಟಾ ಇಡುವ ಸ್ಥಳವಾಗಿ ಅಲ್ಲ, ವೇದಿಕೆಯ ಸ್ಥಿತಿಯಾಗಿ ಪರಿಗಣಿಸಿ.

ಸಂಪೂರ್ಣ [ಆರ್ಕಿಟೆಕ್ಚರ್ ಲೇಖನವನ್ನು](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
ಓದಿ. ಅದರಲ್ಲಿ ನೆಟ್‌ವರ್ಕ್ ಹರಿವುಗಳು, ಆಂತರಿಕ TLS ಮತ್ತು ಪ್ರಮಾಣಪತ್ರ ನಿರ್ವಹಣೆಯಿವೆ.

---

## 3. ನಿರ್ಮಿಸುವ ಮೊದಲು ಮಿತಿಗಳನ್ನು ಪರಿಶೀಲಿಸಿ

ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ನ ಹಲವು ವೈಶಿಷ್ಟ್ಯಗಳು ಎರಡೂ ಹೋಸ್ಟಿಂಗ್ ಆಯ್ಕೆಗಳಲ್ಲಿ ಒಂದೇ ರೀತಿ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತವೆ, ಆದರೆ ಎಲ್ಲವೂ ಅಲ್ಲ. ಈ ವ್ಯತ್ಯಾಸಗಳನ್ನು ಗಮನದಲ್ಲಿಟ್ಟುಕೊಂಡು
ಯೋಜಿಸಿ (ಇವು ಡಿಸೆಂಬರ್ 2026ರ ಪೂರ್ವವೀಕ್ಷಣೆಯ ಸ್ಥಿತಿಯಂತೆ; ಯಾವಾಗಲೂ ಮತ್ತೆ ಪರಿಶೀಲಿಸಿ
[ವೈಶಿಷ್ಟ್ಯ ಲಭ್ಯತೆ ಲೇಖನವನ್ನು](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**ಪೂರ್ವವೀಕ್ಷಣೆಯಲ್ಲಿ ಬೆಂಬಲಿತವಲ್ಲ:**

- **ಮೂಲ ಕೋಡ್‌ನಿಂದ ನಿಯೋಜನೆ.** ಪಾಠ 4ರ `azure.yaml` ಇದನ್ನು `codeConfiguration`ಬಳಸುತ್ತದೆ. AKSನಲ್ಲಿ ನೀವು
  ಒದಗಿಸಬೇಕಾಗಿರುವುದು **ಕಂಟೇನರ್ ಇಮೇಜ್** ಬದಲಾಗಿ; ಅದಕ್ಕಾಗಿಯೇ ಈ ಪಾಠದಲ್ಲಿ ಪ್ರತ್ಯೇಕ
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot ಮತ್ತು Teamsಗೆ ನೇರವಾಗಿ ಪ್ರಕಟಿಸುವುದು.
- ಸೆಷನ್ ಕಂಪ್ಯೂಟ್ ಕಮಾಂಡ್‌ಗಳು ಮತ್ತು ಬಹಿರಂಗಪಡಿಸಿದ ಸೆಷನ್ ಪೋರ್ಟ್‌ಗಳು.
- ಎಗ್ರೆಸ್‌ಗಾಗಿ Azure Policy ಆಡಳಿತ, ಆರಂಭಿಕ ಮೆಮೊರಿ ಸ್ನ್ಯಾಪ್‌ಶಾಟ್‌ಗಳು ಮತ್ತು ಖಾಸಗಿ ಸ್ಕಿಲ್ ಕ್ಯಾಟಲಾಗ್.
- ಇದನ್ನು **Microsoft Copilot ಹಾರ್ನೆಸ್**. ಪ್ರಾಂಪ್ಟ್ ಏಜೆಂಟ್‌ಗಳಿಗಾಗಿ ರನ್‌ಟೈಮ್ ಆಗಿದೆ (ನೋಡಿ
  [ಪಾಠ 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ಆದ್ದರಿಂದ ಇಲ್ಲಿ ಇದು ಅನ್ವಯಿಸುವುದಿಲ್ಲ.

**ವ್ಯತ್ಯಾಸಗಳೊಂದಿಗೆ ಲಭ್ಯವಿದೆ:**

- ಏಕಕಾಲಿಕ ಸೆಷನ್‌ಗಳ ಸಂಖ್ಯೆ ಅವಲಂಬಿಸಿರುವುದು **ನಿಮ್ಮ ನೋಡ್-ಪೂಲ್ ಸಾಮರ್ಥ್ಯದ ಮೇಲೆ**, ನಿಗದಿತ ವೇದಿಕೆ ಮಿತಿಯ ಮೇಲೆ ಅಲ್ಲ.
- ರಹಸ್ಯ-ಆಧಾರಿತ ಹೆಡರ್‌ಗಳನ್ನು ಹೊರತುಪಡಿಸಿ, ನೆಟ್‌ವರ್ಕ್ ಎಗ್ರೆಸ್ ನೀತಿ ಲಭ್ಯವಿದೆ.
- Terraform ಈ ರೂಪದಲ್ಲಿ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತದೆ: **ಸ್ವತಂತ್ರ** Terraform; ಆದರೆ ಇದರ ಮೂಲಕ ಅಲ್ಲ `azd`.
- ಮೂರನೇ-ಪಕ್ಷದ ರಿಜಿಸ್ಟ್ರಿಗಳು (JFrog, Harbor) ನೀವು ನೋಡ್‌ಗಳಲ್ಲಿ
  ಸ್ಥಾಪಿಸುವ Kubernetes ರುಜುವಾತು ಪೂರೈಕೆದಾರರ ಮೂಲಕ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತವೆ.

**ತಿಳಿದಿರುವ ಸಮಸ್ಯೆ:** Japan West, Poland Central, Switzerland West, UK West ಮತ್ತು West Central USನಲ್ಲಿ,
Foundryಯಿಂದ ನಿಮ್ಮ ಕ್ಲಸ್ಟರ್‌ಗೆ ಹೋಗುವ ಟ್ರಾಫಿಕ್ **ಸಾರ್ವಜನಿಕ** ನೆಟ್‌ವರ್ಕ್ ಮೂಲಕ ಸಾಗುತ್ತದೆ; ಕಸ್ಟಮ್ ವರ್ಚುವಲ್
ನೆಟ್‌ವರ್ಕ್ ಬಳಸಿದರೂ ಸಹ.

---

## 4. ಹಂತ 1: ನಿಮ್ಮ ಕ್ಲಸ್ಟರ್ ಪರಿಶೀಲಿಸಿ

ಬಹುತೇಕ ಸರಿಯಾಗಿರುವ ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿಯೂ ವೈಫಲ್ಯ ತಡವಾಗಿ ಮತ್ತು ನಿಧಾನವಾಗಿ ಕಾಣಿಸಿಕೊಳ್ಳುತ್ತದೆ. ಪೂರ್ವವೀಕ್ಷಣೆಗೆ ನಿರ್ದಿಷ್ಟ ಸೆಟ್ಟಿಂಗ್‌ಗಳು ಬೇಕಾಗುತ್ತವೆ, ಆದ್ದರಿಂದ
ಮೊದಲು ಅವುಗಳನ್ನು ಪರಿಶೀಲಿಸಿ. ಈ ಪಾಠದಲ್ಲಿ [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)ಎಂಬ ಸಣ್ಣ ಸಾಧನವಿದೆ; ಅದು
ಇದರ ಔಟ್‌ಪುಟ್ ಓದಿ `az aks show` ದಾಖಲಿತ ಪ್ರತಿಯೊಂದು ಅವಶ್ಯಕತೆಯನ್ನು ಹೀಗೆ ವರದಿ ಮಾಡುತ್ತದೆ: **PASS**, **FAIL**
ಅಥವಾ **WARN**.

| ವಿಭಾಗ | ಅವಶ್ಯಕತೆ |
|---|---|
| ಕ್ಲಸ್ಟರ್ | AKS **Standard** (Automatic ಅಲ್ಲ), Kubernetes **1.31 ಅಥವಾ ನಂತರದ ಆವೃತ್ತಿ**, ನಿರ್ವಹಿತ ಗುರುತು (ಸೇವಾ ಪ್ರಿನ್ಸಿಪಲ್ ಅಲ್ಲ) |
| ನೆಟ್‌ವರ್ಕಿಂಗ್ | **Azure CNI Overlay** ಅಥವಾ **Azure CNI Pod Subnet**, ಜೊತೆಗೆ **ನೆಟ್‌ವರ್ಕ್ ನೀತಿ** ಸಕ್ರಿಯಗೊಳಿಸಿರಬೇಕು (kubenet ಮತ್ತು Azure CNI Node Subnet ವಿಫಲವಾಗುತ್ತವೆ) |
| ಗುರುತು | **OIDC issuer** ಮತ್ತು **Workload Identity** ಸಕ್ರಿಯಗೊಳಿಸಿರಬೇಕು |
| ಏಜೆಂಟ್ ಪೂಲ್ | ಪ್ರತ್ಯೇಕ **User** ಪೂಲ್, **Azure Linux** ನಲ್ಲಿ, **`KataVmIsolation`**, ಕನಿಷ್ಠ ಒಂದು ನೋಡ್, ನೋಡ್ ಇಮೇಜ್ `AKSAzureLinux-V3katagen2-202608.14.0` ಅಥವಾ ನಂತರದ ಆವೃತ್ತಿಯದು ಮತ್ತು ಈ ಲೇಬಲ್‌ನೊಂದಿಗೆ `agents.ai.azure.com/sandbox-node=true` |
| ಸ್ಥಿತಿ | ಕ್ಲಸ್ಟರ್ **ಮತ್ತು** ಏಜೆಂಟ್ ಪೂಲ್ ಎರಡೂ ವರದಿ ಮಾಡುತ್ತವೆ `Succeeded` |
| ಪ್ರದೇಶ | ಕ್ಲಸ್ಟರ್ ಇರುವ **ಅದೇ ಪ್ರದೇಶದಲ್ಲಿ** ಮತ್ತು Foundry ಖಾತೆಯ ಅದೇ ಚಂದಾದಾರಿಕೆಯಲ್ಲಿ ಇರಬೇಕು |

ನಿಮ್ಮ ಕ್ಲಸ್ಟರ್ ವಿರುದ್ಧ ಇದನ್ನು ಚಲಾಯಿಸಿ (ಇದು ಓದಲು ಮಾತ್ರ; ಇದು ಕೇವಲ ಕರೆ ಮಾಡುತ್ತದೆ `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

ಅಥವಾ ಉಳಿಸಿದ ಔಟ್‌ಪುಟ್‌ನಲ್ಲಿ ಚಲಾಯಿಸಿ; Azure ಪ್ರವೇಶದ ಅಗತ್ಯವಿಲ್ಲ:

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

ಯಾವುದೂ ವಿಫಲವಾಗದಿದ್ದಾಗ ನಿರ್ಗಮನ ಕೋಡ್ `0` ಆಗಿರುತ್ತದೆ, `1` ಅವಶ್ಯಕತೆ ವಿಫಲವಾದಾಗ `2` ಮತ್ತು ಕ್ಲಸ್ಟರ್ ಅನ್ನು ಓದಲು ಸಾಧ್ಯವಾಗದಾಗ; ಆದ್ದರಿಂದ ಇದನ್ನು ಪೈಪ್‌ಲೈನ್‌ನಲ್ಲಿ ಬಳಸಬಹುದು. ಇದು ಚಂದಾದಾರಿಕೆ ಅಥವಾ ಸಂಪನ್ಮೂಲ IDಗಳನ್ನು ಎಂದಿಗೂ ಮುದ್ರಿಸುವುದಿಲ್ಲ.
ಯಶಸ್ವಿ ಫಲಿತಾಂಶ ಅಗತ್ಯ, ಆದರೆ ಸಾಕಾಗುವುದಿಲ್ಲ

> **ಈ ಸಾಧನವು ನೆಟ್‌ವರ್ಕಿಂಗ್ ಮತ್ತು.** ಫೈರ್‌ವಾಲ್ ನಿಯಮಗಳು, ಅನುಮತಿಗಳು, ಕೋಟಾ ಅಥವಾ ಪೂರ್ವವೀಕ್ಷಣೆ ಸಕ್ರಿಯಗೊಳಿಸುವಿಕೆಯನ್ನು ಪರಿಶೀಲಿಸುವುದಿಲ್ಲ.
> ಹೊಂದಾಣಿಕೆಯ ಕ್ಲಸ್ಟರ್ ಇಲ್ಲವೇ? ಅಧಿಕೃತ ಮಾದರಿ ರೆಪೊಸಿಟರಿ,

ಇದರಲ್ಲಿ
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
ಒಂದು `provision_aks` ಕ್ಲಸ್ಟರ್ ರಚಿಸುವ ಸ್ಕ್ರಿಪ್ಟ್ ಇದೆ (Azure CNI Overlay, OIDC, Workload Identity
ಮತ್ತು Kata ಸ್ಯಾಂಡ್‌ಬಾಕ್ಸ್ ಪೂಲ್)ಯೋಜನೆಯನ್ನು ಮೊದಲು ಪರಿಶೀಲಿಸಲು ಇದನ್ನು `-Apply` ಬಳಸದೆಯೇ ಒಮ್ಮೆ ಚಲಾಯಿಸಿ; ನಂತರ ಚಲಾಯಿಸಿ
ಫಲಿತಾಂಶದ ಮೇಲೆ ಪೂರ್ವಪರಿಶೀಲನೆ.

---

## 5. ಹಂತ 2: ನೆಟ್‌ವರ್ಕಿಂಗ್ ಮತ್ತು ಅನುಮತಿಗಳನ್ನು ಯೋಜಿಸಿ

Foundry ನಿಮ್ಮ ಕ್ಲಸ್ಟರ್ ಅನ್ನು ತಲುಪಬೇಕು ಮತ್ತು ನಿಮ್ಮ ಏಜೆಂಟ್‌ಗಳು ಅವುಗಳ ಅವಲಂಬನೆಗಳನ್ನು ತಲುಪಬೇಕು. ಇವುಗಳ ಮೂಲಕ
[ನೆಟ್‌ವರ್ಕ್ ಮತ್ತು ಫೈರ್‌ವಾಲ್ ನಿಯಮಗಳನ್ನು](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**ಒದಗಿಸುವ** ಮೊದಲು ಪರಿಶೀಲಿಸಿ. ಸಾಮಾನ್ಯವಾಗಿ ಮುಖ್ಯವಾಗುವ ಅಂಶಗಳು:

- **ಒಳಬರುವ.** ಟ್ರಾಫಿಕ್‌ನಲ್ಲಿ Foundry ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿರುವ `foundry-router` ಸೇವೆಯನ್ನು ತಲುಪುತ್ತದೆ. ಖಾಸಗಿ
  ನೆಟ್‌ವರ್ಕಿಂಗ್‌ನಲ್ಲಿ, Foundry ನಿಯೋಜಿತ ಸಬ್‌ನೆಟ್‌ನಿಂದ TCP 443 ಅನ್ನು ಅನುಮತಿಸಿ (— `/27` ಅಥವಾ ಅದಕ್ಕಿಂತ ದೊಡ್ಡದಾದ ಸಬ್‌ನೆಟ್
  ಇದಕ್ಕೆ `Microsoft.App/environments`) ನಿಯೋಜಿತವಾಗಿದ್ದು, ಅದರ ಆಂತರಿಕ ಲೋಡ್ ಬ್ಯಾಲೆನ್ಸರ್‌ಗೆ. ನಿಮ್ಮ Foundry
  ಖಾತೆಯು ಖಾಸಗಿ ವರ್ಚುವಲ್ ನೆಟ್‌ವರ್ಕ್ ಇಂಜೆಕ್ಷನ್ ಬಳಸದಿದ್ದರೆ (ಮತ್ತು ಕೆಳಗಿನ ತಿಳಿದಿರುವ ಸಮಸ್ಯೆಯ ಪ್ರದೇಶಗಳಲ್ಲಿ ಇದ್ದರೆ,),
  Foundry ಬದಲಿಗೆ **ಸಾರ್ವಜನಿಕ** ಲೋಡ್ ಬ್ಯಾಲೆನ್ಸರ್ ಬಳಸುತ್ತದೆ: ಅದರ IPಗೆ TCP 443 ಅನ್ನು
  `AzureMachineLearning` ಸೇವಾ ಟ್ಯಾಗ್‌ನಿಂದ (`AzureCloud` East US 2 ಮತ್ತು Sweden Centralನಲ್ಲಿ ಅನುಮತಿಸಿ)ಮತ್ತು ಅದರ ಮುಂದೆ TLS ಅನ್ನು ಮುಕ್ತಾಯಗೊಳಿಸುವ
  ಪ್ರಾಕ್ಸಿ ಅಥವಾ ವೆಬ್ ಅಪ್ಲಿಕೇಶನ್ ಫೈರ್‌ವಾಲ್ ಇರಿಸಬೇಡಿ.
- **ಹೊರಹೋಗುವ.** AKS ವಿಸ್ತರಣೆ, Microsoft Container Registry, Microsoft Entra ID,
  ನಿಮ್ಮ ರಿಜಿಸ್ಟ್ರಿ, ಸೆಷನ್ ಸ್ನ್ಯಾಪ್‌ಶಾಟ್ ಸಂಗ್ರಹಣೆ, ಟೆಲಿಮೆಟ್ರಿ ಮತ್ತು ನಿಮ್ಮ Foundry ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳಿಗೆ ಅನುಮತಿ ನೀಡಿ. ಇವುಗಳಿಗೆ
  TLS ತಪಾಸಣೆ ಮಾಡಬೇಡಿ: AKS ನಿಯಂತ್ರಣ ಸಮತಲ, Microsoft Container Registry ಅಥವಾ Entra ಸೈನ್-ಇನ್.
- **ಈ ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳನ್ನು ನಿರ್ಬಂಧಿಸಿದರೆ ಒದಗಿಸುವಿಕೆ ಅಥವಾ ವಿಸ್ತರಣೆ ನವೀಕರಣಗಳು ಸಮಯ ಮೀರಬಹುದು**, ಆದ್ದರಿಂದ
  ಸ್ಥಗಿತಗೊಂಡ `azd provision` ಸ್ಥಿತಿ ಬಹುಸಾರಿ ಫೈರ್‌ವಾಲ್ ಸಮಸ್ಯೆಯಾಗಿರುತ್ತದೆ.

---

## 6. ಹಂತ 3: ಏಜೆಂಟ್ ಮತ್ತು ಮ್ಯಾನಿಫೆಸ್ಟ್ ಓದಿ

ಮಾದರಿಯನ್ನು ಉದ್ದೇಶಪೂರ್ವಕವಾಗಿ ಚಿಕ್ಕದಾಗಿ ಇಟ್ಟಿರುವುದರಿಂದ **ಹೋಸ್ಟಿಂಗ್** ಈ ಪಾಠದ ವಿಷಯ; ಏಜೆಂಟ್ ಅಲ್ಲ.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** ಇದು ಸಾಮಾನ್ಯ Microsoft Agent Framework ಏಜೆಂಟ್ ಆಗಿದ್ದು, ಇದನ್ನು
`ResponsesHostServer`ಮೂಲಕ ಒದಗಿಸಲಾಗುತ್ತದೆ; ಪಾಠ 4ರಂತೆಯೇ. ಹೆಚ್ಚುವರಿಯಾಗಿ ಇರುವುದೊಂದೇ ಸಾಧನ,
`describe_runtime`ಇದು (ಹೋಸ್ಟ್ ಹೆಸರು, Python ಆವೃತ್ತಿ
ಮತ್ತು Kubernetes ಸೇವಾ ವೇರಿಯೇಬಲ್‌ಗಳು ಇವೆಯೇ ಎಂಬುದನ್ನು)ಉತ್ತರ ನೀಡುತ್ತಿರುವ ಪ್ರಕ್ರಿಯೆಯ ಬಗ್ಗೆ ಮಾಹಿತಿ ವರದಿ ಮಾಡುತ್ತದೆ ಎಂದು ಮಾದರಿಗೆ ಸೂಚನೆ ನೀಡುತ್ತದೆ.
ಉಪಕರಣವು ಹಿಂತಿರುಗಿಸುವ ಮಾಹಿತಿಯನ್ನಷ್ಟೇ, ಆದ್ದರಿಂದ ಏಜೆಂಟ್ ಎಂದಿಗೂ *ಹೇಳಿಕೊಳ್ಳುವುದಿಲ್ಲ* ಸಾಕ್ಷ್ಯವಿಲ್ಲದೆ AKS ನಲ್ಲಿ ಕಾರ್ಯನಿರ್ವಹಿಸುವುದಾಗಿ.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** ಚಿತ್ರವನ್ನು ನಿರ್ಮಿಸುತ್ತದೆ. ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ನ ಚಿತ್ರವು ಕೇಳಿಸಿಕೊಳ್ಳಬೇಕು
ಪೋರ್ಟ್ **8088** ಮತ್ತು ಪ್ರತಿಕ್ರಿಯಿಸಬೇಕು `/readiness`, ಪಾಠ 4ರ ಚಿತ್ರ ಮಾಡುವಂತೆ.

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

- `agentHosting.clusterResourceId` ಸೂಚಿಸುತ್ತದೆ `azd` Foundry ಪ್ರಾಜೆಕ್ಟ್ ಅನ್ನು ಯಾವ ಕ್ಲಸ್ಟರ್‌ಗೆ ಸಂಪರ್ಕಿಸಬೇಕು ಎಂಬುದನ್ನು.
  ಇದು ಇಲ್ಲದಿದ್ದರೆ, `azd` ಆ ಸಂಪರ್ಕವನ್ನು ರಚಿಸುವುದಿಲ್ಲ. (ನೀವು Foundry ಸಂಪನ್ಮೂಲವನ್ನು
  Azure portal ನಲ್ಲಿ ರಚಿಸಿ, **Connected AKS cluster**, ಆಯ್ಕೆ ಮಾಡಿದರೆ, ಪೋರ್ಟಲ್ ಸಂಪರ್ಕವನ್ನು ಮಾಡುತ್ತದೆ ಮತ್ತು ನೀವು
  ಈ ಬ್ಲಾಕ್ ಅನ್ನು ತೆಗೆದುಹಾಕಿ.)
- `docker` ಇದರೊಂದಿಗೆ `remoteBuild: true` ಒಂದು **ಕಂಟೇನರ್**. ಅನ್ನು ನಿಯೋಜಿಸುತ್ತದೆ. ಇಲ್ಲಿ `codeConfiguration`,
  ಇಲ್ಲ, ಏಕೆಂದರೆ AKS ನಲ್ಲಿ ಮೂಲ ಕೋಡ್ ನಿಯೋಜನೆಗೆ ಬೆಂಬಲವಿಲ್ಲ.
- ಮಾದರಿ ನಿಯೋಜನೆಯು `gpt-5.1`—ಇದು ಕೋರ್ಸ್‌ನ ಪ್ರಮಾಣಿತ ಆಯ್ಕೆ. ಅಧಿಕೃತ Microsoft ಮಾದರಿಯು
  `gpt-oss-120b` ಅನ್ನು ಬಳಸುತ್ತದೆ ಮತ್ತು ಅದಕ್ಕಾಗಿ ಕ್ಲೈಂಟ್ ಲೈಬ್ರರಿಗಳನ್ನು ಬದಲಾಯಿಸುತ್ತದೆ; ಈ ಮಾದರಿಯು ಉಳಿದ ಕೋರ್ಸ್‌ನಲ್ಲಿರುವ ಅದೇ
  `FoundryChatClient` ಅನ್ನು ಬಳಸುತ್ತದೆ.

> **ಗಮನಿಸಿ.** Foundry ಖಾತೆ ಮತ್ತು AKS ಕ್ಲಸ್ಟರ್ ಒಂದೇ **ಪ್ರದೇಶದಲ್ಲಿರಬೇಕು** ಮತ್ತು ಒಂದೇ
> ಚಂದಾದಾರಿಕೆಯಲ್ಲಿರಬೇಕು. ಹೊಂದಿಸಿ `AZURE_LOCATION` ಕ್ಲಸ್ಟರ್‌ನ ಪ್ರದೇಶಕ್ಕೆ.

---

## 7. ಹಂತ 4: ಒದಗಿಸುವಿಕೆ ಮತ್ತು ನಿಯೋಜನೆ

ಇವುಗಳನ್ನು `lesson-8-hosted-agents-on-aks`ನಿಂದ ಚಲಾಯಿಸಿ. ಇವುಗಳಿಗೆ ಶುಲ್ಕ ವಿಧಿಸುವ ಸಂಪನ್ಮೂಲಗಳು ರಚನೆಯಾಗುತ್ತವೆ. ಇವುಗಳನ್ನು ಬದಲಾಯಿಸಿ
ಸ್ಥಳಧಾರಕಗಳನ್ನು ನಿಮ್ಮದೇ ಮೌಲ್ಯಗಳಿಂದ ತುಂಬಿ, ಅವುಗಳನ್ನು **ಎಂದಿಗೂ ಕಮಿಟ್ ಮಾಡಬೇಡಿ**; `azd` ಪರಿಸರದ ಮೌಲ್ಯಗಳನ್ನು
git ನಿರ್ಲಕ್ಷಿಸುವ `.azure/` ಫೋಲ್ಡರ್‌ನಲ್ಲಿ ಸಂಗ್ರಹಿಸುತ್ತದೆ.

**1. ಚಲಾಯಿಸುವ ಶೆಲ್‌ನಲ್ಲಿ ಪೂರ್ವವೀಕ್ಷಣೆಯನ್ನು ಸಕ್ರಿಯಗೊಳಿಸಿ `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. ಪರಿಸರವನ್ನು ರಚಿಸಿ ಮತ್ತು ಅದನ್ನು ನಿಮ್ಮ ಕ್ಲಸ್ಟರ್‌ಗೆ ಜೋಡಿಸಿ:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Foundry ಅನ್ನು ಒದಗಿಸಿ (ಖಾತೆ, ಪ್ರಾಜೆಕ್ಟ್, ಮಾದರಿ ಮತ್ತು AKS ಸಂಪರ್ಕ)ಮಾಡಿ, ನಂತರ ಏಜೆಂಟ್ ಅನ್ನು ನಿಯೋಜಿಸಿ:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSON ನಲ್ಲಿ `instance_identity.principal_id`ಇರುವಾಗ ಮುಂದುವರಿಯಿರಿ. ಅದು **ಏಜೆಂಟ್ ನಿದರ್ಶನದ
ಗುರುತು** ಹಂತ 2ರಿಂದದ್ದು.

**4. ಏಜೆಂಟ್‌ಗೆ ಮಾದರಿಯ ಪ್ರವೇಶ ನೀಡಿ.** ವಿಸ್ತರಣೆಯು ನಿಮಗಾಗಿ ಈ ಪಾತ್ರವನ್ನು ನಿಯೋಜಿಸುವುದಿಲ್ಲ. ಬಳಸಿ
ನ **ಏಜೆಂಟ್ ನಿದರ್ಶನದ** ಪ್ರಿನ್ಸಿಪಲ್ ಅನ್ನು; ಹೋಸ್ಟಿಂಗ್ ಅಥವಾ ವರ್ಕ್‌ಲೋಡ್ ಗುರುತನ್ನು ಅಲ್ಲ. ಅದರ ವ್ಯಾಪ್ತಿಯನ್ನು ಮಾದರಿ ನಿಯೋಜನೆಯನ್ನು ಹೋಸ್ಟ್ ಮಾಡುವ
Foundry ಖಾತೆಗೆ ಹೊಂದಿಸಿ:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. ಸಿದ್ಧತೆಯನ್ನು ಪರಿಶೀಲಿಸಿ ಮತ್ತು ಏಜೆಂಟ್‌ನೊಂದಿಗೆ ಮಾತನಾಡಿ:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

ಎರಡನೇ ಉತ್ತರದಲ್ಲಿ `ORCHID`ಇರಬೇಕು; ಇದು Foundry ಸೆಷನ್
ಸಂಭಾಷಣೆಯನ್ನು ಉಳಿಸಿಕೊಂಡಿದೆ ಎಂದು ತೋರಿಸುತ್ತದೆ. `azd ai agent doctor` ಮಾದರಿ ಕರೆಗಳನ್ನು ಪರೀಕ್ಷಿಸುವುದಿಲ್ಲ, ಆದ್ದರಿಂದ ನಿಜವಾದ ಪರೀಕ್ಷೆ invoke ಆಗಿದೆ.
ಪಾತ್ರ ನಿಯೋಜನೆಗಳು ಜಾರಿಯಾಗಲು ಕೆಲವು ನಿಮಿಷಗಳು ಬೇಕಾಗಬಹುದು; ಮೊದಲ ಕರೆ
ಅಧಿಕಾರ ದೋಷದೊಂದಿಗೆ ವಿಫಲವಾದರೆ, ಕಾಯಿರಿ ಮತ್ತು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.

---

## 8. ಹಂತ 5: ಪರಿಶೀಲಿಸಿ ಮತ್ತು ನಿರ್ವಹಿಸಿ

ಬಳಸಿ **ಓದಲು ಮಾತ್ರದ** ಆಜ್ಞೆಗಳಿಂದ Foundry ನಿಮ್ಮ ಏಜೆಂಟ್ ಅನ್ನು ಹೇಗೆ ಇರಿಸಿದೆ ಎಂದು ನೋಡಿ. ಈ
ಸಂಪನ್ಮೂಲಗಳನ್ನು Foundry ನಿರ್ವಹಿಸುತ್ತದೆ; ಆದ್ದರಿಂದ ನೋಡಿ, ಬದಲಾಯಿಸಬೇಡಿ.

ಮೂರು Kubernetes ಉಪಕರಣಗಳು (`az aks get-credentials`, `kubelogin` ಮತ್ತು `kubectl`) ಎಲ್ಲವೂ ಬಳಸಬೇಕು
ಅದೇ **kubeconfig ಫೈಲ್ ಅನ್ನು**. ಈ ಪಾಠದಲ್ಲಿ ಪ್ರತ್ಯೇಕ ಫೈಲ್ ಬಳಸುವುದರಿಂದ ಆಜ್ಞೆಗಳು ನಿಮ್ಮ
ಇತರ ಕ್ಲಸ್ಟರ್ ಸಂದರ್ಭಗಳನ್ನು ಬದಲಾಯಿಸಲಾರವು; ಮತ್ತು ಹೊಂದಿಸಲಾಗಿದೆ `KUBECONFIG` ಪ್ರತಿಯೊಂದು ಉಪಕರಣಕ್ಕೂ ಅದು ಸಿಗುವಂತೆ. ಪರಿಸರ ಚರ
ಪ್ರಸ್ತುತ ಶೆಲ್‌ಗೆ ಮಾತ್ರ ಅನ್ವಯಿಸುತ್ತದೆ, ಆದ್ದರಿಂದ ಈ ಎಲ್ಲ ಆಜ್ಞೆಗಳನ್ನು ಒಂದೇ ಸೆಷನ್‌ನಲ್ಲಿ ಚಲಾಯಿಸಿ.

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

ನೇಮ್‌ಸ್ಪೇಸ್ ಪಟ್ಟಿಯಲ್ಲಿ, ಹುಡುಕಿ `foundry-system` ಮತ್ತು ನಿಮ್ಮ ಪ್ರಾಜೆಕ್ಟ್‌ನ ನೇಮ್‌ಸ್ಪೇಸ್.
`foundry-router` ಸೇವೆಯು ಲೋಡ್ ಬ್ಯಾಲೆನ್ಸರ್ IP ಹೊಂದಿರಬೇಕು (ಅಲ್ಲ `<pending>`) ಮತ್ತು ಅದರ ಪಾಡ್
ಇರಬೇಕು `Ready`. `.azure/` ಫೋಲ್ಡರ್ git ನಿರ್ಲಕ್ಷಿತವಾಗಿರುವುದರಿಂದ kubeconfig ಎಂದಿಗೂ ಕಮಿಟ್‌ಗೆ ಸೇರುವುದಿಲ್ಲ.

ಇವರಿಂದ ಮುದ್ರಿಸಲಾದ ಸೆಷನ್ ID ಬಳಸಿ, Foundry ಮೂಲಕ ಏಜೆಂಟ್‌ನ ಸ್ವಂತ ಲಾಗ್‌ಗಳನ್ನು ಓದಿ `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS ನಲ್ಲಿ ವೀಕ್ಷಣಾಸಾಧ್ಯತೆಗೆ ಎರಡು ಪದರಗಳಿವೆ. Foundry ದಾಖಲಿಸುವುದು **ಸೇವೆಯ ಬದಿಯ ಇನ್‌ವೊಕೇಶನ್ ಟ್ರೇಸ್‌ಗಳನ್ನು** ನಿಮ್ಮ ಪ್ರಾಜೆಕ್ಟ್‌ಗೆ ಸಂಪರ್ಕಿತವಾಗಿರುವ
Application Insights ಸಂಪನ್ಮೂಲಕ್ಕೆ. **ನೀವೇ** ನೋಡ್,
Kubernetes, ನೆಟ್‌ವರ್ಕ್, ರಿಜಿಸ್ಟ್ರಿ ಮತ್ತು ಸಂಗ್ರಹಣೆಯ ಆರೋಗ್ಯಕ್ಕೆ, ಹಾಗೆಯೇ ನೀವು ಚಲಾಯಿಸುವ ಯಾವುದೇ OpenTelemetry ಕಲೆಕ್ಟರ್‌ಗೆ ಜವಾಬ್ದಾರರು.

**ದೋಷನಿವಾರಣೆ**

| ಲಕ್ಷಣ | ಪರಿಶೀಲನೆ |
|---|---|
| `azd provision` ಅಥವಾ ವಿಸ್ತರಣೆ ಸ್ಥಾಪನೆ ಸಮಯ ಮೀರಿದರೆ | AKS ವಿಸ್ತರಣೆ ಮತ್ತು Microsoft Container Registry ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳಿಗಾಗಿ ಹೊರಹೋಗುವ ನಿಯಮಗಳು |
| `azd provision` ಅನುಮತಿ ದೋಷದೊಂದಿಗೆ ವಿಫಲವಾಗುತ್ತದೆ | ನಿಮಗೆ Owner, ಅಥವಾ Role Based Access Control Administrator ಜೊತೆಗೆ Contributor ಪಾತ್ರ ಬೇಕು. ಇಲ್ಲವಾದರೆ ನಿರ್ವಾಹಕರಿಗೆ [ಸಂಪನ್ಮೂಲಗಳನ್ನು ಕೈಯಾರೆ ಸಿದ್ಧಪಡಿಸಲು ಹೇಳಿ](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| ಮಾದರಿ ದೃಢೀಕರಣ ದೋಷದಿಂದ invoke ವಿಫಲವಾಗುತ್ತದೆ | ಪಾತ್ರವು ಈ **ಏಜೆಂಟ್ ನಿದರ್ಶನದ** ಪ್ರಿನ್ಸಿಪಲ್‌ಗೆ ಅನ್ವಯಿಸಿರಬೇಕು ಮತ್ತು **ಮಾದರಿ ಹೋಸ್ಟ್ ಮಾಡುವ ಖಾತೆಗೆ**; ವ್ಯಾಪ್ತಿಗೊಳಿಸಿರಬೇಕು; ಜಾರಿಗೆ ಬರಲು ಕಾಯಿರಿ |
| ಇನ್ನೂ `instance_identity.principal_id` ಇಲ್ಲ | ನಿಯೋಜನೆ ಪೂರ್ಣಗೊಂಡಿಲ್ಲ. ಕಾಯಿರಿ, ನಂತರ ಮತ್ತೆ ಚಲಾಯಿಸಿ `azd ai agent show --output json` ಮತ್ತು `azd ai agent doctor` |
| Foundry ಕ್ಲಸ್ಟರ್ ಅನ್ನು ತಲುಪಲು ಸಾಧ್ಯವಾಗುತ್ತಿಲ್ಲ | `foundry-router` ಲೋಡ್ ಬ್ಯಾಲೆನ್ಸರ್ IP ಹೊಂದಿದೆ, ಒಳಬರುವ ನಿಯಮ ಅದಕ್ಕೆ ಹೊಂದುತ್ತದೆ, ಮತ್ತು ಪ್ರದೇಶವು ತಿಳಿದಿರುವ ಸಮಸ್ಯೆಗಳ ಪಟ್ಟಿಯಲ್ಲಿಲ್ಲ ಎಂಬುದನ್ನು ಪರಿಶೀಲಿಸಿ |
| AKS ಸೆಟ್ಟಿಂಗ್ ಅನ್ನು `azd` | ಗುರುತಿಸಿಲ್ಲ. ನೀವು ಹೊಂದಿಸಿದ್ದೀರಿ `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` ಅನ್ನು **ಆ** ಶೆಲ್‌ನಲ್ಲಿ, ಮತ್ತು ನಿಮ್ಮ `microsoft.foundry` ವಿಸ್ತರಣೆಯು BYO AKS ಅನ್ನು ಬೆಂಬಲಿಸುತ್ತದೆ (ಅಧಿಕೃತ ಮಾದರಿಯ ಟಿಪ್ಪಣಿಯಂತೆ, ಪ್ರಮಾಣಿತ ಬಂಡಲ್‌ನಲ್ಲಿ ಪೂರ್ವವೀಕ್ಷಣಾ ಸಾಮರ್ಥ್ಯ ಇನ್ನೂ ಸೇರಿರದಿರಬಹುದು) |
| `kubectl` ತಪ್ಪಾದ ಕ್ಲಸ್ಟರ್ ತೋರಿಸುತ್ತದೆ ಅಥವಾ ಸೈನ್ ಇನ್ ಮಾಡಲು ಕೇಳುತ್ತದೆ | `KUBECONFIG` ಪಾಠದ ಫೈಲ್‌ಗೆ ಸೂಚಿಸುತ್ತದೆ **ಈ ಶೆಲ್‌ನಲ್ಲಿ**. ಚಲಾಯಿಸಿ `kubectl config current-context`, ನಂತರ ಚಲಾಯಿಸಿ `kubelogin convert-kubeconfig -l azurecli` ಮತ್ತೆ |

ಆಳವಾದ ದೋಷಪರಿಶೀಲನೆಗಾಗಿ ಅಧಿಕೃತ
[ದೋಷನಿವಾರಣಾ ಮಾರ್ಗದರ್ಶಿಯನ್ನು](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
ನೋಡಿ.

ಪುಲ್ ರಿಕ್ವೆಸ್ಟ್ ಮೌಲ್ಯಮಾಪನ ಗೇಟ್‌ಗಳು, ಸ್ಮೋಕ್ ಪರೀಕ್ಷೆಗಳು ಮತ್ತು ಏಜೆಂಟ್ ಆವೃತ್ತಿಗಳ ಹಂತ ಹಂತದ ಪ್ರಚಾರಕ್ಕಾಗಿ, ನೋಡಿ
[ಪಾಠ 13: ಏಜೆಂಟ್‌ಗಳಿಗಾಗಿ CI/CD](../lesson-13-agent-cicd/README.md).

ಪುಲ್ ರಿಕ್ವೆಸ್ಟ್ ಮೌಲ್ಯಮಾಪನ ಗೇಟ್‌ಗಳು, ಸ್ಮೋಕ್ ಪರೀಕ್ಷೆಗಳು ಮತ್ತು ಏಜೆಂಟ್ ಆವೃತ್ತಿಗಳ ಹಂತ ಹಂತದ ಪ್ರಚಾರಕ್ಕಾಗಿ, ನೋಡಿ
[ಪಾಠ 13: ಏಜೆಂಟ್‌ಗಳಿಗಾಗಿ CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. ಸ್ವಚ್ಛಗೊಳಿಸಿ

AKS ನೋಡ್‌ಗಳು, ರಿಜಿಸ್ಟ್ರಿ, ಸಂಗ್ರಹಣೆ ಮತ್ತು ಮಾದರಿ ನಿಯೋಜನೆಯನ್ನು ಅಳಿಸುವವರೆಗೆ ಅವುಗಳ ವೆಚ್ಚ ಮುಂದುವರಿಯುತ್ತದೆ
ಅವುಗಳಿಗೆ. ಕೆಲಸ ಮುಗಿದಾಗ, ಉದಾಹರಣೆಗೆ
Foundry ಸಂಪನ್ಮೂಲಗಳನ್ನು ಹೊಂದಿರುವ ಸಂಪನ್ಮೂಲ ಗುಂಪನ್ನು ಅಳಿಸುವ ಮೂಲಕ, ನಿಮ್ಮ ಸಂಸ್ಥೆ ಅನುಮೋದಿಸಿದ ಪ್ರಕ್ರಿಯೆಯನ್ನು ಅನುಸರಿಸಿ:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

ಈ ಪಾಠಕ್ಕಾಗಿ AKS ಕ್ಲಸ್ಟರ್ ಅನ್ನು ನೀವೇ ರಚಿಸಿದ್ದರೆ ಅದನ್ನು ಪ್ರತ್ಯೇಕವಾಗಿ ಅಳಿಸಿ, ಸ್ಥಳೀಯ
kubeconfig ಅನ್ನು ತೆಗೆದುಹಾಕಿ; ಹೀಗೆ ಕ್ಲಸ್ಟರ್ ರುಜುವಾತುಗಳು ಉಳಿಯುವುದಿಲ್ಲ. ನಿಮಗೆ ಸೇರದ ಸಂಪನ್ಮೂಲಗಳನ್ನು ಅಳಿಸಬೇಡಿ.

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

ರೆಪೊಸಿಟರಿಯ ಮೂಲದಿಂದ:

```bash
python -m unittest -v tests.test_aks_hosting
```

ಪರೀಕ್ಷೆಗಳು ಪ್ರತಿಯೊಂದು ಪೂರ್ವಪರಿಶೀಲನಾ ಅವಶ್ಯಕತೆಯನ್ನೂ ಪರಿಶೀಲಿಸುತ್ತವೆ (ಮತ್ತು ಪ್ರತಿಯೊಂದೂ ವಿಫಲವಾಗಬಹುದೆಂಬುದನ್ನೂ ಪರಿಶೀಲಿಸುತ್ತವೆ), Azure CLI ಮತ್ತು
ARM REST ಗುಣಲಕ್ಷಣಗಳ ಬರವಣಿಗೆ ರೂಪಗಳನ್ನು, ವರದಿಯು ಸಂಪನ್ಮೂಲ IDಗಳನ್ನು ಎಂದಿಗೂ ಮುದ್ರಿಸುವುದಿಲ್ಲ ಎಂಬುದನ್ನು, ಮ್ಯಾನಿಫೆಸ್ಟ್‌ನ ನಿಯಮಗಳನ್ನು
(AKS ಅನ್ನು ಸಂಪರ್ಕಿಸುತ್ತದೆ, ಕಂಟೇನರ್ ಅನ್ನು ನಿಯೋಜಿಸುತ್ತದೆ, ಯಾವುದೇ `codeConfiguration`)ಇಲ್ಲ, ಮತ್ತು ಏಜೆಂಟ್ ಪ್ರಾರಂಭವಾಗಿ ಉತ್ತರಿಸುತ್ತದೆ ಎಂಬುದನ್ನು
`/readiness` ಪ್ರಕ್ರಿಯೆಯೊಳಗೆ. CI ಕೂಡ ಮ್ಯಾನಿಫೆಸ್ಟ್‌ನಲ್ಲಿ `azd ai agent doctor --local-only` ಚಲಾಯಿಸುತ್ತದೆ.

---

## ಪ್ರಾಯೋಗಿಕ ವ್ಯಾಯಾಮಗಳು

1. **ತಪ್ಪನ್ನು ಗುರುತಿಸಿ.** ಇದರ ಔಟ್‌ಪುಟ್ ಅನ್ನು ಉಳಿಸಿ `az aks show` ಪರೀಕ್ಷಾ ಕ್ಲಸ್ಟರ್‌ಗಾಗಿ ಮತ್ತು ಪೂರ್ವಪರಿಶೀಲನೆ ಚಲಾಯಿಸಿ.
   ಪ್ರತಿ ವಿಫಲ ಪರಿಶೀಲನೆಯನ್ನು ಸರಿಪಡಿಸಿ, ಅಥವಾ ಅಸ್ತಿತ್ವದಲ್ಲಿರುವ ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಅದನ್ನು ಏಕೆ ಬದಲಾಯಿಸಲಾಗುವುದಿಲ್ಲ ಎಂದು ವಿವರಿಸಿ.
2. **ಹೋಸ್ಟ್ ಆಯ್ಕೆಮಾಡಿ.** ಇದಕ್ಕಾಗಿ (ಒಂದು) ಹ್ಯಾಕಥಾನ್ ಪ್ರದರ್ಶನಕ್ಕೆ, (ಬಿ) ಎಲ್ಲ ಕಂಪ್ಯೂಟಿಂಗ್‌ ಕೂಡ
   ತಮ್ಮದೇ ಚಂದಾದಾರಿಕೆಯ Kubernetes ಒಳಗಿರಬೇಕೆಂಬ ನೀತಿಯಿರುವ ಬ್ಯಾಂಕ್‌ಗೆ, ಮತ್ತು (ಸಿ) Kubernetes ಪರಿಣತಿ ಇಲ್ಲದ ತಂಡಕ್ಕೆ,
   Foundry ನಿರ್ವಹಿಸುವ ಹೋಸ್ಟಿಂಗ್ ಮತ್ತು ನಿಮ್ಮದೇ AKS ಕ್ಲಸ್ಟರ್ ನಡುವೆ ಆಯ್ಕೆ ಮಾಡಿ, ಕಾರಣ ಸಮರ್ಥಿಸಿ.
3. **ಮ್ಯಾನಿಫೆಸ್ಟ್ ಓದಿ.** ನಲ್ಲಿ `azure.yaml`, ಏಜೆಂಟ್ ಎಲ್ಲಿ ಚಲಿಸುತ್ತದೆ ಎಂಬುದನ್ನು ನಿರ್ಧರಿಸುವ ಸಾಲನ್ನು ಹುಡುಕಿ. ಅದೇ
   ಅನ್ನು ಅಳಿಸಿದರೆ ಏನಾಗುತ್ತದೆ `azure.yaml` ?
4. **ಗುರುತುಗಳನ್ನು ನಕ್ಷೆ ಮಾಡಿ.** ಪ್ರತಿಯೊಂದು ಹಂತಕ್ಕೂ (ಚಿತ್ರವನ್ನು ಪುಲ್ ಮಾಡುವುದು, ಸೆಷನ್ ಸ್ನ್ಯಾಪ್‌ಶಾಟ್, ಮಾದರಿ ಕರೆ,
   Foundry ವಿಸ್ತರಣೆಯನ್ನು ಸ್ಥಾಪಿಸುವುದು)—ಇವುಗಳನ್ನು ನಿರ್ವಹಿಸುವ ಗುರುತನ್ನು ಹೆಸರಿಸಿ.
5. **ಪಾಠ 4ರ ಏಜೆಂಟ್ ಅನ್ನು ಪರಿವರ್ತಿಸಿ.** ಪಾಠ 4ರ `azure.yaml` ನಲ್ಲಿ ಏನನ್ನು ಬದಲಾಯಿಸಬೇಕು
   ಅದರ ಏಜೆಂಟ್ ಅನ್ನು AKS ನಲ್ಲಿ ನಿಯೋಜಿಸಲು, ಮತ್ತು ಪಾಠ 4ರ ಯಾವ ವೈಶಿಷ್ಟ್ಯಗಳನ್ನು ಕಳೆದುಕೊಳ್ಳುತ್ತೀರಿ?

---

## ಸಂಪನ್ಮೂಲಗಳು

- [ನಿಮ್ಮದೇ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್ (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [ತ್ವರಿತ ಪ್ರಾರಂಭ: ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್ ಅನ್ನು AKS ಗೆ ನಿಯೋಜಿಸಿ (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [ಪೂರ್ವಾಪೇಕ್ಷಿತಗಳು ಮತ್ತು AKS ಅವಶ್ಯಕತೆಗಳು (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [ಆರ್ಕಿಟೆಕ್ಚರ್ ಮತ್ತು ಸಂಪನ್ಮೂಲಗಳು (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [ವೈಶಿಷ್ಟ್ಯಗಳ ಲಭ್ಯತೆ ಮತ್ತು ಮಿತಿಗಳು (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS ಗಾಗಿ ನೆಟ್‌ವರ್ಕ್ ಮತ್ತು ಫೈರ್‌ವಾಲ್ ನಿಯಮಗಳನ್ನು ಸಂರಚಿಸಿ (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [ನಿಮ್ಮ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳಿಗಾಗಿ ಸಂಪನ್ಮೂಲಗಳನ್ನು ಕೈಯಾರೆ ಸಿದ್ಧಪಡಿಸಿ](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [ನಿಮ್ಮದೇ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳ ದೋಷನಿವಾರಣೆ](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [ಅಧಿಕೃತ ಮಾದರಿ: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service ನಲ್ಲಿ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳು](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service ದಸ್ತಾವೇಜು](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ಅಸ್ವೀಕಾರ**:
ಈ ದಸ್ತಾವೇಜು AI ಅನುವಾದ ಸೇವೆ [Co-op Translator](https://github.com/Azure/co-op-translator) ಬಳಸಿ ಅನುವಾದಿಸಲಾಗಿದೆ. ನಾವು ನಿಖರತೆಯನ್ನು ಸಾಧಿಸಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದರೂ, ದಯವಿಟ್ಟು ಗಮನಿಸಿ, ಸ್ವಯಂಚಾಲಿತ ಅನುವಾದಗಳಲ್ಲಿ ದೋಷಗಳು ಅಥವಾ ಅಸಡ್ಡೆಗಳು ಇರಬಹುದು. ಮೂಲ ಭಾಷೆಯಲ್ಲಿರುವ ಮೂಲ ದಸ್ತಾವೇಜು ಪ್ರಾಮಾಣಿಕ ಮೂಲವೆಂದು ಪರಿಗಣಿಸಬೇಕು. ಪ್ರಮುಖ ಮಾಹಿತಿಗಾಗಿ, ವೃತ್ತಿಪರ ಮಾನವ ಅನುವಾದವನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗುತ್ತದೆ. ಈ ಅನುವಾದವನ್ನು ಬಳಸುವ ಮೂಲಕ ಉಂಟಾಗುವ ಯಾವುದೇ ತಪ್ಪು ಅರ್ಥಗಳ ಅಥವಾ ತಪ್ಪು ವ್ಯಾಖ್ಯಾನಗಳ ಬಗ್ಗೆ ನಾವು ಹೊಣೆಗಾರರಲ್ಲ.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->