---
name: devis-june
description: Rédige, met en forme, teste et met en ligne les devis interactifs de June Content Studio (page web au design June × logo du client, formules à choisir, totaux HT/TVA/TTC, moodboard, exemples de réels à cocher, bon pour accord par mail, RIB et acompte). À utiliser dès que June parle de devis, de chiffrage, de tarif à envoyer, de « faire une offre » ou de « préparer les prix » pour un client ou prospect (hôtel, boutique, restaurant, hébergement…), même si elle ne dit pas le mot « devis », et aussi pour modifier un devis existant (prix, formules, idées de réels, coordonnées). Pas pour une facture ni pour une proposition commerciale de présentation des services.
---

# Devis June Content Studio

Ce skill produit un **devis en ligne** au format de celui du White Shop (`devis-white-shop/`, validé par June le 10/12/2026) : même design, même ton, mêmes blocs. Tout ce qui change d'un client à l'autre tient dans **un fichier JSON** ; le script fabrique la page à partir du modèle. On ne retouche donc jamais le HTML à la main : ça évite de casser le design ou de faire une faute dans un prix ou dans l'IBAN.

June n'est pas développeuse : explique-lui ce que tu fais en mots simples, pose **une question à la fois**, et propose avant de construire (règles de `CLAUDE.md`).

## Contenu du skill

- `assets/modele-devis.html` : le modèle (design, animations, formulaire, règlement).
- `assets/studio.json` : les infos fixes du studio (SAS Harmonie Group, SIRET, TVA, RIB Qonto, acompte 30 %, mail de réception). Les modifier seulement si June les change.
- `assets/exemple-white-shop.json` : un devis réel complet, à copier comme point de départ.
- `scripts/creer_devis.py` : vérifie le JSON, numérote, fabrique `devis-<slug>/index.html`, ajoute la route Vercel et affiche les totaux.
- `scripts/tester_devis.js` : teste la page (ordinateur et téléphone, chaque formule, formulaire simulé) et fait des captures.

## Déroulé

### 1. Rassembler les infos (une question à la fois)

Regarde d'abord ce qui existe déjà, pour ne pas redemander ce qu'on sait :
- `CLAUDE.md` (prix, offres, décisions) ;
- les réponses au questionnaire du client ;
- une proposition déjà en ligne (`proposition-*/`) ;
- un rapport dans `rapports/`.

Il te faut :
1. **Le client** : nom, adresse (pour la case « Pour »), logo s'il y en a un (fichier dans le dépôt ou image envoyée par June).
2. **Ce qu'il veut** : photos, réels, autre, et le sujet (collection, chambres, carte du restaurant…). Ça donne le sous-titre.
3. **Les formules** (1 à 3) : contenu et prix de chaque ligne. Si June hésite entre deux quantités, fais deux formules ; c'est ce qu'elle a fait pour le White Shop (4 ou 8 réels).
4. **Un cadeau éventuel** : une ligne « offerte » avec sa valeur barrée (ex. la vidéo de présentation pour le média @callmealpedhuez).
5. **Les exemples de réels** : les liens Instagram envoyés par June et sa petite explication pour chacun.
6. **Le moodboard** : les choix à proposer (intérieur, extérieur, mise en situation, photo produit…).

Si un élément manque et que June ne l'a pas, propose une valeur raisonnable et dis-le clairement, plutôt que de bloquer.

### 2. Vérifier les prix (rôle de mentor)

Avant d'écrire, vérifie la cohérence et dis franchement ce qui coince :
- **Avec ce que le client a déjà vu.** Une formule ne doit pas donner moins pour plus cher qu'une offre de la proposition. Exemple vécu : 600 € HT pour 20 photos + 8 réels contre « La saison » à 590 € HT pour 30 photos + 8 réels. June est alors passée à 550 €.
- **Avec le temps de travail.** Repère : le diagnostic de `CLAUDE.md` estime le pack 590 € trop bas (~20 €/h). Signale-le, mais c'est June qui décide.
- **Une même séance photo coûte le même prix dans toutes les formules** : seules les quantités qui changent font varier le total.

Les prix que tu proposes sont des propositions : dis-le, et fais valider le montant final par June avant la mise en ligne.

### 3. Écrire le JSON

