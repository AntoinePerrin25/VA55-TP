# TP MQTT · lancement

## 1. Sur le PC

Mettre le PC et les EV3 sur le même réseau. Les commandes se lancent depuis la racine du dépôt, avec Mosquitto, Node.js avec npm et Python 3.10 ou plus récent installés.

**Terminal 1 · broker local**

```sh
mosquitto -c tp_mqtt/mosquitto.conf
```

**Terminal 2 · contrôleur**

Installer Node-RED une seule fois.

```sh
npm install -g node-red
```

Puis lancer le contrôleur à chaque séance.

```sh
node-red
```

Ouvrir [l’éditeur Node-RED](http://127.0.0.1:1880), importer `tp_mqtt/intersection-flow.json` et cliquer sur **Déployer**. Le flux utilise le broker local sur le port `1883`.

**Terminal 3 · vue du huit**

Installer les dépendances la première fois.

```sh
python3 -m venv tp_mqtt/.venv
tp_mqtt/.venv/bin/pip install -r tp_mqtt/requirements.txt
```

Choisir une commande selon l’essai, puis ouvrir [la vue du huit](http://127.0.0.1:8765).

```sh
./tp_mqtt/run.sh            # essai sans EV3 : deux robots simulés
./tp_mqtt/run.sh --observe  # essai avec EV3 : affichage seul
```

## 2. Sur chaque EV3

Brancher le capteur de couleur en **S1**, la distance en **S2**, le gyro en **S3** et les moteurs en **B/C**. Avant de copier les scripts, régler [`tpa/RobotMain.py`](../tpa/RobotMain.py) pour le brick.

- `MQTT_BROKER` est l’IP du PC qui héberge Mosquitto. `MQTT_PORT` vaut `1883` par défaut.
- Laisser `ROBOT_ID = None` pour identifier automatiquement chaque EV3 à partir de l’adresse MAC de son adaptateur réseau. L’identifiant apparaît dans le terminal au démarrage et sur la carte.
- `START_POSE` donne la pose au départ dans le repère du tracé TP2, en mm et degrés. Pour partir vers la gauche depuis le haut affiché sur la carte, utiliser `(183.4, 32.7, 180)` et aligner la brique avec le repère **Départ**. `HEADING_SIGN` fixe le signe du cap local. Vérifier qu’il augmente dans un virage à gauche.

Depuis le PC, remplacer `IP_EV3` par l’adresse du brick et copier les scripts.

```bash
ssh robot@10.37.135.215 'mkdir -p /home/robot/tpa'
scp tpa/Robot{Main,State,Drive,Sensor,LCD,Logger,LineFollower,Intersection}.py \
    tpa/{intersection,capteur_distance}.py robot@10.37.135.215:/home/robot/tpa/
ssh robot@10.37.135.215
```

Depuis la session SSH sur l’EV3, lancer le programme.

```sh
cd /home/robot/tpa
brickrun -r -- pybricks-micropython RobotMain.py
```

Le suivi utilise la réflexion brute et une consigne au milieu des références noir et blanc dans `RobotSensor.py`. Pour mesurer ces références sur une autre brique, utiliser `tpb/calibration_ligne.py` avec `tpb/capteur_couleur.py`. La carte affiche la réflexion S1 brute.

Pour un essai à quatre, copier les mêmes scripts sur les quatre EV3. Lancer chaque EV3 au repère **Départ**, vers la gauche, une fois que le précédent a libéré assez de place pour respecter l’écart de départ. Le bouton central arrête le robot.

Le croisement est le zéro des distances. Sur chaque branche, le robot suit celui qui se trouve juste devant, à **280 mm** d’écart radial visé. Node-RED publie `presence` et `leaders` dans `intersection/phase`. Les EV3 peuvent avancer dans le stockage. Sans droit de passage, ils s’arrêtent vers **310 mm** du centre. Le capteur frontal impose un arrêt à **150 mm**. Ces seuils sont des valeurs d’essai à vérifier sur le tapis, avec l’écart réel et la distance de freinage.

Le droit reste attribué à un robot jusqu’à son message de sortie, même après une perte de communication. Déployer ou redémarrer Node-RED avec le croisement physiquement libre. Sur un même broker, utiliser la vue `--observe` pendant les essais EV3 pour que seuls les robots réels participent.

Pour voir l’état des robots et les décisions du contrôleur en direct, lancer sur le PC :
```sh
mosquitto_sub -h 127.0.0.1 -t 'robots/+/state' -t intersection/phase -v
```

Les erreurs de connexion s’affichent dans le terminal qui lance `brickrun`. Le CSV `suivi_pid_tapis.csv` est écrit dans le dossier courant sur l’EV3.

## 3. Choisir le mode de l’intersection

Dans [Node-RED](http://127.0.0.1:1880), ouvrir **Modes du croisement**. Cliquer sur le petit bouton carré à gauche de **Activer le feu coopératif**, **Activer le peloton virtuel** ou **Activer l’accès coopératif**. Le flux démarre en mode feu après un déploiement. Un changement de mode demandé pendant une réservation attend sa libération.

En mode feu, la voie A (nord) et la voie B (sud) alternent avec **12 s de vert** et **au moins 2 s de rouge intégral**. Le rouge se prolonge si le croisement attend une confirmation de sortie. Au rouge, les EV3 s’arrêtent vers **520 mm** du centre. Le capteur frontal reste actif. Ces durées sont des réglages de départ pour le tapis.

En mode **accès coopératif**, le robot le plus proche parmi les demandes à **550 mm** ou moins obtient le droit, quelle que soit sa branche. Les autres s’arrêtent vers **520 mm** du centre, avant le stockage qui commence à **480 mm**. Le titulaire garde le droit jusqu’à sa confirmation de sortie. La carte affiche le rang des robots en attente.

La [carte du huit](http://127.0.0.1:8765) affiche le mode et, en mode feu, les deux feux. Dans Node-RED, l’onglet **Débogage** affiche les changements de mode, de phase et de titulaire du droit.

## 4. Rejoindre le broker commun aux groupes

1. Mettre les PC et les EV3 sur le réseau du TP. Récupérer l’adresse et le port du broker commun. Le code actuel utilise MQTT sur TCP, sans nom d’utilisateur, mot de passe ni TLS.
2. Sur chaque EV3, régler `MQTT_BROKER` et `MQTT_PORT` dans `RobotMain.py`, puis recopier ce fichier et relancer le programme. L’identifiant automatique convient aussi au broker commun. En cas de surnom configuré avec `ROBOT_ID`, choisir un nom unique parmi tous les groupes. Aligner aussi les poses de départ sur le même repère si les robots partagent le tapis.
3. Pour le croisement commun, **un seul contrôleur** doit publier sur `intersection/phase`. Si votre groupe assure ce rôle avec Node-RED, ouvrir le nœud **états robots**, éditer le serveur MQTT **Mosquitto local**, renseigner l’adresse et le port communs, puis déployer. Les nœuds d’entrée et de sortie utilisent le même serveur. Si un contrôleur est déjà en place, rejoindre le broker comme robot ou observateur. Pour que les EV3 acceptent ses phases, il doit publier `mode: peloton_virtuel`, `mode: feu_cooperatif` ou `mode: acces_cooperatif`, une liste `green` contenant au plus un identifiant et un objet `leaders` par ID.
4. Sur le PC, remplacer `IP_BROKER_COMMUN` et `1883` par les valeurs données en séance pour afficher la vue ou suivre les messages MQTT.

```sh
./tp_mqtt/run.sh --observe --broker IP_BROKER_COMMUN --port 1883
mosquitto_sub -h IP_BROKER_COMMUN -p 1883 -t 'robots/+/state' -t intersection/phase -q 1 -v
```

[Rapport Slidepix](rapport.slidepix.json)
