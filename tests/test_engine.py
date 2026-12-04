from datetime import date
from decimal import Decimal as D

import pytest

from bondforge.engine import (
    BondTerms,
    DayCount,
    price_bond,
    yield_from_clean_price,
    year_fraction,
    bond_risk_metrics,
    coupon_schedule,
)


def terms(**overrides):
    values = {
        "face_value": D("1000"),
        "coupon_rate": D("5"),
        "frequency": 2,
        "issue_date": date(2024, 1, 15),
        "maturity_date": date(2028, 1, 15),
        "settlement_date": date(2025, 1, 15),
        "day_count": DayCount.ACT_ACT_ISDA,
    }
    values.update(overrides)
    return BondTerms(**values)


# Day-count tests

def test_day_count_act_360():
    result = year_fraction(
        date(2025, 1, 1),
        date(2025, 7, 1),
        DayCount.ACT_360,
    )
    assert result == D(181) / D(360)


def test_day_count_act_365f():
    result = year_fraction(
        date(2025, 1, 1),
        date(2026, 1, 1),
        DayCount.ACT_365F,
    )
    assert result == D(365) / D(365)


def test_day_count_act_act_isda_leap_year():
    result = year_fraction(
        date(2024, 1, 1),
        date(2025, 1, 1),
        DayCount.ACT_ACT_ISDA,
    )
    assert result == D(1)


def test_day_count_30e_360():
    result = year_fraction(
        date(2025, 1, 30),
        date(2025, 2, 28),
        DayCount.THIRTY_E_360,
    )
    assert result == D(0) + D(28) / D(360)


# Bond pricing tests

def test_price_below_par_when_yield_exceeds_coupon():
    result = price_bond(terms(), D("6"))
    assert result["clean_price"] < D("100")


def test_price_above_par_when_coupon_exceeds_yield():
    result = price_bond(terms(), D("4"))
    assert result["clean_price"] > D("100")


def test_par_bond_prices_at_100():
    bond = terms(
        maturity_date=date(2028, 1, 15),
        settlement_date=date(2025, 1, 15),
    )
    result = price_bond(bond, D("5"))
    assert abs(result["clean_price"] - D("100")) < D("0.00000001")


def test_zero_coupon_bond_price():
    bond = terms(
        coupon_rate=D("0"),
        maturity_date=date(2026, 1, 15),
    )
    result = price_bond(bond, D("6"))
    expected = D("100") / (D("1.03") ** 2)
    assert abs(result["clean_price"] - expected) < D("0.00000001")


def test_clean_price_plus_accrued_equals_dirty_price():
    bond = terms(settlement_date=date(2025, 4, 15))
    result = price_bond(bond, D("5"))

    assert abs(
        result["clean_price"]
        + result["accrued_interest"]
        - result["dirty_price"]
    ) < D("0.00000001")


def test_accrued_interest_is_positive_between_coupon_dates():
    bond = terms(settlement_date=date(2025, 4, 15))
    result = price_bond(bond, D("5"))

    assert result["accrued_interest"] > 0


def test_price_decreases_when_yield_increases():
    low_yield = price_bond(terms(), D("4"))
    high_yield = price_bond(terms(), D("6"))

    assert low_yield["clean_price"] > high_yield["clean_price"]


def test_cashflows_are_ordered_and_positive():
    result = price_bond(terms(), D("5"))
    flows = result["cash_flows"]

    dates = [flow["payment_date"] for flow in flows]

    assert dates == sorted(dates)
    assert all(flow["cash_flow"] > 0 for flow in flows)


def test_cashflows_end_at_maturity():
    result = price_bond(terms(), D("5"))

    assert result["cash_flows"][-1]["payment_date"] == "2028-01-15"
    assert result["cash_flows"][-1]["cash_flow"] == D("1025")


# Yield solver tests

def test_yield_solver_handles_high_yield():
    bond = terms()
    expected = D("50")

    clean = price_bond(bond, expected)["clean_price"]
    solved = yield_from_clean_price(bond, clean)

    assert abs(solved["yield_percent"] - expected) < D("0.000001")


def test_yield_solver_handles_negative_yield():
    bond = terms()
    expected = D("-50")

    clean = price_bond(bond, expected)["clean_price"]
    solved = yield_from_clean_price(bond, clean)

    assert abs(solved["yield_percent"] - expected) < D("0.000001")

@pytest.mark.parametrize("frequency", [1, 2, 4, 12])
def test_yield_solver_round_trip_all_frequencies(frequency):
    bond = terms(frequency=frequency)
    expected = D("4.5")

    clean = price_bond(bond, expected)["clean_price"]
    solved = yield_from_clean_price(bond, clean)

    assert abs(solved["yield_percent"] - expected) < D("0.000001")

def test_yield_solver_round_trip():
    bond = terms()
    expected = D("5.75")

    clean = price_bond(bond, expected)["clean_price"]
    solved = yield_from_clean_price(bond, clean)

    assert abs(solved["yield_percent"] - expected) < D("0.000001")


def test_yield_solver_rejects_nonpositive_target_price():
    with pytest.raises(ValueError):
        yield_from_clean_price(terms(), D("0"))


# Risk analytics tests

def test_risk_metrics_are_positive():
    result = bond_risk_metrics(terms(), D("5"))

    assert result["macaulay_duration"] > 0
    assert result["modified_duration"] > 0
    assert result["convexity"] > 0


def test_modified_duration_is_less_than_macaulay_for_positive_yield():
    result = bond_risk_metrics(terms(), D("5"))

    assert result["modified_duration"] < result["macaulay_duration"]


def test_price_elasticity_is_negative_for_positive_yield():
    result = bond_risk_metrics(terms(), D("5"))

    assert result["price_elasticity"] < 0

def test_irregular_first_coupon_period_rejected():
    bond = terms(issue_date=date(2024, 1, 10))

    with pytest.raises(
        ValueError,
        match="Irregular first coupon periods are not supported",
    ):
        coupon_schedule(bond)


# Input validation tests

def test_invalid_settlement_rejected():
    with pytest.raises(ValueError):
        price_bond(
            terms(settlement_date=date(2028, 1, 15)),
            D("5"),
        )


def test_invalid_frequency_rejected():
    with pytest.raises(ValueError):
        price_bond(terms(frequency=3), D("5"))


def test_nonpositive_face_value_rejected():
    with pytest.raises(ValueError):
        price_bond(terms(face_value=D("0")), D("5"))


def test_negative_coupon_rejected():
    with pytest.raises(ValueError):
        price_bond(terms(coupon_rate=D("-1")), D("5"))
