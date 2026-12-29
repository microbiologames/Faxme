# La boîte

## Ce que fait Raph

| Il veut | Il fait | L'écran |
|---|---|---|
| Lire | bouton bleu, allumé s'il y a du courrier | la plus ancienne lettre non lue, page par page |
| Relire | bouton bleu, éteint | la dernière lettre, puis « Avant » |
| Écrire | feuille A5 dans la fente, bouton vert | la photo ; il la reprend ou choisit un visage |
| Envoyer | touche le visage, puis « Envoyer à… » | « C'est parti ! », ou « Réessayer » |

Sans rien toucher pendant deux minutes, l'écran s'éteint. La nuit (20 h – 7 h), la boîte
dort. Si le courrier n'arrive plus depuis 30 minutes, un bandeau rouge demande un adulte.

## Fabriquer le coffret

Modèle 3D, notice animée et liste de courses :
<https://claude.ai/artifact/TgKBbZHxEg3ChBxrFa2ZCQ> (privé). Les sources sont dans
`materiel/modele/`.

Fichiers pour la découpeuse laser, en millimètres, plaques de 400 × 400 mm, 3 mm :

1. `materiel/eprouvette.svg` **d'abord**. Essayer un bord du bois dans chaque fente : la
   bonne serre légèrement.
2. Si ce n'est pas 3,0 mm, régler « Épaisseur réelle du bois » dans le modèle et exporter de
   nouveau les planches.
3. `materiel/decoupe-1.svg` à `decoupe-4.svg`. Noir : gravure. Bleu : trous. Rouge :
   contours. Graver, puis couper le bleu, puis le rouge.

Les fichiers compensent déjà un trait de 0,15 mm : ne pas l'ajouter dans le logiciel.

**Ne jamais laisser le laser tourner sans surveillance.** Lunettes 445-455 nm OD 5+, enfants
hors de la pièce, de quoi éteindre un feu à portée.

## Câbler

| Broche GPIO | Rôle | Branchement |
|---|---|---|
| 27 | bouton bleu, LIRE | contact NO du bouton, l'autre côté à la masse |
| 17 | bouton vert, ÉCRIRE | contact NO du bouton, l'autre côté à la masse |
| 22 | lumière du bouton bleu | **après avoir mesuré la tension de sa LED** |
| 23 | ruban LED | entrée du module MOSFET |
| 0 par défaut | rétroéclairage de l'écran | seulement si l'écran reste éclairé sans image |

- Alimentation 5,1 V 2,5 A sur la prise PWR du Pi, **une seule**. Pas de chargeur de
  téléphone inconnu.
- Écran : HDMI vers le mini-HDMI, et USB vers la prise du milieu par l'adaptateur.
- Ruban LED : 5 V du Pi → fusible 1 A → ruban → MOSFET → masse.
- Aucun contact nu : cosses isolées ou gaine thermorétractable, fils attachés au dos.

## Mettre en route sur le Pi

```bash
sudo apt install python3-picamera2 python3-gpiozero poppler-utils
python3 -m venv --system-site-packages ~/faxme && source ~/faxme/bin/activate
pip install -e '.[ecran,heic]'
export FAXME_MAIL_PASSWORD='xxxx xxxx xxxx xxxx'
faxme -c boite.toml boite
```

Le compte Gmail et le carnet se préparent comme dans [PHASE1.md](PHASE1.md). Le compte doit
être **dédié** : la boîte met à la corbeille tout ce qu'elle a traité, messages inconnus
compris.

## Pas encore vérifié sur le vrai matériel

- La photo : mise au point, sens de l'image (`rotate_quarters`) et cadrage (`crop`).
- L'affichage plein écran et le tactile sur le Zero 2 W.
- L'extinction de l'écran : pour l'instant l'image devient noire, et `backlight_pin` peut
  couper la lumière si besoin.
- La découpe elle-même : jeux, solidité et tenue du lest.
