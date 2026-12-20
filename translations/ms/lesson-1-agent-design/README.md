# Pelajaran 1: Reka Bentuk Ejen AI

Dalam pelajaran ini, anda akan mereka bentuk pembantu untuk minggu pertama seorang pembangun di tempat kerja. Anda akan memilih jenis ejen, menentukan pihak yang mengendalikan penghalaan antara pakar, dan memadankan setiap tugas orientasi dengan alat dan data yang diperlukan.

> **Sebelum anda memulakan kursus.** Pelajaran pertama ini bersifat konseptual — tiada kod untuk dijalankan.
> Mulai [Pelajaran 2](../lesson-2-agent-development/README.md) dan seterusnya, anda memerlukan: langganan **Azure
> dengan akses kepada** Microsoft Foundry **Microsoft Foundry**, model **`gpt-5.1` model**
> (`gpt-5-codex` untuk tugas pengekodan), **Python 3.12+**, serta **Azure CLI**
> (`az login`). Lihat [Perkara yang Anda Perlukan](../README.md#what-you-need) dalam README kursus untuk
> senarai lengkap dan pautannya.

## Apakah Ejen AI?

![Apakah Ejen AI?](../../../translated_images/ms/what-are-ai-agents.47a544a1d03481ab.webp)

Ejen menggunakan model dan arahan untuk menentukan cara melaksanakan tugas. Contohnya, apabila pekerja baharu bertanya “Siapa yang menguruskan pasukan saya?”, ejen pekerja sepatutnya mencari jawapannya, bukan meneka.

- **Model dan arahan:** Model mentafsir permintaan; arahannya menerangkan tugas model dan bila perlu merujuk direktori.
- **Alat:** Alat membolehkan ejen melakukan sesuatu di luar model, seperti mencari fail atau meminta API menyemak isu yang masih terbuka.
- **Keadaan perbualan:** Keadaan membawa konteks antara giliran perbualan. Untuk mengingati sesuatu merentas perbualan berasingan, reka bentuk storan dan pengambilan semula secara jelas diperlukan; perkara itu tidak berlaku secara automatik.

## Memilih jenis ejen

Sebelum memilih alat, tentukan sejauh mana ejen itu perlu anda kendalikan sendiri. Microsoft menerangkan jenis ejen
dalam setiap platform, jadi ejen gesaan Foundry dan ejen deklaratif Microsoft 365
bukan nama yang boleh saling menggantikan. Mulakan dengan soalan pengeluaran ini: **siapakah yang mengendalikan orkestrasi
dan masa jalan — Microsoft atau anda?** Orkestrasi ialah logik yang memilih panggilan model,
alat, pakar atau langkah kelulusan yang seterusnya. Pengehosan terurus tidak semestinya bermakna Microsoft memiliki
logik itu: ejen yang dihoskan menjalankan kod anda pada infrastruktur yang diuruskan Foundry.

### Mulakan dengan platform dan sempadan pemilikan

Gunakan gambaran keseluruhan ini untuk memadankan tahap kawalan dengan senario orientasi anda, dan bukannya
memilih pilihan paling fleksibel secara lalai.

| Platform dan pilihan | Perkara yang anda sediakan | Siapa yang mengendalikan orkestrasi dan pelaksanaan? | Pilih apabila |
|---|---|---|---|
| **Foundry Agent Service: ejen gesaan** | Model, arahan dan alat yang disokong, disimpan sebagai konfigurasi berversi | Foundry menjalankan ejen dan menyelaraskan model serta alatnya; anda memanggilnya melalui Responses API | Arahan dan alat yang disokong mencukupi untuk tugas itu, tanpa kod masa jalan tersuai |
| **Foundry Agent Service: ejen gesaan berasaskan suara** | Konfigurasi ejen suara | Foundry mengendalikan orkestrasi; klien menyambung melalui Voice Live | Anda memerlukan interaksi pertuturan masa nyata tanpa mengehos orkestrasi suara |
| **Foundry Agent Service: ejen dihoskan** | Kod dan rangka kerja anda, dibungkus sebagai bekas | Anda memiliki logik aplikasi; Foundry menyediakan titik akhir, identiti, penskalaan, sesi dan kebolehcerapan | Anda memerlukan orkestrasi tersuai, perisian perantara, keadaan, percabangan, kelulusan manusia atau aliran berbilang ejen |
| **Microsoft 365 Copilot: ejen deklaratif** | Arahan, pengetahuan dan tindakan | Copilot menyediakan pengorkestra dan modelnya, tanpa pengehosan enjin tambahan | Anda mahu meluaskan Copilot dalam orkestrasi dan kawalan Microsoft 365 sedia adanya |
| **Microsoft 365 Copilot: ejen enjin tersuai** | Model dan orkestrasi anda | Anda memiliki enjin dan mengatur pengehosan di luar Microsoft 365 | Anda memerlukan aliran kerja yang kompleks atau autonomi, atau kerjasama antara ejen |

Kursus ini menggunakan **Microsoft Foundry**. Ejen dihoskan boleh menggunakan Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK atau rangka kerja lain; bekas ialah sempadan penggunaan,
bukan kewajipan untuk menggunakan pustaka orkestrasi tertentu. Ketahanan untuk ejen dihoskan yang berjalan lama
tersedia secara umum pada **28 Oktober 2026**. Ketersediaan itu tidak menjadikan setiap
aplikasi tahan gangguan secara automatik: masukkan pemulihan dan pengendalian tindakan pendua dalam reka bentuk anda.

Memanggil **Responses API secara langsung** ialah pilihan lain apabila aplikasi anda memiliki
takrifan dan tidak memerlukan sumber ejen tersimpan. Jangan kelirukan corak ini dengan penggunaan ejen
gesaan berversi atau aplikasi dihoskan. Aliran kerja deklaratif Foundry dalam (pratonton) ditamatkan
pada **1 Disember 2026**; untuk aliran kerja tersuai baharu, gunakan orkestrasi berasaskan kod dengan Microsoft
Agent Framework dalam ejen dihoskan.

### Anggap rangka kerja Microsoft Copilot sebagai pilihan masa jalan

Rangka kerja **Microsoft Copilot** menyediakan gelung ejen yang diuruskan Microsoft. Ia memilih langkah semasa
kerja berlangsung, memanggil alat, menggunakan kemahiran boleh guna semula, bekerja dengan fail dalam kotak pasir dan
menyerahkan tugas yang terbatas kepada subejen terbina dalam. Ini bukan jenis ejen Foundry yang keempat.

Di Foundry, rangka kerja itu memasuki **pratonton awam pada 28 Oktober 2026**. Pilihnya untuk
**ejen gesaan** yang memerlukan kerja berbilang langkah dengan alat, kemahiran, fail atau arahan tanpa meminta
pasukan anda mengendalikan gelung tersebut. Sumber itu kekal sebagai ejen gesaan, yang dipanggil melalui titik akhir
Responses API khusus ejen. Keupayaannya merangkumi alat sistem fail, shell, pengambilan web dan subejen,
kemahiran yang dibungkus dalam `SKILL.md` folder, serta alat MCP yang serasi. Setiap perbualan mempunyai
ruang kerja kotak pasir yang berasingan.

> **Perkara penting:** Di Foundry, pilih rangka kerja Microsoft Copilot **(pratonton)** hanya apabila
> mencipta ejen; menukar ejen sedia ada tidak disokong. Penggunaan model anda sendiri tidak
> disokong dengan masa jalan ini. Microsoft tidak mengesyorkan pratonton ini untuk beban kerja pengeluaran.

Bandingkan kedua-dua masa jalan dalam [makmal ejen tersimpan](../lesson-2-agent-development/saved-agents/README.md):
mula-mula minta ejen gesaan lalai menyediakan senarai semak, kemudian minta rangka kerja itu menyimpan satu senarai dan membacanya pada giliran seterusnya.

Copilot Studio juga menawarkan rangka kerja Microsoft Copilot bersama rangka kerja standardnya.
Pengarangan bahasa semula jadi **(pratonton)** menggantikan pengarangan topik secara eksplisit; kemahiran menggantikan
alat gesaan, dan cangkuk menggantikan topik untuk tingkah laku kitar hayat. Ia merangkumi Code
Interpreter natif dan memori **(pratonton)**, dengan pengebilan berdasarkan penggunaan dalam **Copilot Credits**.
Pratonton **(naik taraf Studio)** boleh mencipta ejen rangka kerja baharu daripada ejen standard; jangan
anggap had pemilihan Foundry terpakai dengan cara yang sama merentas platform.

### Asingkan keputusan pengeluaran

Pilih gelung yang diuruskan Microsoft apabila tingkah laku yang disokong sudah memadai. Pilih ejen dihoskan
apabila anda perlu memiliki rangka kerja, orkestrasi, perisian perantara, kebergantungan atau model proses.
Dalam kedua-dua kes, semak identiti, kebenaran alat, sempadan kelulusan, penjejakan dan kos sebelum
penggunaan. Masa jalan terurus tidak menghapuskan tanggungjawab terhadap tindakan alat anda.

Bagi pengguna Microsoft 365, ejen deklaratif mewarisi kawalan keselamatan, pematuhan dan
AI Bertanggungjawab Microsoft 365. Ejen enjin tersuai memberi anda kawalan tetapi tanggungjawab keselamatan
dan pematuhan enjin anda kekal pada anda. Ejen Foundry juga boleh diterbitkan ke Microsoft
Teams dan Microsoft 365 Copilot: tempat pengguna berinteraksi dengan ejen tidak menentukan siapa yang memiliki enjinnya.

> **Perkara penting:** Mahu Microsoft menjalankan gelung keputusan? Pilih ejen deklaratif atau ejen gesaan
> Foundry; pertimbangkan pratonton rangka kerja Copilot **(pratonton)** di Foundry hanya selepas menerima terma
> pratontonnya. Perlu memiliki gelung itu? Pilih ejen enjin tersuai atau ejen dihoskan Foundry.

### Mengapa kursus ini menggunakan ejen dihoskan

Ejen Orientasi Pembangun anda merangkumi tanggungjawab **Carian Pekerja**, **Pengesyoran Tugas** dan
**Pembantu Kod** Microsoft Agent Framework membolehkan anda memiliki penghalaan,
penyerahan tugas dan orkestrasi berbilang ejen mereka, dan bukan bergantung pada gelung terurus yang tetap. **Inilah
sebab Pelajaran 4 menggunakan ejen dihoskan.** Penggunaan itu sengaja bermula dengan satu ejen yang menggunakan alat
untuk mengendalikan carian pekerja, pembelajaran dan pengekodan, bukannya aliran kerja pakar sepenuhnya; Pelajaran 2–3
mengajar penyerahan tugas, dan Pelajaran 7 menambah rakan setara dalam rangkaian. Ejen dihoskan mengekalkan laluan untuk orkestrasi
tersuai tanpa memerlukan anda mengurus infrastruktur pengehosan sendiri.

## Kes Penggunaan Ejen AI Kami

![Apakah yang Sedang Kita Bina?](../../../translated_images/ms/what-are-we-building.1ff3b9a752eb8570.webp)

Untuk kursus ini, kita akan membina aplikasi Ejen AI yang membantu pembangun baharu menjalani orientasi dalam Pasukan Pembangunan Ejen AI kami!

Sebelum memulakan kerja pembangunan, langkah pertama untuk mencipta aplikasi Ejen AI yang berjaya ialah mentakrifkan senario yang jelas tentang cara kita menjangkakan pengguna berinteraksi dengan Ejen AI kita.

Untuk aplikasi ini, kita akan menggunakan senario berikut:

**Senario 1**:  Seorang pekerja baharu menyertai organisasi kita dan ingin mengetahui lebih lanjut tentang pasukan yang disertainya serta cara untuk berhubung dengan mereka.

**Senario 2:** Seorang pekerja baharu ingin mengetahui tugas pertama yang paling sesuai untuk mula dikerjakannya.

**Senario 3:** Seorang pekerja baharu ingin mengumpulkan sumber pembelajaran dan contoh kod untuk membantunya mula menyiapkan tugas ini.

## Mengenal pasti Alat dan Perkhidmatan

Kini setelah kita menyediakan senario ini, langkah seterusnya ialah memetakannya kepada alat dan perkhidmatan yang diperlukan oleh ejen AI kita untuk melaksanakan tugas ini.

Proses ini tergolong dalam kategori Kejuruteraan Konteks kerana kita akan menumpukan perhatian untuk memastikan Ejen AI kita mempunyai konteks yang betul pada masa yang tepat bagi melaksanakan tugas.

Mari kita teliti setiap senario satu demi satu dan lakukan reka bentuk ejen yang baik dengan menyenaraikan tugas, alat dan hasil yang diingini bagi setiap ejen.

![Reka Bentuk Ejen](../../../translated_images/ms/agent-design.07edb7ae37f47803.webp)

### Senario 1 - Ejen Carian Pekerja

**Tugas** -   Menjawab soalan tentang pekerja dalam organisasi, seperti tarikh mula bekerja, pasukan semasa, lokasi dan jawatan terakhir.

**Alat** - Storan data senarai pekerja semasa dan carta organisasi

**Hasil** - Boleh mendapatkan maklumat daripada storan data untuk menjawab soalan umum tentang organisasi serta soalan khusus tentang pekerja.

### Senario 2 - Ejen Pengesyoran Tugas

**Tugas** - Berdasarkan pengalaman pembangun pekerja baharu, mencadangkan 1-3 isu untuk dikerjakan oleh pekerja baharu itu.

**Alat** - Pelayan GitHub MCP untuk mendapatkan isu terbuka dan membina profil pembangun

**Hasil** - Memadankan komit terkini pembangun yang kelihatan dengan isu terbuka dalam repositori yang ditentukan. Jika sejarah yang tersedia terlalu singkat untuk membuat pengesyoran, terangkan maklumat yang tiada.

### Senario 3 - Ejen Pembantu Kod

**Tugas** - Berdasarkan Isu Terbuka yang disyorkan oleh Ejen "Pengesyoran Tugas", membuat penyelidikan, menyediakan sumber dan menjana cebisan kod untuk membantu pekerja.

**Alat** - Microsoft Learn MCP untuk mencari sumber; model pengekodan untuk menjana cebisan kod tersuai.

**Hasil** - Jika anda meminta bantuan pengekodan tambahan, aliran kerja menggunakan Microsoft Learn MCP untuk
mencari sumber, kemudian menyerahkan tugas kepada Ejen Pengekodan untuk menjana cebisan kod berserta penerangan.
Contoh pengekodan yang disediakan menjana kod dengan model; kod itu tidak dijalankan dalam Code
Interpreter.

## Mereka Bentuk Seni Bina Aplikasi Ejen Kita

Kini setelah kita mentakrifkan setiap Ejen, mari kita cipta gambar rajah seni bina yang membantu kita memahami cara setiap ejen bekerjasama dan berfungsi secara berasingan bergantung pada tugas:

![Seni Bina Ejen](../../../translated_images/ms/agent-architecture.4fd5efa371e77a3c.webp)

Dalam Pelajaran 2, pengesyorkan tugas GitHub berjalan secara berasingan. Salin isu yang disyorkan ke dalam aliran kerja orientasi jika anda mahukan bantuan untuk menyelidik atau mengekodnya. Aliran kerja itu sendiri menghalakan tugas antara pakar pekerja, pembelajaran dan pengekodan.

## Langkah Seterusnya

Kini setelah kita mereka bentuk setiap ejen dan sistem beragen kita, mari beralih ke pelajaran seterusnya untuk membangunkan setiap ejen ini!

## Sumber

- [Gambaran keseluruhan Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Ejen gesaan dalam Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gunakan rangka kerja Microsoft Copilot dengan ejen gesaan (pratonton)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman rangka kerja Microsoft Copilot dan daya tahan ejen dihoskan](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Ejen berkuasa rangka kerja Microsoft Copilot dalam Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Bandingkan ejen deklaratif dan ejen enjin tersuai untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Penyepaduan Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Penamatan dan migrasi aliran kerja deklaratif Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Daya tahan untuk ejen dihoskan yang berjalan lama](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Seterusnya:** [Pelajaran 2 — Pembangunan Ejen](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->