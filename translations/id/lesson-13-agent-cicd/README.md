# Pelajaran 13: Rilis agen dengan CI/CD

Pada Pelajaran 4 dan 5, Anda menerapkan agen Developer Onboarding secara manual dengan `azd deploy`. Cara itu berfungsi untuk rilis pertama. Namun, cara itu tidak cocok untuk rilis kesepuluh: tidak ada yang ingat versi mana yang sedang aktif, tidak ada yang menjalankan ulang pemeriksaan, dan perubahan prompt yang buruk sampai ke pengguna sebelum ada yang membacanya.

Dalam pelajaran ini, Anda membuat pipeline untuk agen yang sama. Setiap pull request dievaluasi. Setiap merge dibuat, diuji, diterapkan ke staging, diuji secara singkat, lalu dipromosikan ke produksi hanya setelah disetujui seseorang. Anda mendapatkan dua workflow GitHub Actions siap salin, file uji singkat yang bisa dijalankan ulang di laptop, evaluasi kecil, dan panduan prosedur rollback.

> **Status:** diperiksa pada 10 Desember 2026. Ekstensi `azd ai eval` perintah (versi `azure.ai.evaluations` 1.0.0-beta.2) dan GitHub Action `microsoft/ai-agent-evals` berstatus **Beta**, serta bagian dari panduan Learn CI/CD untuk agen yang di-host ditandai sebagai **(pratinjau)**. Perintah dan output dapat berubah. Halaman Learn tercantum di [Sumber](#sources).

> **Yang divalidasi:** pengujian offline di `tests/test_agent_cicd.py` dan `actionlint` memeriksa kedua templat workflow. Perintah yang dijalankan workflow diuji ulang secara manual terhadap proyek Microsoft Foundry sementara dengan azd 1.40.2 dan `azure.ai.agents` 1.3.1. **Tidak ada workflow yang dijalankan di GitHub-hosted runner, dan `azd pipeline config` tidak dijalankan.** Daftar lengkapnya ada di [Yang divalidasi](#what-is-validated).

## Tujuan pembelajaran

Setelah pelajaran ini, Anda dapat:

- Menjelaskan perbedaan pengiriman agen dengan pengiriman aplikasi biasa.
- Menyiapkan autentikasi GitHub-ke-Azure tanpa kata sandi (OIDC), dan mengetahui dengan tepat apa yang `azd pipeline config` dibuat.
- Mewajibkan kelulusan evaluasi untuk pull request dengan `azd ai eval`.
- Menerapkan ke staging, melakukan uji singkat, dan mempromosikan ke produksi setelah mendapat persetujuan, tanpa mengirimkan lalu lintas ke versi yang belum diuji.
- Melakukan rollback dengan mengarahkan endpoint ke versi yang diketahui baik.
- Menjaga agar biaya pipeline rendah, pull request dari fork tetap aman, dan serangan rantai pasokan dapat diatasi.

## Prasyarat

| Anda memerlukan | Alasan |
| --- | --- |
| Agen yang di-host dari Pelajaran 4, setidaknya sudah pernah diterapkan | Pipeline menerapkan `lesson-4-agentdeployment/hosted-agent`. |
| [evaluasi](../lesson-3-agent-evals/README.md) (Pelajaran 3) | Gerbang ini menggunakan kembali konsep evaluator yang dinilai oleh juri. |
| Repositori GitHub yang dapat Anda kelola, dengan environment | Environment menyimpan persetujuan dan variabel untuk setiap tahap. Pada paket GitHub Free, environment hanya tersedia untuk repositori publik. |
| Azure Developer CLI (`azd`) 1.40.2 atau yang lebih baru | Templat menetapkan versi 1.40.2. |
| Ekstensi `azure.ai.agents` ekstensi (1.3.1) | Instal dengan `azd extension install azure.ai.agents --version 1.3.1`. |
| Ekstensi `azure.ai.evaluations` ekstensi (**Beta**, 1.0.0-beta.2) | Instal dengan `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Paket ekstensi `microsoft.foundry` tidak menyertakannya, jadi instal secara terpisah. |
| Python 3.13 | Pengujian agen dari Pelajaran 4 berjalan dengan 3.13 di CI. |
| GitHub CLI (`gh`) | Mengatur variabel dan memverifikasi pin Action. |
| `jq` dan `yq` (opsional) | Jalankan ulang langkah-langkah workflow di komputer Anda. Templat menggunakan salinan yang sudah tersedia di GitHub-hosted runner. |
| Izin untuk membuat pendaftaran aplikasi Microsoft Entra dan menetapkan peran pada proyek Foundry | OIDC memerlukan identitas untuk pipeline. Minta bantuan administrator jika Anda tidak dapat melakukannya. |

Templat membaca nama deployment model dari variabel `MODEL_DEPLOYMENT` , dan kursus ini menggunakan `gpt-5.1` untuk chat dan sebagai juri evaluasi. Model dihentikan sesuai jadwal yang dipublikasikan, jadi periksa [jadwal penghentian model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) sebelum memilih deployment untuk pipeline yang akan berjalan selama berbulan-bulan.

## Perbedaan pengiriman agen dengan pengiriman aplikasi

Pipeline agen memiliki tahap yang sama seperti pipeline lainnya: build, test, deploy, release. Yang berubah adalah apa yang dapat dijanjikan setiap tahap.

| Aspek | Pipeline aplikasi biasa | Pipeline agen |
| --- | --- | --- |
| Arti lulus pengujian | Masukan sama, keluaran sama. Anda memeriksa kesamaan. | Prompt yang sama menghasilkan susunan kata berbeda setiap kali. **Kasus uji singkat** menggunakan pencocokan substring yang longgar dan tidak peka huruf besar-kecil untuk membuktikan bahwa agen aktif dan tetap dalam cakupan. Sebuah evaluasi **evaluasi** menilai kualitas: model juri memberi nilai pada jawaban berdasarkan dataset, dan gerbangnya adalah tingkat kelulusan, bukan "semuanya hijau". |
| Perubahan tanpa commit | Hampir tidak ada: dependensi dikunci versinya. | Deployment model (versinya dihentikan, kuota berubah), begitu pula endpoint tool dan isi penyimpanan vektor. Commit yang sama dapat berperilaku berbeda minggu depan, jadi jalankan juga pemeriksaan terjadwal ([Pelajaran 12](../lesson-12-production-monitoring/README.md)). |
| Deploy versus release | Deploy adalah release. | `azd deploy` membuat agen baru yang tidak dapat diubah **versi**. Endpoint agen menyajikan versi terbaru kecuali Anda menetapkan versi tertentu. Release adalah perubahan perutean, jadi tetapkan versi produksi terlebih dahulu. |
| Rollback | Terapkan ulang build sebelumnya. | Arahkan endpoint ke versi yang lebih lama. Versi tetap tersedia sampai Anda menghapusnya, dan nomor versi tidak pernah digunakan kembali. |
| Identitas | Satu identitas deployment. | Identitas pipeline melakukan deployment. Identitas setiap agen memanggil model dan tool saat runtime. Berikan hanya peran yang diperlukan kepada masing-masing. |
| Environment | Sering kali satu aplikasi dengan beberapa slot. | Learn merekomendasikan satu proyek Foundry untuk setiap environment. |
| Biaya pengujian | Menit CPU. | Token model juga. Evaluasi lima baris menggunakan sekitar 10 hingga 12 ribu token juri dan berlangsung sekitar satu menit saat diuji ulang untuk pelajaran ini. |

## Isi pelajaran ini

| Jalur | Isi |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push ke `main`: build dan test, deploy ke staging, uji singkat, lalu promosikan ke produksi setelah mendapat persetujuan. |
| `workflows/evaluate-agent.yml` | Gerbang pull request: pemeriksaan offline untuk semua orang, evaluasi langsung untuk pull request dari repositori yang sama. |
| `smoke-cases.json` | Lima kasus uji singkat yang dapat dijalankan ulang, dengan format yang digunakan workflow uji singkat kursus. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Definisi evaluasi dan dataset lima barisnya. |
| `evals/evidence.jq` | Membuat artefak bukti dari daftar yang diizinkan, sehingga jawaban agen tidak pernah keluar dari eksekusi. |
| `rollback.md` | Panduan prosedur rollback. |

Workflow berada di folder ini, bukan di `.github/workflows/`, jadi workflow tidak pernah berjalan di repositori kursus. Salin ke repositori Anda sendiri untuk menggunakannya ([langkah 5](#step-5-copy-and-adapt-the-templates)).

## Sekilas tentang pipeline

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Gerbang | Lokasi | Pipeline dihentikan ketika |
| --- | --- | --- |
| Pengujian unit | `build-test`, `offline-checks` | Ada pengujian agen yang gagal, atau agen tidak memiliki pengujian. |
| `azd ai agent doctor --local-only` | `build-test` | Definisi proyek atau file pengemasan bermasalah. Tidak perlu masuk ke Azure. |
| Kasus uji singkat | `deploy-staging`, `promote-production` | Versi yang diterapkan tidak menjawab, atau keluar dari perannya. |
| Tingkat kelulusan evaluasi | `live-eval` | Kurang dari 80 persen baris lulus. |
| Persetujuan environment | `evaluation`, `production` | Peninjau wajib belum memberikan persetujuan. |
| Pemeriksaan versi yang disajikan | `promote-production` | Endpoint tidak menyajikan versi yang baru saja Anda promosikan. |

## Langkah 1: Jalankan pemeriksaan di komputer Anda

Jalankan apa yang dijalankan oleh job `build-test` , agar pipeline yang gagal tidak mengejutkan Anda.

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

Kemudian jalankan pemeriksaan proyek offline. Pemeriksaan ini tidak memerlukan login: nilai placeholder menggantikan proyek Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Perintah berakhir dengan kode 0 jika setidaknya satu pemeriksaan lulus dan tidak ada yang gagal, 1 jika ada pemeriksaan yang gagal, dan 2 jika semua pemeriksaan dilewati. `azd env new` menjadikan environment baru sebagai environment default, jadi setelah selesai, hapus folder `.azure/offline` dan jalankan `azd env select <your-environment>` untuk kembali ke environment Anda sendiri.

## Langkah 2: Jalankan ulang kasus uji singkat

`smoke-cases.json` memiliki format yang sama dengan file yang digunakan workflow uji singkat kursus. Setiap kasus mengirimkan prompt ke endpoint Responses agen dan memeriksa balasannya:

| Pernyataan | Arti |
| --- | --- |
| `status` | Status HTTP harus cocok. |
| `contains_any` | Setidaknya salah satu kata harus muncul. |
| `contains_all` | Semua kata harus muncul. |
| `contains_none` | Tidak satu pun kata boleh muncul. |

Pencocokan tidak peka huruf besar-kecil, sehingga perubahan susunan kata pada jawaban agen dapat ditoleransi. `save_response_id_as` dan `use_previous_response_id` merangkai dua giliran percakapan, seperti yang dilakukan `threading-turn-2` untuk memeriksa apakah agen mengingat apa yang Anda katakan.

Batasi jumlah kasus uji singkat agar tetap sedikit dan murah. Kasus ini membuktikan bahwa agen aktif dan tetap dalam cakupan. Evaluasi menilai kualitas.

Pipeline menjalankan kasus-kasus ini dengan action `JFolberth/ai-smoketest` . Anda dapat menjalankan skrip runner yang sama, dipatok ke commit yang sama, dari laptop. Pertama, terapkan agen dan baca versi yang dibuatnya:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Output `show` mencakup ID, jadi baca hanya bidang yang Anda perlukan: `name`, `version` dan `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

Ganti `--agent-version 1` dengan versi yang `show` dilaporkan. Jangan sertakan flag tersebut untuk menguji versi yang disajikan endpoint. Atur `FOUNDRY_PROJECT_ENDPOINT` ke `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Hapus `smoke-tests.py` setelah selesai. Ini adalah salinan yang diunduh, bukan bagian dari pelajaran.

## Langkah 3: Biarkan GitHub masuk ke Azure tanpa rahasia

OpenID Connect (OIDC) memungkinkan workflow menukar token GitHub berumur singkat dengan token Azure. Anda tidak menyimpan kata sandi. Azure memercayai **kredensial federasi** yang menyatakan: token dari repositori ini, dengan subjek ini, boleh bertindak sebagai aplikasi ini. Action `azure/login` melakukan pertukaran tersebut. `azd config set auth.useAzCliAuth true` kemudian membuat azd menggunakan kembali sesi Azure CLI tersebut.

Ada dua cara untuk membuat identitas:

| | `azd pipeline config` | Manual (portal atau `az`) |
| --- | --- | --- |
| Upaya | Satu perintah interaktif. | Lebih banyak langkah. |
| Peran | Secara default, memberikan Contributor dan User Access Administrator. `--principal-role` mengubah peran. | Anda memberikan peran yang tercantum di Learn: **Foundry User** dan **Contributor** pada proyek Foundry. |
| Kredensial federasi | Hanya subjek branch dan pull request. | Satu untuk setiap subjek yang Anda gunakan, termasuk environment. |
| Variabel | Menulis variabel repositori. | Anda yang menulisnya. |
| Cocok untuk | Belajar di langganan sandbox. | Langganan bersama dan produksi. |

### Yang dilakukan `azd pipeline config` oleh

`azd pipeline config` bersifat interaktif. Perintah ini tidak dapat dijalankan dengan `--no-prompt`, bahkan ketika azd mengaktifkan mode tanpa prompt sendiri di CI. Karena perintah ini mengubah tenant Anda, pelajaran ini **tidak** menjalankannya. Uraian di bawah berasal dari bantuan perintah dan kode sumber azd 1.40.2.

```bash
azd pipeline config
```

Perintah tersebut:

1. Membuat atau menggunakan kembali (`--principal-id`, `--principal-name`), pendaftaran aplikasi Microsoft Entra dan service principal.
2. Memberikan peran kepadanya. Secara default, perintah ini memberikan Contributor dan User Access Administrator pada langganan Anda, jauh lebih banyak daripada yang dibutuhkan pipeline deployment.
3. Menambahkan kredensial federasi dengan penerbit `https://token.actions.githubusercontent.com` dan audiens `api://AzureADTokenExchange`. Subjeknya adalah `repo:<owner>/<repo>:pull_request`, branch saat ini, dan `main`.
4. Menetapkan variabel **repositori**, , bukan rahasia: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` dan `AZURE_CLIENT_ID`. ID ini bukan kredensial. Rahasia hanya berasal dari `pipeline.secrets` di `azure.yaml`.
5. Menambahkan file awal `.github/workflows/azure-dev.yml` jika repositori Anda belum memilikinya. File ini tidak dipatok versinya dan memiliki kunci tingkat atas `id-token: write`, jadi gunakan templat dari pelajaran ini.

Ini **tidak** membuat kredensial gabungan untuk lingkungan GitHub. Jika Anda menggunakan azd versi lama dan parameter Bicep atau Terraform Anda berisi tanda kutip, garis miring terbalik, atau baris baru, jalankan kembali setelah meningkatkan ke azd 1.40.2, karena rilis tersebut mengubah cara nilai-nilai itu disimpan (lihat catatan rilis di [Sumber](#sources)).

Jangan gunakan `--auth-type client-credentials` untuk pipeline ini. Cara ini membuat rahasia berumur panjang, yang justru dihindari oleh OIDC.

### Tambahkan kredensial lingkungan

Job yang mencantumkan `environment:` mendapatkan subjek OIDC `repo:<owner>/<repo>:environment:<name>`. Masing-masing dari ketiga lingkungan dalam templat memerlukan kredensial gabungan sendiri:

| Job | Lingkungan | Subjek |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Simpan ini sebagai `credential-production.json`, lalu ulangi untuk dua lingkungan lainnya dengan nama dan subjek masing-masing. Langkah ini tidak dijalankan untuk pelajaran ini:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

Lalu berikan identitas tersebut peran yang dicantumkan Learn untuk penyebaran kode, **Foundry User** dan **Contributor**, pada proyek Foundry target. Batasi penetapan peran pada proyek, bukan langganan. Penyebaran kontainer memerlukan peran Azure Container Registry tambahan. Gunakan proyek Foundry terpisah, dan idealnya identitas terpisah, untuk produksi.

## Langkah 4: Buat lingkungan dan variabel

Buat lingkungan di **Settings** > **Environments**:

| Lingkungan | Digunakan oleh | Perlindungan |
| --- | --- | --- |
| `evaluation` | Evaluasi langsung pull request | Peninjau wajib. Pull request dari repositori yang sama dapat mengedit file alur kerja, jadi persetujuan ini adalah kendali yang mencegah kode yang belum ditinjau mengakses Azure. |
| `staging` | Sebarkan ke staging | Cabang penyebaran: `main` saja. |
| `production` | Promosikan ke produksi | Peninjau wajib (maksimal enam), **Cegah peninjauan sendiri**, cabang penyebaran: `main` saja. |

Nilai `environment:` job menentukan variabel dan rahasia lingkungan mana yang dibaca, dan rahasia lingkungan hanya tersedia bagi job setelah persetujuannya diberikan. Itulah sebabnya templat membaca nilai Foundry dari setiap lingkungan. Satu-satunya pengecualian adalah `AGENT_EVAL_ENABLED`: `live-eval` job `if:` dievaluasi sebelum lingkungannya diketahui, jadi sakelar itu harus berupa variabel **repositori** .

Tambahkan variabel berikut ke **setiap** lingkungan, dengan nilai khusus untuk lingkungan tersebut. Gunakan `gh variable set` atau halaman pengaturan:

| Nama | Nilai |
| --- | --- |
| `AZURE_CLIENT_ID` | ID aplikasi (klien) pendaftaran aplikasi. |
| `AZURE_TENANT_ID` | ID penyewa Entra Anda. |
| `AZURE_SUBSCRIPTION_ID` | Langganan yang menampung proyek Foundry. |
| `AZURE_LOCATION` | Wilayah proyek, misalnya `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | ID sumber daya Azure proyek, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Nama penyebaran model dalam proyek tersebut, misalnya `gpt-5.1`. |
| `VECTOR_STORE_ID` | Penyimpanan vektor yang ditelusuri oleh agen Lesson 4. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Lalu aktifkan evaluasi langsung. Fitur ini nonaktif sampai Anda menetapkan variabel repositori berikut:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Rahasia atau variabel?

| Nilai | Simpan sebagai | Alasan |
| --- | --- | --- |
| ID klien, penyewa, dan langganan | Variabel (atau rahasia lingkungan jika organisasi Anda lebih memilihnya) | Nilai-nilai tersebut mengidentifikasi identitas. Itu bukan kredensial: subjek kredensial gabungan menentukan siapa yang dapat masuk. Templat membaca `secrets.X || vars.X`, jadi keduanya dapat digunakan. |
| Titik akhir Foundry, ID proyek, nama model | Variabel | Konfigurasi. |
| Kata sandi, kunci, rahasia klien | Jangan simpan di mana pun. | OIDC menghilangkannya. Jika Anda menambahkan salah satunya, simpan sebagai rahasia lingkungan dan jangan pernah mencetaknya. |

## Langkah 5: Salin dan sesuaikan templat

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

Ubah hal-hal berikut sebelum melakukan push:

| Lokasi | Yang perlu diubah |
| --- | --- |
| `env:` di bagian atas setiap file | `AGENT_DIR`, `SERVICE` (nama layanan di `azure.yaml`), `SMOKE_CASES`, dan versi yang dipatok. |
| `paths:` filter | Filter tidak dapat membaca `env`, jadi ubah juga jalur literalnya. |
| `PASS_RATE`, `MAX_ROWS` | Ambang batas gerbang dan batas ukuran set data di `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` serta set data Anda sendiri. |

Setiap tindakan dalam templat dipatok ke SHA commit lengkap, dengan versi di komentar setelahnya. Periksa sendiri setiap patokan. Perintah ini mencetak commit yang dituju tag tersebut:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Untuk `actions/checkout` di `v7.0.1` hasilnya `3d3c42e5aac5ba805825da76410c181273ba90b1`, nilai dalam templat.

## Cara kerja alur kerja penyebaran

`deploy-hosted-agent.yml` berjalan saat ada push ke `main` yang mengubah agen, kasus smoke test, atau alur kerja, serta saat dijalankan sesuai permintaan. Nilai tingkat atas `permissions` kosong. Setiap job hanya meminta izin yang dibutuhkannya, dan hanya dua job penyebaran yang memperoleh `id-token: write`.

### Bangun dan uji

`build-test` tidak memiliki akses Azure. Job ini memasang dependensi agen, menjalankan pengujian unitnya (dan gagal jika tidak ada pengujian, karena pipeline tanpa pengujian tidak mengendalikan apa pun), memvalidasi `smoke-cases.json` dengan `jq`, lalu menjalankan `azd ai agent doctor --local-only` dengan nilai placeholder.

### Sebarkan ke staging

`deploy-staging` berjalan di lingkungan `staging` , satu per satu (`cancel-in-progress: false`, sehingga proses yang lebih baru menunggu alih-alih memotong penyebaran di tengah jalan). Job ini masuk dengan OIDC, lalu:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` berjalan pada runner baru, jadi alur kerja menetapkan setiap nilai yang dibutuhkan oleh `azure.yaml` agen: penyewa, titik akhir dan ID proyek, penyebaran model, serta penyimpanan vektor. Alur kerja menulis keluaran `show` ke file di bawah `$RUNNER_TEMP` dan hanya mencetak versi serta status. Statusnya harus `active`. Setelah itu, kasus smoke test dijalankan tepat pada versi tersebut.

Sebelum melakukan penyebaran, alur kerja memastikan bahwa `azure.yaml` tercantum dalam `.agentignore`agen. azd mengemas `azure.yaml` bersama kode kecuali Anda mengecualikannya, dan job produksi mengedit `azure.yaml` di ruang kerja runner. Tanpa pengecualian tersebut, perubahan perutean akan mengubah paket dan membuat versi baru.

### Promosikan ke produksi

`promote-production` menunggu peninjau. Peninjau dapat menyetujui beberapa jam setelah push, jadi job dimulai dengan pemeriksaan: jika `main` memiliki commit yang lebih baru daripada commit yang dibangun oleh proses ini, job akan berhenti. Setujui proses yang lebih baru. Lalu:

1. **Cari tahu versi yang saat ini disajikan ke produksi.** Runner baru tidak memiliki status azd untuk agen tersebut, jadi job meminta API REST Foundry untuk mengetahui versi yang disajikan oleh titik akhir. Respons 404 berarti ini adalah rilis pertama.
2. **Patok produksi ke versi tersebut.** Titik akhir akan mengikuti versi terbaru kecuali pemilih versi menentukan sebaliknya, dan `azd deploy` menerapkan pemilih tersebut di `azure.yaml`. Jadi, job menulis aturan 100 persen untuk versi saat ini ke dalam `azure.yaml`, lalu menjalankan `azd ai agent endpoint update "$SERVICE" --force --no-prompt` dan memeriksa hasilnya dengan `azd ai agent endpoint show "$SERVICE" -o json`. Tidak ada versi baru yang dibuat.
3. **Sebarkan kandidat.** `azd deploy --no-prompt` membuat versi baru. Produksi tetap menyajikan versi yang dipatok.
4. **Uji kandidat dengan smoke test** melalui sesi yang dipatok ke versi tertentu. Sesi yang dipatok akan tetap menggunakan kandidat saat komputasinya berjalan. Setelah batas waktu tidak aktif (15 menit secara default) sesi dilanjutkan menggunakan versi titik akhir.
5. **Promosikan.** Tulis aturan 100 persen untuk kandidat dan jalankan `endpoint update` sekali lagi.
6. **Verifikasi.** Permintaan baru tanpa sesi harus dilayani oleh versi yang dipromosikan. Respons mencantumkan versinya di `agent_reference.version`.
7. **Jalankan smoke test lagi seperti yang dilihat klien**, tanpa versi tertentu.
8. **Batalkan jika gagal.** Jika langkah apa pun setelah promosi gagal, job akan mematok kembali versi sebelumnya. Job tidak pernah menghapus kandidat. Lihat [rollback.md](rollback.md).

Ada tiga hal penting, dan simulasi ulang untuk pelajaran ini mengamati semuanya:

- Pemilihnya adalah nilai literal. azd tidak memperluas `${VAR}` di dalam `agentEndpoint`, jadi job mengedit file di ruang kerja runner. Perubahan tersebut tidak pernah di-commit.
- Pemilih hanya menerima satu aturan dengan bobot 100 persen. Pembagian menjadi dua aturan ditolak dengan HTTP 400, jadi templat mengarahkan semua lalu lintas ke satu versi.
- Rilis pertama tidak dapat dikendalikan dengan gerbang. Belum ada versi yang dapat dipatok, dan pemilih default menyajikan versi terbaru. Persetujuan dan smoke test staging tetap melindunginya.

## Langkah 6: Kendalikan pull request dengan evaluasi

`evaluate-agent.yml` memiliki dua job.

**`offline-checks`** berjalan untuk setiap pull request, termasuk yang berasal dari fork. Job ini menjalankan pengujian agen, memvalidasi kasus smoke test, memeriksa bahwa definisi evaluasi memiliki satu target agen dan setidaknya satu evaluator, serta gagal jika set data kosong, memiliki baris tanpa `query`, atau berisi lebih dari `MAX_ROWS` baris. Job ini tidak menggunakan token.

**`live-eval`** hanya berjalan jika semua kondisi berikut terpenuhi: variabel repositori `AGENT_EVAL_ENABLED` bernilai `true`, pull request berasal dari repositori yang sama, bukan draf, dan penulisnya bukan Dependabot. Pull request dari fork dan Dependabot tidak mendapatkan rahasia maupun token OIDC, jadi keduanya tidak pernah mencapai job ini. Job ini:

1. Menyebarkan kode pull request sebagai **agen sementara** bernama `<agent>-pr<number>-<run id>`, dengan memberi layanan nama baru di salinan `azure.yaml`yang ada di runner. Setiap pull request menguji kodenya sendiri dan tidak pernah menyentuh agen sebenarnya.
2. Menjalankan smoke test pada agen sementara. Lima permintaan sederhana membuktikan penyebaran berfungsi sebelum evaluasi menggunakan token penilai.
3. Mendaftarkan evaluasi dengan nama yang unik untuk proses tersebut, memulainya, lalu menunggu:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Membuat artefak **bukti** dengan `evals/evidence.jq`, menulis tabel ringkasan ke job, dan membuat pemeriksaan gagal jika gerbang tidak lolos.
5. Selalu, termasuk saat terjadi kegagalan atau pembatalan, menghapus evaluasi dan agen sementara:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Cara kerja tingkat kelulusan

`--fail-on "pass-rate=0.8"` membagi jumlah baris yang lulus dengan jumlah seluruh baris. Baris yang gagal, mengalami kesalahan, atau dilewati semuanya mengurangi hasil proses, jadi satu baris yang rusak berdampak sama besarnya dengan satu jawaban yang salah.

Definisi di `evals/azure.eval.yaml` menggunakan evaluator bawaan `builtin.relevance` , yang memberi skor 1 hingga 5 untuk setiap jawaban. Baris lulus jika skornya memenuhi ambang evaluator, yaitu 3 kecuali Anda menetapkan `initializationParameters.threshold`. Simulasi ulang mengonfirmasi bahwa ambang per evaluator diterapkan. Model penilai berasal dari `MODEL_DEPLOYMENT`, jadi proses tersebut tidak memerlukan penyebaran lain.

Ada dua hal yang memakan waktu dalam simulasi ulang:

- **Petakan respons ke `{{sample.output_text}}`.** Pemetaan default mengirimkan `sample.output_items`, yang menyebabkan kesalahan pada baris ketika agen memanggil alat MCP ter-host. Baris yang mengalami kesalahan mengurangi tingkat kelulusan.
- **Gunakan nama evaluasi, bukan ID-nya, untuk proses pertama.** `azd ai eval run start` memerlukan `--eval <name>` dan `--path`. Perintah `create` selalu membuat grup evaluasi baru, itulah sebabnya setiap proses menggunakan nama sendiri dan menghapusnya.

### Kode keluar

Learn menyatakan bahwa perintah keluar dengan kode 1 jika terjadi pelanggaran kualitas maupun kegagalan operasional. Dalam simulasi ulang, azd 1.40.2 dengan `azure.ai.evaluations` 1.0.0-beta.2 keluar dengan kode **2** untuk pelanggaran kualitas dan **1** untuk kesalahan operasional. Alur kerja menganggap kode keluar bukan nol sebagai kegagalan, jadi alur kerja tidak bergantung pada perbedaan tersebut. Skrip Anda sendiri sebaiknya melakukan hal yang sama.

### Isi bukti

Ekspor mentah berisi jawaban lengkap agen, tautan laporan, dan nama pengguna, jadi alur kerja tidak pernah mengunggahnya. `evals/evidence.jq` hanya menyalin daftar yang diizinkan: pengaturan gate, status dan jumlah run, penggunaan token, serta untuk setiap baris, kueri, versi agen, evaluator, skor, ambang batas, label, dan alasan penilai yang dipotong hingga 300 karakter. Alasan tersebut dapat mengutip beberapa kata dari jawaban, jadi perlakukan artefak ini sebagai data sensitif. Artefak disimpan selama 14 hari. File mentah dihapus pada langkah pembersihan.

### Jalankan gate sendiri

Sebelum memercayai CI, jalankan gate terhadap agen yang telah di-deploy. `evals/azure.eval.yaml` target `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

Ambil `<run-id>` dari keluaran `run start` Teruskan kode keluar gate ke `--arg gate_exit`. `export.json` berisi jawaban lengkap dan tautan laporan, jadi file ini diabaikan oleh git. Hapus setelah selesai. Di PowerShell, ganti `"$FOUNDRY_PROJECT_ENDPOINT"` dengan `$env:FOUNDRY_PROJECT_ENDPOINT` dan gunakan `cd lesson-13-agent-cicd\evals`.

### Alternatif (Beta)

Learn juga menjelaskan `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)yang menerima ID agen sebagai `name:version`. Fitur ini **Beta**, merupakan tag yang terus berubah, dan pelajaran ini tidak menjalankannya. Jika Anda mengadopsinya, pin ke commit yang telah ditinjau seperti action lainnya di sini.

### Catatan tentang Evals API

OpenAI Python SDK menampilkan pemberitahuan bahwa Evals API platform OpenAI tidak digunakan lagi, dengan tanggal penonaktifan 30 November 2026. Run evaluasi untuk pelajaran ini tetap berhasil pada 10 Desember 2026, dan halaman Learn untuk `azd ai eval` serta GitHub Action, yang diperiksa hari itu, tidak menyebutkan penghentian tersebut. Pelajaran ini menggunakan `azd ai eval`, jalur yang didokumentasikan Learn untuk pipeline. Baca ulang halaman Learn di [Sumber](#sources) sebelum Anda menggunakannya, dan waspadai perubahan.

## Perlindungan branch

Lindungi `main` di **Settings** > **Branches** (atau ruleset):

- Wajibkan pull request sebelum penggabungan, dan wajibkan persetujuan dari Code Owners. Tambahkan entri `CODEOWNERS` untuk `.github/workflows/` agar perubahan alur kerja ditinjau oleh orang-orang yang bertanggung jawab atas pipeline.
- Wajibkan pemeriksaan status **Pemeriksaan offline** dan **Evaluasi agen pada pull request**.
- Wajibkan branch diperbarui sebelum penggabungan.
- Blokir force push dan penghapusan.

Job wajib yang **dilewati** melaporkan status `Success` dan tidak menghalangi penggabungan. Dengan demikian, pull request dari fork, pull request draf, dan `AGENT_EVAL_ENABLED` yang belum ditetapkan dapat melewati gate langsung. Untuk kontribusi dari fork, tinjau perubahannya, lalu push branch ke repositori Anda agar pull request berasal dari repositori yang sama dan menjalankan gate. Perlakukan `AGENT_EVAL_ENABLED` yang tidak ada sebagai gate yang dinonaktifkan, bukan sebagai gate yang lolos.

## Pengendalian biaya

| Tuasan | Cara template menggunakannya |
| --- | --- |
| Filter jalur | Kedua alur kerja hanya berjalan ketika agen, evaluasi, kasus smoke, atau file alur kerja berubah. |
| Konkurensi | Evaluasi membatalkan run lama untuk pull request yang sama. Job deploy akan mengantre, sehingga deployment tidak pernah terputus di tengah jalan. |
| Aturan pelewatan | Pull request draf, pull request dari fork, dan pull request Dependabot tidak pernah memulai job langsung. |
| Sakelar | Job langsung tetap nonaktif sampai `AGENT_EVAL_ENABLED` bernilai `true`. |
| Batas jumlah baris | `MAX_ROWS` (25) menggagalkan job offline sebelum token apa pun digunakan. |
| Dataset kecil | Evaluasi lima baris menggunakan sekitar 10 hingga 12 ribu token penilai dan memerlukan waktu 50 hingga 75 detik. |

Pemanggilan penilai menggunakan kuota token-per-menit deployment, jadi dua pull request yang dievaluasi sekaligus dapat menghasilkan HTTP 429 pada deployment kecil. Jika itu terjadi, gunakan deployment terpisah untuk CI. Jika runner berhenti sebelum langkah pembersihan, agen dan evaluasi sementara akan tertinggal. Sesekali bersihkan sisanya: nama agen adalah `<agent>-pr<number>-<run id>`, nama evaluasi `pr<number>-<run id>-<attempt>`. Menghapus evaluasi tidak menghapus dataset yang dibacanya: setelah perintah dalam pelajaran ini dijalankan ulang, dataset bernama `eval-data-<timestamp>` yang cocok dengan `evals/dataset.jsonl` masih ada di proyek, jadi bersihkan juga (lihat [Bersihkan](#clean-up)). Jangan jalankan ulang gate pull request secara terjadwal. Evaluasi berkelanjutan untuk produksi dibahas di [Pelajaran 12](../lesson-12-production-monitoring/README.md).

## Kembalikan

`rollback.md` adalah runbook-nya. Singkatnya: pengembalian adalah perubahan perutean, bukan deployment ulang. Pin endpoint ke versi terakhir yang baik dengan `azd ai agent endpoint update`, lalu verifikasi versi mana yang memberikan respons. Jangan terburu-buru menghapus versi yang bermasalah. Learn menegaskan bahwa penghapusan bukanlah pengembalian.

## Perkuat pipeline

| Praktik | Alasan |
| --- | --- |
| Pin setiap action ke SHA commit lengkap, dengan versinya di komentar pada bagian akhir | Tag dapat berubah. Tag yang disusupi akan berjalan di pipeline dengan izin Anda. |
| Biarkan Dependabot memperbarui pin | Lihat cuplikan di bawah. Ini memperbarui SHA dan komentar sekaligus. |
| Aktifkan kebijakan repositori yang mewajibkan SHA commit berpanjang penuh untuk action | Dengan demikian, platform akan menolak action yang tidak dipin, alih-alih mengandalkan peninjauan. |
| `permissions: {}` di bagian atas, lalu untuk setiap job | Job tidak mendapatkan apa pun yang tidak dimintanya. `id-token: write` hanya muncul pada job yang masuk ke Azure. |
| `persist-credentials: false` saat checkout | Token job tidak tertinggal di repositori yang di-checkout. |
| Jangan pernah menggunakan `pull_request_target` dengan kode dari pull request | Kode itu berjalan dengan rahasia. Template ini menggunakan `pull_request`. |
| Jangan pernah memasukkan `${{ github.event.* }}` teks ke dalam `run:` | Judul dan nama branch yang tidak tepercaya dapat menjadi kode shell. Teruskan melalui `env:`. |
| Jangan tampilkan `azd env get-values` atau `azd ai agent show` mentah | Keduanya mencakup ID dan endpoint. Tampilkan hanya dua bidang yang Anda perlukan. |
| Jauhkan ID dari blok langkah `env:` yang tidak dapat Anda sembunyikan | GitHub menampilkan nilai `env:` langkah di bagian atas log-nya, jadi template meneruskan ID run melalui file di `$RUNNER_TEMP`. |
| Tinjau perubahan pada `.github/workflows/` melalui Code Owners | Pull request dari repositori yang sama dapat mengubah alur kerja yang memperoleh akses ke Azure. Persetujuan untuk `evaluation` lingkungan adalah kontrol kedua. |

Dependabot hanya membaca alur kerja di bawah `.github/workflows/`, jadi salin dulu templatenya. Simpan ini sebagai `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Pemecahan masalah

| Gejala | Penyebab | Perbaikan |
| --- | --- | --- |
| `azure/login` gagal dengan `AADSTS70021`, tidak ada catatan identitas federasi yang cocok | Subjek OIDC job tidak memiliki kredensial federasi. Job yang menggunakan `environment:` memakai subjek lingkungan, dan `azd pipeline config` tidak membuatnya. | Tambahkan kredensial untuk `repo:<owner>/<repo>:environment:<name>` ([langkah 3](#add-the-environment-credentials)). |
| `azure/login` tidak bisa mendapatkan token ID | Job tidak memiliki `id-token: write`. | Tambahkan izin hanya ke job tersebut. |
| `azd deploy` atau `azd ai agent delete` gagal dengan kesalahan otorisasi (biasanya HTTP 403) | Identitas tidak memiliki peran Foundry User atau Contributor pada proyek. | Tetapkan kedua peran pada cakupan proyek. |
| `azd ai agent show` gagal pada lingkungan azd yang baru | `show` membaca nilai yang `azd deploy` tulis ke lingkungan azd, dan runner baru belum memiliki nilai tersebut. | Jalankan `show` setelah `azd deploy` dalam job yang sama. `azd ai agent endpoint show` berfungsi pada lingkungan baru. |
| `azd ai agent doctor` (tanpa `--local-only`) gagal pada **Agen yang di-host aktif** | Agen belum di-deploy ke proyek tersebut. | Jalankan `azd deploy`. Pipeline hanya menggunakan `--local-only` sebelum melakukan deployment. |
| "Berhenti jika commit yang lebih baru telah masuk" | Anda menyetujui atau menjalankan ulang run yang lebih lama. | Setujui run terbaru. Pengembalian dilakukan dengan mengubah pin, bukan menjalankan ulang ([rollback.md](rollback.md)). |
| Kasus smoke gagal pada `contains_any` | Bisa jadi ada regresi sungguhan atau redaksinya berubah. | Baca balasan di log job, jalankan kasus yang sama dari laptop Anda ([langkah 2](#step-2-replay-the-smoke-cases)), lalu perbaiki instruksi atau perluas kata-katanya. |
| Evaluasi memiliki `errored` baris | Pemetaan respons default menghasilkan kesalahan pada baris pemanggilan alat. | Petakan `response` ke `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` gagal | Run pertama memerlukan nama evaluasi dan `--path`. | Teruskan namanya, seperti yang dilakukan alur kerja. |
| Langkah gate keluar dengan kode 2 | Terjadi pelanggaran kualitas (lihat [Kode keluar](#exit-codes)). | Baca tabel ringkasan job, lalu perbaiki agen atau ambang batasnya. |
| `azd ai eval` memperingatkan bahwa status ekstensi tidak dapat dibaca | `delete` dijalankan di luar proyek azd. Peringatan ini tidak berbahaya. | Abaikan. Pastikan evaluasi sudah dihapus. |
| Evaluasi mendapatkan HTTP 429 | Kuota deployment penilai telah habis. | Tunggu dan jalankan ulang, tingkatkan kuota, atau gunakan deployment terpisah untuk CI. |
| "Tidak ada tes/test_*.py" error | Agen tidak memiliki pengujian unit. | Tambahkan pengujian. Pipeline tanpa pengujian tidak memeriksa apa pun. |
| Agen tersisa bernama `<agent>-pr<number>-<run id>` | Langkah pembersihan tidak dijalankan. | Hapus melalui portal Foundry. |

## Bersihkan

Jika Anda membuat pipeline sungguhan untuk latihan, hapus apa pun yang Anda buat:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Perintah pertama menghapus agen yang dijelaskan oleh layanan `dev-onboarding` di `azure.yaml` , beserta semua versinya. Jalankan perintah tersebut di folder agen: azd mencari nama layanan di `azure.yaml`, sehingga nama agen yang berbeda dari nama layanan akan ditolak. Tambahkan `--version <number>` untuk menghapus satu versi. `azd ai eval delete` menghapus evaluasi dan run-nya, bukan dataset yang dibacanya. Dataset bernama `eval-data-<timestamp>` yang baris-barisnya cocok dengan `evals/dataset.jsonl` akan tetap ada di proyek, jadi buat daftarnya dan hapus juga. Perintah dataset berasal dari ekstensi Beta terpisah, dan `azure.ai.dataset` menjelaskan [Pelajaran 9](../lesson-9-agent-optimizer/README.md#clean-up) cara memasangnya, perintah-perintahnya, dan alasan untuk memeriksa baris dataset sebelum menghapus berdasarkan prefiksnya. Lalu hapus lingkungan di **Settings** > **Environments** serta variabel `AGENT_EVAL_ENABLED` , dan hapus alur kerja yang disalin. Menghapus pendaftaran aplikasi akan menghapus kredensial federasinya.

## Yang divalidasi

Diperiksa pada 10 Desember 2026 dengan azd 1.40.2, `azure.ai.agents` 1.3.1 dan `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Jalankan secara langsung** terhadap proyek Microsoft Foundry sementara, dengan menjalankan sendiri perintah yang dijalankan alur kerja menggunakan identitas pengembang:

- Mengadopsi `azure.yaml` Pelajaran 4 `azd ai agent init --template`ke folder kerja sementara dengan `azd deploy --no-prompt`.
- , lalu (Kelima kasus smoke)5 dari 5 berhasil [, baik melalui skrip runner di](#step-2-replay-the-smoke-cases) Langkah 2 [`rollback.md`](rollback.md)maupun sebagai permintaan biasa di
- , di bash dan PowerShell. `agent_reference.version`Mem-pin endpoint ke sebuah versi, men-deploy versi baru, mempromosikannya, memeriksa versi yang disajikan melalui `azd ai agent delete --version`.
- , mengembalikan versi sebelumnya, dan `.agentignore` Perubahan `.agentignore`, `azd package` : dengan `azure.yaml` Pelajaran 4 `azure.yaml` sendiri `azd deploy --no-prompt` menyertakan
- di dalam paket kode. Dengan `create`, `run start`, `run show --wait --fail-on`, `run output export`dikecualikan, mengubah pemilih versi dan menjalankan `delete`lagi tidak membuat versi baru.
- Gate evaluasi:
- `azd ai agent doctor --local-only` (, dan).

**Diperiksa secara offline:** `tests/test_agent_cicd.py` mengurai kedua alur kerja dan memeriksa pin, izin, pemicu, kasus uji singkat, file evaluasi, filter bukti, serta perintah dan flag dalam README ini. `actionlint` versi 1.7.12 tidak melaporkan masalah apa pun untuk kedua templat saat dijalankan dengan ShellCheck.

**Tidak dijalankan:**

- Proses GitHub-hosted, sehingga persetujuan lingkungan, login OIDC dari runner, perilaku konkurensi saat pekerjaan menunggu persetujuan, dan pengunggahan artefak belum diuji.
- `azd pipeline config` dan `az ad app federated-credential create`. Deskripsinya bersumber dari teks bantuan dan kode sumber azd.
- Action `microsoft/ai-agent-evals` tersebut.
- Kumpulan minimum peran Azure. Pengujian ulang menggunakan identitas pengembang.
- Apakah menghapus agen juga menghapus identitas agen Entra-nya.
- Proyek staging dan produksi yang terpisah. Pengujian ulang menggunakan satu proyek untuk kedua tahap.

## Sumber

- [Menyiapkan CI/CD untuk agen yang dihosting dengan Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (pratinjau)
- [Menyiapkan CI/CD untuk agen yang dihosting](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Cara menjalankan evaluasi dalam GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (pratinjau)
- [Menjalankan evaluasi agen dengan azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (pratinjau)
- [Ikhtisar ekstensi evaluasi Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Mempromosikan agen yang dihosting ke produksi dengan Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Mengelola agen yang dihosting](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Siklus hidup pengembangan agen di Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Agen yang dihosting di Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Jadwal penghentian model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Melakukan autentikasi ke Azure dari GitHub Actions menggunakan OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Menjelajahi dukungan Azure Developer CLI untuk CI/pipeline CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Catatan rilis azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Tentang penguatan keamanan dengan OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Mengelola lingkungan untuk deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referensi penggunaan aman](https://docs.github.com/en/actions/reference/security/secure-use)
- [Menjaga agar actions Anda tetap mutakhir dengan Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Menggunakan kondisi untuk mengontrol eksekusi pekerjaan](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) dan [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Langkah selanjutnya

- Pantau agen setelah dirilis: [Pelajaran 12: pemantauan produksi](../lesson-12-production-monitoring/README.md).
- Tingkatkan agen dari jejaknya sebelum rilis berikutnya: [Pelajaran 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Jalankan pekerjaan terjadwal pada agen Anda: [Pelajaran 10: rutinitas](../lesson-10-routines/README.md).
- Beri agen memori dan keterampilan: [Pelajaran 14: memori dan keterampilan](../lesson-14-memory-and-skills/README.md).
- Tinjau kembali deployment itu sendiri: [Pelajaran 4](../lesson-4-agentdeployment/README.md) dan [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->