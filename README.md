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

For local Python execution:
- Python 3.11 or later.
- pip.

For Docker execution:
- Docker Desktop.
- Docker Compose.

## Run with Docker Compose (Recommended)

Docker Compose builds the application image and starts the application with a single command.

Make sure Docker Desktop is running. From the project root directory, execute:

    docker compose up --build

Open the dashboard in your browser:

http://localhost:8000

Check application health:

    curl http://localhost:8000/health

To stop the application, press Ctrl+C and run:

    docker compose down

## Run locally on Windows

Create and activate a virtual environment:

    python -m venv .venv
    .venv\Scripts\activate

Install dependencies:

    python -m pip install -r requirements.txt

Set the Python source path and start the application:

    set PYTHONPATH=src
    python -m bondforge

Open http://localhost:8000 in your browser.

## Run locally on macOS/Linux

Create and activate a virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate

Install dependencies:

    python -m pip install -r requirements.txt

Set the Python source path and start the application:

    export PYTHONPATH=src
    python -m bondforge

Open http://localhost:8000 in your browser.

## Run tests

Windows CMD:

    set PYTHONPATH=src
    python -m pytest -v

macOS/Linux:

    PYTHONPATH=src python -m pytest -v

## Run with Docker (Alternative)

Build the Docker image:

    docker build -t bondforge .

Start the container:

    docker run --rm -p 8000:8000 bondforge

Open http://localhost:8000 in your browser.

## API Endpoints

- GET /health - Application health check.
- POST /api/price - Calculate bond prices and risk metrics.
- POST /api/yield - Calculate yield from a target clean price.

Interactive API documentation:

http://localhost:8000/docs

## Engineering Assumptions and Limitations

This is an initial working implementation, not a production-grade market-convention library.

Coupon dates are unadjusted and generated backwards from maturity. Business-day calendars, payment-date adjustments, ex-coupon periods, irregular first/last coupon stubs, make-whole provisions, floating-rate bonds and market-specific settlement rules are not currently supported.

Pricing results should be interpreted within these implemented assumptions.

Benchmark claims should only be added after measurements on a documented environment.

## Ownership and Provenance

This repository is being developed as a separate individual assignment. It does not include the HSIF team repository.

Any third-party or previously authored code used later must be documented with permission and provenance.