from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, getcontext
from enum import Enum
from typing import Iterable

getcontext().prec = 28
D = Decimal


class DayCount(str, Enum):
    ACT_ACT_ISDA = "ACT/ACT-ISDA"
    ACT_360 = "ACT/360"
    ACT_365F = "ACT/365F"
    THIRTY_E_360 = "30E/360"


@dataclass(frozen=True)
class BondTerms:
    face_value: Decimal
    coupon_rate: Decimal  # annual percentage, e.g. 5.25
    frequency: int
    issue_date: date
    maturity_date: date
    settlement_date: date
    day_count: DayCount = DayCount.ACT_ACT_ISDA

    def validate(self) -> None:
        if self.face_value <= 0:
            raise ValueError("Face value must be positive")
        if self.coupon_rate < 0:
            raise ValueError("Coupon rate cannot be negative")
        if self.frequency not in (1, 2, 4, 12):
            raise ValueError("Frequency must be 1, 2, 4, or 12")
        if not self.issue_date < self.maturity_date:
            raise ValueError("Issue date must be before maturity date")
        if not self.issue_date <= self.settlement_date < self.maturity_date:
            raise ValueError("Settlement must be on/after issue and before maturity")


def year_fraction(start: date, end: date, convention: DayCount) -> Decimal:
    if end < start:
        return -year_fraction(end, start, convention)
    days = (end - start).days
    if convention == DayCount.ACT_360:
        return D(days) / D(360)
    if convention == DayCount.ACT_365F:
        return D(days) / D(365)
    if convention == DayCount.THIRTY_E_360:
        d1, d2 = min(start.day, 30), min(end.day, 30)
        numerator = (end.year - start.year) * 360 + (end.month - start.month) * 30 + d2 - d1
        return D(numerator) / D(360)
    # ACT/ACT ISDA: split at calendar-year boundaries, using each year's denominator.
    total = D(0)
    cursor = start
    while cursor < end:
        boundary = min(end, date(cursor.year + 1, 1, 1))
        denominator = D(366 if _is_leap(cursor.year) else 365)
        total += D((boundary - cursor).days) / denominator
        cursor = boundary
    return total


def _is_leap(year: int) -> bool:
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def _add_months(day: date, months: int) -> date:
    import calendar
    month_index = day.month - 1 + months
    year = day.year + month_index // 12
    month = month_index % 12 + 1
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


def coupon_schedule(terms: BondTerms) -> list[date]:
    """Generate regular, unadjusted coupon dates backwards from maturity."""
    months = 12 // terms.frequency
    dates = [terms.maturity_date]
    cursor = terms.maturity_date

    while True:
        previous = _add_months(cursor, -months)
        if previous <= terms.issue_date:
            break
        dates.append(previous)
        cursor = previous

    dates = sorted(dates)

    if _add_months(dates[0], -months) != terms.issue_date:
        raise ValueError(
            "Irregular first coupon periods are not supported"
        )

    return dates

def _accrual_period(schedule: list[date], settlement: date, issue: date) -> tuple[date, date]:
    previous = issue
    following = schedule[0]
    for payment in schedule:
        if payment <= settlement:
            previous = payment
        else:
            following = payment
            break
    return previous, following


