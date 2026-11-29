# SYNTAX TEST "Packages/Limbo/Limbo.sublime-syntax"
implement Hello;
# <- keyword.control.import
#         ^^^^^ entity.name.type
include "sys.m";
# <- keyword.control.import.include
#       ^^^^^^^ string.quoted.double.include
Hello: module
# <- entity.name.type.module
#    ^ punctuation.separator.declaration
#      ^^^^^^ storage.type.module
{
	init:	fn(nil: ref Draw->Context, args: list of string);
#      ^^ storage.type
#         ^^^ constant.language.nil
#              ^^^ storage.modifier
#                      ^^ punctuation.accessor.module
#                                       ^^^^ storage.type
#                                               ^^^^^^ storage.type.primitive
};
Point: adt {
# <- entity.name.type.adt
#      ^^^ storage.type.adt
	x, y:	int;
#      ^^^ storage.type.primitive
};
MAXN: con 16r1F;
# <- variable.other.constant
#         ^^^^^ constant.numeric.radix
init(nil: ref Draw->Context, args: list of string)
# <- entity.name.function
{
	s := "a\tb\q";	# a comment
#  ^^ keyword.operator.assignment.declaration
#     ^ string.quoted.double punctuation.definition.string.begin
#       ^^ constant.character.escape
#          ^^ invalid.illegal.escape
#             ^ punctuation.terminator.statement
#               ^^^^^^^^^^^ comment.line.number-sign
	c := 'x';
#     ^^^ string.quoted.single
	d := '\n';
#     ^ string.quoted.single punctuation.definition.string.begin
#      ^^ string.quoted.single constant.character.escape
	r := `raw
#     ^^^^ string.quoted.other.raw
string`;
# <- string.quoted.other.raw
	x := 1.5e3 + 2;
#     ^^^^^ constant.numeric.real
#             ^ constant.numeric.integer
	if(hd args != nil)
#^^ keyword.control
#   ^^ keyword.operator.word
#           ^^ keyword.operator.comparison
		spawn worker(<-ch);
# ^^^^^ keyword.control
#       ^^^^^^ entity.name.function.call
#              ^^ keyword.operator.channel
	raise "fail:x";
#^^^^^ keyword.control
	} exception e {
#  ^^^^^^^^^ keyword.control.exception
}
