# Setelah penerapan

Pastikan versi agen Anda **aktif** di portal Foundry sebelum memulai
[backend ChatKit Pelajaran 4](../README.md#3-start-the-chatkit-backend). Membuat versi akan memulai
proses penyediaan; tidak ada perintah `start` terpisah.

Jalur yang direkomendasikan `azd` menerapkan kode ke sebuah **yang sudah ada** proyek. Opsionalnya, `infra/`
file Bicep hanya menyediakan registry dan grup sumber daya; file-file tersebut **tidak** membuat Foundry
proyek, menetapkan izin registry, atau menerapkan kode agen. File-file tersebut tidak digunakan oleh `azure.yaml`.

Setelah selesai, hapus versi agen pelatihan dan gambar apa pun yang Anda buat. Hapus resource
group hanya jika resource group tersebut khusus untuk latihan ini. Jangan hapus proyek Foundry bersama, model
deployment atau penyimpanan vektor karyawan.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan layanan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Meskipun kami berupaya untuk mencapai akurasi, harap diketahui bahwa terjemahan otomatis mungkin mengandung kesalahan atau ketidakakuratan. Dokumen asli dalam bahasa aslinya harus dianggap sebagai sumber yang sah. Untuk informasi penting, disarankan menggunakan terjemahan profesional oleh manusia. Kami tidak bertanggung jawab atas kesalahpahaman atau penafsiran yang keliru yang timbul dari penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->