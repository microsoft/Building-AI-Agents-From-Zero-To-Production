# Ders 9: Agent Optimizer ile aracınızı optimize edin (önizleme)

Ders [3. Derste](../lesson-3-agent-evals/README.md) bir aracıyı ölçtünüz. Şimdi Microsoft'un
Foundry'nin **sizin için iyileştirmesini**. sağlayacaksınız. **aracı iyileştirici** aracınızı küçük bir test kümesinde çalıştırır,
yanıtları puanlar, daha iyi yapılandırmalar önerir, onları da puanlar ve hangisinin kazandığını size bildirir.
Kazananı inceler, uygular ve yeniden dağıtırsınız.

> **Önizleme.** Aracı iyileştirici ve `azd ai agent optimize` komutu **önizleme aşamasındadır**
> (Microsoft Learn'de 10 Aralık 2026'da kontrol edildi). Bu, sizin için şu anlama gelir: komutlar, bayraklar ve çıktılar
> sürümler arasında
> [Microsoft Azure Önizlemeleri için Ek Kullanım Koşulları](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> geçerlidir ve aboneliğinizin bu özellik için izin listesine eklenmesi gerekebilir (Learn, HTTP 400 hatasını şu açıklamayla listeliyor:
> `optimize` "abonelik izin listesinde değil"). Bir bayrağa güvenmeden önce araç sürümlerinizi sabitleyin ve
> `azd ai agent optimize --help` belgeleri yeniden okuyun. Her çalıştırma **modellerinizi ve
> aracınızı**, çağırır; dolayısıyla ücretlendirilirsiniz.

> **Bu depoda doğrulananlar.** 10 Aralık 2026'da canlı olarak `azd` 1.40.2 ve
> `azure.ai.agents` 1.3.1 ile doğrulananlar: init, deploy, invoke, `optimize` (doğrudan bayraklar, `gpt-5.1` her iki
> model için, 2 aday), `status`, `status --candidate`, `list`, `download`, `apply`, bir
> kazananın yeniden dağıtımı ve invoke işlemi ile temizleme komutları (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Canlı olarak doğrulanmadı:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, ve `cancel` çalışan bir işte
> (tamamlanmış bir işte cancel komutu hata verir). Çevrimdışı testler komutları, bayrakları ve örnek dosyaları denetler.

## Öğrenme hedefleri

Bu dersin sonunda şunları yapabileceksiniz:

- Aracı iyileştiricinin neleri değiştirdiğini açıklamak: (yönergeleri, araç açıklamalarını, modeli) ve neleri
  asla değiştirmediğini: (kodunuzu, araç mantığını, parametre türlerini).
- Barındırılan bir aracıyı **iyileştirmeye hazır** hale getirmek için `load_config()` ve bir `.agent_configs/baseline/` klasörünü kullanmak.
- Görev düzeyinde ölçütler içeren küçük bir değerlendirme veri kümesi yazmak ve döngüyü çalıştırmak: temel çizgi, veri kümesi,
  değerlendirici, hedef, adaylar, durum, uygulama veya dağıtım, indirme, iptal ve listeleme.
- Sonuç tablosunu okuyup puan artışının gerçek olup olmadığına karar vermek.
- Şunlar arasında seçim yapmak: **optimizasyon,**, **yönergeleri kendiniz düzenleme** ve **Ders 3 değerlendirmesi çalıştırma**.

---

## Ön koşullar

1. [Ders 3](../lesson-3-agent-evals/README.md) (değerlendirmeleri) ve
   [Ders 4'te](../lesson-4-agentdeployment/README.md) (kaynak koddan barındırılan bir aracı dağıttınız).
2. Barındırılan aracıların kullanılabildiği bir bölgedeki Microsoft Foundry projesi
   [barındırılan aracıların kullanılabildiği bir bölgede](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Barındırılan aracı optimizasyonu, Doğu Norveç hariç barındırılan aracıların kullanılabildiği her yerde kullanılabilir.
3. Roller: **Foundry Kullanıcısı** projede (dağıtım, çağırma ve optimizasyon çalıştırmaları için). Bir
   proje oluşturmak veya model dağıtımı yapmak için daha fazla yetki gerekir: (Sahip ya da rol atama yetkisiyle birlikte Katkıda Bulunan).
4. Bir **`gpt-5.1` dağıtımı** projede. Bu derste bu dağıtım aracı, *değerlendirme modeli*
   (yanıtları puanlar) ve *optimizasyon modeli* (adayları yazar). Üçü için de `gpt-5.1` kullanın.
   Bir modeli planlarınıza dahil etmeden önce [model kullanımdan kaldırma takvimini](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   kontrol edin.
5. Araçlar: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** ve
   **`azure.ai.agents` 1.3.1** uzantısı (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Maliyet.** 8 görev, 1 değerlendirici ve 2 aday içeren tek bir çalıştırmada aracı
   (1 temel çizgi + 2 aday) x 8 satır üzerinden değerlendirir ve yargıç her yanıtı puanlar. Learn'in tahmin formülü
   şurada yer alıyor: [Aracı iyileştirici maliyeti ve belirteç kullanımı](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Tahmin de portalda görünen tutar da harcama limiti değildir. Oluşturduklarınızı silmek için (bkz.
   [Temizleme](#clean-up)).

> **Önce güvenlik.** Bir çalıştırma sırasında iyileştirici, **aracınızın araçlarını gerçekten çağırır**, ve
> aracının izinlerini kullanır. Gerçek bir sistemde herhangi bir şeyi yazan, gönderen veya silen araçlara sahip bir aracıyı asla optimize etmeyin.
> Bu dersteki araçlar yalnızca bellekteki kurgusal verileri okur.

---

## 1. İyileştirici ne yapar (ve ne yapmaz)

İyileştiriciye şunları sağlarsınız: **temel çizgi** (aracınızın bugün yüklediği yapılandırma), bir **veri kümesi**
(kontrolleri olan görevler), **değerlendiriciler** (puanlama yöntemi) ve bir **hedef**. Ardından şu döngüyü yürütür:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Değiştirdikleri | Değiştirmedikleri |
| --- | --- |
| **Yönergeler** (`instructions.md`) | Python kodunuz, çerçeveniz veya barındırma bağdaştırıcınız |
| **Araç açıklamaları** ve parametre açıklamaları (`tools.json`) | Araç mantığı, parametre türleri, varsayılanlar ve zorunlu alanlar |
| **Beceriler** (bir `skills/` klasörü (yalnızca barındırılan aracılar için; bu derste kullanılmaz)) | Verileriniz, bilgi kaynaklarınız veya altyapınız |
| **Model** (yalnızca aramasına başka dağıtımlar verirseniz `--target-model`) | Veri kümesi ve değerlendiriciler |

Aracınız başlangıçta `load_config()` çağırır. Etkin bir çalıştırma yokken temel çizgiyi döndürür; bir
çalıştırma sırasında hizmet *aynı kodu* bir adaya yönlendirir; böylece bir adayı denemek için kodu asla düzenlemeniz gerekmez.

### Hangi aracı türü?

Learn genel bakışında **istem aracılarının** Foundry portalından optimize edildiği belirtiliyor: (portalın **Optimize Et**
sekmesinden;) ve **barındırılan aracıların** Azure Developer CLI üzerinden optimize edildiği belirtiliyor. Bu derste CLI kullanıldığı için hedef
küçük bir **barındırılan aracıdır**. İstem aracıları için kod değişikliği gerekmez ve portal, gönderimden önce maliyet tahmini gösterir
bu nedenle daha sonra bir istem aracısı için portalı denemek iyi bir seçenektir
([Hızlı başlangıç: İstem aracısını optimize etme](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimize etmek mi, elle düzenlemek mi, değerlendirmek mi?

| Durum | Kullanılacak yöntem |
| --- | --- |
| Aracının iyi olup olmadığını henüz bilmiyorsunuz | Önce bir [Ders 3](../lesson-3-agent-evals/README.md) değerlendirmesi yapın. Güvenilir bir temel çizgi olmadan optimizasyon yapmak para israfıdır. |
| Tek ve net bir hata (yanlış üslup, eksik bir kural) | Yönergeleri kendiniz düzenleyin. Daha hızlıdır ve ücretsizdir. |
| Görevler arasında çok sayıda küçük zayıflık var veya birkaç yeniden yazımı ve modeli adil biçimde denemek istiyorsunuz | İyileştirici: tüm adayları aynı veri kümesinde sınar. |
| Zayıflık araç kodunda, verilerde veya bilgi getirmedeyse | Kodu veya verileri düzeltin. İyileştirici yalnızca modelin okuduklarını değiştirir. |
| Aracı zaten üst sınıra yakın puan alıyorsa | İyileştirilecek bir şey yok: Learn, 0,03'ün altındaki artışları "gürültü" olarak adlandırıyor. |

---

## 2. Örnek: bilerek zayıf bırakılmış bir işe alıştırma aracısı

`onboarding-agent/` kurgusal bir şirket için küçük bir barındırılan aracıdır (Contoso). Üç
salt okunur aracı vardır: (çalışma arkadaşlarını bulma, öğrenme yolu bulma, kontrol listesi alma). Temel çizgisi şu konuda zayıftır:
iyileştiricinin düzeltebileceği bir şey olsun diye:

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` entegrasyonun tamamı şudur:

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

Temel çizgi yönergeleri "on kelime veya daha az" dediğinden aracı bir kontrol listesini sıralayamaz veya
çalışan kod döndüremez; bu nedenle her görevin `ground_truth` ölçütlerine göre eksiksizliği düşüktür. İyileştiricinin kapattığı açık budur.

### Veri kümesi

Bir veri kümesi **JSONL dosyasıdır**: her satırda benzersiz bir `name`, bir `query`ve isteğe bağlı görev düzeyinde
`criteria` (her biri bir `name` ve belirli, sınanabilir bir `instruction`)içeren tek görev bulunur. Seçtiğiniz değerlendiriciler her
görevde çalışır; ölçütler de göreve özel kontroller ekler.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Öğrenirken veri kümesini 3 ila 10 görevle sınırlayın. Uç durumları ekleyin: (bilinmeyen bir konu, kapsam dışı bir
istek), çünkü zayıf yönergeler bu durumlarda başarısız olur.

---

## 3. Uygulamalı çalışma

Her şeyi şuradan çalıştırın: `lesson-9-agent-optimizer`. Bir **yeni ve benzersiz aracı adı**. Foundry aracıları
bir projede adlarına göre benzersizdir; bu nedenle aynı adı yeniden kullanmak o aracının yeni bir sürümünü oluşturur.

### 1. Adım. azd projesini oluşturun ve temel çizgiyi dağıtın

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*Gözlem: temel çizgi, on kelime veya daha azıyla kısa yanıtlar verir.*

> Eğer `init` oturum açmadığınızı söylüyor veya GitHub'dan bir şablon klonlamaya çalışıyorsa, komutu
> bir git deposunun içinde (bu kursun klonlanmış deposunda) çalıştırıp yeniden deneyin; `--debug` kullandığımızda başarılı oldu
> ancak yalın komut çalışmadı. Bu, ortamımızdaki kararsız bir oturum açma durumuydu; belgelenmiş bir davranış değildi.

### 2. Adım. İyileştiriciyi çalıştırın

En basit biçimde veri kümesi ve değerlendiriciler doğrudan verilir. `builtin.task_adherence` şunu değerlendirir:
aracının isteneni yapıp yapmadığını; `builtin.response_completeness` her yanıtı
satırının `ground_truth`ile karşılaştırır; böylece temel çizginin aşırı kısa yanıtları ortaya çıkar.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Bayrak | Anlamı |
| --- | --- |
| `--dataset` | Yerel bir JSONL dosyası veya kayıtlı bir veri kümesi: `name:version`. |
| `--evaluator` | Yerleşik ya da özel bir değerlendirici. Daha fazlasını eklemek için bayrağı tekrarlayın. |
| `--eval-model` | Şu işi yapan model: **puanlama** yanıtları. |
| `--optimize-model` | Şu işi yapan model: **yazma** adayları (`gpt-5.1` bu kursta). Zorunludur. |
| `--goal` | `improve_quality` (varsayılan) veya `reduce_cost`. |
| `--max-candidates` | Oluşturulacak aday sayısı. Learn'e göre 2 aday yaklaşık 5 ila 10 dakika sürer; varsayılan değer 5'tir. |
| `--target-model` | Sunum modeli olarak aranacak diğer dağıtımlar. Bunu `--goal reduce_cost`ile kullanın. Aracının mevcut modeliyle aynı olan model elenir. |
| `--no-wait` | Gönderir ve beklemek yerine işlem kimliğini döndürür. |

> `azd` 1.40.2 sürümünde `azure.ai.agents` 1.3.1 **eski aracı reddedilir `eval.yaml`**. Eski
> notlarınızda bundan söz ediliyorsa, bir değerlendirme oluşturmak için `azd ai eval init` (bkz.
> [Değerlendirme veri kümesi ve değerlendiriciler oluşturma](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ardından `--eval <name>`değerini aktarın ya da optimizasyon isteği dosyasıyla `--config` kullanın.

### 3. Adım. Çalıştırmayı izleyin

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

8 görevde 2 aday için çalıştırma yaklaşık 8 ila 16 dakika sürer. Doğrulama tamamlanmadan arama duraklarsa adayın durumu `-`
olabilir; çalıştırma yine de başarılı olur.

### 4. Adım. Bir adayı inceleyin

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 5. Adım. Kazananı uygulayın, farkı inceleyin ve yeniden dağıtın

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` adayı şuraya yazar: `.agent_configs/<candidate-id>/` ve `azd deploy` dağıtır.
`azd ai agent optimize deploy --candidate <candidate-id>` sürümü doğrudan
API üzerinden ve dosyalarınıza dokunmadan oluşturur. Learn, `apply` ardından `deploy` hızlı bir
testten fazlası için kullanılmasını önerir; çünkü böylece değişiklik incelenebilir ve kaynak denetiminde tutulabilir.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 6. Adım. Temel çizgiyi ve optimize edilmiş sürümü karşılaştırın

Aynı soruyu yeniden çağırın ve 1. Adım'daki sonuçla karşılaştırın.

### 7. Adım. Çalıştırmaları yönetin

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` yalnızca bir iş sıraya alınmışken veya devam ederken çalışır. `download` bir adayın bildirdiği dosyayı getirir
örneğin bir izleme analizi raporu (olarak bildirebilir); yolları şu komuttan alın:
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Sonuçları okuma

Doğrulama sırasında gerçek çalıştırma: (8 görev, 2 değerlendirici, `--max-candidates 2`, yaklaşık 16 dakika):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Nasıl okunur:

- Skor, 0.0 ile 1.0 arasında bileşik bir değerdir. Learn, 0.03'ün altındaki kazanımları gürültü kabul eder. Bu kazanım
  (+0.28) büyük, ancak **8 görevde**, olduğu için kanıt değil, sinyal olarak değerlendirin.
- **Görev başına maliyet** önemlidir. Kazanan, temel çizgiye göre görev başına yaklaşık 2,7 kat daha pahalıdır.
- **Dağıtıma almadan önce farkı gözden geçirin.** Kazanan talimatlar tek satırdan yaklaşık 66 satıra çıktı
  ve veri kümesinden alınan alıntı ad ve yanıtları içeriyordu. Bu, **test kümenize aşırı uyum**.
  Uygulanan aracıyı, iyileştiricinin hiç görmediği görevlerde yeniden test edin (ayrılmış bir dosyada veya Ders 3
  değerlendirmesinde) ve dağıtımdan önce.
- Tüm adayların puanı temel çizginin altındaysa dağıtıma almayın. Bu da geçerli bir sonuçtur.
- Temel çizginin puanı zaten 1.0 olduğunda iş erken sonlanır ("tüm adaylar zaten
  kusursuz puanlar alıyor"). İki doğrulama çalıştırması bunu gösterdi: hakemin ölçütlerini zaten karşılayan bir temel çizgi
  iyileştiricinin geliştirebileceği hiçbir şey bırakmaz; bu nedenle veri kümesini zorlaştırın veya optimizasyonu atlayın.

Doğrulamadan elde edilen pratik bulgular:

- `builtin.task_adherence` tek başına kısa ve öz bir temel çizgiye 1.0 puan verdi; çünkü aracı kendi
  talimatına uydu. Eklemek `builtin.response_completeness` ve ayrıca bir `ground_truth` her satıra eklemek zayıflığı ortaya
  çıkardı. İyileştirmek istediğiniz şeyi ölçen değerlendiriciler seçin.
- İndirilen görev başına sonuçlarda hakem gerekçeleri görev düzeyindeki
  `criteria`ögesine atıfta bulunmuyordu; bu yüzden yalnızca onlara güvenmeyin, `ground_truth` ve değerlendiriciler kullanın.
- Bir çalıştırmada yalnızca araçları kullanan adayın puanı temel çizginin altında kaldı. Adaylar daha kötü olabilir.
- `apply` yazar `.agent_configs/<candidate>/`oluşturur, bir `baseline_opt_<job>` yedekleme klasörü ve
  `OPTIMIZATION_CANDIDATE_ID` hizmetin altındaki `env` konumuna ayarlar `azure.yaml`; aday seçimini
  `load_config()` sonrasında bu şekilde yapar. `azd deploy <service-name>`.
- CLI, `metadata.yaml` anahtarını kullanarak `tool_file` (tekil biçimde yeniden yazar.).
- `azd ai agent init` proje uç noktanızı içine yazdı `azure.yaml`; bu dosyayı kaynak denetiminin dışında tutun.

---

## Temizleme

İyileştirici çalıştırmaları projenizde kaynaklar bırakır. İşiniz bittiğinde bunları silin:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Komutu azd proje klasöründen çalıştırın. `<service-name>` anahtarı `services:` altındadır `azure.yaml`,
ve bu, dağıtılan aracınınkinden farklı olabilir `name:`. azd, aynı zamanda bir
hizmet adı olmayan aracı adı kullanımını reddeder. Aracı bir kez çağırdıktan sonra `--force` ögesini tutun: bu olmadan hizmet
oturumlar silmeyi engellediği için HTTP 409 yanıtı verebilir.

Oluşturulan tek şey aracı değildir. Her iş ayrıca bir **değerlendirme**
(`agent_optimization_eval_...`)ve bir `opt-inline-...` **veri kümesi**, kaydeder `eval-data-<timestamp>`
ve her değerlendirme çalıştırması için bir veri kümesi oluşturur. Bu dersin doğrulamasında üç iş, 3 değerlendirme ve
43 veri kümesi (40 değerlendirme çalıştırması)bıraktı. Değerlendirme komutları `azure.ai.evaluations`
uzantısından, veri kümesi komutları ise ayrı olan `azure.ai.dataset` uzantısından gelir. Her ikisi de
**Beta**, sürümdedir ve `microsoft.foundry` paket bunların hiçbirini içermez. Bunları yükleyin, ardından
azd proje klasöründe kalanları silin:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Bir değerlendirmenin silinmesi çalıştırmalarını kaldırır ancak veri kümelerini kaldırmaz; bu nedenle ikisini de silin. `eval-data-`
ön eki, diğer `azd ai eval` iş akışlarının geride bıraktığı veri kümeleri için de kullanılır; örneğin
[Ders 13](../lesson-13-agent-cicd/README.md)içinde. Bu nedenle öneke göre silmeden önce bir veri kümesini açıp satırlarını ve oluşturulma
zamanını kontrol edin. 1.3.1'de `optimize delete` komutu bulunmadığından işler
`optimize list` geçmişte kalır.

---

## Sorun giderme

| Belirti | Olası neden | Çözüm |
| --- | --- | --- |
| `optimize` HTTP 400 döndürüyor | Aboneliğin önizleme için izinli olmaması | Erişim için Microsoft yetkilinizden yardım isteyin (Learn). |
| `legacy optimization/eval configuration is not supported` | Eski bir aracı `eval.yaml` veya üst düzeyinde `--config` anahtarı bulunan bir `agent` dosyası | Bayrakları kullanın, `--eval`ya da güncel bir optimizasyon istek dosyası kullanın. |
| `a dataset is required` / `at least one evaluator is required` | Eksik `--dataset` veya `--evaluator` | Her ikisini de iletin. |
| `optimization_model ... required` | Yok `--optimize-model` | Dağıtılmış bir `gpt-5.1` modeli iletin. |
| Başlangıçta yapılandırma bulunamadı | `.agent_configs/baseline` dağıtılmamış | Klasörü `main.py` yanında tutun ve `.agentignore`. |
| İş takıldı | Hizmet sorunu | `azd ai agent optimize cancel <operation-id>` ve yeniden deneyin. |
| HTTP 429 | Paylaşılan model kotası | Bekleyip yeniden deneyin; daha az satır ve aday kullanın. |

---

## Kaynaklar

- [Aracı iyileştirici nedir?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Aracı iyileştiriciye hazır hale getirin](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Aracı talimatlarını, becerilerini, araçlarını ve modellerini iyileştirin](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Bir değerlendirme veri kümesi ve değerlendiriciler oluşturun](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Aracı iyileştiricinin maliyeti ve belirteç kullanımı](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Hızlı başlangıç: Barındırılan bir aracıyı iyileştirme](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Sonraki adımlar

- Geri dön: [Ders 3: Aracı değerlendirmeleri](../lesson-3-agent-evals/README.md) daha güçlü değerlendiriciler oluşturmak için.
- Devam et: [Ders 12: Üretim izleme](../lesson-12-production-monitoring/README.md) iyileştirilmiş aracıyı üretimde izlemek için.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->