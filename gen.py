#!/usr/bin/env python3
"""gen.py - the Sublime Text syntaxes, made from vscode-limbo's grammars.

python3 gen.py [vscode-limbo]   writes Limbo.sublime-syntax,
				Inferno Shell.sublime-syntax and mk.sublime-syntax
				from the TextMate grammars in vscode-limbo's
				syntaxes/ (default ../vscode-limbo).
python3 gen.py -c [vscode-limbo]  checks the files here are what it
				would write.

The grammars are vscode-limbo's, which follow the native compiler's
lexer, sh(1) and mk(1); this only turns them into Sublime's own format.
A TextMate match is a Sublime match; a begin/end region is a context
pushed by its begin, with its name as the context's meta_scope and its
end first among its rules (TextMate tries the end before the patterns
inside); an include of #name is an include of the context name, and of
$self the main context.
"""
import hashlib, json, os, sys

LANGS = [
	# grammar, file here, name, file_extensions, first_line_match
	('limbo.tmLanguage.json', 'Limbo.sublime-syntax', 'Limbo', ['b'],
		r'^\s*implement\s+[A-Za-z_]\w*\s*;'),
	('inferno-sh.tmLanguage.json', 'Inferno Shell.sublime-syntax', 'Inferno Shell', [],
		r'^#!\s*/dis/sh'),
	('mk.tmLanguage.json', 'mk.sublime-syntax', 'mk', ['mkfile', 'mkconfig'], None),
]

# TextMate can run patterns inside a captured group; Sublime cannot. The
# rules that do (four) are written here in Sublime's own way, each keyed by
# a digest of the TextMate rule it stands for: if vscode-limbo changes one,
# gen.py stops and says which, rather than drop its scopes without a word.
OVERRIDES = {
	# Limbo's 'c', its one character an escape or not
	'limbo char': ([
		{'match': r"""(')(?=(?:\\u[0-9A-Fa-f]{4}|\\U[0-9A-Fa-f]{8}|\\.|[^'\\])')""",
			'captures': {1: 'punctuation.definition.string.begin.limbo'}, 'push': 'char-body'},
	], {'char-body': [
		{'meta_scope': 'string.quoted.single.limbo'},
		{'match': "'", 'captures': {0: 'punctuation.definition.string.end.limbo'}, 'pop': True},
		{'include': 'escape'},
	]}),
	# mk's <file and <|command, variables in the name
	'mk include': ([
		{'match': r'^(<\|?)\s*', 'captures': {1: 'keyword.control.import.mk'}, 'push': 'include-body'},
	], {'include-body': [
		{'meta_content_scope': 'string.unquoted.include.mk'},
		{'match': '$', 'pop': True},
		{'include': 'variable'},
	]}),
	# a recipe line, after its leading blanks
	'mk recipe': ([
		{'match': r'^[ \t]+', 'push': 'recipe-body'},
	], {'recipe-body': [
		{'meta_content_scope': 'meta.recipe.mk'},
		{'match': '$', 'pop': True},
		{'include': 'recipe-text'},
	]}),
	# a rule's targets up to its colon, and the attributes after
	'mk rule-target': ([
		{'match': r'^(?=[^:#]*?:)', 'push': 'rule-target'},
	], {'rule-target': [
		{'meta_content_scope': 'entity.name.function.target.mk'},
		{'match': r'(:)(?:([A-Za-z]+)(:))?', 'captures': {1: 'punctuation.separator.key-value.mk',
			2: 'storage.modifier.attribute.mk', 3: 'punctuation.separator.key-value.mk'}, 'pop': True},
		{'include': 'variable'},
		{'include': 'pattern'},
	]}),
}
DIGESTS = {
	'c2f92488e59b760e': 'limbo char',
	'7bb347fe7822f551': 'mk include',
	'942138fd8a9bbe53': 'mk recipe',
	'9c2547bb73770c3c': 'mk rule-target',
}

def digest(r):
	return hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest()[:16]

