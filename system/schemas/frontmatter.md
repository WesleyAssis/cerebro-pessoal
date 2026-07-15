# Schema de frontmatter (v1)

Todo arquivo NOVO de conhecimento nasce com este frontmatter (os modelos já o trazem). Views (INICIO, hot) e arquivos-log (decisoes.md, pendencias.md, pessoas.md — múltiplas entidades por arquivo) NÃO usam frontmatter individual — a atomização deles é gatilho de evolução (equipe/multiagente).

| chave | valores |
|---|---|
| `tipo` | projeto · diaria · decisao · pessoa · recurso |
| `id` | slug estável = nome do arquivo (não muda em rename de título) |
| `status` | projeto: ativo·espera·travado·concluido·arquivado / diaria: aberto·fechado / recurso: ativo·arquivado |
| `criado` / `atualizado` | AAAA-MM-DD (o /salve mantém `atualizado`) |
| `sensibilidade` | publico · interno (padrão) · confidencial (clientes/financeiro) · restrito (PII — evitar) |

Validação automática: `brainctl validate` (S3).
