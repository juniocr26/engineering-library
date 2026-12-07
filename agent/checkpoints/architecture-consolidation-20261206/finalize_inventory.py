"""Read-only Git evidence and local campaign file inventory; never stages files."""
from pathlib import Path
import hashlib
import json
import os
import subprocess

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = HERE / 'campaign-file-inventory.json'
BASE = json.loads((HERE / 'baseline.json').read_text())
PREEXISTING = [line[3:] for line in BASE['status'].splitlines()]


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT,
                                   env=dict(os.environ, GIT_OPTIONAL_LOCKS='0')).decode().strip('\x00').split('\x00')


def purpose(path):
    if '/preimages/' in path:
        return 'Bytes anteriores à alteração para restauração verificável.'
    if '/candidates/' in path and path.endswith('.md'):
        return 'Markdown do modelo local, preservado como candidato não aprovado.'
    if path.endswith('generation-events.ndjson'):
        return 'Eventos reais, prompts, respostas e decisões de geração/avaliação.'
    if path.endswith('generation-input.json'):
        return 'Snapshot de fonte e contrato efetivo da tentativa real.'
    if path.endswith('draft-status.json'):
        return 'Estado independente de geração, persistência, avaliação e publicação.'
    if path.endswith('manifest.json') and '/attempts/' in path or '/artifacts/candidates/' in path and path.endswith('manifest.json'):
        return 'Recibo de preservação com hashes e tamanhos.'
    if path == 'ENGINEERING_LIBRARY_EXECUTION_REPORT.md':
        return 'Relatório raiz obrigatório com 33 seções e continuidade independente.'
    if path == 'AI_TRAINING_CHECKPOINT.md':
        return 'Checkpoint raiz operacional e instruções de retomada.'
    if '/init/' in path:
        return 'Contrato de inicialização ou referência canônica de padrões.'
    if '/knowledge/' in path:
        return 'Índice explícito de conhecimento por tarefa, com hashes e exclusões.'
    if path.endswith('ruby_source.rb'):
        return 'Extração sintática Prism de parâmetros, chamadas e limites, sem executar a fonte.'
    if path.endswith('agent_initialization.rb'):
        return 'Resolução determinística de regras, padrões e skills.'
    if path.endswith('draft_generation.rb'):
        return 'Geração/persistência física antes de revisão consultiva e retomada.'
    if '/fine-tuning/' in path:
        return 'Readiness NOT_READY e referências de treino futuro; nenhum treino iniciado.'
    if '/quarantine/' in path:
        return 'Política reversível de exclusão de referência específica de projeto.'
    if '/evals/' in path:
        return 'Registro de avaliação isolado da allowlist geradora.'
    if '/harness/' in path:
        return 'Mapa de responsabilidades e consumidores reais do Harness.'
    if '/models/' in path:
        return 'Índice de modelos preservados, sem duplicação/alteração de pesos.'
    if '/recovery/makedocs-operational-20261206' in path:
        return 'Suplemento aditivo de integridade operacional, preservando lock histórico.'
    if path.startswith('agent/checkpoints/'):
        return 'Evidência operacional da campanha: ' + Path(path).name + '.'
    if '/attempts/' in path or '/artifacts/candidates/' in path:
        return 'Preservação da tentativa real pelo mecanismo host existente.'
    return 'Artefato autorizado da campanha; consultar o relatório e o conteúdo para o papel específico.'


def record(path, why):
    p = ROOT / path
    mutable_self = path in {OUT.relative_to(ROOT).as_posix(), 'ENGINEERING_LIBRARY_EXECUTION_REPORT.md'}
    return {'path': path, 'purpose': why,
            'bytes': None if mutable_self or not p.is_file() else p.stat().st_size,
            'sha256': None if mutable_self or not p.is_file() else hashlib.file_digest(p.open('rb'), 'sha256').hexdigest(),
            'hash_note': 'Self/report hashes recorded separately to avoid circular inventory' if mutable_self else None}


created = sorted(p for p in git('ls-files', '--others', '--exclude-standard', '-z') if p)
if OUT.relative_to(ROOT).as_posix() not in created:
    created.append(OUT.relative_to(ROOT).as_posix())
modified = [p for p in git('diff', '--name-only', '--diff-filter=M', '-z') if p and p not in PREEXISTING]
deleted = [p for p in git('diff', '--name-only', '--diff-filter=D', '-z') if p and p not in PREEXISTING]
reasons = {
    'backend/lib/documentation/command.rb': 'Integração de inicialização/draft, guard de contexto, deadline e prevenção de host publication no draft.',
    'backend/lib/documentation/project_authoring.rb': 'Encaminhamento pelo gerador draft e preservação canônica via adaptador existente.',
    'backend/lib/documentation/first_generation.rb': 'Integração dos fatos sintáticos Ruby/Prism aos cartões existentes.',
    'tools/host_filesystem.py': 'Espelhamento bounded de Markdown/status em agent/artifacts/candidates sem entrega externa.'}
