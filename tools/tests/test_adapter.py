"""
The adapter of the upstream tests: one test per key of
`upstream-tests.toml`, and for every rewrite of Python source, a comment
and a string that look like what is rewritten and must stay as they are.
"""

import shutil
import textwrap
from pathlib import Path

import pytest
from etc_assembly import adapter
from etc_assembly.assemble import place_own_tests
from etc_assembly.layout import FRAMEWORK_DIR, AssemblyError, Layout, Problems
from etc_assembly.suites import (
    place_suite,
    place_upstream_tests,
    upstream_tests,
)

FORKS_PY = """
class Frontier(BaseFork): ...
class Homestead(Frontier): ...
class Berlin(Homestead): ...
class London(Berlin): ...
class Cancun(London): ...
class Amsterdam(Cancun): ...
"""
ETC_FORKS_PY = """
from . import eips

class Magneto(Homestead, eips.EIP2929): ...
class Mystique(Magneto, eips.EIP3529): ...
"""


def dedent(text: str) -> str:
    """Return a source text without its common indentation."""
    return textwrap.dedent(text).lstrip("\n")


@pytest.fixture
def layout(tmp_path: Path) -> Layout:
    """A repository and an EELS checkout with what the adapter reads."""
    root, eels = tmp_path / "root", tmp_path / "eels"
    (root / "framework").mkdir(parents=True)
    (root / "framework" / "etc_forks.py").write_text(ETC_FORKS_PY)
    framework = eels / FRAMEWORK_DIR
    (framework / "eips").mkdir(parents=True)
    (framework / "forks.py").write_text(FORKS_PY)
    for eip in (2929, 3529, 6780):
        (framework / "eips" / f"eip_{eip}.py").write_text("")
    return Layout(root, eels)


def write(directory: Path, name: str, text: str) -> Path:
    """Write a source file below `directory`."""
    path = directory / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dedent(text))
    return path


def test_layout_reads_the_forks_of_the_framework(layout: Layout) -> None:
    """Ethereum forks, Ethereum Classic forks and their EIPs."""
    assert layout.ethereum_fork_names() == {
        "Berlin",
        "London",
        "Cancun",
        "Amsterdam",
    }
    assert layout.etc_forks() == [
        "Frontier",
        "Homestead",
        "Magneto",
        "Mystique",
    ]
    assert layout.is_etc_fork("Magneto") and not layout.is_etc_fork("Berlin")
    assert layout.etc_fork_eips() == {2929, 3529, 2, 7}
    assert layout.has_eip_class(6780) and not layout.has_eip_class(1)


def test_imports_outside_the_suite_become_absolute(
    layout: Layout, tmp_path: Path
) -> None:
    """A relative import that leaves the copy names the upstream module."""
    (layout.eels / "tests" / "shared").mkdir(parents=True)
    (layout.eels / "tests" / "shared" / "helpers.py").write_text("")
    (layout.eels / "tests" / "suite").mkdir()
    path = write(
        tmp_path,
        "copy/test_a.py",
        """
        # from ..shared.helpers import nothing
        DOC = "from ..shared.helpers import nothing"
        from ..shared.helpers import thing
        from .sibling import other
        """,
    )
    adapter.resolve_outside_imports(
        layout, path, "tests/suite/test_a.py", "tests/suite"
    )
    text = path.read_text()
    assert "from tests.shared.helpers import thing" in text
    assert "# from ..shared.helpers import nothing" in text
    assert 'DOC = "from ..shared.helpers import nothing"' in text
    assert "from .sibling import other" in text
    missing = write(tmp_path, "copy/test_b.py", "from ..nope import x\n")
    with pytest.raises(AssemblyError, match="does not exist upstream"):
        adapter.resolve_outside_imports(
            layout, missing, "tests/suite/test_b.py", "tests/suite"
        )


