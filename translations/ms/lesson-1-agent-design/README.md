# Pelajaran 1: Reka Bentuk Ejen AI

Dalam pelajaran ini, anda akan mereka bentuk pembantu untuk minggu pertama seorang pembangun di tempat kerja. Anda akan memilih jenis ejen, menentukan pihak yang mengawal penghalaan antara pakar, dan memadankan setiap tugas orientasi dengan alat serta data yang diperlukan.

> **Sebelum anda memulakan kursus.** Pelajaran pertama ini bersifat konseptual — tiada kod untuk dijalankan.
> Mulai [Pelajaran 2](../lesson-2-agent-development/README.md) dan seterusnya, anda memerlukan: langganan **Azure
> dengan akses kepada** Microsoft Foundry **serta**, model **`gpt-5.1` yang telah digunakan**
> (`gpt-5-codex` untuk tugas pengekodan), **Python 3.12+**, dan **Azure CLI**
> (`az login`). Lihat [Perkara yang Anda Perlukan](../README.md#what-you-need) dalam README kursus untuk
> senarai lengkap dan pautannya.

## Apakah Ejen AI?

![Apakah Ejen AI?](../../../translated_images/ms/what-are-ai-agents.47a544a1d03481ab.webp)

Ejen menggunakan model dan arahan untuk menentukan cara melaksanakan tugas. Contohnya, apabila pekerja baharu bertanya “Siapakah pengurus pasukan saya?”, ejen pekerja sepatutnya mencari jawapannya, bukannya meneka.

- **Model dan arahan:** Model mentafsir permintaan; arahannya menerangkan tugas model dan bila direktori perlu dirujuk.
- **Alat:** Alat membolehkan ejen melakukan sesuatu di luar model, seperti mencari fail atau meminta API untuk isu yang masih terbuka.
- **Keadaan perbualan:** Keadaan mengekalkan konteks antara giliran perbualan. Untuk mengingati sesuatu merentas perbualan yang berasingan, reka bentuk penyimpanan dan pengambilan semula secara jelas diperlukan; perkara ini tidak berlaku secara automatik.

## Memilih jenis ejen

Sebelum memilih alat, tentukan sejauh mana ejen itu perlu anda kawal. Microsoft menerangkan jenis ejen
dalam setiap platform, jadi ejen prompt Foundry dan ejen deklaratif Microsoft 365
bukan nama yang boleh saling ditukar ganti. Mulakan dengan soalan tentang persekitaran produksi ini: **siapakah yang mengawal orkestrasi
dan masa jalan — Microsoft atau anda?** Orkestrasi ialah logik yang memilih panggilan model,
alat, pakar atau langkah kelulusan yang seterusnya. Pengehosan terurus tidak semestinya bermakna Microsoft memiliki
logik itu: ejen yang dihoskan menjalankan kod anda pada infrastruktur yang diuruskan oleh Foundry.

### Mulakan dengan platform dan sempadan pemilikan

Gunakan gambaran keseluruhan ini untuk memadankan tahap kawalan dengan senario orientasi anda, bukannya
memilih pilihan yang paling fleksibel secara lalai.

| Platform dan pilihan | Perkara yang anda sediakan | Siapakah yang mengawal orkestrasi dan pelaksanaan? | Pilih pilihan ini apabila |
|---|---|---|---|
| **Foundry Agent Service: ejen prompt** | Model, arahan dan alat yang disokong, disimpan sebagai konfigurasi berversi | Foundry menjalankan ejen dan menyelaraskan model serta alatnya; anda memanggilnya melalui Responses API | Arahan dan alat yang disokong sudah mencukupi untuk tugas itu, tanpa kod masa jalan tersuai |
| **Foundry Agent Service: ejen prompt berasaskan suara** | Konfigurasi ejen suara | Foundry mengurus orkestrasi; klien menyambung melalui Voice Live | Anda memerlukan interaksi lisan masa nyata tanpa mengehoskan orkestrasi suara |
| **Foundry Agent Service: ejen yang dihoskan** | Kod dan rangka kerja anda, dibungkus sebagai kontena | Anda memiliki logik aplikasi; Foundry menyediakan titik akhir, identiti, penskalaan, sesi dan kebolehcerapan | Anda memerlukan orkestrasi tersuai, perisian perantara, keadaan, percabangan, kelulusan manusia atau aliran berbilang ejen |
| **Microsoft 365 Copilot: ejen deklaratif** | Arahan, pengetahuan dan tindakan | Copilot menyediakan pengorkestra dan modelnya, tanpa memerlukan pengehosan enjin tambahan | Anda mahu melanjutkan Copilot dalam orkestrasi sedia ada dan kawalan Microsoft 365 |
| **Microsoft 365 Copilot: ejen enjin tersuai** | Model dan orkestrasi anda | Anda memiliki enjin dan mengatur pengehosan di luar Microsoft 365 | Anda memerlukan aliran kerja yang kompleks atau autonomi, atau kerjasama antara ejen |

Kursus ini menggunakan **Microsoft Foundry**. Ejen yang dihoskan boleh menggunakan Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK atau rangka kerja lain; kontena ialah sempadan penggunaan,
bukannya keperluan untuk menggunakan satu pustaka orkestrasi tertentu. Ketahanan untuk ejen dihoskan yang berjalan lama
tersedia secara umum pada **28 Oktober 2026**. Ketersediaan itu tidak menjadikan setiap
aplikasi tahan secara automatik: sertakan pemulihan dan pengendalian tindakan pendua dalam reka bentuk anda.

Memanggil **Responses API secara terus** ialah pilihan lain apabila aplikasi anda memiliki
takrifan dan tidak memerlukan sumber ejen yang disimpan. Jangan kelirukan corak ini dengan penggunaan ejen
prompt berversi atau aplikasi yang dihoskan. Aliran kerja deklaratif Foundry (pratonton) ditamatkan
pada **1 Disember 2026**; untuk aliran kerja tersuai baharu, gunakan orkestrasi berasaskan kod dengan Microsoft
Agent Framework dalam ejen yang dihoskan.

### Anggap harness Microsoft Copilot sebagai pilihan masa jalan

Harness **Microsoft Copilot** menyediakan gelung ejen terurus Microsoft. Harness ini memilih langkah semasa
kerja berlangsung, memanggil alat, menggunakan kemahiran boleh guna semula, bekerja dengan fail dalam kotak pasir dan
mengagihkan kerja terhad kepada subejen terbina dalam. Ini bukan jenis ejen Foundry yang keempat.

Dalam Foundry, harness ini memasuki **pratonton awam pada 28 Oktober 2026**. Pilihnya untuk
**ejen prompt** yang memerlukan kerja berbilang langkah dengan alat, kemahiran, fail atau arahan tanpa memerlukan
pasukan anda mengendalikan gelung itu. Sumber tersebut kekal sebagai ejen prompt, yang dipanggil melalui titik akhir
Responses API khusus ejen. Keupayaannya termasuk alat sistem fail, shell, pengambilan web dan subejen,
kemahiran yang dibungkus dalam `SKILL.md` folder, serta alat MCP yang serasi. Setiap perbualan mempunyai
ruang kerja berkotak pasir yang berasingan.

> **Perkara utama:** Dalam Foundry, pilih harness Microsoft Copilot **(pratonton)** hanya apabila
> mencipta ejen; penukaran ejen sedia ada tidak disokong. Model bawa sendiri tidak
> disokong dengan masa jalan ini. Microsoft tidak mengesyorkan pratonton ini untuk beban kerja produksi.

Bandingkan kedua-dua masa jalan dalam [makmal ejen tersimpan](../lesson-2-agent-development/saved-agents/README.md):
mula-mula minta ejen prompt lalai menyediakan senarai semak, kemudian minta harness menyimpan satu senarai dan membacanya pada giliran seterusnya.

Copilot Studio juga menawarkan harness Microsoft Copilot bersama harness standardnya.
Pengarangan bahasa semula jadi **(pratonton)** menggantikan pengarangan topik secara eksplisit; kemahiran menggantikan
alat prompt, manakala cangkuk menggantikan topik untuk tingkah laku kitar hayat. Ia menyertakan Code Interpreter natif
dan memori **(pratonton)**, dengan pengebilan berdasarkan penggunaan dalam **Copilot Credits**.
Naik taraf Studio **(pratonton)** boleh mencipta ejen harness baharu daripada ejen standard; jangan
anggap had pemilihan Foundry terpakai dengan cara yang sama merentas platform.

### Asingkan keputusan produksi

Pilih gelung terurus Microsoft apabila tingkah laku yang disokong sudah memadai. Pilih ejen yang dihoskan
apabila anda perlu memiliki rangka kerja, orkestrasi, perisian perantara, kebergantungan atau model proses.
Dalam kedua-dua kes, semak identiti, kebenaran alat, sempadan kelulusan, penjejakan dan kos sebelum
penggunaan. Masa jalan terurus tidak menghapuskan tanggungjawab anda terhadap tindakan alat.

Bagi pengguna Microsoft 365, ejen deklaratif mewarisi kawalan keselamatan, pematuhan dan
AI Bertanggungjawab Microsoft 365. Ejen enjin tersuai memberi anda kawalan tetapi tanggungjawab keselamatan
dan pematuhan enjin anda kekal pada anda. Ejen Foundry juga boleh diterbitkan ke Microsoft
Teams dan Microsoft 365 Copilot: tempat pengguna bertemu ejen tidak menentukan pihak yang memiliki enjinnya.

> **Perkara utama:** Mahu Microsoft menjalankan gelung membuat keputusan? Pilih ejen deklaratif atau ejen prompt
> Foundry; pertimbangkan pratonton harness Copilot **(pratonton)** dalam Foundry hanya selepas menerima syarat
> pratontonnya. Perlu memiliki gelung itu? Pilih ejen enjin tersuai atau ejen Foundry yang dihoskan.

### Sebab kursus ini menggunakan ejen yang dihoskan

Ejen Orientasi Pembangun anda merangkumi tanggungjawab **Carian Pekerja**, **Pengesyoran Tugas** dan
**Pembantu Kod** Microsoft Agent Framework membolehkan anda mengawal penghalaan,
serahan dan orkestrasi berbilang ejen mereka, dan bukannya bergantung pada gelung terurus yang tetap. **Inilah
sebab Pelajaran 4 menggunakan ejen yang dihoskan.** Penggunaan itu sengaja bermula dengan satu ejen yang menggunakan alat
untuk merangkumi carian pekerja, pembelajaran dan pengekodan, bukannya keseluruhan aliran kerja pakar; Pelajaran 2–3
mengajar serahan, dan Pelajaran 7 menambah rakan setara yang berhubung melalui rangkaian. Ejen yang dihoskan mengekalkan laluan ke orkestrasi tersuai
tanpa menghendaki anda mengurus sendiri infrastruktur pengehosan.

## Kes Penggunaan Ejen AI Kami

![Apakah yang Akan Kita Bina?](../../../translated_images/ms/what-are-we-building.1ff3b9a752eb8570.webp)

Dalam kursus ini, kita akan membina aplikasi Ejen AI yang membantu pembangun baharu menjalani orientasi dalam Pasukan Pembangunan Ejen AI kita!

Sebelum memulakan sebarang kerja pembangunan, langkah pertama untuk mencipta aplikasi Ejen AI yang berjaya ialah mentakrifkan senario dengan jelas tentang cara pengguna dijangka berinteraksi dengan Ejen AI kita.

Untuk aplikasi ini, kita akan menggunakan senario berikut:

**Senario 1**:  Seorang pekerja baharu menyertai organisasi kita dan ingin mengetahui lebih lanjut tentang pasukan yang disertainya serta cara untuk berhubung dengan mereka.

**Senario 2:** Seorang pekerja baharu ingin mengetahui tugas pertama yang paling sesuai untuk mula dikerjakan.

**Senario 3:** Seorang pekerja baharu ingin mengumpulkan sumber pembelajaran dan contoh kod untuk membantu mereka mula menyiapkan tugas ini.

## Mengenal pasti Alat dan Perkhidmatan

Setelah senario ini disediakan, langkah seterusnya ialah memadankannya dengan alat dan perkhidmatan yang diperlukan oleh ejen AI kita untuk menyelesaikan tugas ini.

Proses ini termasuk dalam kategori Kejuruteraan Konteks kerana kita akan menumpukan perhatian untuk memastikan Ejen AI kita mempunyai konteks yang sesuai pada masa yang tepat bagi menyelesaikan tugas.

Mari kita teliti setiap senario satu demi satu dan laksanakan reka bentuk ejen yang baik dengan menyenaraikan tugas, alat dan hasil yang diingini bagi setiap ejen.

![Reka Bentuk Ejen](../../../translated_images/ms/agent-design.07edb7ae37f47803.webp)

### Senario 1 - Ejen Carian Pekerja

**Tugas** -   Menjawab soalan tentang pekerja dalam organisasi, seperti tarikh mula bekerja, pasukan semasa, lokasi dan jawatan terakhir.

**Alat** - Storan senarai pekerja semasa dan carta organisasi

**Hasil** - Mampu mendapatkan maklumat daripada storan untuk menjawab soalan umum tentang organisasi dan soalan khusus tentang pekerja.

### Senario 2 - Ejen Pengesyoran Tugas

**Tugas** - Berdasarkan pengalaman pembangunan pekerja baharu, mencadangkan 1-3 isu yang boleh dikerjakan oleh pekerja baharu itu.

**Alat** - Pelayan GitHub MCP untuk mendapatkan isu terbuka dan membina profil pembangun

**Hasil** - Memadankan komit terkini pembangun yang boleh dilihat dengan isu terbuka dalam repositori yang ditentukan. Jika sejarah yang tersedia terlalu singkat untuk membuat pengesyoran, terangkan maklumat yang tiada.

### Senario 3 - Ejen Pembantu Kod

**Tugas** - Berdasarkan Isu Terbuka yang disyorkan oleh Ejen "Pengesyoran Tugas", membuat penyelidikan, menyediakan sumber dan menjana cebisan kod untuk membantu pekerja.

**Alat** - Microsoft Learn MCP untuk mencari sumber; model pengekodan untuk menjana cebisan kod tersuai.

**Hasil** - Jika anda meminta bantuan pengekodan tambahan, aliran kerja menggunakan Microsoft Learn MCP untuk
mencari sumber, kemudian menyerahkan tugas kepada Ejen Pengekodan untuk menjana cebisan kod berserta penerangan.
Contoh pengekodan yang disediakan menjana kod dengan model; kod itu tidak dijalankan dalam Code
Interpreter.

## Mereka Bentuk Seni Bina Aplikasi Ejen Kami

Setelah mentakrifkan setiap Ejen kita, mari cipta rajah seni bina untuk membantu kita memahami cara setiap ejen bekerjasama dan berfungsi secara berasingan bergantung pada tugas:

![Seni Bina Ejen](../../../translated_images/ms/agent-architecture.4fd5efa371e77a3c.webp)

Dalam Pelajaran 2, pengesyorkan tugas GitHub berjalan secara berasingan. Salin isu yang disyorkan ke dalam aliran kerja orientasi jika anda mahu bantuan untuk menyelidik atau mengekodnya. Aliran kerja itu sendiri menghala antara pakar pekerja, pembelajaran dan pengekodan.

## Langkah Seterusnya

Setelah mereka bentuk setiap ejen dan sistem ejen kita, mari beralih ke pelajaran seterusnya untuk membangunkan setiap ejen ini!

## Sumber

- [Gambaran keseluruhan Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Ejen prompt dalam Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Menggunakan harness Microsoft Copilot dengan ejen prompt (pratonton)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pengumuman harness Microsoft Copilot dan ketahanan ejen yang dihoskan](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Ejen berkuasa harness Microsoft Copilot dalam Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Membandingkan ejen deklaratif dan ejen enjin tersuai untuk Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Penyepaduan Microsoft Agent Framework dengan Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Penamatan aliran kerja deklaratif Foundry dan penghijrahan](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Ketahanan untuk ejen dihoskan yang berjalan lama](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Seterusnya:** [Pelajaran 2 — Pembangunan Ejen](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->