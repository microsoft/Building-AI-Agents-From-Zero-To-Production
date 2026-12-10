# Değişiklik Günlüğü

Şu konudaki dikkate değer tüm değişiklikler: **Sıfırdan Üretime Yapay Zekâ Ajanları Oluşturma** burada belgelenmiştir.

Biçim, şu kaynağı temel alır: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Bu kurs, sürümlendirilen bir yazılım paketi değil, sürekli gelişen bir müfredattır; bu nedenle girdiler, değişikliklerin yayımlandığı tarihe
göre gruplandırılır; anlamsal sürüm numaralarına göre değil.

## 13 Temmuz 2026

### Eklendi
- **Herkese açık paylaşım için depo düzeni** — aşağıdakilerle güçlendirildi: `.gitignore` özel bir
  Python / not defterleri / gizli bilgiler / işletim sistemi bölümü (ortam dosyası varyantları, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), tüm `*.env.example`
  izlenen dosyalar korunurken. Bu `CHANGELOG.md`günlük, bir `AGENTS.md` katkıda bulunanlar/ajan kılavuzu ve kurs beceri
  dosyaları eklendi.

### Değiştirildi
- Depo, herkese açık paylaşım için hazırlandı: yayımlanmış belgelerdeki kişisel ve canlı ortam tanımlayıcıları temizlendi
  (hesap, proje, kaynak grubu ve kimlik adları) ve dahili
  modernizasyon/boşluk analizi raporu depodan çıkarıldı; (öğrencilere yönelik özeti bu
  değişiklik günlüğünde yer alıyor).

## [2026 Foundry modernisation]

Kursu, aşağıdaki platformla uyumlu hâle getiren kapsamlı bir teknik, terminoloji ve müfredat yenilemesi:
**Microsoft Foundry 2026** platformu. Ayrıntılı bilgi için bkz. `MIGRATION-GUIDE.md` kod düzeyindeki geçiş ayrıntıları.

### Eklendi
- **Ders 5 – Üretim Ortamında Barındırılan Ajanlar** (`lesson-5-hosted-agents-production/`): Barındırılan Ajanlar ile
  Yetenek Ana Bilgisayarları, kendi Cosmos DB / Depolama / AI Search, bellek ve iş parçacığı kalıcılığı,
  Barındırılan MCP onay iş akışları ve yönetişim kontrol listesi.
- **Ders 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): araçları bir kez tanımlayıp merkezi olarak yönetin
  ve çalıştırılabilir bir tüketim örneği ekleyin (`toolbox_agent.py`) bir toolbox'a
  tek bir MCP uç noktası üzerinden erişen.
- **Ders 7 – Çoklu Ajan ve A2A** (`lesson-7-multi-agent-a2a/`): açık
  Ajanlar Arası (A2A) protokolü (`a2a_server.py`) üzerinden bir ajan sunun ve uzak bir ajanı eş düzeydeki bir ajan olarak kullanın
  (`a2a_client.py`). Uçtan uca canlı ortamda doğrulandı.
- **Görev Önerisi Ajanı** (`lesson-2-agent-development/task-recommendation-agent.py`):
  Ders 1 Senaryo 2'yi, araç olarak GitHub uzak MCP sunucusunu kullanarak uygular.
- **Vektör deposu kurulum betiği** (`setup_vector_store.py`): vektör deposunu oluşturur ve doldurur
  çalışan arama ajanının bağımlı olduğu (önceden başvurulmuş ancak eksik olan).
- **CI duman testi + statik denetim** (`.github/workflows/smoke-test-hosted-agent.yml`): bir `static` işi,
  `py_compile` ve markdown-link-check'i her PR ve/gönderiminde çalıştırır; bir `smoke` işi, AI Smoke Test
  eylemini dağıtılmış, barındırılan bir ajana karşı çalıştırır (OIDC, `workflow_dispatch`).
- **Önkoşullar ve kurulum yönergeleri** her derse ve kök README'ye eklendi
  (Python 3.12+, `az login`, model yönergeleri, maliyet ve temizleme).
- **Yeni öne çıkan belge**: `MIGRATION-GUIDE.md`.

### Değiştirildi
- **Yeniden markalama**: *Azure AI Foundry* → **Microsoft Foundry** kurs genelinde kullanıldı.
- **SDK geçişi** güncel Microsoft Agent Framework arayüzüne — örnekler artık şunları kullanıyor:
  `agent-framework` `1.2.0` ile `FoundryChatClient` ve **Responses API**, yerine
  önceki `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` kalıplar.
- **Sabitlenmiş bağımlılıklar**: `requirements.txt` artık aşağıdakileri sabitliyor: `agent-framework`, `agent-framework-foundry`
  ve yayımlama öncesi sürümleri sabitlemeden yüklemek yerine ilişkili paketleri kullanıyor; böylece örnekler yeniden üretilebilir hâle geliyor.
- **Ortam değişkenleri** şu öğeler genelinde uyumlu hâle getirildi: `deploy.py`, `agent.yaml`, `main.py` ve
  `.env.example` dosyaları.
- README mimari diyagramları ve ajan/senaryo kataloğu, yayımlanan kodu yansıtacak şekilde yeniden yazıldı.

### Düzeltildi
- Kök README'deki Ders 4 bağlantısı düzeltildi. (`lesson-4-agentdeployment`).
- Daha önce içeriği boş olan Ders 3 README'si yazıldı (değerlendirmeler + gözlemlenebilirlik).
- Kullanımdan kaldırılmış `asyncio.get_event_loop().run_until_complete` kalıbı,
  öğrenme önerisi ajanında yenisiyle değiştirildi.

### Kullanımdan kaldırıldı / Kaldırıldı
- Artık kullanılmayan **GPT-4o / GPT-4.1** modellerinin tüm kullanımları kaldırıldı. Sohbet ve değerlendirme örnekleri artık
  **gpt-5.1**; kodlama örnekleri ise **gpt-5-codex**.
- Şu bilgi belgelendi: **GitHub Models** kullanımdan kaldırılıyor (30 Temmuz 2026'da); kursta tüm modeller
  Microsoft Foundry üzerinden sunulur ve GitHub Models'e bağlı değildir.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Feragatname**:
Bu belge, AI çeviri hizmeti [Co-op Translator](https://github.com/Azure/co-op-translator) kullanılarak çevrilmiştir. Doğruluk için çaba sarf etsek de, otomatik çevirilerin hata veya yanlışlık içerebileceğini lütfen unutmayınız. Orijinal belge, kendi dilinde yetkili kaynak olarak kabul edilmelidir. Kritik bilgiler için profesyonel insan çevirisi önerilir. Bu çevirinin kullanımı sonucu ortaya çıkabilecek yanlış anlamalardan veya yanlış yorumlamalardan sorumlu değiliz.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->