def test_markers_map_forks_in_marker_calls_only(
    layout: Layout, tmp_path: Path
) -> None:
    """`markers`: calls are rewritten, a comment and a string are not."""
    path = write(
        tmp_path,
        "test_a.py",
        """
        import pytest

        # pytest.mark.valid_from("Berlin")
        NOTE = 'pytest.mark.valid_from("Berlin")'

        @pytest.mark.valid_from("Berlin")
        @pytest.mark.valid_until("Berlin")
        @pytest.mark.valid_at_transition_to("Berlin")
        def test_a(fork):
            assert "Berlin" and fork.name() == "Berlin"
        """,
    )
    adapter.rewrite_markers(layout, [path], {"Berlin": "Magneto"}, "suite")
    text = path.read_text()
    assert text.count('valid_from("Magneto")') == 1
    assert text.count('valid_until("Magneto")') == 1
    assert text.count('valid_at_transition_to("Magneto")') == 1
    assert '# pytest.mark.valid_from("Berlin")' in text
    assert "NOTE = 'pytest.mark.valid_from(\"Berlin\")'" in text
    assert 'assert "Berlin" and' in text
    with pytest.raises(AssemblyError, match="the mapping is stale"):
        adapter.rewrite_markers(
            layout, [path], {"Cancun": "Mystique"}, "suite"
        )
    with pytest.raises(AssemblyError, match="not a fork of Ethereum Classic"):
        adapter.rewrite_markers(layout, [path], {"Cancun": "Magnteo"}, "suite")


def test_drop_bound_removes_the_decorator_of_one_test(tmp_path: Path) -> None:
    """`drop_bound`: the exact marker goes; the others stay."""
    write(
        tmp_path,
        "test_a.py",
        """
        import pytest

        # @pytest.mark.valid_until("London")
        @pytest.mark.valid_from("Berlin")
        @pytest.mark.valid_until("London")
        def test_a(): ...

        @pytest.mark.valid_until("London")
        def test_b(): ...
        """,
    )
    entry = {
        "file": "test_a.py",
        "test": "test_a",
        "valid_until": "London",
        "reason": "r",
    }
    adapter.drop_bound(tmp_path, entry, "suite")
    text = (tmp_path / "test_a.py").read_text()
    assert text.count("valid_until") == 2
    assert '# @pytest.mark.valid_until("London")' in text
    assert "def test_b" in text and "valid_from" in text
    with pytest.raises(AssemblyError, match="the drop_bound is stale"):
        adapter.drop_bound(tmp_path, entry, "suite")
    with pytest.raises(AssemblyError, match="needs a reason"):
        adapter.drop_bound(tmp_path, {**entry, "reason": ""}, "suite")


def test_unskip_removes_the_applied_constant(tmp_path: Path) -> None:
    """`unskip`: `@MARK` goes from one test; the definition stays."""
    write(
        tmp_path,
        "test_a.py",
        """
        import pytest

        SKIP = pytest.mark.skip(reason="no")
        # @SKIP

        @SKIP
        def test_a(): ...

        @SKIP
        def test_b(): ...
        """,
    )
    entry = {
        "file": "test_a.py",
        "test": "test_a",
        "mark": "SKIP",
        "reason": "r",
    }
    adapter.unskip(tmp_path, entry, "suite")
    text = (tmp_path / "test_a.py").read_text()
    assert text.count("@SKIP") == 2  # the comment and test_b
    assert "SKIP = pytest.mark.skip" in text
    with pytest.raises(AssemblyError, match="is not marked SKIP"):
        adapter.unskip(tmp_path, entry, "suite")


def test_move_start_replaces_the_fork_of_one_marker(
    layout: Layout, tmp_path: Path
) -> None:
    """`move_start`: only the argument of the marker, on any layout."""
    write(
        tmp_path,
        "test_a.py",
        """
        import pytest

        @pytest.mark.valid_from(
            "Berlin"  # "Berlin" is also in this comment
        )
        def test_a():
            return "Berlin"
        """,
    )
    entry = {
        "file": "test_a.py",
        "test": "test_a",
        "valid_from": "Berlin",
        "to": "Magneto",
        "reason": "r",
    }
    adapter.move_start(layout, tmp_path, entry, "suite")
    text = (tmp_path / "test_a.py").read_text()
    assert '"Magneto"  # "Berlin" is also in this comment' in text
    assert 'return "Berlin"' in text
    with pytest.raises(AssemblyError, match="not a fork of Ethereum Classic"):
        adapter.move_start(
            layout, tmp_path, {**entry, "to": "London"}, "suite"
        )


