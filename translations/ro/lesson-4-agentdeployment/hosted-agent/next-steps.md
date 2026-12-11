# După implementare

Verifică dacă versiunea agentului tău este **activă** în portalul Foundry înainte de a porni
[backendul ChatKit din Lecția 4](../README.md#3-start-the-chatkit-backend). Crearea unei versiuni începe
procesul de provisionare; nu există o `start` comandă separată.

Calea recomandată `azd` implementează codul într-un **existent** proiect. Opționalele `infra/`
fișiere Bicep furnizează doar un registru și un grup de resurse; acestea **nu** creează un proiect Foundry
proiect, nu atribuie permisiuni registrului și nu implementează cod de agent. Acestea nu sunt utilizate de `azure.yaml`.

Când ați terminat, eliminați versiunile agentului de instruire și orice imagini create. Ștergeți un grup de resurse
numai dacă a fost dedicat acestui exercițiu. Nu ștergeți un proiect Foundry partajat, o implementare a modelului
sau un depozit vectorial pentru angajați.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->