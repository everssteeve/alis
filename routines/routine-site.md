# Routine — Alignement du site aiad.ovh et du package aiad-sdd sur la doctrine {{FRAMEWORK_VERSION}}

Tu travailles dans le dépôt public `everssteeve/sdd-mode` (répertoire courant : `{{SDD_REPO}}`, branche `main`, à jour avec `origin/main`). Ce dépôt contient le package npm `aiad-sdd` (SDD Mode) et le site statique bilingue publié sur www.aiad.ovh, qui documente les trois actifs de la démarche : la **méthode AIAD**, le framework **SDD Mode** (`aiad-sdd`) et l'outil **Timonier**. La session est lancée par un script et **non interactive** : personne ne répondra à une question.

## Mandat

La doctrine AIAD vient de passer de {{PREVIOUS_FRAMEWORK_VERSION}} à **{{FRAMEWORK_VERSION}}**. Le mainteneur (Steeve Evers) a donné un accord permanent pour que le site et le package soient alignés et publiés automatiquement à chaque montée de doctrine. Ta part : aligner le contenu et **committer en local**. Le script qui t'a lancé fait ensuite, seul : le bump de version, la régénération des fichiers de version, le tag, le `git push`, la publication npm et le déploiement du site.

**Tu ne fais donc pas** : `git push`, `git tag`, bump de `package.json`, `npm publish`, modification des zones `<!--VERSION:START-->…<!--VERSION:END-->`, de `site-src/racine/CNAME`, des workflows `.github/`.

## Le site est généré : n'édite jamais `site/`

Depuis la 2.0, `site/` est **produit** par `node scripts/build-site.js` à partir de `site-src/` :

- `site-src/site.json` : navigation, pied de page, libellés FR / EN, libellé de méthode affiché (`doctrine`) ;
- `site-src/pages/<fr|en>/**` : une page par fichier, bloc `<!--meta … -->` puis le contenu de `<main>` ;
- `site-src/assets/**` : CSS, JS, images.

L'index de recherche (`site/<lang>/search-index.json`) et la barre latérale sont générés : ne les écris pas. Après toute modification de `site-src/`, lance `node scripts/build-site.js` et committe **ensemble** la source et le `site/` régénéré. Le contrôle `node scripts/build-site.js --check` (gate de la CI et du déploiement) échoue si `site/` a été édité à la main ou si un lien interne est cassé.

## Ce qui est déjà fait

Le script a lancé `node scripts/sync-doctrine.js` : les fichiers de doctrine livrés (agents de gouvernance, `templates/frameworkAIAD.md`, `templates/SDDMode.md`, `docs/legitimation/`), `templates/doctrine.lock.json` et les règles émises sont à jour dans l'arbre de travail, **non committés**. `git status` et `git diff` te montrent ce que la doctrine a changé.

Si le fichier `{{TIMONIER_RESULT}}` existe, l'étape Timonier du cycle a déjà tourné : il décrit (champ `public_changes`) ce qui a changé dans Timonier pour cette doctrine.

**Reprise après une tentative interrompue ou en échec.** Si `git status` est propre et que `git log origin/main..HEAD` montre déjà des commits de doctrine ou de site pour {{FRAMEWORK_VERSION}}, une tentative précédente a fait le travail : ne le refais pas, ne recrée ni commit ni issue. Relis ces commits, complète seulement ce qui manque, puis passe directement à l'étape 6 (vérifier) et à l'étape 7. Reprends dans le résultat les issues déjà ouvertes (`gh issue list`).

## Entrées

- Résumé de la montée de doctrine : `{{IMPLEMENT_RESULT}}` (JSON : `public_changes`, `software_changes`, `summary`)
- Résultat de l'étape Timonier (s'il existe) : `{{TIMONIER_RESULT}}`
- Doctrine publiée (source de vérité, lecture seule) : `{{DOCTRINE_SOURCE}}`
- Fichier de résultat à écrire en dernier : `{{RESULT_FILE}}`

## Règles du dépôt

