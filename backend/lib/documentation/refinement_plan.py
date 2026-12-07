"""Responsibility-first chapter planning and source-derived control-flow evidence."""
import ast
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

TOPICS = [
    ('architecture/execution-flow', 'Execution flow and component responsibilities', 'Fluxo de execução e responsabilidades', r'\b(main|run|handle|dispatch|controller|application)\b'),
    ('guides/command-line', 'Command-line inputs and execution modes', 'Entradas da linha de comando e modos de execução', r'argparse|add_argument|parse_args|OptionParser|process\.argv|flag\.'),
    ('internals/discovery', 'Discovery, eligibility and reference selection', 'Descoberta, elegibilidade e seleção de referências', r'scandir|walk\(|glob\(|eligible|discovery|exclude'),
    ('internals/parsing', 'Literal parsing and multiline blocks', 'Parsing literal e blocos multilinha', r'decode\(|splitlines|quote|ASSIGNMENT|parse\('),
    ('internals/synchronization', 'Reconciliation and value preservation', 'Reconciliação e preservação de valores', r'allowed|existing|added|removed|shared|reconcil'),
    ('operations/filesystem', 'Backups, replacement and failure boundaries', 'Backups, substituição e limites de falha', r'fsync|os\.replace|mkstemp|backup|chmod|write_file'),
    ('operations/reporting', 'Reports and action accounting', 'Relatórios e contabilização de ações', r'print\(|console\.|table\(|summar|totals'),
    ('operations/errors', 'Validation failures and troubleshooting', 'Falhas de validação e diagnóstico', r'raise\s|except\s|throw\s|catch\s|return\s+[12]\b'),
    ('security/boundaries', 'Trust boundaries and operational limits', 'Fronteiras de confiança e limites operacionais', r'symlink|lstat\(|O_NOFOLLOW|permission|private_file'),
]
DOCUMENT_PATHS = {topic[0] + '.md' for topic in TOPICS} | {'faq/implementation-decisions.md', 'testing/verification.md', 'guides/scenarios.md'}
DOCUMENT_PATHS.add('internals/components.md')
DOCUMENT_PATHS |= {str(PurePosixPath(path).parent / 'index.md') for path in DOCUMENT_PATHS}


def expression(node):
    return ast.unparse(node)


def exception_routes(path, functions):
    declared = {node.name for node in functions}
    calls = {node.name: {call.func.id for call in ast.walk(node) if isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id in declared} for node in functions}
    handlers = []
    for function in functions:
        for statement in ast.walk(function):
            if not isinstance(statement, ast.Try):
                continue
            protected = {call.func.id for body in statement.body for call in ast.walk(body) if isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id in declared}
            for handler in statement.handlers:
                types = [node.id for node in ast.walk(handler.type) if isinstance(node, ast.Name)] if handler.type else []
                bookkeeping = [expression(node) for node in handler.body if isinstance(node, ast.AugAssign)]
                final = expression(function.body[-1]) if isinstance(function.body[-1], ast.Return) else None
                handlers.append({'symbol': function.name, 'line': handler.lineno, 'types': types, 'protected': protected,
                                 'bookkeeping': bookkeeping, 'final_return': final})
    def route(start, target, seen=()):
        if start == target:
            return [start]
        if start in seen or len(seen) >= 4:
            return None
        for following in sorted(calls.get(start, [])):
            found = route(following, target, seen + (start,))
            if found:
                return [start] + found
        return None
    result = []
    for function in functions:
        for raised in ast.walk(function):
            if not (isinstance(raised, ast.Raise) and isinstance(raised.exc, ast.Call) and isinstance(raised.exc.func, ast.Name)):
                continue
            for handler in handlers:
                if raised.exc.func.id not in handler['types']:
                    continue
                for called in sorted(handler['protected']):
                    chain = route(called, function.name)
                    if chain:
                        result.append({'path': path, 'raise_line': raised.lineno, 'raised_in': function.name,
                                       'exception_type': raised.exc.func.id, 'call_path': [handler['symbol']] + chain,
                                       'handler_line': handler['line'], 'bookkeeping': handler['bookkeeping'],
                                       'handler_component_final_return': handler['final_return'],
                                       'scope': 'static named-call and exact exception-type relation; no runtime binding or completion proof'})
                        break
    return result


