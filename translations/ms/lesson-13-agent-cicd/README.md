# Pelajaran 13: Hantar ejen dengan CI/CD

Dalam Pelajaran 4 dan 5, anda menggunakan kaedah manual untuk melaksanakan ejen Onboarding Pembangun dengan `azd deploy`. Kaedah itu berkesan untuk keluaran pertama. Tetapi tidak untuk keluaran kesepuluh: tiada siapa ingat versi yang sedang digunakan, tiada siapa menjalankan semula semakan, dan perubahan gesaan yang buruk sampai kepada pengguna sebelum sesiapa sempat membacanya.

Dalam pelajaran ini, anda menyediakan saluran paip untuk ejen yang sama. Setiap permintaan tarik dinilai. Setiap cantuman dibina, diuji, dilaksanakan ke persekitaran pementasan, diuji secara ringkas dan dinaikkan ke pengeluaran hanya selepas mendapat kelulusan seseorang. Anda mendapat dua aliran kerja GitHub Actions yang sedia untuk disalin, fail ujian ringkas yang boleh dijalankan semula pada komputer riba anda, penilaian kecil dan panduan untuk membuat undur balik.

> **Status:** disemak pada 10 Disember 2026. Sambungan `azd ai eval` arahan (versi `azure.ai.evaluations` 1.0.0-beta.2) dan `microsoft/ai-agent-evals` GitHub Action adalah **Beta**, dan sebahagian panduan Learn CI/CD untuk ejen terhos ditandakan sebagai **(pratonton)**. Arahan dan output mungkin berubah. Halaman Learn disenaraikan dalam [Sumber](#sources).

> **Perkara yang disahkan:** ujian luar talian dalam `tests/test_agent_cicd.py` dan `actionlint` menyemak kedua-dua templat aliran kerja. Arahan yang dijalankan oleh aliran kerja telah diuji semula secara manual terhadap projek Microsoft Foundry sementara menggunakan azd 1.40.2 dan `azure.ai.agents` 1.3.1. **Tiada aliran kerja yang dihoskan GitHub dijalankan, dan `azd pipeline config` tidak dijalankan.** Senarai penuh terdapat dalam [Perkara yang disahkan](#what-is-validated).

## Objektif pembelajaran

Selepas pelajaran ini, anda boleh:

- Terangkan perbezaan antara menghantar ejen dengan menghantar aplikasi biasa.
- Sediakan log masuk GitHub-ke-Azure tanpa kata laluan (OIDC), dan ketahui dengan tepat perkara yang `azd pipeline config` dicipta.
- Sekat permintaan tarik berdasarkan kadar lulus penilaian dengan `azd ai eval`.
- Laksanakan ke persekitaran pementasan, jalankan ujian ringkas dan naikkan ke pengeluaran selepas mendapat kelulusan, tanpa menghantar trafik kepada versi yang belum diuji.
- Buat undur balik dengan menghalakan titik akhir ke versi yang diketahui baik.
- Pastikan saluran paip murah, selamat untuk permintaan tarik daripada fork dan diperkukuh daripada serangan rantaian bekalan.

## Prasyarat

| Anda memerlukan | Sebab |
| --- | --- |
| Ejen terhos Pelajaran 4 yang telah dilaksanakan sekurang-kurangnya sekali | Saluran paip melaksanakan `lesson-4-agentdeployment/hosted-agent`. |
| [Pelajaran 3](../lesson-3-agent-evals/README.md) (penilaian) | Pintu kawalan menggunakan semula idea penilai yang diberi skor oleh pengadil. |
| Repositori GitHub yang boleh anda tadbir, dengan persekitaran | Persekitaran mengandungi kelulusan dan pemboleh ubah bagi setiap peringkat. Dalam pelan GitHub Free, persekitaran hanya tersedia untuk repositori awam. |
| Azure Developer CLI (`azd`) 1.40.2 atau lebih baharu | Templat menetapkan versi 1.40.2. |
| Sambungan `azure.ai.agents` versi (1.3.1) | Pasangnya dengan `azd extension install azure.ai.agents --version 1.3.1`. |
| Sambungan `azure.ai.evaluations` versi (**Beta**, 1.0.0-beta.2) | Pasangnya dengan `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Pakej sambungan itu `microsoft.foundry` tidak menyertakannya, jadi pasangkannya secara berasingan. |
| Python 3.13 | Ujian ejen Pelajaran 4 dijalankan pada Python 3.13 dalam CI. |
| GitHub CLI (`gh`) | Menetapkan pemboleh ubah dan mengesahkan pin tindakan. |
| `jq` dan `yq` (pilihan) | Jalankan semula langkah aliran kerja pada komputer anda. Templat menggunakan salinan yang sudah tersedia pada pelaksana terhos GitHub. |
| Kebenaran untuk mencipta pendaftaran aplikasi Microsoft Entra dan menetapkan peranan pada projek Foundry | OIDC memerlukan identiti untuk saluran paip. Minta bantuan pentadbir jika anda tidak dapat melakukannya. |

Templat membaca nama penggunaan model daripada pemboleh ubah `MODEL_DEPLOYMENT` , dan kursus menggunakan `gpt-5.1` untuk sembang dan untuk pengadil penilaian. Model dihentikan mengikut jadual yang diterbitkan, jadi semak [jadual pemberhentian model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) sebelum memilih penggunaan untuk saluran paip yang akan berjalan selama berbulan-bulan.

## Perbezaan antara penghantaran ejen dengan penghantaran aplikasi

Saluran paip ejen mempunyai peringkat yang sama seperti saluran paip lain: bina, uji, laksana dan keluarkan. Perbezaannya ialah perkara yang boleh dijanjikan oleh setiap peringkat.

| Perkara yang diteliti | Saluran paip aplikasi biasa | Saluran paip ejen |
| --- | --- | --- |
| Maksud ujian yang lulus | Input yang sama, output yang sama. Anda mengesahkan kesamaan. | Gesaan yang sama menghasilkan susunan kata yang berbeza setiap kali. **Kes ujian ringkas** menggunakan subrentetan yang longgar dan tidak peka huruf besar-kecil untuk membuktikan bahawa ejen aktif dan kekal dalam skop. Penilaian **menilai** kualiti: model pengadil memberi skor kepada jawapan berdasarkan set data, dan pintu kawalan menggunakan kadar lulus, bukan syarat "semuanya hijau". |
| Perkara yang berubah tanpa cantuman | Hampir tiada: kebergantungan dikunci. | Versi penggunaan model (akan dihentikan, kuota berubah), begitu juga titik akhir alat dan kandungan stor vektor. Cantuman yang sama mungkin berkelakuan berbeza minggu depan, jadi jalankan juga semakan mengikut jadual ([Pelajaran 12](../lesson-12-production-monitoring/README.md)). |
| Pelaksanaan berbanding keluaran | Pelaksanaan itu sendiri ialah keluaran. | `azd deploy` mencipta versi ejen baharu yang tidak boleh diubah **versi**. Titik akhir ejen menyediakan versi terbaharu melainkan anda menetapkan versi tertentu. Mengeluarkan versi ialah perubahan penghalaan, jadi tetapkan versi pengeluaran dahulu. |
| Undur balik | Laksanakan semula binaan lama. | Halakan titik akhir ke versi yang lebih lama. Versi kekal sehingga anda memadamkannya dan nombor versi tidak pernah digunakan semula. |
| Identiti | Satu identiti pelaksanaan. | Identiti saluran paip melaksanakan ejen. Identiti setiap ejen sendiri memanggil model dan alat semasa masa jalan. Berikan setiap identiti hanya peranan yang diperlukan. |
| Persekitaran | Selalunya satu aplikasi dengan beberapa slot. | Learn mengesyorkan satu projek Foundry bagi setiap persekitaran. |
| Kos bagi satu larian ujian | Minit CPU. | Token model juga. Penilaian lima baris menggunakan kira-kira 10 hingga 12 ribu token pengadil dan mengambil masa kira-kira seminit dalam ujian semula untuk pelajaran ini. |

## Kandungan pelajaran ini

| Laluan | Kandungannya |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push ke `main`: bina dan uji, laksanakan ke persekitaran pementasan, jalankan ujian ringkas, kemudian naikkan ke pengeluaran selepas mendapat kelulusan. |
| `workflows/evaluate-agent.yml` | Pintu kawalan permintaan tarik: semakan luar talian untuk semua orang, penilaian langsung untuk permintaan tarik daripada repositori yang sama. |
| `smoke-cases.json` | Lima kes ujian ringkas yang boleh dijalankan semula, mengikut format yang digunakan oleh aliran kerja ujian ringkas kursus. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Takrif penilaian dan set datanya yang terdiri daripada lima baris. |
| `evals/evidence.jq` | Membina artifak bukti daripada senarai yang dibenarkan, supaya jawapan ejen tidak pernah meninggalkan larian. |
| `rollback.md` | Panduan untuk membuat undur balik. |

Aliran kerja berada dalam folder ini, bukan dalam `.github/workflows/`, jadi ia tidak pernah berjalan dalam repositori kursus. Salinnya ke repositori anda sendiri untuk menggunakannya ([langkah 5](#step-5-copy-and-adapt-the-templates)).

## Gambaran keseluruhan saluran paip

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Pintu kawalan | Tempat | Saluran paip dihentikan apabila |
| --- | --- | --- |
| Ujian unit | `build-test`, `offline-checks` | Mana-mana ujian ejen gagal atau ejen tidak mempunyai ujian. |
| `azd ai agent doctor --local-only` | `build-test` | Takrif projek atau fail pembungkusan rosak. Tiada log masuk Azure diperlukan. |
| Kes ujian ringkas | `deploy-staging`, `promote-production` | Versi yang dilaksanakan tidak menjawab atau menyimpang daripada peranannya. |
| Kadar lulus penilaian | `live-eval` | Kurang daripada 80 peratus baris lulus. |
| Kelulusan persekitaran | `evaluation`, `production` | Penyemak yang diperlukan belum memberikan kelulusan. |
| Semakan versi yang disediakan | `promote-production` | Titik akhir tidak menyediakan versi yang baru anda naikkan. |

## Langkah 1: Jalankan semakan pada komputer anda

Jalankan perkara yang dijalankan oleh tugas `build-test` supaya saluran paip yang gagal tidak mengejutkan anda.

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

Kemudian jalankan semakan projek luar talian. Semakan ini tidak memerlukan log masuk: nilai pemegang tempat digunakan sebagai ganti projek Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Arahan mengembalikan kod 0 apabila sekurang-kurangnya satu semakan lulus dan tiada yang gagal, kod 1 apabila mana-mana semakan gagal dan kod 2 apabila semua semakan dilangkau. `azd env new` menjadikan persekitaran baharu sebagai persekitaran lalai, jadi setelah selesai, padamkan folder `.azure/offline` dan jalankan `azd env select <your-environment>` untuk kembali kepada persekitaran anda sendiri.

## Langkah 2: Jalankan semula kes ujian ringkas

`smoke-cases.json` mempunyai format yang sama dengan fail yang digunakan oleh aliran kerja ujian ringkas kursus. Setiap kes menghantar gesaan kepada titik akhir Responses ejen dan menyemak balasannya:

| Penegasan | Maksud |
| --- | --- |
| `status` | Status HTTP mestilah sepadan. |
| `contains_any` | Sekurang-kurangnya satu perkataan mesti muncul. |
| `contains_all` | Setiap perkataan mesti muncul. |
| `contains_none` | Tiada satu pun perkataan boleh muncul. |

Padanan tidak peka huruf besar-kecil, jadi perubahan susunan kata dalam jawapan ejen tidak menjadi masalah. `save_response_id_as` dan `use_previous_response_id` merantaikan dua giliran, iaitu cara `threading-turn-2` menyemak sama ada ejen mengingati perkara yang anda katakan.

Pastikan kes ujian ringkas sedikit dan murah. Kes ini membuktikan ejen aktif dan kekal dalam skop. Penilaian mengukur kualiti.

Saluran paip menjalankan kes ini dengan `JFolberth/ai-smoketest` tindakan. Anda boleh menjalankan skrip pelaksana yang sama, dipinkan pada cantuman yang sama, dari komputer riba anda. Mula-mula laksanakan ejen dan baca versi yang diciptanya:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Output `show` mengandungi ID, jadi baca medan yang anda perlukan sahaja: `name`, `version` dan `status`.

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

Gantikan `--agent-version 1` dengan versi yang `show` dilaporkan. Tinggalkan bendera ini untuk menguji versi yang disediakan oleh titik akhir. Tetapkan `FOUNDRY_PROJECT_ENDPOINT` kepada `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Padamkan `smoke-tests.py` setelah selesai. Ini ialah salinan yang dimuat turun, bukan sebahagian daripada pelajaran.

## Langkah 3: Benarkan GitHub log masuk ke Azure tanpa rahsia

OpenID Connect (OIDC) membolehkan aliran kerja menukar token GitHub yang berjangka pendek dengan token Azure. Anda tidak menyimpan kata laluan. Azure mempercayai **kelayakan bersekutu** yang menyatakan: token daripada repositori ini, dengan subjek ini, boleh bertindak sebagai aplikasi ini. Tindakan `azure/login` melakukan pertukaran itu. `azd config set auth.useAzCliAuth true` kemudian menjadikan azd menggunakan semula sesi Azure CLI tersebut.

Terdapat dua cara untuk mencipta identiti:

| | `azd pipeline config` | Manual (portal atau `az`) |
| --- | --- | --- |
| Usaha | Satu arahan interaktif. | Lebih banyak langkah. |
| Peranan | Secara lalai, memberikan peranan Contributor dan User Access Administrator. `--principal-role` mengubah peranan. | Anda memberikan peranan yang disenaraikan oleh Learn: **Foundry User** dan **Contributor** pada projek Foundry. |
| Kelayakan bersekutu | Hanya subjek cabang dan permintaan tarik. | Satu bagi setiap subjek yang anda gunakan, termasuk persekitaran. |
| Pemboleh ubah | Menulis pemboleh ubah repositori. | Anda yang menulisnya. |
| Sesuai untuk | Pembelajaran dalam langganan kotak pasir. | Langganan kongsi dan pengeluaran. |

### Perkara yang dilakukan oleh `azd pipeline config` secara

`azd pipeline config` interaktif. Ia tidak boleh dijalankan dengan `--no-prompt`, walaupun azd menghidupkan mod tanpa gesaan dengan sendirinya dalam CI. Oleh sebab ia mengubah penyewa anda, pelajaran ini **tidak** menjalankannya. Huraian di bawah bersumberkan bantuan arahan dan kod sumber azd 1.40.2.

```bash
azd pipeline config
```

Arahan itu:

1. Mencipta atau menggunakan semula (`--principal-id`, `--principal-name`)pendaftaran aplikasi Microsoft Entra dan prinsipal perkhidmatan.
2. Menetapkan peranan kepadanya. Secara lalai, peranan Contributor dan User Access Administrator diberikan pada langganan anda, jauh lebih banyak daripada yang diperlukan oleh saluran paip pelaksanaan.
3. Menambah kelayakan bersekutu dengan penerbit `https://token.actions.githubusercontent.com` dan khalayak `api://AzureADTokenExchange`. Subjeknya ialah `repo:<owner>/<repo>:pull_request`, cabang semasa anda dan `main`.
4. Menetapkan **pemboleh ubah repositori**, , bukannya rahsia: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` dan `AZURE_CLIENT_ID`. ID ini bukan kelayakan. Rahsia hanya datang daripada `pipeline.secrets` dalam `azure.yaml`.
5. Menambah `.github/workflows/azure-dev.yml` permulaan jika repositori anda belum mempunyainya. Templat itu tidak dipinkan dan mempunyai bahagian `id-token: write`peringkat teratas, jadi gunakan templat pelajaran ini sebagai ganti.

Ia **tidak** mencipta kelayakan bersekutu untuk persekitaran GitHub. Jika anda menggunakan azd versi lama dan parameter Bicep atau Terraform anda mengandungi tanda petik, garis miring terbalik atau baris baharu, jalankannya sekali lagi selepas menaik taraf kepada azd 1.40.2, kerana keluaran ini mengubah cara nilai tersebut disimpan (lihat nota keluaran dalam [Sumber](#sources)).

Jangan gunakan `--auth-type client-credentials` untuk saluran paip ini. Ia mencipta rahsia yang kekal lama, iaitu perkara yang dielakkan oleh OIDC.

### Tambah kelayakan persekitaran

Tugas yang mengisytiharkan `environment:` mendapat subjek OIDC `repo:<owner>/<repo>:environment:<name>`. Setiap satu daripada tiga persekitaran dalam templat memerlukan kelayakan bersekutu tersendiri:

| Tugas | Persekitaran | Subjek |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Simpan ini sebagai `credential-production.json`, kemudian ulangi untuk dua persekitaran yang lain dengan nama dan subjek masing-masing. Langkah ini tidak dijalankan untuk pelajaran ini:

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

Kemudian berikan identiti itu peranan yang disenaraikan oleh Learn untuk penggunaan kod, **Foundry User** dan **Contributor**, pada projek Foundry sasaran. Skopkan penetapan kepada projek, bukan langganan. Penggunaan kontena memerlukan peranan Azure Container Registry tambahan. Gunakan projek Foundry yang berasingan dan, sebaik-baiknya, identiti berasingan untuk produksi.

## Langkah 4: Cipta persekitaran dan pemboleh ubah

Cipta persekitaran dalam **Tetapan** > **Persekitaran**:

| Persekitaran | Digunakan oleh | Perlindungan |
| --- | --- | --- |
| `evaluation` | Penilaian langsung permintaan tarik | Penyemak yang diperlukan. Permintaan tarik daripada repositori yang sama boleh mengedit fail aliran kerja, jadi kelulusan ini ialah kawalan yang menghalang kod yang belum disemak daripada mengakses Azure. |
| `staging` | Gunakan ke staging | Cawangan penggunaan: `main` sahaja. |
| `production` | Promosikan ke produksi | Penyemak yang diperlukan (sehingga enam), **Halang semakan kendiri**, Cawangan penggunaan: `main` sahaja. |

Persekitaran bagi sesuatu tugas `environment:` menentukan pemboleh ubah dan rahsia persekitaran yang dibacanya, dan rahsia persekitaran hanya sampai kepada tugas selepas kelulusannya lulus. Itulah sebabnya templat membaca nilai Foundry daripada setiap persekitaran. Satu-satunya pengecualian ialah `AGENT_EVAL_ENABLED`: `live-eval` persekitaran tugas `if:` dinilai sebelum persekitarannya diketahui, jadi suis itu mestilah **repositori** pemboleh ubah.

Tambahkan pemboleh ubah ini pada **setiap** persekitaran, dengan nilai tersendiri bagi persekitaran itu. Gunakan `gh variable set` atau halaman tetapan:

| Nama | Nilai |
| --- | --- |
| `AZURE_CLIENT_ID` | Pendaftaran aplikasi (klien) ID. |
| `AZURE_TENANT_ID` | ID penyewa Entra anda. |
| `AZURE_SUBSCRIPTION_ID` | Langganan yang mengandungi projek Foundry. |
| `AZURE_LOCATION` | Rantau projek, contohnya `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | ID sumber Azure projek, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Nama penggunaan model dalam projek itu, contohnya `gpt-5.1`. |
| `VECTOR_STORE_ID` | Gedung vektor yang digunakan oleh ejen Pelajaran 4 untuk carian. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Kemudian aktifkan penilaian langsung. Ciri ini dimatikan sehingga anda menetapkan pemboleh ubah repositori ini:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Rahsia atau pemboleh ubah?

| Nilai | Simpan sebagai | Sebab |
| --- | --- | --- |
| ID klien, penyewa dan langganan | Pemboleh ubah (atau rahsia persekitaran jika organisasi anda lebih memilihnya) | Nilai ini mengenal pasti identiti. Ia bukan kelayakan: subjek kelayakan bersekutu menentukan pihak yang boleh log masuk. Templat membaca `secrets.X || vars.X`, jadi kedua-duanya boleh digunakan. |
| Titik akhir Foundry, ID projek, nama model | Pemboleh ubah | Konfigurasi. |
| Kata laluan, kunci, rahsia klien | Jangan simpan di mana-mana. | OIDC menghapuskannya. Jika anda menambahnya, simpan sebagai rahsia persekitaran dan jangan sekali-kali mencetaknya. |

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

Ubah perkara ini sebelum anda menolak perubahan:

| Lokasi | Perkara |
| --- | --- |
| `env:` di bahagian atas setiap fail | `AGENT_DIR`, `SERVICE` (nama perkhidmatan dalam `azure.yaml`), `SMOKE_CASES`, dan versi yang dipinkan. |
| `paths:` penapis | Penapis tidak boleh membaca `env`, jadi ubah laluan literal juga. |
| `PASS_RATE`, `MAX_ROWS` | Ambang pintu dan had saiz set data dalam `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` serta set data anda sendiri. |

Setiap tindakan dalam templat dipinkan kepada SHA komit penuh, dengan versi dalam komen di hujungnya. Semak sendiri setiap pin. Perintah ini mencetak komit yang ditunjuk oleh teg:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Untuk `actions/checkout` pada `v7.0.1` perintah ini mencetak `3d3c42e5aac5ba805825da76410c181273ba90b1`, iaitu nilai dalam templat.

## Cara aliran kerja penggunaan berfungsi

`deploy-hosted-agent.yml` berjalan apabila perubahan ditolak ke `main` yang mengubah ejen, kes ujian asap atau aliran kerja, serta apabila dimulakan atas permintaan. Tetapan `permissions` peringkat atasnya kosong. Setiap tugas hanya meminta perkara yang diperlukan, dan hanya dua tugas penggunaan yang mendapat `id-token: write`.

### Bina dan uji

`build-test` tidak mempunyai akses Azure. Ia memasang kebergantungan ejen dan menjalankan ujian unitnya (serta gagal jika tiada ujian, kerana saluran paip tanpa ujian tidak mengawal apa-apa), mengesahkan `smoke-cases.json` dengan `jq`, kemudian menjalankan `azd ai agent doctor --local-only` dengan nilai pemegang tempat.

### Gunakan ke staging

`deploy-staging` berjalan dalam persekitaran `staging` , satu demi satu (`cancel-in-progress: false`, supaya pelaksanaan baharu menunggu dan tidak memotong penggunaan di tengah jalan). Ia log masuk menggunakan OIDC, kemudian:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` berjalan pada pelaksana baharu, jadi aliran kerja menetapkan setiap nilai yang diperlukan oleh ejen `azure.yaml` : penyewa, titik akhir dan ID projek, penggunaan model serta gedung vektor. Aliran kerja menulis output `show` ke fail di bawah `$RUNNER_TEMP` dan hanya mencetak versi serta status. Status mestilah `active`. Kemudian kes ujian asap dijalankan terhadap versi yang tepat itu.

Sebelum membuat penggunaan, aliran kerja memastikan `azure.yaml` disenaraikan dalam `.agentignore`ejen. azd membungkus `azure.yaml` bersama kod melainkan anda mengecualikannya, dan tugas produksi mengedit `azure.yaml` dalam ruang kerja pelaksana. Tanpa pengecualian itu, perubahan penghalaan akan mengubah pakej dan menghasilkan versi baharu.

### Promosikan ke produksi

`promote-production` menunggu penyemak. Penyemak mungkin meluluskan beberapa jam selepas perubahan ditolak, jadi tugas bermula dengan pengawal: jika `main` mempunyai komit yang lebih baharu daripada komit yang dibina oleh pelaksanaan ini, tugas itu berhenti. Sebaliknya, luluskan pelaksanaan yang lebih baharu. Kemudian:

1. **Cari versi yang sedang disediakan untuk produksi.** Pelaksana baharu tiada keadaan azd bagi ejen itu, jadi tugas meminta API REST Foundry untuk mengetahui versi yang disediakan oleh titik akhir. Ralat 404 bermakna ini keluaran pertama.
2. **Pinkan produksi pada versi itu.** Titik akhir mengikuti versi terbaharu melainkan pemilih versi menyatakan sebaliknya, dan `azd deploy` menggunakan pemilih itu dalam `azure.yaml`. Oleh itu, tugas menulis peraturan 100 peratus untuk versi semasa ke dalam `azure.yaml`, kemudian menjalankan `azd ai agent endpoint update "$SERVICE" --force --no-prompt` dan menyemak hasilnya dengan `azd ai agent endpoint show "$SERVICE" -o json`. Tiada versi baharu dicipta.
3. **Gunakan calon.** `azd deploy --no-prompt` mencipta versi baharu. Produksi masih menyediakan versi yang dipinkan.
4. **Uji calon dengan ujian asap** melalui sesi yang dipinkan pada versi. Sesi yang dipinkan kekal pada calon semasa pengiraannya berjalan. Selepas tamat tempoh melahu (15 minit secara lalai) ia disambung semula pada versi titik akhir.
5. **Promosikan.** Tulis peraturan 100 peratus untuk calon dan jalankan `endpoint update` sekali lagi.
6. **Sahkan.** Permintaan baharu tanpa sesi mesti mendapat respons daripada versi yang dipromosikan. Respons melaporkan versinya dalam `agent_reference.version`.
7. **Jalankan ujian asap sekali lagi seperti yang dilihat oleh klien**, tanpa versi.
8. **Buat asal jika gagal.** Jika mana-mana langkah selepas promosi gagal, tugas meminkan semula versi sebelumnya. Tugas itu tidak akan memadam calon. Lihat [rollback.md](rollback.md).

Tiga butiran penting, dan setiap satunya diperhatikan dalam main semula untuk pelajaran ini:

- Pemilih itu ialah nilai literal. azd tidak mengembangkan `${VAR}` di dalam `agentEndpoint`, jadi tugas mengedit fail dalam ruang kerja pelaksana. Pengeditan itu tidak pernah dikomit.
- Pemilih hanya menerima satu peraturan pada 100 peratus. Pemisahan kepada dua peraturan ditolak dengan HTTP 400, jadi templat menghalakan semua trafik ke satu versi.
- Keluaran pertama tidak boleh dikawal dengan gerbang. Tiada apa-apa untuk dipinkan dan pemilih lalai menyediakan versi terbaharu. Kelulusan dan ujian asap staging masih melindunginya.

## Langkah 6: Kawal permintaan tarik berdasarkan penilaian

`evaluate-agent.yml` mempunyai dua tugas.

**`offline-checks`** berjalan untuk setiap permintaan tarik, termasuk daripada fork. Ia menjalankan ujian ejen, mengesahkan kes ujian asap, menyemak bahawa takrif penilaian mempunyai satu sasaran ejen dan sekurang-kurangnya satu penilai, serta gagal jika set data kosong, mempunyai baris tanpa `query`, atau mempunyai lebih daripada `MAX_ROWS` baris. Ia tidak menggunakan token.

**`live-eval`** hanya berjalan apabila semua syarat ini dipenuhi: pemboleh ubah repositori `AGENT_EVAL_ENABLED` ditetapkan kepada `true`, permintaan tarik datang daripada repositori yang sama, permintaan itu bukan draf dan pengarangnya bukan Dependabot. Permintaan tarik daripada fork dan Dependabot tidak mendapat rahsia atau token OIDC, jadi ia tidak pernah sampai ke tugas ini. Tugas itu:

1. Menggunakan kod permintaan tarik sebagai **ejen sementara** bernama `<agent>-pr<number>-<run id>`, dengan memberikan nama baharu kepada perkhidmatan dalam salinan `azure.yaml`yang disimpan oleh pelaksana. Setiap permintaan tarik menguji kodnya sendiri dan tidak pernah menyentuh ejen sebenar.
2. Menjalankan ujian asap pada ejen sementara. Lima permintaan berkos rendah membuktikan penggunaan berfungsi sebelum penilaian menggunakan token pengadil.
3. Mendaftarkan penilaian dengan nama yang unik bagi pelaksanaan itu, memulakannya dan menunggu:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Membina artifak **bukti** dengan `evals/evidence.jq`, menulis jadual ringkasan pada tugas dan menggagalkan semakan jika gerbang gagal.
5. Sentiasa, walaupun berlaku kegagalan atau pembatalan, memadamkan penilaian dan ejen sementara:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Cara kadar lulus berfungsi

`--fail-on "pass-rate=0.8"` membahagikan bilangan baris yang lulus dengan jumlah baris. Baris yang gagal, mengalami ralat atau dilangkau semuanya dikira sebagai kegagalan, jadi satu baris yang rosak menjejaskan keputusan sama banyak dengan satu jawapan yang salah.

Takrif dalam `evals/azure.eval.yaml` menggunakan penilai terbina dalam `builtin.relevance` , yang memberikan skor 1 hingga 5 bagi setiap jawapan. Sesuatu baris lulus apabila skornya mencapai ambang penilai, iaitu 3 melainkan anda menetapkan `initializationParameters.threshold`. Main semula mengesahkan bahawa ambang setiap penilai dipatuhi. Model pengadil datang daripada `MODEL_DEPLOYMENT`, jadi pelaksanaan ini tidak memerlukan penggunaan lain.

Dua butiran melambatkan main semula:

- **Petakan respons kepada `{{sample.output_text}}`.** Pemetaan lalai menghantar `sample.output_items`, yang menyebabkan ralat pada baris yang ejen menggunakan alat MCP yang dihoskan. Baris yang mengalami ralat dikira sebagai kegagalan dalam kadar lulus.
- **Gunakan nama penilaian, bukan IDnya, untuk pelaksanaan pertama.** `azd ai eval run start` memerlukan `--eval <name>` dan `--path`. Perintah `create` pelaksana baharu sentiasa mencipta kumpulan penilaian baharu, sebab itulah setiap pelaksanaan mendapat nama tersendiri dan memadamkannya.

### Kod keluar

Learn menyatakan bahawa perintah keluar dengan kod 1 bagi pelanggaran kualiti dan kegagalan operasi. Dalam main semula, azd 1.40.2 dengan `azure.ai.evaluations` 1.0.0-beta.2 keluar dengan kod **2** bagi pelanggaran kualiti dan **1** bagi ralat operasi. Aliran kerja menganggap sebarang kod keluar bukan sifar sebagai kegagalan, jadi ia tidak bergantung pada perbezaan itu. Skrip anda sendiri patut melakukan perkara yang sama.

### Kandungan bukti

Eksport mentah mengandungi jawapan penuh ejen, pautan laporan dan nama pengguna, jadi aliran kerja tidak pernah memuat naiknya. `evals/evidence.jq` hanya menyalin senarai yang dibenarkan: tetapan gate, status dan bilangan larian, penggunaan token, serta bagi setiap baris, pertanyaan, versi ejen, penilai, skor, ambang, label dan alasan hakim yang dipotong kepada 300 aksara. Alasan itu mungkin memetik beberapa perkataan daripada jawapan, jadi anggap artifak ini sensitif. Ia disimpan selama 14 hari. Fail mentah dipadam dalam langkah pembersihan.

### Jalankan gate sendiri

Sebelum mempercayai CI, jalankan gate terhadap ejen yang telah anda gunakan. `evals/azure.eval.yaml` sasaran `dev-onboarding`.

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

Ambil `<run-id>` daripada output `run start` Luluskan kod keluar gate kepada `--arg gate_exit`. `export.json` mengandungi jawapan penuh dan pautan laporan, jadi ia diabaikan oleh git. Padamkannya apabila anda selesai. Dalam PowerShell, gantikan `"$FOUNDRY_PROJECT_ENDPOINT"` dengan `$env:FOUNDRY_PROJECT_ENDPOINT` dan gunakan `cd lesson-13-agent-cicd\evals`.

### Alternatif (Beta)

Learn turut menerangkan `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), yang menerima ID ejen sebagai `name:version`. Ia **Beta**, ialah tag yang sentiasa berubah, dan pelajaran ini tidak menjalankannya. Jika anda menggunakannya, sematkannya pada commit yang telah disemak seperti tindakan lain di sini.

### Nota tentang Evals API

OpenAI Python SDK memaparkan notis bahawa Evals API platform OpenAI telah ditamatkan, dengan tarikh penutupan pada 30 November 2026. Penilaian untuk pelajaran ini tetap berjaya dijalankan pada 10 Disember 2026, dan halaman Learn untuk `azd ai eval` dan GitHub Action, yang disemak pada hari itu, tidak menyebut penamatan tersebut. Pelajaran ini menggunakan `azd ai eval`, laluan yang didokumenkan oleh Learn untuk saluran paip. Baca semula halaman Learn dalam [Sumber](#sources) sebelum anda menggunakannya sebagai asas, dan nantikan perubahan.

## Perlindungan cabang

Lindungi `main` dalam **Tetapan** > **Cabang** (atau set peraturan):

- Wajibkan permintaan tarik sebelum penggabungan, dan wajibkan kelulusan daripada Code Owners. Tambahkan entri `CODEOWNERS` untuk `.github/workflows/` supaya perubahan aliran kerja perlu disemak oleh pihak yang memiliki saluran paip.
- Wajibkan semakan status **Semakan luar talian** dan **Menilai ejen permintaan tarik**.
- Wajibkan cabang dikemas kini sebelum penggabungan.
- Sekat tolakan paksa dan pemadaman.

Kerja wajib yang **dilangkau** melaporkan `Success` dan tidak menyekat penggabungan. Beginilah permintaan tarik daripada fork, permintaan tarik draf dan `AGENT_EVAL_ENABLED` yang tidak ditetapkan dapat melepasi gate langsung. Untuk sumbangan daripada fork, semak perubahan itu, kemudian tolak cabang tersebut ke repositori anda supaya permintaan tarik datang daripada repositori yang sama dan menjalankan gate. Anggap `AGENT_EVAL_ENABLED` yang tiada sebagai gate yang dimatikan, bukannya gate yang lulus.

## Kawalan kos

| Langkah | Cara templat menggunakannya |
| --- | --- |
| Penapis laluan | Kedua-dua aliran kerja hanya berjalan apabila ejen, penilaian, kes ujian ringkas atau fail aliran kerja berubah. |
| Keserentakan | Penilaian membatalkan larian lebih lama bagi permintaan tarik yang sama. Kerja penggunaan pula beratur, jadi penggunaan tidak pernah terhenti separuh jalan. |
| Peraturan langkau | Permintaan tarik draf, permintaan tarik daripada fork dan permintaan tarik Dependabot tidak pernah memulakan kerja langsung. |
| Suis | Kerja langsung kekal dimatikan sehingga `AGENT_EVAL_ENABLED` ialah `true`. |
| Had baris | `MAX_ROWS` (25) menggagalkan kerja luar talian sebelum sebarang token digunakan. |
| Set data kecil | Penilaian lima baris menggunakan kira-kira 10 hingga 12 ribu token hakim dan mengambil masa 50 hingga 75 saat. |

Panggilan hakim dikira dalam kuota token seminit bagi penggunaan, jadi dua permintaan tarik yang dinilai serentak boleh menerima HTTP 429 pada penggunaan kecil. Jika ini berlaku, gunakan penggunaan berasingan untuk CI. Jika pelaksana terhenti sebelum langkah pembersihan, ejen sementara dan penilaian akan tertinggal. Sekali-sekala, bersihkan baki yang tertinggal: ejen dinamakan `<agent>-pr<number>-<run id>`, penilaian `pr<number>-<run id>-<attempt>`. Memadam penilaian tidak memadam set data yang dibacanya: selepas arahan pelajaran ini dijalankan semula, set data bernama `eval-data-<timestamp>` yang sepadan dengan `evals/dataset.jsonl` masih terdapat dalam projek, jadi bersihkan set data itu juga (lihat [Pembersihan](#clean-up)). Jangan jalankan semula gate permintaan tarik mengikut jadual. Penilaian berterusan bagi pengeluaran diterangkan dalam [Pelajaran 12](../lesson-12-production-monitoring/README.md).

## Buat pemulihan

`rollback.md` ialah panduan operasinya. Ringkasnya: pemulihan ialah perubahan penghalaan, bukan penggunaan semula. Sematkan titik akhir pada versi terakhir yang berfungsi dengan `azd ai agent endpoint update`, kemudian sahkan versi yang memberikan jawapan. Jangan tergesa-gesa memadam versi yang bermasalah. Learn menyatakan dengan jelas bahawa pemadaman bukanlah pemulihan.

## Perkukuh saluran paip

| Amalan | Sebab |
| --- | --- |
| Sematkan setiap tindakan pada SHA commit penuh, dengan versi dalam komen di hujung | Tag boleh berubah. Tag yang diceroboh akan berjalan dalam saluran paip anda dengan kebenaran anda. |
| Benarkan Dependabot mengemas kini sematan | Lihat petikan di bawah. Ia mengemas kini SHA dan komen secara serentak. |
| Aktifkan dasar repositori yang mewajibkan SHA commit penuh untuk tindakan | Platform kemudian menolak tindakan yang tidak disematkan dan bukannya bergantung pada semakan. |
| `permissions: {}` di bahagian atas, kemudian bagi setiap kerja | Kerja tidak mendapat apa-apa yang tidak dimintanya. `id-token: write` hanya muncul pada kerja yang log masuk ke Azure. |
| `persist-credentials: false` pada checkout | Token kerja tidak ditinggalkan dalam repositori yang telah diperiksa keluar. |
| Jangan sekali-kali gunakan `pull_request_target` dengan kod daripada permintaan tarik | Ia berjalan dengan rahsia. Templat ini menggunakan `pull_request`. |
| Jangan sekali-kali letakkan teks `${{ github.event.* }}` di dalam `run:` | Tajuk dan nama cabang yang tidak dipercayai boleh menjadi kod shell. Hantarkannya melalui `env:`. |
| Jangan paparkan `azd env get-values` atau output mentah `azd ai agent show` . | Ia mengandungi ID dan titik akhir. Paparkan dua medan yang anda perlukan sahaja. |
| Jauhkan ID daripada blok langkah `env:` yang tidak dapat anda sembunyikan | GitHub memaparkan nilai `env:` langkah di bahagian atas lognya, jadi templat menghantar ID larian melalui fail dalam `$RUNNER_TEMP`. |
| Semak perubahan kepada `.github/workflows/` melalui Code Owners | Permintaan tarik daripada repositori yang sama boleh mengubah aliran kerja yang mendapat akses Azure. Kelulusan persekitaran `evaluation` ialah kawalan kedua. |

Dependabot hanya membaca aliran kerja di bawah `.github/workflows/`, jadi salin templat dahulu. Simpan ini sebagai `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Penyelesaian masalah

| Gejala | Punca | Pembaikan |
| --- | --- | --- |
| `azure/login` gagal dengan `AADSTS70021`, tiada rekod identiti bersekutu yang sepadan | Subjek OIDC kerja itu tidak mempunyai kelayakan bersekutu. Kerja yang menggunakan `environment:` menggunakan subjek persekitaran, dan `azd pipeline config` tidak menciptanya. | Tambahkan kelayakan untuk `repo:<owner>/<repo>:environment:<name>` ([langkah 3](#add-the-environment-credentials)). |
| `azure/login` tidak dapat memperoleh token ID | Kerja itu tiada kebenaran `id-token: write`. | Tambahkan kebenaran itu pada kerja tersebut sahaja. |
| `azd deploy` atau `azd ai agent delete` gagal dengan ralat kebenaran (biasanya HTTP 403) | Identiti itu tiada peranan Foundry User atau Contributor pada projek. | Tetapkan kedua-dua peranan pada skop projek. |
| `azd ai agent show` gagal dalam persekitaran azd yang baharu | `show` membaca nilai yang `azd deploy` ditulis kepada persekitaran azd, dan pelaksana baharu belum memilikinya. | Jalankan `show` selepas `azd deploy` dalam kerja yang sama. `azd ai agent endpoint show` berfungsi dalam persekitaran baharu. |
| `azd ai agent doctor` (tanpa `--local-only`) gagal pada **Ejen hos aktif** | Ejen itu belum digunakan pada projek tersebut. | Jalankan `azd deploy`. Saluran paip hanya menggunakan `--local-only` sebelum penggunaan. |
| “Berhenti jika commit yang lebih baharu telah dibuat” | Anda meluluskan atau menjalankan semula larian yang lebih lama. | Luluskan larian yang paling baharu. Pemulihan ialah penyematan semula, bukannya larian semula ([rollback.md](rollback.md)). |
| Kes ujian ringkas gagal pada `contains_any` | Sama ada regresi sebenar atau perkataan telah berubah. | Baca balasan dalam log kerja, jalankan kes yang sama dari komputer riba anda ([langkah 2](#step-2-replay-the-smoke-cases)), kemudian betulkan arahan atau luaskan perkataan yang diterima. |
| Penilaian mempunyai `errored` baris | Pemetaan respons lalai menghasilkan ralat pada baris panggilan alat. | Petakan `response` kepada `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` gagal | Larian pertama memerlukan nama penilaian dan `--path`. | Berikan nama itu, seperti yang dilakukan oleh aliran kerja. |
| Langkah gate keluar dengan kod 2 | Pelanggaran kualiti (lihat [Kod keluar](#exit-codes)). | Baca jadual ringkasan kerja, kemudian betulkan ejen atau ambang. |
| `azd ai eval` memberi amaran bahawa keadaan sambungan tidak dapat dibaca | `delete` berjalan di luar projek azd. Amaran itu tidak berbahaya. | Abaikannya. Pastikan penilaian telah dipadam. |
| Penilaian menerima HTTP 429 | Kuota penggunaan hakim telah habis. | Tunggu dan jalankan semula, tingkatkan kuota atau gunakan penggunaan berasingan untuk CI. |
| Ralat “Tiada ujian/test_*.py” | Ejen itu tiada ujian unit. | Tambahkan ujian. Saluran paip tanpa ujian tidak mengawal apa-apa. |
| Ejen tertinggal yang dinamakan `<agent>-pr<number>-<run id>` | Langkah pembersihan tidak berjalan. | Padamkannya dalam portal Foundry. |

## Pembersihan

Jika anda membina saluran paip sebenar untuk latihan, alih keluar perkara yang anda cipta:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Arahan pertama memadam ejen yang diterangkan oleh perkhidmatan `dev-onboarding` dalam `azure.yaml` , termasuk semua versinya. Jalankannya dalam folder ejen: azd mencari nama perkhidmatan dalam `azure.yaml`, jadi nama ejen yang berbeza daripada nama perkhidmatan akan ditolak. Tambahkan `--version <number>` untuk memadam satu versi. `azd ai eval delete` mengalih keluar penilaian dan lariannya, bukan set data yang dibacanya. Set data bernama `eval-data-<timestamp>` yang barisnya sepadan dengan `evals/dataset.jsonl` kekal dalam projek, jadi senaraikan dan padamkannya juga. Arahan set data datang daripada sambungan Beta yang berasingan, dan `azure.ai.dataset` Pelajaran 9 [menunjukkan cara memasangnya, arahannya dan sebab anda perlu menyemak baris set data sebelum memadam mengikut awalan. Kemudian padamkan persekitaran dalam](../lesson-9-agent-optimizer/README.md#clean-up) Tetapan **Persekitaran** > **dan pemboleh ubah** , serta alih keluar aliran kerja yang disalin. Memadam pendaftaran aplikasi akan mengalih keluar kelayakan bersekutunya. `AGENT_EVAL_ENABLED` Apa yang disahkan

## Disemak pada 10 Disember 2026 dengan azd 1.40.2,

1.3.1 dan `azure.ai.agents` 1.0.0-beta.2 `azure.ai.evaluations` Beta (**Jalankan secara langsung**).

**pada projek Microsoft Foundry sementara, dengan menjalankan arahan yang digunakan aliran kerja secara manual menggunakan identiti pembangun:** Mengguna pakai Lesson 4

- ke dalam folder kerja sementara dengan `azure.yaml` , kemudian `azd ai agent init --template`Lima kes ujian ringkas `azd deploy --no-prompt`.
- 5 daripada 5 lulus (, melalui skrip pelaksana dalam)Langkah 2 [dan sebagai permintaan biasa dalam](#step-2-replay-the-smoke-cases) , dalam bash dan PowerShell. [`rollback.md`](rollback.md)Menyematkan titik akhir pada versi, menggunakan versi baharu, mempromosikannya, menyemak versi yang disediakan melalui
- , membuat pemulihan dan `agent_reference.version`Perubahan `azd ai agent delete --version`.
- : dengan `.agentignore` milik Lesson 4 sendiri, meletakkan `.agentignore`, `azd package` dalam pakej kod. Dengan `azure.yaml` dikecualikan, mengubah pemilih versi dan menjalankan `azure.yaml` sekali lagi tidak mencipta versi baharu. `azd deploy --no-prompt` Gate penilaian:
- , dan `create`, `run start`, `run show --wait --fail-on`, `run output export`, termasuk penapis bukti, ambang bagi setiap penilai dan kod keluar. `delete`Aliran kerja ejen sementara bagi setiap permintaan tarik, dengan pembersihan.
- 7 lulus, 0 gagal, 8 dilangkau
- `azd ai agent doctor --local-only` (7 lulus, 0 gagal, 8 dilangkau).

**Disemak luar talian:** `tests/test_agent_cicd.py` menghurai kedua-dua aliran kerja dan menyemak pin, kebenaran, pencetus, kes ujian ringkas, fail penilaian, penapis bukti serta arahan dan bendera dalam README ini. `actionlint` 1.7.12 bersama ShellCheck tidak melaporkan sebarang masalah untuk mana-mana templat.

**Tidak dijalankan:**

- Larian aliran kerja yang dihoskan GitHub, jadi kelulusan persekitaran, log masuk OIDC daripada pelaksana, tingkah laku konkurensi semasa kerja menunggu kelulusan dan muat naik artifak tidak diuji.
- `azd pipeline config` dan `az ad app federated-credential create`. Huraian mereka diambil daripada teks bantuan dan kod sumber azd.
- Perihal `microsoft/ai-agent-evals` Tindakan.
- Set minimum peranan Azure. Ulangan semula menggunakan identiti pembangun.
- Sama ada pemadaman ejen turut mengalih keluar identiti ejen Entra-nya.
- Projek pementasan dan pengeluaran yang berasingan. Ulangan semula menggunakan satu projek untuk kedua-dua peringkat.

## Sumber

- [Sediakan CI/CD untuk ejen yang dihoskan dengan Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (pratonton)
- [Sediakan CI/CD untuk ejen yang dihoskan](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Cara menjalankan penilaian dalam GitHub Actions](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (pratonton)
- [Jalankan penilaian ejen dengan CLI azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (pratonton)
- [Gambaran keseluruhan sambungan penilaian Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promosikan ejen yang dihoskan ke persekitaran pengeluaran dengan Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Urus ejen yang dihoskan](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Kitar hayat pembangunan ejen dalam Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Ejen yang dihoskan dalam Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Jadual persaraan model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Sahkan diri ke Azure daripada GitHub Actions menggunakan OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Terokai sokongan Azure Developer CLI untuk saluran paip CI/CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Nota keluaran azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Perihal pengerasan keselamatan dengan OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Mengurus persekitaran untuk pelaksanaan](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Rujukan penggunaan selamat](https://docs.github.com/en/actions/reference/security/secure-use)
- [Memastikan tindakan anda sentiasa terkini dengan Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Menggunakan syarat untuk mengawal pelaksanaan kerja](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) dan [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Langkah seterusnya

- Pantau ejen selepas keluaran: [Pelajaran 12: pemantauan pengeluaran](../lesson-12-production-monitoring/README.md).
- Tingkatkan ejen daripada jejaknya sebelum keluaran seterusnya: [Pelajaran 9: Pengoptimum Ejen](../lesson-9-agent-optimizer/README.md).
- Jalankan kerja berjadual pada ejen anda: [Pelajaran 10: rutin](../lesson-10-routines/README.md).
- Berikan ejen memori dan kemahiran: [Pelajaran 14: memori dan kemahiran](../lesson-14-memory-and-skills/README.md).
- Semak semula pelaksanaan itu sendiri: [Pelajaran 4](../lesson-4-agentdeployment/README.md) dan [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->