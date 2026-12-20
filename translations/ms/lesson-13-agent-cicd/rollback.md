# Kembalikan versi ejen dihoskan

Versi ejen dihoskan tidak boleh diubah dan nombor versi tidak pernah digunakan semula. Oleh itu, rollback ialah satu **perubahan penghalaan**: halakan endpoint ejen kepada versi terakhir yang berfungsi dengan baik. Tiada apa-apa dibina semula atau digunakan semula, dan versi yang bermasalah kekal tersedia untuk diagnosis.

> **Status:** disemak pada 10 Disember 2026 dengan azd 1.40.2 dan `azure.ai.agents` sambungan 1.3.1. Sebahagian panduan Learn untuk CI ejen dihoskan/CD ditandakan sebagai **(pratonton)**, jadi arahan dan output boleh berubah. Runbook ini sebahagian daripada [Pelajaran 13](README.md).

## Sebelum anda bermula

Anda memerlukan tiga perkara:

- Nama **ejen** (iaitu `name` bagi perkhidmatan dalam `azure.yaml`) serta **nama perkhidmatan** (kunci di bawah `services:`). Dalam pelajaran, namanya ialah `dev-onboarding` untuk kedua-duanya. Arahan `azd ai agent` menggunakan nama perkhidmatan. azd berhenti dengan `no azure.ai.agent service named '<agent-name>' found in azure.yaml` apabila anda memberikan nama ejen yang berbeza daripada nama perkhidmatan. URL permintaan di bawah menggunakan nama ejen.
- Nombor versi terakhir yang **berfungsi dengan baik**. Ringkasan tugas bagi pelaksanaan yang gagal menyenaraikannya sebagai `Previous version`. Anda juga boleh membacanya dalam portal Foundry.
- Persekitaran azd untuk peringkat yang sedang anda baiki, yang dibuat dengan `azd env new` atau dipilih dengan `azd env select <environment>`, serta kelayakan projek yang telah dilog masuk.

## 1. Tetapkan endpoint kepada versi yang berfungsi dengan baik

Endpoint menyediakan versi terbaharu melainkan pemilih versi menentukan sebaliknya. Tambahkan pemilih pada perkhidmatan dalam `azure.yaml`. Gunakan nombor versi literal, satu peraturan dan 100 peratus trafik. azd tidak mengembangkan rujukan `${VAR}` di dalam blok ini.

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

Gunakannya. Ini tidak menghasilkan versi baharu:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Langkah **Kembalikan versi sebelumnya** dalam saluran paip melakukan perkara yang sama secara automatik apabila langkah selepas promosi gagal, dan melaporkan amaran. Langkah itu hanya memulihkan versi sebelumnya. Langkah itu tidak pernah memadamkan versi calon.

## 2. Periksa versi yang disediakan oleh endpoint

Baca semula pemilih itu. Output mesti menunjukkan satu peraturan untuk versi yang berfungsi dengan baik, pada 100 peratus:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Kemudian sahkannya dengan permintaan sebenar. Hantar satu permintaan **tanpa** sesi, kerana sesi yang ditetapkan kepada sesuatu versi akan kekal pada versi itu selagi pengiraannya berjalan. Respons menyatakan versi yang memberikan jawapan dalam `agent_reference.version`:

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

