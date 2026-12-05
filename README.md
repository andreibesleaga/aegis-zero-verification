# aegis-zero-verification

[![tests](https://github.com/andreibesleaga/aegis-zero-verification/actions/workflows/tests.yml/badge.svg)](https://github.com/andreibesleaga/aegis-zero-verification/actions/workflows/tests.yml)

This repository recomputes every figure of the article "Historical Systems for Modern Resilience:
Re-Engineering Pre-Electric Civilization with Twenty-First-Century Science" by Andrei N. Besleaga (2026),
published on Zenodo: <https://doi.org/10.5281/zenodo.24858227>.
The article defines AEGIS-ZERO v3, a signalling protocol that needs no electricity.
Each number is computed by code in `src/aegis_zero/` and asserted by at least one test.
The article cites this repository at version 1.0.0 (tag `v1.0.0`).

## How to run

Python 3.11 or later (tested on 3.11, 3.12, 3.13 and 3.14). The library uses only the standard library. The tests need `pytest` and `pytest-bdd`
(and `pytest-cov` for the coverage figure), pinned in `requirements-dev.txt`.

```bash
uv venv
uv pip install -r requirements-dev.txt
PYTHONPATH=src .venv/bin/python -m aegis_zero     # prints every figure, about 20 seconds
.venv/bin/python -m pytest                        # about 30 seconds
.venv/bin/python -m pytest --cov=aegis_zero       # adds line coverage of src/
```

Without `uv`: `python -m venv .venv`, then `.venv/bin/pip install -r requirements-dev.txt`, and the same
commands. The Monte Carlo runs use fixed seeds, so the output is the same on every run. The tests use no
network and no clock.

The same suite runs on GitHub on every push, on Python 3.11 and 3.14 (`.github/workflows/tests.yml`). The
run fails when a test fails or when line coverage of `src/` is below 100 %.

## The protocol in brief

**Frame.** Six symbols over the field GF(5): `s1 s2 s3 s4 P1 P2`.

- `s1`: direction and sequence. 0 = A to B, seq 0; 1 = A to B, seq 1; 2 = B to A, seq 0; 3 = B to A, seq 1;
  4 = hourly heartbeat.
- `s2`: epoch authentication symbol. `s3`: priority class. `s4`: detail code.
- `P1 = (s1 + s2 + s3 + s4) mod 5`.
- `P2 = (s1 + 2 s2 + 3 s3 + 4 s4 + salt) mod 5`, where `salt` (0 to 4) is the epoch salt.
- Syndrome: `z1 = (s1+s2+s3+s4 - P1) mod 5`, `z2 = (s1+2s2+3s3+4s4+salt - P2) mod 5`.
  A frame is valid when `(z1, z2) = (0, 0)`.

The code is a linear [6,4,3] code: 625 frames, minimum distance 3, 9.29 bits per frame.

**Hearth states.** Three hearths give eight patterns, all used once:
QUIET 000, S0 100, S1 010, S2 001, S3 110, S4 011, ACK 101, NACK 111.
A data symbol of value v is shown as state Sv.

**Modes.** Slot and guard time per symbol, repetition, and the noise level up to which the mode is used.

| Mode | Slot / guard | Repetition | Full ACK cycle | Noise ceiling |
|---|---|---|---|---|
| 1 | 30 s / 15 s | 1 | 5.25 min | 10 % |
| 2 | 60 s / 30 s | 2 | 19.5 min | 25 % |
| 3 | 120 s / 60 s | 3 | 57.0 min | 35 % |

A full ACK cycle is 6 data symbols times the repetition, plus one ACK slot, each slot as long as slot plus guard.
Mode 4 (gong, horn or a runner with a sealed slip) takes over above 41 % noise, where the channel capacity
falls below the rate of mode 3.

**Runbook B, sender** (`arq.Sender`). Compose the frame, send, wait for the answer. Flip the sequence bit only
on ACK. After three failures in a row (NACK or timeout), step down one mode (1 to 2 to 3).

**Runbook C, receiver** (`arq.Receiver`). Checks in this order:

1. Syndrome not zero: answer NACK, discard, do not relay.
2. Auth symbol wrong: no answer, no relay, quarantine the frame.
3. Heartbeat (`s1 = 4`): answer ACK, do not relay, leave the sequence numbers alone.
4. Sequence number new: record it, relay, answer ACK.
5. Sequence number equal to the last one: answer ACK again, do not relay.

The order of checks 1 and 2, and the handling of the heartbeat, are the choices of this repository.
The article's runbook states the outcome of each case, not the order.

**Runbooks A and D** (daily start-up, fog failover) are procedures for people. They have no code here.

## Figures, where they are computed, which test asserts them

Paths are under `src/aegis_zero/` and `tests/`. Unit tests are in `tests/unit/`, scenarios in
`tests/features/` with steps in `tests/steps/`.

| Figure | Computed in | Asserted by |
|---|---|---|
| Weight enumerator 1, 0, 0, 80, 120, 264, 160; minimum distance 3 | `code.weight_enumerator`, `minimum_weight` | `test_code.py`: `test_weight_enumerator`, `test_minimum_distance_is_3` |
| Singleton bound 3; sphere size 25; 25 syndromes | `code.singleton_bound`, `hamming_sphere_size`, `syndrome_count` | `test_code.py::test_bounds`; `detection.feature` |
| 15,000 of 15,000 single errors and 150,000 of 150,000 double errors detected (salt 0 and 2) | `code.count_errors` | `test_code.py`: `test_every_single_error_is_detected`, `test_every_double_error_is_detected`; `detection.feature` |
| Transpositions all detected: 2,500 adjacent, 1,500 adjacent data, 3,000 data swaps, 7,500 all swaps | `code.count_swaps` | `test_code.py::test_transpositions_all_detected`; `detection.feature` |
| 5x5 correction table; 15,000 of 15,000 single errors corrected | `code.correction_table`, `correct`, `published_table_is_correct` | `test_code.py`: `test_correction_table_entries`, `test_published_table_rows_as_printed`, `test_single_error_correction_exhaustive` |
| Blind correction: 12,000 of 12,000 double errors end as wrong data | `code.blind_correction_double_errors` | `test_code.py::test_blind_correction_turns_every_double_error_into_a_wrong_frame`; `detection.feature` |
| Worked trace: frame 0 1 0 1 2 3; syndromes (1,4) and (0,2); accept, relay, duplicate | `code.encode`, `syndrome`; `arq.Receiver` | `test_code.py`, `test_arq.py::test_canonical_worked_trace`; `worked_trace.feature` |
| Draft v2 (Z4): distance 2; 1,536 of 34,560 double errors, 64 of 960 adjacent swaps, 320 of 1,152 data swaps undetected; 6.67 %, 27.78 %, 4.44 %; trace frame 0 1 0 1 2 1; enumerators | `draft_v2`, `code.count_errors`, `count_swaps` | `test_draft_v2.py`; `detection.feature` |
| Undetected-error probability, v2 against v3, p = 1 % to 15 %, ratios 53.8 to 4.0; two or more errors in six symbols | `channel.undetected_probability`, `at_least_two_errors` | `test_channel.py::test_undetected_probability_full_enumerators`, `test_two_or_more_errors_in_six_symbols` |
| Silent corruption with the auth-symbol rule, ratios 88.9 to 6.0, and the article's table of rates | `channel.undetected_probability` with `code.weight_enumerator(..., auth_unchanged=True)` | `test_channel.py::test_silent_corruption_with_auth_symbol_rule` |
| Capacity at 1 % to 50 %; rates 1.548, 0.774, 0.516; capacity equals rate at 12.1 %, 32.1 %, 41.4 % | `channel.capacity`, `rate`, `crossing` | `test_channel.py`; `capacity.feature` |
| 625/256 = 2.44; log2(625) = 9.29 bits | `channel.bits_per_frame` | `test_channel.py::test_message_space`; `limits.feature` |
| Cycle 5.25, 19.5, 57.0 min; 1.769, 0.476, 0.163 bits/min; net 1.327, 0.357, 0.122 | `modes.cycle_minutes`, `bits_per_minute`, `net_bits_per_minute` | `test_modes.py`; `capacity.feature` |
| Monte Carlo, seed 20261204, 200,000 messages per case, no auth rule | `arq.simulate_sequence` | `test_arq.py::test_seeded_run_without_auth_rule` |
| Monte Carlo, seed 7, 300,000 messages per case, auth rule; agreement with the article's table | `arq.simulate_sequence(..., auth_rule=True)` | `test_arq.py`: `test_seeded_run_with_auth_rule`, `test_seeded_run_agrees_loosely_with_the_article_table` |
| Frame success and wrong-accept rates at the mode ceilings | `modes.frame_outcome` | `test_modes.py::test_frame_outcomes_at_the_mode_ceilings`; `capacity.feature` |
| 51 hops for 720 km at 14 km; 4.5 h in mode 1, 16.7 h in mode 2 | `modes.hops`, `latency_hours` | `test_modes.py`; `limits.feature` |
| Heartbeat load 9 %, 32 %, 95 % of the hour | `modes.heartbeat_load_percent` | `test_modes.py::test_heartbeat_load_percent_of_the_hour`; `limits.feature` |
| One-hearth misreadings of ACK, NACK, QUIET, S0 | `hearths.one_hearth_misreadings` | `test_hearths.py`; `hearths.feature` |
| Earth bulge 1.26, 2.83, 3.85, 7.85 m; line of sight 31.9 and 34.5 km; refraction factor 1.147 | `physics.bulge_m`, `line_of_sight_km`, `refraction_factor` | `test_physics.py`; `field.feature` |
| Visual angle 0.98, 1.47, 2.46 arcmin at 14 km; 11.5 and 6.9 km; scopes 9.8 to 14.7 and 29.5 to 44.2 arcmin | `physics.visual_angle_arcmin`, `distance_km` | `test_physics.py`; `field.feature` |
| Viscosity change 124.6 % and 30.4 % (18.2 min per hour) | `physics.percent_increase`, `drift_minutes_per_hour` | `test_physics.py` |
| Water clock: 2.21 m/s, 8.59 L/h; Reynolds number 1,854, 2,544, 3,315, 4,163 at 0, 10, 20, 30 C | `physics.jet_velocity`, `flow_litres_per_hour`, `reynolds` | `test_physics.py`; `field.feature` |
| Fuel 403.2 kg, pilot 84 kg, plan 225 kg, saving 44 % (brazier alone 79 %) | `physics.hearth_fuel_kg`, `pilot_plan_kg`, `saving_percent` | `test_physics.py::test_fuel_budget`, `test_fuel_saving_percent`; `field.feature` |
| Crew 6 and 9 minimum, 8 and 12 resilient | `physics.minimum_crew`, `RESILIENT_CREW` | `test_physics.py`; `field.feature` |
| Solar noon differs by 42.7 s between towers 14 km apart at 45 N | `physics.solar_noon_offset_s` | `test_physics.py`; `limits.feature` |
| Damm: Latin square; 572 gives 5724; 36,000 of 36,000 single errors; 2,700 of 2,700 swaps | `damm.is_latin_square`, `check_digit`, `single_error_counts`, `adjacent_swap_counts` | `test_damm.py`; `damm.feature` |
| Damm phonetic swaps: 480 tried, 22 undetected, all of them 12 and 20; 13 and 30 to 19 and 90 all detected | `damm.phonetic_swap_counts`, `phonetic_undetected_states` | `test_damm.py`; `damm.feature` |
| EAN-13 and ISBN-13 miss 10 of 90 adjacent transpositions (digits that differ by 5) | `damm.ean13_adjacent_misses` | `test_damm.py`; `damm.feature` |
| GNFS cost 2^116.9 and 2^228.4; Shor needs 5 times the qubits and 125 times the gates; 1,399 qubits scale to 6,995 | `crypto.gnfs_log2_cost`, `shor_qubit_ratio`, `shor_gate_ratio`, `scaled_qubits` | `test_crypto.py`; `limits.feature` |
| Forgery bounds 1/25, 1/125, 1/625; Grover halves the key length | `crypto.forgery_bound`, `grover_security_bits` | `test_crypto.py`; `limits.feature` |

The 1,399 logical qubits for RSA-2048 are the figure quoted in the article. The code scales it; it does not derive it.

## Error model and its limits

- The channel is a symmetric 5-ary channel. Each symbol is received correctly with probability 1 - p.
  Otherwise it becomes one of the four other values, each with probability p / 4. Errors are independent
  between symbols. Real fog and wind are not independent from one symbol to the next.
- A silent corruption is a frame that arrives changed, passes both parities and has its auth symbol `s2`
  unchanged. A frame whose auth symbol changed is rejected. This is the auth-symbol rule. It is used in
  `modes.frame_outcome`, in the second Monte Carlo run and in the "auth" columns of the probability table.
  The first Monte Carlo run counts every changed frame that passes the parities.
- The Monte Carlo model: four data symbols, at most 4 attempts per message (3 retries), a 10 % chance that an
  ACK is lost, and duplicates suppressed at the receiver. "arq" rejects a frame with a non-zero syndrome.
  "fec" corrects blindly by the 5x5 table first.
- The code is exhaustively checked: every error pattern named above is applied to every frame, and the counts
  are asserted. Nothing in the code part is sampled.
- The relay rules (runbooks B and C) are tested by scenarios. They are not model-checked.
- The physics are calculations from stated constants (water viscosity, gravity, Earth radius, discharge
  coefficient 0.61). They are not field measurements.
- The article prints a Reynolds number of about 3,309 at 20 C, from the jet velocity rounded to 2.21 m/s.
  Unrounded, the code gives 3,315.
- Latency convention: the hop count is the distance divided by the hop length without rounding
  (720 / 14 = 51.43). The article quotes the rounded count, 51. The hours use the unrounded count.

## Known limits of the protocol

- One frame carries log2(625) = 9.29 bits and needs 5.25 minutes per hop in mode 1.
- 720 km at 14 km per hop is 51 hops. An alert needs at least 4.5 hours in mode 1 and 16.7 hours in mode 2.
- An hourly heartbeat uses 9 %, 32 % and 95 % of the hour on a link in modes 1, 2 and 3.
- Misreading one hearth: ACK becomes S0, S2 or NACK. NACK becomes S3, S4 or ACK. QUIET becomes S0, S1 or S2.
  S0 becomes QUIET, S3 or ACK.
- At the mode ceilings a frame is clean 53.1 %, 32.4 % and 21.0 % of the time (modes 1, 2, 3). A wrong frame is
  accepted 0.05 %, 0.90 % and 2.53 % of the time, so 0.1 %, 2.7 % and 10.8 % of accepted frames are wrong.
  One delivery needs about 10, 59 and 243 minutes per hop.
- Solar noon differs by about 43 seconds between towers 14 km apart east to west at 45 degrees north.
- Blind single-error correction turns every double error into a wrong frame. The protocol uses detection and
  retransmission for life-safety traffic.

## Layout

```text
src/aegis_zero/    code, draft_v2, hearths, channel, arq, modes, physics, damm, crypto, report
tests/unit/        one file per module
tests/features/    Gherkin scenarios
tests/steps/       pytest-bdd step definitions
```

## Cite

Besleaga, A. N. (2026). *aegis-zero-verification* (version 1.0.0).
<https://github.com/andreibesleaga/aegis-zero-verification>

The article: Besleaga, A. N. (2026). *Historical Systems for Modern Resilience: Re-Engineering Pre-Electric
Civilization with Twenty-First-Century Science*. Zenodo. <https://doi.org/10.5281/zenodo.24858227>

The same data, with the author's ORCID, is in `CITATION.cff`.

## Licence

Apache License 2.0. The full text is in `LICENSE`.
