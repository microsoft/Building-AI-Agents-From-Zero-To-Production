# Käyttöönoton jälkeen

Tarkista, että agenttisi versio on **aktiivinen** Foundry-portaalissa ennen kuin käynnistät
[Oppitunnin 4 ChatKit-taustajärjestelmän](../README.md#3-start-the-chatkit-backend). Version luominen käynnistää
resurssien valmistelun; erillistä `start` -komentoa.

Suositeltu `azd` polku ottaa koodin käyttöön **olemassa olevaan** projektiin. Valinnainen `infra/`
Bicep-tiedostot luovat vain rekisterin ja resurssiryhmän; ne **eivät** luo Foundry
projektia, määritä rekisterin käyttöoikeuksia eivätkä ota agenttikoodia käyttöön. Niitä ei käytetä `azure.yaml`.

Kun olet valmis, poista koulutusagentin versiot ja kaikki luomasi levykuvat. Poista resurssi-
ryhmä vain, jos se oli varattu yksinomaan tätä harjoitusta varten. Älä poista jaettua Foundry-projektia, mallin
käyttöönottoa tai työntekijöiden vektorivarastoa.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->