# Architecture des composants de l’outil SSH pour NAC

[English](components.md) · [繁體中文](components.zh-TW.md)

L’outil charge actuellement le profil EUR Wave 4 directement depuis `components/carplay_fullscreen/`. Ce composant comprend la recette des modifications, les auxiliaires tactiles et un script de déploiement lié aux services CarPlay et à la disposition du stockage. Lors de l’ajout d’une deuxième fonction, utilisez les deux composants pour déterminer quelles responsabilités mettre en commun.

| Emplacement | Responsabilité |
| --- | --- |
| `main.py`, `languages.py` | Traiter les commandes et le choix de la langue. Afficher les composants disponibles avec `list` et proposer `check`, `install` et `restore` pour chaque composant. |
| `core/` | Mutualiser la vérification des clés d’hôte SSH, l’identification de l’appareil, la vérification des sauvegardes, le verrouillage du déploiement et les journaux. Séparer l’exécution des commandes, la génération des fichiers et les écritures pour permettre les tests hors ligne. |
| `components/<id>/` | Déclarer l’identifiant du composant, sa version, les traductions, les profils compatibles, les fichiers, les services et les étapes de déploiement. |
| `components/<id>/profiles/` | Consigner les empreintes d’origine et de sortie, les chemins, les modifications et l’état des essais sur véhicule par version du micrologiciel, région et écran. |

## Enregistrement et compatibilité

- Chaque composant déclare les chemins qu’il peut modifier, les prérequis en lecture seule, les services concernés, les dépendances et les contrôles après installation. Tenir un registre explicite des composants livrés avec chaque version.
- Commencer par des composants indépendants comme `carplay-fullscreen`, `boot-logo` et `hmi-zh-tw`. La langue de l’outil et celle de l’interface du NAC se choisissent indépendamment. Le guidage vocal de la navigation et Android Auto nécessitent chacun des profils de compatibilité et des essais sur véhicule avant de proposer leur installation.
- Déterminer le profil cible et les écritures prévues avant l’installation. Refuser par défaut l’installation simultanée de composants qui gèrent le même fichier, service ou paramètre d’affichage partagé. Après validation de la compatibilité, définir le résultat combiné, son responsable et l’ordre de restauration. Détecter aussi les conflits lorsqu’un composant modifie un prérequis en lecture seule d’un autre.

## Installation et restauration

1. Indiquer la compatibilité, les fichiers à modifier, les services à arrêter et la nécessité éventuelle d’un redémarrage. Commencer par appliquer un seul composant par opération.
2. Utiliser un verrou commun à tout l’appareil pour les écritures et les restaurations. Sous ce verrou, revérifier les prérequis et les empreintes de la sauvegarde, appliquer les changements, contrôler les fichiers écrits, rétablir les montages en lecture seule et vérifier l’état des services.
3. Consigner dans la sauvegarde l’identifiant du composant, sa version, le profil, l’identité de l’appareil, les empreintes SHA-256 avant et après l’installation et l’état initial. Avant de restaurer, vérifier que les cibles correspondent toujours au résultat installé afin de préserver les modifications apportées depuis par d’autres composants.
4. Suivre séparément la vérification hors ligne, les essais de déploiement en environnement isolé et la validation sur véhicule pour chaque profil. Distribuer la recette des modifications et les auxiliaires requis. Conserver les sauvegardes et les identifiants des appareils en privé.
