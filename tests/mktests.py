#!/usr/bin/env python3
"""mktests.py - writes the syntax tests (syntax_test_*) from the cases
below: each a line of source and the scopes it must have, by the text they
are on, so the ^ markers fall on the right columns whatever the line's
tabs. The tests are Sublime Text's own format and run in Sublime too."""
import os

def case(tok, lines):
	out = []
	for src, marks in lines:
		out.append(src)
		col = 0
		for text, scope, *n in marks:
			k = n[0] if n else 1
			at = -1
			for _ in range(k):
				at = src.index(text, at + 1)
			if at == 0:
				out.append(tok + ' <- ' + scope)
				continue
			out.append(tok + ' ' * (at - len(tok)) + '^' * len(text) + ' ' + scope)
	return out

def write(name, header, tok, lines):
	text = [tok + ' SYNTAX TEST "' + header + '"'] + case(tok, lines)
	with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name), 'w') as f:
		f.write('\n'.join(text) + '\n')

L = 'source.limbo'
write('syntax_test_limbo.b', 'Packages/Limbo/Limbo.sublime-syntax', '#', [
	('implement Hello;', [('implement', 'keyword.control.import'), ('Hello', 'entity.name.type')]),
	('include "sys.m";', [('include', 'keyword.control.import.include'), ('"sys.m"', 'string.quoted.double.include')]),
	('Hello: module', [('Hello', 'entity.name.type.module'), (':', 'punctuation.separator.declaration'), ('module', 'storage.type.module')]),
	('{', []),
	('\tinit:\tfn(nil: ref Draw->Context, args: list of string);', [
		('fn', 'storage.type'), ('nil', 'constant.language.nil'), ('ref', 'storage.modifier'),
		('->', 'punctuation.accessor.module'), ('list', 'storage.type'), ('string', 'storage.type.primitive')]),
	('};', []),
	('Point: adt {', [('Point', 'entity.name.type.adt'), ('adt', 'storage.type.adt')]),
	('\tx, y:\tint;', [('int', 'storage.type.primitive')]),
	('};', []),
	('MAXN: con 16r1F;', [('MAXN', 'variable.other.constant'), ('16r1F', 'constant.numeric.radix')]),
	('init(nil: ref Draw->Context, args: list of string)', [('init', 'entity.name.function')]),
	('{', []),
	('\ts := "a\\tb\\q";\t# a comment', [
		(':=', 'keyword.operator.assignment.declaration'), ('"', 'string.quoted.double punctuation.definition.string.begin'),
		('\\t', 'constant.character.escape'), ('\\q', 'invalid.illegal.escape'), (';', 'punctuation.terminator.statement'),
		('# a comment', 'comment.line.number-sign')]),
	("\tc := 'x';", [("'x'", 'string.quoted.single')]),
	("\td := '\\n';", [("'", 'string.quoted.single punctuation.definition.string.begin'), ("\\n", 'string.quoted.single constant.character.escape')]),
	('\tr := `raw', [('`raw', 'string.quoted.other.raw')]),
	('string`;', [('string`', 'string.quoted.other.raw')]),
	('\tx := 1.5e3 + 2;', [('1.5e3', 'constant.numeric.real'), ('2', 'constant.numeric.integer')]),
	('\tif(hd args != nil)', [('if', 'keyword.control'), ('hd', 'keyword.operator.word'), ('!=', 'keyword.operator.comparison')]),
	('\t\tspawn worker(<-ch);', [('spawn', 'keyword.control'), ('worker', 'entity.name.function.call'), ('<-', 'keyword.operator.channel')]),
	('\traise "fail:x";', [('raise', 'keyword.control')]),
	('\t} exception e {', [('exception', 'keyword.control.exception')]),
	('}', []),
])

write('syntax_test_inferno_sh', 'Packages/Limbo/Inferno Shell.sublime-syntax', '#', [
	('load std', [('load', 'support.function.builtin')]),
	("fn greet { echo hello 'it''s' $1 }", [
		('fn', 'storage.type.function'), ('greet', 'entity.name.function'), ('{', 'meta.block punctuation.section.braces.begin'),
		("'", 'string.quoted.single punctuation.definition.string.begin'), ("''", 'constant.character.escape.quote'),
		('1', 'variable.other')]),
	('for i in ${tl $*} {', [('for', 'keyword.control.loop'), ('i', 'variable.other.loop'), ('${', 'meta.substitution.builtin punctuation.definition.variable'), ('tl', 'support.function.builtin')]),
	('\tx = `{cat /dev/user} >[2] /dev/null', [('x', 'variable.other.assignment'), ('=', 'keyword.operator.assignment'),
		('`{', 'meta.substitution.command'), ('>[2]', 'keyword.operator.redirect')]),
	("\tif {~ $x ''} {echo none | wc}", [('if', 'keyword.control'), ('|', 'keyword.operator.pipe')]),
	('}', []),
])

write('syntax_test_mkfile', 'Packages/Limbo/mk.sublime-syntax', '#', [
	('<../../mkconfig', [('<', 'keyword.control.import'), ('../../mkconfig', 'string.unquoted.include')]),
	('TARG=\\', [('TARG', 'variable.other.definition'), ('=', 'keyword.operator.assignment'), ('\\', 'constant.character.escape.continuation')]),
	('\ta.dis\\', []),
	('', []),
	('%.dis:\t%.b', [('%', 'keyword.operator.pattern'), (':', 'punctuation.separator')]),
	('\tlimbo -o $target $stem.b', [('limbo -o $target $stem.b', 'meta.recipe'), ('target', 'variable.language')]),
	('<$ROOT/mkfiles/mkdis', [('<', 'keyword.control.import'), ('ROOT', 'string.unquoted.include variable.other')]),
	('$O.out:Q:\t$OFILES', [('O', 'entity.name.function.target variable.other'), ('Q', 'storage.modifier.attribute'), ('OFILES', 'meta.rule variable.other')]),
])
