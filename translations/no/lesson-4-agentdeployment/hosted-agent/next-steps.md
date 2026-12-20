# Etter distribusjonen

Kontroller at agentversjonen din er **aktiv** i Foundry-portalen før du starter
[Leksjon 4 ChatKit-bakenden](../README.md#3-start-the-chatkit-backend). Oppretting av en versjon starter
klargjøringen; det finnes ingen egen `start` kommando.

Den anbefalte `azd` fremgangsmåten distribuerer kode til et **eksisterende** prosjekt. De valgfrie `infra/`
Bicep-filene klargjør bare et register og en ressursgruppe; de **oppretter ikke** et Foundry
prosjekt, tildeler registertillatelser eller distribuerer agentkode. De brukes ikke av `azure.yaml`.

Når du er ferdig, fjerner du opplæringsagentversjonene og eventuelle avbildninger du opprettet. Slett en ressurs
gruppe bare hvis den var dedikert til denne øvelsen. Ikke slett et delt Foundry-prosjekt, en modelldistribusjon
eller et vektorlager for ansatte.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->