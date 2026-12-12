# Pelajaran 9: Optimalkan agen Anda dengan Agent Optimizer (pratinjau)

Dalam [Pelajaran 3](../lesson-3-agent-evals/README.md) Anda mengukur agen. Sekarang biarkan Microsoft
Foundry **meningkatkannya untuk Anda**. Fitur **pengoptimal agen** menjalankan agen Anda pada kumpulan pengujian kecil,
menilai jawabannya, mengusulkan konfigurasi yang lebih baik, menilai konfigurasi tersebut, lalu memberi tahu Anda konfigurasi mana yang menang.
Anda meninjau pemenangnya, menerapkannya, lalu melakukan deployment ulang.

> **Pratinjau.** Pengoptimal agen dan perintah `azd ai agent optimize` tersedia dalam **pratinjau**
> (Microsoft Learn diperiksa pada 10 Desember 2026). Artinya bagi Anda: perintah, bendera, dan output dapat
> berubah antar-rilis, dan
> [Ketentuan Penggunaan Tambahan untuk Pratinjau Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> berlaku, dan langganan Anda mungkin perlu diizinkan untuk menggunakannya (Learn mencantumkan HTTP 400 pada
> `optimize` sebagai "langganan tidak ada dalam daftar izin"). Tetapkan versi alat Anda dan baca ulang
> `azd ai agent optimize --help` sebelum mengandalkan sebuah bendera. Setiap proses **memanggil model Anda dan
> agen**, sehingga menimbulkan biaya.

> **Yang divalidasi di repositori ini.** Dijalankan secara langsung pada 10 Desember 2026 dengan `azd` 1.40.2 dan
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (bendera langsung, `gpt-5.1` untuk kedua
> model, 2 kandidat), `status`, `status --candidate`, `list`, `download`, `apply`, serta
> redeploy lalu invoke pemenang, dan perintah pembersihan (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Belum diverifikasi secara langsung:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, serta `cancel` pada pekerjaan yang sedang berjalan
> (cancel pada pekerjaan yang sudah selesai mengembalikan kesalahan). Pengujian offline memeriksa perintah, bendera, dan file contoh.

## Tujuan pembelajaran

Di akhir pelajaran ini, Anda akan mampu:

- Menjelaskan perubahan yang dilakukan pengoptimal agen (instruksi, deskripsi alat, model) dan hal-hal yang
  tidak pernah diubah (kode, logika alat, tipe parameter Anda).
- Menyiapkan agen yang di-host **agar siap dioptimalkan** dengan `load_config()` serta folder `.agent_configs/baseline/` .
- Menulis set data evaluasi kecil dengan kriteria tingkat tugas dan menjalankan alurnya: baseline, set data,
  evaluator, sasaran, kandidat, status, terapkan atau deploy, unduh, batalkan, dan daftar.
- Membaca tabel hasil dan menentukan apakah peningkatan skor benar-benar nyata.
- Memilih antara **mengoptimalkan**, **mengedit instruksi sendiri** dan **menjalankan evaluasi Pelajaran 3**.

---

## Prasyarat

1. [Pelajaran 3](../lesson-3-agent-evals/README.md) (evaluasi) dan
   [Pelajaran 4](../lesson-4-agentdeployment/README.md) (Anda melakukan deployment agen yang di-host dari kode sumber).
2. Proyek Microsoft Foundry di wilayah tempat
   [agen yang di-host tersedia](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Pengoptimalan agen yang di-host tersedia di semua tempat yang menyediakan agen yang di-host, kecuali Norway East.
3. Peran: **Foundry User** pada proyek (untuk melakukan deployment, invoke, dan menjalankan pengoptimalan). Membuat
   proyek atau deployment model memerlukan lebih banyak izin: (Owner, atau Contributor ditambah peran penetapan peran).
4. Sebuah **`gpt-5.1` deployment** di proyek. Pelajaran ini menggunakannya untuk agen, *model evaluasi*
   (menilai jawaban) dan *model pengoptimalan* (menulis kandidat). Gunakan `gpt-5.1` untuk ketiganya.
   Periksa [jadwal penghentian model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   sebelum Anda merencanakan penggunaan suatu model.
5. Alat: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** dan ekstensi
   **`azure.ai.agents` 1.3.1** ekstensi (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Biaya.** Satu proses dengan 8 tugas, 1 evaluator, dan 2 kandidat mengevaluasi agen pada
   (1 baseline + 2 kandidat) x 8 baris, dan penilai memberi skor pada setiap jawaban. Rumus perkiraan Learn
   tersedia di [Biaya pengoptimal agen dan penggunaan token](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Perkiraan maupun angka di portal bukan batas pengeluaran. Hapus semua yang Anda buat (lihat
   [Bersihkan](#clean-up)).

> **Utamakan keselamatan.** Selama proses berjalan, pengoptimal **benar-benar memanggil alat milik agen Anda**, dengan
> izin agen. Jangan pernah mengoptimalkan agen yang alatnya menulis, mengirim, atau menghapus apa pun di
> sistem nyata. Alat dalam pelajaran ini hanya membaca data fiktif di memori.

---

## 1. Fungsi pengoptimal (dan yang tidak dilakukannya)

Anda memberikan kepada pengoptimal sebuah **baseline** (konfigurasi yang dimuat agen Anda saat ini), sebuah **set data**
(tugas dengan pemeriksaan), **evaluator** (cara penilaian) dan sebuah **sasaran**. Kemudian pengoptimal menjalankan proses berulang:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Yang diubah | Yang tidak diubah |
| --- | --- |
| **Instruksi** (`instructions.md`) | Kode Python, framework, atau adapter hosting Anda |
| **Deskripsi alat** dan deskripsi parameter (`tools.json`) | Logika alat, tipe parameter, nilai default, dan kolom wajib |
| **Skill** (folder `skills/` , hanya untuk agen yang di-host; tidak digunakan dalam pelajaran ini) | Data, sumber pengetahuan, atau infrastruktur Anda |
| **Model** (hanya jika Anda memberinya deployment lain untuk ditelusuri `--target-model`) | Set data dan evaluator |

Agen Anda memanggil `load_config()` saat startup. Jika tidak ada proses yang aktif, agen mengembalikan baseline; selama
proses berlangsung, layanan mengarahkan *kode yang sama* ke kandidat, sehingga Anda tidak perlu mengedit kode untuk mencobanya.

### Jenis agen yang mana?

Gambaran umum Learn menyebutkan bahwa **agen prompt** dioptimalkan melalui portal Foundry (menggunakan tab **Optimize**
dan) sementara **agen yang di-host** dioptimalkan melalui Azure Developer CLI. Pelajaran ini menggunakan CLI, jadi sasarannya adalah
agen kecil **yang di-host**. Agen prompt tidak memerlukan perubahan kode, dan portal menampilkan perkiraan biaya
sebelum Anda mengirimkan permintaan. Karena itu, ada baiknya mencoba portal untuk agen prompt nanti
([Mulai cepat: Optimalkan agen prompt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Mengoptimalkan, mengedit sendiri, atau mengevaluasi?

| Situasi | Gunakan |
| --- | --- |
| Anda belum tahu apakah agen tersebut bagus | Evaluasi [Pelajaran 3](../lesson-3-agent-evals/README.md) terlebih dahulu. Mengoptimalkan tanpa baseline yang tepercaya akan membuang-buang uang. |
| Satu bug yang jelas (nada yang keliru, aturan yang hilang) | Edit sendiri instruksinya. Lebih cepat dan gratis. |
| Banyak kelemahan kecil di berbagai tugas, atau Anda ingin menguji beberapa penulisan ulang dan model secara adil | Pengoptimal: alat ini menguji setiap kandidat pada set data yang sama. |
| Kelemahannya ada pada kode alat, data, atau pengambilan informasi | Perbaiki kode atau data. Pengoptimal hanya mengubah hal yang dibaca model. |
| Skor agen sudah mendekati nilai tertinggi | Tidak ada yang perlu ditingkatkan: menurut Learn, peningkatan di bawah 0.03 adalah "noise". |

---

## 2. Contoh: agen orientasi yang sengaja dibuat lemah

`onboarding-agent/` adalah agen kecil yang di-host untuk perusahaan fiktif (Contoso). Agen ini memiliki tiga
alat hanya-baca (untuk mencari kolega, mencari jalur pembelajaran, dan mendapatkan daftar periksa). Baseline-nya lemah dalam hal
tujuan, sehingga pengoptimal memiliki sesuatu untuk diperbaiki:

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

`main.py` adalah keseluruhan integrasinya:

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

Karena instruksi baseline mengatakan "sepuluh kata atau kurang", agen tidak dapat mencantumkan daftar periksa atau
mengembalikan kode yang berfungsi, sehingga kelengkapan terhadap setiap `ground_truth` tugas rendah. Inilah kesenjangan yang diperbaiki pengoptimal.

### Set data

Set data adalah **JSONL**: satu tugas per baris dengan `name`yang unik, sebuah `query`, dan
`criteria` (opsional tingkat tugas yang masing-masing berupa `name` serta kriteria spesifik yang dapat diuji `instruction`). Evaluator yang Anda pilih dijalankan pada setiap
tugas; kriterianya menambahkan pemeriksaan per tugas.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Batasi menjadi 3 hingga 10 tugas saat belajar. Sertakan kasus tepi (topik yang tidak dikenal,
permintaan di luar cakupan), karena di situlah instruksi yang lemah akan gagal.

---

## 3. Praktik langsung

Jalankan semuanya dari `lesson-9-agent-optimizer`. Gunakan nama agen yang **baru dan unik**. Agen Foundry
harus memiliki nama unik dalam sebuah proyek, jadi penggunaan ulang nama akan membuat versi baru dari agen tersebut.

### Langkah 1. Buat proyek azd dan deploy baseline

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

*Hasil pengamatan: jawaban baseline singkat, sepuluh kata atau kurang.*

> Jika `init` menyatakan Anda belum masuk atau mencoba mengkloning templat dari GitHub, jalankan perintah di dalam
> repositori git (hasil kloning kursus ini) lalu coba lagi; dengan `--debug` perintah tersebut berhasil bagi kami ketika
> pemanggilan biasa tidak berhasil. Ini adalah masalah masuk yang tidak konsisten di lingkungan kami, bukan perilaku yang terdokumentasi.

### Langkah 2. Jalankan pengoptimal

Bentuk paling sederhana meneruskan set data dan evaluator secara langsung. `builtin.task_adherence` menilai
apakah agen melakukan hal yang diminta; `builtin.response_completeness` membandingkan setiap jawaban dengan
kriteria pada baris `ground_truth`, yang menunjukkan bahwa baseline terlalu singkat.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Bendera | Arti |
| --- | --- |
| `--dataset` | File JSONL lokal, atau set data terdaftar seperti `name:version`. |
| `--evaluator` | Evaluator bawaan atau khusus. Ulangi bendera ini untuk menambahkan lebih banyak evaluator. |
| `--eval-model` | Model yang **menilai** jawaban. |
| `--optimize-model` | Model yang **menulis** kandidat (`gpt-5.1` dalam kursus ini). Wajib. |
| `--goal` | `improve_quality` (default) atau `reduce_cost`. |
| `--max-candidates` | Jumlah kandidat yang akan dibuat. Menurut Learn: 2 kandidat membutuhkan sekitar 5 hingga 10 menit; nilai default-nya 5. |
| `--target-model` | Deployment lain yang akan ditelusuri sebagai model penyajian. Gunakan bersama `--goal reduce_cost`. Model yang sama dengan model agen saat ini akan dihapus dari daftar. |
| `--no-wait` | Kirim permintaan dan kembalikan ID operasi tanpa menunggu. |

> `azd` 1.40.2 dengan `azure.ai.agents` 1.3.1 **menolak agen lama `eval.yaml`**. Jika
> catatan lama Anda menyebutkannya, buat evaluasi dengan `azd ai eval init` (lihat
> [Buat set data evaluasi dan evaluator](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> lalu teruskan `--eval <name>`, atau gunakan `--config` dengan file permintaan pengoptimalan.

### Langkah 3. Pantau proses

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Proses untuk 2 kandidat pada 8 tugas memerlukan sekitar 8 hingga 16 menit. Kandidat dapat menampilkan `-`
jika pencarian terhenti sebelum validasi selesai; proses tetap berhasil.

### Langkah 4. Tinjau kandidat

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Langkah 5. Terapkan pemenang, tinjau perbedaannya, lalu deploy ulang

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` menulis kandidat ke `.agent_configs/<candidate-id>/` dan `azd deploy` mengirimkannya.
`azd ai agent optimize deploy --candidate <candidate-id>` membuat versi langsung melalui
API tanpa menyentuh file Anda. Learn merekomendasikan `apply` lalu `deploy` untuk segala hal selain
pengujian singkat, karena perubahan tersebut kemudian dapat ditinjau dan disimpan dalam kontrol sumber.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Langkah 6. Bandingkan baseline dan hasil pengoptimalan

Invoke pertanyaan yang sama sekali lagi, lalu bandingkan dengan Langkah 1.

### Langkah 7. Kelola proses

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` hanya berfungsi saat pekerjaan berada dalam antrean atau sedang berlangsung. `download` mengambil file yang dinyatakan oleh kandidat
sebagai (misalnya laporan analisis jejak); dapatkan jalurnya dari
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Baca hasilnya

Proses nyata dari validasi (8 tugas, 2 evaluator, `--max-candidates 2`sekitar 16 menit):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Cara membacanya:

- Skornya merupakan gabungan dari 0.0 hingga 1.0. Learn menganggap peningkatan di bawah 0.03 sebagai noise. Peningkatan ini
  (+0.28) besar, tetapi didasarkan pada **8 tugas**, jadi anggap ini sebagai indikasi, bukan bukti.
- **Biaya per tugas** juga penting. Pemenangnya berbiaya sekitar 2,7 kali lebih tinggi per tugas daripada baseline.
- **Tinjau diff sebelum menerapkannya.** Instruksi pemenang bertambah dari satu baris menjadi sekitar 66
  serta nama dan jawaban yang dikutip dari dataset. Ini merupakan **overfitting pada set pengujian Anda**.
  Uji ulang agen yang diterapkan pada tugas yang tidak pernah dilihat optimizer (file yang ditahan, atau evaluasi Lesson 3
  evaluasi) sebelum merilisnya.
- Jika semua kandidat mendapat skor di bawah baseline, jangan terapkan. Itu hasil yang valid.
- Jika baseline sudah mendapat skor 1.0, proses berhenti lebih awal ("semua kandidat sudah mendapatkan
  skor sempurna"). Dua kali validasi menunjukkan hal ini: baseline yang sudah memenuhi penilaian
  tidak memberi optimizer apa pun untuk ditingkatkan, jadi buat dataset lebih sulit atau lewati pengoptimalan.

Temuan praktis dari validasi:

- `builtin.task_adherence` saja memberi baseline ringkas skor 1.0, karena agen memang mengikuti
  instruksinya sendiri. Menambahkan `builtin.response_completeness` ditambah `ground_truth` per baris adalah hal yang
  mengungkap kelemahannya. Pilih evaluator yang mengukur hal yang ingin Anda tingkatkan.
- Dalam hasil per tugas yang diunduh, alasan dari penilai tidak merujuk pada
  `criteria`tingkat tugas, jadi jangan hanya mengandalkan alasan tersebut; gunakan `ground_truth` dan evaluator.
- Kandidat yang hanya menggunakan alat mendapat skor lebih rendah daripada baseline dalam salah satu proses. Kandidat bisa saja lebih buruk.
- `apply` menulis `.agent_configs/<candidate>/`, sebuah `baseline_opt_<job>` folder cadangan, dan mengatur
  `OPTIMIZATION_CANDIDATE_ID` di bawah layanan `env` di `azure.yaml`, yang merupakan cara
  `load_config()` memilih kandidat setelah `azd deploy <service-name>`.
- CLI menulis ulang `metadata.yaml` menggunakan kunci `tool_file` (tunggal).
- `azd ai agent init` menulis endpoint proyek Anda ke dalam `azure.yaml`; jangan masukkan file itu ke kontrol sumber.

---

## Pembersihan

Proses optimizer meninggalkan sumber daya di proyek Anda. Hapus sumber daya tersebut setelah selesai:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Jalankan dari folder proyek azd. `<service-name>` adalah kunci di bawah `services:` di `azure.yaml`,
yang bisa berbeda dari agen yang diterapkan `name:`. azd menolak nama agen yang bukan sekaligus nama
layanan. Pertahankan `--force` setelah agen dipanggil: tanpa itu, layanan dapat menjawab
HTTP 409 karena sesi menghalangi penghapusan.

Agen bukan satu-satunya hal yang dibuat. Setiap tugas juga mendaftarkan sebuah **evaluasi**
(`agent_optimization_eval_...`), satu `opt-inline-...` **dataset**, dan satu `eval-data-<timestamp>`
dataset untuk setiap proses evaluasi. Dalam validasi pelajaran ini, tiga tugas menghasilkan 3 evaluasi dan
43 dataset (40 proses evaluasi). Perintah evaluasi berasal dari ekstensi `azure.ai.evaluations`
dan perintah dataset berasal dari ekstensi `azure.ai.dataset` terpisah. Keduanya berstatus
**Beta**, dan paket `microsoft.foundry` tidak menyertakan keduanya. Instal ekstensi tersebut, lalu hapus
sisa-sisanya dari folder proyek azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Menghapus evaluasi akan menghapus prosesnya, tetapi tidak datasetnya, jadi hapus keduanya. Awalan `eval-data-`
juga digunakan untuk dataset yang ditinggalkan oleh alur kerja `azd ai eval` lain, misalnya di
[Lesson 13](../lesson-13-agent-cicd/README.md), jadi buka dataset dan periksa baris serta waktu
pembuatannya sebelum menghapus berdasarkan awalan. Tidak ada perintah `optimize delete` di versi 1.3.1, jadi tugas tetap ada dalam
`optimize list` riwayat.

---

## Pemecahan masalah

| Gejala | Kemungkinan penyebab | Solusi |
| --- | --- | --- |
| `optimize` mengembalikan HTTP 400 | Langganan tidak diizinkan untuk pratinjau | Minta akses kepada kontak Microsoft Anda (Learn). |
| `legacy optimization/eval configuration is not supported` | Agen lama `eval.yaml` atau file `--config` dengan kunci tingkat teratas `agent` Gunakan flag, | atau `--eval`file permintaan pengoptimalan terkini. |
| `a dataset is required` / `at least one evaluator is required` | Tidak ada `--dataset` atau `--evaluator` | Berikan keduanya. |
| `optimization_model ... required` | Tidak ada `--optimize-model` | Berikan model yang `gpt-5.1` sudah diterapkan. |
| Tidak ada konfigurasi yang ditemukan saat mulai | `.agent_configs/baseline` belum diterapkan | Simpan folder di samping `main.py` dan jangan letakkan di `.agentignore`. |
| Tugas macet | Masalah layanan | `azd ai agent optimize cancel <operation-id>` lalu coba lagi. |
| HTTP 429 | Kuota model bersama | Tunggu dan coba lagi; gunakan lebih sedikit baris dan kandidat. |

---

## Sumber

- [Apa itu optimizer agen?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Siapkan agen Anda agar kompatibel dengan optimizer](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimalkan instruksi, keterampilan, alat, dan model agen](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Buat dataset evaluasi dan evaluator](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Biaya dan penggunaan token optimizer agen](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Panduan memulai cepat: Optimalkan agen yang dihosting](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Langkah berikutnya

- Kembali ke [Lesson 3: Evaluasi agen](../lesson-3-agent-evals/README.md) untuk membuat evaluator yang lebih andal.
- Lanjut ke [Lesson 12: Pemantauan produksi](../lesson-12-production-monitoring/README.md) untuk memantau agen yang dioptimalkan di produksi.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->