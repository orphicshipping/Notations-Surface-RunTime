# SPDX-License-Identifier: MPL-2.0
"""Real TransferRecord producer tests; native execution belongs to CIW/SCR."""

import math
from dataclasses import replace

import numpy as np
import pytest

from geodesic_testbed import Units, constant_curvature_trace
from geodesic_testbed.engine.record import ValidityEnvelope
from geodesic_testbed.polyglot import heading_response_case


def record(k=0.0):
    return constant_curvature_trace(np.linspace(0, 1, 11), k).as_transfer_record(
        units=Units(length="m")
    )


@pytest.mark.parametrize("k,b", [(0.0, 1.0), (1.0, math.sin(1.0)), (-1.0, math.sinh(1.0))])
def test_heading_column_against_existing_record(k, b):
    r = record(k)
    before = r.to_dict()
    case = heading_response_case(r, 10, 0.0001)
    assert case["jacobian_row_major"][0] == pytest.approx(b, abs=1e-14)
    predicted = case["jacobian_row_major"][0] * case["delta"][0]
    assert predicted == pytest.approx(r.separation(0, 0.0001)[10], abs=1e-14)
    assert r.to_dict() == before
    assert case["covariance"] == "not_propagated"
    assert len(case["model"]["digest"]) == 71


def test_signed_heading_and_sample_identity():
    case = heading_response_case(record(), 4, -0.0001)
    assert case["delta"] == [-0.0001]
    assert case["outputs"][0]["id"] == "signed-transverse-displacement/sample/4"


def test_full_snapshot_identity_changes_with_units():
    r = record()
    changed = replace(r, units=Units(length="mm"))
    a = heading_response_case(r, 10, 0.0001)
    b = heading_response_case(changed, 10, 0.0001)
    assert a["model"]["digest"] != b["model"]["digest"]
    assert a["model"]["digest"] == heading_response_case(r, 10, 0.0001)["model"]["digest"]


def test_heading_bound_refused():
    r = record()
    with pytest.raises(ValueError, match="validity bound"):
        heading_response_case(r, 10, r.validity.max_heading * 1.001)


def test_unknown_validity_refused():
    r = replace(record(), validity=ValidityEnvelope.not_established("test"))
    with pytest.raises(ValueError, match="not been established"):
        heading_response_case(r, 10, 0.0001)


def test_unknown_unit_refused():
    r = replace(record(), units=Units())
    with pytest.raises(ValueError, match="Declare"):
        heading_response_case(r, 10, 0.0001)


@pytest.mark.parametrize("sample", [-1, 11, True, 1.0, "1"])
def test_bad_indices(sample):
    with pytest.raises(ValueError, match="sample index"):
        heading_response_case(record(), sample, 0.0001)


@pytest.mark.parametrize("value", [True, np.bool_(True), "1", float("nan"), float("inf")])
def test_bad_numbers(value):
    with pytest.raises(ValueError, match="Require"):
        heading_response_case(record(), 10, value)


@pytest.mark.parametrize("value", [0, -1, True, 1e-101, 1e101])
def test_bad_scale(value):
    with pytest.raises(ValueError):
        heading_response_case(record(), 10, 0.0001, heading_scale=value)


def test_normalization_does_not_convert_units():
    case = heading_response_case(
        record(), 10, 0.0001, heading_scale=0.001, displacement_scale=0.01
    )
    assert case["inputs"][0]["unit"] == "radian"
    assert case["outputs"][0]["unit"] == "m"
    assert case["inputs"][0]["scale"] == 0.001
