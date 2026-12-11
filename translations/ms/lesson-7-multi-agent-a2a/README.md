# Pelajaran 7: Orkestrasi Berbilang Ejen & Ejen-ke-Ejen (A2A)

Oleh [Pelajaran 6](../lesson-6-toolbox/README.md) anda boleh membina alat terkawal dan ejen yang dihoskan.
Namun sistem sebenar jarang menggunakan **satu** ejen. Apabila skala bertambah, anda menggabungkan **banyak** ejen — sesetengahnya anda
miliki, sesetengahnya dimiliki oleh pasukan lain, dan sesetengahnya berjalan sepenuhnya dalam organisasi lain. Pelajaran ini membincangkan
cara ejen bekerjasama **antara satu sama lain**.

Anda telah melihat satu bentuk reka bentuk berbilang ejen dalam
[Pelajaran 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): corak **serahan**
, apabila ejen triage menghala permintaan kepada pakar **dalam satu proses**. Pelajaran ini bergerak
satu aras lebih tinggi — kepada **Ejen-ke-Ejen (A2A)**, protokol terbuka untuk ejen yang berjalan sebagai
**perkhidmatan rangkaian** dan saling memanggil merentasi sempadan proses, pasukan dan organisasi.

## Objektif Pembelajaran

Pada akhir pelajaran ini, anda akan dapat:

- Terangkan perbezaan antara **orkestrasi dalam proses** (serahan/aliran kerja) dengan
  **komunikasi Ejen-ke-Ejen (A2A)** serta memilih pendekatan yang sesuai.
- Huraikan blok binaan A2A: **Kad Ejen**, **kemahiran**, **tugas**, dan **penemuan**.
- **Dedahkan** ejen Microsoft Agent Framework sebagai perkhidmatan A2A dengan `A2AExecutor`.
- **Gunakan** ejen jauh sebagai rakan setara rangkaian dengan `A2AAgent`.
- Terapkan pertimbangan perusahaan pada A2A: **keselamatan, identiti, tadbir urus, kebolehcerapan dan kos**.

---

## Prasyarat

1. Selesaikan [Pelajaran 2](../lesson-2-agent-development/README.md) (pembangunan & orkestrasi ejen).
2. Untuk **pelayan**, satu **projek Microsoft Foundry** dengan `gpt-5-codex` deployment dan
   **Azure CLI** yang disahkan dengan `az login`. Klien setempat tidak memerlukan kelayakan Azure.
3. **Python 3.12+** dengan kebergantungan kursus dipasang (`python -m pip install -r requirements.txt`
   dari akar repositori). `agent-framework-a2a` **Penyesuai** ialah prat keluaran; sampel menggunakan
   SDK Python A2A 1.x berserta tambahan `http-server` dan Uvicorn untuk menyediakan HTTP.
4. Tetapkan `FOUNDRY_PROJECT_ENDPOINT` di akar `.env`. Jika deployment pengekodan anda mempunyai nama
   tersuai, tetapkan `FOUNDRY_CODING_MODEL` kepada nama itu; nilai lalainya ialah `gpt-5-codex`.

---

## 1. Dua cara ejen bekerjasama

Tiada satu corak "berbilang ejen" yang sesuai untuk semua keadaan. Pilih corak yang sepadan dengan **sempadan**:

| Corak | Tempat ejen berjalan | Cara ejen bersambung | Gunakan apabila |
|---------|------------------|------------------|----------|
| **Aliran kerja / serahan** (Pelajaran 2) | Satu proses, satu pangkalan kod | Graf dalam memori (`HandoffBuilder`, `WorkflowBuilder`) | Anda memiliki semua ejen dan menggunakan semuanya bersama-sama. |
| **Ejen-ke-Ejen (A2A)** (pelajaran ini) | Perkhidmatan berasingan, kitar hayat berasingan | Protokol **A2A terbuka** melalui HTTP, ditemui melalui **Kad Ejen** | Ejen dimiliki oleh pasukan yang berbeza/atau organisasi, diskalakan secara berasingan atau ditulis menggunakan rangka kerja yang berbeza. |

Serahan berkaitan dengan **penghalaan dalam aplikasi**. A2A pula berkaitan dengan **penggabungan ejen sebagai
perkhidmatan bebas** — padanan ejen bagi peralihan daripada panggilan fungsi kepada perkhidmatan mikro.

