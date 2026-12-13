# Recipes

Each fork has one directory, `recipes/<package>/`, with everything that describes it:

| File | Content |
| --- | --- |
| `spec.toml` | The specification of the fork: an EELS fork as the base, the fork it follows, and the changes to it. |
| `eels.lock` | The digests of every file of the built package, and of the EELS modules and framework EIP classes it depends on, as built from the pinned EELS commit. See [Locks](#locks). |
| `__init__.py` | The `__init__.py` of the package: the documentation of the fork and its activation block. |

The alignment library builds the package from `spec.toml`. The spec names an EELS fork as the base, the fork it follows, and lists changes. Each change is tied to the EIP or ECIP it stands for, has a title and a reason, and is made of steps. A file that no change names is the file of the base fork with the name of the fork replaced, and nothing else.

```toml
package = "defuse_difficulty_bomb"
base = "tangerine_whistle"
after = "gotham"
changes = ["EIP-155", "EIP-160", "ECIP-1017", "ECIP-1041"]

[drop]
ECIP-1010 = "ECIP-1041 removes the difficulty bomb, so there is no bomb to pause."
```

| Key | Meaning |
| --- | --- |
| `package` | Name of the package, which is also the name of the directory. |
| `base` | The EELS fork every file comes from unless a change says otherwise. |
| `after` | The fork this one follows: the package of another recipe, or an EELS fork that has no recipe, such as `homestead`, which applies no change. |
| `changes` | The changes to apply, in order. |
| `drop` | The changes of the `after` fork that this fork does not apply, each with the reason. |

A change is defined in the recipe of the fork that introduced it, the first fork of the chain that lists it. A recipe can use the changes it defines and those of the forks it follows, through `after`. Every change it defines must be listed in `changes`. A recipe defines a change of the chain again only for a fork that departs from it, such as the first fork to adopt an EIP that the forks before it left out: its definition replaces the one of the chain, for that fork and the forks that follow it. Every change listed by the `after` fork must be listed in `changes` or in `drop`, and `drop` can only name those changes.

A change is a table in a recipe:

```toml
[change.ECIP-1010]
title = "Difficulty bomb pause"
reason = """
Ethereum Classic paused the growth of the difficulty bomb between blocks
3,000,000 and 5,000,000, and delayed it by that length afterwards. The
number of bomb periods comes from a module of this repository.
"""
steps = [
    { add = "ecip1010.py", own = "etc/ecip1010.py" },
    { compute = "calculate_block_difficulty/num_bomb_periods", with = "bomb_periods", module = ".ecip1010", in = "fork.py" },
]
```

No step contains code. A step names files, EELS forks, and parts of a file by address:

| Address | Part |
| --- | --- |
| `NAME` | A top-level function, class or constant. |
| `Class.NAME` | A member of a class. |
| `TABLE[key]` | The entry of a dictionary. |
| `function/NAME` | The assignment to `NAME` inside a function. |
| `function/return`, `function/if#2` | A statement of a function by kind, and by position when there are several. |

A position counts the statements of that kind in the whole function, in source order, those inside nested blocks included: `function/if#2` is the second `if` from the top of the function, whether it is nested or not. An `elif` branch counts as an `if`.

A positional address (`#n`) names a statement only by where it is, so a reordering in EELS can make it name another statement while the step still applies. A positional address that changes code, in `remove`, `take`, `adopt` or `compute`, must carry `expect = TEXT`: the statement must contain that text, or the step fails. A note needs none, as it changes no code.

The steps:

| Step | Meaning |
| --- | --- |
| `{ files = [...], from = FORK }` | Take whole files from another EELS fork than the base. |
| `{ add = FILE, own = MODULE }` | Add a file of this repository to the package. |
| `{ take = [ADDRESS, ...], from = FORK, in = FILE }` | Take parts from the same file of another EELS fork. |
| `{ adopt = SYMBOL, between = [FORK, FORK], in = FILE }` | Apply to a symbol the change EELS made to it between two forks. `docstring = "ours"` leaves the docstring as it is; `resolve = "theirs"` takes the lines of the later fork where both changed. |
| `{ remove = [ADDRESS, ...], in = FILE, uses-in = [SYMBOL, ...] }` | Remove parts, and their uses in the listed symbols. A statement is removed with its uses in its function. A name the file imports is removed from its import. `branches-in = [SYMBOL, ...]` names symbols of `uses-in` where an `elif` branch whose only statement reads a removed name goes with its condition. |
| `{ rename = NAME, to = NAME, in = FILE, within = [SYMBOL, ...] }` | Read another name in place of a name, in the listed symbols. |
| `{ import = [NAME, ...], module = MODULE, in = FILE }` | Import names from a module, in place of the definition or import the file has, or for a name the file reads after a `rename`. |
| `{ compute = ADDRESS, with = FUNCTION, module = MODULE, in = FILE }` | Make an assignment, on one line or several, call a function of a module of the package, with the variables named like its parameters. |
| `{ remove-opcode = NAME }`, `{ take-opcode = NAME, from = FORK }` | Remove an instruction, or take it from another EELS fork: its number, table entry, function and the gas costs it uses. |
| `notes`, with `note`, `on`, `in`, `mode` | Replace or extend the comment above a statement; `mode = "append"` also adds one where there is none. |

`eels_align/steps.py` and `eels_align/prune.py` describe the steps and the rules of removal in full. To read a recipe as sentences:

```
python3 -m eels_align explain recipes/<package>/spec.toml
```

New rules, which no EELS fork has, are Python modules in `etc/`. A recipe adds a module to the package with `add` and makes the EELS code use it with `import` or `compute`. The modules are linted and type checked like any other code.

## Why this format

- The recipes are data. A reader learns what a fork changes, and why, without reading code, and a recipe cannot run anything.
- Steps name symbols instead of holding text to find and replace. They do not depend on line numbers or on the spelling of the EELS code, and a step fails when the symbol it names is gone or when it changes nothing.
- TOML and not YAML: TOML is read by the Python standard library, so the tools need no package before the EELS environment exists, and the other tables of this repository are TOML. It is also stricter, which matters here. A key given twice is an error in TOML and is silently overwritten by the YAML library of the EELS environment, which also reads the key `on` as the boolean true and guesses the type of unquoted values.
- New logic is Python in `etc/`, not text inside a recipe, so the tools that check code check it.

## Locks

A step fails when what it names is gone. EELS can also change in a way that a step still applies to, with another result, and a file that no step names can change with nothing failing. Each fork has a lock, `recipes/<package>/eels.lock`, with three tables:

- `[files]`: every file of the built package, with its kind: `inherited` (the file of the base fork, renamed, that no change names), `taken` (taken whole from another EELS fork with `files`), `own` (a file of this repository: the `__init__.py` of the recipe and the files added with `add`) or `changed` (changed by a step).
- `[modules]`: the modules of `src/ethereum` outside the fork packages that the package imports, directly or through each other, by path below `src/`. The modules of `etc/` are files of the package, so their imports are included.
- `[mixins]`: the EIP classes of the EELS test framework that the fork class of `framework/etc_forks.py` uses, those of the fork classes it derives from included, by path below the `eips` directory of the framework. The class of a fork is named after its package: `GasReprice` for `gas_reprice`.

Each file has two digests: `source`, of its text, and `code`, of its syntax tree without docstrings and other string statements (the tree has no comments). The assembly fails when a `code` digest differs, or a file is added, removed or of another kind, and names the files. A difference in `source` alone is a change of documentation or comments: the assembly goes on and prints a warning, unless it runs with `--strict`, as in CI, where the warning is an error. After reviewing the difference, write the locks again:

```
tools/etc.py lock
```

The lock of each recipe holds the modules and framework classes it depends on, so a recipe is checked alone, and a change to a shared module fails the lock of every fork that imports it.
