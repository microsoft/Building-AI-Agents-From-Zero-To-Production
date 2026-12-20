# Nakon implementacije

Provjerite je li verzija vašeg agenta **aktivna** na portalu Foundry prije pokretanja
[pozadinskog sustava Lesson 4 ChatKit](../README.md#3-start-the-chatkit-backend). Stvaranjem verzije započinje
postavljanje resursa; ne postoji zasebna `start` naredba.

Preporučeni `azd` način implementira kod u **postojeći** projekt. Neobavezne `infra/`
Bicep datoteke omogućuju postavljanje samo registra i grupe resursa; one **ne** stvaraju projekt Foundry
, dodjeljuju dozvole za registar niti implementiraju kod agenta. Ne koristi ih `azure.yaml`.

Kada završite, uklonite verzije agenta za obuku i sve slike koje ste stvorili. Izbrišite grupu
resursa samo ako je bila namijenjena isključivo ovoj vježbi. Nemojte izbrisati zajednički projekt Foundry, implementaciju
modela ili spremište vektora zaposlenika.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->