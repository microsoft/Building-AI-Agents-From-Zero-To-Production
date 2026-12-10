# AGENTS.md

Yapay zekâ kodlama aracıları için yönergeler (ve insan katkıda bulunanlar için) bu depoda çalışan&#46; Burada değişiklik yapan bir
otomatik ajansanız önce bu dosyayı okuyun ve yönergeleri izleyin&#46;

## Bu depo nedir?

**Yapay Zekâ Ajanlarını Sıfırdan Üretime** Microsoft&#39;un sunduğu bir öğrenme kursudur&#46; Geliştiricilere
yapay zekâ ajanlarını tasarlamayı, oluşturmayı, değerlendirmeyi, dağıtmayı ve işletmeyi **Microsoft Foundry** üzerinde,
**Microsoft Agent Framework (MAF)**. Kurs içeriği, her biri bir
`README.md` ve çalıştırılabilir Python örnekleri içeren dersler dizisi olarak düzenlenmiştir&#46;

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Kök dizindeki belgeler&#58; `README.md` (buradan başlayın), `MIGRATION-GUIDE.md` (SDK geçiş ayrıntıları), `CHANGELOG.md`.

## Temel kurallar

1. **Gizli bilgileri asla depoya göndermeyin&#46;.** Yalnızca `*.env.example` dosyaları izlenir; gerçek `.env` dosyaları
   git tarafından yok sayılır&#46; Örneklerde veya belgelerde uç noktaları, anahtarları, belirteçleri ya da bağlantı dizelerini sabit kodlamayın&#46;
2. **Şunlara dokunmayın&#58; `translations/` veya `translated_images/`.** Bunlar otomatik olarak bir
   çeviri GitHub Action&#39;ı tarafından oluşturulur&#46; Bunları asla elle düzenlemeyin; kaynak değişikliklerini yalnızca en üst düzey ders
   dosyalarında yapın&#46;
3. **Kullanımdan kaldırılmış modelleri kullanmayın.** Sohbet için **`gpt-5.1`** kullanın/değerlendirme ve **`gpt-5-codex`** kodlama için kullanın&#46;
   Şunları **eklemeyin&#58;** kullanmayın `gpt-4o`, `gpt-4.1`, ya da kullanım dışı kalmış herhangi bir modeli; ayrıca *GitHub Models&#39;ı*
   (30 Temmuz 2026&#39;da kullanımdan kaldırılacağı için) kullanmayın — tüm modeller Microsoft Foundry üzerinden sunulur&#46;
4. **Güncel SDK arayüzünü kullanın.** Örnekler şunları hedefler&#58; `agent-framework` (içinde sabitlenmiş `requirements.txt`)
   ile `FoundryChatClient` ve **Responses API**. Eski
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` kalıplarını yeniden kullanmayın&#46;
5. **Terminolojiyi güncel tutun**: *Microsoft Foundry* (&#34;Azure AI Foundry&#34; değil), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Kurulum

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Gereksinimler&#58; **Python 3.12+**, ve **Azure CLI**, ile bir **Microsoft Foundry** projesine erişim
ve dağıtılmış bir GPT&#45;5 serisi modeli&#46; Her dersin README dosyasında kendi ön koşulları ve ihtiyaç duyduğu ortam değişkenleri listelenmiştir&#46;
ihtiyaç duyduğu (ders düzeyindeki `.env.example` varsa).

## Örnekleri çalıştırma

2&#46; ders örneklerinin çoğu yerel bir **DevUI** arayüzünü özel bir bağlantı noktasında (örneğin 8090–8096)başlatır; 7&#46; dersteki A2A
sunucusu 9000 numaralı bağlantı noktasını dinler&#46; Tam komut için her örneğin belge dizgesini kontrol edin/ve tam bağlantı noktası için README dosyasına bakın&#46;
Örnekler canlı Foundry uç noktalarını çağırdığından geçerli bir `.env` ve `az login`.

## Değişiklikleri doğrulama

Birim testi paketi yoktur; doğrulama statik ve canlı kontrollerden oluşur&#58;

- **Statik denetim (gönderimden önce başarılı olmalıdır):** her örneği bayt koduna derleyin&#46;
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell&#39;de&#58;
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown bağlantıları:** CI `static` işi `markdown-link-check`
  (yapılandırması&#58; `.github/workflows/markdown-link-check-config.json`)Yeni harici bağlantıların
  çalıştığını (HTTP 200 yanıtı verdiğini doğrulayın&#46;).
- **Duman testi:** `.github/workflows/smoke-test-hosted-agent.yml` AI Smoke Test eylemini çalıştırır
  dağıtılmış bir barındırılan ajana karşı (`workflow_dispatch`, OIDC)&#46; Canlı ajan çalıştırmaları Azure erişimi gerektirir&#46;

CI (`static` işi) dosyaları otomatik olarak keşfeder `.py` ; böylece yeni örnekler,
iş akışını düzenlemeden kapsama alınır&#46; Başarısız olan kodu depoya göndermeyin `py_compile`.

## Gönderim kuralları

- Açık ve emir kipinde mesajlar içeren, odaklı commit&#39;ler oluşturun&#46;
- Ajan yardımıyla oluşturulan commit&#39;lere ortak yazar açıklamasını ekleyin&#58;
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
&#45; Oluşturulan önbellekleri, sanal ortamları veya `.env` dosyalarını depoya göndermeyin (bunların tümü git tarafından yok sayılır).

## Belirli değişiklikleri nerede yapmalı?

| Değişiklik | Konum |
|--------|----------|
| Kurs anlatımı / ders metni | `lesson-*/README.md` (yalnızca kaynak — asla `translations/`) |
| Çalıştırılabilir kod | `lesson-*/**.py`, `setup_vector_store.py` |
| Bağımlılıklar | `requirements.txt` (sürümleri sabit tutun) |
| Ortam değişkeni belgeleri | `.env.example`, ders düzeyinde `.env.example` |
| CI / statik denetim | `.github/workflows/` |
| Yapay zekâ asistanları için kurs becerileri | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->