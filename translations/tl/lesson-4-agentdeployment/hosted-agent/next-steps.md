# Pagkatapos ng deployment

Tiyaking **aktibo** sa Foundry portal bago simulan ang
[Backend ng ChatKit Aralin 4](../README.md#3-start-the-chatkit-backend). Magsisimula ang paggawa ng bersyon sa
paglalaan ng mga resource; walang hiwalay na `start` command.

Ang inirerekomendang `azd` landas ay nagde-deploy ng code sa isang **umiiral na** project. Opsyonal ang `infra/`
Ang mga Bicep file ay naglalaan lamang ng registry at resource group; hindi sila **hindi** lumilikha ng Foundry
project, nagtatalaga ng mga pahintulot sa registry o nagde-deploy ng agent code. Hindi ginagamit ang mga ito ng `azure.yaml`.

Kapag tapos na, alisin ang mga bersyon ng training agent at anumang image na ginawa mo. Mag-delete lamang ng resource
group kung nakalaan ito para lamang sa pagsasanay na ito. Huwag mag-delete ng nakabahaging Foundry project, model
deployment o vector store ng empleyado.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->