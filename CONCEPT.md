# Faxme — courrier papier entre enfants, sans écran

## 0. Le cadre du prototype (décidé)

- **Une seule boîte**, celle de Raph (7 ans), autour du **Pi Zero 2 W**. Le Pi 4 reste dans
  la borne et aucune boîte n'est donnée à d'autres familles.
- **Raph écrit et dessine sur papier, il lit sur un écran.** Les réponses sont surtout du
  texte tapé : une imprimante n'aurait fait que remplacer l'écran.
- **L'écran est éteint au repos** et ne s'allume que si Raph appuie sur un bouton. Le bouton
  bleu s'éclaire quand il y a du courrier. Pas de cloche.
- **Le destinataire se choisit en touchant son visage**, 5 au maximum. Pas de roue.
- **Tous les correspondants passent par e-mail** (§7). Le copain écrit par l'adresse de ses
  parents.
- **Les 10 dernières lettres lues restent relisibles**, puis s'effacent.

La boîte actuelle est décrite dans [docs/BOITE.md](docs/BOITE.md).

> La suite de ce document a été écrite pour deux boîtes sans écran, avec imprimante. Elle
> garde la trace des raisonnements ; en cas de contradiction, c'est la liste ci-dessus et
> `docs/BOITE.md` qui font foi. Restent valables : la passerelle e-mail (§7), le quota et le
> mode nuit (§8), les mesures du Zero 2 W (§9.1) et la fiabilité (§10).

## 1. L'idée en une phrase

Deux boîtes posées dans deux maisons. Un enfant glisse une lettre écrite à la main,
appuie sur un bouton, la lettre est numérisée et part. Chez l'autre enfant une lumière
s'allume : il appuie, la lettre sort imprimée. Rien d'autre n'est possible.

## 2. Principes de conception (non négociables)

Ces principes tranchent la plupart des décisions techniques qui suivent. Quand un
arbitrage est douteux, c'est eux qui décident.

1. **Aucun écran, jamais.** Ni pour l'enfant, ni comme solution de repli en cas d'erreur.
2. **Un seul usage.** L'objet ne sait faire qu'une chose. Pas de mode caché, pas de
   navigateur, pas de son autre que ceux du courrier.
3. **Le papier est le média.** Ce qui entre est du papier, ce qui sort est du papier.
   Le numérique n'est qu'un tuyau entre les deux, invisible — et il ne garde rien.
4. **Les destinataires sont un carnet fermé**, configuré par les parents. Aucune
   découverte, aucun ajout depuis l'appareil, aucune façon d'atteindre quelqu'un d'autre.
5. **Défaillance silencieuse interdite.** Sans écran, l'objet doit toujours dire son
   état par la lumière et le son. Une lettre perdue sans que personne ne le sache est
   le pire échec possible.
6. **L'attente fait partie du plaisir.** On ne cherche pas l'instantané. Le rituel
   (écrire, glisser, attendre, aller relever le courrier) est la valeur du produit.
7. **Un objet posé chez quelqu'un d'autre doit se dépanner sans nous.** Tout ce qui
   oblige à traverser la ville tuera le projet en trois semaines (§11).

## 3. Le parcours de l'enfant

**Envoyer**
1. Il écrit ou dessine sur une fiche A6 pré-imprimée, avec le feutre de la boîte (§4.1).
2. Il glisse la fiche dans la fente, contre les butées (position garantie, pas
   d'alignement à réussir).
3. Il tourne la **roue** sur la photo du copain à qui il écrit.
4. Il appuie sur **ENVOYER**. La boîte fait un bruit de traitement pendant le scan,
   puis un son de départ quand la lettre est partie. Le voyant « il a lu ta lettre »
   s'éteint : elle est en chemin.
5. Plus tard, ce voyant se rallume avec un petit ding : le copain l'a imprimée.

**Recevoir**
1. La cloche sonne.
2. Le voyant **TU AS DU COURRIER** reste allumé tant qu'il reste des lettres non
   imprimées.
3. L'enfant appuie sur **IMPRIMER** : une lettre sort. S'il en reste, le voyant reste
   allumé. Il rappuie.

Deux boutons, une roue, et un tableau de voyants qui se lisent sans rien décoder (§4.4).

## 4. Les décisions structurantes

### 4.1 Format papier, écriture et impression

**Choix : impression thermique 80 mm, fiches A6 pré-imprimées, feutre fourni.**

L'imprimante thermique est la seule technologie qui tienne les principes : pas de
consommable liquide, pas de séchage, pas de pilote, démarrage instantané, rouleau à
2 € qui dure des mois. En contrepartie elle impose une largeur.

| Papier thermique | Largeur imprimable | Points (203 dpi) | Réduction depuis A5 | Réduction depuis A6 |
|---|---|---|---|---|
| 58 mm | ~48 mm | 384 | ×0,32 | ×0,46 |
| **80 mm** | **~72 mm** | **576** | ×0,49 | **×0,69** |

**Le calcul refait pour 7 ans.** En CE1 on écrit en Seyès 2,5–3 mm : hauteur des
minuscules ~3 mm, ~9 mm avec les hampes. Réduites de A6 vers 72 mm (×0,69), les
minuscules font **~2 mm** sur le ticket. C'est petit mais franchement lisible — le
corps de texte d'un journal fait 1,4 à 1,7 mm. Ce n'est donc **pas la taille qui pose
problème, c'est l'épaisseur du trait** : un stylo bille fin (0,3 mm) tombe à 0,2 mm,
soit 2 points d'imprimante, avec des ruptures de trait après binarisation.

D'où trois décisions liées, qui sont du design produit autant que de la technique :

- **On fournit le feutre.** Un feutre noir pointe moyenne (~0,7–1 mm), jamais de
  crayon à papier (gris, il scanne mal et disparaît à la binarisation), jamais de
  stylo bille clair. Le « feutre officiel du fax » attaché à la boîte par une
  ficelle : c'est un objet désirable pour un enfant *et* la garantie du contraste.
- **Les fiches réglées sont pré-imprimées** avec un interligne large (~8 mm) — il
  existe aussi un papier blanc pour les dessins (§4.6). La fiche
  enseigne le format : écrire gros n'est pas une consigne à répéter, c'est une
  contrainte du papier. Toute cette réglure est imprimée **en orange clair à rouge
  saturé**, et le pipeline ne lit que le canal rouge de la photo : les lignes y
  apparaissent blanches et **ne partent donc jamais sur le ticket**, alors que le
  feutre noir ou bleu reste parfaitement noir. L'enfant est guidé, le destinataire ne
  reçoit que l'écriture. Contrepartie à assumer et à graver dans le marbre : **le
  feutre ne doit jamais être rouge ni orange**, il disparaîtrait exactement de la
  même façon.
- **Le pipeline épaissit le trait** d'un point après binarisation (dilatation
  morphologique 1 px). Gratuit, et ça sauve les traits fins.

