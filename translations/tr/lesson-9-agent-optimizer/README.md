# Ders 9: Agent Optimizer ile aracınızı optimize edin (önizleme)

Önceki derste [Ders 3](../lesson-3-agent-evals/README.md) bir ajanı ölçtünüz. Şimdi Microsoft
Foundry **sizin için iyileştirsin**. Bu **ajan iyileştirici** ajanınızı küçük bir test kümesinde çalıştırır,
yanıtları puanlar, daha iyi yapılandırmalar önerir, onları da puanlar ve hangisinin kazandığını bildirir.
Kazananı inceler, uygular ve yeniden dağıtırsınız.

> **Önizleme.** Ajan iyileştirici ve `azd ai agent optimize` komutu **önizleme aşamasındadır**
> (Microsoft Learn 10 Aralık 2026'da kontrol edildi). Sizin için bunun anlamı: komutlar, bayraklar ve çıktılar
> sürümler arasında
> [Microsoft Azure Önizlemeleri için Ek Kullanım Koşulları](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> geçerlidir ve aboneliğinizin kullanıma izin verilenler listesine alınması gerekebilir (Learn, HTTP 400 hatasını şu açıklamayla listeliyor:
> `optimize` "abonelik izin verilenler listesinde değil"). Bir bayrağa güvenmeden önce araç sürümlerinizi sabitleyin ve
> `azd ai agent optimize --help` belgeleri yeniden okuyun. Her çalıştırma **modellerinizi ve
> ajanınızı**, çağırdığı için ücretlendirilirsiniz.

> **Bu depoda doğrulananlar.** 10 Aralık 2026'da şu sürümlerle canlı olarak çalıştırıldı: `azd` 1.40.2 ve
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (doğrudan bayraklar, `gpt-5.1` her iki
> model, 2 aday), `status`, `status --candidate`, `list`, `download`, `apply`, kazananın
> yeniden dağıtımı ve invoke işlemi ile temizleme komutları (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Canlı olarak doğrulanmadı:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`ve `cancel` devam eden bir işte
> (tamamlanmış bir işte cancel komutu hata döndürüyor). Çevrimdışı testler komutları, bayrakları ve örnek dosyaları denetler.

## Öğrenme hedefleri

Bu dersin sonunda şunları yapabileceksiniz:

- Ajan iyileştiricinin neleri değiştirdiğini açıklamak (talimatları, araç açıklamalarını, modeli) ve neleri
  asla değiştirmediğini (kodunuzu, araç mantığını, parametre türlerini).
- Barındırılan bir ajanı **iyileştirmeye hazır** hale getirmek; `load_config()` ve bir `.agent_configs/baseline/` klasörle.
- Görev düzeyinde ölçütler içeren küçük bir değerlendirme veri kümesi yazıp şu döngüyü çalıştırmak: temel durum, veri kümesi,
  değerlendirici, hedef, adaylar, durum, uygulama veya dağıtım, indirme, iptal ve listeleme.
- Sonuç tablosunu okuyup puan artışının gerçek olup olmadığına karar vermek.
- Şunlar arasında seçim yapmak: **optimizasyon**, **talimatları kendiniz düzenleme** ve **Ders 3 değerlendirmesi çalıştırma**.

---

## Ön koşullar

1. [Ders 3](../lesson-3-agent-evals/README.md) (değerlendirmeleri) ve
   [Ders 4](../lesson-4-agentdeployment/README.md) (kaynak koddan barındırılan bir ajan dağıttınız).
2. Barındırılan ajanların kullanılabildiği bir bölgedeki Microsoft Foundry projesi
   [barındırılan ajanlar kullanılabilir](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Barındırılan ajan optimizasyonu, Norway East dışında, barındırılan ajanların kullanılabildiği her yerde kullanılabilir.
3. Roller: **Foundry User** projede (dağıtım, çağırma ve optimizasyon çalıştırma için)Bir
   proje veya model dağıtımı oluşturmak için daha fazla yetki gerekir: (Owner ya da Contributor ile birlikte rol atama yetkisi).
4. Projede bir **`gpt-5.1` dağıtımı** . Bu derste bu dağıtım ajan için kullanılır; *değerlendirme modeli*
   (yanıtları puanlar) ve *optimizasyon modeli* (adayları yazar). Üçü için de `gpt-5.1` kullanın.
   Bir modeli kullanmayı planlamadan önce [model kullanımdan kaldırma takvimini](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   kontrol edin.
5. Araçlar: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** ve
   **`azure.ai.agents` 1.3.1** uzantısı (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Maliyet.** 8 görev, 1 değerlendirici ve 2 aday içeren tek bir çalıştırmada ajan şu şekilde değerlendirilir:
   (1 temel durum + 2 aday) x 8 satır; ayrıca değerlendirici her yanıtı puanlar. Learn'in tahmin formülü
   şurada yer alır: [Ajan iyileştirici maliyeti ve belirteç kullanımı](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Tahmin de portalda gösterilen tutar da harcama limiti değildir. Oluşturduklarınızı silin; (bkz.
   [Temizleme](#clean-up)).

> **Önce güvenlik.** Bir çalıştırma sırasında iyileştirici **ajanınızın araçlarını gerçekten çağırır**, ajanın
> izinleriyle. Araçları gerçek bir sistemde herhangi bir şey yazan, gönderen veya silen bir ajanı asla optimize etmeyin.
> Bu dersteki araçlar yalnızca bellekte tutulan kurgusal verileri okur.

---

## 1. İyileştirici ne yapar (ve ne yapmaz)

İyileştiriciye şunları verirsiniz: **temel durum** (ajanınızın bugün yüklediği yapılandırma), bir **veri kümesi**
(denetimleri olan görevler), **değerlendiriciler** (puanlama yöntemi) ve bir **hedef**. Ardından bir döngü çalıştırır:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Değiştirdiği | Değiştirmediği |
| --- | --- |
| **Talimatlar** (`instructions.md`) | Python kodunuz, çerçeveniz veya barındırma bağdaştırıcınız |
| **Araç açıklamaları** ve parametre açıklamaları (`tools.json`) | Araç mantığı, parametre türleri, varsayılanlar ve zorunlu alanlar |
| **Beceriler** (bir `skills/` klasörü; yalnızca barındırılan ajanlarda, bu derste kullanılmaz) | Verileriniz, bilgi kaynaklarınız veya altyapınız |
| **Model** (yalnızca arama yapabileceği başka dağıtımlar verirseniz `--target-model`) | Veri kümesi ve değerlendiriciler |

Ajanınız çağrıları `load_config()` başlangıçta yapar. Etkin bir çalıştırma yokken temel durumu döndürür; bir
çalıştırma sırasında hizmet *aynı kodu* bir adaya yönlendirir; böylece adayı denemek için kodu asla düzenlemeniz gerekmez.

### Hangi ajan türü?

Learn genel bakışına göre **istem ajanları** Foundry portalından optimize edilir; (bu **Optimize**
sekmesiyle) ve **barındırılan ajanlar** Azure Developer CLI üzerinden. Bu derste CLI kullanıldığından hedef
küçük bir **barındırılan ajandır**. İstem ajanları için kod değişikliği gerekmez ve portal, göndermeden önce maliyet tahmini gösterir
bu da ileride bir istem ajanı için portalı denemek adına iyi bir nedendir
([Hızlı başlangıç: İstem ajanını optimize etme](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimize etme, elle düzenleme veya değerlendirme?

| Durum | Kullanılacak yöntem |
| --- | --- |
| Ajanın iyi olup olmadığını henüz bilmiyorsunuz | Önce bir [Ders 3](../lesson-3-agent-evals/README.md) değerlendirmesi yapın. Güvenilir bir temel durum olmadan optimizasyon yapmak para israfıdır. |
| Tek ve belirgin bir hata (yanlış üslup, eksik bir kural) | Talimatları kendiniz düzenleyin. Daha hızlıdır ve ücretsizdir. |
| Görevler arasında çok sayıda küçük zayıflık var ya da birkaç yeniden yazımı ve modeli adil biçimde denemek istiyorsunuz | İyileştirici: her adayı aynı veri kümesinde test eder. |
| Zayıflık araç kodunda, verilerde veya erişimde | Kodu veya verileri düzeltin. İyileştirici yalnızca modelin okuduklarını değiştirir. |
| Ajanın puanı zaten üst sınıra yakın | Kazanılacak bir şey yok: Learn, 0.03'ün altındaki artışları "gürültü" olarak değerlendirir. |

---

## 2. Örnek: bilerek zayıf bir işe alıştırma ajanı

`onboarding-agent/` kurgusal bir şirket için küçük bir barındırılan ajandır (Contoso). Üç
salt okunur aracı vardır (çalışma arkadaşlarını bulma, bir öğrenme yolu bulma, kontrol listesi alma). Temel durumu şu açıdan zayıftır:
iyileştiricinin düzeltebileceği bir şey olması için:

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

Temel durum talimatlarında "on veya daha az kelime" denildiğinden ajan bir kontrol listesini listeleyemez veya
çalışan kod döndüremez; bu nedenle her görevdeki ölçütlere göre eksiksizlik `ground_truth` düşüktür. İyileştiricinin kapattığı fark budur.

### Veri kümesi

Bir veri kümesi **JSONL'dir**: her satırda benzersiz bir `name`, bir `query`ve isteğe bağlı görev düzeyinde
`criteria` (her biri bir `name` ve belirli, test edilebilir bir `instruction`). Seçtiğiniz değerlendiriciler her
görevde çalışır; ölçütler ise görev başına denetimler ekler.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Öğrenirken veri kümesini 3 ila 10 görevle sınırlı tutun. Uç durumları ekleyin: (bilinmeyen bir konu, kapsam dışı bir
istek), çünkü zayıf talimatlar en çok bu durumlarda başarısız olur.

---

## 3. Uygulamalı çalışma

Her şeyi şuradan çalıştırın: `lesson-9-agent-optimizer`. Bir **yeni ve benzersiz ajan adı**. Foundry ajanları
bir proje içinde adlarına göre benzersizdir; bu nedenle bir adı yeniden kullanmak o ajanın yeni bir sürümünü oluşturur.

### 1. Adım. azd projesini oluşturun ve temel durumu dağıtın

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

*Gözlem: temel durum kısa, on veya daha az kelimelik yanıtlar verir.*

> Eğer `init` oturum açmadığınızı söyler veya GitHub'dan bir şablon klonlamaya çalışırsa, komutu
> bir git deposunun içinde (bu kursun klonlanmış deposunda) çalıştırıp yeniden deneyin; `--debug` kullandığımızda bizim için başarılı oldu
> oysa yalın çağrı başarılı olmamıştı. Bu, ortamımızdaki kararsız bir oturum açma durumuydu; belgelenmiş bir davranış değildi.

### 2. Adım. İyileştiriciyi çalıştırın

En basit kullanım biçiminde veri kümesi ve değerlendiriciler doğrudan verilir. `builtin.task_adherence` şunu değerlendirir:
ajan isteneni yaptı mı; `builtin.response_completeness` her yanıtı
satırındaki `ground_truth`ile karşılaştırır; bu da gereğinden kısa temel durumu ortaya çıkarır.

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
| `--dataset` | Yerel bir JSONL dosyası veya şu şekilde kayıtlı bir veri kümesi: `name:version`. |
| `--evaluator` | Yerleşik veya özel bir değerlendirici. Daha fazlasını eklemek için bayrağı yineleyin. |
| `--eval-model` | Şu işlemi yapan model: **puanlayan** yanıtları. |
| `--optimize-model` | Şu işlemi yapan model: **yazan** adayları (`gpt-5.1` bu kursta). Zorunludur. |
| `--goal` | `improve_quality` (varsayılan) ya da `reduce_cost`. |
| `--max-candidates` | Oluşturulacak aday sayısı. Learn'e göre 2 aday yaklaşık 5 ila 10 dakika sürer; varsayılan değer 5'tir. |
| `--target-model` | Sunum modeli olarak aranacak diğer dağıtımlar. Bunu `--goal reduce_cost`ile kullanın. Ajanın mevcut modeliyle aynı olan model yok sayılır. |
| `--no-wait` | Gönderir ve beklemek yerine işlem kimliğini döndürür. |

> `azd` 1.40.2 sürümünde `azure.ai.agents` 1.3.1 **eski aracı reddeder `eval.yaml`**. Eski
> notlarınızda bundan söz ediliyorsa, şununla bir değerlendirme oluşturun: `azd ai eval init` (bkz.
> [Değerlendirme veri kümesi ve değerlendiriciler oluşturma](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ve `--eval <name>`parametresini verin ya da optimizasyon isteği dosyasıyla `--config` kullanın.

### 3. Adım. Çalıştırmayı izleyin

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

8 görevde 2 aday için bir çalıştırma yaklaşık 8 ila 16 dakika sürer. Arama doğrulama tamamlanmadan önce takılırsa bir adayın durumu `-`
olabilir; çalıştırma yine de başarıyla tamamlanır.

### 4. Adım. Bir adayı gözden geçirin

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 5. Adım. Kazananı uygulayın, farkı gözden geçirin ve yeniden dağıtın

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` adayı şuraya yazar: `.agent_configs/<candidate-id>/` ve `azd deploy` dağıtımını yapar.
`azd ai agent optimize deploy --candidate <candidate-id>` sürümü doğrudan
API üzerinden, dosyalarınıza dokunmadan oluşturur. Learn şunu önerir: `apply` ardından `deploy` hızlı bir
testin ötesindeki her şey için; böylece değişiklik gözden geçirilebilir ve kaynak denetiminde tutulabilir.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 6. Adım. Temel durumla optimize edilmiş durumu karşılaştırın

Aynı soruyu yeniden çağırın ve 1. Adımdakiyle karşılaştırın.

### 7. Adım. Çalıştırmaları yönetin

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` yalnızca iş kuyruğa alınmış veya devam ederken çalışır. `download` bir adayın bildirdiği dosyayı getirir
örneğin (iz analizi raporu); yolları şuradan alın:
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Sonuçları okuyun

Doğrulama sırasında gerçek çalıştırma: (8 görev, 2 değerlendirici, `--max-candidates 2`yaklaşık 16 dakika):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Nasıl okunur:

- Puan, 0,0 ile 1,0 arasında bileşik bir değerdir. Learn, 0,03'ün altındaki artışları gürültü kabul eder. Bu artış
  (+0.28) büyüktür, ancak **8 görevde**, bu nedenle kanıt değil, bir sinyal olarak değerlendirin.
- **Görev başına maliyet** önemlidir. Kazananın görev başına maliyeti, temel sürümünkinden yaklaşık 2,7 kat fazladır.
- **Dağıtıma almadan önce farkı inceleyin.** Kazanan talimatlar tek satırdan yaklaşık 66 satıra çıktı
  ve veri kümesinden alınan adlar ile yanıtları tırnak içine aldı. Bu, **test kümenize aşırı uyum**.
  Uygulanan ajanı, iyileştiricinin hiç görmediği görevlerde yeniden test edin (ayrılmış bir dosya ya da 3. Ders
  değerlendirmesi) dağıtıma almadan önce.
- Tüm adaylar temel sürümden daha düşük puan alıyorsa dağıtıma almayın. Bu da geçerli bir sonuçtur.
- Temel sürüm zaten 1,0 puan alıyorsa iş erken durur (“tüm adaylar zaten
  mükemmel puanlar alıyor”). İki doğrulama çalıştırması bunu gösterdi: hakemin koşullarını zaten karşılayan bir temel sürüm
  iyileştiriciye geliştirecek bir şey bırakmaz; bu nedenle veri kümesini zorlaştırın veya optimizasyonu atlayın.

Doğrulama sırasında elde edilen pratik bulgular:

- `builtin.task_adherence` tek başına kısa bir temel talimatı 1,0 olarak puanladı; çünkü ajan kendi
  talimatına uydu. Şunu eklemek `builtin.response_completeness` ve bir `ground_truth` her satır için zayıflığı ortaya çıkardı. Geliştirmek istediğiniz şeyi ölçen değerlendiriciler seçin.
  İyileştirmek istediğiniz şeyi ölçen değerlendiriciler seçin.
- İndirilen görev başına sonuçlarda hakem gerekçeleri görev düzeyindeki
  `criteria`ögeye atıfta bulunmadı; bu nedenle yalnızca bunlara güvenmeyin, şunları kullanın: `ground_truth` ve değerlendiriciler.
- Bir çalıştırmadaki yalnızca araçları içeren aday, temel sürümden daha düşük puan aldı. Adaylar daha kötü olabilir.
- `apply` yazar `.agent_configs/<candidate>/`, bir `baseline_opt_<job>` yedek klasörü ve
  `OPTIMIZATION_CANDIDATE_ID` hizmet altına `env` konumlandırır `azure.yaml`, adayın nasıl
  `load_config()` seçtiği `azd deploy <service-name>`.
- CLI, `metadata.yaml` anahtarını kullanarak `tool_file` (tekil biçimini).
- `azd ai agent init` proje uç noktanızı şuraya yazdı `azure.yaml`; bu dosyayı kaynak denetiminin dışında tutun.

---

## Temizleme

İyileştirici çalıştırmaları projenizde kaynaklar bırakır. İşiniz bittiğinde bunları silin:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Komutu azd proje klasöründen çalıştırın. `<service-name>` anahtarı, `services:` içindeki `azure.yaml`,
dağıtılmış ajanın adından farklı olabilir. azd, aynı zamanda bir `name:`hizmet adı olmayan bir ajan adını reddeder. Ajan çağrıldıktan sonra
değerini koruyun `--force` : bu olmadan hizmet yanıt olarak
HTTP 409 verebilir, çünkü oturumlar silme işlemini engeller.

Oluşturulan tek şey ajan değildir. Her iş ayrıca bir **değerlendirme**
(`agent_optimization_eval_...`)ve bir `opt-inline-...` **veri kümesi**, ile bir `eval-data-<timestamp>`
her değerlendirme çalıştırması için veri kümesi kaydeder. Bu dersin doğrulamasında üç iş, 3 değerlendirme ve
43 veri kümesi (40 değerlendirme çalıştırması)bıraktı. Değerlendirme komutları `azure.ai.evaluations`
uzantısından, veri kümesi komutları ise ayrı `azure.ai.dataset` uzantısından gelir. Her ikisi de
**Beta**, sürümündedir ve `microsoft.foundry` paket bunların hiçbirini içermez. Bunları yükleyin, ardından
kalanları azd proje klasöründen silin:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Bir değerlendirmeyi silmek çalıştırmalarını kaldırır, ancak veri kümelerini kaldırmaz; bu nedenle ikisini de silin. Bu `eval-data-`
öneki, diğer `azd ai eval` iş akışlarının geride bıraktığı veri kümeleri için de kullanılır; örneğin
[13. Ders](../lesson-13-agent-cicd/README.md). Bu nedenle önekle silmeden önce bir veri kümesini açıp satırlarını ve oluşturulma
zamanını kontrol edin. 1.3.1'de bir `optimize delete` komutu olmadığından işler
`optimize list` geçmişte kalır.

---

## Sorun giderme

| Belirti | Olası neden | Çözüm |
| --- | --- | --- |
| `optimize` HTTP 400 döndürür | Aboneliğin önizleme için izinli olmaması | Erişim için Microsoft irtibat kişinizden yardım isteyin (Learn). |
| `legacy optimization/eval configuration is not supported` | Eski bir ajan `eval.yaml` veya üst düzey bir `--config` anahtarı içeren dosya `agent` anahtarı | Bayrakları, `--eval`ya da güncel bir optimizasyon isteği dosyasını kullanın. |
| `a dataset is required` / `at least one evaluator is required` | Eksik `--dataset` veya `--evaluator` | Her ikisini de iletin. |
| `optimization_model ... required` | Yok `--optimize-model` | Dağıtılmış bir `gpt-5.1` model iletin. |
| Başlangıçta yapılandırma bulunamadı | `.agent_configs/baseline` dağıtılmamış | Klasörü şunun yanında tutun: `main.py` ve şunun dışında: `.agentignore`. |
| İş takıldı | Hizmet sorunu | `azd ai agent optimize cancel <operation-id>` ve yeniden deneyin. |
| HTTP 429 | Paylaşılan model kotası | Bekleyip yeniden deneyin; daha az satır ve aday kullanın. |

---

## Kaynaklar

- [Ajan iyileştirici nedir?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Ajanınızı iyileştiriciye hazır hâle getirin](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Ajan talimatlarını, becerilerini, araçlarını ve modellerini iyileştirin](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Bir değerlendirme veri kümesi ve değerlendiriciler oluşturun](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Ajan iyileştiricinin maliyeti ve belirteç kullanımı](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Hızlı başlangıç: Barındırılan bir ajanı iyileştirin](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Sonraki adımlar

- Şuraya dönün: [3. Ders: Ajan değerlendirmeleri](../lesson-3-agent-evals/README.md) daha güçlü değerlendiriciler oluşturmak için.
- Şimdi [12. Ders: Üretim izleme](../lesson-12-production-monitoring/README.md) iyileştirilmiş ajanı üretimde izlemek için.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->