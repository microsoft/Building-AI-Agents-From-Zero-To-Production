# Telepítés után

Ellenőrizze, hogy az ügynök verziója **aktív** a Foundry portálon, mielőtt elindítja a
[4. lecke ChatKit-háttérrendszerét](../README.md#3-start-the-chatkit-backend). Egy verzió létrehozása elindítja a
kiépítést; nincs külön `start` parancs.

Az ajánlott `azd` eljárás a kódot egy **meglévő** projektbe telepíti. Az opcionális `infra/`
A Bicep-fájlok csak egy regisztrációs adatbázist és egy erőforráscsoportot építenek ki; nem **hoznak létre** Foundry-projektet,
nem rendelnek hozzáférési jogosultságokat a regisztrációs adatbázishoz, és nem telepítenek ügynökkódot. Ezeket nem használja a `azure.yaml`.

Ha végzett, távolítsa el a gyakorló ügynök verzióit és az összes létrehozott rendszerképet. Erőforráscsoportot csak akkor töröljön,
ha azt kizárólag ehhez a gyakorlathoz hozták létre. Ne töröljön megosztott Foundry-projektet, modelltelepítést
vagy alkalmazotti vektortárolót.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->