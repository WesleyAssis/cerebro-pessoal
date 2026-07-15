#!/usr/bin/env python3
"""brainctl — operações determinísticas do segundo cérebro (v1.3, formato-notas).
Comandos: doctor | validate | sync | save | prune-check | backup | restore-test
Regras: fail-closed; staging só por manifesto; ff-only; nunca force; segredos bloqueiam.
Uso típico:
  python3 system/bin/brainctl.py doctor
  python3 system/bin/brainctl.py save --manifest "a.md,b.md" --message "salve: ..." --op-id 2026-07-14-x1
"""
import argparse, hashlib, json, os, re, subprocess, sys, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SEGREDOS = re.compile(r'github_pat_[A-Za-z0-9_]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[A-Za-z0-9_\-]{30,}|xox[bpars]-[A-Za-z0-9\-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----')
FM_TIPOS = {'projeto','diaria','decisao','pessoa','recurso'}
FM_SENS  = {'publico','interno','confidencial','restrito'}
LOCK = RAIZ / '.git' / 'brainctl.lock'
IGNORAR = ('.git/', '.obsidian/')

def sh(*cmd, ok_codes=(0,)):
    r = subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True)
    if r.returncode not in ok_codes:
        die(f"comando falhou: {' '.join(cmd)}\n{r.stderr.strip() or r.stdout.strip()}")
    return r.stdout

def die(msg, code=1):
    print(f"✗ ERRO: {msg}"); sys.exit(code)

def notas_md():
    for p in RAIZ.rglob('*.md'):
        rel = p.relative_to(RAIZ).as_posix()
        if not any(rel.startswith(i) for i in IGNORAR):
            yield rel, p

def sem_codigo(t):
    t = re.sub(r'```.*?```', '', t, flags=re.S)
    return re.sub(r'`[^`]*`', '', t)

def checa_links():
    erros = []
    for rel, p in notas_md():
        t = sem_codigo(p.read_text(errors='ignore'))
        for l in re.findall(r'\]\(([^)#\s]+\.md)\)', t):
            if l.startswith('http'): continue
            if not (p.parent / l).resolve().exists():
                erros.append(f'{rel} → {l}')
    return erros

def checa_segredos(texto=None):
    if texto is not None:
        return SEGREDOS.findall(texto)
    achados = []
    for p in RAIZ.rglob('*'):
        rel = p.relative_to(RAIZ).as_posix()
        if rel.startswith('.git/') or 'workspace' in rel or not p.is_file(): continue
        if p.suffix not in ('.md','.json','.yaml','.yml','.py','.txt'): continue
        if SEGREDOS.search(p.read_text(errors='ignore')): achados.append(rel)
    return achados

def parse_fm(p):
    t = p.read_text(errors='ignore')
    if not t.startswith('---\n'): return None
    fim = t.find('\n---', 4)
    if fim < 0: return {}
    fm = {}
    for ln in t[4:fim].splitlines():
        if ':' in ln:
            k, v = ln.split(':', 1); fm[k.strip()] = v.split('#')[0].strip()
    return fm

def checa_frontmatter():
    erros, avisos = [], []
    alvos = list(RAIZ.glob('ct/projetos/*.md')) + list(RAIZ.glob('projetos/*.md')) + \
            list(RAIZ.glob('ct/playbooks/*.md')) + list(RAIZ.glob('aprendizado/estudos/*.md')) + \
            list(RAIZ.glob('externos/projetos/*.md'))
    for p in alvos:
        rel = p.relative_to(RAIZ).as_posix()
        if p.name in ('README.md',): continue
        fm = parse_fm(p)
        if fm is None: erros.append(f'{rel}: sem frontmatter (obrigatório para projeto/recurso)'); continue
        for k in ('tipo','id','status','atualizado','sensibilidade'):
            if k not in fm: erros.append(f'{rel}: falta `{k}`')
        if fm.get('tipo') and fm['tipo'] not in FM_TIPOS: erros.append(f"{rel}: tipo inválido '{fm['tipo']}'")
        if fm.get('sensibilidade') and fm['sensibilidade'] not in FM_SENS: erros.append(f"{rel}: sensibilidade inválida")
    for p in RAIZ.glob('memoria/diarias/2*.md'):
        if parse_fm(p) is None: avisos.append(f'{p.relative_to(RAIZ)}: diária sem frontmatter (ok p/ antigas)')
    return erros, avisos

def checa_estrutura():
    erros = []
    for rel, p in notas_md():
        if rel.startswith(('memoria/', 'wiki/importados/')): continue  # bruto/arquivo: verbatim por design
        t = p.read_text(errors='ignore')
        if t.count('```') % 2 != 0: erros.append(f'{rel}: fences ``` desbalanceados')
        ruim = re.findall(r'[\u0400-\u04FF\u0370-\u03FF]', re.sub(r'```.*?```', '', t, flags=re.S))
        if ruim: erros.append(f'{rel}: caractere cirílico/grego acidental ({ruim[0]!r})')
    return erros

