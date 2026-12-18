# CarPlay / Android Auto en plein écran

[English](README.md) · Français · [繁體中文](README.zh-TW.md)

**CarPlay / Android Auto en plein écran** sur NAC Wave 4 avec **écran WHD 1920×720**.
L’installateur identifie le NAC Wave 4 et sélectionne le profil compatible à partir des empreintes de fichiers. Le profil CarPlay / Android Auto en plein écran inclut l’ouverture automatique d’Android Auto par USB et a été testé sur les versions **`42.03.31.32`, `44.06.44.22` et `44.07.33.32`**. Le profil CarPlay seul est proposé lorsque seuls les fichiers CarPlay correspondent.
CarPlay utilise le type d’écran d’origine pour déclarer `291×109 mm` sur les écrans de 12,3 pouces et `243×91 mm` sur ceux de 10,25 pouces. La vidéo reste en `1920×720` dans les deux cas.

**v0.3.16** améliore la rotation des journaux DLT et les mises à jour de l’autorisation d’affichage sur WHD 44.07.33.32. Un essai temporaire sur véhicule a validé le menu, le tactile sur les bords et le passage à la caméra de recul.

**v0.3.15** reconnaît un état d’affichage d’origine supplémentaire lié au chevauchement des barres latérales au démarrage de CarPlay sur WHD `44.07.33.32`. Le passage à la caméra de recul a été vérifié lors d’un essai temporaire sur véhicule. Le démarrage à froid, la sortie de veille et le tactile sur les bords restent à vérifier. Réinstallez la disposition actuelle pour mettre à jour.

Projet indépendant. Vérifiez le NAC, le micrologiciel et l’écran avant l’installation.

