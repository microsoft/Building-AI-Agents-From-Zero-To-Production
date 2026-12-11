# Efter driftsättning

Kontrollera att agentversionen är **aktiv** i Foundry-portalen innan du startar
[Lektion 4 ChatKit-backend](../README.md#3-start-the-chatkit-backend). När du skapar en version startar
provisioneringen; det finns inget separat `start` kommando.

Den rekommenderade `azd` sökvägen distribuerar kod till ett **befintligt** projekt. De valfria `infra/`
Bicep-filerna skapar endast ett register och en resursgrupp; de har **inte** skapat ett Foundry
projekt, tilldelat registerbehörigheter eller distribuerat agentkod. De används inte av `azure.yaml`.

När du är klar tar du bort träningsagentversionerna och eventuella avbildningar som du har skapat. Ta bort en resurs
grupp endast om den var avsedd enbart för den här övningen. Ta inte bort ett delat Foundry-projekt, en modell-
distribution eller en vektorlagring för anställda.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->