def cmd_validate(_):
    e_l = checa_links(); e_s = checa_segredos(); e_f, av = checa_frontmatter()
    e_e = checa_estrutura()
    for e in e_e: print(f'✗ estrutura: {e}')
    for e in e_l: print(f'✗ link quebrado: {e}')
    for e in e_s: print(f'✗ segredo em: {e}')
    for e in e_f: print(f'✗ frontmatter: {e}')
    for a in av[:3]: print(f'⚠ {a}')
    tot = len(e_l)+len(e_s)+len(e_f)+len(e_e)
    print(f"{'✓ validate: limpo' if not tot else f'✗ validate: {tot} erro(s)'} ({sum(1 for _ in notas_md())} notas)")
    sys.exit(0 if not tot else 1)

def arvore_suja():
    return [l for l in sh('git','status','--porcelain').splitlines() if l.strip()]

def cmd_sync(_):
    sh('git','fetch','origin')
    suja = arvore_suja()
    if suja: die(f'árvore suja ({len(suja)} arquivo(s)) — sync exige árvore limpa:\n' + '\n'.join(suja[:8]))
    local = sh('git','rev-parse','HEAD').strip(); remoto = sh('git','rev-parse','origin/main').strip()
    if local == remoto: print('✓ sync: já alinhado'); return
    base = sh('git','merge-base','HEAD','origin/main').strip()
    if base != local: die('histórias divergiram — resolver com humano (nunca rebase/merge automático)')
    sh('git','merge','--ff-only','origin/main'); print(f'✓ sync: fast-forward para {remoto[:7]}')

def cmd_save(a):
    manifesto = [m.strip() for m in a.manifest.split(',') if m.strip()]
    if not manifesto: die('manifesto vazio')
    if LOCK.exists() and time.time() - LOCK.stat().st_mtime < 600: die(f'lock ativo ({LOCK}) — outra operação em curso')
    LOCK.write_text(f'{a.op_id or "sem-op"} {time.time()}')
    try:
        if a.op_id and a.op_id in sh('git','log','-5','--format=%B'):
            print(f'✓ save: op-id {a.op_id} já commitado — idempotência, nada a fazer'); return
        for m in manifesto:
            if not (RAIZ / m).exists(): die(f'manifesto aponta arquivo inexistente: {m}')
        def no_manifesto(entrada):
            e = entrada[3:].strip().strip('"')
            if e in manifesto: return True
            if e.endswith('/'):  # diretório não rastreado: ok se todo manifesto sob ele estiver coberto
                return any(m.startswith(e) for m in manifesto)
            return False
        fora = [l for l in arvore_suja() if not no_manifesto(l)]
        if fora and not a.allow_dirty_others:
            die('mudanças FORA do manifesto (use --allow-dirty-others para ignorá-las):\n' + '\n'.join(fora[:8]))
        diff_txt = ''.join((RAIZ / m).read_text(errors='ignore') for m in manifesto if (RAIZ / m).suffix in ('.md','.json','.yaml','.yml','.py'))
        if checa_segredos(diff_txt): die('segredo detectado nos arquivos do manifesto — commit bloqueado')
        sh('git','add','--', *manifesto)
        staged = [l.split('\t')[-1] for l in sh('git','diff','--cached','--name-status').splitlines()]
        extra = [s for s in staged if s not in manifesto]
        if extra: die(f'staged fora do manifesto: {extra}')
        if not staged: print('✓ save: nada mudou nos arquivos do manifesto'); return
        msg = a.message + (f"\n\nop-id: {a.op_id}" if a.op_id else '')
        sh('git','commit','-m', msg)
        sh('git','push','origin','main')
        print(f"✓ save: {len(staged)} arquivo(s) commitado(s) e push ok — {sh('git','log','--oneline','-1').strip()}")
    finally:
        LOCK.unlink(missing_ok=True)

def cmd_doctor(_):
    print(f'raiz: {RAIZ}')
    print(f"branch: {sh('git','rev-parse','--abbrev-ref','HEAD').strip()} | HEAD: {sh('git','log','--oneline','-1').strip()}")
    sh('git','fetch','origin'); local = sh('git','rev-parse','HEAD').strip(); remoto = sh('git','rev-parse','origin/main').strip()
    print(f"remoto: {'alinhado' if local==remoto else 'DIVERGE (rode sync)'} | árvore: {'limpa' if not arvore_suja() else str(len(arvore_suja()))+' arquivo(s) sujos'}")
    print(f"lock: {'ATIVO' if LOCK.exists() else 'livre'}")
    e_l = checa_links(); e_s = checa_segredos(); e_f, _ = checa_frontmatter()
    print(f'links quebrados: {len(e_l)} | segredos: {len(e_s)} | frontmatter: {len(e_f)} erro(s)')
    sys.exit(0 if not (e_l or e_s or e_f) else 1)