def test_lowering_sets_the_start_and_leaves_files_out(
    layout: Layout, tmp_path: Path
) -> None:
    """`lowered`: valid_from names the start, upper bounds go, files go."""
    kept = write(
        tmp_path,
        "test_a.py",
        """
        import pytest

        # pytest.mark.valid_until("London")
        NOTE = '@pytest.mark.valid_from("Cancun")'

        @pytest.mark.valid_from("Cancun")
        @pytest.mark.valid_until("London")
        def test_a(): ...

        @mark.valid_from("Cancun")
        @mark.valid_before("London")
        def test_c(): ...
        """,
    )
    gone = write(tmp_path, "test_b.py", "def test_b(): ...\n")
    table = {
        "start": {"test_a.py": "Mystique"},
        "left_out": {"test_b.py": "x"},
    }
    left = adapter.apply_lowering(
        layout, tmp_path, [kept, gone], table, "table.toml", "suite"
    )
    text = kept.read_text()
    assert left == [kept] and not gone.exists()
    assert '@pytest.mark.valid_from("Mystique")' in text
    assert '@mark.valid_from("Mystique")' in text
    assert "@pytest.mark.valid_until" not in text.replace("# pytest", "")
    assert "valid_before" not in text
    assert '# pytest.mark.valid_until("London")' in text
    assert "NOTE = '@pytest.mark.valid_from(\"Cancun\")'" in text


def test_lowering_checks_the_table(layout: Layout, tmp_path: Path) -> None:
    """A file missing from the table, or without a marker, is refused."""
    plain = write(tmp_path, "test_a.py", "def test_a(): ...\n")
    with pytest.raises(AssemblyError, match="test_a.py is not in table.toml"):
        adapter.apply_lowering(
            layout, tmp_path, [plain], {}, "table.toml", "s"
        )
    with pytest.raises(AssemblyError, match="has no valid_from marker"):
        adapter.apply_lowering(
            layout,
            tmp_path,
            [plain],
            {"start": {"test_a.py": "Magneto"}},
            "table.toml",
            "s",
        )
    adapter.apply_lowering(
        layout,
        tmp_path,
        [plain],
        {"start": {"test_a.py": "Frontier"}},
        "table.toml",
        "s",
    )
    param = write(
        tmp_path,
        "test_b.py",
        """
        import pytest

        @pytest.mark.parametrize(
            "x", [pytest.param(1, marks=pytest.mark.valid_until("London"))]
        )
        @pytest.mark.valid_from("Cancun")
        def test_b(x): ...
        """,
    )
    with pytest.raises(AssemblyError, match="outside the decorators"):
        adapter.apply_lowering(
            layout,
            tmp_path,
            [param],
            {"start": {"test_b.py": "Magneto"}},
            "table.toml",
            "s",
        )


def test_gates_rewrite_comparisons_and_split_chains(
    layout: Layout, tmp_path: Path
) -> None:
    """`gates`: comparisons become EIP checks; comments and strings stay."""
    path = write(
        tmp_path,
        "test_a.py",
        """
        # fork >= Berlin
        NOTE = "fork < Berlin and Berlin <= fork < London"

        def test_a(fork, env):
            a = fork >= Berlin
            b = fork < Berlin
            c = Berlin <= fork
            d = Berlin > env.fork
            if Berlin <= fork < London:
                pass
            e = [Berlin <= fork < London]
            f = fork >= Other
        """,
    )
    adapter.rewrite_gates(
        layout, [path], {"Berlin": 2929, "London": 3529}, "suite"
    )
    text = path.read_text()
    assert "# fork >= Berlin" in text
    assert 'NOTE = "fork < Berlin and Berlin <= fork < London"' in text
    assert "a = fork.is_eip_enabled(2929)" in text
    assert "b = not fork.is_eip_enabled(2929)" in text
    assert "c = fork.is_eip_enabled(2929)" in text
    assert "d = not env.fork.is_eip_enabled(2929)" in text
    assert (
        "if fork.is_eip_enabled(2929) and not fork.is_eip_enabled(3529):"
        in text
    )
    assert (
        "e = [(fork.is_eip_enabled(2929) and not fork.is_eip_enabled(3529))]"
        in text
    )
    assert "f = fork >= Other" in text