inspected = {
    'backend/Makefile': 'Entrypoint real e default de documentação por capítulos.',
    'backend/lib/documentation/locations.rb': 'Destinos de estado, runs e avaliações.',
    'backend/lib/documentation/catalog.rb': 'Registro, resolução e identidade self/source.',
    'backend/lib/documentation/host_filesystem.rb': 'Contrato com adaptador existente e publicação.',
    'backend/lib/documentation/project_refinement.rb': 'Planejamento, baselines e recuperação histórica.',
    'backend/lib/documentation/project_structure.py': 'Contrato preexistente de estrutura/AST Python.',
    'backend/lib/documentation/source_contracts.py': 'Evidência estática e limites de tipos/expressões.',
    'backend/lib/documentation/go_ast_command.rb': 'Integração do helper Go existente.',
    'backend/config/initializers/makedocs.rb': 'Inicialização Rails existente.',
    'backend/app/services/catalog/page.rb': 'Fonte real somente analisada no smoke test.',
    'backend/app/services/catalog/presenter.rb': 'Fonte real somente analisada no smoke test.',
    'agent/tools/go_source_ast.py': 'Launcher Go com integridade e limites.',
    'agent/tools/go-source-ast/main.go': 'Fonte própria analisada pelo parser Go; não executada.',
    'agent/tools/go-source-ast/manifest.json': 'Versão, licença, binários e escopo de plataforma.',
    'agent/tools/documentation_retrieval.py': 'API experimental de retrieval, não RAG universal do draft.',
    'agent/tools/documentation_go_binding.py': 'Binding helper experimental preservado.',
    'agent/recovery/bootstrap.py': 'Knowledge/recovery e suplementos operacionais.',
    'agent/recovery/bundle.py': 'Particionamento e recuperação existentes.',
    'agent/recovery/manifest.json': 'Lock imutável do modelo padrão.',
    'agent/recovery/model-bundle.json': 'Partes e reconstrução do modelo padrão.',
    'agent/recovery/partitions.json': 'Registry de recuperação existente.',
    'agent/skills/provenance.json': 'Proveniência e seleção histórica de skills.',
    'agent/skills/evidence/SKILL.md': 'Contexto Evidence v3 consumido.',
    'agent/skills/authoring/project.md': 'Contrato de capítulos consumido.',
    'agent/skills/review/SKILL.md': 'Contexto Review v3 consumido.',
    'agent/skills/authoring/refinement.md': 'Contrato histórico preservado, sem alteração.',
    'docs/engineering-library/en/training/documentation-standard.md': 'Padrão canônico inglês e seções obrigatórias.',
    'docs/engineering-library/pt-br/training/documentation-standard.md': 'Par canônico PT-BR verificado.',
    'docs/engineering-library/en/training/local-documentation-command.md': 'Guia histórico confrontado com código atual.',
    'compose.yaml': 'Mounts e infraestrutura preservados.',
    'tools/library_runtime.py': 'Recuperação/reload do adaptador existente.',
    'agent/research/makedocs-reliability-20261127/checkpoint-22-type-evidence-and-roles.json': 'Continuidade histórica.',
    'agent/research/docker-model-selection-20261128/resume-04/checkpoint-final.json': 'Último encerramento recuperado.',
    'agent/research/docker-model-selection-20261128/resume-04/makedocs-exact-continuation.json': 'Ordem anterior e limites factuais.',
    'agent/research/docker-model-selection-20261128/resume-04/model-comparison-final.json': 'Comparação histórica lida; sem nova seleção de modelos.',
    'agent/research/docker-model-selection-20261128/resume-04/review-preserved-output.rb.source': 'Replay preservado inspecionado, sem reexecutar inferência.',
    'agent/research/docker-model-selection-20261128/resume-04/file-inventory-final.json': 'Estado histórico dos arquivos.',
    'agent/research/docker-model-selection-20261128/resume-04/model-preservation-final.json': 'Registry dos oito modelos e partes.',
    'agent/research/docker-model-selection-20261128/resume-04/external-backup-observation.json': 'Disponibilidade histórica de backup, não confirmação atual.'}
for row in json.loads((HERE / 'historical-reports.json').read_text()):
    inspected[row['path']] = 'Apêndice histórico do relatório canônico, sem sobrescrita.'
    inspected[row['before']] = 'Preimage histórico do relatório canônico, sem sobrescrita.'
result = {'repository': ROOT.name, 'baseline_head': BASE['head'], 'pre_existing_worktree_changes': PREEXISTING,
          'created': [record(p, purpose(p)) for p in sorted(created)],
          'modified': [record(p, reasons.get(p, 'Alteração da campanha; consultar diff.')) for p in sorted(modified)],
          'deleted': [record(p, 'Exclusão da campanha') for p in deleted], 'relocated': [],
          'inspected_only': [record(p, why) for p, why in inspected.items() if p not in modified],
          'bulk_inspected_by_hash': 'agent/checkpoints/architecture-consolidation-20261206/agent-baseline-inventory.json',
          'private_ignored_artifacts': 'Run storage, host lifecycle exchange and private SQL snapshots; no secrets copied to versionable inventory',
          'commands': 'agent/checkpoints/architecture-consolidation-20261206/commands.json'}
OUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
print(json.dumps({key: len(result[key]) for key in ['created', 'modified', 'deleted', 'relocated', 'inspected_only']}))
