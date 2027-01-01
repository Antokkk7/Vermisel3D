# Vermisel 3D 
Un mini‑jeu escape game en 3D construit avec **SEGMent**.

---

## Sommaire
- [Présentation](#présentation)
- [Le collège](#le-collège)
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

## Le collège

| Niveau | Salles |
| --- | --- |
| 2nd étage | Les salles B201 à B212 et la salle des profs, ouverte avec un badge. On joue dans la B212, le point de départ ; les portes B210 et B211 sont fermées |
| 1er étage | Les salles B101 à B108, fermées pour travaux |
| Rez-de-chaussée | Le hall (escalier, ascenseur en panne), le CDI, le local de sport, le local d'entretien, la cour et la sortie |
| Aile du rez-de-chaussée | La salle de chimie, la salle d'arts plastiques et la cantine, qui donne aussi sur la cour |

---

## Organisation du dépôt

| Élément | Contenu |
| --- | --- |
| `jeu/` | Le jeu : `Game.segment`, scènes, objets, sons, vidéos |
| `moteur/` | Le moteur SEGMent, sans aucun fichier du jeu |
| `vermisel 3D/` | Les sources 3D (scène Blender, modèles, textures) |
| `vermisel 3D/rendu/` | Les scripts qui fabriquent les images, les GIF, les sons et `Game.segment` |
| `vermisel 3D/intro/` | Les scripts qui fabriquent la vidéo d'introduction |
| `vermisel 3D/moteur/` | Le script qui adapte le moteur au jeu, l'introduction et le menu « Paramètres » |
| `vermisel 3D/lanceur/` | Le script qui range tout le jeu dans un seul `.exe` |
| `vermisel 3D/musique/` | Les scripts qui préparent les musiques, et leurs crédits |
| `vermisel 3D/originaux/` | Les visuels, les sons MP3, l'écran de chargement et le `Game.segment` de la première version |
| `Vermisel3D.bat` | Lance le moteur sur le dossier `jeu/` |

Le lanceur indique au moteur où trouver le jeu avec les variables d'environnement `SEGMENT_GAME_FOLDER` et `SEGMENT_GAME_FILE`.

---

## Lancement du jeu

Pour lancer le jeu, exécuter :

`Vermisel3D.bat`

Ne pas lancer `moteur/SEGMent.exe` directement : il ne trouverait pas le jeu.

Le jeu charge pendant l'introduction. Dès qu'il est prêt, le bouton « PASSER » (ou la touche Échap) permet de la passer. Pendant la partie, Échap propose de quitter le jeu.

Le menu « Paramètres » règle le volume et l'affichage (plein écran ou fenêtre). Il s'ouvre depuis le menu principal ou, pendant la partie, avec l'engrenage en haut à droite. La touche F11 passe aussi du plein écran à la fenêtre, et la fenêtre peut être agrandie ou réduite. Les réglages sont gardés d'une partie à l'autre.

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

`verifier.py` explore toutes les situations possibles et signale les fichiers manquants et les impasses. Pour aller plus vite, il explore à part les événements qui ne servent que dans leurs propres salles (liste `APART`).

### Les énigmes des nouvelles salles (attention, solutions)

| Énigme | Indices | Solution | Donne |
| --- | --- | --- | --- |
| Réserve du CDI | L'assiette de soupe de la cantine, le catalogue du CDI | VERNE, cote `8427` | Le badge de la salle des profs |
| Armoire de chimie | « Ca Fe », le tableau périodique | `2026` | Le révélateur d'encre invisible |
| Meuble d'arts plastiques | Le tableau aux trois fruits, le cercle des couleurs | Vert, violet, bleu | La toile blanche |
| Porte des livraisons | La toile, une fois révélée | `3648` | Une fin |

Il faut le badge pour entrer dans la salle des profs, donc pour la sortie par le digicode. Les trois autres énigmes mènent à la fin des livraisons.

### Épilepsie

Le jeu ne doit contenir ni flash blanc ni image qui clignote. La fonction `flashs` de `images.py` contrôle tous les GIF (au plus trois flashs par seconde, comme dans la règle WCAG 2.3.1, et jamais d'écran blanc) et s'arrête si l'un d'eux ne respecte pas la règle.

### Les réglages du moteur

Le moteur du dossier `moteur/` est adapté au jeu par `vermisel 3D/moteur/regler_moteur.py`. Le script est à relancer si on remplace le moteur (il est prévu pour cette version de SEGMent) :

```
python regler_moteur.py ../../moteur
```

- Le voile affiché entre deux scènes est noir au lieu de blanc (épilepsie).
- La molette de la souris ne zoome plus.
- Une transition ajoute ou retire ses évènements à chaque passage, et plus seulement au premier. La flèche de retour s'en sert pour ramener à l'endroit précédent dans les lieux qui ont deux entrées (voir `r` dans `construire.py`).
- Le son d'une animation (`snd` dans `film`) s'entend. Il était réglé en « son 3D », hors de portée, et coupé dès que l'animation avait une image de fin.
- L'introduction est jouée par `IntroVermisel.cs`, compilé dans `Vermisel3D.Introduction.Jeu.dll` : le jeu charge derrière la vidéo, et le bouton « PASSER » apparaît quand il est prêt.
- La fenêtre du jeu peut être redimensionnée.
- Le menu « Paramètres » est `Parametres.cs`, compilé dans la même DLL. Il se dessine sur le tableau de la scène `parametres` de `construire.py`, qu'il reconnaît au nom de son image : ne pas renommer `parametres.jpg` ni `menu.jpg`.

### L'introduction

La vidéo `jeu/Videos/Intro.mp4` est fabriquée par les scripts de `vermisel 3D/intro/`. Avec `PERSOS` et `IMAGES` deux dossiers temporaires (la première commande est à lancer quatre fois : `jour`, `dir`, `chat` et `camion`) :

```
blender -b --disable-autoexec "../Classe/salle de classe.blend" -P persos.py -- PERSOS jour
python intro.py PERSOS IMAGES
python intro.py PERSOS IMAGES controle
blender -b --factory-startup -P video.py -- IMAGES ../../jeu/Videos/Intro.mp4 SORTIE/intro.wav
```

`controle` vérifie qu'il n'y a pas de flash. La musique est le fichier son donné à la fin de la dernière commande : `SORTIE/intro.wav`, fabriqué par `musiques.py` (voir « Musiques »). Son volume dans le jeu est la constante `SON` de `IntroVermisel.cs`.

### L'ascenseur

L'ascenseur est la scène `ascenseur` de `construire.py`. Pour le remettre en marche, il suffira d'y ajouter une zone vers `etage`.

Le jeu a quatorze fins :

- quatre évasions par le digicode ;
- deux arrivées du directeur à 06h45 ;
- quatre fins alternatives : le SOS en morse à la fenêtre, l'échelle contre la clôture, le trou du local de sport et la porte des livraisons de la cantine ;
- quatre mauvaises fins : deux nuits en salle des profs, le corrigé volé dans le coffre et les rideaux de fer.

Le directeur vient dans le couloir du rez-de-chaussée au bout d'environ 60 minutes de jeu (un peu plus ou un peu moins selon le parcours). Le moteur n'a pas de minuterie : une image invisible (`jeu/Scenes/horloge.gif`) fait un tour en 40 secondes, et chaque tour ajoute un événement (`m1` à `m90`, puis `tard`). Pour changer ce délai, modifier `TOURS` et `RAPIDE` à la fin de `construire.py`, ainsi que les nombres de tours attendus dans `verifier.py`. C'est aussi pour cela que `Game.segment` contient beaucoup de transitions et des scènes en double (`salle_b`, `couloir_b`...). Les scènes en `_o` montrent la salle des profs une fois le carton sorti de sous la table.

Pour refaire les images (Blender 5, Python avec Pillow et NumPy), avec `RENDUS` un dossier temporaire :

```
python tableau.py
blender -b --disable-autoexec "../Classe/salle de classe.blend" -P rendu.py -- RENDUS
python images.py RENDUS ../../jeu
```

Le fichier `.blend` n'est jamais modifié. Les nouvelles salles sont modélisées dans `salles.py`, que `rendu.py` exécute. Si une caméra change, copier ensuite `RENDUS/zones*.json` dans `zones/` : ils contiennent la position des zones cliquables.

`tableau.py` dessine à la craie le menu, l'aide, les paramètres, les crédits et l'écran de chargement (`jeu/UI/TitleLoading.png`).

Les sons doivent être en OGG ou en WAV : sous Windows, le moteur ne lit pas les MP3 et ils restent muets. Pour convertir un dossier de MP3 :

```
blender -b -P sons.py -- ../originaux/Sounds ../../jeu/Sounds
```

#### Musiques

Les musiques sont libres (CC0) : les morceaux, leurs auteurs et leurs liens sont dans [`musique/CREDITS.md`](vermisel%203D/musique/CREDITS.md). La liste `MUSIQUE` de `construire.py` dit laquelle est jouée dans chaque scène. Le moteur reprend la musique au début quand le fichier change et ignore le volume des ambiances : il faut une seule musique par zone, et le volume se règle dans `musiques.py`. Pour les refaire à partir des morceaux d'origine convertis en WAV :

```
cd "vermisel 3D/musique"
python musiques.py ORIGINAUX ../../jeu/Sounds SORTIE
blender -b --factory-startup -P ogg.py -- SORTIE ../../jeu/Sounds
```

Les sons du local de sport sont fabriqués par `chanson.py` :

```
python chanson.py ../../jeu
```

La musique de la danse du chat (`uiia.wav`) est une composition originale, calée sur les images de `danse` dans `rendu.py`. Pour en mettre une autre, remplacer `jeu/Sounds/uiia.wav` : la danse dure 12,4 s, la boîte de nuit s'allume à 0,7 s, les gros plans commencent à 3,1 s, les cinq chats arrivent à 9,5 s et le chat fonce dans le mur à 11,8 s.

---

## Captures d’écran

![Menu principal](jeu/Scenes/menu.jpg)
Le menu principal\
</br>
![Vue de la salle](jeu/Scenes/salle.jpg)
Une salle de classe, le point de départ...\
</br>
![Vue du couloir](jeu/Scenes/couloir.jpg)
Le couloir, mais comment sortir...\
</br>
![Vue du hall](jeu/Scenes/hall_rdc.jpg)
Le hall du rez-de-chaussée, son escalier et son ascenseur en panne...

---

## Crédits
- Développement : **Alexis**  
- Moteur : **SEGMent - IUT Tarbes**  
