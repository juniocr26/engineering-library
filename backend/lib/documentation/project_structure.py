"""Read-only Python structure and closed-expression boolean evidence; never executes source."""
import ast
import itertools
import hashlib
from pathlib import Path
from python_structure import ranges
import json
import sys


def value(node, name, argument):
    if isinstance(node, ast.Name) and node.id == argument:
        return name
    if isinstance(node, ast.Constant) and isinstance(node.value, (str, bool)):
        return node.value
    if isinstance(node, ast.BoolOp):
        values = [value(item, name, argument) for item in node.values]
        return all(values) if isinstance(node.op, ast.And) else any(values)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return not value(node.operand, name, argument)
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        left, right = value(node.left, name, argument), value(node.comparators[0], name, argument)
        op = node.ops[0]
        if isinstance(op, ast.Eq):
            return left == right
        if isinstance(op, ast.NotEq):
            return left != right
        if isinstance(op, ast.In):
            return left in right
        if isinstance(op, ast.NotIn):
            return left not in right
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr in {'startswith', 'endswith'} and len(node.args) == 1 and not node.keywords):
        obj, arg = value(node.func.value, name, argument), value(node.args[0], name, argument)
        return obj.startswith(arg) if node.func.attr == 'startswith' else obj.endswith(arg)
    raise ValueError('unsupported closed expression')



def unit_metadata(node, layout):
    native = next(item for item in layout if item['symbol'] == node.name and item['end'] == node.end_lineno and item['owner'] is None)
    # Declaration facts are syntax, never inferred runtime contracts.
    arguments = node.args
    facts = {'method': 'python-ast-declaration', 'source_executed': False,
             'parameters': [a.arg for a in arguments.posonlyargs + arguments.args + arguments.kwonlyargs],
             'positional_parameters': [a.arg for a in arguments.posonlyargs + arguments.args],
             'parameter_annotations': {a.arg: ast.unparse(a.annotation) if a.annotation else None for a in arguments.posonlyargs + arguments.args + arguments.kwonlyargs},
             'return_annotation': ast.unparse(node.returns) if node.returns else None,
             'required_positional_count': len(arguments.posonlyargs + arguments.args) - len(arguments.defaults),
             'vararg': arguments.vararg.arg if arguments.vararg else None,
             'kwarg': arguments.kwarg.arg if arguments.kwarg else None,
             'signature': ast.unparse(arguments),
             'returns': [], 'conditions': [],
             'limits': 'Written declaration and expressions only; decorators, dynamic binding, input types and runtime success are not certified.'}
    def visit(body):
        for child in body:
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                continue
            if isinstance(child, ast.Return):
                facts['returns'].append({'line': child.lineno, 'expression': ast.unparse(child.value) if child.value else 'None'})
            if isinstance(child, ast.If):
                facts['conditions'].append({'line': child.lineno, 'expression': ast.unparse(child.test)})
            visit(ast.iter_child_nodes(child))
    visit(node.body)
    return {'name': node.name, 'first': native['start'] + 1, 'last': native['end'],
            'declaration_facts': facts,
            'caught_exception_identifiers': native['caught_exception_identifiers'],
            'direct_return_mapping_identifiers': native['direct_return_mapping_identifiers'],
            'lexical_calls': [{'name': ast.unparse(call.func), 'line': call.lineno} for call in ast.walk(node) if isinstance(call, ast.Call)],
            'raised_errors': [{'expression': ast.unparse(raise_node.exc), 'line': raise_node.lineno} for raise_node in ast.walk(node) if isinstance(raise_node, ast.Raise) and raise_node.exc is not None]}

