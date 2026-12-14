# Ethereum Classic execution specifications

This repository holds the executable specification of the Ethereum Classic (ETC) forks and the tests for them. It produces test fixtures in the format used by Ethereum execution clients, which any ETC client can consume.

The specification and the test framework come from the Ethereum execution specifications ([EELS](https://github.com/ethereum/execution-specs)). This repository does not contain a copy of EELS, and it does not store the fork packages either. It records one EELS commit in `eels.toml`. Its tools check out that commit into a scratch directory, build each Ethereum Classic fork package there from the EELS fork packages and a recipe, and add the tests.

## Contents

| Path | What it holds |
| --- | --- |
| `recipes/` | One directory per ETC fork, with its specification as the EELS fork it starts from, the fork it follows and its changes, its lock and its `__init__.py`. See [Fork packages](#fork-packages). |
| `etc/` | Python modules with the rules Ethereum Classic does not share with Ethereum: rewards, Etchash, the difficulty bomb pause, the base fee pinned at 0 and the calldata floor of zero of Wasp. Recipes add them to the packages. |
| `eels_align/` | The alignment library, which builds a fork package from a recipe and an EELS checkout. |
| `framework/` | The ETC fork and transition definitions for the EELS test framework, a plugin for the EELS block validator, and pytest fixtures (`framework/etc_conftest.py`) that set the base fee of test environments to 0 for the forks with a base fee, whatever base fee a test sets. |
| `tests/<fork package>/` | Tests written for an ETC fork. They produce fixtures. Some are ported from the static fillers of `ethereum/tests`; the `ported_from` marker of such a test names the filler. Frontier and Homestead, whose packages come from EELS, have theirs in `tests/eth_frontier/` and `tests/eth_homestead/`, each with a README. |
| `tests/etc_spec/` | Unit tests of ETC rules that fixtures cannot reach, such as rules that apply only at high block numbers, and a check that the documentation of each fork agrees with its definitions. They produce no fixtures and test no client: see [its README](tests/etc_spec/README.md). |
| `upstream-tests.toml` | EELS tests that are reused for ETC forks, and how they are adapted. Data only, like the recipes: it names tests, forks and EIPs, and holds no code. |
| `upstream-tests.lock` | The test functions of each entry of `upstream-tests.toml`; the assembly fails when upstream adds or removes one. |
| `upstream/` | Files used by entries of `upstream-tests.toml`: the fork each upstream `ported_static` test applies from, and the adaptations of that suite. |
| `tools/etc.py` | The assembly tool. It is the entry point; the code is the package `tools/etc_assembly/`, and its tests are in `tools/tests/`. |
| `tools/ommers/` | The generator that writes the fixtures of the ommer tests. See [Ommer fixtures](#ommer-fixtures). |
| `tools/difficulty/` | The generator that writes the difficulty fixtures. See [Difficulty fixtures](#difficulty-fixtures). |
| `tools/fill_shard.py` | The pytest plugin that keeps the tests of one shard of the release fill. See [Continuous integration](#continuous-integration). |
| `tools/survey_ported_static.py` | Fills the upstream `ported_static` tests for every ETC fork and writes `upstream/ported_static.toml`. |
| `tools/survey_cost_cache_reset.py` | The pytest plugin of the survey that resets the cost caches of `Bytecode`. See [Known subtleties](CONTRIBUTING.md#known-subtleties). |
| `tools/check_conventions.py` | Checks the conventions of the files of this repository. See [Conventions](CONTRIBUTING.md#conventions). |
| `eels.toml` | The EELS repository and commit this repository is built against. |
| `.github/workflows/ci.yaml`, `.codecov.yaml`, `.coveragerc` | Continuous integration and coverage. |

## Requirements

Python 3.11 or newer, [uv](https://docs.astral.sh/uv/) and git.

## Usage

Fill fixtures for a fork:

```
tools/etc.py fill --fork Homestead tests/eth_homestead tests/etc_upstream --output $PWD/fixtures
```

Fill fixtures for a range of forks, including the transitions between them:

```
tools/etc.py fill --from Frontier --until Wasp tests/etc_upstream --output $PWD/fixtures
```

`fill` assembles the scratch checkout in `.eels/` and runs the EELS `fill` command there. Every argument after `fill` is passed to it unchanged, and `--chain-id 61` is added unless a chain identifier is given. Paths are relative to `.eels/`, so the examples write the fixtures into `$PWD/fixtures`, the directory `fixtures/` of this repository. [How the assembly works](CONTRIBUTING.md#how-the-assembly-works) shows where the material of this repository is placed there.

The upstream tests listed in `upstream-tests.toml` are copied into `.eels/` and adapted to the Ethereum Classic forks from the data in that file (see [Reuse an upstream test](CONTRIBUTING.md#reuse-an-upstream-test)). The upstream test files in `.eels/` are not changed.

The assembly also appends one import line to `forks.py` and one to `transition.py` in the framework, so that it finds the ETC definitions. These two lines are the only changes made to EELS files.

The fork packages are built into `.eels/` at every assembly. Locally, framework files and tests are symlinked into `.eels/`, so edits are made in this repository. `--copy` copies them instead:

```
tools/etc.py fill --copy ...
```

Run the unit tests:

```
tools/etc.py run uv run pytest tests/etc_spec
```

Import the blocks of the blockchain fixtures with the specification, as a client would, using the EELS block validator:

```
tools/etc.py validate $PWD/fixtures -n 8
```

Arguments after the fixtures directory are passed to pytest. The fixtures directory of `validate`, `package` and `merge` is relative to the current directory, not to `.eels/`. A fixture fails if a valid block is rejected, an invalid block is accepted, or the final state differs from the fixture's.

Write the fixtures of the ommer tests into the same output directory, for all forks or for a range of them (see [Ommer fixtures](#ommer-fixtures)):

```
tools/etc.py ommers --output $PWD/fixtures
tools/etc.py ommers --from Frontier --until Homestead --output $PWD/fixtures
```

As with `fill`, the output path is relative to `.eels/`, and `--chain-id 61` is added unless a chain identifier is given.

Write the difficulty fixtures (see [Difficulty fixtures](#difficulty-fixtures)) into the same directory, or check that the files of a directory are those the generator writes:

```
tools/etc.py difficulty --output $PWD/fixtures
tools/etc.py difficulty --output $PWD/fixtures --check
```

Run `difficulty` after `fill` and `ommers`. The command takes no fork range: it always writes the files of every fork with an activation block, as the block range of a fork depends on the next one.

Other commands:

```
tools/etc.py fetch               # check out the pinned EELS commit in .eels/
tools/etc.py assemble [--copy] [--keep-going] [--strict]
                                 # assemble only; --keep-going reports
                                 # every failing step at once; --strict
                                 # fails on a lock warning, as CI does
tools/etc.py run <command...>    # assemble, then run a command in .eels/
tools/etc.py lock                # assemble, and write the locks of the
                                 # recipes and of the upstream tests
tools/etc.py package [--output DIR] <fixtures directory>
                                 # write the fixtures tarball and its
                                 # checksum (see Continuous integration)
tools/etc.py shards [--tests-per-shard N] <collected tests>
                                 # plan the shards of the release fill
                                 # (see Continuous integration)
tools/etc.py merge [--copy] --output DIR <shard directory...>
                                 # assemble, move the fixtures of the
                                 # shards into DIR, and write its index
tools/etc.py clean               # undo the assembly and discard edits in .eels/
```

The examples of this section, with those above, name every command of `tools/etc.py` and every option it defines; `tools/tests/test_readme_commands.py` checks them, and the usage in the docstring of `tools/etc.py`, against the tool.

## Ommer fixtures

Ethereum Classic is proof of work, so the ommer rules are consensus rules of every fork: a block includes at most two distinct ommers, each a valid header one to six blocks older than the block, whose parent is an ancestor of the block other than its parent, and which is neither an ancestor of the block nor an ommer of one of the seven blocks before it. The miners of the block and of its ommers are paid for them. The EELS specification has these rules, but the EELS test framework does not build blocks with ommers: the ommers of a test block never reach its transition tool, and `fill` writes every block without ommers. The `ethereum/tests` ommer suites were not ported to EELS.

The ommer tests are therefore written outside `fill`. They are Frontier rules, so the tests are in `tests/eth_frontier/ommers/`, and the generator that runs them is in `tools/ommers/`. Both use the public pieces of the EELS testing framework, which this repository does not change. [Add an ommer test](CONTRIBUTING.md#add-an-ommer-test) describes these files.

The fixtures have the `blockchain_test` format of `fill`. Each test is written to `blockchain_tests/for_<fork>/eth_frontier/ommers/cases/<test>.json`, where `fill` would write a test of that module, next to the filled tests, and the index of the output directory (`.meta/index.json`), which the release tarball leaves out, is written again to list them. The release tarball and clients take them like the other blockchain fixtures, and `tools/etc.py validate` imports them with the specification.

The tests are those of the `ethereum/tests` suites `bcUncleTest`, `bcUncleHeaderValidity` and `bcUncleSpecialTests`, without the checks of the proof of work of an ommer, as the fixtures are run without proof of work. Their rewards are those of the first era of ECIP-1017, as fixture chains end long before block 5,000,001, where the second era starts; the later eras are tested in `tests/etc_spec/test_rewards.py`. The headers of Wasp have the base fee of EIP-1559, 0 in every header (ECIP-1131), so its ommers carry one. An ommer is validated under the rules of its own number, so a block of Wasp can include an ommer numbered before the activation block, without a base fee, and such an ommer that breaks a header rule of Spiral is invalid. The generator also writes blocks of Wasp whose body has a list of withdrawals, which Wasp rejects and which `fill` cannot write.

## Difficulty fixtures

The difficulty of a block is a function of its number, its timestamp and the timestamp, difficulty and ommers of its parent. Blockchain fixtures reach it only at low block numbers, and the difficulty bomb grows from block 200,000 on, so a fixture chain that starts at block 0 does not exercise it. The EELS test framework has no difficulty tests, so the fixtures are written outside `fill`, by `tools/difficulty/`, in the format of the difficulty tests of `ethereum/tests`.

The expected value of every vector is the return value of `calculate_block_difficulty` of the fork package that is active at the block. The generator has no difficulty arithmetic of its own, so a fixture cannot disagree with the specification. The inputs are the values of `tests/eth_frontier/difficulty/vectors.py`, chosen at the boundaries of the rules: the minimum difficulty and its neighbours, the remainders of the parent difficulty modulo the divisor of the adjustment, every step of the time difference up to and beyond its floor, parent difficulties wider than 64 bits, parent timestamps wider than 31 bits, and every edge of a bomb period. Every vector is written with and without ommers in the parent, also for the forks where the ommers have no effect.

The block numbers are those of mainnet, and each fork has one file for the blocks where it is active, from its activation block to the block before the next one; the last fork gets the next million blocks. The files are

```
difficulty_tests/for_<fork>/difficulty.json
```

and each holds `difficulty`, the test name, with an `_info` entry and the network, and under the network every vector by name. A name says its inputs, such as `block1150000-difficulty133119-seconds1-ommers1`, with `-parenttime<t>` added when the parent timestamp is not 1,000,000. The fields are `parentTimestamp`, `parentDifficulty`, `parentUncles` (0x0 or 0x1: whether the parent has ommers), `currentTimestamp`, `currentBlockNumber` and `currentDifficulty`, all hexadecimal.

Every activation block is covered from both sides: the last block of a fork and the first block of the next one are vectors of their files. A fork without an activation block gets no file, and the generator prints its name. Wasp has no activation block, so it gets no file, and Spiral, the last fork with one, keeps the next million blocks.

The specification clamps the difficulty to the minimum after it adds the bomb. A client that clamps first and adds the bomb after gets another result where the clamp binds and the bomb is not zero, which no mainnet block reaches (see "Minimum difficulty" in [Known subtleties](CONTRIBUTING.md#known-subtleties)). The fixtures leave out the inputs where the two orders differ: an input is left out at a block where the bomb adds something when the specification gives the minimum for the same input at block 1, where there is no bomb.

## Using the fixtures in a client

The fixtures of a release are attached to the GitHub release of its tag, `tests@v<version>`, as `fixtures.tar.gz`, with its SHA-256 checksum in `fixtures.tar.gz.sha256`, which `sha256sum -c fixtures.tar.gz.sha256` checks. The tarball holds one directory, `fixtures/`, with `blockchain_tests/`, `state_tests/` and `difficulty_tests/`, `eels.toml`, which records the EELS commit the fixtures were filled with, and `LICENSE` and `NOTICE`, the license of this repository and the notices of the material the fixtures derive from. It has no index (`.meta/index.json`). The EELS `consume` command indexes a directory that has none, and the difficulty fixtures cannot be indexed, so give it `fixtures/blockchain_tests` or `fixtures/state_tests`.

A fork without an activation block is developed on a branch of its own, `forks/<fork>`, named after its package, and its fixtures are attached to pre-releases, whose tags are `tests-<fork>@v<version>`. The fixtures of a pre-release cover the forks of `main` and the fork of the branch, and a later pre-release can change them. A devnet of the fork has a branch `devnets/<fork>/<n>` and pre-releases with tags `tests-<fork>-devnet@v<n>.<minor>.<patch>`, whose major version is the number of the devnet. [Develop a fork without an activation block](CONTRIBUTING.md#develop-a-fork-without-an-activation-block) gives the steps.

The fixtures have the formats of the EELS fixtures. Their networks are named after the fork classes of `framework/etc_forks.py`, and transitions after the transition classes of `framework/etc_transition.py`. Frontier and Homestead keep the EELS names, `Frontier` and `Homestead`, and the transition between them, defined in `framework/etc_transition.py`, is `FrontierToHomesteadAt5`. A client maps these names to its own configurations in its test harness, as it does for the networks of the EELS fixtures. The forks and their activation blocks are listed in [Forks](#forks).

Fixtures use the Ethereum Classic chain identifier, 61.

The state fixtures have no field for the hash of the parent block. The cases of `tests/phoenix/stRandom/test_random_statetest101.py` use `BLOCKHASH(0)`, which the test sets to `0x5e20a0453cecd065ea59c37ac63e079ee08998b6045136a8ce6635c7912ec0b6`; a client gives the same value from its own harness for these cases.

The difficulty fixtures differ in the meaning of the network. In every other format the network is the fork active from block 0. In a difficulty fixture it is the fork that is active at `currentBlockNumber` on mainnet, and the vectors run with the mainnet schedule, not with that fork activated at block 0: the difficulty bomb is computed from absolute block numbers. A client maps each network name of these files to its mainnet configuration, and can check that the block is in the range its own configuration gives that fork.

## Continuous integration

`.github/workflows/ci.yaml` runs on every push to `main` or to a branch `forks/<fork>` or `devnets/<fork>/<n>`, every pull request, every release tag (`tests@v<version>`) and pre-release tag (`tests-<fork>@v<version>` or `tests-<fork>-devnet@v<version>`), and every manual run:

- static checks: the conventions of the repository (`tools/check_conventions.py`, see [Conventions](CONTRIBUTING.md#conventions)), the assembly with `--strict`, so a fork package that differs from its lock even in documentation or comments alone fails, ruff and mypy, and the tests of the alignment library and of the tools;
- the unit tests, including the slow ones;
- the ommer fixtures of every fork, imported with the specification;
- the difficulty fixtures, written twice, the second time with `--check`.

For a pull request that changes the EELS commit of `eels.toml`, it also writes the report of `python -m eels_align drift` from the EELS commit of the base branch to that of the pull request into the summary of the run (see [Updating EELS](CONTRIBUTING.md#updating-eels)). The report is informational and does not fail the run: a difference that the locks do not record already fails the assembly.

For a push to `main` or to a branch `forks/<fork>` or `devnets/<fork>/<n>`, which is how a pull request is merged, for a release or pre-release tag, and when the workflow is run by hand, it also runs:

- the fill of every test for every fork, from Frontier to the last fork of this repository, and the ommer fixtures of the same forks, written into the same directory;
- the validation of every blockchain fixture, the ommer fixtures included, with the specification (`tools/etc.py validate`);
- the difficulty fixtures, written into the same directory after the validation, as they have no `info` field for the index of the directory;
- coverage of the fork packages over the fill, the unit tests and the validation, uploaded to Codecov (`.codecov.yaml`). Coverage is measured and uploaded only on these runs, not for a pull request, so its statuses on Codecov are informational.

The fill takes too long for one job of a GitHub-hosted runner, which stops after six hours, so it is split into shards that run in parallel, in three jobs:

- `plan` lists the tests of the whole fill (`fill --collect-only -q`) and runs `tools/etc.py shards` on the list, which gives the number of shards: one per 20,000 tests, or per the number given with `--tests-per-shard`.
- `fill`, once per shard, fills the same forks and test paths as the others with the pytest plugin `tools/fill_shard.py`, whose `--shard I/N` keeps the tests of shard I of N. The tests of one test function for one fork, a transition fork being a fork of its own, are in one shard, so each fixture file is written by one shard only; the shards are chosen from the collected tests, so that they have about the same number of tests. The shard then validates its own blockchain fixtures, with coverage, and uploads its fixtures and its coverage data.
- `combine` writes the ommer fixtures and validates them, moves the fixtures of every shard and the ommer fixtures into one directory with `tools/etc.py merge`, which fails if a shard of the plan is missing or did not finish, or if two shards write one file with different contents, and writes the index of the directory with the EELS `genindex`. It then combines the coverage of the shards with that of the unit tests and of the validation of the ommer fixtures, writes the difficulty fixtures, and uploads the fixtures and the coverage.

The fixtures are uploaded as the `fixtures` artifact of the run, with `eels.toml`, which records the EELS commit they were filled with, and `LICENSE` and `NOTICE`. For a tag, the fixtures are also attached as `fixtures.tar.gz` to the release of the tag, with its SHA-256 checksum in `fixtures.tar.gz.sha256`, which the summary of the run also shows. Release tags are named `tests@v<version>`, for example `tests@v0.1.0`; the EELS release tags have the same form, but they are tags of the EELS repository. If the tag has no release, a draft release is created, whose notes name the EELS commit; for a pre-release tag, the release is marked as a pre-release. A later run for the tag replaces the files and the notes of a draft; for a published release, it fails and leaves the release as it is. [Cut a release](CONTRIBUTING.md#cut-a-release) gives the steps.

The tarball is reproducible: the same fixtures always give the same bytes, so anyone can rebuild it from the same commit and compare checksums. To rebuild it, fill the tests of `tests/etc_upstream` and of every directory of `tests/` but `tests/etc_spec`, from Frontier to the last fork, into `$PWD/fixtures`, write the ommer fixtures and then the difficulty fixtures into it, copy `eels.toml`, `LICENSE` and `NOTICE` into it, and run `tools/etc.py package fixtures` in the root of the repository, which leaves out `fixtures/.meta` and writes `fixtures.tar.gz` and its `.sha256` into the current directory (`--output DIR` chooses another one).

## Forks

| Fork | Class and fixture network | Package | Block |
| --- | --- | --- | ---: |
| [Frontier](https://github.com/ethereum/execution-specs/tree/391d8a05d5cb182542ac7e7330c858b6ee03f990/src/ethereum/forks/frontier) | `Frontier` | `frontier`, from EELS | 0 |
| [Homestead](https://github.com/ethereum/execution-specs/tree/391d8a05d5cb182542ac7e7330c858b6ee03f990/src/ethereum/forks/homestead) | `Homestead` | `homestead`, from EELS | 1,150,000 |
| [Gas Reprice](recipes/gas_reprice/spec.toml) | `GasReprice` | `gas_reprice` | 2,500,000 |
| [Die Hard](recipes/die_hard/spec.toml) | `DieHard` | `die_hard` | 3,000,000 |
| [Gotham](recipes/gotham/spec.toml) | `Gotham` | `gotham` | 5,000,000 |
| [Defuse Difficulty Bomb](recipes/defuse_difficulty_bomb/spec.toml) | `DefuseDifficultyBomb` | `defuse_difficulty_bomb` | 5,900,000 |
| [Atlantis](recipes/atlantis/spec.toml) | `Atlantis` | `atlantis` | 8,772,000 |
| [Agharta](recipes/agharta/spec.toml) | `Agharta` | `agharta` | 9,573,000 |
| [Phoenix](recipes/phoenix/spec.toml) | `Phoenix` | `phoenix` | 10,500,839 |
| [Thanos](recipes/thanos/spec.toml) | `Thanos` | `thanos` | 11,700,000 |
| [Magneto](recipes/magneto/spec.toml) | `Magneto` | `magneto` | 13,189,133 |
| [Mystique](recipes/mystique/spec.toml) | `Mystique` | `mystique` | 14,525,000 |
| [Spiral](recipes/spiral/spec.toml) | `Spiral` | `spiral` | 19,250,000 |
| [Wasp](recipes/wasp/spec.toml) | `Wasp` | `wasp` | not scheduled |

Frontier and Homestead are the first two forks of Ethereum Classic. Ethereum shares them, so their packages and classes are those of EELS, and they keep the EELS names. At block 1,920,000, during Homestead, Ethereum left this chain with the DAO fork (EIP-779). Ethereum Classic kept the chain and its rules: Homestead runs unchanged up to Gas Reprice. No fixture covers that block: the chain of a test starts at block 0, as clients can refuse a genesis block with another number. Transitions are named after the two forks and the activation block, for example `GasRepriceToDieHardAt5`.

Wasp adopts EIP-1153, EIP-5656, EIP-6780 and EIP-7702 (ECIP-1132), and EIP-1559 with the base fee pinned at 0 in every block and an elasticity multiplier of 1 (ECIP-1131). It does not adopt EIP-3198, EIP-4844 or EIP-7623. It has no activation block: the `FORK_CRITERIA` of its package is `Unscheduled`, as for the EELS forks under development, and its framework class is not deployed, so a fill includes it only when `--until` names it; `tools/etc.py ommers` includes it unless `--until` names an earlier fork. Its tests activate it at block 5, after Spiral, or from the genesis block.

Each built package has a `PROVENANCE.toml` that records, for every file, the EELS fork it comes from and the changes applied to it.

## Fork packages

Each fork has one directory, `recipes/<package>/`: `spec.toml`, its specification as data, with every change tied to the EIP or ECIP it stands for; `eels.lock`, the digests of every file of the built package and of the EELS modules and framework EIP classes it depends on (see [Locks](recipes/README.md#locks)); and `__init__.py`, the documentation of the fork and its activation block. New rules, which no EELS fork has, are Python modules in `etc/`. To read a recipe as sentences:

```
python3 -m eels_align explain recipes/<package>/spec.toml
```

[recipes/README.md](recipes/README.md) describes the format.

## License

[Apache License 2.0](LICENSE). [NOTICE](NOTICE) gives the notices of the material this repository derives from: the MIT License of `ethereum/tests`, and CC0 1.0 Universal of EELS.