Akhir sekali, jalankan semula kes ujian asap dengan cara yang sama seperti saluran paip ([Langkah 2 dalam pelajaran](README.md#step-2-replay-the-smoke-cases))itu. Kes tersebut tidak menghantar versi, jadi kes itu menguji laluan yang digunakan oleh klien anda.

## 3. Fahami siapa yang masih menggunakan versi bermasalah

- **Permintaan baharu** mengikut endpoint, jadi permintaan itu mencapai versi yang berfungsi dengan baik sebaik sahaja kemas kini berjaya.
- **Sesi yang ditetapkan kepada sesuatu versi** terus berjalan padanya. Selepas tamat masa melahu (15 minit secara lalai) sesi sedemikian akan bersambung semula pada versi endpoint.

## 4. Baikinya secara kekal

Menetapkan semula versi hanyalah langkah sementara. Setelah anda mengetahui puncanya, hantar pembaikan melalui saluran paip:

1. Kembalikan atau baiki perubahan pada `main`. Saluran paip kemudian menggunakan **versi** baharu, menetapkan produksi kepada versi yang sedang aktif, menjalankan ujian asap pada calon, lalu mempromosikannya selepas kelulusan.
2. Jangan jalankan semula pelaksanaan aliran kerja daripada komit lama. Langkah pertamanya sengaja berhenti apabila `main` terdapat komit yang lebih baharu, jadi pelaksanaan lapuk tidak boleh sekali-kali menindih keluaran yang lebih baharu.
3. Catat nombor versi dan sebabnya dalam rekod keluaran (permintaan tarik atau isu). Tetapan semula versi secara manual tidak disimpan dalam git kerana saluran paip mengubah `azure.yaml` hanya dalam salinan pelaksana.

## Padamkan versi bermasalah hanya sebagai kerja pembersihan

Memadamkan versi bukanlah rollback kerana tindakan itu tidak mengubah versi yang disediakan oleh endpoint. Setelah endpoint ditetapkan dengan selamat dan versi itu tidak lagi diperlukan, padamkan versi itu sahaja:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Tanpa `--version`, arahan itu memadamkan seluruh ejen dan semua versinya. `--force` menamatkan sesi aktif dan persetujuan ini diperlukan apabila anda menjalankan arahan dengan `--no-prompt`.

## Apabila laluan tidak berubah

| Gejala | Punca yang mungkin | Tindakan |
| --- | --- | --- |
| `endpoint update` meminta anda mengesahkan perubahan | azd meminta persetujuan anda untuk perubahan yang memecahkan keserasian. `--force` melangkau pengesahan. | Baca mesej itu, kemudian hantarkan `--force` jika perubahan itu memang yang anda kehendaki. |
| `endpoint show` masih menyenaraikan versi bermasalah | Peraturan itu tidak disimpan dalam `azure.yaml` yang dibaca oleh azd. | Pastikan anda berada dalam folder ejen dan nama perkhidmatannya sepadan, kemudian kemas kini sekali lagi. |
| Permintaan masih menggunakan versi bermasalah | Pemanggil menggunakan sesi yang ditetapkan kepada versi itu. | Mulakan sesi baharu atau tunggu sehingga tamat masa melahu. |
| `azd ai agent show` gagal | Ia membaca nilai yang `azd deploy` tulis ke persekitaran azd, dan persekitaran ini belum mempunyai sebarang nilai. | Gunakan `azd ai agent endpoint show`. Arahan ini berfungsi pada persekitaran baharu. |
| Saluran paip tidak memulihkan versi | Kegagalan berlaku sebelum promosi, jadi produksi tidak pernah dialihkan. | Tiada apa-apa perlu dilakukan. Periksa endpoint untuk memastikannya. |

## Lihat juga

- [Pelajaran 13: Hantar ejen dengan CI/CD](README.md)
- [Urus ejen dihoskan](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promosikan ejen dihoskan ke produksi dengan Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Penafian**:
Dokumen ini telah diterjemahkan menggunakan perkhidmatan terjemahan AI [Co-op Translator](https://github.com/Azure/co-op-translator). Walaupun kami berusaha untuk ketepatan, sila ambil maklum bahawa terjemahan automatik mungkin mengandungi kesilapan atau ketidaktepatan. Dokumen asal dalam bahasa asalnya harus dianggap sebagai sumber yang sahih. Untuk maklumat penting, terjemahan oleh manusia profesional adalah disyorkan. Kami tidak bertanggungjawab terhadap sebarang salah faham atau salah tafsir yang timbul daripada penggunaan terjemahan ini.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->