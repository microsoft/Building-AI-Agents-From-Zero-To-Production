# Aynı başlangıç görevini iki Foundry istem çalışma zamanı ile çalıştırın

Bir [kaydedilmiş istem aracısının](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) Foundry projenizde bir adı ve sürümü vardır. Foundry, talimatlarını çalıştırır. Bu, Python'ın model çağrılarını düzenlediği Lesson 2 DevUI örneğinden ve Foundry'nin [Lesson 4'teki barındırılan aracısından](../../lesson-4-agentdeployment/README.md)farklıdır; burada Foundry **kodunuzu**.

| Bunu deneyin | Nelere dikkat etmeli |
| --- | --- |
| [Varsayılan istem çalışma zamanı](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Sürümü belirlenmiş bir aracı, kontrol listesiyle ilgili bir soruyu yanıtlar. Kapsayıcıya, özel düzenlemeye veya harness araçlarına gerek yoktur. |
| [Microsoft Copilot harness'i (önizleme)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Hâlâ bir istem aracısıdır. Kontrol listesini yönetilen çalışma alanına yazabilir ve sonraki turda okuyabilir. Çalıştırılacak Docker görüntüsü veya yerel harness yoktur. |

## 1. Varsayılan bir istem aracısı oluşturun

Şunu yükleyin: [kök dizindeki gereksinimleri](../../../../requirements.txt), oturum açmak için `az login`ve şunu kopyalamak için [`.env.example`](../../../../.env.example) şuraya `.env` depo kök dizinindeki `FOUNDRY_PROJECT_ENDPOINT` ve `FOUNDRY_MODEL` öğesini kendi **proje** uç noktanız ve **dağıtım adınızla**. Kimliğinizin bu projeye **Foundry User** erişimi olması gerekir.

Depo kök dizininden:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Şunu arayın: `Created onboarding-…, version …` ardından boş olmayan bir kontrol listesi gelmelidir. Betik, benzersiz bir adla aracı oluşturur, bir konuşma başlatır, aracının Responses uç noktasını çağırır ve çıkışta konuşmayı ve örnek aracıyı siler. SDK'nın `allow_preview=True` özelliği **aracı kapsamındaki istemciyi**; etkinleştirir; Copilot harness'ini etkinleştirmez. Bu çağrı model kullanımına neden olur. Temizleme işleminden önce süreci keserseniz Foundry'de yalnızca çıktıda belirtilen örnek aracıyı silin.

## 2. Yönetilen Copilot harness'ini deneyin (genel önizleme)

Şu adı kullanın: **yeni aracı adı**: bu önizleme sırasında mevcut bir aracının sürümünü değiştirerek harness'i ekleyemez veya kaldıramazsınız. Önce [desteklenen bölgeleri ve modelleri](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) kontrol edin. Dağıtım, akıl yürütmeyi ve araç çağırmayı desteklemelidir; kendi modelinizi kullandığınız dağıtımlar desteklenmez. Bu önizlemenin üretim SLA'sı yoktur.

Şunu kullanın: **mevcut bir öğrenme projesi** ve model dağıtımını. Şunları yükleyin: [azd ve Foundry uzantıları](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), oturum açmak için `azd auth login`ve bir terminalde şunu açın: `managed-harness` . Bu kabuk için önizlemeyi etkinleştirin:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash'te şunu kullanın: `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. azd ortamını açıkça ayarlayın: bu, deponun Python `.env`ortamından ayrıdır. Aşağıdaki yer tutucuları mevcut değerlerinizle değiştirin. Eğer `onboarding-checklist` zaten kullanılıyorsa dağıtımdan önce hizmetin `name` değerini `azure.yaml` yeni bir adla değiştirin.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Yayımlanan sürümü denetleyin: tanımında `kind: prompt`, `harness.type: microsoft_copilot_preview`bulunmalı ve harness araç kümesinde yalnızca dosya okuma/ve yazma etkin olmalıdır. Bu örneğin kabuk erişimine, web erişimine, alt aracılara veya araç bağlantısına ihtiyacı yoktur.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Yalnızca dosyanın yazıldığı iddiasına değil, yanıt izindeki dosya işlemlerine bakın. SDK çıktısında bunlar `function_call` gibi öğelerdir: `create` ve `view`, her birinin ardından bir `function_call_output`gelir. **aynı konuşmayı**. kullanın. Yeni bir konuşmanın ayrı bir çalışma alanı olur ve dosyayı göremez; bu, kalıcı belge depolama değildir. SDK kodunda her istekte aracının **Responses** uç noktasını ve açıkça belirtilmiş bir konuşmayı kullanın. Proje düzeyindeki Responses uç noktası burada bunun yerine kullanılamaz.

Kontrol listesini metin olarak geri okumak, indirilebilir bir dosya döndürmekten farklıdır. Oluşturulan dosyaları döndürmek veya Toolbox kullanmak için **aracı kimliğinin** de projede Foundry User rolüne sahip olması gerekir; yalnızca geliştiriciye vermek yeterli değildir. Bu laboratuvar bu iki özelliğe de ihtiyaç duymaz.

İşiniz bittiğinde, bu örneğin dizininde `azd ai agent delete` komutunu çalıştırın. Onay isteminde hedef adını gözden geçirin; **şunları** silmeyin: paylaşılan projeyi veya kaynak grubunu. Bir betikte, `--no-prompt` açık onay olarak `--force` de gerekir. Güncel araç, dosya, kimlik ve önizleme sınırları için [Copilot harness'ini kullanma](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) bölümüne bakın.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->