# După implementare

Verificați că versiunea agentului dvs. este **activă** în portalul Foundry înainte de a începe
[backendul ChatKit pentru lecția 4](../README.md#3-start-the-chatkit-backend). Crearea unei versiuni începe
procesul de provizionare; nu există o `start` comandă.

Calea recomandată `azd` implementează codul într-un **existent** proiect. Fișierele opționale `infra/`
provizionează doar un registru și un grup de resurse; ele **nu** creează un proiect Foundry, nu atribuie permisiuni pentru registru și nu implementează codul agentului. Ele nu sunt utilizate de
. `azure.yaml`.

Când ați terminat, eliminați versiunile agentului de instruire și toate imaginile pe care le-ați creat. Ștergeți un grup de resurse
numai dacă a fost dedicat acestui exercițiu. Nu ștergeți un proiect Foundry partajat sau un model
implementat ori un depozit vectorial al angajaților.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->