# 🎬 Films Organizer — NAS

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

C'est l'adaptation au NAS (Linux/EXT4) du projet **Organizer** : même
principe (traitement de l'existant au démarrage, puis veille + surveillance via
`watchdog`), mais orienté films + appel API + dataclass.

## Fonctionnement

1. Au démarrage, le script traite tous les films déjà présents à la racine de `Films/`.
2. Il se met ensuite **en veille** et surveille le dossier en continu.
3. Dès qu'un **nouveau fichier** apparaît, il attend la fin de la copie
   (les films font plusieurs Go), interroge TMDB, puis range le film.

Chaque film identifié est enregistré dans une **dataclass `Movie`** :

| Champ          | Description                          |
|----------------|--------------------------------------|
| `id`           | identifiant TMDB                     |
| `name`         | titre officiel                       |
| `release_date` | date de sortie                       |
| `created_at`   | première identification              |
| `updated_at`   | dernière mise à jour                 |

Les films traités sont conservés dans un catalogue JSON (`appdata`), ce qui
évite les doublons et donne du sens à `created_at` / `updated_at`.

## Installation

```bash
pip install -r requirements.txt
```

### Clé API TMDB

Créer un compte gratuit sur [themoviedb.org](https://www.themoviedb.org/),
puis générer une clé API (v3) dans les réglages du compte. La clé se passe par
variable d'environnement — **jamais en dur dans le code** :

```bash
export TMDB_API_KEY="votre_cle"
export FILMS_FOLDER="/srv/dev-disk-by-uuid-XXXX/media/Films"
```

### Lancer

```bash
python3 code/main.py
```

### Lancer en continu sur le NAS (systemd)

L'équivalent du `launcher.bat`/`shell:startup` de Windows est un service
systemd. Voir les instructions en tête de `films-organizer.service`.

```bash
sudo cp films-organizer.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now films-organizer
journalctl -u films-organizer -f
```

## Configuration (variables d'environnement)

| Variable        | Défaut                                        | Rôle                              |
|-----------------|-----------------------------------------------|-----------------------------------|
| `TMDB_API_KEY`  | *(vide)*                                      | Clé API TMDB (obligatoire)        |
| `FILMS_FOLDER`  | `/srv/dev-disk-by-uuid-XXXX/media/Films`      | Dossier des films                 |
| `TMDB_LANGUAGE` | `fr-FR`                                        | Langue des métadonnées            |
| `CATALOG_FILE`  | `<parent de FILMS_FOLDER>/films_catalog.json` | Catalogue des films traités       |

## Limites connues

- L'identification repose sur le nom de fichier ; un nom très approximatif peut
  donner une mauvaise correspondance. Le 1er résultat TMDB est retenu.
- Si un film n'est pas identifié, le fichier est **laissé en place** (rien n'est
  supprimé).
- Pensez au `.gitignore` : ne committez jamais la clé API ni le fichier
  `.service` contenant la vraie clé.
