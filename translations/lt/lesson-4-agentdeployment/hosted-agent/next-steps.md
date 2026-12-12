# Po įdiegimo

Patikrinkite, ar jūsų agento versija yra **aktyvi** Foundry portale prieš paleisdami
[4 pamokos „ChatKit“ backendą](../README.md#3-start-the-chatkit-backend). Sukūrus versiją, pradedamas
išteklių paruošimas; nėra atskiros `start` komandos.

Rekomenduojamas `azd` kelias įdiegia kodą į **esamą** projektą. Pasirenkami `infra/`
Bicep failai sukuria tik registrą ir išteklių grupę; jų paskirtis **nėra** sukurti Foundry
projektą, priskirti registro teises arba diegti agento kodą. Jie nenaudojami `azure.yaml`.

Baigę pašalinkite mokymo agentų versijas ir visus sukurtus vaizdus. Ištrinkite išteklių
grupę tik tuo atveju, jei ji buvo skirta tik šiam pratimui. Neištrinkite bendrinamo Foundry projekto, modelio
diegimo ar darbuotojų vektorinės saugyklos.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->