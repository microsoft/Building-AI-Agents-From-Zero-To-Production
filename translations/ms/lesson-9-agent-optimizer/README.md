# Pelajaran 9: Optimumkan ejen anda dengan Agent Optimizer (pratonton)

Dalam [Pelajaran 3](../lesson-3-agent-evals/README.md) anda telah mengukur ejen. Kini anda membenarkan Microsoft
Foundry **memperbaiknya untuk anda**. Ejen **pengoptimum** menjalankan ejen anda terhadap set ujian kecil,
memberikan skor pada jawapan, mencadangkan konfigurasi yang lebih baik, memberikan skor kepada konfigurasi itu juga, dan memberitahu anda konfigurasi yang menang.
Anda menyemak konfigurasi yang menang, menggunakannya dan melaksanakan semula.

> **Pratonton.** Ejen optimizer dan perintah `azd ai agent optimize` tersedia dalam **pratonton**
> (Microsoft Learn disemak pada 10 Disember 2026). Bagi anda, ini bermakna: perintah, bendera dan output boleh
> berubah antara keluaran;
> [Terma Penggunaan Tambahan untuk Pratonton Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> terpakai, dan langganan anda mungkin perlu dibenarkan untuk menggunakannya (Learn menyenaraikan ralat HTTP 400 pada
> `optimize` sebagai "langganan tiada dalam senarai yang dibenarkan"). Kunci versi alat anda dan baca semula
> `azd ai agent optimize --help` sebelum bergantung pada sesuatu bendera. Setiap pelaksanaan **memanggil model anda dan
> ejen anda**, jadi caj akan dikenakan.

> **Perkara yang disahkan dalam repositori ini.** Dijalankan secara langsung pada 10 Disember 2026 dengan `azd` 1.40.2 dan
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (bendera langsung, `gpt-5.1` untuk kedua-dua
> model, 2 calon), `status`, `status --candidate`, `list`, `download`, `apply`,
> deploy semula serta invoke calon yang menang, dan perintah pembersihan (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Tidak disahkan secara langsung:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, dan `cancel` pada tugas yang sedang berjalan
> (cancel pada tugas yang telah selesai mengembalikan ralat). Ujian luar talian menyemak perintah, bendera dan fail contoh.

## Objektif pembelajaran

Pada akhir pelajaran ini, anda akan dapat:

- Menerangkan perkara yang diubah oleh ejen optimizer (arahan, perihalan alat, model) dan perkara yang
  tidak pernah diubahnya (kod anda, logik alat, jenis parameter).
- Menyediakan ejen hos **untuk optimizer** dengan `load_config()` dan folder `.agent_configs/baseline/` .
- Menulis set data penilaian ringkas dengan kriteria pada peringkat tugas dan menjalankan gelung: garis dasar, set data,
  penilai, matlamat, calon, status, gunakan atau deploy, muat turun, batalkan dan senaraikan.
- Membaca jadual keputusan dan menentukan sama ada peningkatan skor itu benar.
- Memilih antara **pengoptimuman**, **mengedit arahan sendiri** dan **menjalankan penilaian Pelajaran 3**.

---

## Prasyarat

1. [Pelajaran 3](../lesson-3-agent-evals/README.md) (penilaian) dan
   [Pelajaran 4](../lesson-4-agentdeployment/README.md) (anda telah melaksanakan ejen hos daripada sumber).
2. Projek Microsoft Foundry di rantau yang
   [ejen hos tersedia](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Pengoptimuman ejen hos tersedia di semua tempat ejen hos tersedia, kecuali Norway East.
3. Peranan: **Foundry User** pada projek (untuk melaksanakan, invoke dan menjalankan pengoptimuman). Mencipta
   projek atau pelaksanaan model memerlukan peranan (Owner, atau Contributor berserta peranan penetapan peranan).
4. Pelaksanaan **`gpt-5.1` model** dalam projek. Pelajaran ini menggunakannya untuk ejen, *model penilaian*
   (memberikan skor kepada jawapan) dan *model pengoptimuman* (menulis calon). Gunakan `gpt-5.1` untuk ketiga-tiganya.
   Semak [jadual persaraan model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   sebelum anda merancang untuk menggunakan sesuatu model.
5. Alat: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** dan sambungan
   **`azure.ai.agents` 1.3.1** extension (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Kos.** Satu pelaksanaan dengan 8 tugas, 1 penilai dan 2 calon menilai ejen pada
   (1 garis dasar + 2 calon) x 8 baris, dan hakim memberikan skor kepada setiap jawapan. Formula anggaran Learn
   terdapat dalam [Kos dan penggunaan token Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Anggaran dan angka dalam portal bukan had perbelanjaan. Padamkan perkara yang anda cipta (lihat
   [Pembersihan](#clean-up)).

> **Keselamatan dahulu.** Semasa pelaksanaan, optimizer **benar-benar memanggil alat ejen anda**, dengan
> kebenaran ejen. Jangan sekali-kali mengoptimumkan ejen yang alatnya menulis, menghantar atau memadam apa-apa dalam
> sistem sebenar. Alat dalam pelajaran ini hanya membaca data rekaan dalam memori.

---

## 1. Perkara yang dilakukan oleh optimizer (dan yang tidak dilakukannya)

Anda memberikan optimizer **garis dasar** (konfigurasi yang dimuatkan oleh ejen anda sekarang), **set data**
(tugas dengan semakan), **penilai** (cara pemberian skor) dan **matlamat**. Kemudian optimizer menjalankan gelung:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Ia mengubah | Ia tidak mengubah |
| --- | --- |
| **Arahan** (`instructions.md`) | Kod Python, rangka kerja atau penyesuai pengehosan anda |
| **Perihalan alat** dan perihalan parameter (`tools.json`) | Logik alat, jenis parameter, nilai lalai dan medan wajib |
| **Kemahiran** (folder `skills/` , ejen hos sahaja; tidak digunakan dalam pelajaran ini) | Data, sumber pengetahuan atau infrastruktur anda |
| **Model** (hanya jika anda memberikannya pelaksanaan lain untuk dicari `--target-model`) | Set data dan penilai |

Ejen anda memanggil `load_config()` semasa permulaan. Apabila tiada pelaksanaan aktif, ia mengembalikan garis dasar; semasa
pelaksanaan, perkhidmatan menghalakan *kod yang sama* kepada calon, jadi anda tidak perlu mengedit kod untuk mencubanya.

### Jenis ejen yang mana?

Gambaran keseluruhan Learn menyatakan bahawa **ejen prompt** dioptimumkan daripada portal Foundry (melalui tab **Optimize**
tab) manakala **ejen hos** dioptimumkan melalui Azure Developer CLI. Pelajaran ini menggunakan CLI, jadi sasarannya ialah
ejen hos yang **ringkas**. Ejen prompt tidak memerlukan perubahan kod dan portal menunjukkan anggaran kos
sebelum anda menghantar, sebab yang baik untuk mencuba portal bagi ejen prompt kemudian
([Mula Pantas: Optimumkan ejen prompt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimumkan, edit sendiri atau nilai?

| Situasi | Gunakan |
| --- | --- |
| Anda belum tahu sama ada ejen itu bagus | Penilaian [Pelajaran 3](../lesson-3-agent-evals/README.md) dahulu. Pengoptimuman tanpa garis dasar yang anda percayai membazirkan wang. |
| Satu pepijat yang jelas (nada yang salah, peraturan yang tiada) | Edit arahan sendiri. Lebih pantas dan percuma. |
| Banyak kelemahan kecil merentas tugas, atau anda mahu mencuba beberapa penulisan semula dan model secara adil | Optimizer: ia menguji setiap calon pada set data yang sama. |
| Kelemahannya terletak pada kod alat, data atau dapatan semula | Betulkan kod atau data. Optimizer hanya mengubah perkara yang dibaca oleh model. |
| Skor ejen sudah hampir pada skor maksimum | Tiada apa-apa yang boleh diperoleh: Learn menganggap peningkatan kurang daripada 0.03 sebagai "hingar". |

---

## 2. Contoh: ejen orientasi yang sengaja dibuat lemah

`onboarding-agent/` ialah ejen hos ringkas untuk sebuah syarikat rekaan (Contoso). Ia mempunyai tiga
alat baca sahaja (mencari rakan sekerja, mencari laluan pembelajaran, mendapatkan senarai semak). Garis dasarnya lemah dengan sengaja
supaya optimizer mempunyai perkara untuk dibaiki:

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

`main.py` merupakan keseluruhan integrasi:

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

Oleh sebab arahan garis dasar menyatakan "sepuluh perkataan atau kurang", ejen tidak dapat menyenaraikan senarai semak atau
mengembalikan kod yang berfungsi, jadi kelengkapan berbanding setiap `ground_truth` tugas adalah rendah. Jurang inilah yang dirapatkan oleh optimizer.

### Set data

Set data ialah **JSONL**: satu tugas bagi setiap baris dengan `name`unik, `query`dan pilihan
`criteria` (masing-masing ialah `name` serta `instruction`). Penilai yang anda pilih dijalankan pada setiap
tugas; kriteria menambahkan semakan bagi setiap tugas.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Hadkan kepada 3 hingga 10 tugas semasa anda belajar. Sertakan kes pinggir (topik yang tidak diketahui,
permintaan di luar skop), kerana arahan yang lemah terserlah dalam situasi tersebut.

---

## 3. Latihan amali

Jalankan semuanya dari `lesson-9-agent-optimizer`. Gunakan nama ejen **baharu dan unik**. Ejen Foundry
adalah unik mengikut nama dalam projek, jadi penggunaan semula nama akan mencipta versi baharu ejen tersebut.

### Langkah 1. Cipta projek azd dan deploy garis dasar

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

*Pemerhatian: garis dasar menjawab dengan ringkas, dalam sepuluh perkataan atau kurang.*

> Jika `init` menyatakan anda belum log masuk atau cuba mengklon templat daripada GitHub, jalankannya dalam
> repositori git (klon kursus ini) dan cuba semula; dengan `--debug` cara itu, ia berjaya untuk kami apabila
> panggilan biasa tidak berjaya. Ini ialah isu log masuk yang tidak konsisten dalam persekitaran kami, bukannya tingkah laku yang didokumenkan.

### Langkah 2. Jalankan optimizer

Bentuk paling ringkas menghantar set data dan penilai secara terus. `builtin.task_adherence` menilai
sama ada ejen melakukan perkara yang diminta; `builtin.response_completeness` membandingkan setiap jawapan dengan
baris `ground_truth`, yang mendedahkan garis dasar yang terlalu ringkas.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Bendera | Maksud |
| --- | --- |
| `--dataset` | Fail JSONL setempat atau set data berdaftar seperti `name:version`. |
| `--evaluator` | Penilai terbina dalam atau tersuai. Ulangi bendera untuk menambah lagi. |
| `--eval-model` | Model yang **memberikan skor kepada** jawapan. |
| `--optimize-model` | Model yang **menulis** calon (`gpt-5.1` dalam kursus ini). Wajib. |
| `--goal` | `improve_quality` (lalai) atau `reduce_cost`. |
| `--max-candidates` | Bilangan calon untuk dijana. Learn: 2 calon mengambil kira-kira 5 hingga 10 minit; nilai lalai ialah 5. |
| `--target-model` | Pelaksanaan lain untuk dicari sebagai model penyajian. Gunakannya bersama `--goal reduce_cost`. Model yang sama dengan model semasa ejen akan digugurkan. |
| `--no-wait` | Hantar dan pulangkan ID operasi, bukannya menunggu. |

> `azd` 1.40.2 dengan `azure.ai.agents` 1.3.1 **menolak ejen legasi `eval.yaml`**. Jika nota lama anda menyebutnya, cipta penilaian dengan
> lihat `azd ai eval init` (dan gunakan
> [Cipta set data penilaian dan penilai](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> serta hantar `--eval <name>`, atau gunakan `--config` bersama fail permintaan pengoptimuman.

### Langkah 3. Pantau pelaksanaan

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Pelaksanaan mengambil kira-kira 8 hingga 16 minit untuk 2 calon pada 8 tugas. Calon mungkin menunjukkan `-`
jika carian terhenti sebelum pengesahan selesai; pelaksanaan tetap berjaya.

### Langkah 4. Semak calon

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Langkah 5. Gunakan calon yang menang, semak diff dan deploy semula

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` menulis calon ke dalam `.agent_configs/<candidate-id>/` dan `azd deploy` melaksanakannya.
`azd ai agent optimize deploy --candidate <candidate-id>` mencipta versi secara terus melalui API
tanpa menyentuh fail anda. Learn mengesyorkan `apply` kemudian `deploy` untuk apa-apa selain
ujian pantas, kerana perubahan itu kemudiannya boleh disemak dan disimpan dalam kawalan sumber.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Langkah 6. Bandingkan garis dasar dengan versi yang dioptimumkan

Invoke soalan yang sama sekali lagi dan bandingkan dengan Langkah 1.

### Langkah 7. Urus pelaksanaan

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` hanya berfungsi semasa tugas berada dalam baris gilir atau sedang berjalan. `download` mengambil fail yang diisytiharkan oleh calon
sebagai (contohnya laporan analisis jejak); dapatkan laluan daripada
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Baca keputusan

Pelaksanaan sebenar daripada pengesahan (8 tugas, 2 penilai, `--max-candidates 2`, kira-kira 16 minit):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Cara membacanya:

- Skor ialah gabungan daripada 0.0 hingga 1.0. Learn menganggap peningkatan di bawah 0.03 sebagai hingar. Peningkatan ini
  (+0.28) besar, tetapi ia hanya berdasarkan **8 tugasan**, jadi anggap ia sebagai petunjuk, bukan bukti.
- **Kos setiap tugasan** penting. Pemenang berharga kira-kira 2.7 kali lebih tinggi bagi setiap tugasan berbanding garis dasar.
- **Semak perbezaan sebelum anda melancarkan.** Arahan pemenang bertambah daripada satu baris kepada kira-kira 66
  serta nama dan jawapan petikan yang diambil daripada set data. Ini ialah **pemadanan berlebihan terhadap set ujian anda**.
  Uji semula ejen yang telah digunakan pada tugasan yang tidak pernah dilihat oleh pengoptimum (fail yang diketepikan, atau penilaian Pelajaran 3
  penilaian) sebelum anda melancarkannya.
- Jika setiap calon mendapat skor di bawah garis dasar, jangan lancarkannya. Itu hasil yang sah.
- Apabila garis dasar sudah mendapat skor 1.0, tugas akan dihentikan lebih awal ("semua calon sudah mencapai
  skor sempurna"). Dua proses pengesahan menunjukkan perkara ini: garis dasar yang sudah memenuhi penilai
  tidak memberikan apa-apa untuk ditambah baik oleh pengoptimum, jadi jadikan set data lebih mencabar atau langkau pengoptimuman.

Dapatan praktikal daripada pengesahan:

- `builtin.task_adherence` sahaja memberikan skor 1.0 kepada garis dasar yang ringkas kerana ejen itu memang mematuhi arahannya
  sendiri. Menambah `builtin.response_completeness` serta satu `ground_truth` bagi setiap baris ialah perkara yang
  mendedahkan kelemahan itu. Pilih penilai yang mengukur perkara yang ingin anda tingkatkan.
- Dalam hasil setiap tugasan yang dimuat turun, alasan penilai tidak merujuk kepada
  `criteria`, jadi jangan bergantung padanya sahaja; gunakan `ground_truth` dan penilai.
- Calon yang hanya menggunakan alat mendapat skor lebih rendah daripada garis dasar dalam satu proses. Calon boleh menjadi lebih buruk.
- `apply` menulis `.agent_configs/<candidate>/`, satu `baseline_opt_<job>` folder sandaran, dan menetapkan
  `OPTIMIZATION_CANDIDATE_ID` di bawah perkhidmatan `env` dalam `azure.yaml`, iaitu cara
  `load_config()` memilih calon selepas `azd deploy <service-name>`.
- CLI menulis semula `metadata.yaml` menggunakan kunci `tool_file` (tunggal).
- `azd ai agent init` menulis endpoint projek anda ke dalam `azure.yaml`; jangan masukkan fail itu dalam kawalan sumber.

---

## Bersihkan

Proses pengoptimum meninggalkan sumber dalam projek anda. Padamkannya apabila selesai:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Jalankannya dari folder projek azd. `<service-name>` ialah kunci di bawah `services:` dalam `azure.yaml`,
yang mungkin berbeza daripada ejen yang digunakan `name:`. azd menolak nama ejen yang bukan juga nama
perkhidmatan. Kekalkan `--force` selepas ejen dipanggil: tanpanya, perkhidmatan boleh membalas
HTTP 409 kerana sesi menghalang pemadaman.

Ejen bukan satu-satunya perkara yang dicipta. Setiap tugas juga mendaftarkan satu **penilaian**
(`agent_optimization_eval_...`), satu `opt-inline-...` **set data**, dan satu `eval-data-<timestamp>`
set data bagi setiap proses penilaian. Dalam pengesahan pelajaran ini, tiga tugas menghasilkan 3 penilaian dan
43 set data (40 proses penilaian). Perintah penilaian datang daripada sambungan `azure.ai.evaluations`
manakala perintah set data datang daripada sambungan `azure.ai.dataset` yang berasingan. Kedua-duanya berstatus
**Beta**, dan `microsoft.foundry` pakej ini tidak menyertakan kedua-duanya. Pasang sambungan itu, kemudian padamkan
baki yang tertinggal daripada folder projek azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Memadamkan penilaian akan membuang proses penilaiannya tetapi bukan set datanya, jadi padamkan kedua-duanya. Awalan `eval-data-`
juga digunakan untuk set data yang ditinggalkan oleh aliran kerja `azd ai eval` lain, contohnya dalam
[Pelajaran 13](../lesson-13-agent-cicd/README.md), jadi buka set data dan semak baris serta masa penciptaannya
sebelum anda memadamkannya berdasarkan awalan. Tiada perintah `optimize delete` dalam 1.3.1, jadi tugas kekal dalam
`optimize list` sejarah.

---

## Penyelesaian masalah

| Gejala | Punca yang mungkin | Penyelesaian |
| --- | --- | --- |
| `optimize` mengembalikan HTTP 400 | Langganan tidak dibenarkan untuk pratonton | Minta akses daripada wakil Microsoft anda (Ejen legasi). |
| `legacy optimization/eval configuration is not supported` | Ejen legasi `eval.yaml` atau fail `--config` dengan kunci peringkat teratas `agent` Gunakan bendera, | atau fail permintaan pengoptimuman semasa. `--eval`atau fail permintaan pengoptimuman semasa. |
| `a dataset is required` / `at least one evaluator is required` | Tiada `--dataset` atau `--evaluator` | Berikan kedua-duanya. |
| `optimization_model ... required` | Tiada `--optimize-model` | Berikan model yang telah digunakan. `gpt-5.1` model. |
| Tiada konfigurasi ditemui semasa permulaan | `.agent_configs/baseline` belum digunakan | Simpan folder bersebelahan dengan `main.py` dan jauh daripada `.agentignore`. |
| Tugas tersekat | Masalah perkhidmatan | `azd ai agent optimize cancel <operation-id>` dan cuba lagi. |
| HTTP 429 | Kuota model dikongsi | Tunggu dan cuba lagi; gunakan lebih sedikit baris dan calon. |

---

## Sumber

- [Apakah itu pengoptimum ejen?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Sediakan ejen anda untuk pengoptimum](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimumkan arahan, kemahiran, alat dan model ejen](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Cipta set data penilaian dan penilai](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Kos pengoptimum ejen dan penggunaan token](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Panduan ringkas: Optimumkan ejen yang dihoskan](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Langkah seterusnya

- Kembali ke [Pelajaran 3: Penilaian ejen](../lesson-3-agent-evals/README.md) untuk membina penilai yang lebih baik.
- Teruskan ke [Pelajaran 12: Pemantauan produksi](../lesson-12-production-monitoring/README.md) untuk memantau ejen yang dioptimumkan dalam produksi.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->