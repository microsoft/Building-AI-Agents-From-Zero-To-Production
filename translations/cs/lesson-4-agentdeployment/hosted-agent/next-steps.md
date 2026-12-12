# Po nasazení

Zkontrolujte, zda je verze vašeho agenta **aktivní** na portálu Foundry, než začnete s
[backendem ChatKit lekce 4](../README.md#3-start-the-chatkit-backend). Vytvoření verze spustí
zřizování; neexistuje samostatný `start` příkaz.

Doporučený `azd` postup nasazuje kód do **existujícího** projektu. Volitelné `infra/`
Soubory Bicep zřizují pouze registr a skupinu prostředků; **nevytvářejí** projekt Foundry,
nepřiřazují oprávnění k registru ani nenasazují kód agenta. Nejsou využívány nástrojem `azure.yaml`.

Po dokončení odeberte verze trénovacího agenta a všechny obrázky, které jste vytvořili. Odstraňte skupinu prostředků
pouze pokud byla vyhrazena pro toto cvičení. Neodstraňujte sdílený projekt Foundry, nasazení modelu
ani vektorové úložiště zaměstnanců.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->