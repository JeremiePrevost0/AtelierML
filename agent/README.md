# Agent bibliothèque

Application de gestion de bibliothèque avec un coeur C++17 et une interface Python CustomTkinter.

## 1. Prérequis

- Linux ou devcontainer/WSL pour l'interface graphique.
- CMake, compilateur C++17.
- Python 3.13, venv et Tkinter.
- pybind11 pour construire le module Python du coeur C++.

Sous Debian/Ubuntu :

```bash
sudo apt update
sudo apt install -y \
  build-essential cmake \
  python3 python3-venv python3-pip python3-tk \
  pybind11-dev python3-pybind11
```

Pour afficher l'interface depuis Windows via un navigateur, installer aussi Xvfb, openbox, x11vnc et noVNC :

```bash
sudo apt install -y xvfb openbox x11vnc novnc websockify x11-utils
```

## 2. Compiler le coeur C++ et les bindings Python

Depuis le répertoire `agent/` :

```bash
cmake -S . -B build
cmake --build build
```

Le build produit notamment :

- `build/bibliotheque` : application console ;
- `build/bibliotheque_py*.so` : module Python utilisé par l'interface.

Si CMake ne trouve pas pybind11, vérifier que `pybind11-dev` est installé puis relancer la configuration.

## 3. Préparer l'environnement Python

Toujours depuis `agent/` :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Le module `bibliotheque_py` est compilé pour le Python 3.13 du système. Le venv doit donc utiliser le même interpréteur. Si le venv est recréé avec une autre version de Python, reconstruire les bindings.

## 4. Lancer l'interface graphique

### Cas 1 : affichage X11 local

Depuis `agent/`, avec un serveur X disponible :

```bash
./.venv/bin/python ui.py
```

L'interface utilise par défaut le répertoire `agent/data`.

Pour utiliser une copie des données et ne pas modifier les fichiers de référence :

```bash
cp -r data /tmp/bibliotheque-data
./.venv/bin/python ui.py --data-dir /tmp/bibliotheque-data
```

Les actions de l'interface (ajout, suppression, emprunt, retour) écrivent dans le répertoire `--data-dir`.

### Cas 2 : affichage depuis Windows via noVNC

Cette méthode est utile quand l'application tourne dans un devcontainer/WSL sans écran X natif.

Depuis `agent/`, démarrer un écran virtuel :

```bash
Xvfb :99 -screen 0 1280x800x24 -nolisten tcp &
export DISPLAY=:99
openbox &
```

Démarrer le serveur VNC local :

```bash
env -u WAYLAND_DISPLAY -u XDG_SESSION_TYPE \
  x11vnc -display :99 -nopw -forever -shared -localhost -rfbport 5900 &
```

Démarrer noVNC :

```bash
websockify --web=/usr/share/novnc 127.0.0.1:6080 127.0.0.1:5900 &
```

Lancer l'interface sur l'écran virtuel :

```bash
DISPLAY=:99 ./.venv/bin/python ui.py --data-dir data &
```

Dans VS Code, ouvrir le port `6080` (onglet **Ports**), puis ouvrir dans le navigateur :

```text
http://localhost:6080/vnc.html?autoconnect=true&resize=scale
```

L'option `-nopw` de x11vnc ne doit être utilisée que sur une machine locale ou derrière un tunnel SSH. Pour un accès distant, ajouter un mot de passe VNC ou passer par un tunnel SSH.

## 5. Dépannage

- `couldn't connect to display ":0"` : aucun serveur X n'est accessible. Utiliser Xvfb + noVNC ou définir correctement `DISPLAY`.
- `Wayland display server detected` : démarrer x11vnc avec `env -u WAYLAND_DISPLAY -u XDG_SESSION_TYPE`.
- `ModuleNotFoundError: No module named 'customtkinter'` : activer le venv puis lancer `pip install -r requirements.txt`.
- `ModuleNotFoundError: No module named 'bibliotheque_py'` : vérifier que `python_bindings.cpp` a bien été compilé et que `build/bibliotheque_py*.so` existe.
- `pybind11 Config not found` : installer `pybind11-dev` puis relancer CMake.
- La page noVNC est vide : vérifier que Xvfb, openbox, x11vnc et websockify tournent, et que le port `6080` est bien transféré.

## 6. Répertoire data

Le répertoire `data/` contient deux fichiers de test :

- `books.txt` : `titre|auteur|isbn|disponible(1/0)|id_emprunteur`
- `users.txt` : `nom|id_utilisateur|isbn1,isbn2,...`

Ces fichiers sont utilisés par l'application console et par l'interface. Pour les tests, préférer une copie dans `/tmp`.