def test_gates_refuse_what_has_no_meaning_by_eip(
    layout: Layout, tmp_path: Path
) -> None:
    """
    Equality, a chain that cannot be split, a stale gate and an EIP without
    a class fail.
    """
    equal = write(tmp_path, "test_a.py", "x = fork == Berlin\n")
    with pytest.raises(AssemblyError, match="no meaning by EIP"):
        adapter.rewrite_gates(layout, [equal], {"Berlin": 2929}, "suite")
    chain = write(tmp_path, "test_b.py", "x = Berlin <= fork < f(1)\n")
    with pytest.raises(AssemblyError, match="cannot be split"):
        adapter.rewrite_gates(layout, [chain], {"Berlin": 2929}, "suite")
    comment = write(tmp_path, "test_c.py", "# fork >= Berlin\nx = 1\n")
    with pytest.raises(AssemblyError, match="the gate is stale"):
        adapter.rewrite_gates(layout, [comment], {"Berlin": 2929}, "suite")
    ordered = write(tmp_path, "test_d.py", "x = fork >= Berlin\n")
    with pytest.raises(AssemblyError, match="EIP-999999, which has no class"):
        adapter.rewrite_gates(layout, [ordered], {"Berlin": 999999}, "suite")
    assert ordered.read_text() == "x = fork >= Berlin\n"


def test_variable_gate_compares_by_eip(layout: Layout, tmp_path: Path) -> None:
    """`variable_gate`: only comparisons in the named function change."""
    path = write(
        tmp_path,
        "test_a.py",
        """
        # fork >= VAR
        NOTE = "fork < VAR"

        def helper(fork, VAR):
            return fork >= VAR

        def check(fork, VAR):
            if fork < VAR:
                return 0
            return VAR <= fork

        def test_a(fork):
            check(fork, VAR=Berlin)
            check(fork, VAR=Homestead)
        """,
    )
    entry = {
        "file": "test_a.py",
        "in": "check",
        "variable": "VAR",
        "eips": {"Berlin": 2929},
    }
    adapter.apply_variable_gate(layout, tmp_path, [path], entry, "suite")
    text = path.read_text()
    assert "# fork >= VAR" in text and 'NOTE = "fork < VAR"' in text
    assert "return fork >= VAR" in text  # helper is not the function
    assert text.count("fork.is_eip_enabled(") == 2
    assert '"Berlin": (2929,)' in text and '"Homestead": ()' in text
    assert "if not fork.is_eip_enabled(" in text
    stale = {**entry, "eips": {"Berlin": 2929, "London": 3529}}
    with pytest.raises(AssemblyError, match="never gives"):
        adapter.apply_variable_gate(layout, tmp_path, [path], stale, "suite")


def test_variable_gate_site_gives_the_class_of_an_eip(
    layout: Layout, tmp_path: Path
) -> None:
    """`variable_gate.sites`: a function gets the class of another EIP."""
    path = write(
        tmp_path,
        "test_a.py",
        """
        def check(fork, VAR):
            return fork >= VAR

        def test_a(fork):
            # VAR=Berlin
            check(fork, VAR=Berlin)

        def test_b(fork):
            check(fork, VAR=Berlin)
        """,
    )
    entry = {
        "file": "test_a.py",
        "in": "check",
        "variable": "VAR",
        "eips": {"Berlin": 2929},
        "sites": [{"file": "test_a.py", "in": "test_a", "eip": 6780}],
    }
    adapter.apply_variable_gate(layout, tmp_path, [path], entry, "suite")
    text = path.read_text()
    assert "check(fork, VAR=EIP6780)" in text
    assert text.count("VAR=Berlin") == 2  # the comment, and test_b
    assert "# VAR=Berlin" in text
    assert text.endswith("import EIP6780  # noqa: E402 (ETC assembly)\n")


