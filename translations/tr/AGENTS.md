# AGENTS.md

Yapay zekâ kodlama aracılarına yönelik yönergeler (ve insan katkıda bulunanlar için) bu depoda çalışırken. Burada değişiklik yapan bir
otomatik aracıysanız önce bu dosyayı okuyun ve yönergelerine uyun.

## Bu depo hakkında

**Yapay Zekâ Aracılarını Sıfırdan Üretime** bir Microsoft öğrenim kursudur. Geliştiricilere şunları öğretir:
yapay zekâ aracılarını tasarlama, oluşturma, değerlendirme, dağıtma ve işletme **Microsoft Foundry** kullanarak
**Microsoft Agent Framework (MAF)**. İçerik, her biri bir
`README.md` ve çalıştırılabilir Python örnekleri içeren bir dersler dizisi olarak düzenlenmiştir.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Kök belgeler: `README.md` (buradan başlayın), `MIGRATION-GUIDE.md` (SDK geçişiyle ilgili ayrıntılar), `CHANGELOG.md`.

## Temel kurallar

1. **Gizli bilgileri asla commit etmeyin.** Yalnızca `*.env.example` dosyalar izlenir; gerçek `.env` dosyalar
   git tarafından yok sayılır. Örneklerde veya belgelerde uç noktaları, anahtarları, belirteçleri ya da bağlantı dizelerini sabit kodlamayın.
2. **Şunlara dokunmayın: `translations/` veya `translated_images/`.** Bunlar otomatik olarak bir
   çeviri GitHub Action'ı tarafından oluşturulur. Bunları asla elle düzenlemeyin; kaynak değişikliklerini yalnızca en üst düzey ders
   dosyalarında yapın.
