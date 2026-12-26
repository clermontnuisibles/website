# clermont-nuisibles.fr

Site de Clermont Nuisibles (Evan Penaranda), publié par GitHub Pages depuis le dossier `src` à chaque envoi sur la branche `main`.

## Modifier un texte

Ne modifiez pas les fichiers de `src` à la main : ils sont fabriqués. Les textes sont dans `contenu/`.

| Dossier ou fichier | Ce qu'il contient |
|---|---|
| `contenu/nuisibles/` | Une page par nuisible |
| `contenu/communes/` | Une page par commune |
| `contenu/pros/` | Pages professionnelles |
| `contenu/articles/` | Articles et conseils |
| `contenu/pages/` | Accueil, tarifs, contact, à propos, mentions légales |
| `contenu/site.json` | Téléphone, ordre des menus, communes, chiffres du baromètre |
| `contenu/avis.json` | Nombre d'avis Google et citations |
| `contenu/photos.json` | Photos et leurs descriptions |
| `src/style.css`, `src/site.js` | Apparence et comportements |

Après une modification :

```
python3 scripts/build.py
```

Dans `contenu/pages/accueil.md`, changez les mots mais gardez les neuf parties dans le même ordre : la page est construite à partir de cet ordre.

Puis envoyez `contenu/` et `src/` ensemble sur `main`. Le site est à jour une à deux minutes plus tard.

## Le ton

C'est Evan qui parle, à la première personne, comme au téléphone : phrases courtes, mots de tous les jours, et on part de ce que vit le client. Pas d'encadré résumé, pas de slogan. Rien d'inventé : ni chiffre, ni avis, ni photo. Jamais de nom ni d'adresse de client.

## Ajouter un article

Copiez un fichier de `contenu/articles/`, changez l'en-tête et le texte, puis relancez `build.py`. Le menu, le plan du site et `llms.txt` se mettent à jour seuls.

## Mettre à jour les avis Google

```
python3 scripts/maj_avis.py 81 5,0 81
```

Dans l'ordre : nombre d'avis, note, nombre d'avis à 5 étoiles.

## Revenir à l'ancienne version

La version d'avant la refonte du 26 décembre 2026 est conservée dans la branche `sauvegarde-avant-refonte`.