Reste à **valider en phase 0 avec l'écriture réelle** de ton fils. Si c'est trop
serré, le repli est la fiche A7 (74 × 105 mm), imprimée quasiment à l'échelle 1:1.

Deux points pratiques :
- **Papier thermique sans phénol** (ni BPA ni BPS). Les enfants vont manipuler ces
  tickets tous les jours, les plier, les garder sous l'oreiller.
- **Le thermique s'efface** en quelques mois à quelques années (chaleur, lumière,
  frottement). Sans archive, c'est assumé : une lettre est une chose qui passe. Si un
  ticket doit vraiment survivre, une photo prise par un parent avec son téléphone
  fait le travail, hors du système.

### 4.2 Capture : caméra fixe, scanner en solution de repli

**Choix : caméra fixe sur potence, avec butées papier et éclairage LED intégré.**
Le scanner reste une voie utilisable, et le code la prend en charge — mais à des
conditions strictes (§4.2 bis).

| | Scanner à plat | Caméra fixe |
|---|---|---|
| Qualité | Excellente, éclairage maîtrisé | Bonne si l'éclairage est intégré |
| Vitesse | 10–25 s | < 1 s |
| Calcul | ~5× moins (mesuré, §4.2 bis) | référence |
| Pièces mobiles | Oui (panne n° 1 à terme) | Aucune |
| Encombrement | Une A4 à plat : 25 × 37 cm pour numériser une carte A6 | Boîtier compact vertical |
| Pilote | SANE — à vérifier **modèle par modèle** | picamera2, toujours disponible |
| Coût | 30–80 € | ~35 € (Camera Module 3) |

Le scanner gagne sur le logiciel et sur le calcul, la caméra gagne sur tout le reste —
et surtout sur l'ergonomie enfant : glisser une fiche et appuyer, c'est instantané.
On paie ça par un pipeline image à écrire, mais c'est du travail fait une fois, et il
est fait.

**L'astuce qui simplifie tout : la géométrie est fixe.** Butées mécaniques + caméra
vissée = la fiche est toujours au même endroit dans l'image. On supprime la détection
de contour, la correction de perspective adaptative, le recadrage automatique. Un
recadrage constant calibré une fois suffit. C'est 80 % de la vision par ordinateur en
moins, et c'est ce qui rend le projet faisable en quelques week-ends.

Prendre la **Camera Module 3 (autofocus)** plutôt qu'une caméra à focale fixe : elle
évite tout le réglage mécanique fin de la distance de mise au point.

### 4.2 bis Ce qu'un scanner change vraiment

Mesuré sur le pipeline réel, à qualité de ticket identique (trait de 5 points,
même longueur de ticket) :

| Entrée | Temps de traitement |
|---|---|
| Photo de caméra, réglages actuels | 716 ms |
| Numérisation 200 dpi, mêmes réglages | 334 ms |
| Numérisation 200 dpi, image de travail réduite à 1,2× | **148 ms** |

Soit **un facteur 4,8**, et la raison est simple : l'image entrante est déjà plate et
géométriquement exacte, donc l'image de travail peut être beaucoup plus petite.

Piège rencontré en mesurant, qui vaut d'être noté : supprimer la normalisation
d'éclairage sous prétexte que le scanner éclaire uniformément donne un gain apparent
de 9× — et casse tout. Cette étape ne fait pas que corriger l'éclairage, elle
**rehausse le contraste local** ; sans elle le trait tombe à 1 point, et la mesure de
gris moyen s'envole (0,52 au lieu de 0,007), ce qui fait basculer à tort la détection
trait/dessin vers le tramage. **On la garde, même avec un scanner.**

**La vraie question n'est pas les dpi, c'est le pilote.** Un scanner n'est utilisable
ici que s'il est **commandable depuis le Pi**, c'est-à-dire reconnu par SANE et
déclenchable par `scanimage`. Sont donc inutilisables, quelle que soit leur fiche
technique :

- les **scanners à main** (on les fait glisser à la main : un enfant de 7 ans produira
  des images étirées et de travers) ;
- tout appareil qui se présente en **clé USB** avec une carte mémoire, et dont les
  fichiers ne sortent qu'en les recopiant ;
- tout appareil dont la numérisation ne se déclenche que par un **logiciel Windows**.

Un bouton d'enfant doit provoquer une numérisation. Un appareil qu'on ne peut pas
commander ne peut pas faire partie de la boîte. En pratique, cela veut dire vérifier le
modèle exact dans la liste des périphériques pris en charge par SANE avant d'acheter —
les scanners à plat Canon LiDE sont historiquement le pari le plus sûr.

Le code accepte la source `scanner` (`faxme rendre scanner:<périphérique>`), qui passe
par `scanimage` et ne numérise que la surface d'une fiche. Avec cette source, mettre
`crop = [0, 0, 1, 1]` et `working_factor = 1.2` dans le TOML.

### 4.3 Transport : Tailscale, pas de serveur

> **Abandonné** : une seule boîte, donc l'e-mail est le seul transport (§0, §7).

| Option | Infra à maintenir | Hors-ligne | Ajout d'un 3ᵉ appareil | Dépendance |
|---|---|---|---|---|
| Serveur relais (VPS) | Oui, un VPS + un service | Géré par le serveur | Trivial | Toi, à vie |
| **Tailscale + HTTP direct** | **Aucune** | File d'attente côté émetteur | Facile | Tailscale |
| MQTT | Un broker | Bonne (QoS 1) | Facile | Broker |
| E-mail / IMAP | Aucune | Excellente | Facile | Fournisseur mail |

**Choix : Tailscale + un petit endpoint HTTP sur chaque appareil.** Zéro
infrastructure, zéro coût récurrent, chiffré de bout en bout, traverse les box sans
ouvrir de port — et, argument décisif ici, **c'est aussi ton canal d'administration
sur la boîte installée chez le copain**, sans rien demander à ses parents et sans
toucher à leur réseau.

La disponibilité se règle côté émetteur : la lettre part dans une **file locale
persistante** et est réessayée jusqu'à acquittement. Si la boîte d'en face est
éteinte, la lettre attend sur disque et part quand elle se rallume.

### 4.4 Le tableau de bord : un voyant par idée, gravé en clair

**Choix : un voyant dédié par information, avec son symbole et son texte gravés à
côté. Aucune signification portée par une couleur ou un rythme de clignotement.**

