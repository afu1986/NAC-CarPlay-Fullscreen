# Architecture des composants

[English](components.md) · Français · [繁體中文](components.zh-TW.md)

L’outil sélectionne le profil CarPlay / Android Auto en plein écran dans `components/projection/`
ou le profil CarPlay précédent dans `components/carplay_fullscreen/` selon le micrologiciel du NAC.

| Couche | Responsabilité |
| --- | --- |
| Interface en ligne de commande | Lister les composants et lancer les contrôles, l’installation ou la restauration. |
| Noyau commun | Vérifier les clés d’hôte SSH et l’identité du NAC, gérer les sauvegardes et journaux, verrouiller les écritures par appareil. |
| Composant | Déclarer les dépendances, fichiers, services et contrôles après installation. |
| Profil | Consigner les micrologiciels et écrans compatibles, les empreintes d’origine et de sortie, les modifications et les essais sur véhicule. |

## Ajouter un composant

1. Créer un composant par fonction, par exemple le logo de démarrage ou le chinois traditionnel pour l’interface du NAC.
   Chaque fonction de projection a ses propres contrôles de compatibilité et essais sur véhicule.
2. Afficher les fichiers, services et redémarrages concernés. Commencer par un composant à la fois.
   Bloquer les conflits de fichiers, de services ou de prérequis en lecture seule jusqu’à validation de la coexistence.
3. Sous le verrou de l’appareil, revérifier les prérequis et la sauvegarde, écrire et contrôler les fichiers,
   rétablir les modes de montage modifiés par l’opération et vérifier les services.
4. Associer la sauvegarde à la version du composant, à l’appareil, au profil et aux empreintes avant et après installation.
   Restaurer uniquement si les cibles correspondent toujours au résultat installé.

Consigner séparément les vérifications hors ligne, les simulations et les essais sur véhicule.
Conserver les sauvegardes et identifiants en privé.