class Gen:
	def __init__(self, g):
		self.g = g
		self.contexts = {}
		self.n = 0

	def fresh(self, base):
		self.n += 1
		return '%s-%d' % (base, self.n)

	def rules(self, pats, where):
		out = []
		for p in pats:
			out.extend(self.rule(p, where))
		return out

	def caps(self, c):
		return {int(k): v['name'] for k, v in c.items() if 'name' in v}

	def rule(self, r, where):
		if 'include' in r:
			i = r['include']
			if i in ('$self', '$base'):
				return [{'include': 'main'}]
			if i.startswith('#'):
				return [{'include': i[1:]}]
			return [{'include': 'scope:' + i}]
		if 'match' in r and any('patterns' in c for c in r.get('captures', {}).values()):
			d = digest(r)
			if d not in DIGESTS:
				raise SystemExit('gen.py: a rule with patterns inside a capture, which Sublime has not, '
					'and no Sublime form written for it here (digest %s):\n%s' % (d, json.dumps(r, indent=1)))
			rules, ctxs = OVERRIDES[DIGESTS[d]]
			self.contexts.update(ctxs)
			return [dict(x) for x in rules]
		if 'match' in r:
			e = {'match': r['match']}
			if 'name' in r:
				e['scope'] = r['name']
			if 'captures' in r:
				e['captures'] = self.caps(r['captures'])
			return [e]
		if 'begin' in r:
			ctx = self.fresh(where)
			end = {'match': r['end'], 'pop': True}
			ec = r.get('endCaptures', r.get('captures'))
			if ec:
				end['captures'] = self.caps(ec)
			body = []
			if 'name' in r:
				body.append({'meta_scope': r['name']})
			if 'contentName' in r:
				body.append({'meta_content_scope': r['contentName']})
			body.append(end)
			body.extend(self.rules(r.get('patterns', []), ctx))
			self.contexts[ctx] = body
			e = {'match': r['begin'], 'push': ctx}
			bc = r.get('beginCaptures', r.get('captures'))
			if bc:
				e['captures'] = self.caps(bc)
			return [e]
		if 'patterns' in r:
			return self.rules(r['patterns'], where)
		raise SystemExit('gen.py: a rule this does not know: %s' % sorted(r))

	def all(self):
		def keys(x):
			if isinstance(x, dict):
				for k, v in x.items():
					yield k
					yield from keys(v)
			elif isinstance(x, list):
				for v in x:
					yield from keys(v)
		for k in ('while', 'applyEndPatternLast'):
			if k in set(keys(self.g)):
				raise SystemExit('gen.py: the grammar uses %s, which this does not convert' % k)
		main = self.rules(self.g['patterns'], 'main')
		ctx = {'main': main}
		for name, r in self.g.get('repository', {}).items():
			ctx[name] = self.rule(r, name) if ('match' in r or 'begin' in r or 'include' in r) else self.rules(r.get('patterns', []), name)
		ctx.update(self.contexts)
		return ctx

def q(s):
	"""a YAML single-quoted scalar: backslashes as they are, ' doubled"""
	return "'" + s.replace("'", "''") + "'"

def emit(name, exts, first, scope, contexts, src):
	o = ['%YAML 1.2', '---',
		'# Made by gen.py from vscode-limbo\'s ' + src + '; change that and run gen.py.',
		'# See https://www.sublimetext.com/docs/syntax.html',
		'name: ' + q(name)]
	if exts:
		o.append('file_extensions:')
		o += ['  - ' + q(e) for e in exts]
	if first:
		o.append('first_line_match: ' + q(first))
	o.append('scope: ' + scope)
	o.append('contexts:')
	for cname, rules in contexts.items():
		o.append('  ' + cname + ':')
		if not rules:
			o.append('    []')
		for r in rules:
			first = True
			for k in ('meta_scope', 'meta_content_scope', 'match', 'include', 'scope', 'captures', 'push', 'pop'):
				if k not in r:
					continue
				lead = '    - ' if first else '      '
				first = False
				v = r[k]
				if k == 'captures':
					o.append(lead + 'captures:')
					o += ['        %d: %s' % (n, v[n]) for n in sorted(v)]
				elif k == 'pop':
					o.append(lead + 'pop: true')
				elif k in ('include', 'push'):
					o.append(lead + k + ': ' + v)
				elif k in ('match',):
					o.append(lead + k + ': ' + q(v))
				else:
					o.append(lead + k + ': ' + v)
	return '\n'.join(o) + '\n'

def main():
	a = sys.argv[1:]
	check = a[:1] == ['-c']
	if check:
		a = a[1:]
	here = os.path.dirname(os.path.abspath(__file__))
	src = a[0] if a else os.path.join(here, '..', 'vscode-limbo')
	bad = 0
	for gram, out, name, exts, first in LANGS:
		g = json.load(open(os.path.join(src, 'syntaxes', gram)))
		text = emit(name, exts, first, g['scopeName'], Gen(g).all(), 'syntaxes/' + gram)
		p = os.path.join(here, out)
		if check:
			if not os.path.exists(p) or open(p, encoding='utf-8').read() != text:
				print('gen.py: %s is not what vscode-limbo\'s grammar makes (run python3 gen.py)' % out)
				bad = 1
		else:
			open(p, 'w', encoding='utf-8').write(text)
			print(p)
	sys.exit(bad)

main()