def cmd_prune_check(_):
    import datetime
    hoje = datetime.date.today()
    links_out = {}; alvo_de = set()
    for rel, p in notas_md():
        t = sem_codigo(p.read_text(errors='ignore'))
        ls = re.findall(r'\]\(([^)#\s]+\.md)\)', t); links_out[rel] = ls
        for l in ls:
            q = (p.parent / l).resolve()
            if q.exists(): alvo_de.add(q.relative_to(RAIZ).as_posix())
    orfs = [r for r in links_out if not links_out[r] and r not in alvo_de and not r.startswith(('memoria/','modelos/','skills/','system/','wiki/'))]
    validar = categorizar = 0; parados = []
    for rel, p in notas_md():
        t = p.read_text(errors='ignore')
        validar += t.count('[validar]'); categorizar += t.count('[categorizar]')
        fm = parse_fm(p)
        if fm and fm.get('tipo') == 'projeto' and fm.get('status') in ('ativo','espera') and fm.get('atualizado'):
            try:
                idade = (hoje - datetime.date.fromisoformat(fm['atualizado'])).days
                if idade > 45: parados.append(f"{rel} ({idade}d)")
            except ValueError: pass
    print(f'órfãs (fora de logs/arquivo): {len(orfs)}'); [print('  -', o) for o in orfs[:10]]
    print(f'[validar]: {validar} | [categorizar]: {categorizar}')
    print(f'projetos parados +45d: {len(parados)}'); [print('  -', x) for x in parados[:10]]
    print(f'links quebrados: {len(checa_links())}')


def cmd_backup(a):
    import datetime
    dest = Path(a.dest) if a.dest else RAIZ.parent / '_backups'
    dest.mkdir(parents=True, exist_ok=True)
    nome = f"{RAIZ.name}-{datetime.date.today().isoformat()}.bundle"
    alvo = dest / nome
    sh('git','bundle','create', str(alvo), '--all')
    sh('git','bundle','verify', str(alvo))
    tam = alvo.stat().st_size // 1024
    print(f'✓ backup: {alvo} ({tam} KB, histórico completo, verificado)')
    antigos = sorted(dest.glob(f'{RAIZ.name}-*.bundle'))[:-6]
    for v in antigos: v.unlink(); print(f'  retenção: removido {v.name}')
    print('  lembrete: copie a pasta de backups para um segundo local (outro disco/nuvem) — ver BACKUP.md')

def cmd_restore_test(a):
    import tempfile, datetime
    dest = Path(a.dest) if a.dest else RAIZ.parent / '_backups'
    bundles = sorted(dest.glob(f'{RAIZ.name}-*.bundle'))
    if not bundles: die(f'nenhum bundle em {dest} — rode backup primeiro')
    b = bundles[-1]
    with tempfile.TemporaryDirectory() as td:
        r = subprocess.run(['git','clone','-q', str(b), td + '/restaurado'], capture_output=True, text=True)
        if r.returncode != 0: die(f'clone do bundle falhou: {r.stderr}')
        v = subprocess.run([sys.executable, td + '/restaurado/system/bin/brainctl.py', 'validate'], capture_output=True, text=True)
        print(v.stdout.strip())
        head = subprocess.run(['git','log','--oneline','-1'], cwd=td+'/restaurado', capture_output=True, text=True).stdout.strip()
        print(f"{'✓' if v.returncode==0 else '✗'} restore-test: {b.name} → clone íntegro, HEAD: {head}")
        sys.exit(v.returncode)

def main():
    ap = argparse.ArgumentParser(prog='brainctl')
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('doctor'); sub.add_parser('validate'); sub.add_parser('sync'); sub.add_parser('prune-check')
    for nome in ('backup','restore-test'):
        bp = sub.add_parser(nome); bp.add_argument('--dest', default=None)
    s = sub.add_parser('save')
    s.add_argument('--manifest', required=True, help='arquivos separados por vírgula (relativos à raiz)')
    s.add_argument('--message', required=True)
    s.add_argument('--op-id', default=None)
    s.add_argument('--allow-dirty-others', action='store_true')
    a = ap.parse_args()
    {'doctor': cmd_doctor, 'validate': cmd_validate, 'sync': cmd_sync, 'save': cmd_save, 'prune-check': cmd_prune_check, 'backup': cmd_backup, 'restore-test': cmd_restore_test}[a.cmd](a)

if __name__ == '__main__':
    main()
