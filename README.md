# BondForge - High-Precision Bond Pricing Engine

BondForge is an independent implementation for the Yubi Engineering Campus Challenge, Problem 1: High-Precision Bond Pricing Engine.

## Features

- Decimal-based deterministic bond pricing.
- Annual, semi-annual, quarterly and monthly coupon frequencies.
- ACT/ACT-ISDA, ACT/360, ACT/365F and 30E/360 day-count conventions.
- Coupon schedule generation and discounted cash-flow breakdown.
- Clean price, dirty price and accrued interest.
- Bisection-based yield-to-price solver.
- Macaulay duration, modified duration and convexity calculations.
- FastAPI backend and responsive browser dashboard.

## Requirements

- Python 3.11 or later.
- pip.

## Run locally on Windows

```cmd
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
set PYTHONPATH=src
python -m bondforge
```

Open http://localhost:8000 in your browser.

## Run locally on macOS/Linux

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export PYTHONPATH=src
python -m bondforge
```

## Run tests

Windows CMD:

```cmd
set PYTHONPATH=src
python -m pytest -v
```

macOS/Linux:

```bash
PYTHONPATH=src python -m pytest -v
```

## Docker

```bash
docker build -t bondforge .
docker run --rm -p 8000:8000 bondforge
```

## API endpoints

- `GET /health`
- `POST /api/price`
- `POST /api/yield`
- Interactive API documentation: http://localhost:8000/docs

## Engineering assumptions and limitations

This is an initial working implementation, not a production-grade market-convention library. Coupon dates are unadjusted and generated backwards from maturity. Business-day calendars, payment-date adjustments, ex-coupon periods, irregular first/last coupon stubs, make-whole provisions, floating-rate bonds and market-specific settlement rules are not currently supported.

Pricing results should be interpreted within these implemented assumptions. Benchmark claims should only be added after measurements on a documented environment.

## Ownership and provenance

This repository is being developed as a separate individual assignment. It does not include the HSIF team repository. Any third-party or previously authored code used later must be documented with permission and provenance.
