# 🎬 Nas-Film-Organizer

Script Python qui **identifie automatiquement les films** déposés dans le
dossier `media/Films` du NAS, récupère leur date de sortie via l'**API TMDB**
(le fournisseur de métadonnées par défaut de Jellyfin), puis crée un dossier
`Nom du film (Année)/` et y déplace le fichier renommé.

```
Fast.and.Furious.2009.1080p.BluRay.x264.mkv
        │
        ▼
Films/Fast & Furious (2009)/Fast & Furious (2009).mkv
```

## Fonctionnement

1. Au démarrage, le script traite tous les films déjà présents à la racine de `Films/`.
2. Il se met ensuite **en veille** et surveille le dossier en continu.
3. Dès qu'un **nouveau fichier** apparaît, il attend la fin de la copie
   (les films font plusieurs Go), interroge TMDB, puis range le film.

Chaque film identifié est représenté par une **dataclass `Movie`**
(`id`, `name`, `release_date`, `created_at`, `updated_at`) et conservé dans un
catalogue JSON, ce qui évite les doublons d'un lancement à l'autre.

## Architecture (hexagonale)

Les dépendances pointent toujours vers le centre : le domaine ne dépend de rien,
le service ne dépend que des interfaces (`ports`), les `adapters` implémentent
ces interfaces.

```
Nas-Film-Organizer/
├── domain/       # cœur métier pur : movie.py, filename.py
├── ports/        # interfaces : metadata_provider, film_storage, movie_repository
├── adapters/     # implémentations : tmdb_provider, filesystem_storage,
│                 #                    json_catalog, watcher
├── application/  # organizer_service.py (orchestration)
├── config.py     # réglages (lit le .env)
├── composition.py# branchement des adapters dans le service
└── main.py       # point d'entrée
```

## Installation (Debian / OpenMediaVault)

### 1. Dépendances

Sur le NAS (Debian), installer les paquets via `apt` :

```bash
apt update
apt install -y python3-requests python3-watchdog python3-dotenv
```

### 2. Clé API TMDB

Créer un compte gratuit sur [themoviedb.org](https://www.themoviedb.org/),
puis : **Settings → API → Request an API Key → Developer**. Copier la valeur
**« API Key (v3) »**.

### 3. Configuration (.env)

Copier le modèle puis remplir les valeurs :

```bash
cp .env.template .env
nano .env
```

Au minimum :

```
TMDB_API_KEY=ta_cle_de_32_caracteres
FILMS_FOLDER=/srv/dev-disk-by-uuid-XXXX/media/Films
```

> Le `.env` contient un secret : il ne doit **jamais** être committé
> (il est dans `.gitignore`). Seul `.env.template` est versionné.

### 4. Test manuel

```bash
python3 main.py
```

Le script doit traiter l'existant puis se figer sur
« En veille — surveillance de … ». `Ctrl+C` pour l'arrêter.

## Lancer en continu (service systemd)

L'équivalent NAS du « démarrage automatique » de Windows. À faire **une seule
fois** : ensuite le service démarre au boot et redémarre tout seul s'il plante.

Créer le fichier `/etc/systemd/system/films-organizer.service` :

```ini
[Unit]
Description=Organiseur automatique des films (TMDB) pour le NAS
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=/chemin/vers/Nas-Film-Organizer
EnvironmentFile=/chemin/vers/Nas-Film-Organizer/.env
ExecStart=/usr/bin/python3 main.py
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Puis activer :

```bash
systemctl daemon-reload
systemctl enable --now films-organizer
```

## Commandes utiles

```bash
systemctl status films-organizer
journalctl -u films-organizer -f
journalctl -u films-organizer -n 50

systemctl restart films-organizer
systemctl stop films-organizer
systemctl disable films-organizer
```

> ⚠️ Le service ne recharge pas le code tout seul : après un `git pull` ou une
> édition, faire `systemctl restart films-organizer`.

## Configuration (variables d'environnement / .env)

| Variable        | Défaut                                        | Rôle                          |
|-----------------|-----------------------------------------------|-------------------------------|
| `TMDB_API_KEY`  | *(vide)*                                      | Clé API TMDB (obligatoire)    |
| `FILMS_FOLDER`  | `/srv/dev-disk-by-uuid-XXXX/media/Films`      | Dossier des films             |
| `TMDB_LANGUAGE` | `fr-FR`                                        | Langue des métadonnées        |
| `CATALOG_FILE`  | `<parent de FILMS_FOLDER>/films_catalog.json` | Catalogue des films traités   |

## Limites connues

- L'identification repose sur le nom de fichier ; un nom très approximatif peut
  donner une mauvaise correspondance. Le 1er résultat TMDB est retenu.
- Si un film n'est pas identifié, le fichier est **laissé en place** (rien n'est
  supprimé).
- Seuls les fichiers à la racine de `Films/` sont traités ; les sous-dossiers
  déjà rangés ne sont pas touchés.