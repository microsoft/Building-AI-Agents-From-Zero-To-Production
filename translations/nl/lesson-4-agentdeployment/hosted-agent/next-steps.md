# Na de implementatie

Controleer of de versie van je agent **actief** is in het Foundry-portaal voordat je de
[backend voor les 4 van ChatKit](../README.md#3-start-the-chatkit-backend). Het aanmaken van een versie start
de provisioning; er is geen apart `start` commando.

De aanbevolen `azd` route implementeert code in een **bestaand** project. De optionele `infra/`
Bicep-bestanden richten alleen een register en resourcegroep in; ze maken **geen** Foundry-project aan, wijzen registermachtigingen toe of implementeren agentcode. Ze worden niet gebruikt door
een project aan te maken, registermachtigingen toe te wijzen of agentcode te implementeren. Ze worden niet gebruikt door `azure.yaml`.

Verwijder na afloop de versies van de trainingsagent en eventuele afbeeldingen die je hebt gemaakt. Verwijder een resource-
groep alleen als deze speciaal voor deze oefening is aangemaakt. Verwijder geen gedeeld Foundry-project, model-
implementatie of vectorstore voor medewerkers.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->