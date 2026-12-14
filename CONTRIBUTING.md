# Contributing

Tests and specification changes are contributed by pull request.

## Set up

Install Python 3.11 or newer, [uv](https://docs.astral.sh/uv/) and git. The first command of `tools/etc.py` that needs the EELS checkout, `fetch` or any command that assembles, checks out the EELS commit from `eels.toml` into `.eels/`.

## Conventions

CI checks these conventions on every push to `main` and every pull request with `tools/check_conventions.py`, which needs only Python and git. Run it from the root of the repository:

```
python3 tools/check_conventions.py
```

- No tracked text file contains an em dash (U+2014).
- In Markdown files, a paragraph or a list item is one line, however long: lines are not wrapped by hand. Code blocks, tables, headings, HTML, block quotes, rules, link definitions and lines that end in a hard break are left as they are.
- A relative link of a Markdown file names a tracked file or directory, and its anchor, in the same file or in another Markdown file, names a heading of that file, by the slug GitHub gives it.

The examples of `tools/etc.py` in README.md, and the usage in its docstring, name every command of the tool and every option that it, `tools/ommers/` and `tools/difficulty/` define, and no other command or option of those; the arguments that `fill`, `run` and `validate` pass on belong to the programs they run. The examples in this file name commands and options of the tool too. `tools/tests/test_readme_commands.py` checks them all.

## How the assembly works

Every command of `tools/etc.py` that runs in `.eels/` assembles the checkout first. The assembly places the material of this repository as follows:

| In this repository | In `.eels/` |
| --- | --- |
| `recipes/<name>/` | `src/ethereum/forks/<name>/`, built |
| `framework/etc_forks.py` | `packages/testing/src/execution_testing/forks/forks/etc_forks.py` |
| `framework/etc_transition.py` | `packages/testing/src/execution_testing/forks/forks/etc_transition.py` |
| `framework/etc_json_loader.py` | `tests/etc_json_loader.py` |
| `framework/etc_conftest.py` | `tests/conftest.py` |
| `tests/<dir>/` | `tests/<dir>/` |
| entries of `upstream-tests.toml` | `tests/etc_upstream/<path below tests/>` |

The assembly fails if a fork package, a test directory or a file it places already exists in the checkout, or if a fork or transition class has the name of one that the framework module it is imported into already defines. No file or class of EELS is overwritten or replaced.

## Add a test

1. Put the test under the directory of the fork that introduces the rule it checks: `tests/<fork package name>/`, or `tests/eth_frontier/` for Frontier and `tests/eth_homestead/` for Homestead, whose packages and `tests/frontier/` and `tests/homestead/` come from EELS. Each directory needs an `__init__.py`.
2. Mark it with the first fork it applies to, using the fork's class name:

   ```python
   @pytest.mark.valid_from("Homestead")
   ```

   A test for the activation of a fork uses `@pytest.mark.valid_at_transition_to("Homestead")`.
3. Write the test with the EELS test framework. Its documentation is in the EELS repository under `docs/`.
4. Fill it:

   ```
   tools/etc.py fill --fork Homestead tests/eth_homestead --output $PWD/fixtures
   ```

   Filling runs the test against the specification. A test that fails to fill has found a difference between the test and the specification.

## Reuse an upstream test

Add an entry to `upstream-tests.toml`. The comments at the top of that file describe the keys. Then run `tools/etc.py lock`, which records the tests of the entry in `upstream-tests.lock`, and commit that file with the entry: the assembly fails when the tests of an entry differ from the lock, so a test added or removed upstream is reviewed before it is filled. The file holds data only: entries name tests, forks, EIPs and files, and never contain code. An adaptation that needs new logic goes into the adapter, `tools/etc_assembly/adapter/`, with a test in `tools/tests/`, or into a file of this repository added with `files`.

A relative import that leaves the copied suite needs no entry: the assembly makes it absolute, so it names the upstream module, and fails if that module does not exist.

Ethereum Classic forks are ordered after Homestead and after each other, but not before or after any later Ethereum fork. A test that names such an Ethereum fork gets the wrong answer for them:

- A validity marker such as `valid_from("Byzantium")` leaves them out. Map the fork in `markers` to the Ethereum Classic fork that adopted the same change. If no Ethereum Classic fork has it, list the fork in `not_for_etc`. A case of a parametrized test whose marks start it at such a fork is then removed from the copy.
- An upper bound such as `valid_until("Berlin")` or `valid_before("EIP1559")` also leaves them out. Map it, or, when no Ethereum Classic fork has the change, remove it from that test with a `drop_bound` entry, which names the file, the test, the marker and the reason.
- A comparison in the test body, such as `fork >= SpuriousDragon` or `Byzantium <= fork < Berlin`, is false for them. Find the EIP each fork stands for there and add it to the `gates` of the entry.
- A comparison with an Ethereum fork held in a variable, such as `fork < self.from_fork` or a module constant, is handled by a `variable_gate` entry: it names the function, the variable, and the EIP that each fork the suite gives the variable stands for. Where a fork stands for another EIP in one function, list that function in `sites` with the EIP.

The assembly fails on any reference to an Ethereum fork after Homestead that none of these cover, so nothing is left out silently. It also fails on an entry whose test, marker, function or comparison is no longer there. A test that cannot be adapted gets a `skip` with the reason, which leaves it out of the copy.

Two more entries change one named test, with a reason:

- `unskip` removes a skip mark that upstream defines in the file as a constant, such as `STORAGE_ONLY_ACCOUNT_SKIP`, when the rule it waits on is defined for Ethereum Classic. The test is filled and checked as any other.
- `move_start` makes a test start at another fork when its upstream start is not the fork of a change it needs, such as a test marked `valid_from("Cancun")` that only needs `REVERT`.

Ethereum Classic runs Frontier and Homestead as Ethereum does, so the fixtures start at Frontier, and a reused test that applies to them needs no entry for them.

Fill the reused tests and check that they pass for every Ethereum Classic fork they apply to.

### The ported static tests

The upstream `tests/ported_static` tests are ported from the static tests of `ethereum/tests`. Upstream, they apply from Cancun and check the results expected for Cancun. For the forks of Ethereum Classic, Frontier and Homestead included:

- `upstream/ported_static/expectations.py` makes the expected results for Cancun apply to them: the copied tests import it in place of the upstream `post_state_resolution` module.
- `upstream/ported_static/conftest.py` drops the block header fields they lack from the environment of a test, with `Environment.for_fork`.
- `upstream/ported_static.toml` lists the fork each test file applies from: the first fork from which it passes for every later fork. A file that does not pass for the last fork is left out, with its first failure.

`tools/survey_ported_static.py` fills every file for every fork and writes the table. A file that passes for a fork before its start fork, but not for a fork in between, is listed in a comment of the table for review.

## Add an ommer test

`fill` cannot build blocks with ommers, so the ommer tests are not pytest tests: they are functions in `tests/eth_frontier/ommers/cases.py`, whose fixtures `tools/etc.py ommers` writes (see [Ommer fixtures](README.md#ommer-fixtures)). The file name does not start with `test_`, so `fill` does not collect it.

The files:

| File | Content |
| --- | --- |
| `tests/eth_frontier/ommers/cases.py` | The tests. Each is a function whose docstring states the rule it checks; it builds a chain, gives blocks ommers, and states the expected rewards or the exception of its last block. |
| `tools/ommers/chain.py` | The chain the tests build. Each block and each ommer header is built by the EELS transition tool, with the specification of the fork active at its number, and the transition tool is given the ommers of the block, so it pays their rewards. The chain is written with the EELS fixture models; the RLP of a block is encoded from the encoded header and ommers, as the fixture model of a block cannot encode ommer headers. |
| `tools/ommers/__main__.py` | Runs every test for every selected fork, and for the transitions to the forks named in `cases.py`, and writes the fixtures. |

`tools/etc.py ommers` runs the generator from this repository in the environment of the EELS checkout, where the assembly places the tests like the other directories of `tests/`.

1. Declare the test with `@ommer_test()`, and its parameters, if any, as keyword arguments with their values: `@ommer_test(depth=range(1, 7))`. A test applies to every fork, or, with `only_if`, to the forks for which a function of the fork class returns true: `@ommer_test(only_if=has_base_fee)` applies to the forks with the base fee of EIP-1559. A test of a fork activation uses `@ommer_test(at_transition_to=TRANSITIONS)`, and `TRANSITIONS` names the forks whose activation changes a rule that ommers follow; `at_transition_to=WASP` names Wasp alone, for the ommers numbered before its activation block.
2. Write its docstring: the rule the test checks.
3. Build the chain with the `Chain` it receives: `chain.mine(n)` adds `n` empty blocks, `chain.ommer(n)` returns a header built on the canonical block `n`, with header fields replaced by keyword arguments, and `chain.block(*ommers)` adds a block with those ommers, and `chain.block(withdrawals=[...])` a block whose body also has a list of withdrawals, which `fill` cannot write. A valid test states the expected balances of the miners with `chain.expect`. An invalid test ends with `chain.block(..., exception=...)`, a block that breaks the rule of the test and no other.
4. Write the fixtures and import them with the specification:

   ```
   tools/etc.py ommers --output $PWD/ommer-fixtures
   tools/etc.py validate $PWD/ommer-fixtures
   ```

   Writing them checks the expected balances. The import fails if a valid block is rejected or an invalid block accepted.

## Add a difficulty test

The difficulty fixtures are written by `tools/difficulty/` from the values in `tests/eth_frontier/difficulty/vectors.py` (see [Difficulty fixtures](README.md#difficulty-fixtures)). The expected values come from the specification, so a test is a set of inputs and nothing else. The difficulty fixtures have no `info` field, so the fixture index of the EELS framework cannot read them. `fill`, `ommers` and `merge` write that index, so `difficulty` runs after them, and the index of the directory is not written again afterwards.

1. Add the values to the constants of `vectors.py`. Each constant has a docstring that says the boundary its values cover: say which rule the new values are for.
2. Write the fixtures twice, and check that the two runs agree:

   ```
   tools/etc.py difficulty --output $PWD/difficulty-fixtures
   tools/etc.py difficulty --output $PWD/difficulty-fixtures --check
   ```

   `--check` fails on any difference, missing file or extra file.
3. A rule that a fork changes gets its own values with that fork, and a literal check, computed by hand, in the unit tests of `tests/etc_spec/`: the generator takes its expected values from the specification, so only a literal check guards against an error in the specification itself.

## Test a rule that fixtures cannot reach

Some rules apply only at block numbers no fixture reaches, such as the reward eras of ECIP-1017. Test them by calling the specification directly, in `tests/etc_spec/`:

```
tools/etc.py run uv run pytest tests/etc_spec
```

The fixtures are filled without proof of work, so the proof of work is tested here too, as are the ommer rules, which the ommer fixtures also check. Sealing a header and checking its proof of work share the hash of its fields, so `test_proof_of_work.py` also checks that hash against fixed values computed from an explicit list of fields, for both shapes of the header of Wasp.

The checks of the proof of work generate Ethash and Etchash caches and are marked `slow`. Select them with `-m slow`, or leave them out with `-m "not slow"`.

## Measure coverage

Coverage of the ETC fork packages comes from three runs: the fill, the unit tests, and the import of the blocks of the fixtures, the ommer fixtures included, by the block validator (which runs the block validation that the fill does not). A command run with `COVERAGE_PROCESS_START` measures every Python process it starts, from its start, with the options of `.coveragerc`, which also says why pytest-cov is not used. In bash:

```
export ETC_COVERAGE_PACKAGES=$(for d in recipes/*/; do basename "$d"; done | sed 's/^/ethereum.forks./' | paste -sd, -)
export COVERAGE_RCFILE=$PWD/.coveragerc COVERAGE_FILE=$PWD/.coverage
START=COVERAGE_PROCESS_START=$PWD/.coveragerc
env $START tools/etc.py fill --copy --from Frontier --until Wasp \
    tests/etc_upstream $(ls -d tests/*/ | grep -v etc_spec) \
    --output $PWD/fixtures -n 8
tools/etc.py ommers --copy --output $PWD/fixtures
env $START tools/etc.py run --copy uv run pytest tests/etc_spec
env $START tools/etc.py validate --copy $PWD/fixtures -n 8
tools/etc.py run --copy uv run coverage combine
tools/etc.py run --copy uv run coverage report
```

The last command prints the coverage of every ETC fork package.

Some lines cannot run in any fixture or unit test, and are left as they are, as in the EELS fork the packages come from:

- Code of later rules carried by the template: the transient storage functions in every fork before Wasp, the EIP-161 account functions before Atlantis, and `get_storage_original` before Phoenix.
- Checks that an earlier check makes unreachable, such as the ommer checks that a valid ommer header always passes, the call depth check of `process_message`, the length checks of the alt_bn128 point decoders, and the subgroup check of G1 points.
- Assertions on states the protocol never reaches, and `encode_account`, which nothing calls.
- From Agharta on, rules that need an empty account, which only blocks before Atlantis can create: the deletion of an empty coinbase and the RIPEMD160 exemption through a failed caller. The tests of these rules run at the activation of Atlantis.

## Change a fork package

The fork packages are built from `recipes/<package>/spec.toml`. [recipes/README.md](recipes/README.md) describes the format.

- To change what a fork takes from EELS, edit its `spec.toml`. A change is defined in the `spec.toml` of the fork that introduced it, and a change defined there applies to every later fork that lists it. Give each change the EIP or ECIP it stands for, a title and a reason. A fork that does not apply a change of the fork it follows lists it in `drop`, with the reason.
- To change a rule that only Ethereum Classic has, edit its module in `etc/`. A new rule gets a new module there, which a recipe adds to the package with `add` and connects with `import` or `compute`.
- To change the documentation or the activation block of a fork, edit `recipes/<package>/__init__.py`. The EIPs listed under "Changes" in its docstring must be those its class in `framework/etc_forks.py` enables, and the block named in the docstring of the class must be that of `FORK_CRITERIA`. `tests/etc_spec/test_fork_documentation.py` checks both.

Then write the locks and look at what changed in the built packages, which are in `.eels/src/ethereum/forks/`. A lock changes for every file whose code changed; a change of documentation or comments alone gives a warning and changes the lock when it is written again. The assembly goes on after such a warning, but CI assembles with `--strict`, which makes it an error, so a pull request brings every lock up to date:

```
tools/etc.py lock
```

Commit `spec.toml` and `eels.lock` together. The tests of the alignment library run with:

```
tools/etc.py run env PYTHONPATH=.. uv run pytest -c /dev/null -p no:cacheprovider ../eels_align/tests
```

The tests of the tools, which include the adapter of the upstream tests, run the same way, with the tools on the path:

```
tools/etc.py run env PYTHONPATH=../tools uv run pytest -c /dev/null -p no:cacheprovider ../tools/tests
```

## Updating EELS

The EELS commit is moved one EELS release tag (`tests@v*`, a tag of the EELS repository, not of this one) at a time, so that every difference is reviewed against the few EELS commits that made it. For each tag after the pinned commit, in order:

1. Make a checkout of the tag with the EELS history, which must hold the pinned commit. A worktree of a full clone serves for every tag:

   ```
   git clone https://github.com/ethereum/execution-specs.git ../eels-history
   git -C ../eels-history worktree add --detach ../eels-next <tag>
   ```

   For the next tag, `git -C ../eels-next checkout --detach <tag>`.
2. List what the tag changes in the fork packages, with the alignment library in the environment of `.eels/`, which any command of `tools/etc.py` sets up:

   ```
   cd .eels
   PYTHONPATH=.. uv run python -m eels_align drift ../recipes/*/spec.toml \
       --new ../../eels-next
   ```

   For each fork, the report lists every file of its package that differs from its lock, of every kind (`inherited`, `taken`, `own` or `changed`), whether its code or only its documentation or comments changed, and the modules of `src/ethereum` and the framework EIP classes the package depends on that differ. Under each, it lists the EELS commits between the pinned commit and the tag that touch the upstream files it comes from, with their subjects. With `--old` and a second checkout, it compares two EELS commits instead of the locks. A recipe whose steps no longer apply is reported as such, with every failing step. For a pull request that changes the EELS commit of `eels.toml`, CI writes this report, from the commit of the base branch to that of the pull request, into the summary of its run.
3. Review each code change: a rule that the Ethereum Classic fork shares is followed as it is, and a rule it does not share gets a change in the recipe, with its reason. A change to an `inherited` file matters as much as one to a `changed` file: the package runs it as EELS has it.
4. Change the commit in `eels.toml` to the commit of the tag, and in the links of Frontier and Homestead in the [fork table](README.md#forks) of the README, and assemble with `--keep-going`:

   ```
   tools/etc.py assemble --keep-going
   ```

   The assembly reports at once every step of a recipe that no longer applies, every package that differs in code from its lock, every entry of `upstream-tests.toml` whose adapted markers, comparisons or imports no longer match, and every test added or removed upstream in a listed suite. Fix the recipes and the entries, and run it again until only the lock differences that the review accepted remain.
5. Write the locks, and check that every file whose digest changes is in the report of step 2:

   ```
   tools/etc.py lock
   git diff --stat recipes upstream-tests.lock
   ```

6. Run `tools/survey_ported_static.py` and review the changes it makes to `upstream/ported_static.toml`.
7. Fill the tests and run the unit tests, as CI does, and commit `eels.toml` with the changes to the recipes, the entries and the locks.

## Open a pull request

CI checks a pull request with the static checks, the unit tests and the ommer and difficulty fixtures. The fill of every test and the validation of the fixtures run once the pull request is merged into `main`, or into a branch `forks/<fork>` (see [Continuous integration](README.md#continuous-integration)), so run them before opening the pull request. Fill the forks the change affects, with the transitions between them, and validate the fixtures:

```
tools/etc.py fill --from <first fork> --until <last fork> \
    tests/etc_upstream $(ls -d tests/*/ | grep -v etc_spec) \
    --output $PWD/fixtures -n 8
tools/etc.py ommers --from <first fork> --until <last fork> --output $PWD/fixtures
tools/etc.py validate $PWD/fixtures -n 8
```

A change to the tooling, the framework or a module of `etc/` affects every fork that uses it, from the first to the last fork of the repository.

## Cut a release

A release is a tag of this repository on `main`, named `tests@v<version>` with a version of the form `X.Y.Z`, such as `tests@v0.1.0`. EELS names its own release tags the same way, but those are tags of the EELS repository: [Updating EELS](#updating-eels) follows them, and this repository refers to EELS only through the commit of `eels.toml`.

1. Check that CI passed on the commit of `main` to release.
2. Tag it and push the tag:

   ```
   git tag -a tests@vX.Y.Z -m tests@vX.Y.Z main
   git push origin tests@vX.Y.Z
   ```

3. CI fills every test, validates the fixtures and, when the static checks and the fill pass, attaches `fixtures.tar.gz` and `fixtures.tar.gz.sha256` to a draft release of the tag, whose notes name the EELS commit. The summary of the run shows the checksum.
4. Review the draft, and publish it. A later run for the tag replaces the files and the notes of a draft. Once the release is published, a run for its tag fails and leaves the release as it is, so other fixtures get a new tag.

## Develop a fork without an activation block

A fork without an activation block is developed on a branch `forks/<fork>`, named after its package, and is merged into `main` by pull request once it has an activation block. EELS develops its forks the same way, on branches `forks/<name>`. Pull requests for the fork target its branch, and the branch is rebased on `main` when `main` changes. CI fills and validates every push to the branch, as it does for `main`.

The fixtures of the branch are published as pre-releases, with tags `tests-<fork>@v<version>` on the branch and versions of the form `X.Y.Z` of their own:

```
git tag -a tests-<fork>@vX.Y.Z -m tests-<fork>@vX.Y.Z forks/<fork>
git push origin tests-<fork>@vX.Y.Z
```

CI makes a draft release of the tag, marked as a pre-release, and the steps and rules of [Cut a release](#cut-a-release) apply to it.

A devnet of the fork runs the fork as it is at one commit. It gets a branch `devnets/<fork>/<n>` from `forks/<fork>`, numbered from 0, and its pre-releases are tagged on that branch as `tests-<fork>-devnet@v<n>.<minor>.<patch>`, whose major version is the number of the devnet, as EELS does for its devnets:

```
git branch devnets/<fork>/<n> forks/<fork>
git push origin devnets/<fork>/<n>
git tag -a tests-<fork>-devnet@v<n>.0.0 -m tests-<fork>-devnet@v<n>.0.0 devnets/<fork>/<n>
git push origin tests-<fork>-devnet@v<n>.0.0
```

A fix for the devnet is made on `forks/<fork>` and picked into the branch of the devnet, whose next pre-release raises the minor or the patch version. A change of the rules of the fork goes into the next devnet.

## Known subtleties

- **The cost cache of `Bytecode`.** The `Bytecode` of EELS stores the fork of a cost before it computes the cost, in `gas_cost`, `state_cost`, `execution_cost`, `refund`, `state_refund`. If the computation raises, the object keeps that fork with a partial value, and the next call with the same fork returns the partial value without raising: `Op.PUSH0.gas_cost(Paris)` raises "No gas cost defined for opcode: PUSH0" and the next call returns 0. Opcode objects such as `Op.PUSH0`, module constants and parametrize values live as long as the process, so the state passes to the later tests of the same worker. A normal `fill` is not affected, because any exception fails the run. The survey records every case and goes on, so a case that must fail could pass after an earlier case of the same worker raised. For that reason the fills of the survey load the plugin `tools/survey_cost_cache_reset.py`, which resets the cost caches of every `Bytecode` after each test that did not pass. A cost that raises fails its test, so the caches are clean again before the next test of the worker, and the tests that pass pay nothing. No test of `ported_static` catches the exception of a cost method.
- **Minimum difficulty.** The specification adds the difficulty bomb and then clamps the result to the minimum difficulty, as the Yellow Paper does. Clamping first and adding the bomb after gives another result only where the clamp binds and the bomb term is not zero. A comment of the specification notes that this does not happen on mainnet, where the difficulty is far above the minimum. The fixtures do not reach such blocks: the bomb term is zero before block 200,000, and the highest block of any blockchain fixture, ommer fixtures included, is 257. The difficulty fixtures do reach blocks with a bomb term, so they leave out the inputs for which the two orders differ: an input at a block with a bomb term is left out when the specification gives the minimum for the same input at block 1, where there is no bomb. A client that clamps first is therefore not detected by them.
- **Checks that fixtures cannot isolate.** Some header checks cannot be tested alone because a later check of the specification rejects the same block. A block header with a gas used above the gas limit is rejected by `validate_header`, and also by the later check that the gas used of the header equals the gas used by the transactions. The block fixture fails with either check, so removing the first one goes undetected. The ommer fixture `ommer_gas_used_above_gas_limit` does detect it, as the header of an ommer goes through `validate_header` and has no block to compare with. This means that a removed check can go undetected by fixtures, not that the specification is wrong.
- **The copies in the validator plugin.** `framework/etc_json_loader.py` copies the bodies of a few functions of the EELS block validator. `COPIES` records a hash of the source of each, and `check_copies` raises an error when the pinned EELS commit has another source. When it does, compare the new function with the copy that the message names, carry the upstream change into the copy, and record the new hash, which the message gives, in `COPIES`. The `--optimized` option of the validator is refused, as it patches EELS modules at run time.
- **The two appended lines.** The assembly appends `from .etc_forks import *` to the `forks.py` of the EELS test framework and `from .etc_transition import *` to its `transition.py`, so that the framework finds the fork and transition classes of this repository. They are the only change the assembly makes to an existing file of the EELS checkout; everything else it places is a new file, and it refuses to overwrite an existing one. `tools/etc.py clean` removes them.
- **Forks activate by block number.** A fork with an activation block is scheduled by block number, the transition classes activate at a block (block 5) and `tests/etc_spec/test_fork_documentation.py` compares the block of a fork class with `FORK_CRITERIA.block_number`. A fork that is not scheduled has `FORK_CRITERIA` set to `Unscheduled` and no block. Nothing in the tooling handles an activation by timestamp.
- **The base fee of Wasp.** Every block of Wasp, the genesis and the activation block included, has a base fee of 0 (ECIP-1131), which `base_fee_per_gas` in `etc/ecip1131.py` gives. The test framework gives the genesis block of a test, and the block of a state test, a base fee of 7 when the test sets none, and upstream tests often set one of their own, so `framework/etc_conftest.py`, placed at `tests/conftest.py`, gives them 0 for the forks of Ethereum Classic with a base fee, whatever the test sets: a state test or a genesis block with another base fee describes a state that no chain of the fork can reach. A test that needs a block with another base fee builds it as an invalid block with `rlp_modifier`, and a test whose results depend on another base fee is skipped in `upstream-tests.toml`, or, among the ported static tests, left out by the survey (`upstream/ported_static.toml`). The block validator rejects a fixture whose genesis has a base fee other than 0, which the conftest never writes. The framework builds the genesis block of the blockchain fixture of a state test itself, so the conftest fills state tests with a subclass of the spec type whose genesis block has a base fee of 0. An activation block gets 7 too unless the test sets its base fee, so the transition tests set it, and the ommer generator gives the genesis and the activation block the pinned base fee (`pinned_base_fee` in `tools/ommers/chain.py`).
- **The invalid header case with a base fee.** The `base_fee` case of `tests/eth_frontier/test_invalid_headers.py` adds a field that the fork does not have, so it is filled only until the last fork without a base fee, Spiral.
