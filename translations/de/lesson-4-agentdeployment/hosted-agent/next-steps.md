# Nach der Bereitstellung

Prüfe, ob deine Agent-Version **aktiv** im Foundry-Portal ist, bevor du mit dem
[ChatKit-Backend für Lektion 4](../README.md#3-start-the-chatkit-backend). Durch das Erstellen einer Version wird
die Bereitstellung gestartet; es gibt keinen separaten `start` Befehl.

Der empfohlene `azd` Pfad stellt Code in einem **vorhandenen** Projekt bereit. Die optionalen `infra/`
Bicep-Dateien stellen nur eine Registry und eine Ressourcengruppe bereit; sie erstellen **kein** Foundry-
Projekt, weisen der Registry keine Berechtigungen zu und stellen keinen Agentencode bereit. Sie werden nicht von `azure.yaml`.

Entfernen Sie nach Abschluss die Versionen des Trainingsagenten und alle von Ihnen erstellten Images. Löschen Sie eine Ressourcengruppe
nur, wenn sie ausschließlich für diese Übung bestimmt war. Löschen Sie kein gemeinsam genutztes Foundry-Projekt und keine Modellbereitstellung
oder den Mitarbeiter-Vektorspeicher.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->