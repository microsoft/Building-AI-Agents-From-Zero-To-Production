# Etter utrulling

Kontroller at agentversjonen din er **aktiv** i Foundry-portalen før du starter
[Leksjon 4 ChatKit-backend](../README.md#3-start-the-chatkit-backend). Når du oppretter en versjon, starter
klargjøringen; det finnes ingen egen `start` kommando.

Den anbefalte `azd` banen distribuerer kode til et **eksisterende** prosjekt. De valgfrie `infra/`
Bicep-filene klargjør bare et register og en ressursgruppe; de **ikke** oppretter et Foundry
prosjekt, tilordner registertillatelser eller distribuerer agentkode. De brukes ikke av `azure.yaml`.

Når du er ferdig, fjern versjonene av treningsagenten og eventuelle bilder du har opprettet. Slett en ressurs
gruppe bare hvis den var dedikert til denne øvelsen. Ikke slett et delt Foundry-prosjekt, en modellutrulling
eller et vektorlager for ansatte.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->