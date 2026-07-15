# Runbook — Rotação periódica de token (a cada ≤90 dias)
1. Gerar token novo ANTES de revogar o antigo (Contents+Workflows r/w, só os repos do cérebro).
2. Atualizar credencial nos clones (Credential Manager ou remote autenticado do agente).
3. `brainctl doctor` nos dois repos (fetch ok = credencial válida).
4. Revogar o antigo. Anotar data da próxima rotação no hot.md.
