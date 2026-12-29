# Faxme

La boîte à lettres d'un enfant : il écrit sur papier, on lui répond par e-mail.

Quand une lettre arrive, le bouton bleu s'allume. L'enfant appuie, l'écran s'éclaire et il
lit. Pour écrire, il glisse sa feuille dans la fente, appuie sur le bouton vert et touche le
visage de la personne : sa lettre part, en couleur. Puis l'écran s'éteint.

Pas de clavier, pas de navigateur, pas d'autre usage possible. Les correspondants sont un
carnet fermé, écrit par les parents.

## Essayer sur un PC, sans matériel

```bash
pip install -e '.[ecran]'
faxme boite --demo                      # L : bouton bleu, E : bouton vert, souris : le doigt
faxme boite --demo --photo dessin.jpg   # avec un vrai dessin
```

Rien n'est envoyé en mode démo.

## Documentation

- **[docs/BOITE.md](docs/BOITE.md)** — la boîte : interface, câblage, découpe, mise en route.
- **[CONCEPT.md](CONCEPT.md)** — le projet : principes, arbitrages techniques et leurs
  raisons, protocole réseau, tableau de bord lumineux, matériel, budget, feuille de
  route, modes de panne.
- **[docs/PHASE0.md](docs/PHASE0.md)** — l'ancienne version avec imprimante thermique.
- **[docs/PHASE1.md](docs/PHASE1.md)** — la passerelle e-mail : la boîte Gmail, le
  carnet fermé, ce qu'on dit aux grands-parents, le service du Pi.
