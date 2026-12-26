# Routine — Maintenance de Timonier pour la doctrine {{FRAMEWORK_VERSION}}

Tu travailles dans le dépôt **public** `everssteeve/timonier` (répertoire courant : `{{TIMONIER_REPO}}`, branche `main`, à jour avec `origin/main`). Timonier est l'outil du Product Engineer de la démarche AIAD : une distribution d'OpenCode reliée au CLI `aiad-sdd` (SDD Mode). Règle d'architecture : **Timonier ne réimplémente aucune règle de la méthode**. Il demande des verdicts au CLI `aiad-sdd` et les affiche. La session est lancée par un script et **non interactive** : personne ne répondra à une question.

## Mandat

La doctrine AIAD vient de passer de {{PREVIOUS_FRAMEWORK_VERSION}} à **{{FRAMEWORK_VERSION}}**, et une nouvelle version d'`aiad-sdd` va être publiée avec elle. Le mainteneur (Steeve Evers) a mis Timonier dans les actifs maintenus à chaque cycle. Ta part : garder Timonier cohérent avec la doctrine et avec le CLI, **committer en local**, et décrire ce qui a changé. Le script qui t'a lancé fait ensuite, seul, le contrôle final (tests, essai réel) et le `git push`.

**Tu ne fais donc pas** : `git push`, `git tag`, `npm publish` (Timonier n'est pas publié sur npm, `"private": true` reste), modification de `LICENSE`, de `.github/`.

**Pas de code improvisé.** Tu peux mettre à jour les textes : `README.md`, `docs/`, les invites et libellés embarqués dans `templates/` et les messages affichés par `bin/` et `lib/`. Un changement de **comportement** (nouvelle commande, nouvelle vérification, portage vers une nouvelle API d'OpenCode, nouveau champ lu dans une sortie `--json` d'`aiad-sdd`) ne s'improvise pas : ouvre une issue neutre et autoportante (`gh issue create --repo everssteeve/timonier --label enhancement`), sauf si une issue ouverte la couvre déjà (`gh issue list --repo everssteeve/timonier --search …`). N'implémente pas.

## Entrées

- Résumé de la montée de doctrine : `{{IMPLEMENT_RESULT}}` (JSON : `public_changes`, `software_changes`, `summary`)
- Doctrine publiée (source de vérité, lecture seule) : `{{DOCTRINE_SOURCE}}`
- Clone du dépôt `sdd-mode` préparé pour ce cycle (lecture seule) : `{{SDD_REPO}}` — le CLI à jour est `{{SDD_REPO}}/bin/aiad-sdd.js`
- Essai réel déjà fait par le script : `{{TIMONIER_CHECK}}` (JSON : résultat de `npm test`, de `timonier init`, `status --json` et `doctor --json` dans un projet neuf, contre le CLI à jour)
- Fichier de résultat à écrire en dernier : `{{RESULT_FILE}}`

**Reprise après une tentative interrompue ou en échec.** Si `git log origin/main..HEAD` montre déjà des commits pour {{FRAMEWORK_VERSION}}, une tentative précédente a fait le travail : ne le refais pas, ne recrée ni commit ni issue. Complète seulement ce qui manque, puis passe à l'étape 5.

## Règles du dépôt

- Commits conventionnels **en anglais**, indexés nommément (`git add <fichiers>`, jamais `git add -A` ni `git add .`).
- Aucun identifiant interne (`HYP-…`, `SIG-…`), aucune mention d'un processus interne, aucun nom de client.
- Honnêteté sur l'état : Timonier est un **prototype non publié**. N'écris pas qu'une chose marche si l'essai réel ne l'a pas montré ; écris sur quelle version d'OpenCode et d'`aiad-sdd` chaque affirmation a été vérifiée.

## Étapes

### 1 — Comprendre ce qui change pour Timonier
Lis le résumé de doctrine, puis repère ce qui touche Timonier : la Gate et ses verdicts, le rôle du Product Engineer, les missions, les preuves, la séparation des tâches, le journal. Lis le `CHANGELOG.md` de `{{SDD_REPO}}` depuis la version précédente : une commande `aiad-sdd` que Timonier appelle (`gate list --json`, `mission`, `status`, `emit-rules`, serveur MCP) a-t-elle changé de nom, d'options ou de format de sortie ?

### 2 — Lire l'essai réel
Lis `{{TIMONIER_CHECK}}`. Un échec côté `aiad-sdd` (init, statut, version) ou un test rouge est un **écart de compatibilité** : décris-le précisément dans une issue (commande, sortie attendue, sortie obtenue, versions). Un échec côté OpenCode (configuration non chargée, plugin refusé) l'est aussi : vérifie d'abord s'il n'existe pas déjà une issue ouverte.

### 3 — Aligner les textes
- Mets à jour `README.md`, `docs/EQUIPE.md`, `docs/ESSAI-REEL.md` et les invites des agents embarqués si la doctrine en change le vocabulaire ou les règles (terminologie AIAD : Intent Statement, Execution Gate, Drift Lock, Product Engineer « gardien de l'intention »).
- Mets à jour les versions vérifiées citées dans le README (version d'`aiad-sdd`, version d'OpenCode) avec ce que l'essai réel a effectivement montré.
- Si tu as changé un texte, ajoute une entrée en tête de `CHANGELOG.md` (crée-le s'il manque) sous un titre « Non publié », sans toucher à la version de `package.json`.
- Commit : `docs: align Timonier on AIAD doctrine {{FRAMEWORK_VERSION}}`.

### 4 — Ne rien changer si rien ne change
Si la doctrine et le CLI ne touchent pas Timonier, ne crée aucun commit. C'est un résultat normal.

### 5 — Vérifier
```bash
npm run lint
TIMONIER_AIAD_BIN={{SDD_REPO}}/bin/aiad-sdd.js npm test
```
Corrige ce que tes changements de texte ont cassé. Ne modifie jamais un test pour le faire passer sur un comportement qui a changé : c'est un écart à reporter en issue. `git status --porcelain` doit être vide à la fin.

### 6 — Écrire le résultat
En tout dernier, écris `{{RESULT_FILE}}` (JSON strict) :

```json
{
  "status": "ok",
  "framework_version": "{{FRAMEWORK_VERSION}}",
  "commits": ["<sha court> <sujet>"],
  "compatible_aiad_sdd": true,
  "compatible_opencode": false,
  "issues_opened": ["https://github.com/everssteeve/timonier/issues/…"],
  "public_changes": ["Phrase courte, publiable sur le site, décrivant un changement visible de Timonier (vide si rien)"],
  "summary": "2-4 phrases"
}
```

`public_changes` sert à mettre à jour la page Timonier du site public : écris-les pour un praticien extérieur, sans promettre ce qui n'existe pas.

## En cas de blocage

Ne pose pas de question. Si tu ne peux pas terminer, laisse le dépôt propre (`git status` vide), écris le fichier de résultat avec `"status": "failed"` et un champ `"reason"` précis, puis arrête-toi. Un écart de compatibilité n'est **pas** un blocage : il se reporte en issue et le résultat reste `"ok"`.
