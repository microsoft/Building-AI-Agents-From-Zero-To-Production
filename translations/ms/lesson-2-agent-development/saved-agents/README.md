# Jalankan tugas onboarding yang sama dengan dua runtime prompt Foundry

Satu [ejen prompt tersimpan](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) mempunyai nama dan versi dalam projek Foundry anda. Foundry menjalankan arahannya. Ini berbeza daripada sampel DevUI Pelajaran 2, yang menggunakan Python untuk mengatur panggilan model, dan daripada [ejen terhos Pelajaran 4](../../lesson-4-agentdeployment/README.md), yang membolehkan Foundry menjalankan **kod anda**.

| Cuba ini | Perkara yang perlu diperhatikan |
| --- | --- |
| [Runtime prompt lalai](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Ejen berversi menjawab soalan senarai semak. Tiada kontena, pengaturan tersuai atau alat harness. |
| [Harness Microsoft Copilot (pratonton)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Masih ejen prompt. Ejen ini boleh menulis senarai semak ke ruang kerja terurusnya dan membacanya pada giliran seterusnya. Tiada imej Docker atau harness tempatan untuk dijalankan. |

## 1. Cipta ejen prompt lalai

Pasang [keperluan akar](../../../../requirements.txt), log masuk dengan `az login`, dan salin [`.env.example`](../../../../.env.example) ke `.env` dalam akar repositori. Tetapkan `FOUNDRY_PROJECT_ENDPOINT` dan `FOUNDRY_MODEL` kepada **projek** endpoint dan **nama deployment**. Identiti anda memerlukan akses **Pengguna Foundry** kepada projek tersebut.

Dari akar repositori:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Cari `Created onboarding-…, version …` diikuti senarai semak yang tidak kosong. Skrip ini mencipta ejen dengan nama unik, memulakan perbualan, memanggil endpoint Responses ejen, dan memadam perbualan serta ejen sampel apabila selesai. SDK `allow_preview=True` mendayakan **klien berskop ejen**; tetapi tidak mendayakan harness Copilot. Panggilan ini menggunakan sumber model. Jika anda menghentikan proses sebelum pembersihan, padam ejen sampel yang dicetak sahaja dalam Foundry.

## 2. Cuba harness Copilot terurus (pratonton awam)

Gunakan **nama ejen baharu**: anda tidak boleh menambah atau mengalih keluar harness dengan mengubah versi ejen sedia ada dalam pratonton ini. Semak [rantau dan model yang disokong](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) terlebih dahulu. Deployment mesti menyokong penaakulan dan panggilan alat; deployment model bawa model sendiri tidak disokong. Pratonton ini tidak mempunyai SLA produksi.

Gunakan **projek pembelajaran sedia ada** dan deployment model. Pasang [azd dan sambungan Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), log masuk dengan `azd auth login`, dan buka `managed-harness` dalam terminal. Dayakan pratonton untuk shell tersebut:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Dalam Bash, gunakan `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Tetapkan persekitaran azd secara eksplisit: ia berasingan daripada `.env`Python repositori. Gantikan ruang letak di bawah dengan nilai sedia ada anda. Jika `onboarding-checklist` sudah digunakan, tukar `name` perkhidmatan itu dalam `azure.yaml` kepada nama baharu sebelum deployment.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Semak versi yang diterbitkan: takrifannya sepatutnya mempunyai `kind: prompt`, `harness.type: microsoft_copilot_preview`, dan hanya pembacaan fail/didayakan dalam set alat harness. Contoh ini tidak memerlukan shell, akses web, subejen atau sambungan alat.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Cari operasi fail dalam surihan respons, bukan sekadar dakwaan bahawa fail telah ditulis. Dalam output SDK, operasi ini ialah `function_call` item seperti `create` dan `view`, setiap satunya diikuti oleh `function_call_output`. Giliran kedua mesti menggunakan **perbualan yang sama**. Perbualan baharu mendapat ruang kerja berasingan dan tidak dapat melihat fail itu; ini bukan storan dokumen kekal. Dalam kod SDK, gunakan endpoint Responses **ejen** dan perbualan yang dinyatakan secara eksplisit pada setiap permintaan. Endpoint Responses peringkat projek tidak boleh digunakan sebagai ganti di sini.

Membaca semula senarai semak sebagai teks berbeza daripada memulangkan fail yang boleh dimuat turun. Untuk memulangkan fail yang dijana atau menggunakan Toolbox, identiti **ejen** juga memerlukan peranan Pengguna Foundry pada projek; memberikan akses itu kepada pembangun sahaja tidak mencukupi. Makmal ini tidak memerlukan mana-mana keupayaan tersebut.

Apabila selesai, jalankan `azd ai agent delete` dalam direktori contoh ini. Semak nama sasaran pada gesaan pengesahan; jangan **sekali-kali** padam projek kongsi atau kumpulan sumber. Dalam skrip, `--no-prompt` juga memerlukan `--force` sebagai persetujuan eksplisit. Lihat [Gunakan harness Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) untuk mengetahui had alat, fail, identiti dan pratonton terkini.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->