Copie `assets/exemple-white-shop.json` vers `devis/<slug>.json` dans le dépôt (gardé avec l'historique) et adapte-le. Les champs :

| Champ | Rôle |
|---|---|
| `slug` | court, sans accent (ex. `hotel-les-grandes-rousses`) ; donne le dossier `devis-<slug>/` |
| `numero` | à laisser vide : le script prend le suivant (JCS-2026-002…) et l'écrit dans le JSON, pour que les modifications suivantes gardent le même numéro |
| `date` | à laisser vide pour aujourd'hui (format JJ/MM/AAAA) |
| `route` | lien court ; par défaut `/devis-<slug>` |
| `client.nom`, `client.adresse` | case « Pour » ; l'adresse est une liste de lignes |
| `logo`, `logo_rond` | chemin depuis la racine du dépôt ; `logo_rond: true` découpe un rond, `false` si le logo est déjà rond. Sans logo, le nom s'affiche dans une pastille. |
| `lien_proposition` | ex. `/proposition` si une proposition est en ligne, sinon à retirer |
| `sous_titre` | une phrase : ce qu'on va mettre en valeur, pour qui |
| `intro_formules` | ce qui distingue les formules |
| `options[]` | `titre`, `bouton` (texte court du sélecteur), `pour` (résumé : « 20 photos + 4 réels »), `resume` (à droite du titre), `lignes[]` |
| `lignes[]` | `d` description, `s` détail, `q` quantité, `p` prix HT ; `inclus: true` (affiche « Inclus ») ou `offert: true` (valeur barrée, 0 €) |
| `option_par_defaut` | numéro de la formule affichée à l'ouverture |
| `moodboard[]` | les choix à cocher ; liste vide = section masquée |
| `idees[]` | `p` explication courte, `ref` code du réel Instagram (`instagram.com/reel/<ref>/`) ou `url` complète ; liste vide = section masquée |
| `intro_idees`, `conditions`, `validation`, `merci`, `intro_moodboard` | facultatifs ; sinon les textes par défaut de `studio.json` |

### 4. Rédaction : le ton et les choix de June

Ce sont des retours que June a donnés sur le devis du White Shop. Respecte-les, ils reflètent sa façon de vendre :

- **Sa voix** : proche, simple, au « vous », phrases courtes, comme si elle parlait au client. Pas de jargon marketing ni de superlatifs.
- **Pas de détails qui font « écrit par une IA »** : pas de petits titres en majuscules espacées, pas d'étiquettes techniques, pas de tirets cadratins en cascade. Les titres de section du modèle suffisent.
- **Pas de rythme de publication imposé.** On vend des quantités (« 4 réels », « 8 réels »). Le rythme n'apparaît qu'en exemple dans l'intro : « à publier au rythme qui vous convient. Par exemple, 4 réels couvrent un mois à un réel par semaine… ».
- **Le planning de publication n'est pas inclus par défaut** : ne l'ajoute que si June le demande.
- **Exemples de réels** : la page les affiche « Exemple 1, Exemple 2… », sans titre. Écris seulement la petite explication de June, reformulée proprement mais fidèlement (ex. « Vidéo avec tous les sacs dans la main. »). Une carte par lien, jamais « référence 1 / référence 2 ». Si June ne donne pas d'explication pour un lien, écris « Exemple de vidéo. » plutôt que d'inventer. Sans lien de June, pas d'exemple : laisse `idees` vide (la section se masque) et propose-lui d'en envoyer. N'invente pas d'idées sans lien : les cartes auraient un bouton « Voir l'exemple » qui ne mène nulle part.
- **Le cadeau** porte un nom concret qui dit à quoi il sert (« Vidéo de présentation · pour le média @callmealpedhuez »), pas « Vidéo bonus ».
- **Les noms propres** se recopient exactement comme June les écrit (société : **Harmonie Group**, pas « Harmony »). Dans le doute, demande.

### 5. Fabriquer, tester, regarder

```bash
python3 .claude/skills/devis-june/scripts/creer_devis.py devis/<slug>.json --repo /home/user/JUNE
node .claude/skills/devis-june/scripts/tester_devis.js devis-<slug>/index.html <dossier-captures-du-scratchpad>
```

- Le script refuse un JSON incomplet (prix manquant, ligne à la fois incluse et offerte…) : corrige et relance.
- Le test doit finir par « Aucune erreur JS » et « formulaire : envoyé (simulé) ». Vérifie que les totaux affichés sont les mêmes que ceux annoncés par `creer_devis.py`.
- **Regarde les captures** (`ordi-haut.png`, `tel-ideas.png`, `ordi-reglement.png`…) avant de les montrer : un texte trop long, un logo mal découpé ou une section vide se voient tout de suite.
- Sur les captures « complet », les sections apparaissent au défilement : une zone vide en bas est normale.

### 6. Mettre en ligne

Vercel publie la branche `claude/github-context-file-p2663f`. June a autorisé l'envoi des pages client sur cette branche.
1. Ajoute au journal de `CLAUDE.md` (section 13) une ligne datée : client, lien, formules et prix, ce qui reste à valider.
2. Commit sur la branche de travail de la session, puis envoie sur la branche Vercel :
   `git push origin <branche-de-travail>` puis `git push origin HEAD:claude/github-context-file-p2663f`.
3. Le lien est `https://june-six-sandy.vercel.app<route>` (d'autres domaines sont possibles si June en a ajouté dans Vercel). La mise à jour prend environ une minute, et l'environnement ne peut pas ouvrir vercel.app : dis-le à June et demande-lui de vérifier sur son téléphone.

### 7. Compte rendu à June

Court et simple :
- le lien ;
- un petit tableau des formules avec HT, TTC, acompte et solde ;
- une capture ;
- ce que tu as interprété (à confirmer) ;
- **une seule question** pour la suite.

Rappelle-lui que le mail « ✅ Devis … validé » peut arriver dans ses spams.

## Modifier un devis existant

Si le devis a été fait avec ce skill, modifie son JSON dans `devis/` et relance `creer_devis.py` : le numéro et la date restent ceux du JSON. Le devis du White Shop (`devis-white-shop/`) a été fait à la main avant le skill. Pour le reprendre, pars de `assets/exemple-white-shop.json` en mettant `"slug": "white-shop"` et `"route": "/devis"` : il est identique et le script réécrit la même page.

Ne change pas le numéro d'un devis déjà envoyé au client. Si le contenu change beaucoup après l'envoi, crée un nouveau numéro et dis-le à June.

## Ce que le skill ne fait pas

- **Les factures** : c'est la tâche 5 du backlog, un autre document avec ses propres mentions.
- **Le conseil juridique ou fiscal** : TVA, mentions obligatoires, structure qui facture. June a confirmé le 10/12/2026 que la SAS Harmonie Group facture avec une TVA à 20 %. Pour tout autre doute, renvoie-la vers son comptable.
