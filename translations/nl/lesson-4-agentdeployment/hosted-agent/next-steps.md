# Na de implementatie

Controleer of de versie van je agent **actief** is in de Foundry-portal voordat je de
[backend van Les 4 ChatKit](../README.md#3-start-the-chatkit-backend)start. Het aanmaken van een versie start
de provisioning; er is geen afzonderlijke `start` opdracht.

Het aanbevolen `azd` pad implementeert code in een **bestaand** project. De optionele `infra/`
Bicep-bestanden richten alleen een register en resourcegroep in; ze **maken geen** Foundry-
project aan, wijzen geen registermachtigingen toe en implementeren geen agentcode. Ze worden niet gebruikt door `azure.yaml`.

Verwijder na afloop de trainingsagentversies en eventuele images die je hebt gemaakt. Verwijder een resource
groep alleen als die uitsluitend voor deze oefening was bedoeld. Verwijder geen gedeeld Foundry-project, model
implementatie of vectorstore voor medewerkers.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->