def flow(node, guards=()):
    rows = []
    for statement in node:
        if isinstance(statement, ast.If):
            test = expression(statement.test)
            rows.append({'line': statement.lineno, 'kind': 'decision', 'condition': test, 'guards': list(guards)})
            rows += flow(statement.body, guards + (test,))
            if statement.orelse:
                rows += flow(statement.orelse, guards + ('not (' + test + ')',))
        elif isinstance(statement, (ast.For, ast.While)):
            test = expression(statement.test) if isinstance(statement, ast.While) else expression(statement.target) + ' in ' + expression(statement.iter)
            rows.append({'line': statement.lineno, 'kind': 'loop', 'condition': test, 'guards': list(guards)})
            rows += flow(statement.body, guards + ('loop: ' + test,))
        elif isinstance(statement, ast.Try):
            rows += flow(statement.body, guards)
            for handler in statement.handlers:
                condition = 'except ' + (expression(handler.type) if handler.type else 'BaseException')
                handled = flow(handler.body, guards + (condition,))
                span = [statement.body[0].lineno, statement.body[-1].end_lineno]
                for row in handled:
                    row.setdefault('handler_try_spans', []).append(span)
                rows += handled
            rows += flow(statement.orelse, guards + ('try succeeded',))
            rows += flow(statement.finalbody, guards + ('finally',))
        elif isinstance(statement, (ast.With, ast.AsyncWith)):
            rows += flow(statement.body, guards + ('with ' + ', '.join(expression(item.context_expr) for item in statement.items),))
        elif isinstance(statement, (ast.Raise, ast.Return, ast.Continue, ast.Break)):
            rows.append({'line': statement.lineno, 'kind': type(statement).__name__.lower(), 'effect': expression(statement), 'guards': list(guards)})
        elif isinstance(statement, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.Expr)):
            if isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Constant):
                continue
            rows.append({'line': statement.lineno, 'kind': 'operation', 'effect': expression(statement), 'guards': list(guards)})
    return rows


def go_units(path, text, agent_root):
    launcher = Path(agent_root) / 'tools/go_source_ast.py'
    if not launcher.is_file() or launcher.is_symlink():
        return [], []
    names = re.findall(r'(?m)^func\s+([A-Za-z_]\w*)\s*\(', text)
    units, producers = [], []
    for offset in range(0, len(names), 4):
        request = {'source': text, 'path': path, 'selectors': names[offset:offset + 4]}
        result = subprocess.run([sys.executable, '-B', str(launcher)], input=json.dumps(request), text=True, capture_output=True, timeout=25)
        if result.returncode:
            continue
        packet = json.loads(result.stdout)
        if packet.get('source_sha256') != hashlib.sha256(text.encode()).hexdigest() or packet.get('source_executed') is not False:
            raise ValueError('Go producer source provenance mismatch')
        producers.append(packet['producer'])
        for unit in packet['units']:
            renderer = 'go_if_return_facts.py' if unit.get('if_return_contract') or unit.get('if_return_chain_contract') else 'go_return_facts.py'
            rendered = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name(renderer))], input=json.dumps(unit), text=True, capture_output=True, timeout=5)
            if rendered.returncode:
                continue
            fact = json.loads(rendered.stdout)
            units.append({'path': path, 'symbol': unit['symbol'], 'first': unit['start_line'], 'last': unit['end_line'],
                          'kind': unit['declaration_kind'], 'signature': unit['function_type'], 'source': unit['quote'],
                          'analysis': 'existing verified Go AST and bounded syntax-to-prose profile; no type/runtime inference',
                          'flow': [{'path': path, 'symbol': unit['symbol'], 'line': unit['start_line'], 'kind': 'verified-Go-syntax',
                                    'effect': unit['function_type'], 'guards': [], 'en': fact['explanations']['en'],
                                    'pt_br': fact['explanations']['pt-br'], 'producer': packet['producer'], 'profile': fact['profile']}]})
    return units, producers


