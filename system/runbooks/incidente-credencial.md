# Runbook — Credencial vazada (token/senha)
1. **Revogar JÁ**: GitHub → Settings → Developer settings → Fine-grained tokens → Revoke.
2. Gerar novo (mínimo: só os repos do cérebro; Contents+Workflows r/w; validade ≤ 90d).
3. Reconfigurar os clones (remote/credencial) e testar `brainctl doctor`.
4. Se o token foi COMMITADO: além de revogar, rodar expurgo (`expurgo-lgpd.md`) — histórico git preserva o vazamento.
5. Registrar o incidente em decisoes.md ([GERAL]) com causa e correção.
