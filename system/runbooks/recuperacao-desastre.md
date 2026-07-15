# Runbook — Recuperação de desastre
**Perdi o clone local:** `git clone https://github.com/<user>/<repo>.git` na pasta-mãe → `brainctl doctor`.
**Perdi o GitHub (repo apagado/conta):** criar repo privado novo → no clone local: `git remote set-url origin <novo>` → `git push -u origin main`.
**Perdi os dois:** localizar bundle mais recente em _backups (ou na cópia secundária) → `git clone <arquivo.bundle> <pasta>` → criar repo GitHub → push. Perda máxima = desde o último bundle.
**Corrupção lógica (conteúdo destruído por engano e pushado):** `git log` para achar o commit bom → `git revert` (nunca reset/force em main) → push.
Após qualquer recuperação: `brainctl validate` + `restore-test` + registrar em decisoes.md.