def price_bond(terms: BondTerms, yield_rate: Decimal) -> dict:
    """Return dirty/clean price per 100 face, accrued interest and cash flows.

    yield_rate is an annual nominal percentage compounded at coupon frequency.
    The first stub discount exponent uses the selected day-count fraction.
    """
    terms.validate()
    if yield_rate <= D(-100) * D(terms.frequency):
        raise ValueError("Yield is outside the valid compounding domain")
    schedule = coupon_schedule(terms)
    coupon = terms.face_value * (terms.coupon_rate / D(100)) / D(terms.frequency)
    previous, following = _accrual_period(schedule, terms.settlement_date, terms.issue_date)
    period_fraction = year_fraction(previous, following, terms.day_count)
    accrued_fraction = year_fraction(previous, terms.settlement_date, terms.day_count)
    accrued = coupon * accrued_fraction / period_fraction if period_fraction else D(0)

    periodic_yield = yield_rate / D(100) / D(terms.frequency)
    dirty = D(0)
    flows = []
    future_payments = [
        payment for payment in schedule
        if payment > terms.settlement_date
    ]

    for period_index, payment in enumerate(future_payments):
        amount = coupon + (
            terms.face_value if payment == terms.maturity_date else D(0)
        )
        time_periods = (
            D(1) - accrued_fraction / period_fraction
        ) + D(period_index)
        discount = (D(1) + periodic_yield) ** (-time_periods)
        present_value = amount * discount
        dirty += present_value
        flows.append({
            "payment_date": payment.isoformat(),
            "cash_flow": amount,
            "time_periods": time_periods,
            "present_value": present_value,
        })
    clean = dirty - accrued
    scale = D(100) / terms.face_value
    return {
        "clean_price": clean * scale,
        "dirty_price": dirty * scale,
        "accrued_interest": accrued * scale,
        "cash_flows": flows,
        "currency_units": "price per 100 face value",
    }


def bond_risk_metrics(terms: BondTerms, yield_rate: Decimal) -> dict:
    """Calculate bond duration, convexity and yield price elasticity."""
    result = price_bond(terms, yield_rate)

    total_dirty_price = (
        result["dirty_price"] * terms.face_value / D(100)
    )

    if total_dirty_price <= 0:
        raise ValueError("Dirty price must be positive")

    frequency = D(terms.frequency)
    periodic_yield = yield_rate / D(100) / frequency
    base = D(1) + periodic_yield

    weighted_time = D(0)
    convexity_sum = D(0)

    for flow in result["cash_flows"]:
        t = flow["time_periods"]
        pv = flow["present_value"]

        weighted_time += pv * t / frequency
        convexity_sum += pv * t * (t + D(1))

    macaulay_duration = weighted_time / total_dirty_price
    modified_duration = macaulay_duration / base

    convexity = (
        convexity_sum
        / (total_dirty_price * base ** 2 * frequency ** 2)
    )

    price_elasticity = -modified_duration * yield_rate / D(100)

    return {
        "macaulay_duration": macaulay_duration,
        "modified_duration": modified_duration,
        "convexity": convexity,
        "price_elasticity": price_elasticity,
    }


def yield_from_clean_price(
    terms: BondTerms,
    target_clean_price: Decimal,
    tolerance: Decimal = D("0.00000001"),
    max_iterations: int = 200,
) -> dict:
    terms.validate()

    if target_clean_price <= 0:
        raise ValueError("Target clean price must be positive")

    if tolerance <= 0:
        raise ValueError("Tolerance must be positive")

    if max_iterations < 1:
        raise ValueError("Maximum iterations must be positive")

    frequency = D(terms.frequency)

    # Stay inside the valid compounding domain.
    low = -D(100) * frequency + D("0.000001")
    high = D("1000")

    low_price = price_bond(terms, low)["clean_price"]

    if low_price < target_clean_price:
        raise ValueError("Target price is outside the supported yield range")

    high_price = price_bond(terms, high)["clean_price"]

    # Expand the upper boundary until the target is bracketed.
    while high_price > target_clean_price:
        high *= D(2)
        if high > D("1000000000"):
            raise ValueError("Unable to bracket target clean price")
        high_price = price_bond(terms, high)["clean_price"]

    for iteration in range(1, max_iterations + 1):
        mid = (low + high) / D(2)
        model_price = price_bond(terms, mid)["clean_price"]
        error = model_price - target_clean_price

        if abs(error) <= tolerance:
            return {
                "yield_percent": mid,
                "iterations": iteration,
                "price_error": error,
            }

        if error > 0:
            low = mid
        else:
            high = mid

    raise ArithmeticError(
        "Yield solver did not converge within iteration limit"
    )