[Compatibilité](docs/compatibility.md) · [Installation](#installation) · [Limites](#limites-connues) · [Restauration](#restauration)

> [!WARNING]
> **À lire avant de modifier votre NAC.**
>
> - **Règles locales.** Vérifiez les lois et règlements applicables là où vous utilisez le véhicule,
>   notamment ceux qui concernent les modifications du véhicule et les écrans embarqués.
>   Consultez les conditions de garantie et d’assurance applicables.
>   Modifiez uniquement un appareil que vous êtes autorisé à modifier.
> - **Risque de panne.** L’installateur écrit dans le stockage système. Une coupure d’alimentation,
>   une écriture interrompue ou une configuration incompatible peut provoquer un blocage,
>   une perte de l’affichage ou du tactile, des redémarrages en boucle ou une panne irréversible du NAC.
> - **Évitez de combiner des modifications de différents auteurs.** Elles peuvent interférer entre elles.
>   Si vous savez évaluer les risques et résoudre les problèmes, [restaurez](#restauration)
>   d’abord la configuration précédente avant d’essayer les modifications d’un autre auteur.
> - **Récupération.** Intervenez véhicule à l’arrêt, avec une alimentation stable, et conservez la sauvegarde vérifiée.
>   Si le NAC ne démarre plus ou n’accepte plus les connexions SSH, l’installateur ne peut pas le restaurer.
>   Une réparation professionnelle ou un remplacement peut être nécessaire.

## Photos sur banc

| Apple CarPlay | Android Auto |
| --- | --- |
| ![Apple CarPlay en plein écran sur un écran WHD de banc](docs/images/carplay-fullscreen.jpg) | ![Android Auto en plein écran sur un écran WHD de banc](docs/images/android-auto-fullscreen.jpg) |

## Correction du décalage de CarPlay

CarPlay est centré par défaut. Sur certains écrans, le bord droit de l’image plein écran est rogné, ce qui peut masquer du contenu ou des boutons. La correction affiche l’image dans une zone de `1912×720` pour libérer les 8 px à droite. Le flux vidéo CarPlay reste en `1920×720`. Lorsque CarPlay est au premier plan, le tactile traverse les barres latérales transparentes. Les commandes latérales retrouvent le tactile au retour de l’interface d’origine.

Cette option s’applique aux fichiers de projection WHD vérifiés en `44.06.44.22`, `44.07.05.22` et `44.07.33.32`. Les deux dispositions ont passé les vérifications de compatibilité sur un NAC en `44.07.05.22`.

Dans l’**EXE Windows**, choisissez **2. Correction du décalage de CarPlay** dans **Vérifier** ou **Installer**. Sous **macOS ou Linux**, exécutez les commandes suivantes avec l’adresse IPv4 actuelle du NAC. Procédez à l’installation après réussite de la vérification.

```sh
python3 main.py --lang fr --check --fix-carplay-offset 192.168.1.100
python3 main.py --lang fr --install --fix-carplay-offset 192.168.1.100
```

L’option `--right-margin` reste disponible. Pour revenir à une image centrée, lancez `--install` seul ou [restaurez](#restauration) la sauvegarde effectuée avant l’installation.

## Installation

**EXE Windows x64.** Téléchargez `NAC-Carplay-AndroidAuto-fullscreen.exe` depuis les [versions GitHub](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/releases) vers un dossier accessible en écriture, puis double-cliquez dessus. Choisissez votre langue et commencez par **Vérifier**. L’exécutable fonctionne sans Python ni WSL. Il utilise le client OpenSSH pour Windows et conserve les sauvegardes dans le même dossier.

Le script Python nécessite Python 3.9+ et OpenSSH sur macOS, Linux ou Windows.
Les deux méthodes demandent un accès SSH autorisé au compte `root` du NAC.
Vérifiez la clé d’hôte SSH à la première connexion.

Sous Windows, utilisez PowerShell avec le **client OpenSSH**. La connexion SSH directe utilise le port 22
et nécessite une authentification sans demandes répétées, par exemple une clé autorisée chargée dans `ssh-agent`.
Commencez par `--check`. L’installation et la restauration natives restent en préversion avant les essais sur véhicule.
Si PowerShell utilise le lanceur Python, remplacez `python3` par `py -3`.

À la racine du dépôt, remplacez `192.168.1.100` par l’IPv4 actuelle du NAC.

```sh
python3 main.py --lang fr --validate-payload
python3 main.py --lang fr --check 192.168.1.100
python3 main.py --lang fr --install 192.168.1.100
```

- `--validate-payload` vérifie la recette locale et les auxiliaires. Ajoutez `--stock-root DIRECTORY`
  pour vérifier les fichiers générés du profil CarPlay seul à partir des originaux locaux, rangés selon leurs chemins sur le NAC.
- `--check` contrôle la compatibilité et l’état de l’installation. `--install` vérifie une sauvegarde,
  écrit et contrôle les fichiers, puis redémarre le NAC. Utilisez `--no-reboot` pour redémarrer manuellement.
- En mode interactif, omettez `--lang` pour afficher le menu ou choisissez `en`, `fr` ou `zh-TW`.
  Si vous omettez l’IPv4, l’outil vous la demande.

Dans le terminal du NAC, utilisez `ip -4 addr show scope global` pour relever l’adresse sans la longueur du préfixe.
Si plusieurs interfaces apparaissent, utilisez `ip route show default`.
Après le redémarrage, lancez `--check` avec l’IPv4 actuelle et vérifiez à l’arrêt le tactile de CarPlay,
le menu d’origine et la caméra de recul. Utilisez `--details` pour afficher plus de diagnostics.

### Aperçu de l’exécution

Installation simulée avec le véritable outil en ligne de commande.

![Aperçu du terminal en français](docs/images/terminal-fr.png)

## En cas de problème

- **Mon véhicule est-il compatible ?** Identifiez le micrologiciel et l’écran, puis lancez `--check --details`. Un résultat positif valide les contrôles de l’outil. Il ne constitue pas un essai sur véhicule.
- **Une empreinte ou un montage diffère.** Arrêtez et signalez la configuration. Une version identique peut correspondre à des fichiers différents.
- **La connexion SSH échoue.** Vérifiez l’IP du NAC et l’accès SSH autorisé. Sous Windows, vérifiez la présence de `ssh.exe` et `ssh-keyscan.exe`.
- **Un service ou le redémarrage échoue.** Conservez toute la sauvegarde, relevez l’IP actuelle et lancez `--check --details` avant de réessayer.

### Système de fichiers racine accessible en écriture

Un outil de préparation de l’accès SSH peut laisser le système de fichiers racine monté en `rw` pendant la session en cours.
L’installateur accepte une racine NAND/UBIFS (`ubi0_51` ou `/dev/ubi0_51`) ou eMMC/ext4 (`/dev/mmcblk1p6`) en mode `ro` ou `rw`.
Il conserve le mode de montage initial de la racine. `/mnt/mmc_ovip` doit toujours être en `ro` au départ.

Si `--check` signale une erreur de montage, exécutez la commande suivante dans le terminal du NAC. Joignez les deux lignes ainsi que la version du micrologiciel et le mode de connexion à votre rapport.

```sh
awk '$2 == "/" || $2 == "/mnt/mmc_ovip"' /proc/mounts
```

## Limites connues

- Le branchement USB déclenche une vérification de la connexion pendant au plus 15 secondes. L’ouverture automatique dépend du rapport engagé et de l’écran actif. Utilisez l’icône d’origine si nécessaire.
- Le profil CarPlay / Android Auto en plein écran a été testé sur un banc en `42.03.31.32` et sur des véhicules en `44.06.44.22` et `44.07.33.32`.
- L’outil vérifie la famille du micrologiciel, l’écran, les empreintes et les montages.
  Un fichier incompatible ou masqué par un montage bloque l’installation.
- Le profil CarPlay / Android Auto en plein écran vérifie 40 cibles. Pour la version `44.07.33.32`, le fichier `ScreenAreas.ini` doit correspondre à l’original.
- Sur un véhicule, le plein écran a persisté après une coupure d’alimentation et l’image de recul a gardé ses proportions.
  Les barres d’origine peuvent disparaître à l’ouverture du menu d’origine ou en passant directement de CarPlay à la marche arrière.
- L’icône DS peut rester affichée après un démarrage à froid. Le bord droit de l’écran peut être légèrement rogné,
  même si la capture est complète. Les zones tactiles près des bords restent à vérifier.

## Restauration

Conservez en privé le dossier complet indiqué sous `nac-installer-backups/`.
Utilisez la version de l’installateur qui a créé la sauvegarde et le même NAC physique.

```sh
python3 main.py --lang fr --restore "/chemin/vers/la/sauvegarde" 192.168.1.100
```

Après la restauration, redémarrez le NAC et lancez `--check` avec l’IPv4 actuelle.

## Projet et contributions

Utilisez les [tickets GitHub](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/issues/new/choose) pour signaler une configuration, un problème ou une idée. Consultez le [guide de contribution](CONTRIBUTING.md), la [politique de sécurité](SECURITY.md), le [journal des changements](CHANGELOG.md) et les [notes d’architecture](docs/components.fr.md).

Projet maintenu par Justin Tsai (`afu1986`).

## Projets connexes

- [Omelnyk55/nac_unchained](https://github.com/Omelnyk55/nac_unchained)
- [MightyNoa/NAC-CarPlay-Fullscreen-44.06](https://github.com/MightyNoa/NAC-CarPlay-Fullscreen-44.06)
- [smeukinou/AugmentedNacWave4](https://github.com/smeukinou/AugmentedNacWave4)

## Préparation et licence

[ludwig-v/open-my-nac](https://github.com/ludwig-v/open-my-nac) couvre l’étape préalable de préparation de l’accès SSH au NAC. CarPlay / Android Auto en plein écran utilise un accès SSH `root` déjà autorisé pour appliquer les modifications de projection et restaurer les fichiers.

**Licence** · [GPL-2.0-only](LICENSE). Les ressources tierces et le micrologiciel d’origine restent soumis à leurs conditions respectives.
