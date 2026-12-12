# Pagkatapos ng deployment

Tiyaking ang bersyon ng iyong agent ay **aktibo** sa portal ng Foundry bago simulan ang
[backend ng Lesson 4 ChatKit](../README.md#3-start-the-chatkit-backend). Kapag gumawa ng bersyon, magsisimula ang
proseso ng pagpo-provision; walang hiwalay na `start` command.

Ang inirerekomendang `azd` landas ay nagde-deploy ng code sa isang **umiiral na** proyekto. Ang opsyonal na `infra/`
Ang mga Bicep file ay naglalaan lamang ng registry at resource group; ang mga ito ay talagang **hindi** lumilikha ng isang Foundry
proyekto, nagtatalaga ng mga pahintulot sa registry o nagde-deploy ng agent code. Hindi ginagamit ang mga ito ng `azure.yaml`.

Kapag natapos na, alisin ang mga bersyon ng training agent at anumang larawang ginawa mo. Magtanggal lamang ng resource
group kung nakalaan lamang ito para sa pagsasanay na ito. Huwag magtanggal ng pinagsasaluhang Foundry project, model
deployment o vector store ng empleyado.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->