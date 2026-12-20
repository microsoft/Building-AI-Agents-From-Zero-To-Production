# Efter implementeringen

Kontrollér, at din agentversion er **aktiv** i Foundry-portalen, før du starter
[Lesson 4 ChatKit-backenden](../README.md#3-start-the-chatkit-backend). Oprettelse af en version starter
klargøringen; der er ingen separat `start` kommando.

Den anbefalede `azd` sti udruller kode til et **eksisterende** projekt. De valgfrie `infra/`
Bicep-filer klargør kun et register og en ressourcegruppe; de **opretter ikke** et Foundry-projekt
, tildeler registertilladelser eller udruller agentkode. De bruges ikke af `azure.yaml`.

Når du er færdig, skal du fjerne træningsagentversionerne og eventuelle billeder, du har oprettet. Slet en ressource
gruppe kun hvis den var dedikeret til denne øvelse. Slet ikke et delt Foundry-projekt, en model
udrulning eller et vektorlager for medarbejdere.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->