def test_audit_refuses_unmapped_fork_references(
    layout: Layout, tmp_path: Path
) -> None:
    """`not_for_etc` and the audit: markers and comparisons count."""
    clean = write(
        tmp_path,
        "test_a.py",
        """
        # pytest.mark.valid_until("London") and fork < London
        NOTE = 'valid_from("Berlin") fork >= Berlin'

        @pytest.mark.valid_from("Magneto")
        def test_a(fork):
            return fork >= Magneto
        """,
    )
    adapter.audit_fork_references(layout, [clean], [], "suite")

    def audit(source: str, accepted: list[str] | None = None) -> None:
        path = write(tmp_path, "test_b.py", source)
        adapter.audit_fork_references(layout, [path], accepted or [], "suite")

    with pytest.raises(AssemblyError, match='valid_until\\("London"\\)'):
        audit('@pytest.mark.valid_until("London")\ndef t(): ...\n')
    with pytest.raises(AssemblyError, match="no ETC fork has this EIP"):
        audit('@pytest.mark.valid_before("EIP1559")\ndef t(): ...\n')
    with pytest.raises(AssemblyError, match="map the fork"):
        audit('@pytest.mark.valid_from("Cancun")\ndef t(): ...\n')
    with pytest.raises(AssemblyError, match="add a gate, or skip"):
        audit("x = fork < Cancun\n", ["Cancun"])
    with pytest.raises(AssemblyError, match="not_for_etc if no"):
        audit("x = fork >= Cancun\n")
    with pytest.raises(AssemblyError, match="the entry is stale"):
        audit("x = 1\n", ["Cancun"])
    audit('@pytest.mark.valid_from("Cancun")\ndef t(): ...\n', ["Cancun"])
    audit("x = Cancun <= fork\n", ["Cancun"])


def test_leave_out_cases_replaces_cases_with_a_comment(tmp_path: Path) -> None:
    """`not_for_etc`: cases that start at a listed fork are left out."""
    path = write(
        tmp_path,
        "test_a.py",
        """
        import pytest

        # pytest.param(1, marks=pytest.mark.valid_from("Cancun")),
        NOTE = 'pytest.param(1, marks=pytest.mark.valid_from("Cancun"))'

        @pytest.mark.parametrize(
            "x",
            [
                pytest.param(1),
                pytest.param(2, marks=pytest.mark.valid_from("Cancun")),
                pytest.param(3, marks=[pytest.mark.valid_at("London")]),
            ],
        )
        def test_a(x): ...
        """,
    )
    adapter.leave_out_cases([path], ["Cancun"], "suite")
    text = path.read_text()
    assert "# ETC assembly: a case that starts at Cancun is left out" in text
    assert "pytest.param(2" not in text
    assert "pytest.param(1)," in text and "pytest.param(3" in text
    assert "# pytest.param(1, marks=pytest.mark.valid_from" in text
    assert "NOTE = 'pytest.param(1, marks" in text
    every = write(
        tmp_path,
        "test_b.py",
        "X = [pytest.param(1, marks=pytest.mark.valid_from('Cancun'))]\n",
    )
    with pytest.raises(AssemblyError, match="every case starts"):
        adapter.leave_out_cases([every], ["Cancun"], "suite")


def test_skip_removes_a_test_or_records_a_case(tmp_path: Path) -> None:
    """`skip`: a test goes with its decorators; a case goes to a conftest."""
    path = write(
        tmp_path,
        "test_a.py",
        """
        import pytest

        # def test_a(): ...
        @pytest.mark.valid_from("Berlin")
        def test_a():
            return 1

        def test_b(): ...
        """,
    )
    skip = {"file": "test_a.py", "test": "test_a", "reason": "no\n reason"}
    adapter.apply_skip(tmp_path, skip, "suite")
    text = path.read_text()
    assert "# ETC assembly: test_a is left out. no reason\n" in text
    assert "valid_from" not in text and "def test_b" in text
    case = {"file": "test_a.py", "test": "test_b", "case": "c", "reason": "r"}
    adapter.apply_skip(tmp_path, case, "suite")
    assert "def test_b" in path.read_text()
    with pytest.raises(AssemblyError, match="the skip is stale"):
        adapter.apply_skip(tmp_path, skip, "suite")
    conftest = adapter.case_skips_conftest([("f.py", "test_b", "c", "r")])
    assert (
        "SKIPPED_CASES = [\n    ('f.py', 'test_b', 'c', 'r'),\n]\n" in conftest
    )
    compile(conftest, "conftest.py", "exec")


