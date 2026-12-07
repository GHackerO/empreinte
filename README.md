# Empreinte

Page de test qui affiche tout ce qu'un site web peut récupérer sur l'appareil qui l'ouvre, puis raisonne comme un système anti-fraude pour estimer la position réelle.

## Ce que la page montre

- **Analyse** : position estimée, score de cohérence sur 100 et indices concordants ou suspects (fuseau horaire, langue, type d'IP, fuites WebRTC, GPS).
- **Latence** : temps d'aller-retour vers 6 régions AWS (Montréal, Virginie, Oregon, Paris, Dublin, Francfort). Le détour réseau mesuré est croisé avec le fuseau de l'appareil pour estimer la position réelle (itinérance, VPN, box relais).
- **Horloge et CDN** : écart entre l'horloge de l'appareil et celle du serveur, point de présence Fastly et Cloudflare, détection de Cloudflare WARP, cohérence Intl/Date (fuseau falsifié).
- **Collecte suivie** : l'analyse et l'export attendent la fin de toutes les mesures (latence en parallèle, moins de 5 s en général).
- **Relais et proxys** : détection des relais Cloudflare/Apple (`2a09:bac0::/29`), de l'épingle réseau (détour de latence comparé aux distances), et avec `server.py` du RTT TCP mesuré par le noyau comparé au RTT applicatif (méthode CalcuLatency).
- **Historique** : un identifiant stocké localement relie les visites successives (voyage impossible, changement de fuseau, appareil déjà vu ailleurs).
- **Réseau** : IP publique, ville, région, FAI, numéro AS (via ipapi.co, avec ipwho.is en secours).
- **Vu côté serveur** : en-têtes HTTP reçus (seulement avec `server.py`).
- **Appareil, écran, matériel, connexion** : OS, modèle, GPU, cœurs, RAM, batterie, résolution, type de réseau.
- **Empreinte** : polices installées, empreinte canvas, empreinte globale.
- **Export** : boutons « Copier l'export » et « Télécharger l'export (.json) ».

Rien n'est envoyé ailleurs, à part la requête de géolocalisation IP.

## Utilisation

- **En ligne** : via GitHub Pages (`https://ghackero.github.io/empreinte/`), une fois le dépôt public et Pages activé.
- **En local, avec les en-têtes serveur** :

  ```bash
  python3 server.py        # port 8000 par défaut
  ```

  Puis ouvrir `http://localhost:8000`, ou `http://<IP-du-PC>:8000` depuis un téléphone sur le même Wi-Fi. Pour un test vu d'Internet : `ngrok http 8000`.

Aucune dépendance : HTML/JS pur et bibliothèque standard Python.
