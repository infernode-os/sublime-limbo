# sublime-limbo

[Limbo](https://infernode.io), the Inferno® shell and mk for
[Sublime Text](https://www.sublimetext.com), from the InferNode project.
The same languages as
[vscode-limbo](https://github.com/infernode-os/vscode-limbo),
[vim-limbo](https://github.com/infernode-os/vim-limbo) and
[notepadpp-limbo](https://github.com/infernode-os/notepadpp-limbo).

- **Limbo** (`.b`, or a file beginning `implement Name;`): highlighting
  that follows the native compiler's lexer: its keywords, radix numbers
  (`16r1F`), `` `raw strings` ``, character escapes with a bad one marked,
  module, adt and function names. Goto Symbol (Ctrl+R) lists the
  functions, modules and adts. Tools > Build checks the file with the
  native `limbo` and puts its errors on their lines; the `mk install`
  variant builds the directory.
- **The Inferno shell** (sh(1), sh-std(1)), for files beginning
  `#!/dis/sh`: `'quotes'` with `''`, `${hd $list}`, `` `{cmd} ``,
  `>[2=1]`, `fn`, `load std`.
- **mk** (mk(1)): `mkfile` and `mkconfig`, targets, attributes,
  recipes, `$target` and `$stem`.
- `#` comments toggled with Ctrl+/; indenting by blocks, with the arms of
  `case`, `alt` and `pick` at their block's level.

## Install

With Package Control, once it is listed: Package Control: Install
Package, then **Limbo**.

By hand: Preferences > Browse Packages..., and clone this repository
there as `Limbo`:

```bash
git clone https://github.com/infernode-os/sublime-limbo Limbo
```

A file named `mkfile-Linux` or the like, or a `.m` module interface, is
given its syntax from View > Syntax (or the status bar), as Sublime does
not choose one by a pattern in the name.

## Building

The build system runs the tree's native `limbo`, so `ROOT` (the tree)
must be set and the tree's tools (`Linux/amd64/bin`, `MacOSX/arm64/bin`,
...) on `PATH` in the environment Sublime is started from. Or copy
`Limbo.sublime-build` to your User package and set them under `"env"`.
Build them in the tree with `./makemk.sh`, then `mk install` in `lib9
libbio libmath libmp libsec limbo`.

## Changing it

The three `.sublime-syntax` files are made by `gen.py` from vscode-limbo's
TextMate grammars, so the two highlight alike; change the grammars there
and run

```bash
python3 gen.py path/to/vscode-limbo
```

The four rules TextMate writes with patterns inside a capture, which
Sublime has not, have their Sublime form in `gen.py`; it stops if one of
them changes.

## Tests

```bash
sh tests/run.sh path/to/vscode-limbo path/to/infernode
```

builds syntect, Sublime Text's syntax engine as a Rust library, and with
it runs the syntax tests in `tests/syntax_test_*` (Sublime's own format,
written by `tests/mktests.py`; Sublime runs them too) and loads every
Limbo, mk and Inferno shell file of the tree, as Sublime would choose its
syntax, checking that none ends inside a string or a block. It needs
Rust's `cargo`. `tests/tool/src/bin/syntest.rs` is syntect's own runner,
under its MIT licence.

## Releasing

Actions > Release > Run workflow, with the version (`1.0.1`): every test
runs on main, and if they pass the commit is tagged with the version.
Package Control looks for new tags and offers them to everyone who has
the package; there is nothing to upload.

Every night `nightly.yml` makes the syntaxes again from vscode-limbo's
main, and when they changed opens a pull request (`sync/vscode-limbo`)
with them, tested; merge it and release. It also runs the tests against
InferNode's master and keeps an issue labelled `canary` open while they
fail there.

## Notices

Inferno® Operating System, originally by Bell Labs (Lucent), then Vita
Nuova Holdings. InferNode is a fork of it by infernode-os.

Inferno and Limbo are registered trademarks of Vita Nuova Holdings
Limited in the USA and other countries. They are used here only to name
the language these files support. This is not made or endorsed by Vita
Nuova. InferNode™ and its logo are trademarks of Peter Finn.

MIT licensed. See [LICENSE](LICENSE).
