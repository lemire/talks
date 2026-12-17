---
marp: true
theme: default
lang: fr
title: Programmer à l’ère de l’IA
description: "La pratique de la programmation s’est transformée en quelques mois. À partir d’exigences de haut niveau, les systèmes d’IA agentique peuvent désormais concevoir une application, écrire le code, le tester et le déployer. Plusieurs développeurs chevronnés ne tapent presque plus de code à la main, et des bibliothèques matures, déjà très optimisées, sont devenues de 2 à 5 fois plus rapides en un seul été. Cet exposé fait le point sur ce que ces systèmes savent faire et sur leur fonctionnement : boucle d’inférence, outils, apprentissage par renforcement. Nous verrons aussi leurs limites, car leurs compétences sont inégales : surhumaines pour certaines tâches, faibles pour l’autocritique, le raisonnement spatial et la mémoire à long terme. Quand le code ne coûte presque plus rien, on en produit davantage, et c’est l’attention humaine qui devient la ressource rare. Nous terminerons par des pratiques émergentes : les tests éphémères, un petit noyau stable entouré de couches qui évoluent vite, et le logiciel sur mesure pour quelques utilisateurs."
paginate: true
footer: ""
inlineSVG: true
math: mathjax
---

<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600;9..144,700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
  --paper:      #faf8f4;
  --ink:        #1c1c28;
  --muted:      #5c5c6b;
  --accent:     #9a2b2b;
  --accent-soft:#c45c52;
  --rule:       #e4ded3;
  --code-bg:    #f3efe7;
  --serif: "Fraunces", "Iowan Old Style", "Palatino", Georgia, serif;
  --sans:  "Inter", -apple-system, "Helvetica Neue", Arial, sans-serif;
  --mono:  "JetBrains Mono", "SF Mono", Menlo, monospace;
}

