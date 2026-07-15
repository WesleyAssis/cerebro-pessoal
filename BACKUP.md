# Backup e Recuperação de Desastre

## Política
- **RPO** (perda máxima aceitável): 1 sessão de trabalho (GitHub recebe push a cada /salve) + snapshot mensal independente.
- **RTO** (tempo p/ voltar a operar): < 1 hora (git clone do GitHub OU restauração do bundle).
- **3 cópias**: disco local (clone) · GitHub (contínuo) · bundle mensal em `../_backups/` — **copie a pasta _backups para um segundo local** (outro disco/nuvem); bundle contém o histórico COMPLETO, trate como dado confidencial.

## Comandos
- `python3 system/bin/brainctl.py backup` — gera e VERIFICA o bundle (retém os 6 últimos).
- `python3 system/bin/brainctl.py restore-test` — clona o último bundle em pasta temporária e valida (rodar após cada backup; obrigatório 1x/trimestre).

## Cenários (runbooks em system/runbooks/)
| Cenário | Ação |
|---|---|
| Clone local corrompido/apagado | `git clone` do GitHub (RTO ~5 min) |
| Repo GitHub apagado/comprometido | criar repo novo + push do clone local; se ambos perdidos: `git clone <bundle>` |
| Token vazado | runbook `incidente-credencial.md` |
| Dado sensível commitado | runbook `expurgo-lgpd.md` |
