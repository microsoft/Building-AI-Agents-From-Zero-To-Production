# Mengembalikan versi agen yang di-host

Versi agen yang di-host bersifat immutable, dan nomor versi tidak pernah digunakan kembali. Karena itu, rollback merupakan sebuah **perubahan perutean**: yang mengarahkan endpoint agen ke versi terakhir yang berfungsi. Tidak ada yang dibangun ulang atau diterapkan ulang, dan versi yang bermasalah tetap tersedia untuk diagnosis.

> **Status:** diperiksa pada 10 Desember 2026 dengan azd 1.40.2 dan `azure.ai.agents` ekstensi 1.3.1. Sebagian panduan Learn untuk CI/CD agen yang di-host ditandai sebagai **(pratinjau)**, sehingga perintah dan output dapat berubah. Runbook ini merupakan bagian dari [Pelajaran 13](README.md).

## Sebelum memulai

Anda memerlukan tiga hal:

- Nama **agen** (nama `name` layanan di `azure.yaml`) dan **nama layanan** (kunci di bawah `services:`). Dalam pelajaran, keduanya adalah `dev-onboarding` untuk keduanya. Perintah `azd ai agent` menggunakan nama layanan. azd berhenti dengan `no azure.ai.agent service named '<agent-name>' found in azure.yaml` ketika Anda memberikan nama agen yang berbeda dari nama layanan. URL permintaan di bawah menggunakan nama agen.
- Nomor **versi terakhir yang berfungsi**. Ringkasan pekerjaan dari proses yang gagal mencantumkannya sebagai `Previous version`. Anda juga dapat membacanya di portal Foundry.
- Lingkungan azd untuk tahap yang sedang Anda perbaiki, dibuat dengan `azd env new` atau dipilih dengan `azd env select <environment>`, serta kredensial proyek yang sudah digunakan untuk masuk.

## 1. Patok endpoint ke versi yang berfungsi

Endpoint menyajikan versi terbaru kecuali ada pemilih versi yang menentukan sebaliknya. Tambahkan pemilih ke layanan di `azure.yaml`. Gunakan nomor versi literal, satu aturan, dan 100 persen lalu lintas. azd tidak mengembangkan referensi `${VAR}` di dalam blok ini.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

Terapkan. Ini tidak membuat versi baru:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Langkah **Pulihkan versi sebelumnya** di pipeline melakukan hal yang sama secara otomatis jika langkah setelah promosi gagal, dan melaporkan peringatan. Langkah itu hanya memulihkan versi sebelumnya. Langkah itu tidak pernah menghapus kandidat.

## 2. Periksa versi yang disajikan endpoint

Baca kembali pemilihnya. Output harus menunjukkan satu aturan untuk versi yang berfungsi dengan 100 persen lalu lintas:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Lalu pastikan dengan permintaan sungguhan. Kirim satu **tanpa** sesi, karena sesi yang dipatok ke suatu versi akan tetap menggunakan versi itu selama komputasinya berjalan. Respons menyebutkan versi yang menjawab di `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

Terakhir, jalankan ulang kasus uji asap dengan cara yang sama seperti pipeline ([Langkah 2 pelajaran](README.md#step-2-replay-the-smoke-cases)). Kasus-kasus itu tidak mengirim versi, sehingga menguji rute yang digunakan klien Anda.

## 3. Pahami siapa yang masih menggunakan versi bermasalah

- **Permintaan baru** mengikuti endpoint, sehingga mencapai versi yang berfungsi segera setelah pembaruan berhasil.
- **Sesi yang dipatok ke suatu versi** tetap berjalan di versi tersebut. Setelah batas waktu tidak aktif (15 menit secara default) sesi seperti itu akan dilanjutkan menggunakan versi endpoint.

## 4. Perbaiki secara permanen

Mematok ulang hanyalah solusi sementara. Setelah mengetahui penyebabnya, kirimkan perbaikan melalui pipeline:

1. Kembalikan atau perbaiki perubahan di `main`. Pipeline kemudian menerapkan **versi baru** mematok produksi ke versi yang sedang aktif, menguji kandidat dengan uji asap, lalu mempromosikannya setelah disetujui.
2. Jangan jalankan ulang proses workflow dari commit lama. Langkah pertamanya sengaja berhenti ketika `main` memiliki commit yang lebih baru, sehingga proses lama tidak akan pernah menimpa rilis yang lebih baru.
3. Catat nomor versi dan alasannya dalam catatan rilis (pull request atau issue). Pemancangan ulang manual tidak disimpan di git, karena pipeline mengubah `azure.yaml` hanya di salinan runner.

## Hapus versi yang bermasalah hanya sebagai pembersihan

Menghapus versi bukanlah rollback, karena tindakan itu tidak mengubah versi yang disajikan endpoint. Setelah endpoint dipatok dengan aman dan versi tersebut tidak lagi diperlukan, hapus versi itu saja:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Tanpa `--version`, perintah ini menghapus seluruh agen beserta semua versinya. `--force` mengakhiri sesi aktif dan diperlukan sebagai persetujuan saat Anda menjalankannya dengan `--no-prompt`.

## Jika rute tidak berubah

| Gejala | Kemungkinan penyebab | Tindakan |
| --- | --- | --- |
| `endpoint update` meminta Anda mengonfirmasi perubahan | azd meminta persetujuan untuk perubahan yang berpotensi merusak kompatibilitas. `--force` melewati konfirmasi. | Baca pesannya, lalu berikan `--force` jika perubahan itu memang yang Anda inginkan. |
| `endpoint show` masih mencantumkan versi yang bermasalah | Aturan tersebut tidak disimpan dalam `azure.yaml` yang dibaca azd. | Pastikan Anda berada di folder agen dan nama layanannya cocok, lalu perbarui lagi. |
| Permintaan masih berasal dari versi yang bermasalah | Pemanggil menggunakan sesi yang dipatok ke versi tersebut. | Mulai sesi baru atau tunggu hingga batas waktu tidak aktif. |
| `azd ai agent show` gagal | Perintah itu membaca nilai yang `azd deploy` ditulis ke lingkungan azd, sedangkan lingkungan ini belum memiliki nilai apa pun. | Gunakan `azd ai agent endpoint show`. Cara ini berfungsi di lingkungan baru. |
| Pipeline tidak memulihkan versi | Kegagalan terjadi sebelum promosi, jadi produksi tidak pernah dialihkan. | Tidak perlu melakukan apa pun. Periksa endpoint untuk memastikan. |

## Lihat juga

- [Pelajaran 13: Kirim agen dengan CI/CD](README.md)
- [Kelola agen yang di-host](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promosikan agen yang di-host ke produksi dengan Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->