def analyze(files):
    result = {'files': {}, 'predicates': [], 'skip_guards': [], 'layout_producer': {
        'path': 'backend/lib/documentation/python_structure.py',
        'sha256': hashlib.sha256(Path(__file__).with_name('python_structure.py').read_bytes()).hexdigest(),
        'role': 'existing source range, caught-exception and direct-return mapping analysis consumed by project retrieval'}}
    for path, text in files.items():
        if not path.endswith('.py'):
            if path.endswith(('.go', '.rs', '.js', '.mjs', '.cjs', '.ts', '.java', '.php', '.c', '.cpp', '.cs')):
                from native_structure import ranges as native_ranges, mask_literals
                spans = native_ranges(text, go=path.endswith('.go'), rust=path.endswith('.rs'))
                lines = mask_literals(text, go=path.endswith('.go'), rust=path.endswith('.rs')).split('\n')
                import re
                result['files'][path] = {'functions': [
                    {'name': span['symbol'], 'first': span['start'] + 1, 'last': span['end'],
                     'caught_exception_identifiers': [], 'direct_return_mapping_identifiers': [], 'raised_errors': [],
                     'lexical_calls': [{'name': m, 'line': span['start'] + i + 1}
                                      for i, line in enumerate(lines[span['start']:span['end']])
                                      for m in re.findall(r'([A-Za-z_][\w.:]*)!?\s*\(', line) if m not in {'if', 'for', 'while', 'switch'} and not (i == 0 and m == span['symbol'])],
                     'declaration_facts': {'method': 'bounded-lexical-declaration', 'source_executed': False,
                         'declaration_excerpt': text.splitlines()[span['start']],
                         'limits': 'Declaration excerpt only; parameter count, runtime dispatch and type semantics are not certified.'},
                     'analysis': 'bounded lexical definition spans; not runtime or type proof'} for span in spans], 'imports': []}
            continue
        tree = ast.parse(text)
        parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
        for guard in ast.walk(tree):
            if not (isinstance(guard, ast.If) and guard.body and isinstance(guard.body[-1], ast.Continue)
                    and isinstance(parents.get(guard), (ast.For, ast.AsyncFor, ast.While))):
                continue
            test = guard.test
            if not (isinstance(test, ast.Compare) and isinstance(test.left, ast.Name) and len(test.ops) == 1
                    and isinstance(test.ops[0], (ast.Is, ast.IsNot)) and isinstance(test.comparators[0], ast.Constant)
                    and test.comparators[0].value is None):
                continue
            result['skip_guards'].append({'path': path, 'first': guard.lineno, 'last': guard.end_lineno,
                'condition': ast.unparse(test), 'subject': test.left.id,
                'outcome': 'skip-current-iteration', 'continues_after_guard': False})
        functions = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
        layout = ranges(text)
        result['files'][path] = {'functions': [unit_metadata(node, layout) for node in functions],
                                'imports': sorted({n.names[0].name if isinstance(n, ast.Import) else n.module or '' for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))}),
                                'module_facts': {'method': 'python-ast-module-syntax', 'source_executed': False,
                                    'source_sha256': hashlib.sha256(text.encode()).hexdigest(),
                                    'declarations': [{'line': n.lineno, 'expression': ast.unparse(n)} for n in tree.body if isinstance(n, (ast.Assign, ast.AnnAssign, ast.Import, ast.ImportFrom))],
                                    'limits': 'Written assignments and imports only; dependency availability, configuration overrides and evaluated values are not certified.'}}
        for node in functions:
            if len(node.args.args) != 1 or node.args.vararg or node.args.kwarg or len(node.body) != 1 or not isinstance(node.body[0], ast.Return):
                continue
            expression = node.body[0].value
            constants = sorted({n.value for n in ast.walk(expression) if isinstance(n, ast.Constant) and isinstance(n.value, str)})
            if not constants or len(constants) > 6:
                continue
            cases = {'sample', ''} | set(constants)
            for a, b in itertools.product(constants, repeat=2):
                cases.update((a + b, a + b + 'sample', a + 'sample' + b, 'sample' + a, a + 'sample'))
            try:
                rows = [{'input': name, 'result': value(expression, name, node.args.args[0].arg)} for name in sorted(cases)]
                if not all(type(row['result']) is bool for row in rows):
                    continue
            except (ValueError, TypeError, AttributeError):
                continue
            atoms = [item for item in ast.walk(expression) if isinstance(item, (ast.Compare, ast.Call))]
            representatives = {}
            for row in sorted(rows, key=lambda row: (len(row['input']), row['input'])):
                signature = tuple(value(item, row['input'], node.args.args[0].arg) for item in atoms)
                representatives.setdefault(signature, row)
            branch_rows = list(representatives.values())
            for row in list(branch_rows):
                variant = row['input'] + 'sample'
                if not any(item['input'] == variant for item in branch_rows):
                    branch_rows.append({'input': variant, 'result': value(expression, variant, node.args.args[0].arg)})
            result['predicates'].append({'path': path, 'symbol': node.name, 'first': node.lineno, 'last': node.end_lineno,
                                         'expression': ast.unparse(expression), 'constants': constants, 'cases': rows, 'branch_cases': branch_rows})
    from source_contracts import cases
    for path, metadata in result['files'].items():
        for unit in metadata['functions']:
            unit['closed_examples'] = cases(path, files[path], unit)
    result['closed_examples_producer'] = {'path': 'backend/lib/documentation/source_contracts.py', 'sha256': hashlib.sha256(Path(__file__).with_name('source_contracts.py').read_bytes()).hexdigest(), 'source_executed': False}
    return result


if __name__ == '__main__':
    print(json.dumps(analyze(json.load(sys.stdin)), ensure_ascii=False))
