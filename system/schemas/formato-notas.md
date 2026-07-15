# Formato de notas de conhecimento (v1)

**Onde se aplica:** estudos, playbooks, sínteses da /destila, dossiês de importação e relatórios de auditoria — toda nota feita para ser RELIDA.
**Onde NÃO se aplica:** arquivos-log operacionais (hot, pendências, decisões, pessoas — formato enxuto próprio) e diárias (bruto por design).
Princípio herdado: **fidelidade antes de brevidade** — inventarie os conceitos da fonte antes de escrever; na dúvida entre cortar e manter, mantenha.

## Sequência lógica (adapte títulos; omita o que não couber)

1. `# 🔖 Título` — H1 com emoji-âncora
2. `> [!abstract] TL;DR` — a ideia central em 1-2 frases
3. `> [!info]` — fonte/contexto (link para a origem: diária, dossiê, reunião)
4. **Corpo** — mecanismo/conceitos, com tabela comparativa ou diagrama Mermaid quando AJUDAR a fixar
5. **Operacional** — o "como fazer" em callouts `tip`/`warning`/`example`
6. `## 🎯 Como aplicar` — takeaways acionáveis no NOSSO contexto
7. `## 📌 Cola rápida` — tabela-resumo de uma olhada (fechamento)
Mindmap Mermaid (`## 🗺️ Mapa`) só em notas grandes (+2 páginas).

## Callouts (renderizam no Obsidian; viram blockquote legível no GitHub)

`[!abstract]` TL;DR/sínteses · `[!info]` fonte/contexto · `[!quote]` fala marcante (com autor) · `[!tip]` boa prática · `[!warning]` risco/pegadinha · `[!danger]` o "não faça" · `[!example]` caso concreto · `[!success]` takeaway.
Sintaxe: toda linha do bloco começa com `> `; linha `>` vazia separa parágrafos.

## Mermaid — cuidados que evitam diagrama quebrado

Use 0–3 por nota (só onde um fluxo/comparação visual ensina mais que texto). Quebra de linha em nó: `<br/>` (nunca \n); rótulos com espaço/acento entre aspas `A["texto"]`; em `mindmap`, sem `( ) [ ] { } = : /` nos rótulos. Diagrama que não renderiza é pior que nenhum.

## Regras da casa (integração com o sistema)

- Frontmatter v1 continua obrigatório (`system/schemas/frontmatter.md`); notas de conhecimento ganham a chave opcional `fonte:` (origem primária).
- Emojis: âncora nos `##`, com significado (🧠 mecanismo, ⚙️ operacional, 🎯 aplicação, 📌 cola) — não espalhar no corpo.
- Toda referência = link markdown relativo (regra de correlação inalterada).
- Negrito no termo-chave de cada parágrafo; parágrafos curtos; PT-BR direto.
- Validação: `brainctl validate` confere fences balanceados e caracteres corrompidos (além de links/frontmatter/segredos).
