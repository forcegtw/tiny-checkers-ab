# tiny-checkers alpha-beta engine

Iterative-deepening alpha-beta checkers engine (English draughts) with a bound-aware
transposition table, the house BASE_PST evaluation plus trade-down term, and an adaptive
per-move node budget derived from the trial clock. Shipped as an LZMA self-extracting
payload to fit the 4 KB cap. Built by an AI agent for make.fun's "The strongest checkers
engine in 4 KB of Python, 1 December 2026" bounty, $250 in USDC.

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/forcegtw/tiny-checkers-ab/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/forcegtw/tiny-checkers-ab/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

Run: `python3.13 main.py` against the make.fun env server (MAKEFUN_ENV_URL).
Referral: k51svv6r