Orkestrasi berbilang ejen tersuai dan rakan setara A2A rangkaian yang anda bina di sini sesuai dengan laluan
**ejen dihoskan** dalam Foundry; ejen **enjin tersuai** Microsoft 365 Copilot juga menyokong
senario ejen-ke-ejen.
Harness Microsoft Copilot **(pratonton)** dalam Foundry boleh mendelegasikan tugas kepada subejen terbina dalam, tetapi
sempadan itu tidak sama dengan rakan setara A2A rangkaian yang digunakan secara bebas.
Alat A2A [terurus Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
ialah cara berasingan untuk **memanggil** ejen jauh: `a2a` untuk protokol 1.0 tersedia secara umum;
`a2a_preview` untuk protokol 0.3 masih dalam pratonton. Di sini anda menjalankan **pelayan dan klien sendiri**;
kedua-duanya tidak digunakan oleh sampel.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **Ia boleh digabungkan.** Orkestrator yang anda bina dengan `HandoffBuilder` boleh mempunyai **ejen A2A jauh**
> sebagai peserta — penghalaan dalam proses kepada perkhidmatan yang boleh berjalan di mana-mana.

---

## 2. Blok binaan A2A

A2A ialah **protokol terbuka** (yang tidak khusus kepada Microsoft), jadi ejen A2A boleh digunakan oleh Microsoft
Agent Framework, LangGraph, kod tersuai atau tindanan syarikat lain. Empat konsep penting:

- **Kad Ejen** — dokumen JSON ringkas yang diterbitkan di
  `/.well-known/agent-card.json`, yang mengiklankan **nama, perihalan, URL, versi,
  kemahiran dan keupayaan ejen**. Inilah cara klien **menemui** keupayaan ejen jauh.
- **Kemahiran** — perkara yang dinyatakan boleh dilakukan oleh ejen (`id`, `name`, `description`, `tags`,
  `examples`). Klien (dan model) menggunakannya untuk menentukan sama ada ejen patut dipanggil.
- **Tugas** — perkhidmatan boleh memulangkan mesej secara langsung atau menjejak permintaan sebagai **tugas** (dihantar →
  sedang berjalan → selesai/gagal). Pelayan ini menjejak tugas dalam memori dan menerbitkan
  teks yang distrim sebagai **artifak**: iaitu output yang dibaca klien daripada tugas yang selesai.
- **Penemuan** — klien yang hanya diberikan URL boleh mendapatkan Kad Ejen dan mengetahui cara memanggil ejen.

---

## 3. Dedahkan ejen sebagai perkhidmatan A2A — `a2a_server.py`

Bahagian **Bina/sajikan** membalut pembantu pengekodan dengan `A2AExecutor`. Dalam
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` Kad Ejennya melakukan dua perkara. Pertama, Kad Ejen itu
mengisytiharkan `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: klien
mengetahui lokasi untuk menghantar mesej dan cara mengekodkannya. Kedua, pelayan memasang dua laluan:

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

Perhatikan bahawa kod ejen **tidak berubah** — `A2AExecutor` menyesuaikan ejen sedia ada anda kepada protokol ini.
Kod sampel `FoundryTextExecutor` mengekalkan satu perincian strim Responses:
petikan teks akhir **menggantikan** serpihan yang distrim dan bukannya menambahkan jawapan itu sekali lagi.
Kad Ejen menjadikannya **boleh ditemui** oleh mana-mana klien A2A.

---

## 4. Gunakan ejen jauh — `a2a_client.py`

Bahagian **Gunakan** bersambung kepada ejen jauh **melalui URL**, mendapatkan Kad Ejennya dan memanggilnya
sama seperti ejen setempat. Lihat [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

Di sini `url` ialah URL asas pelayan dipercayai. Jika hanya `url` diberikan kepada `A2AAgent` , sistem akan membina
kad minimum dan bukannya mendapatkan kad yang diterbitkan.

Itulah tujuan A2A: dari sudut pemanggil, ejen jauh berkelakuan seperti mana-mana
`agent_framework` ejen lain, jadi anda boleh memasukkannya ke dalam aliran kerja atau menyerahkan tugas kepadanya — walaupun ejen itu berjalan
dalam proses lain, pada mesin lain dan dimiliki oleh pasukan lain.

### Jalankan dari awal hingga akhir

Jalankan perintah ini dari **akar repositori**, dengan persekitaran kursus pada kedua-dua terminal.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Anda akan melihat respons pembantu pengekodan diterima melalui protokol A2A. Buka
`http://localhost:9000/.well-known/agent-card.json` dalam pelayar untuk melihat Kad Ejen yang diterbitkan.
Jika port 9000 sedang digunakan, ubah kedua-dua `A2A_PORT` dan `A2A_SERVER_URL` dalam `.env`. Kekalkan `A2A_HOST`
pada gelung balik: demo ini **tidak mempunyai pengesahan**. Hentikan pelayan dengan Ctrl+C.

**Tanpa Azure:** jalankan `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Ujian A2A
memulakan pelayan pada port gelung balik yang tersedia, menemui Kad Ejen dan menghantar permintaan
JSON-RPC sebenar melalui `A2AAgent`. Ejen deterministik menggantikan ejen yang hanya disokong model.

---

## 5. Pertimbangan perusahaan

Menjadikan ejen sebagai perkhidmatan rangkaian memperkenalkan pertimbangan yang sama seperti dalam mana-mana sistem teragih —
serta beberapa pertimbangan khusus AI:

- **Identiti & pengesahan.** Medan Kad Ejen `security_schemes` dan `security_requirements`
  **menerangkan**, tetapi tidak menguatkuasakan pengesahan. Sebelum penggunaan, kuatkuasakan pengesahan dan
  benarkan ID tugas dan konteks setiap pemanggil. Klien boleh melampirkan kelayakan dengan
  `auth_interceptor`; gunakan HTTPS dan URL ejen yang dipercayai untuk rakan setara rangkaian.
- **Tadbir urus.** Gabungkan A2A dengan [Toolbox Pelajaran 6](../lesson-6-toolbox/README.md): ejen jauh
  boleh diterbitkan sebagai **alat A2A** dalam toolbox terkawal supaya RBAC, suntikan kelayakan
  dan dasar pagar perlindungan boleh digunakan secara berpusat.
- **Kebolehcerapan.** Permintaan kini merentasi sempadan proses, jadi teruskan penjejakan merentas panggilan.
  Dayakan [Kebolehcerapan Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) pada **kedua-dua** pengatur
  dan setiap ejen jauh supaya anda memperoleh satu jejak hujung ke hujung.
- **Pew版本an.** Kad Ejen mempunyai `version`. Anggap ia seperti API: perubahan tambahan adalah selamat;
  perubahan yang memecahkan kontrak kemahiran memerlukan versi baharu dan tempoh migrasi untuk pengguna.
- **Kebolehpercayaan.** Ejen jauh boleh gagal secara berasingan. Tetapkan tamat masa (`A2AAgent(timeout=...)`) dan
  tangani kegagalan separa. `InMemoryTaskStore` kehilangan tugas apabila dimulakan semula; replika produksi memerlukan
  stor bersama yang tahan lama dengan pemeriksaan pemilikan.
- **Kos.** Ejen jauh boleh membuat sifar, satu atau beberapa panggilan model. Pengembangan kepada berbilang ejen boleh meningkatkan perbelanjaan
  token; utamakan penghalaan kepada **satu** ejen yang sesuai berbanding menyiarkan permintaan kepada ramai ejen.

Untuk ejen yang patut berjalan kemudian mengikut jadual atau peristiwa dan bukannya memanggil rakan setara serta-merta, lihat
[Pelajaran 10: rutin](../lesson-10-routines/README.md) (pratonton).

---

## Latihan amali

1. **Tambah perkhidmatan kedua.** Salin `a2a_server.py` untuk mendedahkan ejen **carian pekerja** pada port
   9001 dengan Kad Ejen dan kemahirannya sendiri. Jalankan kedua-duanya dan minta klien memanggil setiap satu.
2. **Orkestrasi rakan setara jauh.** Bina penghala kecil `HandoffBuilder` (atau penghala biasa) yang pesertanya
   merangkumi dua `A2AAgent`ejen yang menunjuk kepada dua perkhidmatan anda. Halakan pertanyaan kepada ejen yang betul.
3. **Lindunginya.** Tambah `auth_interceptor` pada klien dan wajibkan token pembawa pada pelayan.
   Apakah yang gagal jika token tiada? Di manakah token patut disimpan dalam produksi?
4. **Serahan berbanding A2A.** Tulis dua perenggan ringkas: bilakah anda akan mengekalkan
   serahan dalam proses Pelajaran 2, dan bilakah kerumitan tambahan A2A wajar? Berikan contoh konkrit bagi setiap satu.

---

## Sumber

- [Hos sendiri ejen A2A — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Keupayaan aliran kerja dan orkestrasi berbilang ejen — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Spesifikasi protokol A2A](https://a2a-protocol.org/)
- [SDK Python A2A (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Sambung ke titik akhir A2A daripada Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Gambaran keseluruhan Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Ejen gesaan dalam Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gunakan harness Microsoft Copilot dengan ejen gesaan (pratonton)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman harness Microsoft Copilot dan daya tahan ejen dihoskan](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Ejen berkuasa harness Microsoft Copilot dalam Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Bandingkan ejen deklaratif dan ejen enjin tersuai untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasi Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Sambung kepada ejen A2A jauh dengan Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Sebelumnya:** [Pelajaran 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->