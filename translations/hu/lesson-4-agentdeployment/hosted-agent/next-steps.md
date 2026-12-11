# Az üzembe helyezés után

Ellenőrizze, hogy az ügynök verziója **aktív** a Foundry portálon, mielőtt elkezdi a
[4. lecke: ChatKit-háttérrendszer](../README.md#3-start-the-chatkit-backend). A verzió létrehozása elindítja a
kiépítést; nincs külön `start` parancs.

Az ajánlott `azd` útvonal kódot telepít egy **meglévő** projektbe. Az opcionális `infra/`
A Bicep-fájlok csak egy regisztert és erőforráscsoportot hoznak létre; ezek **nem** hoznak létre Foundry
projektet, nem rendelnek regiszterengedélyeket, és nem telepítik az ügynökkódot. Ezeket nem használja `azure.yaml`.

A feladat befejezése után távolítsa el a gyakorló ügynökök verzióit és az Ön által létrehozott képeket. Erőforrás
csoportot csak akkor töröljön, ha azt kizárólag ehhez a gyakorlathoz hozták létre. Ne töröljön megosztott Foundry-projektet, modell
telepítést vagy alkalmazotti vektortárat.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->