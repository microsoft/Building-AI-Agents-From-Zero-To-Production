# Pelajaran 7: Orkestrasi Berbilang Ejen & Ejen-ke-Ejen (A2A)

Oleh [Pelajaran 6](../lesson-6-toolbox/README.md) anda boleh membina alat terkawal dan ejen yang dihoskan.
Tetapi sistem sebenar jarang menggunakan **satu** ejen. Apabila anda membuat skala, anda menggabungkan **banyak** ejen — sesetengahnya anda
miliki, sesetengahnya dimiliki oleh pasukan lain, dan sesetengahnya beroperasi dalam organisasi lain sepenuhnya. Pelajaran ini tentang
cara ejen bekerjasama **bersama-sama**.

Anda telah menemui satu bentuk reka bentuk berbilang ejen dalam
[Pelajaran 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): iaitu corak **serah tugas**
, yang mana ejen triage menghalakan kepada pakar **dalam satu proses**. Pelajaran ini naik
satu aras — kepada **Ejen-ke-Ejen (A2A)**, protokol terbuka untuk ejen yang beroperasi sebagai
**perkhidmatan berangkaian** dan saling memanggil merentasi sempadan proses, pasukan dan organisasi.

## Objektif Pembelajaran

Pada akhir pelajaran ini, anda akan dapat:

- Terangkan perbezaan antara **orkestrasi dalam proses** (serah tugas/aliran kerja) dan
  **komunikasi Ejen-ke-Ejen (A2A)** , dan memilih yang sesuai.
- Huraikan blok binaan A2A: **Kad Ejen**, **kemahiran**, **tugasan**, dan **penemuan**.
- **Dedahkan** ejen Microsoft Agent Framework sebagai perkhidmatan A2A menggunakan `A2AExecutor`.
- **Gunakan** ejen jauh sebagai rakan setara berangkaian menggunakan `A2AAgent`.
- Gunakan **keselamatan, identiti, tadbir urus, kebolehcerapan dan kos**.

---

## Prasyarat

1. Selesaikan [Pelajaran 2](../lesson-2-agent-development/README.md) (pembangunan & orkestrasi ejen).
2. Untuk **pelayan**, satu **projek Microsoft Foundry** dengan `gpt-5-codex` pelaksanaan, dan
   **Azure CLI** disahkan dengan `az login`. Klien setempat tidak memerlukan kelayakan Azure.
3. **Python 3.12+** dengan kebergantungan kursus dipasang (`python -m pip install -r requirements.txt`
   dari akar repositori). Penyesuai `agent-framework-a2a` **penyesuai** adalah pralancaran; contoh menggunakan
   SDK Python A2A 1.x `http-server` tambahan serta Uvicorn untuk menyediakan HTTP.
4. Tetapkan `FOUNDRY_PROJECT_ENDPOINT` dalam akar `.env`. Jika pelaksanaan pengekodan anda mempunyai
   nama tersuai, tetapkan `FOUNDRY_CODING_MODEL` kepada nama itu; lalai ialah `gpt-5-codex`.

---

## 1. Dua cara ejen bekerjasama

Tiada satu corak "berbilang ejen" yang tunggal. Pilih yang sepadan dengan **sempadan anda**:

| Corak | Tempat ejen beroperasi | Cara ejen bersambung | Gunakan apabila |
|---------|------------------|------------------|----------|
| **Serah tugas / Aliran kerja** (Pelajaran 2) | Satu proses, satu pangkalan kod | Graf dalam memori (`HandoffBuilder`, `WorkflowBuilder`) | Anda memiliki semua ejen dan melaksanakannya bersama-sama. |
| **Ejen-ke-Ejen (A2A)** (pelajaran ini) | Perkhidmatan berasingan, kitar hayat berasingan | Protokol **A2A terbuka** melalui HTTP, ditemui melalui **Kad Ejen** | Ejen dimiliki oleh pasukan berbeza/atau organisasi, diskalakan secara bebas, atau ditulis menggunakan rangka kerja berbeza. |

Serah tugas berkaitan dengan **penghalaan dalam aplikasi**. A2A pula berkaitan dengan **penggabungan ejen sebagai
perkhidmatan bebas** — setara ejen dengan peralihan daripada panggilan fungsi kepada perkhidmatan mikro.

