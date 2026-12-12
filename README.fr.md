# CarPlay plein écran pour NAC

[English](README.md) · Français · [繁體中文](README.zh-TW.md)

Installateur SSH pour **Apple CarPlay** en plein écran 1920×720 sur **NAC EUR Wave 4 44.07.33.32 avec écran WHD 1920×720**. Le composant adapte la zone d’affichage de CarPlay, la visibilité des barres latérales et la gestion du tactile. **Android Auto est hors du périmètre pris en charge.**

## Compatibilité et limites connues

- L’installateur vérifie la version exacte du micrologiciel, les empreintes SHA-256 des fichiers, le mode WHD et les montages en lecture seule attendus. Il s’arrête si un montage temporaire masque une cible ou si une ancienne modification est incompatible. Les autres versions, le NAC de banc sans version identifiée, RCC, les configurations CN et les autres écrans sont hors périmètre.
- L’installateur vérifie 12 cibles. Il peut écrire 11 fichiers et contrôle l’empreinte d’origine du fichier partagé `ScreenAreas.ini`. Le dépôt contient les différences à appliquer et les auxiliaires tactiles. L’installateur lit les fichiers correspondants sur le NAC et contrôle les fichiers générés avant leur transfert temporaire.
- Sur un véhicule, le plein écran a persisté après une coupure d’alimentation et l’image de la caméra de recul a gardé ses proportions habituelles. Les barres latérales d’origine peuvent disparaître à l’ouverture du menu d’origine ou lors d’un passage direct de CarPlay à la marche arrière. Au démarrage à froid, l’icône DS peut parfois rester visible en haut à gauche. Une petite rognure peut apparaître sur le bord droit de l’écran physique alors que la capture inclut cette zone. La cause reste à déterminer et les cibles tactiles près des bords restent à vérifier complètement.

## Prérequis et installation

Utilisez macOS ou Linux, Python 3.9+ et OpenSSH. L’outil utilise un accès SSH préexistant et autorisé au compte `root` du NAC. Garez le véhicule et assurez une alimentation stable pendant l’écriture et le redémarrage. À la première connexion, vérifiez l’empreinte de la clé d’hôte SSH avant de l’accepter.

Pour connaître l’IPv4 actuelle, exécutez `ip -4 addr show scope global` dans votre terminal NAC existant. Saisissez l’adresse sans le préfixe réseau. Si plusieurs interfaces sont listées, consultez `ip route show default` pour identifier celle qui est utilisée.

Exécutez ces commandes à la racine du dépôt. L’outil vous demande l’IPv4 du NAC si vous ne la fournissez pas.

```sh
python3 main.py --lang fr --validate-payload
python3 main.py --lang fr --check
python3 main.py --lang fr --install
```

Pour indiquer l’adresse directement, remplacez l’exemple `192.168.1.100` par l’IPv4 actuelle de votre NAC.

```sh
python3 main.py --lang fr --check 192.168.1.100
python3 main.py --lang fr --install 192.168.1.100
```

- En mode interactif, omettez `--lang` pour afficher le menu des langues. Utilisez `--lang en`, `--lang fr` ou `--lang zh-TW` pour choisir directement. Le choix s’applique à l’interface de l’outil. OpenSSH et les diagnostics système peuvent conserver leur langue.
- `--validate-payload` contrôle hors ligne la structure de la recette et les empreintes des auxiliaires fournis. Avec `--stock-root DIRECTORY`, il contrôle aussi les empreintes des fichiers générés à partir des originaux locaux placés sous ce répertoire selon leurs chemins sur le NAC, par exemple `DIRECTORY/usr/lib/ovip/…`.
- `--check` transfère et contrôle les fichiers dans un espace temporaire. `--install` vérifie une sauvegarde locale avant d’écrire, contrôle les cibles modifiées et redémarre le NAC. Utilisez `--no-reboot` pour redémarrer manuellement. Après redémarrage, relancez `--check` avec l’IPv4 actuelle et vérifiez à l’arrêt le tactile de CarPlay, le menu d’origine et la caméra.
- `--details` affiche des diagnostics supplémentaires. Si la vérification du redémarrage expire, relevez l’IPv4 actuelle et relancez `--check` avant une nouvelle tentative.

## Restauration

Conservez en privé le dossier complet indiqué après la sauvegarde, sous `nac-installer-backups/`. Il contient des fichiers d’origine et des identifiants de l’appareil. Utilisez la même version de l’installateur et une sauvegarde de ce même NAC physique. La restauration vérifie le manifeste, les empreintes de l’archive, la clé d’hôte SSH et l’identité de l’interface réseau d’origine.

```sh
python3 main.py --lang fr --restore "/chemin/vers/la/sauvegarde" 192.168.1.100
```

Redémarrez le NAC après la restauration, puis lancez `--check` et vérifiez l’interface. La restauration remet les fichiers gérés dans leur état d’avant l’installation. Pour les sauvegardes des versions précédentes du projet, utilisez l’installateur qui les a créées.

## Structure du projet

L’installateur fournit actuellement un seul composant. Consultez les [notes d’architecture](docs/components.fr.md) pour la proposition d’extension à plusieurs composants.
