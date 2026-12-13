# CarPlay plein écran pour NAC

[English](README.md) · Français · [繁體中文](README.zh-TW.md)

Outil SSH indépendant pour afficher **Apple CarPlay en plein écran sur un NAC Wave 4 PSA** équipé d’un **écran WHD 1920×720**. Il étend la zone vidéo CarPlay de 1200×720 à 1920×720, adapte les bandeaux latéraux et le tactile, vérifie la compatibilité puis sauvegarde les fichiers avant l’écriture.

Sur Peugeot, Citroën ou DS, identifiez le système multimédia et l’écran. Le nom du véhicule, même Peugeot 508, ne suffit pas à établir la compatibilité. Le projet est indépendant d’Apple et des constructeurs.

[Compatibilité et essais](docs/compatibility.md) · [Installation](#installation) · [Limites connues](#limites-connues) · [Restauration](#restauration)

| Configuration | État |
| --- | --- |
| NAC EUR Wave 4 `44.07.33.32`, WHD 1920×720 | Modification plein écran essayée sur un véhicule. |
| Autre NAC `44.x.x.x`, WHD 1920×720 | Vérification possible si les empreintes SHA-256 et les montages correspondent. Comportement sur véhicule non vérifié. |
| NAC `42.x`, écran non-WHD, RCC, IVI ou Android Auto | Hors du périmètre de l’outil. |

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
> - **Récupération.** Intervenez véhicule à l’arrêt, avec une alimentation stable, et conservez la sauvegarde vérifiée.
>   Si le NAC ne démarre plus ou n’accepte plus les connexions SSH, l’installateur ne peut pas le restaurer.
>   Une réparation professionnelle ou un remplacement peut être nécessaire.

## Installation

**EXE Windows x64.** Téléchargez `NAC-CarPlay-Fullscreen.exe` depuis les [versions GitHub](https://github.com/afu1986/NAC-CarPlay-Fullscreen/releases) vers un dossier accessible en écriture, puis double-cliquez dessus. Choisissez votre langue et commencez par **Vérifier**. L’exécutable fonctionne sans Python ni WSL. Il utilise le client OpenSSH pour Windows et conserve les sauvegardes dans le même dossier.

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
  pour vérifier les fichiers générés à partir des originaux locaux, rangés selon leurs chemins sur le NAC.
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

## Limites connues

- L’outil vérifie la famille du micrologiciel, l’écran, les empreintes et les montages.
  Un fichier incompatible ou masqué par un montage bloque l’installation.
- L’outil vérifie 12 cibles et peut en modifier 11. Le fichier partagé `ScreenAreas.ini` doit garder son empreinte d’origine.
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

Utilisez les [tickets GitHub](https://github.com/afu1986/NAC-CarPlay-Fullscreen/issues/new/choose) pour signaler une configuration, un problème ou une idée. Consultez le [guide de contribution](CONTRIBUTING.md), la [politique de sécurité](SECURITY.md), le [journal des changements](CHANGELOG.md) et les [notes d’architecture](docs/components.fr.md).

Projet maintenu par Justin Tsai (`afu1986`).

## Préparation et licence

[ludwig-v/open-my-nac](https://github.com/ludwig-v/open-my-nac) couvre l’étape préalable de préparation de l’accès SSH au NAC. NAC CarPlay Fullscreen utilise un accès SSH `root` déjà autorisé pour appliquer la modification CarPlay et restaurer les fichiers.

**Licence** · [GPL-2.0-only](LICENSE). Les ressources tierces et le micrologiciel d’origine restent soumis à leurs conditions respectives.
