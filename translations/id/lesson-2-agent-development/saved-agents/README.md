# Jalankan tugas orientasi yang sama dengan dua runtime prompt Foundry

Sebuah [agen prompt tersimpan](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) memiliki nama dan versi di proyek Foundry Anda. Foundry menjalankan instruksinya. Ini berbeda dari contoh DevUI Lesson 2, yang menggunakan Python untuk mengatur panggilan model, dan dari [agen ter-host Lesson 4](../../lesson-4-agentdeployment/README.md), tempat Foundry menjalankan **kode Anda**.

| Coba ini | Hal yang perlu diperhatikan |
| --- | --- |
| [Runtime prompt default](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Agen berversi menjawab pertanyaan daftar periksa. Tidak ada kontainer, orkestrasi kustom, atau alat harness. |
| [Harness Microsoft Copilot (pratinjau)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Tetap berupa agen prompt. Agen ini dapat menulis daftar periksa ke ruang kerja terkelolanya dan membacanya pada giliran berikutnya. Tidak ada image Docker atau harness lokal yang perlu dijalankan. |

## 1. Buat agen prompt default

Pasang [dependensi root](../../../../requirements.txt), masuk dengan `az login`, lalu salin [`.env.example`](../../../../.env.example) ke `.env` di root repositori. Tetapkan `FOUNDRY_PROJECT_ENDPOINT` dan `FOUNDRY_MODEL` ke **proyek** endpoint dan **nama deployment**. Identitas Anda memerlukan akses **Foundry User** ke proyek tersebut.

Dari root repositori:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Cari `Created onboarding-…, version …` yang diikuti daftar periksa yang tidak kosong. Skrip ini membuat agen dengan nama unik, memulai percakapan, memanggil endpoint Responses agen, lalu menghapus percakapan dan agen contoh saat keluar. SDK `allow_preview=True` mengaktifkan **klien yang tercakup pada agen**; tetapi tidak mengaktifkan harness Copilot. Panggilan ini menimbulkan penggunaan model. Jika Anda menghentikan proses sebelum pembersihan, hapus hanya agen contoh yang dicetak di Foundry.

## 2. Coba harness Copilot terkelola (pratinjau publik)

Gunakan **nama agen baru**: Anda tidak dapat menambahkan atau menghapus harness dengan mengubah versi agen yang sudah ada selama pratinjau ini. Periksa [wilayah dan model yang didukung](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) terlebih dahulu. Deployment harus mendukung penalaran dan pemanggilan alat; deployment model milik sendiri tidak didukung. Pratinjau ini tidak memiliki SLA produksi.

Gunakan **proyek pembelajaran yang sudah ada** dan deployment model. Pasang [azd dan ekstensi Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), masuk dengan `azd auth login`, lalu buka `managed-harness` di terminal. Aktifkan pratinjau untuk shell tersebut:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Di Bash, gunakan `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Tetapkan lingkungan azd secara eksplisit: lingkungan ini terpisah dari `.env`Python repositori. Ganti placeholder di bawah dengan nilai yang sudah ada. Jika `onboarding-checklist` sudah digunakan, ubah `name` layanan di `azure.yaml` menjadi nama baru sebelum deployment.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Periksa versi yang dipublikasikan: definisinya harus memiliki `kind: prompt`, `harness.type: microsoft_copilot_preview`, dengan hanya operasi baca file/yang diaktifkan dalam kumpulan alat harness. Contoh ini tidak memerlukan shell, akses web, subagen, atau koneksi alat.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Cari operasi file dalam jejak respons, bukan hanya klaim bahwa file telah ditulis. Dalam keluaran SDK, operasi tersebut berupa `function_call` item seperti `create` dan `view`, masing-masing diikuti oleh `function_call_output`. Giliran kedua harus menggunakan **percakapan yang sama**. Percakapan baru memiliki ruang kerja terpisah dan tidak dapat melihat file tersebut; ruang kerja ini bukan penyimpanan dokumen permanen. Dalam kode SDK, gunakan endpoint Responses **agen** dan percakapan eksplisit pada setiap permintaan. Endpoint Responses tingkat proyek tidak dapat dipertukarkan dalam kasus ini.

Membaca kembali daftar periksa sebagai teks berbeda dengan mengembalikan file yang dapat diunduh. Untuk mengembalikan file yang dihasilkan atau menggunakan Toolbox, **identitas agen** juga memerlukan Foundry User pada proyek; memberikan akses tersebut hanya kepada pengembang tidak cukup. Lab ini tidak memerlukan kedua kemampuan tersebut.

Setelah selesai, jalankan `azd ai agent delete` di direktori contoh ini. Periksa nama target pada perintah konfirmasi; jangan **pernah** menghapus proyek bersama atau grup sumber daya. Dalam skrip, `--no-prompt` juga memerlukan `--force` sebagai persetujuan eksplisit. Lihat [Gunakan harness Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) untuk mengetahui batasan alat, file, identitas, dan pratinjau saat ini.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->