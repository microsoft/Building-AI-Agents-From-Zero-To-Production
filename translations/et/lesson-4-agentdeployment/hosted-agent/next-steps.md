# Pärast juurutamist

Kontrollige, et teie agendi versioon oleks **aktiivne** Foundry portaalis enne
[4. õppetunni ChatKit-taustaprogrammi käivitamist](../README.md#3-start-the-chatkit-backend). Versiooni loomine käivitab
ressursside ettevalmistamise; eraldi `start` -käsku pole.

Soovitatud `azd` tee juurutab koodi **olemasolevasse** projekti. Valikulised `infra/`
Bicep-failid loovad ainult registri ja ressursirühma; need **ei** loo Foundry
i, määra registriõigusi ega juuruta agendi koodi. Neid ei kasutata `azure.yaml`.

Kui olete lõpetanud, eemaldage õppeagendi versioonid ja kõik loodud pildid. Kustutage ressursi
rühm ainult siis, kui see oli pühendatud sellele harjutusele. Ärge kustutage jagatud Foundry projekti, mudeli
juurutust ega töötajate vektorsalvestit.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->