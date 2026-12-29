"""Inventory configuration normalization, independent of Git or Sphinx."""

import pytest

from sphinx_tracey.inventory_config import InventoryConfigurationError, InventoryPlan


@pytest.mark.parametrize("value", ["", [], {}, {"consume": []}])
def test_disabled_inventory(value, tmp_path):
    """TST-54 (REQ-068): empty accepted configurations create no authority."""
    assert InventoryPlan.parse(value, tmp_path) == InventoryPlan((), None)


def test_scalar_and_publication_mapping_are_equivalent(tmp_path):
    """TST-54 (REQ-068): scalar form consumes and publishes to one repository."""
    locator = "https://example.invalid/inventory.git"
    expected = InventoryPlan((locator,), locator)
    assert InventoryPlan.parse(locator, tmp_path) == expected
    assert InventoryPlan.parse({"publish": locator}, tmp_path) == expected


def test_single_read_only_inventory(tmp_path):
    """TST-54 (REQ-068): one list element grants no publication authority."""
    locator = "https://example.invalid/inventory.git"
    expected = InventoryPlan((locator,), None)
    assert InventoryPlan.parse([locator], tmp_path) == expected
    assert InventoryPlan.parse({"consume": [locator]}, tmp_path) == expected


def test_explicit_publish_and_deduplication(tmp_path):
    """TST-54 (REQ-068): order and duplicate locators cannot choose a writer."""
    handbook = "https://example.invalid/handbook.git"
    supplier = "https://example.invalid/supplier.git"
    expected = InventoryPlan((handbook, supplier), supplier)
    for locators in ([handbook, supplier, handbook], [supplier, handbook]):
        assert (
            InventoryPlan.parse({"consume": locators, "publish": supplier}, tmp_path)
            == expected
        )
        assert InventoryPlan.parse(locators, tmp_path) == InventoryPlan(
            (handbook, supplier), None
        )


def test_relative_paths_use_confdir_not_process_directory(tmp_path):
    """TST-54 (REQ-068): local path aliases normalize before Git access."""
    path = str(tmp_path / "hub.git")
    assert InventoryPlan.parse(
        {"consume": ["./hub.git", path], "publish": "hub.git"}, tmp_path
    ) == InventoryPlan((path,), path)


@pytest.mark.parametrize(
    "value",
    [
        None,
        False,
        0,
        "   ",
        [""],
        ["valid.git", None],
        ("valid.git",),
        {"write": "valid.git"},
        {"publish": ""},
        {"publish": None},
        {"publish": ["valid.git"]},
        {"consume": "valid.git"},
        {"consume": ["valid.git", 7]},
        {"publish": "valid.git", "consume": ["--upload-pack=x"]},
        "https://",
        "https://example.invalid:bad/inventory.git",
        "ext::command",
        "invalid\nlocator",
    ],
)
def test_invalid_inventory_configuration(value, tmp_path):
    """TST-54 (REQ-068): invalid configuration is rejected as a whole."""
    with pytest.raises(InventoryConfigurationError):
        InventoryPlan.parse(value, tmp_path)


def test_invalid_locator_diagnostics_do_not_repeat_credentials(tmp_path):
    """TST-54 (REQ-068): diagnostic details cannot disclose locator secrets."""
    with pytest.raises(InventoryConfigurationError) as error:
        InventoryPlan.parse("https://user:secret@example.invalid:bad/x", tmp_path)
    assert "secret" not in str(error.value)


@pytest.mark.parametrize(
    "locator",
    ["https://example.invalid/repo.git\n", "ssh:/example.invalid/repo.git"],
)
def test_invalid_locator_boundary(locator, tmp_path):
    """TST-54 (REQ-068): reject control bytes and malformed URI boundaries."""
    with pytest.raises(InventoryConfigurationError):
        InventoryPlan.parse(locator, tmp_path)


def test_ssh_ipv6_locator(tmp_path):
    """TST-54 (REQ-068): a bracketed IPv6 SSH host is not a remote helper."""
    locator = "git@[::1]:repo.git"
    assert InventoryPlan.parse([locator], tmp_path) == InventoryPlan((locator,), None)


def test_storage_reference_aliases_and_identity(tmp_path):
    """TST-54: equivalent VCS spelling is deduplicated; refs remain distinct."""
    from sphinx_tracey.inventory_config import input_identity

    url = "https://example.invalid/repo.git"
    plan = InventoryPlan.parse(
        {
            "publish": url + "@inventory",
            "consume": ["git+" + url + "@refs/heads/inventory", url + "@other"],
        },
        tmp_path,
    )
    assert plan.publish == url + "@refs/heads/inventory"
    assert len(plan.consume) == 2
    assert len({input_identity(item) for item in plan.consume}) == 2


@pytest.mark.parametrize("suffix", ["refs/tags/v1", "a" * 40, "b" * 64])
def test_storage_pins_are_read_only(tmp_path, suffix):
    """TST-54: tag and commit pins cannot grant publication authority."""
    locator = "git+https://example.invalid/repo.git@" + suffix
    assert InventoryPlan.parse([locator], tmp_path).publish is None
    for value in (locator, {"publish": locator}):
        with pytest.raises(InventoryConfigurationError):
            InventoryPlan.parse(value, tmp_path)


@pytest.mark.parametrize(
    "suffix", ["", "../main", "refs/pull/1/head", "x.lock", "x..y", "x@{y", "-x", "x y"]
)
def test_bad_storage_selectors(tmp_path, suffix):
    """TST-54: malformed reference selectors fail before access."""
    with pytest.raises(InventoryConfigurationError):
        InventoryPlan.parse(["https://example.invalid/repo.git@" + suffix], tmp_path)


def test_ssh_authority_and_literal_local_path(tmp_path):
    """TST-54: SSH usernames and local path at signs are not selectors."""
    url = "ssh://git@example.invalid/repo.git"
    assert InventoryPlan.parse(["git+" + url], tmp_path).consume == (url,)
    assert InventoryPlan.parse([url + "@feature/one"], tmp_path).consume == (
        url + "@refs/heads/feature/one",
    )
    assert InventoryPlan.parse(["literal@path"], tmp_path).consume == (
        str(tmp_path / "literal@path"),
    )


def test_direct_indexes_are_read_only(tmp_path):
    """TST-56 (REQ-070): reject direct index publication authority at configuration time."""
    path = str(tmp_path / "output" / "index.tracey.json")
    url = "https://example.invalid/docs/index.tracey.json"
    assert InventoryPlan.parse(
        ["output/", path, "https://example.invalid/docs/", url], tmp_path
    ).consume == tuple(sorted((path, url)))
    for locator in (path, url, "output/", "https://example.invalid/docs/"):
        for value in (locator, {"publish": locator}):
            with pytest.raises(InventoryConfigurationError):
                InventoryPlan.parse(value, tmp_path)
