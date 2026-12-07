"""Closed illustrative source cases; no eval, imports or execution of project code."""
import ast
import hashlib
import itertools
import re


def expression(node, values):
    if isinstance(node, ast.Constant) and type(node.value) in (int, str, bool):
        if type(node.value) is int and not -128 <= node.value <= 127:
            raise ValueError('outside conservative illustrative integer bounds')
        if isinstance(node.value, str) and len(node.value) > 256:
            raise ValueError('illustrative literal too large')
        return node.value
    if isinstance(node, ast.Name) and node.id in values:
        return values[node.id]
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.Not)):
        value = expression(node.operand, values)
        return -value if isinstance(node.op, ast.USub) else not value
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult)):
        left, right = expression(node.left, values), expression(node.right, values)
        if type(left) is not int or type(right) is not int:
            raise ValueError('non-integer arithmetic')
        result = left + right if isinstance(node.op, ast.Add) else left - right if isinstance(node.op, ast.Sub) else left * right
        if not -128 <= result <= 127:
            raise ValueError('outside conservative illustrative integer bounds')
        return result
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        left, right = expression(node.left, values), expression(node.comparators[0], values)
        if type(left) is not type(right):
            raise ValueError('mixed-type comparison outside closed profile')
        op = node.ops[0]
        if isinstance(op, ast.Lt): return left < right
        if isinstance(op, ast.LtE): return left <= right
        if isinstance(op, ast.Gt): return left > right
        if isinstance(op, ast.GtE): return left >= right
        if isinstance(op, ast.Eq): return left == right
        if isinstance(op, ast.NotEq): return left != right
    raise ValueError('outside closed expression profile')


def cases(path, text, unit):
    quote = ''.join(re.findall(r'[^\n]*\n|[^\n]+$', text)[unit['first']-1:unit['last']])
    if len(quote.encode()) > 16384:
        return None
    try:
        if path.endswith('.py'):
            node = ast.parse(quote).body[0]
            if not isinstance(node, ast.FunctionDef) or node.decorator_list or node.args.vararg or node.args.kwarg or node.args.kwonlyargs or node.args.posonlyargs:
                return None
            parameters = [a.arg for a in node.args.args]
            if len(node.body) != 2 or not isinstance(node.body[0], ast.If) or node.body[0].orelse or len(node.body[0].body) != 1 or not isinstance(node.body[1], ast.Return):
                return None
            guard = node.body[0].test
            branch = node.body[0].body[0]
            if isinstance(branch, ast.Return):
                guarded = branch.value
            elif isinstance(branch, ast.Raise) and isinstance(branch.exc, ast.Call) and isinstance(branch.exc.func, ast.Name) and not branch.exc.keywords and all(isinstance(a, ast.Constant) and type(a.value) in (str, int) for a in branch.exc.args):
                guarded = ('raise', branch.exc.func.id)
            else:
                return None
            fallback = node.body[1].value
        elif path.endswith(('.go', '.rs', '.js', '.ts')):
            signature = re.search(r'\b(?:func|fn|function)\s+\w+\s*\(([^)]*)\)', quote)
            if not signature:
                return None
            arguments = [p.strip() for p in signature[1].split(',') if p.strip()]
            if path.endswith('.go') and any(not re.fullmatch(r'\w+\s+(?:int|int8|int16|int32|int64|rune)', a) for a in arguments):
                return None
            if path.endswith('.rs') and any(not re.fullmatch(r'\w+\s*:\s*(?:i8|i16|i32|i64|isize)', a) for a in arguments):
                return None
            parameters = [re.match(r'\w+', a)[0] for a in arguments]
            body = quote[quote.index('{')+1:quote.rindex('}')]
            if '\\' in body:
                return None  # Native escape semantics are outside this closed profile.
            match = re.fullmatch(r'\s*if\s+(.+?)\s*\{\s*return\s+(.+?)\s*;?\s*\}\s*return\s+(.+?)\s*;?\s*', body, re.S)
            if not match:
                return None
            expressions = [s.strip().rstrip(';').strip() for s in match.groups()]
            if path.endswith(('.go', '.rs')) and any(s.startswith("'") for s in expressions):
                return None  # Native rune/character literals are not Python strings.
            guard, guarded, fallback = [ast.parse(s, mode='eval').body for s in expressions]
        else:
            return None
        if not 1 <= len(parameters) <= 2:
            return None
        # Validate every expression even when the illustrative inputs never visit
        # a branch. Unsupported calls/names must not acquire a closed profile.
        probe = dict.fromkeys(parameters, 0)
        expression(guard, probe)
        if not isinstance(guarded, tuple):
            expression(guarded, probe)
        expression(fallback, probe)
        rows = []
        guard_true_indices = []
        for args in itertools.product((-2, 0, 2), repeat=len(parameters)):
            values = dict(zip(parameters, args))
            condition = expression(guard, values)
            if path.endswith(('.go', '.rs')) and type(condition) is not bool:
                return None
            if condition:
                guard_true_indices.append(len(rows))
            selected = guarded if condition else fallback
            result = {'raises': selected[1]} if isinstance(selected, tuple) else {'returns': expression(selected, values)}
            rows.append({'inputs': values, **result})
        return {'profile': 'closed integer/string branch expressions, illustrative static cases only',
                'source_sha256': hashlib.sha256(quote.encode()).hexdigest(), 'parameters': parameters,
                'guard': ast.unparse(guard), 'cases': rows, 'guard_true_case_indices': guard_true_indices, 'source_executed': False,
                'limits': 'All ordinary guard/return expressions are checked, including unsampled branches; decorators, expression calls, mutation, loops and overloads are excluded. Guarded raises record only written identifiers. No runtime/type/name-binding certification. Numeric literals and derived-case arithmetic intermediates use signed 8-bit bounds; native string escapes, rune/character literals and mixed-type comparisons are excluded.'}
    except (ValueError, SyntaxError, TypeError, IndexError, KeyError):
        return None