3. **Kullanımdan kaldırılmış model kullanmayın.** Sohbet için **`gpt-5.1`** kullanın/değerlendirme için ve **`gpt-5-codex`** kodlama için kullanın.
   Şunları **kullanıma** sunmayın: `gpt-4o`, `gpt-4.1`, kullanım süresi dolmuş başka modelleri kullanmayın ve *GitHub Models'ı*
   (30 Temmuz 2026'da kullanımdan kaldırıldı) — tüm modeller Microsoft Foundry üzerinden sunulur. Modeller şu tarihlerde kullanımdan kaldırılır:
   [Learn'de yayımlanan takvime göre](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   10 Aralık 2026 itibarıyla, `gpt-5-codex` 17 Mart 2027'de ve `gpt-5.1` 13 Temmuz 2027'de kullanımdan kaldırılır. Haftalık
   `check_model_lifecycle.py` çalıştırma, 180 gün önceden uyarı verir ve 60 gün kala başarısız olur. Bu gerçekleştiğinde,
   yerine geçecek modeli dağıtın, varsayılanları değiştirin, `.env.example` dosyalarını `azure.yaml` ve belgeleri birlikte güncelleyin; ardından birleştirmeden önce
   derslerin canlı denetimlerini tekrarlayın.
4. **Güncel SDK arayüzünü kullanın.** Örnekler, şu konumda sabitlenen Agent Framework bileşen paketlerini hedefler: `requirements.txt`
   ile `FoundryChatClient` ve **Responses API**. Daha eski
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` kalıplarını yeniden kullanmayın.
5. **Terminolojiyi güncel tutun**: *Microsoft Foundry* ("Azure AI Foundry" değil), *Microsoft Agent
   Framework*, *Barındırılan Aracılar*, *Yetenek Ana Bilgisayarları*, *Microsoft Toolbox*, *MCP / Barındırılan MCP*, *A2A*,
   *kendi AKS kümenizde barındırılan aracı (Kendi AKS'nizi Getirin, önizleme)*.

## Kurulum

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Gereksinimler: **Python 3.12+**, ve **Azure CLI**, ile bir **Microsoft Foundry** projesine erişim
ve dağıtılmış bir GPT-5 serisi model. Her dersin README dosyasında o derse özgü önkoşullar ve gereken ortam değişkenleri listelenir
gereken (varsa ders düzeyindeki `.env.example` bölümüne bakın).

## Örnekleri çalıştırma

Ders 2'deki örneklerin çoğu yerel bir **DevUI'yi** ayrılmış bir bağlantı noktasında (örneğin 8090–8096'da)başlatır; 7. dersteki A2A
sunucusu 9000 numaralı bağlantı noktasını dinler. Kesin komut için her örneğin docstring'ini/ve README dosyasını kontrol edin. Örnekler canlı Foundry uç noktalarını çağırdığı için geçerli bir
ve `.env` gerekir. `az login`.

## Değişiklikleri doğrulama

README'deki [doğrulama komutlarını kullanın](./README.md#validate-the-samples).
Her Python sözleşme test takımını kendi ortamında çalıştırın `requirements.txt`.

- **Statik denetim (commit öncesinde başarılı olmalıdır):** her örneği bayt koduna derleyin.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell'de:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown bağlantıları:** CI, tüm kaynak Markdown dosyalarını lychee kullanarak denetler. Yerel bağlantı noktalarını çevrimdışı olarak, herkese açık bağlantıları ise
  ile kontrol edin. `.github/lychee.toml`.
- **Çevrimdışı sözleşme testleri:** `tests/test_repository_contracts.py` bir azd
  `azure.yaml` komutunun olmayan bir projeye, giriş noktasına veya Dockerfile'a işaret etmesi, README'de belgelenmemiş bir değişkeni okuması ya da
  `.env.example` dosyalarının belgelememesi veya CI matrisinde bir test takımının eksik olması durumunda derlemeyi başarısız kılar. Ayrıca kaynakları
  kullanımdan kaldırılmış modeller, eski istemciler, GitHub Models uç noktaları ve canlı tanımlayıcılar ya da gizli bilgiler açısından tarar. Hata
  iletilerinde eşleşen değer değil, dosya ve kural belirtilir.
- **azd tanımları ve belgelenmiş komutlar:** şu `manifests` CI işi, belirtilen azd uzantılarını yükler
  dosyasında `.github/azd-extensions.txt`, her `azd ai agent doctor --local-only` için `azure.yaml` çalıştırır
  ve ayrıca şunu çalıştırır: `python .github/scripts/check_azd_docs.py`, Markdown örneklerini ve
  GitHub Actions `run:` iş akışlarındaki `azd` yüklü
  CLI'da bulunmayan komutları, alt komutları ve bayrakları denetler. Çekme isteklerinde sabitlenmiş azd ve
  uzantı sürümleri kullanılır; haftalık zamanlanmış çalıştırmada en yeni sürüm de kullanılır (`azd ext install
  microsoft.foundry`), böylece yukarı akıştaki bir değişiklik öğrenenlere ulaşmadan önce burada görünür. Kullanımdan kaldırılmış bir komutun kasıtlı olarak gösterildiği kod bloğundan önceki satıra
  `docs-check: skip` ekleyerek bu denetimin dışında bırakın.
  Yerel olarak aynı uzantıları yükleyin ve betiği depo kök dizininden çalıştırın.
- **Model yaşam döngüsü:** haftalık zamanlanmış çalıştırmalarda ve elle başlatılan çalıştırmalarda (çekme isteklerinde değil; çünkü
  Microsoft Learn'den), `python .github/scripts/check_model_lifecycle.py` kaynaklarda kullanılan tüm model adlarını bulur
  ve bunları Learn'in kullanımdan kaldırma takvimiyle karşılaştırır. Kullanımdan kaldırılmadan 180 gün önce uyarı verir, 60 gün kala veya model kullanımdan kaldırıldığında başarısız olur. Kursun yasakladığı modeller yok sayılır.
  Kursun yasakladığı modeller yok sayılır.
- **Duman testi:** `.github/workflows/smoke-test-hosted-agent.yml` mevcut bir barındırılan dağıtımı,
  varsayılan istemi veya yönetilen harness dağıtımını çağırabilir (`workflow_dispatch` üzerinde `main`, OIDC).
  Çekme isteği denetimleri için Azure kimlik bilgileri veya dağıtımlar gerekmez. AKS barındırma dersi
  (8. Ders) yalnızca çevrimdışı olarak kapsanır: birim testleri ve `azd ai agent doctor --local-only`.

CI otomatik olarak keşfeder `.py` dosyalarını ve `azure.yaml` tanımlarını; böylece yeni örnekler,
iş akışını düzenlemeye gerek kalmadan kapsanır. Yeni bir test takımı (bir `tests/` klasörünün yanında `requirements.txt`) matriste bir giriş gerektirir; sözleşme testi eklenene kadar başarısız olur. Başarısız olan kodu
`python-samples` commit etmeyin.
`py_compile`.

## Commit kuralları

- Açık ve emir kipinde iletiler içeren, belirli bir kapsama odaklanan commit'ler yazın.
- Aracı yardımıyla yapılan commit'lere ortak yazar bilgisini ekleyin:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Oluşturulmuş önbellekleri, sanal ortamları veya `.env` dosyalarını commit etmeyin (bunların tümü git tarafından yok sayılır).

## Belirli değişikliklerin yapılacağı yerler

| Değişiklik | Konum |
|--------|----------|
| Kurs anlatımı / ders metni | `lesson-*/README.md` (yalnızca kaynak dosyaları — asla `translations/`) |
| Çalıştırılabilir kod | `lesson-*/**.py`, `setup_vector_store.py` |
| Bağımlılıklar | `requirements.txt` dosyaları (sürümleri sabit tutun). Dependabot haftalık olarak gruplandırılmış güncellemeler açar; bunları yalnızca kurs doğrulama iş akışı başarılı olduğunda birleştirin |
| Ortam değişkeni belgeleri | `.env.example`, ders düzeyindeki `.env.example` |
| CI / statik denetim | `.github/workflows/` |
| Yapay zekâ asistanları için kurs becerileri | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->