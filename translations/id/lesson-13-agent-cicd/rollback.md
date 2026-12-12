# Memutar kembali agen ter-host

Versi agen ter-host bersifat immutable dan nomor versi tidak pernah digunakan kembali. Karena itu, rollback adalah **perubahan perutean**: mengarahkan endpoint agen ke versi terakhir yang berfungsi baik. Tidak ada yang dibangun ulang atau di-deploy ulang, dan versi yang bermasalah tetap tersedia untuk diagnosis.

> **Status:** diperiksa pada 10 Desember 2026 dengan azd 1.40.2 dan `azure.ai.agents` extension 1.3.1. Beberapa bagian panduan Learn untuk CI/CD ditandai sebagai **(pratinjau)**, sehingga perintah dan output dapat berubah. Runbook ini merupakan bagian dari [Pelajaran 13](README.md).

## Sebelum memulai

Anda memerlukan tiga hal:

- Nama **agen** (nama `name` layanan di `azure.yaml`) dan **nama layanan** (kunci di bawah `services:`). Dalam pelajaran, keduanya adalah `dev-onboarding` . Perlu diketahui, `azd ai agent` perintah menggunakan nama layanan. azd akan berhenti dengan `no azure.ai.agent service named '<agent-name>' found in azure.yaml` jika Anda memberikan nama agen yang berbeda dari nama layanan. URL permintaan di bawah menggunakan nama agen.
- Nomor versi **terakhir yang berfungsi baik**. Ringkasan tugas dari proses yang gagal mencantumkannya sebagai `Previous version`. Anda juga dapat melihatnya di portal Foundry.
- Lingkungan azd untuk tahap yang sedang Anda perbaiki, yang dibuat dengan `azd env new` atau dipilih dengan `azd env select <environment>`, serta kredensial proyek yang sudah digunakan untuk masuk.

## 1. Kunci endpoint ke versi yang berfungsi baik

Endpoint akan melayani versi terbaru kecuali jika pemilih versi menentukan sebaliknya. Tambahkan pemilih ke layanan di `azure.yaml`. Gunakan nomor versi literal, satu aturan, dan 100 persen lalu lintas. azd tidak mengembangkan `${VAR}` referensi di dalam blok ini.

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

Terapkan perubahan. Ini tidak membuat versi baru:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Langkah pipeline **Pulihkan versi sebelumnya** melakukan hal yang sama secara otomatis jika langkah setelah promosi gagal, dan menampilkan peringatan. Langkah itu hanya memulihkan versi sebelumnya. Langkah tersebut tidak pernah menghapus versi kandidat.

## 2. Periksa versi yang dilayani endpoint

Baca kembali pemilihnya. Output harus menampilkan satu aturan untuk versi yang berfungsi baik, dengan 100 persen lalu lintas:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Lalu pastikan dengan permintaan nyata. Kirim satu permintaan **tanpa** sesi, karena sesi yang dikunci ke suatu versi akan tetap menggunakan versi tersebut selama komputasinya berjalan. Respons menyebutkan versi yang memberikan jawaban di `agent_reference.version`:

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

Terakhir, jalankan ulang kasus uji asap dengan cara yang sama seperti pipeline ([Langkah 2 pelajaran](README.md#step-2-replay-the-smoke-cases)). Kasus tersebut tidak mengirimkan versi, sehingga menguji rute yang digunakan klien Anda.

## 3. Pahami siapa yang masih menggunakan versi bermasalah

- **Permintaan baru** mengikuti endpoint, sehingga permintaan tersebut mencapai versi yang berfungsi baik segera setelah pembaruan berhasil.
- **Sesi yang dikunci ke suatu versi** akan terus berjalan pada versi itu. Setelah batas waktu tidak aktif (15 menit secara default) sesi tersebut akan dilanjutkan menggunakan versi pada endpoint.

## 4. Perbaiki secara tuntas

Mengunci ulang versi hanyalah solusi sementara. Setelah mengetahui penyebabnya, kirimkan perbaikan melalui pipeline:

1. Batalkan atau perbaiki perubahan pada `main`. Pipeline kemudian men-deploy **versi baru** , mengunci produksi ke versi yang sedang aktif, menjalankan uji asap pada kandidat, lalu mempromosikannya setelah mendapat persetujuan.
2. Jangan jalankan ulang proses workflow dari commit lama. Langkah pertamanya sengaja berhenti jika `main` memiliki commit yang lebih baru, sehingga proses lama tidak akan pernah menimpa rilis yang lebih baru.
3. Catat nomor versi dan alasannya di catatan rilis (permintaan pull atau sebuah issue). Penguncian ulang versi secara manual tidak disimpan di git, karena pipeline hanya mengubah `azure.yaml` salinan di runner.

## Hapus versi yang bermasalah hanya sebagai pembersihan

Menghapus versi bukanlah rollback, karena tindakan itu tidak mengubah versi yang dilayani endpoint. Setelah endpoint dikunci dengan aman dan versi tersebut tidak lagi diperlukan, hapus versi itu saja:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Tanpa `--version`, perintah tersebut menghapus seluruh agen beserta semua versinya. `--force` mengakhiri sesi aktif dan diperlukan sebagai persetujuan saat Anda menjalankannya dengan `--no-prompt`.

## Jika rute tidak berubah

| Gejala | Kemungkinan penyebab | Tindakan |
| --- | --- | --- |
| `endpoint update` meminta Anda mengonfirmasi perubahan | azd meminta persetujuan untuk perubahan yang berpotensi merusak. `--force` melewati konfirmasi. | Baca pesannya, lalu berikan `--force` jika perubahan itu memang yang Anda inginkan. |
| `endpoint show` masih mencantumkan versi yang bermasalah | Aturan tidak disimpan dalam `azure.yaml` yang dibaca azd. | Pastikan Anda berada di folder agen dan nama layanan cocok, lalu perbarui lagi. |
| Permintaan masih dilayani oleh versi yang bermasalah | Pemanggil menggunakan sesi yang dikunci ke versi tersebut. | Mulai sesi baru atau tunggu hingga batas waktu tidak aktif. |
| `azd ai agent show` gagal | Perintah itu membaca nilai yang `azd deploy` ditulis ke lingkungan azd, tetapi lingkungan ini belum memilikinya. | Gunakan `azd ai agent endpoint show`. Cara ini berfungsi pada lingkungan yang baru dibuat. |
| Pipeline tidak memulihkan versinya | Kegagalan terjadi sebelum promosi, sehingga produksi tidak pernah dialihkan. | Tidak perlu melakukan apa pun. Periksa endpoint untuk memastikannya. |

## Lihat juga

- [Pelajaran 13: Rilis agen dengan CI/CD](README.md)
- [Mengelola agen ter-host](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Mempromosikan agen ter-host ke produksi dengan Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->