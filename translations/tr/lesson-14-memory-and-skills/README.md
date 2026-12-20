# Ders 14: Foundry aracıları için uzun süreli bellek ve yeniden kullanılabilir beceriler (önizleme)

> **Durum: önizleme. Learn sayfası 10 Aralık 2026'da kontrol edildi.** Bellek depoları, bellek arama aracı, Foundry
> becerileri ve Microsoft Copilot harness'ı önizleme özellikleridir. Adlar, sınırlar ve bölgeler
> değişebilir. Bkz. [Microsoft Azure Önizlemeleri için Ek Kullanım Koşulları](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Neler öğreneceksiniz

- Bir **bellek deposunun** konuşmalar boyunca bir kullanıcı hakkındaki bilgileri nasıl sakladığını ve bunun
  Ders 5'teki konuşma depolamasından nasıl farklı olduğunu [Ders 5](../lesson-5-hosted-agents-production/README.md).
- Belleğin kullanıcı başına nasıl sınırlandırılacağını, bellek arama aracıyla bir aracıya nasıl ekleneceğini ve
  kullanıcının belleğinin nasıl silineceğini.
- Bir **beceri** (sürümlenmiş bir `SKILL.md` paket)oluşturmayı, 2. sürümü yayımlamayı ve sabitlenmiş bir
  sürümü bir aracıya eklemeyi.
- Becerilerin, [Ders 6'da](../lesson-6-toolbox/README.md).

## önem verdiğiniz araçlardan ve MCP sunucularından farkını.

| Önkoşullar | Gereksinim |
|------|--------|
| Ayrıntı | Foundry projesi (Belleği destekleyen bir bölgedeki Microsoft Foundry projesi)ve beceri ekleme adımı için Copilot harness'ı. Bkz. [Kaynaklar'daki](#sources). |
| Rol | Projede Foundry User |
| Sohbet modeli | Bir `gpt-5.1` dağıtım (`FOUNDRY_MODEL`) |
| Eklem modeli | Aynı projede bir ekleme dağıtımı (`MEMORY_EMBEDDING_MODEL`)gerekir. Learn örneği `text-embedding-3-small`kullanır. Seçim yapmadan önce model kullanımdan kaldırma takvimini kontrol edin. |
| Araçlar | Python 3.12+, oturum açılmış Azure CLI (`az login`), `azd` sürüm 1.40.2 veya üstü ve `azure.ai.skills` 1.0.1 uzantısı |
| Paketler | `pip install -r requirements.txt` (kullanır `azure-ai-projects` 2.11.0) |
| Maliyet | Ekleme dağıtımı, model çağrıları ve bellek çıkarımı ücretlendirilir. Kapasiteyi düşük tutun ve işlemin sonunda kaynakları temizleyin. |

## 1. Kavramlar

### Bellek ve konuşma geçmişi

| | Konuşma depolaması (Ders 5) | Bellek deposu (bu ders, önizleme) | Kendinizin depoladığı geçmiş |
|---|---|---|---|
| İçerik | Bir konuşmanın her turu | Özetlenmiş kullanıcı bilgileri, özetler ve öğrenilmiş yönergeler | Tasarladığınız her şey |
| Ömür | Bir konuşma | Kullanıcı başına anahtarlanan, konuşmalar arası `scope` | Siz silene kadar |
| Çıkarım | Yok (yeniden oynatma) | Sohbet modeli tarafından sizin için yapılır, ardından arama için gömülür | Siz yazarsınız |
| Gereksinimler | Bir konuşma kimliği | Sohbet modeli, ekleme modeli ve kullanıcı başına bir kapsam | Bir veritabanı ve erişim kodu |
| Silme | Konuşmayı silin | `delete_scope` bir kullanıcıya ait olanı veya depoyu silin | Kodunuz |

Belleği, aracının *öğrendiği* kişiye ait bilgiler için kullanın. Seçilmiş
şirket bilgileri için Foundry IQ veya AI Search'ü, kullanıcının kendi belgeleri içinse dosya aramayı kullanın.

### Beceriler ve araçlar ile MCP

| | Araç veya MCP sunucusu ([Ders 6](../lesson-6-toolbox/README.md)) | Beceri (bu ders, önizleme) |
|---|---|---|
| Nedir? | Çağrılabilir bir uç nokta, bir şey *yapar* yapan | Bir klasör ve `SKILL.md` modele ne yapacağını anlatan *nasıl* bileceğini açıklayan yönergeler |
| Sürüm oluşturma | Araç kutusu sürümleri | Değiştirilebilir varsayılanın yanı sıra değişmez beceri sürümleri |
| Kod çalıştırır | Evet, sunucuda | Hayır, yönergelerden ibarettir (ve isteğe bağlı başvuru dosyaları içerir) |

Bir beceri, Microsoft Copilot harness'ını kullanan bir istem aracısına sabitlenebilir (önizleme); bir
araç kutusuna eklenebilir veya bir aracı projesine indirilebilir.

## 2. Bellek

### Ekleme dağıtımını oluşturun

Bir bellek deposu için ekleme dağıtımı gerekir. Foundry hesabınızda bir tane oluşturun (dağıtımların bulunduğu yer
abonelik değil, hesap). Bu ders için 1 kapasite yeterlidir. Bölgenizde `Standard` sunulmuyorsa
şunu kullanın: `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Ortamı ayarlayın

Kopyalayın `.env.example`, gerekli değerleri girin ve dışa aktarın. Tek oturum için örnek:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### Depoyu ve aracıyı oluşturun, ardından demoyu çalıştırın

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` bellek deposunu oluşturur (`MemoryStoreDefaultDefinition` sohbet ve ekleme modellerinizle,
kullanıcı profili ve sohbet özeti etkin olarak) ve bir istem aracısıyla `MemorySearchPreviewTool`. Aracının
kapsamı `{{$userId}}`şeklindedir; Foundry bunu her çağrıda gönderdiğiniz `x-memory-user-id` üstbilgiden doldurur.

`demo` üç konuşma yürütür:

1. Alice vejetaryen olduğunu, koyu kavrulmuş kahveyi sevdiğini ve Python ile çalıştığını söyler.
2. Betik bekler **bir kez** (varsayılan olarak 70 sn) çünkü çıkarım eşzamansızdır ve
   `update_delay`.
3. tarafından aralıklı olarak geciktirilir. Alice için yepyeni bir konuşmada ne sipariş etmesi gerektiği sorulur. Aracı onun bilgilerini hatırlar.
4. Bob için yeni bir konuşmada aynı soru sorulur. Aracı onun hakkında hiçbir şey bilmez.

Gözlemlenen çıktı (kısaltılmış):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Bir kullanıcının belleğini inceleyin ve silin

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

Beş öğe arasında profil bilgileri, bir sohbet özeti ve iki *prosedürel* öğe (öğrenilmiş
yönerge)vardı. Prosedürel bellek varsayılan olarak açıktır; bu nedenle girdiğiniz bilgilerden fazlasını görmeyi bekleyin.

### Gizlilik ve güvenlik

- Bellek depoları kişisel veriler içerir. Kullanıcılara nelerin saklandığını bildirin ve verileri silmeleri için bir yol sunun
  (`delete_scope` kullanıcı başına; depoyu silme işlemi geri alınamaz).
- Şunu kullanın: `user_profile_details` hassas verileri hariç tutmak için; ayrıca `default_ttl_seconds` (oluşturma sırasında ayarlanan)
  otomatik sona erme için.
- Bellek, istem enjeksiyonu yoluyla zehirlenebilir. İçerik Güvenliği'ni kullanın ve hasmane senaryolarla test edin.
- Sınırlar: depo başına 100 kapsam ve kapsam başına 10.000 bellek. VNet ile desteklenmez.

## 3. Beceriler

Bu klasördeki iki beceri sürümü `skills/dev-onboarding/v1` ve `v2`şeklindedir. 2. sürüm,
zorunlu bir güvenlik eğitimi adımı ekler. Her klasörde bir `SKILL.md` dosyası bulunur; bu dosyada `name` ve `description` ön
bilgileri yer alır ((her ikisi de tırnaksız); ad küçük harflerden, rakamlardan ve kısa çizgilerden oluşmalı ve en fazla 64 karakter olmalıdır).

### azd ile

Komut grubu `azd ai skill` (tekildir). Ön bilgi `name` beceri adıyla aynı olmalıdır;
bu nedenle oluşturduğunuz beceriyle aynı ada sahip `name` klasörün bir kopyasını kullanın.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` mevcut bir sürümü asla değiştirmez; sonraki sürümü oluşturur. `--set-default-version` komutu
geri alma için varsayılan sürümü değiştirir.

### SDK ile

`manage_skill.py` şunu kullanır: `project.beta.skills`. Klasörü sıkıştırır (ve `SKILL.md` arşivin
köküne)yerleştirir, adı denetler ve yükler.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

Bir sürüm yüklemek onu aynı zamanda varsayılan yaptı; bu nedenle geri almak istediğinizde `default` komutunu çalıştırın.

### Bir aracıya ekleyin ve sorun

Ekleme işlemi için Microsoft Copilot harness'ı önizlemesini destekleyen bir bölge ve proje gerekir (önizleme). Bir
sürümü sabitleyin; böylece varsayılan değiştiğinde aracı etkilenmez:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Yanıt, 2. sürümdeki güvenlik adımı da dahil olmak üzere becerinin kontrol listesini izledi. Harness aracılarına
yalnızca kendi aracı uç noktaları üzerinden erişilebilir ve her çağrıda bir konuşma gerekir; bunu
`ask` yönetir.

## 4. Temizleme

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API'sini kullanarak beceri aracısını silin (`force`), ardından ekleme dağıtımını silin:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## Sorun giderme

| Belirti | Çözüm |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Şunu kullanın: `--sku-name GlobalStandard`. |
| Alice'in ikinci oturumu bilgileri hatırlamıyor | Çıkarım eşzamansızdır. Şundan daha uzun bekleyin: `MEMORY_UPDATE_DELAY`, veya `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` kimlik doğrulama hatasıyla başarısız oluyor | azd kendi oturum açma bilgilerini kullanır: şunu çalıştırın: `azd auth login`. SDK betiği `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Şunu kullanın: `get_openai_client(agent_name=...)` olarak `manage_skill.py ask` yapılır. |
| `conversation parameter is required` | Önce bir konuşma oluşturun ve kimliğini iletin. |
| Beceri yüklemesi reddedildi | Tırnaksız `name` ve `description`, ad beceri adıyla aynı olmalı ve dosya sayısı en fazla 512 olmalıdır. |

## Doğrulananlar

**Canlı olarak doğrulandı (10 Aralık 2026, geçici proje, North Central US):** ekleme dağıtımının oluşturulması,
bellek deposu ve aracı; bir kullanıcı için konuşmalar arasında hatırlama, diğer kullanıcı için yalıtım;
`search_memories`, `delete_scope`depo ve aracı silme; SDK ile beceri oluşturma, ikinci sürüm, listeleme,
sürümleri, varsayılanı değiştirme, Copilot harness aracısına ekleme, bir `ask`ve silme; ekleme
dağıtımını silme.

**Canlı olarak doğrulanmadı:** azd `azd ai skill` komutları (testte kimlik doğrulaması başarısız oldu
ortamında; bu nedenle yalnızca CLI yardımına göre çevrimdışı denetlendi), `azd ai skill download`, ayrıca
bir beceriyi araç kutusuna ekleme.

**Çevrimdışı:** `tests/test_memory_and_skills.py` beceri ön bilgilerini ve sürümlerini, README
komutlarını ve örnek yardımcılarını ağ kullanmadan denetler.

## Kaynaklar

- [Foundry Agent Service'te bellek](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Bellek oluşturma ve kullanma](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Beceriler](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot harness ile araç ve becerileri kullanma](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Model kullanımdan kaldırma takvimi](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills biçimi](https://agentskills.io)

## Sonraki adımlar

Şuraya dönün: [Ders 5](../lesson-5-hosted-agents-production/README.md) konuşma depolaması için veya
şuraya gidin: [Ders 6](../lesson-6-toolbox/README.md) araçları yönetmek ve becerileri bir araç kutusuna eklemek için.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->