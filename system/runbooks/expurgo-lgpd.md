# Runbook — Expurgo de dado sensível do histórico
Uso: dado pessoal/confidencial commitado que precisa sumir DE VERDADE (LGPD/contrato).
1. Remover do arquivo atual e commitar.
2. Reescrever histórico: `git filter-repo --invert-paths --path <arquivo>` (ou `--replace-text` para trechos) — ferramenta oficial recomendada.
3. Push forçado COM COORDENAÇÃO: este é o único caso autorizado de force push; avisar todos os clones (re-clonar depois).
4. Invalidar caches: bundles antigos em _backups contêm o dado — apagar e gerar bundle novo; verificar cópias secundárias.
5. Registrar em decisoes.md o que foi expurgado e por quê (sem repetir o dado).
