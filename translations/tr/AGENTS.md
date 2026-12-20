# AGENTS.md

Yapay zekâ kodlama ajanları için yönergeler (ve katkıda bulunan insanlar için) bu depoda
Burada değişiklik yapan otomatik bir ajansanız, önce bu dosyayı okuyun ve içindekilere uyun&#46;

## Bu depo nedir

**Sıfırdan Üretime Yapay Zekâ Ajanları** bir Microsoft öğrenim kursudur&#46; Geliştiricilere
üzerinde yapay zekâ ajanları tasarlamayı, oluşturmayı, değerlendirmeyi, dağıtmayı ve işletmeyi öğretir **Microsoft Foundry** kullanarak
**Microsoft Agent Framework (MAF)**. İçerik, her biri bir
`README.md` ve çalıştırılabilir Python örnekleri içeren dersler dizisi olarak düzenlenmiştir&#46;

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

Kök dizin belgeleri&#58; `README.md` (buradan başlayın), `MIGRATION-GUIDE.md` (SDK geçişiyle ilgili ayrıntılar), `CHANGELOG.md`.

## Temel kurallar

1. **Gizli bilgileri asla commit etmeyin.** Yalnızca `*.env.example` dosyaları izlenir; gerçek `.env` dosyaları
   git tarafından yok sayılır&#46; Örneklerde veya belgelerde uç noktaları, anahtarları, belirteçleri ya da bağlantı dizelerini sabit kodlamayın&#46;
2. **Dokunmayın `translations/` veya `translated_images/`.** Bunlar bir çeviri GitHub Action tarafından otomatik olarak oluşturulur&#46;
   Bunları elle düzenlemeyin; kaynak değişikliklerini yalnızca en üst düzey ders
   dosyalarında yapın&#46;
