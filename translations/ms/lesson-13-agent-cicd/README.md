# Pelajaran 13: Hantar ejen dengan CI/CD

Dalam Pelajaran 4 dan 5, anda menggunakan ejen Developer Onboarding secara manual dengan `azd deploy`. Cara itu berkesan untuk keluaran pertama. Namun, ia tidak berkesan untuk keluaran kesepuluh: tiada siapa ingat versi yang sedang digunakan, tiada siapa menjalankan semula pemeriksaan, dan perubahan prompt yang bermasalah sampai kepada pengguna sebelum sesiapa sempat membacanya.

Dalam pelajaran ini, anda menyediakan saluran paip untuk ejen yang sama. Setiap permintaan tarik dinilai. Setiap gabungan dibina, diuji, digunakan pada persekitaran pementasan, diuji secara ringkas, dan dipromosikan ke pengeluaran hanya selepas seseorang meluluskannya. Anda mendapat dua aliran kerja GitHub Actions yang sedia disalin, fail ujian ringkas yang boleh dijalankan semula pada komputer riba anda, penilaian kecil dan panduan prosedur untuk undur balik.

> **Status:** disemak pada 10 Disember 2026. Sambungan `azd ai eval` perintah (dan sambungan `azure.ai.evaluations` 1.0.0-beta.2) serta `microsoft/ai-agent-evals` GitHub Action adalah **Beta**, dan sebahagian panduan Learn CI/CD untuk ejen dihoskan ditandakan sebagai **(pratonton)**. Perintah dan output boleh berubah. Halaman Learn disenaraikan dalam [Sumber](#sources).

> **Perkara yang disahkan:** ujian luar talian dalam `tests/test_agent_cicd.py` dan `actionlint` kedua-dua templat aliran kerja disemak. Perintah yang dijalankan oleh aliran kerja telah diuji semula secara manual terhadap projek Microsoft Foundry sementara menggunakan azd 1.40.2 dan `azure.ai.agents` 1.3.1. **Tiada aliran kerja dihoskan GitHub dijalankan dan `azd pipeline config` tidak dijalankan.** Senarai penuh terdapat dalam [Perkara yang disahkan](#what-is-validated).

## Objektif pembelajaran

Selepas pelajaran ini, anda boleh:

- Terangkan perbezaan antara penghantaran ejen dengan penghantaran aplikasi biasa.
- Sediakan log masuk tanpa kata laluan daripada GitHub ke Azure (OIDC), dan ketahui dengan tepat perkara yang dihasilkan oleh `azd pipeline config` .
- Sekat permintaan tarik berdasarkan kadar lulus penilaian menggunakan `azd ai eval`.
- Gunakan pada persekitaran pementasan, jalankan ujian ringkas dan promosikan ke pengeluaran dengan kelulusan, tanpa menghantar trafik kepada versi yang belum diuji.
- Undur balik dengan mengarahkan titik akhir kepada versi yang diketahui baik.
- Pastikan kos saluran paip rendah, selamat untuk permintaan tarik daripada fork dan diperkukuh daripada serangan rantaian bekalan.

## Prasyarat

| Anda perlukan | Sebab |
| --- | --- |
| Ejen terhos Pelajaran 4, sekurang-kurangnya pernah digunakan sekali | Saluran paip menggunakan `lesson-4-agentdeployment/hosted-agent`. |
| [Pelajaran 3](../lesson-3-agent-evals/README.md) (penilaian) | Pintu kawalan menggunakan semula idea penilai yang diberi skor oleh hakim. |
| Repositori GitHub yang boleh anda urus, dengan persekitaran | Persekitaran menyimpan kelulusan dan pemboleh ubah bagi setiap peringkat. Dengan pelan GitHub Free, persekitaran hanya tersedia untuk repositori awam. |
| Azure Developer CLI (`azd`) 1.40.2 atau lebih baharu | Templat menetapkan versi 1.40.2. |
| Sambungan `azure.ai.agents` sambungan (1.3.1) | Pasangkannya dengan `azd extension install azure.ai.agents --version 1.3.1`. |
| Sambungan `azure.ai.evaluations` sambungan (**Beta**, 1.0.0-beta.2) | Pasangkannya dengan `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Pakej sambungan tidak menyertakannya, jadi pasangkannya secara berasingan. `microsoft.foundry` Pakej sambungan tidak menyertakannya, jadi pasangkannya secara berasingan. |
| Python 3.13 | Ujian ejen Pelajaran 4 dijalankan pada versi 3.13 dalam CI. |
| GitHub CLI (`gh`) | Menetapkan pemboleh ubah dan mengesahkan pin tindakan. |
| `jq` dan `yq` (pilihan) | Jalankan semula langkah aliran kerja pada komputer anda. Templat menggunakan salinan yang telah tersedia pada pelaksana dihoskan GitHub. |
| Kebenaran untuk mencipta pendaftaran aplikasi Microsoft Entra dan menetapkan peranan pada projek Foundry | OIDC memerlukan identiti untuk saluran paip. Minta bantuan pentadbir jika anda tidak boleh melakukannya. |

Templat membaca nama penggunaan model daripada pemboleh ubah `MODEL_DEPLOYMENT` dan kursus ini menggunakan `gpt-5.1` untuk sembang dan untuk hakim penilaian. Model ditamatkan mengikut jadual yang diterbitkan, jadi semak [jadual penamatan model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) sebelum memilih penggunaan untuk saluran paip yang akan berjalan selama berbulan-bulan.

## Perbezaan antara penghantaran ejen dengan penghantaran aplikasi

Saluran paip ejen mempunyai peringkat yang sama seperti saluran paip lain: bina, uji, guna dan keluarkan. Perbezaannya ialah perkara yang boleh dijamin oleh setiap peringkat.

| Perkara yang diberi perhatian | Saluran paip aplikasi biasa | Saluran paip ejen |
| --- | --- | --- |
| Maksud ujian yang lulus | Input sama, output sama. Anda mengesahkan kesamaan. | Prompt yang sama menghasilkan ayat yang berbeza setiap kali. **Kes ujian ringkas** mengesahkan subrentetan yang longgar dan tidak peka huruf besar-kecil untuk membuktikan ejen berfungsi dan kekal dalam skop. Penilaian **penilaian** mengukur kualiti: model hakim menilai jawapan pada set data, dan pintu kawalan berdasarkan kadar lulus, bukannya "semuanya hijau". |
| Perkara yang berubah tanpa komit | Hampir tiada: kebergantungan dikunci. | Versi penggunaan model (ditamatkan, kuota berubah), titik akhir alat dan kandungan stor vektor juga berubah. Komit yang sama boleh berkelakuan berbeza pada minggu hadapan, jadi jalankan pemeriksaan mengikut jadual juga ([Pelajaran 12](../lesson-12-production-monitoring/README.md)). |
| Penggunaan berbanding keluaran | Penggunaan itu sendiri ialah keluaran. | `azd deploy` menghasilkan versi ejen baharu yang tidak boleh diubah **versi**. Titik akhir ejen menyediakan versi terkini melainkan anda menetapkan versi tertentu. Mengeluarkan versi bermakna mengubah penghalaan, jadi tetapkan versi pengeluaran terlebih dahulu. |
| Undur balik | Gunakan semula binaan lama. | Arahkan titik akhir kepada versi yang lebih lama. Versi kekal sehingga anda memadamkannya dan nombor versi tidak pernah digunakan semula. |
| Identiti | Satu identiti penggunaan. | Identiti saluran paip menjalankan penggunaan. Identiti setiap ejen sendiri memanggil model dan alat semasa masa jalan. Berikan setiap identiti hanya peranan yang diperlukan. |
| Persekitaran | Selalunya satu aplikasi dengan beberapa slot. | Learn mengesyorkan satu projek Foundry bagi setiap persekitaran. |
| Kos menjalankan ujian | Minit CPU. | Token model juga. Penilaian lima baris menggunakan kira-kira 10 hingga 12 ribu token hakim dan mengambil masa kira-kira seminit dalam ujian semula untuk pelajaran ini. |

## Kandungan pelajaran ini

| Laluan | Kandungannya |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push ke `main`: bina dan uji, gunakan pada persekitaran pementasan, jalankan ujian ringkas, kemudian promosikan ke pengeluaran selepas mendapat kelulusan. |
| `workflows/evaluate-agent.yml` | Pintu kawalan permintaan tarik: pemeriksaan luar talian untuk semua orang, penilaian langsung untuk permintaan tarik daripada repositori yang sama. |
| `smoke-cases.json` | Lima kes ujian ringkas yang boleh dijalankan semula, mengikut format yang digunakan oleh aliran kerja ujian ringkas kursus. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Takrif penilaian dan set datanya yang mengandungi lima baris. |
| `evals/evidence.jq` | Membina artifak bukti daripada senarai yang dibenarkan supaya jawapan ejen tidak meninggalkan pelaksanaan. |
| `rollback.md` | Panduan prosedur undur balik. |

Aliran kerja berada dalam folder ini, bukan dalam `.github/workflows/`, jadi aliran kerja tersebut tidak akan berjalan dalam repositori kursus. Salin aliran kerja itu ke dalam repositori anda sendiri untuk menggunakannya ([langkah 5](#step-5-copy-and-adapt-the-templates)).

## Gambaran keseluruhan saluran paip

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Pintu kawalan | Lokasi | Perkara yang menghentikan saluran paip |
| --- | --- | --- |
| Ujian unit | `build-test`, `offline-checks` | Sebarang ujian ejen gagal, atau ejen tidak mempunyai ujian. |
| `azd ai agent doctor --local-only` | `build-test` | Takrif projek atau fail pembungkusan rosak. Tiada log masuk Azure diperlukan. |
| Kes ujian ringkas | `deploy-staging`, `promote-production` | Versi yang digunakan tidak menjawab atau terkeluar daripada peranannya. |
| Kadar lulus penilaian | `live-eval` | Kurang daripada 80 peratus baris lulus. |
| Kelulusan persekitaran | `evaluation`, `production` | Penyemak yang diwajibkan belum memberikan kelulusan. |
| Pemeriksaan versi yang disediakan | `promote-production` | Titik akhir tidak menyediakan versi yang baru sahaja anda promosikan. |

## Langkah 1: Jalankan pemeriksaan pada komputer anda

Jalankan perkara yang dijalankan oleh kerja `build-test` supaya saluran paip yang gagal tidak mengejutkan anda.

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

Kemudian jalankan pemeriksaan projek luar talian. Pemeriksaan ini tidak memerlukan log masuk: nilai ruang letak menggantikan projek Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Perintah keluar dengan kod 0 apabila sekurang-kurangnya satu pemeriksaan lulus dan tiada yang gagal, 1 apabila mana-mana pemeriksaan gagal, dan 2 apabila semua pemeriksaan dilangkau. `azd env new` menjadikan persekitaran baharu sebagai persekitaran lalai, jadi apabila selesai, padamkan folder `.azure/offline` dan jalankan `azd env select <your-environment>` untuk kembali kepada persekitaran anda sendiri.

## Langkah 2: Jalankan semula kes ujian ringkas

`smoke-cases.json` mempunyai format yang sama seperti fail yang digunakan oleh aliran kerja ujian ringkas kursus. Setiap kes menghantar prompt kepada titik akhir Responses ejen dan memeriksa balasannya:

| Pengesahan | Maksud |
| --- | --- |
| `status` | Status HTTP mesti sepadan. |
| `contains_any` | Sekurang-kurangnya satu perkataan mesti muncul. |
| `contains_all` | Semua perkataan mesti muncul. |
| `contains_none` | Tiada satu pun perkataan boleh muncul. |

Padanan tidak membezakan huruf besar dan kecil, jadi ejen boleh mengungkapkan semula jawapan. `save_response_id_as` dan `use_previous_response_id` merantaikan dua giliran, iaitu cara `threading-turn-2` memeriksa sama ada ejen mengingati perkara yang anda katakan.

Pastikan kes ujian ringkas sedikit dan murah. Kes ini membuktikan ejen berfungsi dan kekal dalam skop. Penilaian menghakimi kualiti.

Saluran paip menjalankan kes ini menggunakan tindakan `JFolberth/ai-smoketest` . Anda boleh menjalankan skrip pelaksana yang sama, dipin pada komit yang sama, daripada komputer riba anda. Mula-mula gunakan ejen dan baca versi yang dihasilkannya:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Output `show` output mengandungi ID, jadi baca hanya medan yang anda perlukan: `name`, `version` dan `status`.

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

Gantikan `--agent-version 1` dengan versi yang dilaporkan `show` . Abaikan bendera itu untuk menguji versi yang disediakan oleh titik akhir. Tetapkan `FOUNDRY_PROJECT_ENDPOINT` kepada `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Padamkan `smoke-tests.py` apabila selesai. Ini salinan yang dimuat turun, bukan sebahagian daripada pelajaran.

## Langkah 3: Benarkan GitHub log masuk ke Azure tanpa rahsia

OpenID Connect (OIDC) membolehkan aliran kerja menukar token GitHub yang berjangka pendek dengan token Azure. Anda tidak menyimpan kata laluan. Azure mempercayai **kelayakan bersekutu** yang menyatakan: token daripada repositori ini dengan subjek ini boleh bertindak sebagai aplikasi ini. Tindakan `azure/login` melakukan pertukaran itu. `azd config set auth.useAzCliAuth true` kemudian menjadikan azd menggunakan semula sesi Azure CLI itu.

Terdapat dua cara untuk mencipta identiti:

| | `azd pipeline config` | Manual (portal atau `az`) |
| --- | --- | --- |
| Usaha | Satu perintah interaktif. | Lebih banyak langkah. |
| Peranan | Memberikan Contributor dan User Access Administrator secara lalai. `--principal-role` mengubah peranan. | Anda memberikan peranan yang disenaraikan oleh Learn: **Foundry User** dan **Contributor** pada projek Foundry. |
| Kelayakan bersekutu | Subjek cawangan dan permintaan tarik sahaja. | Satu untuk setiap subjek yang anda gunakan, termasuk persekitaran. |
| Pemboleh ubah | Menulis pemboleh ubah repositori. | Anda menulisnya sendiri. |
| Sesuai untuk | Pembelajaran dalam langganan kotak pasir. | Langganan kongsi dan pengeluaran. |

### Perkara yang dilakukan oleh `azd pipeline config` adalah interaktif.

`azd pipeline config` Ia tidak boleh dijalankan dengan `--no-prompt`, walaupun azd mengaktifkan mod tanpa gesaan sendiri dalam CI. Oleh sebab ia mengubah penyewa anda, pelajaran ini **tidak** menjalankannya. Perihalan di bawah diambil daripada bantuan perintah dan kod sumber azd 1.40.2.

```bash
azd pipeline config
```

Perintah itu:

1. Mencipta atau menggunakan semula (`--principal-id`, `--principal-name`), pendaftaran aplikasi Microsoft Entra dan prinsipal perkhidmatan.
2. Menetapkan peranan kepadanya. Secara lalai, Contributor dan User Access Administrator diberikan pada langganan anda, iaitu jauh lebih banyak daripada keperluan saluran paip penggunaan.
3. Menambahkan kelayakan bersekutu dengan penerbit `https://token.actions.githubusercontent.com` dan khalayak `api://AzureADTokenExchange`. Subjeknya ialah `repo:<owner>/<repo>:pull_request`, cawangan semasa anda dan `main`.
4. Menetapkan pemboleh ubah repositori **pemboleh ubah**, bukan rahsia: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` dan `AZURE_CLIENT_ID`. ID ini bukan bukti kelayakan. Rahsia hanya datang daripada `pipeline.secrets` dalam `azure.yaml`.
5. Menambahkan `.github/workflows/azure-dev.yml` permulaan jika repositori anda belum mempunyai satu. Ia tidak dipin dan mempunyai `id-token: write`aras teratas, jadi gunakan templat pelajaran ini sebagai ganti.

Ia **tidak** mencipta bukti kelayakan bersekutu untuk persekitaran GitHub. Jika anda menggunakan azd versi lama dan parameter Bicep atau Terraform anda mengandungi tanda petik, garis sendeng terbalik atau baris baharu, jalankannya sekali lagi selepas menaik taraf kepada azd 1.40.2, kerana keluaran ini mengubah cara nilai tersebut disimpan (lihat nota keluaran di [Sumber](#sources)).

Jangan gunakan `--auth-type client-credentials` untuk saluran paip ini. Ia mencipta rahsia yang kekal lama, iaitu perkara yang dielakkan oleh OIDC.

### Tambah bukti kelayakan persekitaran

Kerja yang mengisytiharkan `environment:` mendapat subjek OIDC `repo:<owner>/<repo>:environment:<name>`. Setiap satu daripada tiga persekitaran dalam templat memerlukan bukti kelayakan bersekutu tersendiri:

| Kerja | Persekitaran | Subjek |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Simpan ini sebagai `credential-production.json`, kemudian ulangi untuk dua yang lain dengan nama dan subjek masing-masing. Langkah ini tidak dijalankan untuk pelajaran ini:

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

Kemudian berikan identiti itu peranan yang disenaraikan oleh Learn untuk penggunaan kod, **Pengguna Foundry** dan **Penyumbang**, pada projek Foundry sasaran. Hadkan skop penetapan kepada projek, bukan langganan. Penggunaan kontena memerlukan peranan Azure Container Registry tambahan. Gunakan projek Foundry yang berasingan, dan sebaik-baiknya identiti berasingan, untuk produksi.

## Langkah 4: Cipta persekitaran dan pemboleh ubah

Cipta persekitaran dalam **Tetapan** > **Persekitaran**:

| Persekitaran | Digunakan oleh | Perlindungan |
| --- | --- | --- |
| `evaluation` | Penilaian langsung permintaan tarik | Penyemak yang diwajibkan. Permintaan tarik daripada repositori yang sama boleh mengedit fail aliran kerja, jadi kelulusan ini ialah kawalan yang menghalang kod yang belum disemak daripada mengakses Azure. |
| `staging` | Gunakan ke pementasan | Cawangan penggunaan: `main` sahaja. |
| `production` | Naikkan ke produksi | Penyemak yang diwajibkan (sehingga enam), **Halang semakan kendiri**, cawangan penggunaan: `main` sahaja. |

Kerja `environment:` menentukan pemboleh ubah dan rahsia persekitaran yang dibacanya, dan rahsia persekitaran hanya sampai kepada kerja selepas kelulusannya lulus. Itulah sebabnya templat membaca nilai Foundry daripada setiap persekitaran. Satu-satunya pengecualian ialah `AGENT_EVAL_ENABLED`: `live-eval` kerja `if:` dinilai sebelum persekitarannya diketahui, jadi suis itu mesti berupa **repositori** pemboleh ubah.

Tambahkan pemboleh ubah ini pada **setiap** persekitaran, dengan nilai persekitaran itu sendiri. Gunakan `gh variable set` atau halaman tetapan:

| Nama | Nilai |
| --- | --- |
| `AZURE_CLIENT_ID` | aplikasi pendaftaran aplikasi (klien) id. |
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

Kemudian hidupkan penilaian langsung. Ciri ini dimatikan sehingga anda menetapkan pemboleh ubah repositori ini:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Rahsia atau pemboleh ubah?

| Nilai | Simpan sebagai | Sebab |
| --- | --- | --- |
| ID klien, penyewa dan langganan | Pemboleh ubah (atau rahsia persekitaran jika organisasi anda lebih mengutamakannya) | Nilai ini mengenal pasti identiti. Ia bukan bukti kelayakan: subjek bukti kelayakan bersekutu menentukan pihak yang boleh log masuk. Templat membaca `secrets.X || vars.X`, jadi kedua-duanya boleh digunakan. |
| Titik akhir Foundry, ID projek, nama model | Pemboleh ubah | Konfigurasi. |
| Kata laluan, kunci, rahsia klien | Jangan simpan di mana-mana. | OIDC menghapuskannya. Jika anda menambahkannya, simpan sebagai rahsia persekitaran dan jangan sekali-kali mencetaknya. |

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
| `env:` di bahagian atas setiap fail | `AGENT_DIR`, `SERVICE` (nama perkhidmatan dalam `azure.yaml`), `SMOKE_CASES`, dan versi yang dikunci. |
| `paths:` penapis | Penapis tidak boleh membaca `env`, jadi ubah juga laluan literal. |
| `PASS_RATE`, `MAX_ROWS` | Ambang pintu kawalan dan had saiz set data dalam `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` serta set data anda sendiri. |

Setiap tindakan dalam templat dikunci kepada SHA komit penuh, dengan versi dalam komen di hujung. Semak sendiri setiap kunci. Perintah ini mencetak komit yang ditunjukkan oleh tag:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Untuk `actions/checkout` pada `v7.0.1` ia mencetak `3d3c42e5aac5ba805825da76410c181273ba90b1`, nilai dalam templat.

## Cara aliran kerja penggunaan berfungsi

`deploy-hosted-agent.yml` berjalan apabila perubahan ditolak ke `main` yang mengubah ejen, kes ujian asap atau aliran kerja, dan apabila dimulakan atas permintaan. Nilai `permissions` peringkat teratasnya kosong. Setiap kerja meminta hanya perkara yang diperlukan, dan hanya dua kerja penggunaan mendapat `id-token: write`.

### Bina dan uji

`build-test` tidak mempunyai akses Azure. Ia memasang kebergantungan ejen, menjalankan ujian unitnya (dan gagal jika tiada ujian, kerana saluran paip tanpa ujian tidak mengawal apa-apa), mengesahkan `smoke-cases.json` dengan `jq`, kemudian menjalankan `azd ai agent doctor --local-only` menggunakan nilai pemegang tempat.

### Gunakan ke pementasan

`deploy-staging` berjalan dalam persekitaran `staging` , satu demi satu (`cancel-in-progress: false`, supaya larian yang lebih baharu menunggu dan bukannya memotong penggunaan di tengah jalan). Ia log masuk dengan OIDC, kemudian:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` berjalan pada pelaksana baharu, jadi aliran kerja menetapkan setiap nilai yang diperlukan oleh `azure.yaml` ejen: penyewa, titik akhir dan ID projek, penggunaan model serta gedung vektor. Aliran kerja menulis output `show` ke fail di bawah `$RUNNER_TEMP` dan hanya mencetak versi serta status. Status mestilah `active`. Kemudian kes ujian asap dijalankan terhadap versi yang sama tepat.

Sebelum penggunaan, aliran kerja memastikan `azure.yaml` tersenarai dalam `.agentignore`ejen. azd memakejkan `azure.yaml` bersama kod melainkan anda mengecualikannya, dan kerja produksi mengedit `azure.yaml` dalam ruang kerja pelaksana. Tanpa pengecualian itu, perubahan penghalaan akan mengubah pakej dan mencipta versi baharu.

### Naikkan ke produksi

`promote-production` menunggu penyemak. Penyemak boleh meluluskan beberapa jam selepas tolakan, jadi kerja bermula dengan pengawal: jika `main` mempunyai komit yang lebih baharu daripada komit yang dibina oleh larian ini, kerja itu berhenti. Sebaliknya, luluskan larian yang lebih baharu. Kemudian:

1. **Cari versi yang sedang disediakan oleh produksi.** Pelaksana baharu tidak mempunyai keadaan azd untuk ejen itu, jadi kerja meminta API REST Foundry menentukan versi yang disediakan oleh titik akhir. 404 bermaksud ini keluaran pertama.
2. **Kunci produksi kepada versi itu.** Titik akhir mengikut versi terbaharu melainkan pemilih versi menyatakan sebaliknya, dan `azd deploy` menggunakan pemilih itu dalam `azure.yaml`. Jadi kerja menulis peraturan 100 peratus untuk versi semasa ke dalam `azure.yaml`, kemudian menjalankan `azd ai agent endpoint update "$SERVICE" --force --no-prompt` dan menyemak hasilnya dengan `azd ai agent endpoint show "$SERVICE" -o json`. Tiada versi baharu dicipta.
3. **Gunakan calon.** `azd deploy --no-prompt` mencipta versi baharu. Produksi masih menyediakan versi yang dikunci.
4. **Uji calon dengan ujian asap** melalui sesi yang dikunci kepada versi tertentu. Sesi terkunci kekal pada calon semasa pengiraannya berjalan. Selepas tamat masa melahu (15 minit secara lalai) ia bersambung semula pada versi titik akhir.
5. **Naikkan.** Tulis peraturan 100 peratus untuk calon dan jalankan `endpoint update` sekali lagi.
6. **Sahkan.** Permintaan baharu tanpa sesi mesti mendapat respons daripada versi yang dinaikkan. Respons melaporkan versinya dalam `agent_reference.version`.
7. **Jalankan ujian asap sekali lagi seperti yang dilihat oleh klien**, tanpa versi.
8. **Buat asal jika gagal.** Jika mana-mana langkah selepas penaikan gagal, kerja mengunci semula versi sebelumnya. Calon tidak akan dipadamkan. Lihat [rollback.md](rollback.md).

Tiga perkara penting, dan main semula untuk pelajaran ini memerhatikan setiap satunya:

- Pemilih itu ialah nilai literal. azd tidak mengembangkan `${VAR}` di dalam `agentEndpoint`, jadi kerja mengedit fail dalam ruang kerja pelaksana. Suntingan itu tidak pernah dikomit.
- Pemilih menerima satu peraturan pada 100 peratus. Pecahan dua peraturan ditolak dengan HTTP 400, jadi templat menghalakan semua trafik kepada satu versi.
- Keluaran pertama tidak boleh dikawal oleh pintu kawalan. Tiada versi untuk dikunci, dan pemilih lalai menyediakan versi terbaharu. Kelulusan dan ujian asap pementasan tetap melindunginya.

## Langkah 6: Kawal permintaan tarik berdasarkan penilaian

`evaluate-agent.yml` mempunyai dua kerja.

**`offline-checks`** berjalan untuk setiap permintaan tarik, termasuk daripada fork. Ia menjalankan ujian ejen, mengesahkan kes ujian asap, menyemak bahawa definisi penilaian mempunyai satu sasaran ejen dan sekurang-kurangnya satu penilai, serta gagal jika set data kosong, mempunyai baris tanpa `query`, atau melebihi `MAX_ROWS` baris. Ia tidak menggunakan token.

**`live-eval`** berjalan hanya apabila semua syarat ini dipenuhi: pemboleh ubah repositori `AGENT_EVAL_ENABLED` ialah `true`, permintaan tarik datang daripada repositori yang sama, bukan draf, dan pengarangnya bukan Dependabot. Permintaan tarik daripada fork dan Dependabot tidak mendapat rahsia atau token OIDC, jadi ia tidak akan sampai ke kerja ini. Kerja tersebut:

1. Menggunakan kod permintaan tarik sebagai ejen **sementara** yang dinamakan `<agent>-pr<number>-<run id>`, dengan memberikan nama baharu kepada perkhidmatan dalam salinan `azure.yaml`dalam pelaksana. Setiap permintaan tarik menguji kodnya sendiri dan tidak pernah menyentuh ejen sebenar.
2. Menguji ejen sementara dengan ujian asap. Lima permintaan ringkas membuktikan penggunaan berjaya sebelum penilaian menggunakan token pengadil.
3. Mendaftarkan penilaian dengan nama unik untuk larian itu, memulakannya dan menunggu:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Membina artifak **bukti** dengan `evals/evidence.jq`, menulis jadual ringkasan pada kerja, dan menggagalkan semakan jika pintu kawalan gagal.
5. Sentiasa, termasuk jika berlaku kegagalan atau pembatalan, memadamkan penilaian dan ejen sementara:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Cara kadar lulus berfungsi

`--fail-on "pass-rate=0.8"` membahagikan bilangan baris yang lulus dengan jumlah bilangan baris. Baris yang gagal, mengalami ralat atau dilangkau semuanya dikira sebagai kegagalan, jadi satu baris yang rosak memberi kesan yang sama seperti satu jawapan yang salah.

Definisi dalam `evals/azure.eval.yaml` menggunakan penilai terbina dalam `builtin.relevance` , yang memberikan skor 1 hingga 5 bagi setiap jawapan. Baris lulus apabila skornya mencapai ambang penilai, iaitu 3 melainkan anda menetapkan `initializationParameters.threshold`. Main semula mengesahkan bahawa ambang khusus penilai dihormati. Model pengadil diperoleh daripada `MODEL_DEPLOYMENT`, jadi larian itu tidak memerlukan penggunaan lain.

Dua perkara melambatkan proses semasa main semula:

- **Petakan respons kepada `{{sample.output_text}}`.** Pemetaan lalai menghantar `sample.output_items`, yang menghasilkan ralat pada baris apabila ejen memanggil alat MCP dihoskan. Baris yang mengalami ralat dikira sebagai kegagalan.
- **Gunakan nama penilaian, bukan ID-nya, untuk larian pertama.** `azd ai eval run start` memerlukan `--eval <name>` dan `--path`. Perintah `create` pelaksana baharu sentiasa mencipta kumpulan penilaian baharu, sebab itulah setiap larian mendapat nama tersendiri dan memadamkannya.

### Kod keluar

Learn menyatakan bahawa perintah keluar dengan 1 untuk pelanggaran kualiti dan kegagalan operasi. Dalam main semula, azd 1.40.2 dengan `azure.ai.evaluations` 1.0.0-beta.2 keluar dengan **2** bagi pelanggaran kualiti dan **1** bagi ralat operasi. Aliran kerja menganggap sebarang kod keluar bukan sifar sebagai kegagalan, jadi ia tidak bergantung pada perbezaan itu. Skrip anda sendiri patut melakukan perkara yang sama.

### Kandungan bukti

Eksport mentah mengandungi jawapan penuh ejen, pautan laporan dan nama pengguna, jadi aliran kerja tidak pernah memuat naiknya. `evals/evidence.jq` hanya menyalin senarai yang dibenarkan: tetapan gate, status dan kiraan larian, penggunaan token, serta bagi setiap baris, pertanyaan, versi ejen, penilai, skor, ambang, label dan alasan penilai yang dipotong kepada 300 aksara. Alasan itu mungkin memetik beberapa perkataan daripada jawapan, jadi anggap artifak itu sebagai sensitif. Ia disimpan selama 14 hari. Fail mentah dipadamkan dalam langkah pembersihan.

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

Ambil `<run-id>` daripada output `run start` . Serahkan kod keluar gate kepada `--arg gate_exit`. `export.json` mengandungi jawapan penuh dan pautan laporan, jadi ia dikecualikan daripada git. Padamkannya apabila selesai. Dalam PowerShell, gantikan `"$FOUNDRY_PROJECT_ENDPOINT"` dengan `$env:FOUNDRY_PROJECT_ENDPOINT` dan gunakan `cd lesson-13-agent-cicd\evals`.

### Alternatif (Beta)

Learn turut menerangkan `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), yang mengambil ID ejen sebagai `name:version`. Ia **Beta**, ialah tag yang boleh berubah, dan pelajaran ini tidak menjalankannya. Jika anda menggunakannya, pin pada commit yang telah disemak seperti tindakan lain di sini.

### Nota tentang Evals API

OpenAI Python SDK memaparkan notis bahawa Evals API platform OpenAI telah ditamatkan, dengan tarikh penutupan pada 30 November 2026. Larian penilaian untuk pelajaran ini masih berjaya pada 10 Disember 2026, dan halaman Learn untuk `azd ai eval` dan GitHub Action, yang disemak pada hari itu, tidak menyebut penamatan tersebut. Pelajaran ini menggunakan `azd ai eval`, iaitu laluan yang didokumenkan oleh Learn untuk saluran paip. Baca semula halaman Learn dalam [Sumber](#sources) sebelum membinanya, dan awasi sebarang perubahan.

## Perlindungan cabang

Lindungi `main` dalam **Tetapan** > **Cabang** (atau set peraturan):

- Wajibkan permintaan tarik sebelum penggabungan, dan wajibkan kelulusan daripada Code Owners. Tambahkan entri `CODEOWNERS` untuk `.github/workflows/` supaya perubahan aliran kerja perlu disemak oleh pihak yang bertanggungjawab terhadap saluran paip.
- Wajibkan semakan status **Semakan luar talian** dan **Nilai ejen permintaan tarik**.
- Wajibkan cabang dikemas kini sebelum penggabungan.
- Sekat tolakan paksa dan pemadaman.

Kerja wajib yang **dilangkau** melaporkan `Success` dan tidak menyekat penggabungan. Begitulah cara permintaan tarik daripada fork, permintaan tarik draf dan `AGENT_EVAL_ENABLED` yang belum ditetapkan melepasi gate langsung. Untuk sumbangan daripada fork, semak perubahan itu, kemudian tolak cabang ke repositori anda supaya permintaan tarik datang daripada repositori yang sama dan gate dijalankan. Anggap `AGENT_EVAL_ENABLED` yang tiada sebagai gate yang dimatikan, bukannya gate yang lulus.

## Kawalan kos

| Langkah | Cara templat menggunakannya |
| --- | --- |
| Penapis laluan | Kedua-dua aliran kerja hanya berjalan apabila ejen, penilaian, kes ujian ringkas atau fail aliran kerja berubah. |
| Keserentakan | Penilaian membatalkan larian terdahulu bagi permintaan tarik yang sama. Kerja penggunaan pula beratur, supaya penggunaan tidak terhenti di tengah jalan. |
| Peraturan langkau | Permintaan tarik draf, permintaan tarik daripada fork dan permintaan tarik Dependabot tidak pernah memulakan kerja langsung. |
| Suis | Kerja langsung kekal dimatikan sehingga `AGENT_EVAL_ENABLED` diaktifkan `true`. |
| Had baris | `MAX_ROWS` (25) menggagalkan kerja luar talian sebelum sebarang token digunakan. |
| Set data kecil | Penilaian lima baris menggunakan kira-kira 10 hingga 12 ribu token penilai dan mengambil masa 50 hingga 75 saat. |

Panggilan penilai dikira dalam kuota token seminit penggunaan, jadi dua permintaan tarik yang dinilai serentak mungkin mendapat HTTP 429 pada penggunaan kecil. Jika itu berlaku, gunakan penggunaan berasingan untuk CI. Jika pelaksana terhenti sebelum langkah pembersihan, ejen dan penilaian sementara masih tertinggal. Bersihkan yang tertinggal sekali-sekala: ejen dinamakan `<agent>-pr<number>-<run id>`, penilaian `pr<number>-<run id>-<attempt>`. Memadamkan penilaian tidak memadamkan set data yang dibacanya: selepas arahan pelajaran ini dijalankan semula, set data bernama `eval-data-<timestamp>` yang sepadan dengan `evals/dataset.jsonl` masih ada dalam projek, jadi bersihkan juga set data itu (lihat [Pembersihan](#clean-up)). Jangan jalankan semula gate permintaan tarik mengikut jadual. Penilaian berterusan bagi persekitaran produksi ialah [Pelajaran 12](../lesson-12-production-monitoring/README.md).

## Undur balik

`rollback.md` ialah buku panduan operasi. Ringkasnya: undur balik ialah perubahan penghalaan, bukannya penggunaan semula. Halakan titik akhir kepada versi terakhir yang berfungsi menggunakan `azd ai agent endpoint update`, kemudian sahkan versi yang memberikan respons. Jangan tergesa-gesa memadamkan versi yang bermasalah. Learn menyatakan dengan jelas bahawa pemadaman bukanlah undur balik.

## Perkukuh saluran paip

| Amalan | Sebab |
| --- | --- |
| Pin setiap tindakan pada SHA commit penuh, dengan versi dalam ulasan di hujung | Tag boleh berubah. Tag yang dicerobohi akan berjalan dalam saluran paip anda dengan kebenaran anda. |
| Benarkan Dependabot mengemas kini pin | Lihat petikan di bawah. Ia mengemas kini SHA dan ulasan bersama-sama. |
| Hidupkan dasar repositori yang mewajibkan SHA commit penuh untuk tindakan | Platform kemudian menolak tindakan yang tidak dipin dan bukannya bergantung pada semakan. |
| `permissions: {}` di bahagian atas, kemudian bagi setiap kerja | Sesuatu kerja tidak mendapat apa-apa yang tidak dimintanya. `id-token: write` hanya muncul pada kerja yang log masuk ke Azure. |
| `persist-credentials: false` semasa checkout | Token kerja tidak ditinggalkan dalam repositori yang telah di-checkout. |
| Jangan sekali-kali gunakan `pull_request_target` dengan kod daripada permintaan tarik | Ia berjalan dengan rahsia. Templat ini menggunakan `pull_request`. |
| Jangan sekali-kali meletakkan `${{ github.event.* }}` teks di dalam `run:` | Tajuk dan nama cabang yang tidak dipercayai menjadi kod shell. Hantar nilai itu melaluinya `env:`. |
| Jangan cetak `azd env get-values` atau output mentah `azd ai agent show` mereka | Ia mengandungi ID dan titik akhir. Cetak dua medan yang anda perlukan sahaja. |
| Jauhkan ID daripada langkah `env:` yang tidak dapat anda sembunyikan | GitHub mencetak nilai `env:` sesuatu langkah di bahagian atas lognya, jadi templat menghantar ID larian melalui fail dalam `$RUNNER_TEMP`. |
| Semak perubahan pada `.github/workflows/` melalui Code Owners | Permintaan tarik daripada repositori yang sama boleh mengubah aliran kerja yang mendapat akses Azure. Kelulusan `evaluation` persekitaran ialah kawalan kedua. |

Dependabot hanya membaca aliran kerja di bawah `.github/workflows/`, jadi salin templat terlebih dahulu. Simpan ini sebagai `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Penyelesaian masalah

| Gejala | Punca | Penyelesaian |
| --- | --- | --- |
| `azure/login` gagal dengan `AADSTS70021`, tiada rekod identiti bersekutu yang sepadan | Subjek OIDC kerja itu tidak mempunyai kelayakan bersekutu. Kerja yang menggunakan `environment:` menggunakan subjek persekitaran, dan `azd pipeline config` tidak menciptanya. | Tambahkan kelayakan untuk `repo:<owner>/<repo>:environment:<name>` ([langkah 3](#add-the-environment-credentials)). |
| `azure/login` tidak boleh mendapatkan token ID | Kerja itu tidak mempunyai `id-token: write`. | Tambahkan kebenaran itu pada kerja tersebut sahaja. |
| `azd deploy` atau `azd ai agent delete` gagal dengan ralat kebenaran (biasanya HTTP 403) | Identiti itu tidak mempunyai peranan Foundry User atau Contributor pada projek. | Berikan kedua-dua peranan pada skop projek. |
| `azd ai agent show` gagal dalam persekitaran azd yang baharu | `show` membaca nilai yang `azd deploy` ditulis oleh persekitaran azd, dan pelaksana baharu belum memilikinya. | Jalankan `show` selepas `azd deploy` dalam kerja yang sama. `azd ai agent endpoint show` berfungsi dalam persekitaran baharu. |
| `azd ai agent doctor` (tanpa `--local-only`) gagal pada **Ejen yang dihoskan aktif** | Ejen itu belum digunakan pada projek tersebut. | Jalankan `azd deploy`. Saluran paip hanya menggunakan `--local-only` sebelum penggunaan. |
| "Hentikan jika commit yang lebih baharu telah masuk" | Anda meluluskan atau menjalankan semula larian yang lebih lama. | Luluskan larian yang paling baharu. Undur balik bermaksud memasang pin semula, bukannya menjalankan semula ([rollback.md](rollback.md)). |
| Kes ujian ringkas gagal pada `contains_any` | Sama ada regresi sebenar atau perkataan yang digunakan telah berubah. | Baca balasan dalam log kerja, jalankan kes yang sama dari komputer riba anda ([langkah 2](#step-2-replay-the-smoke-cases)), kemudian betulkan arahan atau luaskan perkataan yang diterima. |
| Penilaian mempunyai `errored` baris | Pemetaan respons lalai menghasilkan ralat pada baris panggilan alat. | Petakan `response` kepada `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` gagal | Larian pertama memerlukan nama penilaian dan `--path`. | Hantarkan nama itu, seperti yang dilakukan oleh aliran kerja. |
| Langkah gate keluar dengan kod 2 | Pelanggaran kualiti (lihat [Kod keluar](#exit-codes)). | Baca jadual ringkasan kerja, kemudian betulkan ejen atau ambang. |
| `azd ai eval` memberi amaran bahawa keadaan sambungan tidak dapat dibaca | `delete` dijalankan di luar projek azd. Amaran itu tidak berbahaya. | Abaikannya. Pastikan penilaian telah dipadamkan. |
| Penilaian mendapat HTTP 429 | Kuota penggunaan penilai telah habis. | Tunggu dan jalankan semula, naikkan kuota atau gunakan penggunaan berasingan untuk CI. |
| "Tiada ujian/test_*.py" ralat | Ejen itu tidak mempunyai ujian unit. | Tambahkan ujian. Saluran paip tanpa ujian tidak mengawal apa-apa. |
| Ejen yang tertinggal bernama `<agent>-pr<number>-<run id>` | Langkah pembersihan tidak berjalan. | Padamkannya dalam portal Foundry. |

## Pembersihan

Jika anda membina saluran paip sebenar untuk latihan, buang perkara yang anda cipta:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Arahan pertama memadamkan ejen yang diterangkan oleh `dev-onboarding` perkhidmatan dalam `azure.yaml` , termasuk semua versinya. Jalankannya dalam folder ejen: azd mencari nama perkhidmatan dalam `azure.yaml`, jadi nama ejen yang berbeza daripada nama perkhidmatan akan ditolak. Tambahkan `--version <number>` untuk memadamkan satu versi. `azd ai eval delete` mengalih keluar penilaian dan laluannya, bukan set data yang dibacanya. Set data bernama `eval-data-<timestamp>` yang barisnya sepadan dengan `evals/dataset.jsonl` kekal dalam projek, jadi senaraikan dan padamkannya juga. Arahan set data datang daripada sambungan Beta yang berasingan, dan `azure.ai.dataset` sambungan itu [Pelajaran 9](../lesson-9-agent-optimizer/README.md#clean-up) menunjukkan cara memasangnya, arahan yang digunakan dan sebab anda perlu menyemak baris set data sebelum memadamkannya berdasarkan awalan. Kemudian padamkan persekitaran dalam **Tetapan** > **Persekitaran** serta pemboleh ubah `AGENT_EVAL_ENABLED` , dan buang aliran kerja yang disalin. Memadamkan pendaftaran aplikasi akan mengalih keluar kelayakan bersekutunya.

## Perkara yang disahkan

Disemak pada 10 Disember 2026 dengan azd 1.40.2, `azure.ai.agents` 1.3.1 dan `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Jalankan secara langsung** terhadap projek Microsoft Foundry sementara, dengan menjalankan sendiri arahan yang dijalankan oleh aliran kerja menggunakan identiti pembangun:

- Mengguna pakai `azure.yaml` Pelajaran 4 ke dalam folder sementara dengan `azd ai agent init --template`, kemudian `azd deploy --no-prompt`.
- Lima kes ujian ringkas (5 daripada 5 lulus), kedua-duanya melalui skrip pelaksana dalam [Langkah 2](#step-2-replay-the-smoke-cases) dan sebagai permintaan biasa dalam [`rollback.md`](rollback.md), dalam bash dan PowerShell.
- Memasang pin titik akhir pada versi, menggunakan versi baharu, mempromosikannya, menyemak versi yang disediakan melalui `agent_reference.version`, melakukan undur balik dan `azd ai agent delete --version`.
- Perubahan `.agentignore` : pakej kod daripada Pelajaran 4 sendiri `.agentignore`, `azd package` meletakkan `azure.yaml` dalam pakej kod. Dengan `azure.yaml` dikecualikan, menukar pemilih versi dan menjalankan `azd deploy --no-prompt` sekali lagi tidak mencipta versi baharu.
- Gate penilaian: `create`, `run start`, `run show --wait --fail-on`, `run output export`, dan `delete`, termasuk penapis bukti, ambang bagi setiap penilai dan kod keluar.
- Aliran kerja ejen sementara bagi setiap permintaan tarik, dengan pembersihan.
- `azd ai agent doctor --local-only` (7 lulus, 0 gagal, 8 dilangkau).

**Disemak secara luar talian:** `tests/test_agent_cicd.py` menghuraikan kedua-dua aliran kerja dan menyemak pin, kebenaran, pencetus, kes ujian asap, fail penilaian, penapis bukti serta arahan dan bendera dalam README ini. `actionlint` 1.7.12 tidak melaporkan apa-apa untuk mana-mana templat apabila diperiksa dengan ShellCheck.

**Tidak dijalankan:**

- Larian aliran kerja yang dihoskan GitHub, jadi kelulusan persekitaran, log masuk OIDC daripada pelaksana, tingkah laku konkurensi semasa tugas menunggu kelulusan dan muat naik artifak tidak diuji.
- `azd pipeline config` dan `az ad app federated-credential create`. Huraian mereka berdasarkan teks bantuan dan kod sumber azd.
- Perihal `microsoft/ai-agent-evals` tindakan.
- Set minimum peranan Azure. Ulangan semula menggunakan identiti pembangun.
- Sama ada pemadaman ejen turut memadamkan identiti ejen Entra.
- Projek pementasan dan pengeluaran yang berasingan. Ulangan semula menggunakan satu projek untuk kedua-dua peringkat.

## Sumber

- [Sediakan CI/CD untuk ejen dihoskan dengan Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (pratonton)
- [Sediakan CI/CD untuk ejen yang dihoskan](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Cara menjalankan penilaian dalam GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (pratonton)
- [Jalankan penilaian ejen dengan CLI azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (pratonton)
- [Gambaran keseluruhan sambungan penilaian Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promosikan ejen yang dihoskan ke persekitaran pengeluaran dengan Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Urus ejen yang dihoskan](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Kitar hayat pembangunan ejen dalam Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Ejen yang dihoskan dalam Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Jadual persaraan model](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Sahkan diri ke Azure daripada GitHub Actions menggunakan OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Terokai sokongan Azure Developer CLI untuk CI/Saluran paip CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Nota keluaran azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Perihal pengukuhan keselamatan dengan OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Mengurus persekitaran untuk pelaksanaan](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Rujukan penggunaan selamat](https://docs.github.com/en/actions/reference/security/secure-use)
- [Memastikan actions anda sentiasa terkini dengan Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Menggunakan syarat untuk mengawal pelaksanaan tugas](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) dan [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Langkah seterusnya

- Pantau ejen selepas keluaran: [Pelajaran 12: pemantauan pengeluaran](../lesson-12-production-monitoring/README.md).
- Tingkatkan ejen berdasarkan jejaknya sebelum keluaran seterusnya: [Pelajaran 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Jalankan kerja berjadual pada ejen anda: [Pelajaran 10: rutin](../lesson-10-routines/README.md).
- Berikan memori dan kemahiran kepada ejen: [Pelajaran 14: memori dan kemahiran](../lesson-14-memory-and-skills/README.md).
- Semak semula pelaksanaan itu sendiri: [Pelajaran 4](../lesson-4-agentdeployment/README.md) dan [Pelajaran 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->