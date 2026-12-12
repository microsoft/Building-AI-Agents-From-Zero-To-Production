# Po nasadení

Skontrolujte, či je verzia vášho agenta **aktívna** na portáli Foundry pred spustením
[backendu ChatKit – lekcia 4](../README.md#3-start-the-chatkit-backend). Vytvorením verzie sa spustí
zriaďovanie; neexistuje samostatný `start` príkaz.

Odporúčaný `azd` postup nasadzuje kód do **existujúceho** projektu. Voliteľné `infra/`
Súbory Bicep zriaďujú iba register a skupinu prostriedkov; **nevytvárajú** projekt Foundry ani
nepriraďujú povolenia k registru ani nenasadzujú kód agenta. Nepoužívajú ich `azure.yaml`.

Po dokončení odstráňte verzie tréningového agenta a všetky obrázky, ktoré ste vytvorili. Odstráňte skupinu prostriedkov
iba vtedy, ak bola vyhradená pre toto cvičenie. Neodstraňujte zdieľaný projekt Foundry, nasadenie modelu
ani vektorové úložisko zamestnancov.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->