"""Distinct-animation gate (29 Nov 2026): new packs must not reuse the re-skinned two-scene/backdrop/tape skeleton."""
import shutil

import pytest

from generated_animations.authoring import distinct


def test_old_skeleton_is_flagged():
    probs, _ = distinct.problems("space_black_vox")          # a typical pre-gate pack: no camera, all 2-scene shots, tape everywhere
    text = " ".join(probs)
    assert "camera" in text and "shot grammar" in text and "tape" in text


def test_reference_pack_passes():
    probs, near = distinct.problems("grammar_demo")
    assert probs == [] and near[0][1] < distinct.MAX_SIMILAR


def test_grandfathered_packs_are_not_gated():
    assert not distinct.gated("wireless_charge_vox") and not distinct.gated("grammar_demo")
    assert distinct.gated("some_new_pack_vox")


@pytest.fixture
def clone():
    dst = distinct.SCENES / "zz_clone_test_vox"
    shutil.copytree(distinct.SCENES / "space_black_vox", dst)
    yield "zz_clone_test_vox"
    shutil.rmtree(dst)


def test_a_copy_of_a_pack_is_too_close(clone):
    probs, near = distinct.problems(clone)
    assert near[0] == ("space_black_vox", 1.0)
    assert any("too close to pack space_black_vox" in p for p in probs)


def test_shotkit_helpers_exported():
    from generated_animations.shared import packkit
    for name in ("Shot", "campath", "transition", "callout", "counter"):
        assert name in packkit.__all__
    assert packkit.campath([(0, 1, 0, 0), (2, 2, 4, 0)], 1.0) == (1.5, 2.0, 0.0)