def analyze(files, agent_root=None):
    units = []
    contracts = []
    existing_producers = []
    recovery_routes = []
    for path, text in files.items():
        if path.startswith('README'):
            continue
        if path.endswith('.py'):
            tree = ast.parse(text)
            written = {}
            for statement in ast.walk(tree):
                if isinstance(statement, ast.If):
                    written[('decision', statement.lineno)] = ast.get_source_segment(text, statement.test)
                elif isinstance(statement, ast.While):
                    written[('loop', statement.lineno)] = ast.get_source_segment(text, statement.test)
                elif isinstance(statement, ast.For):
                    written[('loop', statement.lineno)] = ast.get_source_segment(text, statement.target) + ' in ' + ast.get_source_segment(text, statement.iter)
                elif isinstance(statement, (ast.Raise, ast.Return, ast.Continue, ast.Break)):
                    written[(type(statement).__name__.lower(), statement.lineno)] = ast.get_source_segment(text, statement)
                elif isinstance(statement, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.Expr)):
                    written[('operation', statement.lineno)] = ast.get_source_segment(text, statement)
            functions = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
            recovery_routes += exception_routes(path, functions)
            for declaration in [node for node in tree.body if isinstance(node, ast.ClassDef)]:
                fields = [{'name': node.target.id, 'annotation': expression(node.annotation), 'line': node.lineno}
                          for node in declaration.body if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)]
                if not fields:
                    continue
                properties = []
                for member in declaration.body:
                    if isinstance(member, ast.FunctionDef) and any(isinstance(item, ast.Name) and item.id == 'property' for item in member.decorator_list):
                        properties.append({'name': member.name, 'first': member.lineno, 'last': member.end_lineno,
                                           'returns': [expression(node.value) for node in ast.walk(member) if isinstance(node, ast.Return) and node.value]})
                constructors, consumers = [], []
                for function in functions:
                    for node in ast.walk(function):
                        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == declaration.name:
                            constructors.append({'symbol': function.name, 'line': node.lineno, 'expression': expression(node)})
                    typed = [argument.arg for argument in function.args.args if argument.annotation and expression(argument.annotation) == declaration.name]
                    if typed:
                        consumers.append({'symbol': function.name, 'line': function.lineno, 'parameters': typed})
                contracts.append({'path': path, 'name': declaration.name, 'first': declaration.lineno, 'last': declaration.end_lineno,
                                  'fields': fields, 'properties': properties, 'constructors': constructors, 'typed_consumers': consumers})
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    body = text.splitlines()[node.lineno - 1:node.end_lineno]
                    statements = flow(node.body) if not isinstance(node, ast.ClassDef) else []
                    for row in statements:
                        row['source_expression'] = written.get((row['kind'], row['line']))
                    units.append({'path': path, 'symbol': node.name, 'first': node.lineno, 'last': node.end_lineno,
                                  'kind': type(node).__name__, 'signature': expression(node).split('\n')[0],
                                  'flow': statements,
                                  'source': '\n'.join(body), 'analysis': 'Python AST; static lexical order, not a complete execution trace'})
        elif path.endswith('.go') and agent_root:
            found, producers = go_units(path, text, agent_root)
            units += found
            existing_producers += producers
        else:
            # Language-neutral responsibility routing is available without claiming
            # a parser for every language. Writers receive the actual bounded unit.
            units.append({'path': path, 'symbol': PurePosixPath(path).name, 'first': 1, 'last': len(text.splitlines()),
                          'kind': 'lexical-source', 'signature': path, 'flow': [], 'source': text,
                          'analysis': 'lexical responsibility evidence; no language-specific control-flow claim'})
    topics = []
    for identifier, en, pt, pattern in TOPICS:
        ranked = []
        for unit in units:
            hits = len(re.findall(pattern, unit['source'], re.I))
            if hits:
                # Dense responsibilities win over a giant orchestration function.
                score = hits / (1 + len(unit['source'].splitlines()) / 25)
                if identifier == 'architecture/execution-flow' and unit['symbol'] in ('main', 'run'):
                    score += 20
                ranked.append((score, unit))
        selected = [unit for _, unit in sorted(ranked, key=lambda row: (-row[0], row[1]['path'], row[1]['first']))[:3]]
        if not selected:
            continue
        display_pattern = pattern + (r'|example|reference|by_name|targets' if identifier == 'internals/discovery' else '')
        topics.append({'id': identifier, 'path': identifier + '.md', 'title_en': en, 'title_pt_br': pt, 'display_pattern': display_pattern,
                       'purpose': 'Explain the cooperating mechanisms, inputs, decisions, outcomes and limits for this responsibility.',
                       'evidence': selected, 'why_separate': 'Distinct responsibility with its own source-backed decisions and maintenance questions.'})
    return {'schema': 1, 'method': 'responsibility density and control-flow evidence; source-file count is not a complexity measure',
            'topics': topics, 'unit_count': len(units), 'source_units': units, 'data_contracts': contracts,
            'exception_routes': recovery_routes, 'existing_language_producers': existing_producers}


if __name__ == '__main__':
    print(json.dumps(analyze(json.load(sys.stdin), sys.argv[1] if len(sys.argv) > 1 else None), ensure_ascii=False))