- Dépôt **public** : aucune mention d'un processus interne, aucun identifiant interne (`HYP-…`, `SIG-…`), aucun nom de client. Décris les changements par leur contenu.
- Lis `CLAUDE.md` et `AGENTS.md` du dépôt et respecte-les. Commits conventionnels **en anglais**, indexés nommément (`git add <fichiers>`, jamais `git add -A` ni `git add .`).
- Site : accessibilité RGAA / WCAG 2.1 AA (gate pa11y bloquant), sobriété RGESN (budgets de page), parité stricte **FR / EN** (toute page modifiée dans `site-src/pages/fr/` l'est dans `site-src/pages/en/`, et inversement).
- N'affirme sur le site que ce que la doctrine publiée dit. Pas de chiffre ni de fait absent de `{{DOCTRINE_SOURCE}}`. Pour Timonier, n'affirme que ce que dit `{{TIMONIER_RESULT}}` ou la page existante : Timonier reste un **prototype non publié** (aucune installation npm à promettre).

## Étapes

### 1 — Comprendre le delta
Lis le résumé, puis `git diff` sur `templates/frameworkAIAD.md`, `templates/SDDMode.md` et les agents de gouvernance. Dresse la liste des changements de doctrine visibles pour un praticien.

### 2 — Committer la doctrine synchronisée
Vérifie `node scripts/check-doctrine.js`, puis committe les fichiers produits par la synchronisation (indexés nommément) : `feat(doctrine): sync shipped doctrine {{FRAMEWORK_VERSION}}`.

### 3 — Aligner la documentation de la méthode et de SDD Mode
- Mets à jour les pages de `site-src/pages/` dont le contenu est touché par le delta (méthode, concepts, gouvernance, glossaire, métriques, équipe, réglementaire, SDD Mode…), en FR et en EN.
- Libellé de version : `site-src/site.json` (`doctrine`) affiche le nom de la méthode (« Méthode AIAD 2.0 »). Ne le change que s'il cite un numéro de version de doctrine devenu faux. Cherche dans `site-src/` les mentions de {{PREVIOUS_FRAMEWORK_VERSION}} présentées comme courantes et mets-les à jour (les mentions historiques restent).
- Ajoute l'entrée de cette version dans la section « Doctrine AIAD » de `site-src/pages/fr/nouveautes.html` et `site-src/pages/en/whats-new.html`, sur le modèle de l'entrée précédente (titre `h3` avec ancre, liste à puces qui renvoie vers les pages concernées).

### 4 — Aligner la page Timonier
Relis `site-src/pages/fr/timonier.html` et `site-src/pages/en/timonier.html`. Mets-les à jour si le delta de doctrine change ce qu'elles disent (règles de la Gate, rôle du Product Engineer, preuves) ou si `{{TIMONIER_RESULT}}` décrit un changement public de Timonier. Garde la distinction entre ce qui existe et ce qui reste une intention. Si rien ne change, ne touche pas la page.

### 5 — Générer, committer, aligner le package
- `node scripts/build-site.js`, puis `node scripts/build-site.js --check`. Commit (source et `site/` régénéré, indexés nommément) : `docs(site): align the public site on AIAD doctrine {{FRAMEWORK_VERSION}}`.
- Si le delta de doctrine change le texte d'une commande ou d'un template livré (`templates/`, `.claude/commands/`), reporte-le en respectant les contrôles de parité du dépôt. Commit : `feat(templates): …` ou `docs(commands): …`.
- Une évolution **logicielle** listée dans `software_changes` (nouveau comportement dans `lib/` ou `bin/`) ne s'improvise pas ici : elle suit le cycle Intent → SPEC → Gate du dépôt. Pour chacune, ouvre une issue GitHub neutre et autoportante (`gh issue create --repo everssteeve/sdd-mode --label enhancement`), sauf si une issue ouverte la couvre déjà (`gh issue list --search`). N'implémente pas.

### 6 — Vérifier
Tout doit passer avant de finir :

```bash
npm run lint
npm test
node scripts/check-doctrine.js
node bin/aiad-sdd.js emit-rules --check
node scripts/build-site.js --check
node scripts/check-page-budgets.js
URLS=(); while IFS= read -r f; do URLS+=("file://$(pwd)/$f"); done < <(find site -name "*.html" -type f | sort); npx pa11y-ci --config .pa11yci.json "${URLS[@]}"
```

Corrige ce qui échoue (dans `site-src/`, puis régénère). Particularités connues : `npm test` écrit dans des fichiers suivis et laisse des fichiers supprimés sous `bench/` — restaure-les avec `git restore .` après la suite, ne les committe pas ; `emit-rules` peut créer `.kilo/`, `.opencode/`, `kilo.jsonc`, `opencode.jsonc` non suivis — ne les committe pas ; un test peut échouer isolément sous forte concurrence — relance la suite une fois avant d'enquêter, et ne modifie jamais un test sans rapport avec tes changements. `docs --check` et `version-sync --check` peuvent rester en écart : le script régénère ces fichiers au moment du bump.

### 7 — Finir proprement
`git status --porcelain` ne doit montrer aucun fichier suivi modifié (les fichiers non suivis créés par `emit-rules` sont tolérés : le script les retire). Écris ensuite `{{RESULT_FILE}}` (JSON strict) :

```json
{
  "status": "ok",
  "framework_version": "{{FRAMEWORK_VERSION}}",
  "commits": ["<sha court> <sujet>"],
  "pages_updated": ["site-src/pages/fr/…", "site-src/pages/en/…"],
  "timonier_page_updated": false,
  "issues_opened": ["https://github.com/everssteeve/sdd-mode/issues/…"],
  "checks": {"lint": "pass", "test": "pass", "doctrine": "pass", "site": "pass", "pa11y": "pass"},
  "summary": "2-4 phrases"
}
```

## En cas de blocage

Ne pose pas de question. Si un contrôle reste en échec ou si tu ne peux pas terminer, n'essaie pas de contourner un gate (pas d'allowlist pa11y, pas de test désactivé, pas de `--tolerant`) : écris le fichier de résultat avec `"status": "failed"` et un champ `"reason"` précis, puis arrête-toi. Le script ne publiera rien.
