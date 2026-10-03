# SPDX-License-Identifier: MPL-2.0
import numpy as np
import pytest

from geodesic_testbed import Units, constant_curvature_trace
from geodesic_testbed.polyglot_uncertainty import heading_uncertainty_inputs


def record():
    return constant_curvature_trace(np.linspace(0, 1, 11), 0.).as_transfer_record(
        units=Units(length="m")
    )


def test_shared_heading_has_one_input_and_multiple_ordered_outputs():
    r = record()
    before = r.to_dict()
    p = heading_uncertainty_inputs(r, [10, 4, 0], .0001, 1e-8)
    assert p["case"]["jacobian_row_major"] == [1., .4, 0.]
    assert len(p["case"]["inputs"]) == 1
    assert p["covariance_matrix"] == [[1e-8]]
    assert r.to_dict() == before


@pytest.mark.parametrize("samples", [[], [1, 1], list(range(9)), [True], [11]])
def test_bad_samples(samples):
    with pytest.raises(ValueError):
        heading_uncertainty_inputs(record(), samples, .0001, 1e-8)


@pytest.mark.parametrize("variance", [-1, True, "1", float("nan"), float("inf")])
def test_bad_variance(variance):
    with pytest.raises(ValueError):
        heading_uncertainty_inputs(record(), [1], .0001, variance)


def test_covariance_is_not_independent_by_sample():
    p = heading_uncertainty_inputs(record(), [4, 10], 0., 1e-8)
    b = np.array(p["case"]["jacobian_row_major"])
    out = np.outer(b, b) * p["covariance_matrix"][0][0]
    assert out[0, 1] == pytest.approx(4e-9)
    assert out[0, 0] == pytest.approx(1.6e-9)
    assert np.linalg.matrix_rank(out) == 1
