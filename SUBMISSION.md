# Problem 1 - High-Precision Bond Pricing Engine

**Candidate Name:** Gangavaram Thapaswini Eesha Reddy  
**Institution & Roll Identifier:** Vellore Institute of Technology | 23BCE8965
**GitHub Repository Link:** https://github.com/thapaswinieeshareddy/Bondforge_for_Yubi
**Target Commit Hash:** cc0c998259b2759619752fd3b80cecbdf7371fd5

## 1. Problem Definition

Build a deterministic bond-pricing engine that converts bond terms, settlement date, day-count convention and market yield into clean price, dirty price, accrued interest and an auditable cash-flow valuation. The broader target includes complex term-sheet conventions, high throughput and price elasticity of demand; each supported convention and limitation must be explicit.

## 2. Solution Approach with Use Case

A user enters bond terms in the web interface. The API validates the terms, constructs coupon dates, calculates accrued interest and discounts each remaining cash flow. The result exposes both aggregate prices and the cash-flow-level present values. A separate numerical solver estimates yield from a target clean price.

The initial implementation prioritizes deterministic calculations and transparent outputs over a large feature surface. Decimal arithmetic is used in the pricing core to reduce binary floating-point representation error.

## 3. User Interface Design

The browser interface provides a bond-terms form and a valuation summary with a detailed discounted cash-flow table. FastAPI also exposes interactive API documentation at `/docs`.

## 4. System Architecture & Technical Approach

The core is isolated in `src/bondforge/engine.py`; the HTTP layer is in `api.py`. The engine supports ACT/ACT-ISDA, ACT/360, ACT/365F and 30E/360, with annual, semi-annual, quarterly and monthly coupon frequencies. Cash flows are discounted using annual nominal yield compounded at the coupon frequency. Yield inversion uses a bounded bisection solver.


## 5. Invariants, Concurrency & Edge Conditions

Input validation rejects non-positive face values, negative coupon rates, unsupported coupon frequencies and invalid settlement dates. The test suite currently contains 31 passing tests covering day-count calculations, bond pricing, clean/dirty price reconciliation, accrued interest, price-yield monotonicity, cash-flow ordering, yield-solver round trips, risk metrics, invalid inputs and API behavior. API tests verify successful yield calculation and rejection of unsupported coupon frequencies. Additional tests cover high and negative yields and all supported coupon frequencies (1, 2, 4 and 12).

These tests establish deterministic behavior for the implemented cases. Concurrent workload behavior, irregular first coupon periods are rejected; other irregular stub conventions are not supported, and business-day adjustments have not been fully validated and remain outside the supported scope.

## 6. Empirical Benchmarks & Performance Metrics

Not yet measured. No throughput or latency claims are made in this initial version. Benchmarks will record hardware, Python version, input size, warm-up, repetitions, p50/p95/p99 latency and calls per second.

## 7. Trade-Off Analysis & Scalability Limits

The current engine favors auditability and a small dependency footprint. The initial schedule implementation uses unadjusted coupon dates and does not yet support business-day calendar adjustments, ex-coupon rules or irregular coupon stubs. At higher throughput, CPU cost from per-cash-flow Decimal exponentiation and synchronous API execution may become bottlenecks. Profiling will determine whether to introduce optimized batch processing, worker processes or a compiled pricing kernel while retaining a Decimal reference implementation.

## 8. AI Assistance Audit Log

AI assistance was used for implementation guidance, test planning, documentation review and debugging support. All suggested changes were reviewed and tested by the candidate.

One issue identified during review was that the README used Unix-style environment-variable syntax for starting the application, which would not work directly in Windows CMD. The candidate identified this compatibility issue and corrected the instructions to use set PYTHONPATH=src followed by python -m bondforge. The corrected instructions were reviewed, and the project was subsequently tested on the candidate's Windows environment.

The candidate remains responsible for understanding, validating and defending the submitted implementation.