C'est le bon principe et il mérite d'être énoncé comme tel : **l'information est
portée par l'endroit où la lumière s'allume, pas par sa couleur ni son rythme.** Un
code temporel (« rouge deux fois vite = plus de papier ») demande de se souvenir d'une
table ; un voyant à côté du mot *PAPIER* ne demande rien. Ça coûte quelques LED et
quelques broches — c'est-à-dire rien — et ça supprime la seule vraie difficulté
d'ergonomie du projet. La couleur ne sert plus qu'à hiérarchiser (tout en blanc chaud,
sauf l'alerte en rouge), donc elle peut être ignorée sans rien perdre : bon pour un
enfant de 7 ans comme pour un daltonien.

Corollaire : **on grave le texte, pas seulement le pictogramme.** À 7 ans on lit. Un
mot est moins ambigu qu'un dessin.

#### Le panneau

```
   ┌──────────────────────────────────────────────────────┐
   │                                                      │
   │   ● TU AS DU COURRIER          ○○○○○ TES LETTRES     │
   │                                       DU JOUR        │
   │   ● PLUS DE PAPIER                                   │
   │                                                      │
   │   ● APPELLE UN ADULTE   (rouge)                      │
   │                                                      │
   │   ┌────────────────┐                                 │
   │   │   ( roue )     │   ● IL A LU TA LETTRE           │
   │   │  Léo  ·  ·  ·  │                                 │
   │   └────────────────┘                                 │
   │                                                      │
   │      [ ENVOYER ]              [ IMPRIMER ]           │
   └──────────────────────────────────────────────────────┘
```

**La disposition fait partie du message.** Le voyant « il a lu ta lettre » est collé à
la roue, parce que c'est le seul qui dépend du destinataire sélectionné ; les autres
sont groupés à part, parce qu'ils parlent de la boîte. Un enfant ne lira jamais cette
règle, mais il l'apprendra en deux jours parce que la lumière est au bon endroit.

| Voyant | Allumé veut dire | Portée |
|---|---|---|
| **TU AS DU COURRIER** | il reste au moins une lettre non imprimée | toute la boîte |
| **IL A LU TA LETTRE** | le copain choisi sur la roue n'a plus aucune de tes lettres en attente | destinataire sélectionné |
| **TES LETTRES DU JOUR** | 5 points : ce qu'il te reste à envoyer aujourd'hui | toute la boîte |
| **PLUS DE PAPIER** | le rouleau est vide ou presque | toute la boîte |
| **APPELLE UN ADULTE** | tout le reste (réseau, panne) — le détail est sur la page web | toute la boîte |

#### Trois ajustements par rapport à ta liste

1. **Le crédit devient une jauge, pas une alarme.** Plutôt qu'un voyant « plus de
   courrier disponible » qui ne s'allume qu'au moment du refus, cinq petits points qui
   s'éteignent un par un. L'enfant voit son budget fondre, il apprend à le gérer, et
   surtout il n'est jamais surpris — le refus sec au 6ᵉ envoi, sans prévenir, est la
   frustration la plus facile à éviter du projet. Ça coûte quatre LED.
2. **« Plus de papier » sort de « appelle un adulte ».** Ce sera 80 % des incidents,
   c'est réparable en cinq secondes, et ça ne mérite pas de sortir un téléphone —
   surtout chez le copain. Condition : choisir une imprimante qui **remonte l'état du
   papier** en ESC/POS (`DLE EOT`, presque toutes les vraies 80 mm le font, beaucoup de
   modules bas de gamme non). À mettre dans les critères d'achat.
3. **« Il a lu ta lettre » est un état, pas un événement.** Ta formulation « la boîte
   de réception du destinataire est clear ou pas » est meilleure que « le dernier
   courrier a été lu » : elle ne demande pas de se souvenir de quel message on parle,
   elle marche si on envoie trois lettres d'affilée, et elle se recalcule toute seule
   après un redémarrage. Donc : **éteint = au moins une de mes lettres attend chez lui ;
   allumé = il a tout imprimé.** Au repos (rien envoyé depuis des jours) il est allumé,
   ce qui est vrai et rassurant. Ça demande une petite extension du protocole (§6.1).

#### Les sons

| Son | Quand | Caractère |
|---|---|---|
| Traitement | pendant le scan et l'envoi | tic-tic mécanique discret, façon vieux fax |
| Départ | la lettre est acceptée par la boîte d'en face | souffle court |
| Lecture | le copain vient d'imprimer ta lettre | ding léger, en même temps que le voyant |
| **Arrivée** | une lettre arrive | **cloche franche, audible d'une autre pièce** |

J'en propose quatre là où tu en demandais trois : je sépare *départ* et *lecture*,
parce que ce sont deux moments distincts et que la lecture est la récompense
émotionnelle de tout le système. Elle a besoin d'un son, pas seulement d'une lumière
qu'on ne regarde pas au bon moment.

Une règle et un détail matériel :
- **La cloche d'arrivée doit être incomparable au reste.** Les trois autres sons sont
  des confirmations discrètes, à portée de main. Une vraie cloche frappée par un
  solénoïde 5 V (~3 €) fait de l'arrivée du courrier un événement dans la maison ; un
  buzzer fait de la boîte un appareil électroménager.
- **Un bouton de volume physique** (potentiomètre) sur le côté. Chez le copain, ses
  parents doivent pouvoir baisser la cloche un soir sans te téléphoner. C'est le genre
  de détail qui décide si l'objet reste branché.

En mode nuit, tous les sons sont coupés et les voyants passent en très faible
intensité — une boîte qui éclaire une chambre à 22 h finit dans un placard.

### 4.5 La roue de sélection : oui, et c'est plus simple qu'un bouton

**Choix : un commutateur rotatif 5 positions, une position = un porte-photo.**

C'est faisable, c'est peu cher, et c'est le composant le plus adapté du projet.

| | Encodeur rotatif (sans fin) | **Commutateur rotatif 5 positions** |
|---|---|---|
| Position | relative : le logiciel doit se souvenir | **absolue : le bouton pointe, c'est tout** |
| Après un redémarrage | position perdue, il faut la réafficher | inchangée, physiquement vraie |
| Retour visuel | il faut une LED par position | le repère gravé suffit |
| Câblage | 2 broches | 5 broches (le Pi en a de reste) |
| Prix | ~2 € | ~3–5 € |

L'encodeur sans fin est le piège classique : sans écran, un sélecteur dont la position
n'est pas lisible sur l'objet lui-même est ingérable. Le commutateur rotatif est
**absolu** — la flèche du bouton pointe sur la photo de Léo, donc le destinataire est
Léo, y compris après une coupure de courant, y compris pour un adulte qui n'a jamais
vu la boîte. Zéro état logiciel, zéro ambiguïté.

Câblage : commun au 3,3 V, une broche GPIO par position avec résistance de tirage. Le
logiciel lit la position à chaque appui sur ENVOYER — c'est tout.

**Chaque position est une fente porte-photo**, pas une gravure : on y glisse une petite
photo du copain (ou son portrait dessiné par ton fils). Les quatre positions libres
restent visiblement libres, et c'est une promesse formidable pour un enfant de 7 ans :
*il y a de la place pour quatre autres copains*. Le jour où une boîte s'ajoute, on
glisse une photo, on ajoute une clé dans la configuration, et c'est fini — pas de
boîtier à rouvrir.

Règle sur une position vide : ENVOYER répond par la note « non », rien d'autre. Ce
n'est pas une panne, donc le voyant rouge ne s'allume pas.

Détail à ne pas oublier côté logiciel : le destinataire est figé **au moment de l'appui**
sur ENVOYER. Tourner la roue pendant qu'une lettre part ne change rien à sa destination,
et met simplement à jour le voyant « il a lu ta lettre » pour le nouveau copain choisi.

### 4.6 Les dessins, et le deuxième papier

Un enfant de 7 ans écrit peu et dessine beaucoup. Un dessin n'est pas une lettre avec
des images : c'est un autre problème de rendu.

- **Une lettre** n'a que du noir et du blanc. Une binarisation franche est le bon
  traitement, et le tramage y ferait de la bouillie.
- **Un dessin colorié** a des aplats. Une binarisation franche les réduit à des taches
  noires ou les efface ; c'est là, et seulement là, que le tramage est le bon outil.

D'où **deux papiers et deux traitements** — mais aucun bouton pour choisir, parce qu'il
n'y a ni écran ni bouton libre pour ça. Tout se décide à la lecture de l'image :

| Papier | Reconnu à | Lecture | Rendu |
|---|---|---|---|
| Fiche réglée | sa bande orange en haut | canal rouge : la réglure disparaît | trait franc |
| Feuille blanche | l'absence de bande | luminance : toutes les couleurs comptent | tramage si aplats, trait sinon |

La bascule vers le tramage se fait en mesurant la surface de gris moyen : de l'écriture
au feutre n'en a presque pas, un ciel colorié en est presque entièrement fait.

Deux détails qui font la différence à l'impression :

- **Le noir franc reste noir.** On ne trame que les demi-teintes ; en dessous d'un
  certain gris, on imprime plein. Sans cette règle, le tramage réduit aussi les
  contours du dessin à un semis de points et la maison perd ses murs.
- **On éclaircit avant de tramer.** Une thermique surcharge : un aplat tramé à 50 %
  ressort presque noir. Un gamma de 0,72 remet les gris à leur place.

Et le grain assumé : un dessin d'enfant passé à la caméra puis à la thermique n'est pas
une reproduction fidèle, c'est une gravure. C'est très bien ainsi — c'est même une
partie du charme de l'objet, au même titre que le bruit d'un vieux fax.

## 5. Architecture logicielle

```
┌─────────────────── Boîte A (Raspberry Pi) ───────────────────┐
│                                                              │
│  roue + 2 boutons ──► ui (gpiozero) ──┬──► 8 voyants         │
│                                       └──► cloche + sons     │
│                                  │                           │
│  caméra ──────► capture ──► pipeline image ──► outbox/       │
│                                                  │           │
│                                            sender (retry)    │
│                                                  │           │
│  ┌───────────────────────────────────────────────┼────────┐  │
│  │  état : SQLite (messages, quotas, pending/pair)│        │  │
│  └───────────────────────────────────────────────┼────────┘  │
│                                                  ▼           │
│  imprimante ◄── printer (ESC/POS) ◄── inbox/ ◄── receiver    │
│       │            │                              (HTTP)     │
│       │            └──► purge (§6.2)                         │
│       └──► état papier (DLE EOT) ──► voyant PLUS DE PAPIER   │
│                                                              │
│  config web (LAN + tailnet, parents) ────────────────────────┤
└──────────────────────────────────┬───────────────────────────┘
                                   │ Tailscale (chiffré)
                                   ▼
                          ┌──── Boîte B ────┐
```

**Pile** : Raspberry Pi OS Lite, Python 3, `picamera2`, `numpy`/`opencv`,
`python-escpos`, `gpiozero`, `FastAPI`, SQLite, services `systemd` avec
`Restart=always` et watchdog matériel.

Deux processus : `faxme-ui` (boutons, LED, son, caméra, impression) et `faxme-net`
(endpoint HTTP + file d'envoi), qui communiquent par SQLite et les répertoires.
Le réseau peut planter sans figer les boutons, et inversement.

## 6. Protocole, données et rétention

### 6.1 Un message
```
messages/<uuid>/
  meta.json     {"id","from","to","created_at","checksum"}
  page-1.png    1 bit, 576 px de large  (~20–40 Ko)
  state         queued | sent | delivered | printed | failed
```

Trois verbes réseau :
```
POST /v1/letter    multipart (meta.json + page-1.png)
                   en-têtes X-Faxme-Device + X-Faxme-Signature (HMAC clé partagée)
                   → 202 {"id": ..., "status": "queued"}
POST /v1/receipt   ← le destinataire signale l'IMPRESSION
                   → allume « IL A LU TA LETTRE », joue le ding
POST /v1/pending   ← le destinataire pousse son compteur à chaque changement
                   {"from": "<moi>", "pending": 2}
GET  /v1/pending   → filet de sécurité : l'émetteur interroge toutes les 5 min,
                     au cas où une notification se serait perdue
```

C'est `pending` qui fait vivre le voyant « il a lu ta lettre » : la boîte du copain est
la seule à savoir combien de mes lettres attendent encore chez elle, et elle le dit à
chaque arrivée et à chaque impression. Le sondage périodique évite le pire cas — un
voyant éteint pour toujours à cause d'un paquet perdu.

Trois propriétés à ne pas négocier :
- **Idempotence par UUID** : un réessai ne doit jamais imprimer deux fois la même lettre.
- **Authentification par clé d'appareil** même à l'intérieur du tailnet : personne ne
  doit pouvoir faire cracher du papier chez un enfant en tapant une URL.
- **Acquittement à l'impression, pas à la réception.** « Livré » veut dire « sorti sur
  papier ». C'est ce qui rend le retour émotionnellement juste.

### 6.2 Rétention : rien ne se garde

La place disque n'a jamais été le sujet (5 lettres/jour pendant 2 ans ≈ 100 Mo). Le
sujet est qu'on ne veut pas d'un dossier d'images de la correspondance de deux enfants
qui traîne sur deux Raspberry Pi. Donc :

| Où | Ce qu'on garde | Jusqu'à quand |
|---|---|---|
| Émetteur | l'image envoyée | jusqu'à l'accusé d'impression, puis **effacée** |
| Destinataire | l'image reçue | jusqu'à l'impression réussie, puis **effacée** |
| Destinataire | la **dernière** lettre imprimée | 24 h max, uniquement pour la réimpression |
| Les deux | journal technique | horodatage, id, taille, statut — **jamais d'image** |
| Les deux | jamais | rien d'autre |

La seule vraie conséquence de la rétention zéro : **on ne peut pas réimprimer une
lettre qu'on a effacée.** C'est pour ça qu'on ne supprime qu'après une impression
*réussie* (rouleau vide ou coupure de courant en plein ticket = la lettre reste dans
l'inbox et ressortira), et qu'on garde la dernière 24 h derrière un appui long, pour le
cas « le ticket est sorti mais il s'est déchiré / le chien l'a mangé ». Deux
suppressions de plus que nécessaire valent mieux qu'une lettre perdue, l'inverse
n'est pas vrai.

Purge au démarrage aussi : un redémarrage ne doit pas ressusciter d'anciens fichiers.

## 7. Les adultes sans boîte : la passerelle e-mail

Une boîte ne sert à rien tant qu'il n'y en a pas deux — sauf si l'autre bout peut être
un adulte avec un téléphone. C'est ce que change cette passerelle, et elle change plus
que le confort : **elle rend une seule boîte utile**, donc elle permet de commencer
sans attendre l'accord d'une autre famille, et de découvrir si le rituel prend avant
d'installer du matériel chez quelqu'un.

Deux cas d'usage réels : le parent en déplacement long, et les grands-parents chez qui
on ne veut pas gérer une installation.

### 7.1 Il n'y a pas d'application à écrire

**L'application, c'est l'appareil photo et la messagerie du téléphone.** Rien à
installer, rien à maintenir, rien à publier sur un magasin, et surtout : ça marche pour
des grands-parents qui n'installeront jamais rien.

Mieux : on demande à l'adulte d'utiliser le **mode « numériser un document »** déjà
présent dans son téléphone (Notes ou Fichiers sur iPhone, Google Drive sur Android).
Il redresse la perspective tout seul. C'est la seule partie difficile du traitement
d'une photo prise à main levée, et elle est déjà écrite, gratuitement, par Apple et
Google. On ne la réécrira pas.

Une application maison pourrait venir plus tard pour le confort. Elle n'apporterait
aucune fonction nouvelle.

### 7.2 La passerelle tourne sur la boîte, pas sur un serveur

Le Pi relève une boîte aux lettres en IMAP toutes les minutes et envoie en SMTP. Pas
de serveur, pas d'hébergement, pas d'abonnement — la même logique que le choix de
Tailscale (§4.3). La boîte est allumée en permanence de toute façon (§10).

### 7.3 C'est la première ouverture du système : elle doit rester une meurtrière

Jusqu'ici, rien de l'extérieur ne pouvait atteindre l'enfant. Une adresse e-mail casse
cette propriété si on n'y prend pas garde. Quatre règles, toutes obligatoires :

1. **Liste blanche stricte**, configurée par les parents. Un expéditeur inconnu n'est
   pas imprimé, pas signalé, pas mis en attente : il est jeté. Au besoin réexpédié à
   l'adresse des parents, jamais au papier.
2. **Une seule adresse, et un mot-clé dans l'objet** : `RAPH.FAXME`, partagé avec
   les adultes du carnet et eux seuls. Une adresse unique se dicte au téléphone,
   se retient et n'oblige à rien créer quand un correspondant s'ajoute.
   Ce mot-clé n'est pas un secret cryptographique — il voyage en clair dans les
   objets d'e-mails — c'est un **marqueur d'intention**, et c'est là qu'est sa
   vraie valeur : il distingue « j'écris une lettre à Raphaël » de « j'ai envoyé
   un message à cette adresse ». Le cas qu'il traite n'est pas l'intrus, que la
   liste blanche arrête déjà : c'est **la personne du carnet qui écrit sans
   vouloir écrire à l'enfant** — une réponse à un fil de famille, un transfert,
   une adresse ajoutée à une conversation de groupe. Avec une adresse unique qui
   va circuler, ce cas devient le plus fréquent de tous.
3. **Vérifier l'authentification du message.** Le champ `From:` d'un e-mail se falsifie
   en trois secondes. On lit l'en-tête `Authentication-Results` ajouté par le
   fournisseur et on n'accepte que si SPF et DKIM passent. Sans cette vérification,
   n'importe qui peut faire imprimer ce qu'il veut chez un enfant de 7 ans en écrivant
   « de la part de Mamie ».
4. **Le nom imprimé vient de la liste blanche, jamais du message.** Le ticket dit
   « DE MAMIE » parce que c'est ce que les parents ont écrit dans la configuration en
   face de cette adresse — pas parce que l'expéditeur s'est nommé ainsi.

Deux conséquences pratiques sur le mot-clé, sans lesquelles la règle serait
insupportable à l'usage :

- **On compare des formes normalisées, par inclusion.** Un objet ne survit pas intact
  au voyage : les clients ajoutent « Re: », « TR: », « Fwd: », les gens écrivent en
  minuscules, mettent un espace au lieu du point, ou collent du texte après. Exiger une
  égalité stricte reviendrait à garantir qu'une grand-mère sur deux voie sa lettre
  ignorée sans jamais savoir pourquoi.
- **Un oubli n'est pas une intrusion.** Quelqu'un du carnet, authentifié, qui écrit
  sans le mot-clé reçoit une réponse automatique qui lui explique la règle — une fois
  par jour, jamais deux. Un expéditeur inconnu, lui, ne reçoit **rien** : lui répondre
  reviendrait à lui confirmer que l'adresse existe.

### 7.4 Ce qu'un e-mail peut contenir

| Contenu | Traitement |
|---|---|
| Photo jointe (JPEG, PNG, HEIC) | même pipeline que la caméra, en luminance et en mode automatique |
| PDF joint | première page seulement — c'est ce que produisent les scanners de téléphone |
| Texte du corps | rendu dans une police manuscrite, pour que ça reste une lettre et pas un ticket de caisse |
| Objet, signature, citations | ignorés |

Limites à fixer dès le départ : trois pages par message au maximum, pièces jointes
au-delà d'une taille raisonnable refusées, tout le reste ignoré. Une boîte qui imprime
tout ce qu'on lui envoie est une imprimante à spam.

### 7.5 Dans l'autre sens

Une position de la roue peut être un adulte plutôt qu'une boîte. La lettre part alors
en e-mail, l'image en pièce jointe et affichée dans le corps du message, avec une
phrase qui entretient la boucle : *« Réponds à ce message, même juste avec un dessin,
Raphaël l'imprimera. »*

Détail qui compte : **le mot-clé est dans l'objet du message sortant**. La réponse de
l'adulte, qui héritera de « Re: … », passe donc la règle sans qu'il ait à y penser. On
ne demande de s'en souvenir qu'à celui qui écrit le premier.

**Le voyant « IL A LU TA LETTRE » ne peut pas dire la vérité pour un e-mail.** Aucun
accusé de lecture fiable n'existe. Deux options, aucune parfaite : l'allumer à
l'acceptation du message par le serveur — ce qui veut dire « partie », pas « lue » —
ou attendre une réponse, au risque qu'il reste éteint des jours. Je prendrais la
première, en le sachant : à 7 ans, un voyant qui ne se rallume jamais est pire qu'un
voyant un peu optimiste.

### 7.6 Ce que ça coûte à la rétention zéro, et il faut le savoir

C'est le vrai prix de cette passerelle, et il ne se contourne pas.

Côté boîte, on peut tenir la règle : le message est **mis à la corbeille Gmail**, qui se
vide au bout de 30 jours ; Gmail garde en revanche une copie des envois dans les
« messages envoyés ». Côté adulte, non : sa copie reste dans sa boîte aux lettres pour
toujours, et le message a transité par son fournisseur.

Autrement dit : **le chemin boîte-à-boîte reste privé et sans trace, le chemin e-mail
ne l'est pas.** C'est acceptable pour écrire à sa grand-mère, ça ne l'est pas comme
transport par défaut.

### 7.7 Pourquoi ne pas tout faire en e-mail

La tentation est réelle : un seul mécanisme, aucune infrastructure, une mise en file
d'attente naturelle quand l'autre bout est éteint, et l'ajout d'un correspondant se
réduit à une ligne de configuration. On pourrait supprimer Tailscale.

On ne le fait pas pour une raison : la correspondance de deux enfants de 7 ans serait
alors stockée indéfiniment chez un fournisseur de messagerie. C'est très exactement ce
que l'archivage local — refusé au §8.3 pour bien moins que ça — aurait fait. On perdrait
aussi le seul accusé de réception honnête du système, celui qui se déclenche à
l'impression réelle.

Donc **deux transports, un seul modèle de message.** Une lettre est un PNG et quelques
métadonnées, quel que soit le tuyau. Le code ne diffère qu'au dernier moment.

### 7.8 Ce qu'il faut choisir

**Retenu : un compte Gmail dédié**, parce que la condition est que ce soit gratuit à
l'usage. IMAP et mot de passe d'application, sans abonnement. Fastmail serait plus
propre mais il est payant. Le sous-adressage n'est plus nécessaire : une adresse
unique, un mot-clé.

- **Une adresse dédiée par boîte**, qui ne sert qu'à ça et n'est jamais publiée ailleurs
  que dans le carnet.
- **Le mot de passe d'application n'est jamais dans le fichier de configuration** — qui
  finit dans un dépôt git — mais dans une variable d'environnement.
- Point de fragilité à connaître : les mots de passe d'application dépendent du bon
  vouloir de Google. Le jour où ils disparaissent, il faudra passer à OAuth2 ou changer
  de fournisseur ; c'est pourquoi le transport est isolé dans une classe d'une trentaine
  de lignes (`Gateway`), et pas répandu dans tout le code.

## 8. Garde-fous

### 8.1 Quota
Cinq envois par jour, remis à zéro à 4 h, affichés en permanence par la jauge à cinq
points (§4.4). Dépassement = le bouton ENVOYER répond par une note descendante, la
jauge est déjà à zéro depuis le dernier envoi : aucune surprise, aucune lettre perdue.

La **réception et l'impression ne sont jamais bloquées par le quota** — sinon on punit
un enfant pour ce que l'autre a fait.

La pile de fiches A6 est un second quota, physique, plus pédagogique que le premier.

### 8.2 Mode nuit
Plage configurable (défaut 20 h – 7 h) : bouton d'envoi inerte avec un retour sonore
« non », cloche coupée, impression différée. Les lettres arrivées la nuit sortent au
premier appui après 7 h.

### 8.3 Côté parents
Une page web accessible **uniquement depuis le LAN et depuis le tailnet** : réseau
Wi-Fi, appairage, quota, horaires, calibration de la caméra, test d'impression,
journal technique. **Pas de galerie, pas d'images, pas d'archive** — la page ne sait
littéralement pas afficher une lettre. La surveillance parentale, c'est lire les
tickets sur la table.

## 9. Nomenclature et budget

Prix TTC et stocks relevés le 29 décembre 2026, hors frais de port.

**Déjà là :** Pi Zero 2 W, carte SD, câble mini-HDMI, chargeur micro-USB.

**À commander pour une boîte qui marche (phases 0 et 1) :**

| Pièce | Référence | Où | € |
|---|---|---|---|
| Caméra autofocus | [Camera Module 3, SC0872](https://www.gotronic.fr/art-camera-12-mpx-sc0872-36588.htm) | Gotronic | 35,90 |
| Nappe 15 → 22 broches, 30 cm | [RB0-CAM-30](https://www.gotronic.fr/art-nappe-camera-pour-pi-zero-rb0-cam-30-33988.htm) | Gotronic | 2,95 |
| Adaptateur micro-USB → USB-A | [Data OTG, 34358](https://www.gotronic.fr/art-adaptateur-miniature-data-otg-24707.htm) | Gotronic | 3,70 |
| Connecteur GPIO 2×20 à souder | [MH220](https://www.gotronic.fr/art-connecteur-mh220-4467.htm) | Gotronic | 0,40 |
| Bouton ENVOYER, vert | [BD306V](https://www.gotronic.fr/art-bp-arcade-vert-bd306v-26578.htm) | Gotronic | 2,90 |
| Bouton IMPRIMER, bleu à LED | [BD27LED](https://www.gotronic.fr/art-bp-arcade-bleu-a-led-bd27led-28423.htm) | Gotronic | 2,90 |
| 10 fils femelle-femelle | [BBJ15](https://www.gotronic.fr/art-pack-de-10-cables-de-connexion-f-f-bbj15-24396.htm) | Gotronic | 1,50 |
| Imprimante 80 mm, bloc secteur et câble USB inclus | [Epson TM-T20III USB, C31CH51011](https://procaisse.com/imprimantes-tickets-thermiques/1679-epson-tm-t20iii-usb-8715946669649.html) | ProCaisse | 140,00 |
| 25 rouleaux 80×80×12 | [NSS8080FSCBL-A](https://procaisse.com/papier-thermique/3304-papier-ticket-thermique-80x80x12-carton-25-rouleaux-5056726020933.html) | ProCaisse | 50,00 |
| | | **Total** | **240,25** |

En option, si le chargeur actuel fournit moins de 2,5 A sous 5 V :
[alimentation SC0624](https://www.gotronic.fr/art-alimentation-micro-usb-23971.htm), 10,50 €.

**Plus tard (phases 2 et 3) :** commutateur rotatif 5 positions, voyants, cloche,
potentiomètre, éclairage LED, coffret bois.

À savoir avant de brancher :

- **L'Epson sort d'usine en classe USB « Vendor »**, invisible sous `/dev/usb/lp0`. Il
  faut la passer en « Printer class » avec son bouton Feed : autotest, *Software Setting
  Mode*, puis *Interface Settings* (manuel TM-T20III, p. 41, 46 et 53).
- **La tension de la LED du BD27LED n'est pas indiquée.** Ne pas la relier au GPIO avant
  de l'avoir testée ; le contact du bouton, lui, se câble normalement.
- **Perçage de 27,5 mm** pour les deux boutons.
- **L'imprimante garde son propre bloc secteur.** Seul le câble USB la relie au Pi.

### 9.1 Le Pi Zero 2 W convient, et voici les mesures

Le Zero 2 W (quatre cœurs Cortex-A53, 512 Mo) suffit pour la boîte. À ne pas confondre avec le **Zero W de 2017**, mono-cœur
ARMv6, qui lui ne convient pas — pas de 64 bits, et de l'ordre de dix fois plus lent.

Mesures du pipeline sur une machine de référence, à résultat de ticket identique :

| Cas | Temps | Mémoire de pointe |
|---|---|---|
| Fiche de travers, réglages par défaut | 563 ms | 154 Mo |
| **Fiche droite contre les butées** (le cas réel) | 309 ms | 136 Mo |
| Fiche droite, image de travail 1,5× | 216 ms | 76 Mo |
| Fiche droite, 1,5× et capture à 3 Mpx | **206 ms** | **76 Mo** |

Deux enseignements :

- **Les butées paient une deuxième fois.** Une fiche droite évite la rotation, donc la
  seconde binarisation : 309 ms au lieu de 563. La mécanique économise plus de calcul
  que n'importe quelle optimisation de code.
- **Sur 512 Mo, c'est la mémoire qu'il faut viser, pas le processeur.** Descendre
  l'image de travail à 1,5× et capturer à 3 Mpx au lieu de 12 divise la pointe par
  deux, sans rien changer au ticket. On n'a jamais eu besoin de 12 mégapixels pour
  une carte A6.

Réglages à mettre dans le TOML d'un Zero 2 W :

```toml
[pipeline]
working_factor = 1.5
```

La capture par défaut, 2304 × 1296, fait déjà 3 Mpx et correspond à un mode natif de la
Camera Module 3 : il n'y a rien à changer de ce côté.

Compter quelques secondes de traitement par lettre sur le Zero 2 W plutôt que la
fraction de seconde d'une machine de bureau — sans commune mesure avec le temps
d'impression, et parfaitement acceptable pour l'usage.

## 10. Rester allumé : consommation, veille et fiabilité

**Choix : la boîte reste allumée en permanence. Pas de veille, pas de Wake-on-LAN.**

### 10.1 Sur un Raspberry Pi, la veille n'existe pas

Un Pi n'a pas d'état de sommeil au sens d'un portable : pas de suspend-to-RAM, pas de
S3. Il n'y a que deux états, allumé et éteint. **Le repos, c'est le ralenti** — et le
ralenti d'un Pi 4 sans écran est déjà très bas. « Mettre en veille » signifierait donc
couper l'alimentation et prévoir un circuit externe pour la rétablir, ce qui est un
autre projet.

### 10.2 Ce que ça coûte vraiment

| Poste | Puissance au repos | Sur un an |
|---|---|---|
| Pi 4 sans écran, Wi-Fi actif | ~3 W | 26 kWh |
| Imprimante thermique en veille | ~1 W | 9 kWh |
| Pertes des alimentations | ~1 W | 9 kWh |
| **Une boîte** | **~5 W** | **~44 kWh ≈ 9 €/an** |
| **Les deux boîtes** | ~10 W | **~18 €/an** |

À ~0,20 €/kWh. Un Pi Zero 2 W à la place du Pi 4 ferait économiser environ 2 W, soit
**~3,5 € par boîte et par an**. Un module RTC capable de couper puis rétablir
l'alimentation coûte 30 à 60 € pièce : il ne serait jamais amorti. Toute
l'optimisation en jeu vaut moins qu'un rouleau de papier par mois.

On peut gratter quelques dixièmes de watt en désactivant HDMI, Bluetooth et la LED
d'activité dans `config.txt`. C'est gratuit, donc autant le faire, mais ça ne change
pas la décision.

### 10.3 Pourquoi le Wake-on-LAN ne s'applique pas

Deux raisons, chacune suffisante :

1. **Le paquet magique ne traverse pas Internet.** Le WoL est une trame de diffusion de
   niveau 2 : elle ne circule que sur le réseau local. Pour réveiller la boîte du
   copain depuis chez toi, il faudrait un appareil **déjà allumé chez lui** pour
   relayer le réveil — c'est-à-dire exactement la chose qu'on cherchait à éviter.
2. **Le Raspberry Pi ne le supporte pas.** La carte réseau du Pi 4 n'implémente pas le
   WoL et n'est pas alimentée à l'arrêt ; en Wi-Fi, le WoWLAN n'est pas exploitable sur
   les puces des Pi. À vérifier en une commande sur ta carte : `ethtool eth0 | grep
   Wake` — il répondra `Supports Wake-on: d`, c'est-à-dire rien.

### 10.4 La vraie raison de ne pas dormir : la cloche

Même si le réveil marchait, il ne faudrait pas s'en servir. **Une boîte endormie ne
peut pas sonner.** Le courrier arriverait en silence et ne serait découvert que par
hasard, ou au prochain passage de l'enfant devant la boîte — c'est-à-dire que le cœur
du produit disparaîtrait pour économiser 3,50 € par an. Le délai de démarrage de 30 à
60 s que tu as mesuré n'est même pas le problème : le problème est qu'il n'y a personne
pour décider de démarrer.

C'est donc une question de produit, pas de watts. La boîte est un objet de la maison,
comme une lampe de couloir : elle est là, elle est prête, elle ne demande rien.

### 10.5 Quelle machine, puisque les Zero 2 W sont introuvables

> **Dépassé** : la boîte utilise un Zero 2 W (§9.1), le Pi 4 reste dans la borne.

**Le Pi 4 1 Go que tu as déjà est le bon choix, et sans ventilateur.**

- **1 Go suffit largement.** Le pipeline traite une image de 12 Mpx en niveaux de gris,
  soit ~12 Mo de tableau, quelques copies intermédiaires, sur un système sans interface
  graphique. On est très loin de la limite.
- **Aucun problème thermique**, à condition de respecter deux choses : un **dissipateur
  passif** (un boîtier alu qui fait radiateur est encore mieux) et **quelques fentes
  d'aération** dans le coffret bois. Le travail réel est une bouffée de 2 à 5 secondes
  de calcul toutes les quelques heures ; le reste du temps la carte est au ralenti,
  autour de 50 °C, très loin des 80 °C où elle commence à se brider. Ce qui tue un Pi
  sans ventilateur, c'est une charge continue dans une boîte hermétique — on n'a ni
  l'une ni l'autre.
- **Prends la même carte pour la deuxième boîte.** Deux Pi 4 identiques, c'est une
  seule image système, un seul jeu de scripts, un seul comportement à déboguer, et une
  carte SD interchangeable en cas de panne chez le copain. **L'homogénéité vaut
  beaucoup plus que l'optimisation** sur un parc de deux appareils.
- Note de dépendance : la Camera Module 3 et `picamera2` enferment le projet dans
  l'écosystème Raspberry Pi. C'est acceptable et assumé ; le jour où ce serait un
  problème, le repli est une webcam USB, au prix de l'autofocus.

### 10.6 Le vrai risque d'un objet allumé en permanence : la carte SD

Ce n'est pas la consommation, c'est la corruption. Un Pi débranché brutalement — et il
le sera, par une rallonge tirée, un ménage, un orage — finit par abîmer sa carte SD.
Sur la boîte du copain, ça veut dire un déplacement.

Trois mesures, dans l'ordre du rapport bénéfice/effort :

1. **Racine en lecture seule** (overlay `overlayfs`, activable par `raspi-config`), plus
   une petite partition inscriptible pour SQLite et les lettres en transit. Le système
   devient à peu près indestructible : un débranchement ne peut plus corrompre que la
   partition de données, qui est minuscule.
2. **SQLite en mode WAL avec `synchronous=FULL`** pour l'état des messages. Une lettre
   ne doit jamais changer d'état à moitié.
3. **Pas de swap**, journalisation en RAM (`log2ram` ou `Storage=volatile`). Moins
   d'écritures, plus de durée de vie.

### 10.7 Optionnel : couper l'imprimante entre deux impressions

Un MOSFET ou un petit relais piloté par le GPIO peut couper l'alimentation de
l'imprimante au repos et la rétablir avant impression — elle démarre instantanément.
Gain : ~1 W et un peu de chaleur en moins. Coût : une énumération USB à gérer à chaque
réveil, donc un mode de panne de plus.

À décider **après mesure**, en phase 0, avec un wattmètre sur la prise. Optimiser à
l'aveugle une consommation qu'on n'a pas mesurée est le meilleur moyen d'ajouter une
panne pour économiser un euro.

## 11. La boîte chez le copain : la vraie difficulté

> **Abandonné** : aucune boîte ne sera installée ailleurs (§0).

Ce n'est pas un détail d'installation, c'est la contrainte qui décide si le projet
survit à l'hiver. Une boîte chez quelqu'un d'autre, c'est : leur Wi-Fi, leur prise,
leur patience, et zéro accès physique pour toi.

**Ce qu'il faut prévoir, par ordre d'importance :**

1. **Le repli Wi-Fi.** Si le Pi ne rejoint aucun réseau connu en 3 minutes, il ouvre
   son propre point d'accès `faxme-setup` avec une page unique où un parent saisit le
   nouveau mot de passe depuis son téléphone. C'est un écran, mais pour l'adulte, une
   fois. Sans ça, un simple changement de box t'oblige à traverser la ville — et à la
   deuxième fois, le projet meurt.
2. **Deux réseaux enregistrés** dès l'installation : leur Wi-Fi *et* le partage de
   connexion de ton téléphone. Tu peux dépanner en te garant devant chez eux.
3. **Le rouleau se change sans outil**, capot à clapet, en cinq secondes. Laisse cinq
   rouleaux d'avance dans la boîte le jour de l'installation.
4. **Rien à faire au quotidien.** Pas de bouton à tenir appuyé, pas de redémarrage
   rituel. Ça se branche et ça vit. Watchdog matériel + `Restart=always`.
5. **Le risque non technique** : l'asymétrie. Si le copain répond peu, ton fils reçoit
   une boîte muette. Aucune solution logicielle à ça — juste à savoir avant de se
   lancer, et à en parler avec leurs parents comme d'un engagement partagé.

Option à garder en tête si leur réseau devient un problème récurrent : une clé 4G avec
une SIM IoT (~3–5 €/mois) rend la boîte totalement indépendante de leur box. Trop tôt
pour le prototype, mais c'est la sortie de secours.

## 12. Feuille de route

Chaque phase est utilisable et testable en vrai. On ne passe à la suivante qu'une fois
la précédente stable pendant quelques jours.

- **Phase 0 — La boucle locale.** ✅ *Logiciel écrit* (`src/faxme`, mode d'emploi dans
  `docs/PHASE0.md`) : pipeline trait et dessin, fiches réglées et papier blanc, aperçu
  à taille réelle, pilote ESC/POS, boucle bouton du Pi. Aucun réseau. Ce qui reste est
  la validation avec du vrai papier : un wattmètre sur la prise pour trancher §10.7, et
  un relevé de température après une heure boîtier fermé.
- **Phase 1 — La passerelle e-mail** *(une boîte devient utile)*. ✅ *Logiciel écrit*
  (mode d'emploi dans `docs/PHASE1.md`) : carnet fermé, relève IMAP, vérification
  SPF/DKIM, photos et PDF de scanner de téléphone, texte tapé rendu en manuscrite,
  envoi SMTP, magasin SQLite avec quota, mode nuit et purge après impression, service
  Pi à deux boutons. Ce qui reste : créer le compte Gmail et le brancher.
- **Phase 2 — Le tableau de bord.** Les voyants, la roue, les 4 sons, la jauge de
  crédits, la page de configuration parents, le journal technique.
- **Phase 3 — L'objet.** Boîtier, fiches et feutre, démarrage automatique, watchdog,
  résistance au débranchement sauvage, mise à jour à distance.

## 13. Modes de panne à traiter explicitement

| Panne | Réponse attendue |
|---|---|
| Boîte d'en face éteinte | La lettre attend dans l'outbox et part au réveil. « Il a lu ta lettre » reste éteint, aucune alerte. |
| Réseau coupé | APPELLE UN ADULTE + détail sur la page web. Envois mis en file, tout repart seul. |
| Wi-Fi du copain changé | Point d'accès `faxme-setup` après 3 min (§11). |
| Plus de papier | Voyant PLUS DE PAPIER. La lettre **reste non imprimée** dans l'inbox. |
| Capture ratée (fiche de travers, doigt devant) | Appui long sur le bouton d'envoi = annuler la dernière lettre tant qu'elle n'est pas livrée. |
| Ticket sorti puis déchiré/perdu | Appui long sur le bouton d'impression = réimprimer la dernière (24 h). |
| Coupure de courant en pleine impression | La lettre reste marquée non imprimée : elle ressortira. Mieux vaut imprimer deux fois que perdre. |
| Roue sur une position vide | Note « non » à l'appui sur ENVOYER. Ce n'est pas une panne. |
| Fente vide ou fiche blanche | Détecté à la capture : note « non », ni envoi ni crédit consommé. |
| Débranchement sauvage | Racine en lecture seule : rien à réparer au rallumage (§10.6). |
| E-mail d'un expéditeur inconnu | Jeté, jamais imprimé. Réexpédié aux parents si configuré. |
| E-mail dont SPF ou DKIM échoue | Jeté, même si l'adresse est dans la liste blanche. |
| Le Pi ne redémarre pas | Watchdog matériel + `Restart=always`. Un objet du quotidien ne se répare pas au clavier. |
