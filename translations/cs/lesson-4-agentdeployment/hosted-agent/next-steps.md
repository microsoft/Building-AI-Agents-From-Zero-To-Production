# Po nasazení

Ověřte, že je vaše verze agenta **aktivní** na portálu Foundry před spuštěním
[backendu ChatKit pro lekci 4](../README.md#3-start-the-chatkit-backend). Vytvořením verze se spustí
zřizování; neexistuje samostatný `start` příkaz.

Doporučený `azd` postup nasadí kód do **existujícího** projektu. Volitelné `infra/`
soubory Bicep zřizují pouze registr a skupinu prostředků; jejich účelem **není** vytváření projektu Foundry
ani přiřazování oprávnění k registru ani nasazování kódu agenta. Nepoužívají se pro `azure.yaml`.

Po dokončení odstraňte verze trénovacího agenta a všechny image, které jste vytvořili. Skupinu prostředků odstraňte
pouze pokud byla vyhrazena pro toto cvičení. Neodstraňujte sdílený projekt Foundry ani nasazení modelu
ani vektorové úložiště zaměstnanců.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->