3. **Kullanımdan kaldırılmış modeller kullanmayın.** Kullanın **`gpt-5.1`** sohbet için/değerlendirme, **`gpt-5-codex`** kodlama için
   Bunları **asla** kullanıma sokmayın `gpt-4o`, `gpt-4.1`, kullanımdan kaldırılmış başka hiçbir modeli de kullanmayın ve *GitHub Models*
   (30 Temmuz 2026&#39;da kullanımdan kaldırıldı) — tüm modeller Microsoft Foundry üzerinden sunulur&#46; Modellerin kullanımdan kaldırılma tarihleri
   [Learn&#39;de yayımlanan takvime göre belirlenir](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   10 Aralık 2026 itibarıyla, `gpt-5-codex` 17 Mart 2027&#39;de kullanımdan kaldırılacak ve `gpt-5.1` 13 Temmuz 2027&#39;de&#46; Haftalık
   `check_model_lifecycle.py` çalıştırma, 180 gün önceden uyarır ve 60 gün kala başarısız olur&#46; Bu gerçekleştiğinde
   yerine geçecek modeli dağıtın, varsayılanları değiştirin, `.env.example` dosyalarını `azure.yaml` ve belgeleri birlikte güncelleyin, ardından birleştirmeden önce
   derslerin canlı denetimlerini tekrarlayın&#46;
4. **Güncel SDK arayüzünü kullanın.** Örnekler, sürümleri sabitlenmiş Agent Framework bileşen paketlerini hedefler `requirements.txt`
   ile `FoundryChatClient` ve **Responses API**. Daha eski
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` kalıplarını yeniden kullanmayın&#46;
5. **Güncel terminolojiyi kullanın**: *Microsoft Foundry* (“Azure AI Foundry” değil), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *kendi AKS kümenizde barındırılan aracı (Kendi AKS kümenizi kullanın, önizleme)*.

## Kurulum

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Gereksinimler&#58; **Python 3.12+**, ve **Azure CLI**, ve bir **Microsoft Foundry** projesine erişim
ve dağıtılmış bir GPT&#45;5 serisi model&#46; Her dersin README dosyasında kendi ön koşulları ve gereken ortam değişkenleri listelenir
gereken (ders düzeyindeki dosyaya bakın `.env.example` varsa).

## Örnekleri çalıştırma

2&#46; ders örneklerinin çoğu yerel bir **DevUI** ayrılmış bir bağlantı noktasında başlatır (örneğin 8090–8096); 7&#46; dersteki A2A
sunucusu 9000 numaralı bağlantı noktasını dinler&#46; Tam komut için her örneğin belge dizgesini/ve README dosyasını kontrol edin
ve bağlantı noktasını&#46; Örnekler canlı Foundry uç noktalarını çağırdığından geçerli bir `.env` ve `az login`.

## Değişiklikleri doğrulama

README dosyasındaki [doğrulama komutlarını kullanın](./README.md#validate-the-samples).
Her Python sözleşme test paketini kendi ortamında çalıştırın `requirements.txt`.

- **Statik denetim (commit öncesinde başarılı olmalıdır):** her örneği bayt koduna derleyin&#46;
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell&#39;de&#58;
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown bağlantıları:** CI, tüm kaynak Markdown dosyalarını lychee kullanarak denetler&#46; Yerel bağlantı hedeflerini çevrimdışı, genel bağlantıları ise
  çevrimdışı sözleşme testleriyle kontrol edin `.github/lychee.toml`.
- **Çevrimdışı sözleşme testleri:** `tests/test_repository_contracts.py` bir azd
  `azure.yaml` eksik bir projeye, giriş noktasına veya Dockerfile&#39;a işaret ettiğinde, README dosyasında ya da
  `.env.example` belgelenmemiş bir değişkeni okuduğunda veya CI matrisinde bir test paketi eksik olduğunda derlemeyi başarısız kılar&#46; Ayrıca kaynakları şu öğelere karşı tarar&#58;
  kullanımdan kaldırılmış modeller, eski istemciler, GitHub Models uç noktaları ve gerçek tanımlayıcılar ya da gizli bilgiler&#46; Bu testin
  mesajlarında eşleşen değer değil, dosya ve kural belirtilir&#46;
- **azd tanımları ve belgelenmiş komutlar:** CI işi `manifests` içinde listelenen azd uzantılarını yükler
  dosyada `.github/azd-extensions.txt`çalıştırır `azd ai agent doctor --local-only` her `azure.yaml` bulduğu
  için ve `python .github/scripts/check_azd_docs.py`Markdown örneklerini ve
  GitHub Actions `run:` bloklarını denetleyen `azd` yüklenmiş CLI&#39;da bulunmayan komutları, alt komutları ve bayrakları denetler&#46; Çekme isteklerinde sabitlenmiş azd ve
  uzantı sürümleri kullanılır; haftalık zamanlama
  en yeni sürümü de çalıştırır (`azd ext install
  microsoft.foundry`)böylece yukarı akıştaki bir değişiklik öğrencilere ulaşmadan önce burada ortaya çıkar&#46; Kullanımdan kaldırılmış bir komutun bilerek verildiği örnekleri hariç tutmak için
  `docs-check: skip` kod bloğundan önceki satıra ekleyin&#46;
  Yerel olarak aynı uzantıları yükleyin ve betiği depo kök dizininden çalıştırın&#46;
- **Model yaşam döngüsü:** haftalık zamanlamada ve elle yapılan çalıştırmalarda (çekme isteklerinde değil; çünkü
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` üzerinde kaynaklarda kullanılan tüm model adlarını bulur
  ve bunları Learn&#39;deki kullanımdan kaldırılma takvimiyle karşılaştırır&#46; Kullanımdan kaldırılmadan 180 gün önce uyarır, 60 gün kala veya model kullanımdan kaldırıldığında başarısız olur&#46;
  Kursun kullanımını yasakladığı modeller göz ardı edilir&#46;
- **Duman testi:** `.github/workflows/smoke-test-hosted-agent.yml` mevcut bir barındırılan dağıtımı,
  varsayılan istemi veya yönetilen bir harness dağıtımını çağırabilir (`workflow_dispatch` üzerinde `main`OIDC).
  Çekme isteği denetimleri için Azure kimlik bilgileri veya dağıtımlar gerekmez&#46; AKS barındırma dersi
  (8&#46; Ders) yalnızca çevrimdışı olarak kapsanır&#58; birim testleri ve `azd ai agent doctor --local-only`.

CI, otomatik olarak keşfeder `.py` dosyalarını ve `azure.yaml` tanımları; böylece yeni örnekler iş akışını düzenlemeden kapsama alınır&#46; Yeni bir test paketi
iş akışının (yanındaki bir `tests/` klasörde yer alıyorsa `requirements.txt`) matriste bir girdi gerektirir
`python-samples` ; sözleşme testi bu girdi eklenene kadar başarısız olur&#46; Başarısız olan kodu commit etmeyin
`py_compile`.

## Commit kuralları

- Açık ve emir kipinde iletilerle kapsamı dar commit&#39;ler oluşturun&#46;
- Ajan yardımıyla yapılan commit&#39;lere ortak yazar altbilgisini ekleyin&#58;
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
Oluşturulmuş önbellekleri, sanal ortamları veya `.env` dosyalarını commit etmeyin (bunların tümü git tarafından yok sayılır&#46;).

## Belirli değişiklikleri nerede yapmalı?

| Değişiklik | Konum |
|--------|----------|
| Kurs anlatımı / ders metni | `lesson-*/README.md` (yalnızca kaynak dosyalar — asla `translations/`) |
| Çalıştırılabilir kod | `lesson-*/**.py`, `setup_vector_store.py` |
| Bağımlılıklar | `requirements.txt` dosyaları (sürümleri sabit tutun)&#46; Dependabot, gruplandırılmış haftalık güncellemeler açar; bunları yalnızca kurs doğrulama iş akışı başarılı olduğunda birleştirin |
| Ortam değişkeni belgeleri | `.env.example`, ders düzeyindeki `.env.example` |
| CI / statik denetim | `.github/workflows/` |
| Yapay zekâ asistanları için kurs becerileri | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->