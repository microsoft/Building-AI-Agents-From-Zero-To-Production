# Nakon implementacije

Provjerite je li verzija vašeg agenta **aktivna** na portalu Foundry prije pokretanja
[pozadinskog sustava ChatKit za lekciju 4](../README.md#3-start-the-chatkit-backend). Stvaranje verzije pokreće
dodjelu resursa; ne postoji zasebna `start` naredba.

Preporučena `azd` putanja implementira kod u **postojeći** projekt. Neobavezne `infra/`
Bicep datoteke stvaraju samo registar i grupu resursa; one **ne** stvaraju Foundry
projekt, dodjeljuju dozvole registru niti implementiraju kod agenta. Ne upotrebljavaju se u `azure.yaml`.

Kada završite, uklonite verzije agenta za obuku i sve slike koje ste izradili. Izbrišite grupu resursa
samo ako je bila namijenjena isključivo ovoj vježbi. Nemojte izbrisati zajednički projekt Foundry, implementaciju modela
ili vektorsku pohranu zaposlenika.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->