/* ---------- base ---------- */
section {
  position: relative;
  background: var(--paper);
  color: var(--ink);
  font-family: var(--sans);
  font-size: 28px;
  line-height: 1.5;
  letter-spacing: .005em;
  padding: 70px 80px 64px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

/* hairline letterhead rule along the top of content slides */
section:not(.lead) {
  border-top: 3px solid var(--accent);
}

/* ---------- headings ---------- */
h1, h2, h3 {
  font-family: var(--serif);
  font-weight: 600;
  color: var(--ink);
  letter-spacing: -.01em;
  margin: 0 0 .5em;
}
section:not(.lead) h1 {
  font-size: 1.85em;
  line-height: 1.12;
}
section:not(.lead) h1::after {
  content: "";
  display: block;
  width: 2.2em;
  height: 3px;
  margin-top: .32em;
  background: var(--accent);
  border-radius: 3px;
}
section:not(.lead) h2 {
  font-size: 1.25em;
  font-weight: 500;
  font-style: italic;
  color: var(--accent);
}

/* ---------- lists ---------- */
ul, ol { margin: .3em 0; padding-left: 1.1em; }
li { margin: .42em 0; padding-left: .3em; }
ul > li::marker { color: var(--accent); content: "▪  "; }
ol > li::marker { color: var(--accent); font-weight: 600; }

strong { color: var(--accent); font-weight: 600; }
a { color: var(--accent); text-decoration: none; border-bottom: 1px solid var(--rule); }

/* ---------- tables (editorial: hairlines only, no grid, no zebra) ---------- */
section table {
  border: none;
  border-collapse: collapse;
  margin: .4em auto;
  font-size: .92em;
  width: auto;
}
section table tr,
section table tbody tr:nth-child(2n) { background: transparent !important; }
section table th,
section table td {
  border: none !important;
  background: transparent !important;
  padding: .55em 1.1em;
}
section table thead th {
  font-family: var(--sans);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: .06em;
  font-size: .8em;
  color: var(--muted);
  border-bottom: 2px solid var(--ink) !important;
  text-align: left;
}
section table tbody td { border-bottom: 1px solid var(--rule) !important; }
section table tbody tr:last-child td { border-bottom: 2px solid var(--ink) !important; }

/* ---------- blockquotes ---------- */
blockquote {
  border: none;
  margin: 0;
  padding: 0 0 0 .1em;
  font-family: var(--serif);
  font-style: italic;
  font-weight: 400;
  font-size: 1.28em;
  line-height: 1.5;
  color: var(--ink);
  position: relative;
  max-width: 26em;
}
blockquote::before {
  content: "\201C";
  position: absolute;
  left: -.42em;
  top: -.36em;
  font-size: 3em;
  line-height: 1;
  color: var(--accent);
  opacity: .22;
}
blockquote p { margin: .3em 0; }

/* ---------- code ---------- */
code { font-family: var(--mono); }
:not(pre) > code {
  background: var(--code-bg);
  color: var(--accent);
  padding: .1em .4em;
  border-radius: 5px;
  font-size: .85em;
}
pre {
  background: var(--code-bg);
  border: 1px solid var(--rule);
  border-radius: 12px;
  padding: .9em 1.15em;
  font-size: .74em;
  line-height: 1.55;
  box-shadow: 0 8px 24px rgba(28, 28, 40, .07);
}
pre code { color: var(--ink); background: none; }
/* larger code for short command/prompt slides */
section.prompt pre { font-size: 1.02em; line-height: 1.6; }

/* ---------- figures (exclude inline emoji) ---------- */
section img:not(.emoji),
section video {
  display: block;
  margin: 0 auto;
  max-height: 80%;
  max-width: 92%;
  border-radius: 12px;
  box-shadow: 0 14px 38px rgba(28, 28, 40, .14);
}
section img.emoji {
  box-shadow: none;
  border-radius: 0;
}
section video {
  max-height: 68%;
  max-width: 80%;
}

/* ---------- footer & pagination ---------- */
footer {
  font-family: var(--sans);
  font-size: 15px;
  letter-spacing: .04em;
  color: var(--muted);
  opacity: .9;
}
section::after {
  font-family: var(--sans);
  font-size: 18px;
  font-weight: 500;
  color: var(--muted);
  right: 24px;
  bottom: 18px;
  padding: 2px 10px;
  border-radius: 999px;
  background: rgba(250, 248, 244, .85);
}

/* ---------- lead (title / closing / section dividers) ---------- */
section.lead {
  align-items: center;
  text-align: center;
  background:
    radial-gradient(1200px 600px at 50% -10%, rgba(154, 43, 43, .06), rgba(250, 248, 244, 0) 70%),
    var(--paper);
}
section.lead h1, section.lead h2 {
  font-family: var(--serif);
  font-weight: 600;
  font-size: 2.6em;
  line-height: 1.08;
  letter-spacing: -.015em;
  margin-bottom: .15em;
}
section.lead h2::after {
  content: "";
  display: block;
  width: 3.2em;
  height: 3px;
  margin: .45em auto .1em;
  background: var(--accent);
  border-radius: 3px;
}
section.lead p { font-size: .92em; color: var(--muted); margin: .25em 0; }
section.lead strong { color: var(--ink); }
section.lead a { border-bottom: none; }
section.lead footer { display: none; }

/* chart slides: pack title, figure, and caption from the top */
section.chart {
  justify-content: flex-start;
}
section.chart h1 {
  margin-bottom: .15em;
}
section.chart img:not(.emoji) {
  max-height: 390px;
  max-width: 100%;
  margin: .1em auto .05em;
  box-shadow: none;
  border-radius: 0;
}
section.diagram {
  justify-content: flex-start;
}
section.diagram img:not(.emoji) {
  max-height: 500px;
  width: auto;
  max-width: 100%;
  margin-top: .2em;
  box-shadow: none;
  border-radius: 0;
  background: transparent;
}
section.compact {
  justify-content: flex-start;
}
section.compact table {
  font-size: .78em;
  margin: .25em auto;
}
section.compact table th,
section.compact table td {
  padding: .32em .65em;
}

/* figures pleine page avec titre */
section.figure {
  justify-content: flex-start;
  padding: 36px 60px 40px;
}
section.figure h1 { font-size: 1.4em; margin-bottom: .2em; }
section.figure img:not(.emoji) {
  max-height: 535px;
  max-width: 100%;
  box-shadow: none;
  border-radius: 0;
}
section.figure p { margin: .2em 0; }
section.dense { font-size: 23px; padding-top: 40px; padding-bottom: 40px; }
</style>

<!-- _class: lead -->
<!-- _paginate: false -->

## Programmer à l'ère de l'IA

**Daniel Lemire**, professeur
Université du Québec (TÉLUQ)
Montréal :canada:

LATECE, 2027

blogue : https://lemire.me

X : [@lemire](https://x.com/lemire) · GitHub : [github.com/lemire](https://github.com/lemire/)

---

# Science normale et science révolutionnaire

Thomas Kuhn, *La structure des révolutions scientifiques* (1962)

- **Science normale** : résoudre des énigmes dans un paradigme accepté. Mêmes outils, mêmes méthodes, même idée de ce qu'est une bonne réponse.
- **Science révolutionnaire** : les anomalies s'accumulent, l'ancien paradigme se fissure, un nouveau le remplace.
- Après une révolution, les anciens experts ne sont pas toujours les meilleurs guides.

**La programmation vit-elle une période de science normale ou une révolution ?**

---

# D'où je parle

- Auteur de bibliothèques de haute performance intégrées aux principaux navigateurs, environnements d'exécution et bibliothèques standards : **simdutf**, **fast_float**, **simdjson**, **Roaring Bitmaps**.
- Parmi les 2 % des scientifiques les plus cités au monde (Stanford/Elsevier), plus de 100 articles évalués par les pairs.
- Parmi les 1000 développeurs les plus suivis sur GitHub.
- **Et : depuis plus d'un an, je ne tape plus l'essentiel de mon code à la main.**

---

<!-- _class: lead -->

## Préface

## Retour aux années 1990

---

# La singularité

> Je crois que la création d'une intelligence supérieure à l'intelligence humaine surviendra au cours des trente prochaines années. (Je serai surpris si cet événement se produit avant 2005 ou après 2030.)

Vernor Vinge, 1993 (traduction libre)

---

<!-- _class: lead -->

## Où en sommes-nous vraiment ?

---

# Un monde de calcul

> Le logiciel dévore le monde.

Marc Andreessen, 2011

---

# Un monde d'IA

> Le logiciel dévore le monde, mais l'IA va dévorer le logiciel.

Jensen Huang (Nvidia)

---

<!-- _class: figure -->

# Quelle part de votre code est tapée à la main, sans IA ?

![](screenshot_20261020.png)

---

# SWE-bench Verified

- De vrais tickets GitHub, tirés de vrais projets Python à code source ouvert.
- Le modèle reçoit le dépôt et le texte du ticket, rien d'autre.
- Réussite = les **tests cachés** du projet passent ensuite.
- 500 tâches, dont la faisabilité a été validée par des humains.

---

<!-- _class: figure -->

# SWE-bench Verified : le meilleur modèle disponible

![](sota_frontier.png)

---

# Terminal-Bench 4

- L'agent reçoit un **vrai terminal** dans un conteneur isolé.
- Tâches : compiler, configurer, déboguer, migrer, entraîner... tout ce que le shell permet.
- Réussite = des tests automatisés vérifient l'état final de la machine.
- 66 tâches difficiles, jusqu'à 8 heures chacune (version 4.0, août 2026).
- Version 4.1 (novembre 2026) : mêmes tâches, vérificateurs renforcés.

**Des experts humains ont obtenu environ 50 % à Terminal-Bench 2.0.**
**Il n'y a pas de référence humaine pour la version 4.**

---

![bg contain](terminal_bench.png)

---

# Artificial Analysis

- Indice d’intelligence (v5.0.2, de 0 à 100) : neuf évaluations, quatre volets de poids égal.
- **Programmation** (FrontierCode, Terminal-Bench 4.1), travail de bureau, sciences, connaissances générales.
- Tous les modèles sont évalués par un tiers, avec le même protocole.

---

![bg contain](aa_index.png)

---

![bg right:60% contain](stripe.png)

> Le 1er janvier a marqué le début de la singularité.

— Stripe, 19 août 2026

---

![bg right:40% contain](andreesen.png)

> On parle souvent de ce concept appelé AGI, pour intelligence artificielle générale, c'est-à-dire une IA aussi intelligente qu'une personne. Je pense en réalité que nous avons franchi ce seuil il y a environ trois mois.

— Marc Andreessen, 19 mai 2026

---

# Un été d'optimisation par l'IA

- Six bibliothèques matures à code source ouvert : roaring, CRoaring, ada, fast_float, simdjson, simdutf.
- Intégrées à GCC, Chromium, Node.js... utilisées par des millions de personnes.

---

![bg contain](summer_timeline.png)

---

<!-- _class: lead -->

## Allons-nous tous perdre notre emploi ?

---

<!-- _class: figure -->

# Taux de chômage : États-Unis et Canada

![](U6BRG.png)

---

<!-- _class: figure -->

# Offres d'emploi en développement logiciel (États-Unis)

![](software_dev_postings.svg)

---

# Le paradoxe de Jevons

- 1865 : William Stanley Jevons, *The Coal Question*.
- Les machines à vapeur de James Watt brûlaient beaucoup moins de charbon par unité de travail...
- ...et la consommation de charbon britannique a **augmenté**.

**Quand une ressource coûte moins cher à utiliser, on en utilise beaucoup plus.**

- Les jetons coûtent moins cher : nous en consommons beaucoup plus.
- Le code coûte moins cher : nous en écrivons beaucoup plus, et il faut le réviser, le tester, l'héberger et l'entretenir.

---

<!-- _class: lead -->

## Comment ça marche ?

---

<!-- _class: diagram -->

# Comment fonctionne un LLM

![](llm_pipeline.svg)

---

![bg contain](open_weights.png)

---

<!-- _class: figure -->

# Le prix de la mémoire vive : retour en 2007

![](grok-weights.png)

---

<!-- _class: figure -->

# Le prix des jetons s'effondre

![](4dVwN.png)

---

# Cercle vertueux

- L'IA nous aide à construire des logiciels meilleurs et plus rapides.
- Des logiciels meilleurs et plus rapides nous aident à construire une meilleure IA.

---

# Comment un modèle de langue peut-il écrire un logiciel ?

- J'écris une requête d'environ 80 caractères.
- Je reçois un programme complet de 100 000 lignes.
- Ce n'est pas si simple : beaucoup plus d'information entre en jeu.

---

<!-- _class: diagram -->

# La boucle d'inférence

![](inference_loop.svg)

---

<!-- _class: diagram -->

# L'apprentissage par renforcement

![](rl_loop.svg)

---

<!-- _class: figure -->

# Des compétences en dents de scie

![](HTyCNdbX0AAEu9V.jpeg)

---

<!-- _class: diagram -->

# Dents de scie : la métacognition

![](jagged_metacognition.svg)

---

<!-- _class: diagram -->

# Dents de scie : l'habileté sensorimotrice

![](jagged_sensorimotor.svg)

---

# Le paradoxe de Moravec

> Il est relativement facile d'amener les ordinateurs au niveau d'un adulte dans les tests d'intelligence ou au jeu de dames, et difficile ou impossible de leur donner les habiletés d'un enfant d'un an en matière de perception et de mobilité.

Hans Moravec, *Mind Children*, 1988 (traduction libre)

---

<!-- _class: diagram -->

# Dents de scie : le raisonnement visuospatial

![](jagged_spatial.svg)

---

<!-- _class: diagram -->

# Dents de scie : la mémoire à long terme

![](jagged_memory.svg)

---

<!-- _class: lead -->

## L'attention humaine est limitée

---

![bg contain](llm_writing.png)

---

<!-- _class: figure -->

# Articles déposés sur arXiv chaque mois

![](arxiv_monthly.png)

---

# arXiv limite les dépôts à deux par mois

- 1er octobre 2026 : **deux dépôts par personne par mois.**
- Septembre 2026 : plus de 40 000 articles, contre environ 20 000 deux ans plus tôt.
- Le volume double en deux ans. La modération repose sur des bénévoles.
- Google n'accepte plus de nouveaux signalements de bogues dans son programme de primes pour le code source ouvert : l'afflux était ingérable.

<small>lemire.me/blog/2026/10/04/arxiv-capped-submissions-at-two-a-month/</small>

---

<!-- _class: figure -->

# L'activité mensuelle sur GitHub explose

![](github-outage.png)

---

<!-- _class: figure -->

# Un bogue signalé 3 jours après la publication : que faire ?

![](bugpoll.png)

---

<!-- _class: lead -->

## Idées émergentes

---

# Idée émergente : les tests éphémères

1. Construire un composant (à la main ou avec un agent).
2. Demander à un agent de construire **un logiciel jetable par-dessus** : une application, une autre couche.
3. Lui faire tester ce qu'il a construit.
4. Juger la fondation selon le fonctionnement des couches supérieures. Puis les jeter.

<small>lemire.me/blog/2026/10/05/ephemeral-testing/</small>

---

<!-- _class: dense -->

![bg right:42% contain](layered_model.svg)

# Idée émergente : un modèle en couches

- Garder un **petit noyau** qui change lentement et délibérément.
- Pour le noyau, on lit le code. On exige des tests. Pas de *vibe coding*.
- **Tout le reste peut évoluer vite.** Il y aura des bogues, mais l'IA les corrige rapidement.
- **Le noyau ne peut pas dépendre des couches externes.**

<small>lemire.me/blog/2026/09/05/ai-programming-a-layered-model/</small>

---

# Idée émergente : le clonage par l'IA

- WordCraft → Microsoft Word  https://getartcraft.com/apps/wordcraft
- GridCraft → Microsoft Excel https://getartcraft.com/apps/gridcraft
- DeckCraft → Microsoft PowerPoint https://getartcraft.com/apps/deckcraft
- PhotoCraft → Photoshop https://getartcraft.com/apps/photocraft
- VectorCraft → Illustrator https://getartcraft.com/apps/vectorcraft

---

## Défi d'affaires

- Dès que votre application est publique, on peut la cloner.
- Le sens du droit d'auteur a changé. Pensez à la mode, à la cuisine.

---

# Idée émergente : le logiciel sur mesure à bas prix

1. Créer son propre logiciel de montage vidéo https://github.com/lemire/lemirecut
2. Sa propre application de soirée électorale https://lemire.me/montmorency2026/

---

## Occasion d'affaires

- Aider les gens à déployer des logiciels adaptés à leurs besoins, même pour 3 utilisateurs.
- Construire des applications jetables, à courte durée de vie : p. ex. une application pour un seul événement.

---

# Idée émergente : un système d'exploitation pensé pour l'IA

![bg right:55% contain](omarchy.png)

---

# En résumé

1. **C'est réel** : des bibliothèques matures de 2 à 5 fois plus rapides en un été.
2. **Du code moins cher, c'est plus de code** (Jevons), pas moins de travail.
3. **Les compétences sont en dents de scie** : surhumaines pour certaines tâches, faibles pour le doute, le toucher, l'espace et la mémoire.
4. **L'attention humaine est le goulot d'étranglement** : révision, modération, confiance.
5. **De nouvelles pratiques émergent** : tests éphémères, petit noyau stable, logiciel sur mesure pour quelques utilisateurs.

---

<!-- _class: lead -->

## Questions ?

**Daniel Lemire** — [lemire.me](https://lemire.me)

:canada:

merci à : @fromdevoid @birkenkrahe @gcomeaudotcom @JoyfulBadger @nabendu82 @MatRopert @dyaroshev @opdroid1234 @jrdi @Hassan_Abedi @NinadSachania @RonanTournier
