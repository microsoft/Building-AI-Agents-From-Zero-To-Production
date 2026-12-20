# Po diegimo

Patikrinkite, ar jūsų agento versija yra **aktyvi** Foundry portale prieš paleisdami
[4 pamokos ChatKit backend](../README.md#3-start-the-chatkit-backend). Kuriant versiją pradedamas
parengimas; atskiros `start` komandos nėra.

Rekomenduojamas `azd` būdas įdiegia kodą į **esamą** projektą. Pasirinktiniai `infra/`
Bicep failai parengia tik registrą ir išteklių grupę; jie **nekuria** Foundry
projekto, nepriskiria registro teisių ir nediegia agento kodo. Jie nenaudojami įrankyje `azure.yaml`.

Baigę darbą, pašalinkite mokymo agento versijas ir visus sukurtus atvaizdus. Išteklių
grupę ištrinkite tik tuo atveju, jei ji buvo skirta šiam pratimui. Neištrinkite bendro Foundry projekto, modelio
diegimo ar darbuotojų vektorių saugyklos.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->