# Nach der Bereitstellung

Überprüfen Sie, dass Ihre Agent-Version **aktiv** im Foundry-Portal ist, bevor Sie das
[ChatKit-Backend für Lektion 4](../README.md#3-start-the-chatkit-backend). Das Erstellen einer Version startet
die Bereitstellung; es gibt keinen separaten `start` Befehl.

Der empfohlene `azd` Pfad stellt Code in einem **vorhandenen** Projekt bereit. Die optionale `infra/`
Bicep-Dateien stellen nur eine Registry und eine Ressourcengruppe bereit; sie sind **nicht** zum Erstellen eines Foundry-
Projekts, zum Zuweisen von Registry-Berechtigungen oder zum Bereitstellen von Agent-Code gedacht. Sie sind kein Bestandteil von `azure.yaml`.

Wenn Sie fertig sind, entfernen Sie die Trainings-Agent-Versionen und alle von Ihnen erstellten Images. Löschen Sie eine Ressourcen
gruppe nur, wenn sie ausschließlich für diese Übung vorgesehen war. Löschen Sie kein gemeinsam genutztes Foundry-Projekt, keine Modell-
bereitstellung oder keinen Mitarbeiter-Vektorspeicher.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->