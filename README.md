# Vermisel 3D 
Un mini‑jeu escape game en 3D construit avec **SEGMent**.

---

## Sommaire
- [Présentation](#présentation)
- [Organisation du dépôt](#organisation-du-dépôt)
- [Lancement du jeu](#lancement-du-jeu)
- [Modifier le jeu](#modifier-le-jeu)
- [Captures d’écran](#captures-décran)
- [Crédits](#crédits)

---

## Présentation

**Vermisel 3D** est un petit jeu de type "Escape Game" en 3D utilisant le moteur **SEGMent**.  
Ce jeu sert de prototype pour tester des mécaniques simples de game design mais aussi pour toucher à de la 3D et à du code C#

---

## Organisation du dépôt

| Élément | Contenu |
| --- | --- |
| `jeu/` | Le jeu : `Game.segment`, scènes, objets, sons, vidéos |
| `moteur/` | Le moteur SEGMent, sans aucun fichier du jeu |
| `vermisel 3D/` | Les sources 3D (scène Blender, modèles, textures) |
| `vermisel 3D/rendu/` | Les scripts qui fabriquent les images, les GIF, les sons et `Game.segment` |
| `vermisel 3D/originaux/` | Les visuels et le `Game.segment` de la première version |
| `Vermisel3D.bat` | Lance le moteur sur le dossier `jeu/` |

Le lanceur indique au moteur où trouver le jeu avec les variables d'environnement `SEGMENT_GAME_FOLDER` et `SEGMENT_GAME_FILE`.

---

## Lancement du jeu

Pour lancer le jeu, exécuter :

`Vermisel3D.bat`

Ne pas lancer `moteur/SEGMent.exe` directement : il ne trouverait pas le jeu.

---

## Modifier le jeu

Pour éditer les éléments du jeu via **SEGMent**, ouvrir le fichier suivant :


`jeu/Game.segment`

Ce fichier doit garder des fins de ligne LF : en CRLF, le jeu reste bloqué sur l'écran de chargement. Le fichier `.gitattributes` s'en charge pour Git.

Les énigmes, les textes, les indices et les transitions sont écrits dans `vermisel 3D/rendu/construire.py`. Relancer ce script **remplace** `jeu/Game.segment`, y compris les changements faits à la main dans SEGMent :

```
cd "vermisel 3D/rendu"
python construire.py zones ../originaux/Game.segment ../../jeu/Game.segment
python verifier.py ../../jeu
```

`verifier.py` explore toutes les situations possibles et signale les fichiers manquants et les impasses.

Pour refaire les images (Blender 5, Python avec Pillow et NumPy), avec `RENDUS` un dossier temporaire :

```
blender -b --disable-autoexec "../Classe/salle de classe.blend" -P rendu.py -- RENDUS
python images.py RENDUS ../../jeu
```

Le fichier `.blend` n'est jamais modifié. Si une caméra change, copier ensuite `RENDUS/zones*.json` dans `zones/` : ils contiennent la position des zones cliquables.

---

## Captures d’écran

![Vue de la salle](jeu/Scenes/salle.jpg)
Une salle de classe, le point de départ...\
</br>
![Vue du couloir](jeu/Scenes/couloir.jpg)
Le couloir, mais comment sortir...

---

## Crédits
- Développement : **Alexis**  
- Moteur : **SEGMent - IUT Tarbes**  