def test_suite_with_files_redirect_and_lowered(layout: Layout) -> None:
    """`files`, `redirect`, `lowered`, `markers`: one suite end to end."""
    suite_dir = layout.eels / "tests" / "suite"
    write(
        suite_dir,
        "test_a.py",
        """
        import pytest
        from tests.suite.post import resolve

        @pytest.mark.valid_from("Berlin")
        @pytest.mark.valid_until("London")
        def test_a(fork):
            # fork >= Berlin
            return resolve
        """,
    )
    write(suite_dir, "post.py", "def resolve(): ...\n")
    write(layout.root, "own/expectations.py", "def resolve(): ...\n")
    write(
        layout.root,
        "own/table.toml",
        '[start]\n"test_a.py" = "Magneto"\n',
    )
    (layout.eels / "tests" / "__init__.py").touch()
    suite = {
        "source": "tests/suite",
        "lowered": "own/table.toml",
        "files": {"expectations.py": "own/expectations.py"},
        "redirect": {"tests.suite.post": "expectations.py"},
        "not_for_etc": ["Amsterdam"],
    }
    # `Amsterdam` is never named, so the audit calls the entry stale.
    with pytest.raises(AssemblyError, match="the entry is stale"):
        place_suite(layout, suite, [])
    shutil.rmtree(layout.eels / "tests" / "etc_upstream")
    placed: list[str] = []
    cases = place_suite(layout, {**suite, "not_for_etc": []}, placed)
    copy = layout.eels / "tests" / "etc_upstream" / "suite"
    text = (copy / "test_a.py").read_text()
    assert cases == [] and placed == ["tests/etc_upstream"]
    assert '@pytest.mark.valid_from("Magneto")' in text
    assert "valid_until" not in text
    assert "from tests.etc_upstream.suite.expectations import resolve" in text
    assert "# fork >= Berlin" in text
    assert (copy / "expectations.py").exists()
    with pytest.raises(AssemblyError, match="unknown keys"):
        place_suite(layout, {"source": "tests/suite", "bad": 1}, [])
    shutil.rmtree(layout.eels / "tests" / "etc_upstream")
    moved = {
        "file": "test_a.py",
        "test": "test_a",
        "valid_from": "Berlin",
        "to": "Magneto",
        "reason": "r",
    }
    with pytest.raises(AssemblyError, match="move_start cannot be used"):
        place_suite(
            layout, {**suite, "not_for_etc": [], "move_start": [moved]}, []
        )


def test_own_tests_without_python_files_are_not_placed(layout: Layout) -> None:
    """A tests/ subdirectory with no .py file is an empty leftover."""
    tests = layout.root / "tests"
    write(tests, "real/test_a.py", "def test_a(): ...\n")
    write(tests, "nested/deeper/test_b.py", "def test_b(): ...\n")
    (tests / "leftover").mkdir()
    (tests / "leftover" / "__pycache__").mkdir()
    (tests / "leftover" / "__pycache__" / "x.cpython-313.pyc").write_bytes(b"")
    (tests / "data_only").mkdir()
    (tests / "data_only" / "values.json").write_text("{}")
    placed: list[str] = []
    place_own_tests(layout, True, placed)
    assert placed == ["tests/nested", "tests/real"]


def test_entries_naming_a_missing_file_fail_with_the_entry(
    layout: Layout, tmp_path: Path
) -> None:
    """An entry that names a file the suite lacks fails, naming both."""
    entry = {"file": "gone.py", "test": "test_a", "reason": "r"}
    with pytest.raises(
        AssemblyError,
        match="suite: the drop_bound of test_a names gone.py, which the "
        "suite does not have",
    ):
        adapter.drop_bound(tmp_path, {**entry, "valid_until": "x"}, "suite")
    with pytest.raises(AssemblyError, match="the unskip of test_a names"):
        adapter.unskip(tmp_path, {**entry, "mark": "SKIP"}, "suite")
    with pytest.raises(AssemblyError, match="the skip of test_a names"):
        adapter.apply_skip(tmp_path, entry, "suite")
    with pytest.raises(AssemblyError, match="the move_start of test_a names"):
        adapter.move_start(
            layout,
            tmp_path,
            {**entry, "valid_from": "Berlin", "to": "Magneto"},
            "suite",
        )


