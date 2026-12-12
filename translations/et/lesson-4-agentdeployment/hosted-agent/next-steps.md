# Pärast juurutamist

Kontrolli, et sinu agendi versioon oleks **aktiivne** Foundry portaalis enne selle käivitamist
[4. õppetunni ChatKiti taustaprogramm](../README.md#3-start-the-chatkit-backend). Versiooni loomine käivitab
ettevalmistamise; eraldi `start` käsku.

Soovitatav `azd` tee juurutab koodi **olemasolevasse** projekti. Valikulised `infra/`
Bicep-failid loovad ainult registri ja ressursirühma; need **ei** loo Foundry
projekti, määra registriõigusi ega juuruta agendi koodi. Neid ei kasutata `azure.yaml`.

Kui oled lõpetanud, eemalda treeningagendi versioonid ja kõik loodud pildid. Kustuta ressursi
rühm ainult siis, kui see oli mõeldud üksnes selle harjutuse jaoks. Ära kustuta jagatud Foundry projekti ega mudeli
juurutust või töötajate vektorhoidlat.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->