Orkestrasi berbilang ejen tersuai dan rakan A2A berangkaian yang anda bina di sini sesuai dengan laluan
**ejen dihoskan** dalam Foundry; ejen Microsoft 365 Copilot **ejen enjin tersuai** turut menyokong
senario ejen-ke-ejen.
Harness Microsoft Copilot **(pratonton)** dalam Foundry boleh menyerahkan tugas kepada subejen terbina dalam, tetapi
itu bukan sempadan yang sama seperti rakan A2A berangkaian yang dilaksanakan secara berasingan.
Foundry [alat A2A terurus](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
ialah cara berasingan untuk **memanggil** ejen jauh: `a2a` untuk protokol 1.0 tersedia secara umum;
`a2a_preview` untuk protokol 0.3 masih dalam pratonton. Di sini anda menjalankan **pelayan dan klien sendiri**;
kedua-duanya tidak dilaksanakan oleh sampel.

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

> **Mereka boleh digabungkan.** Orkestrator yang anda bina dengan `HandoffBuilder` boleh mempunyai **ejen A2A jauh**
> sebagai peserta — penghalaan dalam proses kepada perkhidmatan yang beroperasi di mana-mana.

---

## 2. Blok binaan A2A

A2A ialah **protokol terbuka** (bukan khusus Microsoft), jadi ejen A2A boleh digunakan oleh Microsoft
Agent Framework, LangGraph, kod tersuai atau timbunan syarikat lain. Empat konsep penting:

- **Kad Ejen** — dokumen JSON kecil yang diterbitkan di
  `/.well-known/agent-card.json`, yang mengiklankan **nama, perihalan, URL, versi,
  kemahiran dan keupayaan**. Inilah cara klien **menemui** perkara yang boleh dilakukan oleh ejen jauh.
- **Kemahiran** — perkara yang diisytiharkan boleh dilakukan oleh ejen (`id`, `name`, `description`, `tags`,
  `examples`). Klien (dan model) menggunakannya untuk menentukan sama ada hendak memanggil ejen itu.
- **Tugasan** — perkhidmatan boleh memulangkan mesej secara langsung atau menjejaki permintaan sebagai **tugasan** (dihantar →
  sedang diproses → selesai/gagal). Pelayan ini menjejaki tugasan dalam memori dan menerbitkan
  teks strimnya sebagai **artifak**: output yang dibaca oleh klien daripada tugasan yang selesai.
- **Penemuan** — klien yang hanya diberikan URL mengambil Kad Ejen dan mengetahui cara memanggil ejen itu.

---

## 3. Dedahkan ejen sebagai perkhidmatan A2A — `a2a_server.py`

Bahagian **bina/sediakan** membungkus pembantu pengekodan dengan `A2AExecutor`. Dalam
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` melakukan dua perkara. Pertama, Kad Ejennya
mengisytiharkan `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: klien
mengetahui tempat untuk menghantar mesej dan cara mengekodkannya. Kedua, pelayan memasang dua laluan:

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

Perhatikan bahawa kod ejen **tidak berubah** — `A2AExecutor` menyesuaikan ejen sedia ada anda kepada protokol.
Contoh `FoundryTextExecutor` mengekalkan satu butiran strim Responses: snapshot
teks akhir **menggantikan** serpihan strim dan bukannya menambahkan jawapan sekali lagi.
Kad Ejen menjadikannya **boleh ditemukan** oleh mana-mana klien A2A.

---

## 4. Gunakan ejen jauh — `a2a_client.py`

Bahagian **guna** bersambung kepada ejen jauh **melalui URL**, mengambil Kad Ejennya dan memanggilnya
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

Di sini `url` ialah URL asas pelayan dipercayai. Hanya memberikan `url` kepada `A2AAgent` akan membina
kad minimum dan bukannya mengambil kad yang diterbitkan.

Itulah tujuan utama A2A: dari sisi pemanggil, ejen jauh berkelakuan seperti ejen lain
`agent_framework` , jadi anda boleh memasukkannya ke dalam aliran kerja atau menyerahkan tugas kepadanya — walaupun ia beroperasi
dalam proses lain, pada mesin lain, dan dimiliki oleh pasukan lain.

### Jalankannya dari awal hingga akhir

Jalankan arahan ini dari **akar repositori**, menggunakan persekitaran kursus dalam kedua-dua terminal.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Anda akan melihat respons pembantu pengekodan tiba melalui protokol A2A. Buka
`http://localhost:9000/.well-known/agent-card.json` dalam pelayar untuk melihat Kad Ejen yang diterbitkan.
Jika port 9000 sedang digunakan, tukar kedua-dua `A2A_PORT` dan `A2A_SERVER_URL` dalam `.env`. Kekalkan `A2A_HOST`
pada gelung balik: demo ini tidak mempunyai **pengesahan**. Hentikan pelayan dengan Ctrl+C.

**Tanpa Azure:** jalankan `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Ujian A2A
memulakan pelayan pada port gelung balik yang tersedia, menemui Kad Ejen dan menghantar permintaan
JSON-RPC sebenar melalui `A2AAgent`. Ejen deterministik menggantikan hanya ejen yang disokong model.

---

## 5. Pertimbangan perusahaan

Menjadikan ejen sebagai perkhidmatan berangkaian memperkenalkan pertimbangan yang sama seperti mana-mana sistem teragih —
serta beberapa perkara khusus AI:

- **Identiti & pengesahan.** Kad Ejen `security_schemes` dan `security_requirements`
  **menerangkan**, tetapi tidak menguatkuasakan pengesahan. Sebelum pelaksanaan, kuatkuasakan pengesahan dan
  benarkan setiap ID tugasan dan konteks pemanggil. Klien boleh melampirkan kelayakan dengan
  `auth_interceptor`; gunakan HTTPS dan URL ejen yang dipercayai untuk rakan berangkaian.
- **Tadbir urus.** Gabungkan A2A dengan [Toolbox Pelajaran 6](../lesson-6-toolbox/README.md): ejen jauh
  boleh diterbitkan sebagai **alat A2A** di dalam toolbox terkawal supaya RBAC, suntikan kelayakan,
  dan dasar pagar kawalan digunakan secara berpusat.
- **Kebolehcerapan.** Permintaan kini merentasi sempadan proses, jadi sebarkan penjejakan merentasi panggilan.
  Dayakan [Kebolehcerapan Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) pada **kedua-dua** pada
  orkestrator dan setiap ejen jauh supaya anda mendapat satu jejak hujung ke hujung.
- **Pemversian.** Kad Ejen mempunyai `version`. Anggapnya seperti API: perubahan tambahan adalah selamat;
  perubahan yang memecahkan kontrak kemahiran memerlukan versi baharu dan tempoh migrasi untuk pengguna.
- **Kebolehpercayaan.** Ejen jauh boleh gagal secara berasingan. Tetapkan tamat masa (`A2AAgent(timeout=...)`) dan
  kendalikan kegagalan separa. `InMemoryTaskStore` kehilangan tugasan apabila dimulakan semula; replika produksi memerlukan
  storan bersama yang tahan lama dengan pemeriksaan pemilikan.
- **Kos.** Ejen jauh boleh membuat sifar, satu atau beberapa panggilan model. Pengembangan cabang boleh menggandakan penggunaan token
  ; utamakan penghalaan kepada **satu** ejen yang sesuai daripada menyiarkan kepada ramai ejen.

Untuk ejen yang sepatutnya berjalan kemudian mengikut jadual atau peristiwa dan bukannya memanggil rakan dengan serta-merta, lihat
[Pelajaran 10: rutin](../lesson-10-routines/README.md) (pratonton).

---

## Latihan amali

1. **Tambah perkhidmatan kedua.** Salin `a2a_server.py` untuk mendedahkan ejen **carian-pekerja** pada port
   9001 dengan Kad Ejen dan kemahirannya sendiri. Jalankan kedua-duanya dan minta klien memanggil setiap satu.
2. **Orkestrasikan rakan jauh.** Bina `HandoffBuilder` (penghala biasa) yang pesertanya
   merangkumi dua `A2AAgent`yang menunjuk kepada dua perkhidmatan anda. Halakan pertanyaan kepada perkhidmatan yang betul.
3. **Lindunginya.** Tambah `auth_interceptor` kepada klien dan wajibkan token pembawa pada pelayan.
   Apakah yang rosak jika token tiada? Di manakah anda akan menyimpan token itu dalam produksi?
4. **Serah tugas berbanding A2A.** Tulis dua perenggan pendek: bilakah anda akan kekalkan serah tugas dalam proses daripada Pelajaran 2
   dan bilakah kerumitan tambahan A2A wajar? Berikan contoh konkrit bagi setiap satu.

---

## Sumber

- [Ejen A2A hos sendiri — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Keupayaan aliran kerja dan orkestrasi berbilang ejen — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Spesifikasi protokol A2A](https://a2a-protocol.org/)
- [SDK Python A2A (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Bersambung ke titik akhir A2A daripada Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Gambaran keseluruhan Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Ejen gesaan dalam Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gunakan harness Microsoft Copilot dengan ejen gesaan (pratonton)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman harness Microsoft Copilot dan daya tahan ejen dihoskan](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Ejen berkuasa harness Microsoft Copilot dalam Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Bandingkan ejen deklaratif dan ejen enjin tersuai untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasi Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Bersambung ke ejen A2A jauh dengan Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Sebelumnya:** [Pelajaran 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->