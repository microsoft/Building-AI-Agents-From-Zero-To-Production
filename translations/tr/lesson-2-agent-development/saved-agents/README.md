# Aynı işe alıştırma görevini iki Foundry prompt çalışma zamanıyla çalıştırın

Bir [kaydedilmiş prompt ajanının](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) Foundry projenizde bir adı ve sürümü vardır. Foundry, talimatlarını çalıştırır. Bu, Python'ın model çağrılarını orkestre ettiği Lesson 2 DevUI örneğinden ve [Lesson 4'ün barındırılan ajanından](../../lesson-4-agentdeployment/README.md)farklıdır; bu örnekte Foundry **kodunuzu**.

| Bunu deneyin | Nelere dikkat etmeli |
| --- | --- |
| [Varsayılan prompt çalışma zamanı](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Sürümü belirlenmiş bir ajan, kontrol listesiyle ilgili bir soruyu yanıtlar. Çalıştırılacak kapsayıcı, özel orkestrasyon veya harness aracı yoktur. |
| [Microsoft Copilot harness'i (önizlemesi)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Yine de bir prompt ajanıdır. Kontrol listesini yönetilen çalışma alanına yazabilir ve sonraki turda okuyabilir. Çalıştırılacak Docker görüntüsü veya yerel harness yoktur. |

## 1. Varsayılan bir prompt ajanı oluşturun

Kök dizindeki gereksinimleri [yükleyin](../../../../requirements.txt)oturum açın ve `az login`kopyalayın [`.env.example`](../../../../.env.example) konumuna `.env` ve `FOUNDRY_PROJECT_ENDPOINT` değerlerini depo kök dizininde ayarlayın. Şunu ayarlayın: `FOUNDRY_MODEL` ve değerlerini kendi **projenizin** uç noktası ve **dağıtım adı**. Kimliğinizin bu projeye **Foundry User** erişimi olmalıdır.

Depo kök dizininden:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Şunu arayın: `Created onboarding-…, version …` ardından boş olmayan bir kontrol listesi gelmelidir. Betik, benzersiz bir adla ajan oluşturur, bir konuşma başlatır, ajanın Responses uç noktasını çağırır ve çıkışta konuşmayı ve örnek ajanı siler. SDK'nın `allow_preview=True` özelliği **ajana özel istemciyi**; etkinleştirir; Copilot harness'ini etkinleştirmez. Bu çağrı model kullanımına neden olur. Temizleme işlemi tamamlanmadan süreci keserseniz Foundry'de yalnızca adı yazdırılan örnek ajanı silin.

## 2. Yönetilen Copilot harness'ini deneyin (genel önizlemesi)

Bir **yeni ajan adı**: kullanın; bu önizleme sırasında mevcut bir ajan sürümünü değiştirerek harness'i ekleyemez veya kaldıramazsınız. Önce [desteklenen bölgeleri ve modelleri](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) kontrol edin. Dağıtımın akıl yürütmeyi ve araç çağırmayı desteklemesi gerekir; kendi modelinizi getirdiğiniz dağıtımlar desteklenmez. Bu önizlemenin üretim SLA'sı yoktur.

Mevcut bir **öğrenme projesini** ve model dağıtımını kullanın. [azd'yi ve Foundry uzantılarını](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)yükleyin, `azd auth login`oturum açın ve `managed-harness` bir terminalde açın. Bu kabuk için önizlemeyi etkinleştirin:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash'te şunu kullanın: `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. azd ortamını açıkça ayarlayın: bu, deponun Python `.env`ortamından ayrıdır. Aşağıdaki yer tutucuları mevcut değerlerinizle değiştirin. Eğer `onboarding-checklist` zaten kullanılıyorsa, dağıtımdan önce hizmetin `name` değerini `azure.yaml` içinde yeni bir adla değiştirin.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Yayımlanan sürümü kontrol edin: tanımında `kind: prompt`, `harness.type: microsoft_copilot_preview`bulunmalı ve harness araç kümesinde yalnızca dosya okuma/ve yazma etkin olmalıdır. Örnekte kabuk, web erişimi, alt ajanlar veya araç bağlantısı gerekmez.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Yalnızca dosyanın yazıldığını iddia eden ifadeye değil, yanıt izindeki dosya işlemlerine bakın. SDK çıktısında bunlar `function_call` şu tür öğelerdir: `create` ve `view`, her birinin ardından bir `function_call_output`gelir. İkinci turda **aynı konuşmayı**. kullanmalısınız. Yeni bir konuşmanın ayrı bir çalışma alanı olur ve dosyayı göremez; bu, kalıcı belge depolama değildir. SDK kodunda her istekte ajanın **Responses** uç noktasını ve açıkça belirtilmiş bir konuşmayı kullanın. Proje düzeyindeki Responses uç noktası burada bunun yerine kullanılamaz.

Kontrol listesini metin olarak geri okumak, indirilebilir bir dosya döndürmekten farklıdır. Oluşturulan dosyaları döndürmek veya bir Toolbox kullanmak için **ajan kimliğinin** de projede Foundry User rolüne sahip olması gerekir; bu rolü yalnızca geliştiriciye vermek yeterli değildir. Bu laboratuvar için bu özelliklerin ikisi de gerekmez.

İşiniz bittiğinde, bu örneğin dizininde `azd ai agent delete` komutunu çalıştırın. Onay isteminde hedef adını gözden geçirin; ortak projeyi veya kaynak grubunu **sakın** silmeyin. Bir betikte `--no-prompt` ayrıca `--force` açık onay olarak gerekir. Bkz. [Copilot harness'ini kullanma](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) güncel araç, dosya, kimlik ve önizleme sınırları için.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->