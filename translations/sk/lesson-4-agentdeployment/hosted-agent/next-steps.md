# Po nasadení

Skontrolujte, či je verzia vášho agenta **aktívna** na portáli Foundry pred spustením
[backendu ChatKit pre lekciu 4](../README.md#3-start-the-chatkit-backend). Vytvorenie verzie spustí
zriaďovanie; neexistuje samostatný `start` príkaz.

Odporúčaný `azd` postup nasadí kód do **existujúceho** projektu. Voliteľné `infra/`
Súbory Bicep zriaďujú iba register a skupinu prostriedkov; **nevytvárajú** projekt Foundry
Nepriraďujú oprávnenia k registru ani nenasadzujú kód agenta. Nepoužívajú sa v `azure.yaml`.

Po dokončení odstráňte tréningové verzie agenta a všetky obrazy, ktoré ste vytvorili. Odstráňte skupinu
prostriedkov iba vtedy, ak bola vyhradená pre toto cvičenie. Neodstraňujte zdieľaný projekt Foundry ani nasadenie modelu
ani vektorové úložisko zamestnancov.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->