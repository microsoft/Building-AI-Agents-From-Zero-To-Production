# Après le déploiement

Vérifiez que la version de votre agent est **active** dans le portail Foundry avant de commencer le
[backend ChatKit de la leçon 4](../README.md#3-start-the-chatkit-backend). La création d’une version lance
le provisionnement ; il n’existe pas de commande distincte `start` commande.

Le parcours recommandé `azd` déploie le code dans un **existant** projet. Les fichiers facultatifs `infra/`
Les fichiers Bicep approvisionnent uniquement un registre et un groupe de ressources ; ils ont pour effet de ne **pas** créer un projet Foundry
projet, attribuer des autorisations au registre ou déployer le code de l’agent. Ils ne sont pas utilisés par `azure.yaml`.

Une fois terminé, supprimez les versions de l’agent d’entraînement et toutes les images que vous avez créées. Supprimez un groupe de ressources
uniquement s’il était dédié à cet exercice. Ne supprimez pas un projet Foundry partagé, un déploiement de modèle
ou un magasin de vecteurs des employés.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->