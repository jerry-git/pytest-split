from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pytest_split.algorithms import TestGroup


def ensure_ipynb_compatibility(group: "TestGroup", items: list) -> None:  # type: ignore[type-arg]
    """
    Ensures that group doesn't contain partial IPy notebook cells.

    ``pytest-split`` might, in principle, break up the cells of an
    IPython notebook into different test groups, in which case the tests
    most likely fail (for starters, libraries are imported in Cell 0, so
    all subsequent calls to the imported libraries in the following cells
    will raise ``NameError``).

    """
    if not any(
        item.nodeid.partition("::")[0].endswith(".ipynb") for item in group.selected
    ):
        return

    # The group containing the first collected cell owns the whole notebook.
    # Walk the collection in order so cells stay ordered even for least_duration.
    selected = set(group.selected)
    notebooks: dict[str, bool] = {}
    group.selected.clear()
    group.deselected.clear()
    for item in items:
        path = item.nodeid.partition("::")[0]
        keep = item in selected
        if path.endswith(".ipynb"):
            keep = notebooks.setdefault(path, keep)
        if keep:
            group.selected.append(item)
        else:
            group.deselected.append(item)