def test_keep_going_records_every_failing_entry(layout: Layout) -> None:
    """With `problems`, every failing entry is recorded, in order."""
    suite_dir = layout.eels / "tests" / "suite"
    write(suite_dir, "test_a.py", "def test_a(): ...\n")
    (layout.eels / "tests" / "__init__.py").touch()
    suite = {
        "source": "tests/suite",
        "drop_bound": [
            {
                "file": "gone.py",
                "test": "test_a",
                "valid_until": "Berlin",
                "reason": "r",
            }
        ],
        "skip": [{"file": "test_a.py", "test": "test_b", "reason": "r"}],
    }
    with pytest.raises(AssemblyError, match="gone.py"):
        place_suite(layout, suite, [])
    shutil.rmtree(layout.eels / "tests" / "etc_upstream")
    problems = Problems()
    place_suite(layout, suite, [], problems)
    assert len(problems.messages) == 2
    assert "gone.py" in problems.messages[0]
    assert "has no function test_b" in problems.messages[1]


def test_upstream_tests_lock(layout: Layout) -> None:
    """
    The lock of the upstream tests lists the tests of every entry, and the
    assembly fails when a test is added or removed upstream.
    """
    suite_dir = layout.eels / "tests" / "suite"
    write(
        suite_dir,
        "test_a.py",
        """
        def test_a(): ...
        def helper(): ...
        class TestB:
            def test_b(self): ...
            def other(self): ...
        class Other:
            def test_c(self): ...
        """,
    )
    write(suite_dir, "sub/test_d.py", "async def test_d(): ...\n")
    write(suite_dir, "helpers.py", "def test_e(): ...\n")
    write(layout.eels / "tests" / "single", "test_f.py", "def test_f(): ...\n")
    (layout.eels / "tests" / "__init__.py").touch()
    assert upstream_tests(suite_dir) == [
        "sub/test_d.py::test_d",
        "test_a.py::test_a",
        "test_a.py::TestB::test_b",
    ]
    (layout.root / "upstream-tests.toml").write_text(
        '[[suite]]\nsource = "tests/suite"\n\n'
        '[[suite]]\nsource = "tests/single/test_f.py"\n'
    )
    with pytest.raises(AssemblyError, match="no upstream-tests.lock"):
        place_upstream_tests(layout, [])
    place_upstream_tests(layout, [], write_lock=True)
    lock = (layout.root / "upstream-tests.lock").read_text()
    assert '"tests/single/test_f.py" = [\n    "test_f.py::test_f",\n]' in lock
    shutil.rmtree(layout.eels / "tests" / "etc_upstream")
    place_upstream_tests(layout, [])
    shutil.rmtree(layout.eels / "tests" / "etc_upstream")
    (suite_dir / "sub" / "test_d.py").unlink()
    write(suite_dir, "test_g.py", "def test_g(): ...\n")
    with pytest.raises(
        AssemblyError,
        match="tests/suite: the upstream tests differ from "
        "upstream-tests.lock, 3 locked and 3 found; 1 added: "
        "test_g.py::test_g; 1 removed: sub/test_d.py::test_d",
    ):
        place_upstream_tests(layout, [])
    problems = Problems()
    (layout.root / "upstream-tests.toml").write_text(
        '[[suite]]\nsource = "tests/suite"\n\n'
        '[[suite]]\nsource = "tests/gone"\n'
    )
    place_upstream_tests(layout, [], problems=problems)
    assert "Upstream test path tests/gone does not exist" in (
        problems.messages.pop()
    )
    assert len(problems.messages) == 2
    assert (
        "lists tests/single/test_f.py, which is not an entry"
        in (problems.messages[0])
    )
    assert "1 added: test_g.py::test_g" in problems.messages[1]
