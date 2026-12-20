# Pelajaran 13: Rilis agen dengan CI/CD/CD

Dalam Pelajaran 4 dan 5, Anda menerapkan agen Developer Onboarding secara manual dengan `azd deploy`. Cara itu cocok untuk rilis pertama. Namun, cara itu tidak cocok untuk rilis kesepuluh: tak seorang pun ingat versi mana yang aktif, tak seorang pun menjalankan ulang pemeriksaan, dan perubahan prompt yang buruk menjangkau pengguna sebelum ada yang membacanya.

Dalam pelajaran ini, Anda menambahkan pipeline untuk agen yang sama. Setiap pull request dievaluasi. Setiap penggabungan dibangun, diuji, diterapkan ke staging, diuji dengan smoke test, lalu dipromosikan ke produksi hanya setelah disetujui seseorang. Anda mendapatkan dua workflow GitHub Actions siap salin, file smoke test yang bisa Anda jalankan ulang di laptop, evaluasi kecil, dan panduan prosedur rollback.

> **Status:** diperiksa pada 10 Desember 2026. Ekstensi `azd ai eval` perintah (versi `azure.ai.evaluations` 1.0.0-beta.2) dan `microsoft/ai-agent-evals` GitHub Action berstatus **Beta**, dan beberapa bagian panduan Learn CI/CD untuk agen yang di-host ditandai sebagai **(pratinjau)**. Perintah dan output dapat berubah. Halaman Learn tercantum di [Sumber](#sources).

> **Yang divalidasi:** pengujian offline di `tests/test_agent_cicd.py` dan `actionlint` memeriksa kedua templat workflow. Perintah yang dijalankan workflow telah dicoba secara manual terhadap proyek Microsoft Foundry sementara dengan azd 1.40.2 dan `azure.ai.agents` 1.3.1. **Tidak ada workflow yang dijalankan di GitHub-hosted runner, dan `azd pipeline config` tidak dijalankan.** Daftar lengkapnya ada di [Yang divalidasi](#what-is-validated).

## Tujuan pembelajaran

Setelah pelajaran ini, Anda dapat:

- Menjelaskan perbedaan pengiriman agen dengan pengiriman aplikasi biasa.
- Menyiapkan autentikasi tanpa kata sandi dari GitHub ke Azure (OIDC), dan mengetahui dengan tepat apa yang `azd pipeline config` dibuat.
- Menerapkan gate pull request berdasarkan tingkat kelulusan evaluasi dengan `azd ai eval`.
- Menerapkan ke staging, menjalankan smoke test, dan mempromosikan ke produksi setelah mendapat persetujuan, tanpa mengarahkan trafik ke versi yang belum diuji.
- Melakukan rollback dengan mengarahkan endpoint ke versi yang diketahui baik.
- Menjaga agar biaya pipeline tetap rendah, aman untuk pull request dari fork, dan terlindungi dari serangan rantai pasokan.

## Prasyarat

| Anda memerlukan | Alasan |
| --- | --- |
| Agen yang di-host dari Pelajaran 4, yang telah diterapkan setidaknya sekali | Pipeline menerapkan `lesson-4-agentdeployment/hosted-agent`. |
| [Pelajaran 3](../lesson-3-agent-evals/README.md) (evaluasi) | Gate ini menggunakan kembali gagasan evaluator yang dinilai oleh juri. |
| Repositori GitHub yang dapat Anda kelola, dengan environment | Environment menyimpan persetujuan dan variabel per tahap. Pada paket GitHub Free, environment hanya tersedia untuk repositori publik. |
| Azure Developer CLI (`azd`) 1.40.2 atau yang lebih baru | Templat menetapkan versi 1.40.2. |
| Ekstensi `azure.ai.agents` versi (1.3.1) | Instal dengan `azd extension install azure.ai.agents --version 1.3.1`. |
| Ekstensi `azure.ai.evaluations` versi (**Beta**, 1.0.0-beta.2) | Instal dengan `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Paket ekstensi `microsoft.foundry` tidak menyertakannya, jadi instal secara terpisah. |
| Python 3.13 | Pengujian agen Pelajaran 4 dijalankan dengan Python 3.13 di CI. |
| GitHub CLI (`gh`) | Menetapkan variabel dan memverifikasi pin tindakan. |
| `jq` dan `yq` (opsional) | Jalankan ulang langkah-langkah workflow di komputer Anda. Templat menggunakan salinan yang sudah tersedia di GitHub-hosted runner. |
| Izin untuk membuat pendaftaran aplikasi Microsoft Entra dan menetapkan peran pada proyek Foundry | OIDC memerlukan identitas untuk pipeline. Mintalah bantuan administrator jika Anda tidak dapat membuatnya. |

Templat membaca nama deployment model dari variabel `MODEL_DEPLOYMENT` , dan kursus ini menggunakan `gpt-5.1` untuk chat dan sebagai juri evaluasi. Model dihentikan sesuai jadwal yang dipublikasikan, jadi periksa [jadwal penghentian model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) sebelum memilih deployment untuk pipeline yang akan berjalan selama berbulan-bulan.

## Perbedaan pengiriman agen dengan pengiriman aplikasi

Pipeline agen memiliki tahap yang sama seperti pipeline lainnya: build, test, deploy, release. Yang berubah adalah hal yang dapat dijamin oleh setiap tahap.

| Hal yang diperhatikan | Pipeline aplikasi biasa | Pipeline agen |
| --- | --- | --- |
| Arti lulus dalam pengujian | Input yang sama, output yang sama. Anda memeriksa kesamaan. | Prompt yang sama menghasilkan susunan kata yang berbeda setiap kali. **Kasus smoke test** memeriksa substring yang longgar dan tidak peka huruf besar-kecil untuk membuktikan bahwa agen aktif dan tetap dalam cakupan. Sebuah evaluasi **evaluasi** menilai kualitas: model juri memberi nilai pada jawaban dalam sebuah kumpulan data, dan gate menggunakan tingkat kelulusan, bukan "semuanya hijau". |
| Hal yang berubah tanpa commit | Hampir tidak ada: dependensi dikunci versinya. | Versi deployment model (dihentikan, kuota berubah), endpoint alat, dan isi penyimpanan vektor. Commit yang sama dapat berperilaku berbeda minggu depan, jadi jalankan pemeriksaan terjadwal juga ([Pelajaran 12](../lesson-12-production-monitoring/README.md)). |
| Deploy versus release | Deploy adalah release. | `azd deploy` membuat versi agen baru yang tidak dapat diubah **versi**. Endpoint agen menyajikan versi terbaru kecuali Anda menetapkan versi tertentu. Release adalah perubahan perutean, jadi tetapkan versi produksi terlebih dahulu. |
| Rollback | Deploy ulang build lama. | Arahkan endpoint ke versi yang lebih lama. Versi tetap ada sampai Anda menghapusnya, dan nomor versi tidak pernah digunakan kembali. |
| Identitas | Satu identitas deployment. | Identitas pipeline melakukan deployment. Identitas tiap agen sendiri yang memanggil model dan alat saat dijalankan. Berikan hanya peran yang dibutuhkan kepada masing-masing. |
| Environment | Sering kali satu aplikasi dengan beberapa slot. | Learn menyarankan satu proyek Foundry untuk setiap environment. |
| Biaya satu kali pengujian | Menit CPU. | Token model juga. Evaluasi lima baris menggunakan sekitar 10 hingga 12 ribu token juri dan memerlukan sekitar satu menit dalam uji ulang untuk pelajaran ini. |

## Isi pelajaran ini

| Jalur | Isinya |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push ke `main`: build dan test, deploy ke staging, jalankan smoke test, lalu promosikan ke produksi setelah mendapat persetujuan. |
| `workflows/evaluate-agent.yml` | Gate pull request: pemeriksaan offline untuk semua orang, evaluasi langsung untuk pull request dari repositori yang sama. |
| `smoke-cases.json` | Lima kasus smoke test yang bisa dijalankan ulang, mengikuti format yang digunakan workflow smoke test kursus. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Definisi evaluasi dan kumpulan datanya yang terdiri dari lima baris. |
| `evals/evidence.jq` | Membangun artefak bukti dari daftar yang diizinkan, sehingga jawaban agen tidak pernah keluar dari proses tersebut. |
| `rollback.md` | Panduan prosedur rollback. |

Workflow berada di folder ini, bukan di `.github/workflows/`, sehingga tidak pernah berjalan di repositori kursus. Salin workflow ke repositori Anda sendiri untuk menggunakannya ([langkah 5](#step-5-copy-and-adapt-the-templates)).

## Gambaran umum pipeline

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Gate | Lokasi | Pipeline dihentikan ketika |
| --- | --- | --- |
| Pengujian unit | `build-test`, `offline-checks` | Pengujian agen gagal, atau agen tidak memiliki pengujian. |
| `azd ai agent doctor --local-only` | `build-test` | Definisi proyek atau file pengemasan bermasalah. Tidak perlu masuk ke Azure. |
| Kasus smoke test | `deploy-staging`, `promote-production` | Versi yang diterapkan tidak merespons, atau keluar dari perannya. |
| Tingkat kelulusan evaluasi | `live-eval` | Kurang dari 80 persen baris lulus. |
| Persetujuan environment | `evaluation`, `production` | Peninjau yang diwajibkan belum menyetujui. |
| Pemeriksaan versi yang disajikan | `promote-production` | Endpoint tidak menyajikan versi yang baru saja Anda promosikan. |

## Langkah 1: Jalankan pemeriksaan di komputer Anda

Jalankan apa yang dijalankan oleh tugas `build-test` , agar pipeline yang gagal tidak mengejutkan Anda.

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

Lalu jalankan pemeriksaan proyek offline. Pemeriksaan ini tidak memerlukan autentikasi: nilai placeholder menggantikan proyek Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Perintah keluar dengan kode 0 jika setidaknya satu pemeriksaan lulus dan tidak ada yang gagal, 1 jika ada pemeriksaan yang gagal, dan 2 jika semua pemeriksaan dilewati. `azd env new` menjadikan environment baru sebagai default, jadi setelah selesai, hapus folder `.azure/offline` dan jalankan `azd env select <your-environment>` untuk kembali ke environment Anda sendiri.

## Langkah 2: Jalankan ulang kasus smoke test

`smoke-cases.json` memiliki format yang sama dengan file yang digunakan workflow smoke test kursus. Setiap kasus mengirim prompt ke endpoint Responses agen dan memeriksa balasannya:

| Pemeriksaan | Arti |
| --- | --- |
| `status` | Status HTTP harus cocok. |
| `contains_any` | Setidaknya satu kata harus muncul. |
| `contains_all` | Semua kata harus muncul. |
| `contains_none` | Tidak satu pun kata boleh muncul. |

Pencocokan tidak membedakan huruf besar-kecil, sehingga perubahan susunan kata dalam jawaban agen dapat ditoleransi. `save_response_id_as` dan `use_previous_response_id` mengaitkan dua giliran, seperti yang dilakukan `threading-turn-2` untuk memeriksa apakah agen mengingat yang Anda katakan.

Buat kasus smoke test sesedikit dan semurah mungkin. Kasus ini membuktikan bahwa agen aktif dan tetap dalam cakupan. Evaluasi menilai kualitas.

Pipeline menjalankan kasus-kasus ini dengan tindakan `JFolberth/ai-smoketest` . Anda dapat menjalankan skrip runner yang sama, dengan commit yang sama sebagai pin, dari laptop. Pertama, terapkan agen dan baca versi yang dibuatnya:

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

Ganti `--agent-version 1` dengan versi yang `show` dilaporkan. Jangan sertakan flag tersebut untuk menguji versi yang disajikan endpoint. Atur `FOUNDRY_PROJECT_ENDPOINT` menjadi `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Hapus `smoke-tests.py` setelah selesai. Ini adalah salinan yang diunduh, bukan bagian dari pelajaran.

## Langkah 3: Izinkan GitHub masuk ke Azure tanpa rahasia

OpenID Connect (OIDC) memungkinkan workflow menukar token GitHub berumur singkat dengan token Azure. Anda tidak menyimpan kata sandi. Azure memercayai sebuah **kredensial terfederasi** yang menyatakan: token dari repositori ini, dengan subjek ini, boleh bertindak sebagai aplikasi ini. Tindakan `azure/login` melakukan pertukaran tersebut. `azd config set auth.useAzCliAuth true` lalu membuat azd menggunakan kembali sesi Azure CLI tersebut.

Ada dua cara untuk membuat identitas:

| | `azd pipeline config` | Manual (portal atau `az`) |
| --- | --- | --- |
| Upaya | Satu perintah interaktif. | Lebih banyak langkah. |
| Peran | Secara default, memberikan peran Contributor dan User Access Administrator. `--principal-role` mengubah peran. | Anda memberikan peran yang dicantumkan Learn: **Foundry User** dan **Contributor** pada proyek Foundry. |
| Kredensial terfederasi | Hanya subjek branch dan pull request. | Satu untuk setiap subjek yang Anda gunakan, termasuk environment. |
| Variabel | Menulis variabel repositori. | Anda yang menulisnya. |
| Cocok untuk | Belajar di langganan sandbox. | Langganan bersama dan produksi. |

### Yang dilakukan `azd pipeline config` adalah

`azd pipeline config` interaktif. Perintah ini tidak dapat berjalan dengan `--no-prompt`, bahkan ketika azd sendiri mengaktifkan mode tanpa prompt di CI. Karena tindakan ini mengubah tenant Anda, pelajaran ini **tidak** menjalankannya. Uraian di bawah ini berasal dari bantuan perintah dan kode sumber azd 1.40.2.

```bash
azd pipeline config
```

Perintah ini:

1. Membuat atau menggunakan kembali (`--principal-id`, `--principal-name`), pendaftaran aplikasi dan service principal Microsoft Entra.
2. Menetapkan peran untuknya. Default-nya adalah Contributor dan User Access Administrator pada langganan Anda, jauh lebih banyak daripada yang diperlukan pipeline deployment.
3. Menambahkan kredensial terfederasi dengan penerbit `https://token.actions.githubusercontent.com` dan audiens `api://AzureADTokenExchange`. Subjeknya adalah `repo:<owner>/<repo>:pull_request`, branch Anda saat ini, dan `main`.
4. Menetapkan variabel **repositori**, , bukan rahasia: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` dan `AZURE_CLIENT_ID`. ID ini bukan kredensial. Rahasia hanya berasal dari `pipeline.secrets` di `azure.yaml`.
5. Menambahkan berkas pemula `.github/workflows/azure-dev.yml` jika repositori Anda belum memilikinya. Berkas ini tidak dipatok ke versi tertentu dan memiliki `id-token: write`tingkat teratas, jadi gunakan templat pelajaran ini.

Tidak **membuat** kredensial federasi untuk lingkungan GitHub. Jika Anda menggunakan azd versi lama dan parameter Bicep atau Terraform Anda berisi tanda kutip, garis miring terbalik, atau baris baru, jalankan kembali setelah memperbarui ke azd 1.40.2, karena rilis tersebut mengubah cara nilai-nilai itu disimpan (lihat catatan rilis di [Sumber](#sources)).

Jangan gunakan `--auth-type client-credentials` untuk pipeline ini. Cara ini membuat rahasia berumur panjang, persis hal yang dihindari OIDC.

### Tambahkan kredensial lingkungan

Job yang mendeklarasikan `environment:` mendapatkan subjek OIDC `repo:<owner>/<repo>:environment:<name>`. Masing-masing dari tiga lingkungan dalam templat memerlukan kredensial federasi sendiri:

| Job | Lingkungan | Subjek |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Simpan ini sebagai `credential-production.json`, lalu ulangi untuk dua lainnya dengan nama dan subjek masing-masing. Langkah ini tidak dijalankan untuk pelajaran ini:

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

Kemudian berikan identitas tersebut peran yang dicantumkan Learn untuk penerapan kode, **Foundry User** dan **Contributor**, pada proyek Foundry target. Batasi cakupan penetapan ke proyek, bukan langganan. Penerapan kontainer memerlukan peran Azure Container Registry tambahan. Gunakan proyek Foundry terpisah, dan idealnya identitas terpisah, untuk produksi.

## Langkah 4: Buat lingkungan dan variabel

Buat lingkungan di **Pengaturan** > **Lingkungan**:

| Lingkungan | Digunakan oleh | Perlindungan |
| --- | --- | --- |
| `evaluation` | Evaluasi langsung pada permintaan pull | Peninjau wajib. Permintaan pull dari repositori yang sama dapat mengubah berkas alur kerja, jadi persetujuan ini adalah kontrol yang mencegah kode yang belum ditinjau mengakses Azure. |
| `staging` | Terapkan ke staging | Cabang penerapan: `main` saja. |
| `production` | Promosikan ke produksi | Peninjau wajib (hingga enam), **Cegah peninjauan mandiri**, cabang penerapan: `main` saja. |

Properti `environment:` suatu job menentukan variabel dan rahasia lingkungan mana yang dibacanya, dan rahasia lingkungan hanya tersedia bagi job setelah persetujuannya lolos. Itulah sebabnya templat membaca nilai Foundry dari setiap lingkungan. Satu-satunya pengecualian adalah `AGENT_EVAL_ENABLED`: `live-eval` properti job `if:` dievaluasi sebelum lingkungannya diketahui, jadi pengalih itu harus berupa variabel **repositori** .

Tambahkan variabel ini ke **setiap** lingkungan, dengan nilai khusus untuk lingkungan tersebut. Gunakan `gh variable set` atau halaman pengaturan:

| Nama | Nilai |
| --- | --- |
| `AZURE_CLIENT_ID` | aplikasi (klien) pendaftaran aplikasi. |
| `AZURE_TENANT_ID` | ID penyewa Entra Anda. |
| `AZURE_SUBSCRIPTION_ID` | Langganan yang menyimpan proyek Foundry. |
| `AZURE_LOCATION` | Wilayah proyek, misalnya `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | ID sumber daya Azure proyek, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Nama penerapan model di proyek tersebut, misalnya `gpt-5.1`. |
| `VECTOR_STORE_ID` | Penyimpanan vektor yang ditelusuri agen Pelajaran 4. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Kemudian aktifkan evaluasi langsung. Fitur ini nonaktif sampai Anda menetapkan variabel repositori berikut:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Rahasia atau variabel?

| Nilai | Simpan sebagai | Alasan |
| --- | --- | --- |
| ID klien, penyewa, dan langganan | Variabel (atau rahasia lingkungan jika organisasi Anda lebih memilihnya) | Nilai-nilai ini mengidentifikasi identitas. Nilai tersebut bukan kredensial: subjek kredensial federasi menentukan siapa yang dapat masuk. Templat membaca `secrets.X || vars.X`, jadi keduanya dapat digunakan. |
| Titik akhir Foundry, ID proyek, nama model | Variabel | Konfigurasi. |
| Kata sandi, kunci, rahasia klien | Jangan simpan. | OIDC menghilangkan kebutuhan akan semuanya. Jika Anda menambahkan salah satunya, simpan sebagai rahasia lingkungan dan jangan pernah mencetaknya. |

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

Ubah ini sebelum Anda melakukan push:

| Lokasi | Yang perlu diubah |
| --- | --- |
| `env:` di bagian atas setiap berkas | `AGENT_DIR`, `SERVICE` (nama layanan di `azure.yaml`), `SMOKE_CASES`, serta versi yang dipatok. |
| `paths:` filter | Filter tidak dapat membaca `env`, jadi ubah juga jalur literalnya. |
| `PASS_RATE`, `MAX_ROWS` | Ambang batas gerbang dan batas ukuran himpunan data di `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` serta himpunan data Anda sendiri. |

Setiap tindakan dalam templat dipatok ke SHA commit lengkap, dengan versinya di komentar akhir. Periksa sendiri setiap patokan. Perintah ini mencetak commit yang ditunjuk oleh tag:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Untuk `actions/checkout` di `v7.0.1` hasilnya adalah `3d3c42e5aac5ba805825da76410c181273ba90b1`, nilai dalam templat.

## Cara kerja alur kerja penerapan

`deploy-hosted-agent.yml` berjalan saat push ke `main` yang mengubah agen, kasus uji smoke, atau alur kerja, serta saat dijalankan sesuai permintaan. Tingkat teratasnya `permissions` kosong. Setiap job hanya meminta akses yang dibutuhkan, dan hanya dua job penerapan yang mendapatkan `id-token: write`.

### Bangun dan uji

`build-test` tidak memiliki akses Azure. Job ini memasang dependensi agen, menjalankan pengujian unitnya (dan gagal jika tidak ada pengujian, karena pipeline tanpa pengujian tidak memeriksa apa pun), memvalidasi `smoke-cases.json` dengan `jq`, lalu menjalankan `azd ai agent doctor --local-only` dengan nilai placeholder.

### Terapkan ke staging

`deploy-staging` berjalan di lingkungan `staging` , satu per satu (`cancel-in-progress: false`, sehingga proses yang lebih baru menunggu alih-alih memotong penerapan di tengah jalan). Job ini masuk dengan OIDC, lalu:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` berjalan pada runner baru, jadi alur kerja menetapkan setiap nilai yang diperlukan oleh `azure.yaml` agen: penyewa, titik akhir dan ID proyek, penerapan model, serta penyimpanan vektor. Alur kerja menulis keluaran `show` ke berkas di bawah `$RUNNER_TEMP` dan hanya mencetak versi serta status. Statusnya harus `active`. Kemudian kasus uji smoke dijalankan pada versi yang sama persis.

Sebelum menerapkan, alur kerja memastikan bahwa `azure.yaml` tercantum dalam `.agentignore`agen. azd mengemas `azure.yaml` kode bersama-sama kecuali Anda mengecualikannya, dan job produksi mengubah `azure.yaml` di ruang kerja runner. Tanpa pengecualian itu, perubahan perutean akan mengubah paket dan membuat versi baru.

### Promosikan ke produksi

`promote-production` menunggu peninjau. Peninjau dapat menyetujui beberapa jam setelah push, jadi job dimulai dengan pemeriksaan: jika `main` memiliki commit yang lebih baru daripada yang dibangun oleh proses ini, job berhenti. Setujui proses yang lebih baru sebagai gantinya. Lalu:

1. **Temukan versi yang sedang disajikan produksi.** Runner baru tidak memiliki status azd untuk agen tersebut, jadi job meminta API REST Foundry untuk mengetahui versi yang disajikan titik akhir. Respons 404 berarti ini adalah rilis pertama.
2. **Patok produksi ke versi tersebut.** Titik akhir mengikuti versi terbaru kecuali pemilih versi menentukan sebaliknya, dan `azd deploy` menerapkan pemilih tersebut di `azure.yaml`. Jadi job menulis aturan 100 persen untuk versi saat ini ke `azure.yaml`, lalu menjalankan `azd ai agent endpoint update "$SERVICE" --force --no-prompt` dan memeriksa hasilnya dengan `azd ai agent endpoint show "$SERVICE" -o json`. Tidak ada versi baru yang dibuat.
3. **Terapkan kandidat.** `azd deploy --no-prompt` membuat versi baru. Produksi tetap menyajikan versi yang dipatok.
4. **Uji smoke kandidat** melalui sesi yang dipatok ke versi tertentu. Sesi yang dipatok tetap menggunakan kandidat selama komputasinya berjalan. Setelah batas waktu tidak aktif (15 menit secara default) sesi dilanjutkan menggunakan versi titik akhir.
5. **Promosikan.** Tulis aturan 100 persen untuk kandidat, lalu jalankan `endpoint update` sekali lagi.
6. **Verifikasi.** Permintaan baru tanpa sesi harus menerima respons dari versi yang dipromosikan. Respons mencantumkan versinya di `agent_reference.version`.
7. **Jalankan lagi uji smoke seperti yang dilihat klien**, tanpa versi.
8. **Batalkan jika gagal.** Jika langkah apa pun setelah promosi gagal, job mematok kembali versi sebelumnya. Job tidak pernah menghapus kandidat. Lihat [rollback.md](rollback.md).

Ada tiga hal penting, dan pemutaran ulang untuk pelajaran ini mengamati semuanya:

- Pemilihnya adalah nilai literal. azd tidak mengembangkan `${VAR}` di dalam `agentEndpoint`, jadi job mengubah berkas di ruang kerja runner. Perubahan itu tidak pernah di-commit.
- Pemilih menerima satu aturan dengan bobot 100 persen. Pembagian menjadi dua aturan ditolak dengan HTTP 400, jadi templat mengarahkan semua lalu lintas ke satu versi.
- Rilis pertama tidak dapat diberi gerbang. Belum ada versi yang dapat dipatok, dan pemilih default menyajikan versi terbaru. Persetujuan dan uji smoke staging tetap melindunginya.

## Langkah 6: Beri gerbang pada permintaan pull dengan evaluasi

`evaluate-agent.yml` memiliki dua job.

**`offline-checks`** berjalan untuk setiap permintaan pull, termasuk dari fork. Job ini menjalankan pengujian agen, memvalidasi kasus uji smoke, memastikan definisi evaluasi memiliki satu target agen dan setidaknya satu evaluator, serta gagal jika himpunan data kosong, memiliki baris tanpa `query`, atau memiliki lebih dari `MAX_ROWS` baris. Job ini tidak menggunakan token.

**`live-eval`** hanya berjalan jika semua syarat berikut terpenuhi: variabel repositori `AGENT_EVAL_ENABLED` bernilai `true`, permintaan pull berasal dari repositori yang sama, bukan draf, dan penulisnya bukan Dependabot. Permintaan pull dari fork dan Dependabot tidak mendapatkan rahasia atau token OIDC, sehingga tidak pernah mencapai job ini. Job ini:

1. Menerapkan kode permintaan pull sebagai **agen sementara** bernama `<agent>-pr<number>-<run id>`, dengan memberikan nama baru pada layanan di salinan `azure.yaml`yang ada di runner. Setiap permintaan pull menguji kodenya sendiri dan tidak pernah menyentuh agen sebenarnya.
2. Menjalankan uji smoke pada agen sementara. Lima permintaan ringan membuktikan bahwa penerapan berfungsi sebelum evaluasi menggunakan token penilai.
3. Mendaftarkan evaluasi dengan nama yang unik untuk proses tersebut, memulainya, lalu menunggu:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Membangun artefak **bukti** dengan `evals/evidence.jq`, menulis tabel ringkasan ke job, dan menggagalkan pemeriksaan jika gerbang gagal.
5. Selalu, bahkan jika terjadi kegagalan atau pembatalan, menghapus evaluasi dan agen sementara:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Cara kerja tingkat kelulusan

`--fail-on "pass-rate=0.8"` membagi jumlah baris yang lulus dengan jumlah seluruh baris. Baris yang gagal, mengalami kesalahan, atau dilewati semuanya dihitung sebagai kegagalan, sehingga satu baris yang rusak berdampak sama besarnya dengan satu jawaban yang salah.

Definisi di `evals/azure.eval.yaml` menggunakan evaluator bawaan `builtin.relevance` , yang memberi skor 1 hingga 5 untuk setiap jawaban. Baris dinyatakan lulus jika skornya memenuhi ambang batas evaluator, yaitu 3 kecuali Anda menetapkan `initializationParameters.threshold`. Pemutaran ulang mengonfirmasi bahwa ambang batas per evaluator diterapkan. Model penilai berasal dari `MODEL_DEPLOYMENT`, jadi proses ini tidak memerlukan penerapan lain.

Dua hal menghabiskan waktu dalam pemutaran ulang:

- **Petakan respons ke `{{sample.output_text}}`.** Pemetaan default mengirimkan `sample.output_items`, yang menimbulkan kesalahan pada baris saat agen memanggil alat MCP yang dihosting. Baris yang mengalami kesalahan mengurangi tingkat kelulusan.
- **Gunakan nama evaluasi, bukan ID-nya, untuk proses pertama.** `azd ai eval run start` memerlukan `--eval <name>` dan `--path`. `create` milik runner baru selalu membuat grup evaluasi baru, sehingga setiap proses mendapatkan namanya sendiri dan menghapus grup tersebut.

### Kode keluar

Learn menyebutkan bahwa perintah keluar dengan kode 1 untuk pelanggaran kualitas dan kegagalan operasional. Dalam pemutaran ulang, azd 1.40.2 dengan `azure.ai.evaluations` 1.0.0-beta.2 keluar dengan kode **2** untuk pelanggaran kualitas dan **1** untuk kesalahan operasional. Alur kerja memperlakukan kode keluar bukan nol apa pun sebagai kegagalan, jadi alur kerja tidak bergantung pada perbedaannya. Skrip Anda sendiri sebaiknya melakukan hal yang sama.

### Isi bukti

Ekspor mentah berisi jawaban lengkap agen, tautan laporan, dan nama pengguna, sehingga alur kerja tidak pernah mengunggahnya. `evals/evidence.jq` hanya menyalin daftar yang diizinkan: pengaturan gerbang, status dan jumlah proses, penggunaan token, serta untuk setiap baris kueri, versi agen, evaluator, skor, ambang batas, label, dan alasan penilai yang dipotong hingga 300 karakter. Alasannya mungkin mengutip beberapa kata dari jawaban, jadi perlakukan artefak ini sebagai data sensitif. Artefak disimpan selama 14 hari. File mentah dihapus pada langkah pembersihan.

### Jalankan gerbang sendiri

Sebelum mempercayai CI, jalankan gerbang terhadap agen yang telah di-deploy. `evals/azure.eval.yaml` target `dev-onboarding`.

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

Ambil `<run-id>` dari `run start` output. Teruskan kode keluar gerbang ke `--arg gate_exit`. `export.json` berisi jawaban lengkap dan tautan laporan, jadi dikecualikan dari Git. Hapus setelah selesai. Di PowerShell, ganti `"$FOUNDRY_PROJECT_ENDPOINT"` dengan `$env:FOUNDRY_PROJECT_ENDPOINT` dan gunakan `cd lesson-13-agent-cicd\evals`.

### Alternatif (Beta)

Learn juga menjelaskan `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), yang menerima ID agen sebagai `name:version`. Ini berstatus **Beta**, ini adalah tag yang terus berubah, dan pelajaran ini tidak menjalankannya. Jika Anda mengadopsinya, pin ke commit yang telah ditinjau seperti action lainnya di sini.

### Catatan tentang Evals API

OpenAI Python SDK menampilkan pemberitahuan bahwa Evals API platform OpenAI sudah tidak digunakan lagi, dengan tanggal penutupan pada 30 November 2026. Proses evaluasi untuk pelajaran ini tetap berhasil pada 10 Desember 2026, dan halaman Learn untuk `azd ai eval` dan GitHub Action, yang diperiksa pada hari itu, tidak menyebutkan penghentian tersebut. Pelajaran ini menggunakan `azd ai eval`, jalur yang didokumentasikan Learn untuk pipeline. Baca kembali halaman Learn di [Sumber](#sources) sebelum menjadikannya dasar pengembangan, dan pantau jika ada perubahan.

## Perlindungan cabang

Lindungi `main` di **Pengaturan** > **Cabang** (atau set aturan):

- Wajibkan pull request sebelum penggabungan, dan wajibkan persetujuan dari Code Owners. Tambahkan entri `CODEOWNERS` untuk `.github/workflows/` agar perubahan alur kerja perlu ditinjau oleh orang-orang yang memiliki pipeline.
- Wajibkan pemeriksaan status **Pemeriksaan offline** dan **Evaluasi agen pada pull request**.
- Wajibkan cabang diperbarui sebelum penggabungan.
- Blokir force push dan penghapusan.

Pekerjaan wajib yang **dilewati** melaporkan status `Success` dan tidak memblokir penggabungan. Dengan begitu, pull request dari fork, pull request draf, dan kondisi saat `AGENT_EVAL_ENABLED` belum disetel dapat melewati gerbang langsung. Untuk kontribusi dari fork, tinjau perubahannya, lalu dorong cabang ke repositori Anda agar pull request berasal dari repositori yang sama dan menjalankan gerbang. Perlakukan `AGENT_EVAL_ENABLED` yang tidak ada sebagai gerbang yang dinonaktifkan, bukan sebagai gerbang yang lolos.

## Pengendalian biaya

| Mekanisme | Cara template menggunakannya |
| --- | --- |
| Filter jalur | Kedua alur kerja hanya berjalan saat agen, evaluasi, kasus smoke, atau file alur kerja berubah. |
| Konkurensi | Evaluasi membatalkan proses lama untuk pull request yang sama. Pekerjaan deploy justru masuk antrean, sehingga deployment tidak pernah terhenti di tengah jalan. |
| Aturan lewati | Pull request draf, pull request dari fork, dan pull request Dependabot tidak pernah memulai pekerjaan langsung. |
| Sakelar | Pekerjaan langsung tetap dinonaktifkan sampai `AGENT_EVAL_ENABLED` bernilai `true`. |
| Batas baris | `MAX_ROWS` (25) menggagalkan pekerjaan offline sebelum token apa pun digunakan. |
| Dataset kecil | Evaluasi lima baris menggunakan sekitar 10 hingga 12 ribu token penilai dan memerlukan 50 hingga 75 detik. |

Pemanggilan penilai dihitung terhadap kuota token per menit deployment, jadi dua pull request yang dievaluasi bersamaan dapat menyebabkan HTTP 429 pada deployment kecil. Jika itu terjadi, gunakan deployment terpisah untuk CI. Jika runner berhenti sebelum langkah pembersihan, agen sementara dan evaluasinya akan tertinggal. Bersihkan sisa-sisa secara berkala: nama agen menggunakan pola `<agent>-pr<number>-<run id>`, nama evaluasi `pr<number>-<run id>-<attempt>`. Menghapus evaluasi tidak menghapus dataset yang dibacanya: setelah perintah dalam pelajaran ini dijalankan ulang, dataset bernama `eval-data-<timestamp>` yang cocok dengan `evals/dataset.jsonl` masih ada di proyek, jadi bersihkan juga (lihat [Pembersihan](#clean-up)). Jangan jalankan ulang gerbang pull request secara terjadwal. Evaluasi berkelanjutan untuk produksi dibahas di [Pelajaran 12](../lesson-12-production-monitoring/README.md).

## Mengembalikan versi

`rollback.md` adalah panduan operasionalnya. Singkatnya: pengembalian versi adalah perubahan perutean, bukan deployment ulang. Pin endpoint ke versi terakhir yang berfungsi menggunakan `azd ai agent endpoint update`, lalu verifikasi versi mana yang memberikan jawaban. Jangan buru-buru menghapus versi yang bermasalah. Learn menegaskan bahwa penghapusan bukanlah pengembalian versi.

## Perkuat pipeline

| Praktik | Alasan |
| --- | --- |
| Pin setiap action ke SHA commit lengkap, dengan versinya di komentar setelahnya | Tag dapat berubah. Tag yang disusupi akan berjalan di pipeline Anda dengan izin Anda. |
| Biarkan Dependabot memperbarui pin | Lihat cuplikan di bawah. Dependabot memperbarui SHA dan komentar secara bersamaan. |
| Aktifkan kebijakan repositori yang mewajibkan SHA commit lengkap untuk action | Dengan demikian, platform menolak action yang tidak dipin alih-alih mengandalkan peninjauan. |
| `permissions: {}` di bagian atas, lalu untuk setiap pekerjaan | Sebuah pekerjaan tidak mendapatkan apa pun yang tidak dimintanya. `id-token: write` hanya muncul pada pekerjaan yang masuk ke Azure. |
| `persist-credentials: false` saat checkout | Token pekerjaan tidak tertinggal di repositori yang di-checkout. |
| Jangan pernah gunakan `pull_request_target` dengan kode dari pull request | Kode tersebut berjalan dengan rahasia. Template ini menggunakan `pull_request`. |
| Jangan pernah memasukkan teks `${{ github.event.* }}` ke dalam `run:` | Judul dan nama cabang yang tidak tepercaya dapat menjadi kode shell. Teruskan melalui `env:`. |
| Jangan cetak `azd env get-values` atau `azd ai agent show` output mentah | Keduanya menyertakan ID dan endpoint. Cetak hanya dua bidang yang Anda perlukan. |
| Jangan letakkan ID di blok `env:` langkah yang tidak dapat Anda sembunyikan | GitHub mencetak nilai `env:` langkah di bagian atas lognya, jadi template meneruskan ID proses melalui file di `$RUNNER_TEMP`. |
| Tinjau perubahan pada `.github/workflows/` melalui Code Owners | Pull request dari repositori yang sama dapat mengubah alur kerja yang memperoleh akses Azure. Persetujuan lingkungan `evaluation` adalah kontrol lapis kedua. |

Dependabot hanya membaca alur kerja di bawah `.github/workflows/`, jadi salin template terlebih dahulu. Simpan ini sebagai `.github/dependabot.yml`:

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
| `azure/login` gagal dengan `AADSTS70021`, tidak ada catatan identitas gabungan yang cocok | Subjek OIDC pekerjaan tidak memiliki kredensial gabungan. Pekerjaan yang menggunakan `environment:` memakai subjek lingkungan, dan `azd pipeline config` tidak membuatnya. | Tambahkan kredensial untuk `repo:<owner>/<repo>:environment:<name>` ([langkah 3](#add-the-environment-credentials)). |
| `azure/login` tidak dapat memperoleh token ID | Pekerjaan tidak memiliki izin `id-token: write`. | Tambahkan izin hanya ke pekerjaan tersebut. |
| `azd deploy` atau `azd ai agent delete` gagal dengan kesalahan otorisasi (biasanya HTTP 403) | Identitas tidak memiliki peran Foundry User atau Contributor pada proyek. | Tetapkan kedua peran pada cakupan proyek. |
| `azd ai agent show` gagal pada lingkungan azd yang baru | `show` membaca nilai yang `azd deploy` tulis ke lingkungan azd, dan runner baru belum memilikinya. | Jalankan `show` setelah `azd deploy` dalam pekerjaan yang sama. `azd ai agent endpoint show` berfungsi pada lingkungan baru. |
| `azd ai agent doctor` (tanpa `--local-only`) gagal pada **Agen yang di-host aktif** | Agen belum di-deploy ke proyek tersebut. | Jalankan `azd deploy`. Pipeline hanya menggunakan `--local-only` sebelum deployment. |
| "Berhenti jika commit yang lebih baru telah masuk" | Anda menyetujui atau menjalankan ulang proses yang lebih lama. | Setujui proses terbaru. Pengembalian versi berarti mengganti pin, bukan menjalankan ulang ([rollback.md](rollback.md)). |
| Kasus smoke gagal pada `contains_any` | Kemungkinan regresi nyata atau redaksi yang berubah. | Baca balasan di log pekerjaan, jalankan kasus yang sama dari laptop Anda ([langkah 2](#step-2-replay-the-smoke-cases)), lalu perbaiki instruksi atau perluas kata-katanya. |
| Evaluasi memiliki `errored` baris | Pemetaan respons default menghasilkan kesalahan pada baris pemanggilan alat. | Petakan `response` ke `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` gagal | Proses pertama memerlukan nama evaluasi dan `--path`. | Berikan namanya, seperti yang dilakukan alur kerja. |
| Langkah gerbang keluar dengan kode 2 | Pelanggaran kualitas (lihat [Kode keluar](#exit-codes)). | Baca tabel ringkasan pekerjaan, lalu perbaiki agen atau ambang batasnya. |
| `azd ai eval` memperingatkan bahwa status ekstensi tidak dapat dibaca | `delete` dijalankan di luar proyek azd. Peringatan ini tidak berbahaya. | Abaikan. Pastikan evaluasinya sudah dihapus. |
| Evaluasi mengalami HTTP 429 | Kuota deployment penilai telah habis. | Tunggu lalu jalankan ulang, naikkan kuota, atau gunakan deployment terpisah untuk CI. |
| Kesalahan "No tests/test_*.py" | Agen tidak memiliki pengujian unit. | Tambahkan pengujian. Pipeline tanpa pengujian tidak mengendalikan apa pun. |
| Agen tersisa bernama `<agent>-pr<number>-<run id>` | Langkah pembersihan tidak berjalan. | Hapus melalui portal Foundry. |

## Pembersihan

Jika Anda membuat pipeline sungguhan untuk latihan, hapus semua yang Anda buat:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Perintah pertama menghapus agen yang dijelaskan oleh layanan `dev-onboarding` di `azure.yaml` , termasuk semua versinya. Jalankan dari folder agen: azd mencari nama layanan di `azure.yaml`, jadi nama agen yang berbeda dari nama layanan akan ditolak. Tambahkan `--version <number>` untuk menghapus satu versi. `azd ai eval delete` menghapus evaluasi dan prosesnya, bukan dataset yang dibacanya. Dataset bernama `eval-data-<timestamp>` yang barisnya cocok dengan `evals/dataset.jsonl` akan tetap ada di proyek, jadi tampilkan daftarnya dan hapus juga. Perintah dataset berasal dari ekstensi Beta yang terpisah, dan `azure.ai.dataset` membahasnya di [Pelajaran 9](../lesson-9-agent-optimizer/README.md#clean-up) termasuk cara memasangnya, perintahnya, dan alasan untuk memeriksa baris dataset sebelum menghapus berdasarkan prefiksnya. Lalu hapus lingkungan di **Pengaturan** > **Lingkungan** serta variabel `AGENT_EVAL_ENABLED` , dan hapus alur kerja yang disalin. Menghapus pendaftaran aplikasi akan menghapus kredensial gabungannya.

## Yang divalidasi

Diperiksa pada 10 Desember 2026 dengan azd 1.40.2, `azure.ai.agents` 1.3.1 dan `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Jalankan secara langsung** terhadap proyek Microsoft Foundry sementara dengan menjalankan sendiri perintah-perintah yang dijalankan oleh alur kerja, menggunakan identitas pengembang:

- Mengadopsi `azure.yaml` Pelajaran 4 ke folder sementara dengan `azd ai agent init --template`, lalu `azd deploy --no-prompt`.
- Lima kasus smoke (5 dari 5 lulus), melalui skrip runner di [Langkah 2](#step-2-replay-the-smoke-cases) dan sebagai permintaan biasa di [`rollback.md`](rollback.md), baik di bash maupun PowerShell.
- Mem-pin endpoint ke suatu versi, men-deploy versi baru, mempromosikannya, memeriksa versi yang disajikan melalui `agent_reference.version`, melakukan pengembalian versi, dan `azd ai agent delete --version`.
- Perubahan `.agentignore` : dengan `.agentignore`, `azd package` milik Pelajaran 4 sendiri, `azure.yaml` menempatkan `azure.yaml` di dalam paket kode. Dengan `azd deploy --no-prompt` dikecualikan, mengubah pemilih versi dan menjalankan ulang
- tidak membuat versi baru. `create`, `run start`, `run show --wait --fail-on`, `run output export`Gerbang evaluasi: `delete`, dan
- , termasuk filter bukti, ambang batas per evaluator, dan kode keluar.
- `azd ai agent doctor --local-only` (Alur agen sementara untuk setiap pull request, beserta pembersihannya.).

**Diperiksa secara offline:** `tests/test_agent_cicd.py` mengurai kedua alur kerja dan memeriksa pin, izin, pemicu, kasus uji asap, file evaluasi, filter bukti, serta perintah dan flag dalam README ini. `actionlint` Versi 1.7.12 dengan ShellCheck tidak melaporkan masalah pada kedua templat.

**Tidak dijalankan:**

- Proses alur kerja yang di-host GitHub, sehingga persetujuan lingkungan, autentikasi masuk OIDC dari runner, perilaku konkurensi saat tugas menunggu persetujuan, dan pengunggahan artefak belum diuji.
- `azd pipeline config` dan `az ad app federated-credential create`. Deskripsinya berasal dari teks bantuan dan kode sumber azd.
- Tindakan `microsoft/ai-agent-evals` Action.
- Kumpulan minimum peran Azure. Pemutaran ulang menggunakan identitas pengembang.
- Apakah penghapusan agen juga menghapus identitas agen Entra-nya.
- Proyek staging dan produksi yang terpisah. Pemutaran ulang menggunakan satu proyek untuk kedua tahap.

## Sumber

- [Menyiapkan CI/CD untuk agen yang di-host dengan Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (pratinjau)
- [Menyiapkan CI/CD untuk agen yang di-host](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Cara menjalankan evaluasi di GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (pratinjau)
- [Menjalankan evaluasi agen dengan CLI azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (pratinjau)
- [Ikhtisar ekstensi evaluasi Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Mempromosikan agen yang di-host ke produksi dengan Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Mengelola agen yang di-host](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Siklus hidup pengembangan agen di Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Agen yang di-host di Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Jadwal penghentian model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Melakukan autentikasi ke Azure dari GitHub Actions menggunakan OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Menjelajahi dukungan Azure Developer CLI untuk CI/Pipeline CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Catatan rilis azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Tentang penguatan keamanan dengan OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Mengelola lingkungan untuk deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referensi penggunaan yang aman](https://docs.github.com/en/actions/reference/security/secure-use)
- [Menjaga agar actions Anda tetap mutakhir dengan Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Menggunakan kondisi untuk mengontrol eksekusi tugas](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) dan [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Langkah berikutnya

- Pantau agen setelah dirilis: [Pelajaran 12: pemantauan produksi](../lesson-12-production-monitoring/README.md).
- Tingkatkan agen berdasarkan jejaknya sebelum rilis berikutnya: [Pelajaran 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Jalankan pekerjaan terjadwal pada agen Anda: [Pelajaran 10: rutinitas](../lesson-10-routines/README.md).
- Berikan memori dan keterampilan kepada agen: [Pelajaran 14: memori dan keterampilan](../lesson-14-memory-and-skills/README.md).
- Tinjau kembali deployment itu sendiri: [Pelajaran 4](../lesson-4-agentdeployment/README.md) dan [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->