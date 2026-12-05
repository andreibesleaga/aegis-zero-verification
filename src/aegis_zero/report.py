"""Print every figure of the article, grouped as in the article."""
import itertools

from . import arq, channel, code, crypto, damm, draft_v2, hearths, modes, physics

PLAIN_SEED, PLAIN_TRIALS = 20261204, 200_000
AUTH_SEED, AUTH_TRIALS = 7, 300_000
NOISE_LEVELS = (0.02, 0.05, 0.10, 0.15)
CASES = [(p, m) for p in NOISE_LEVELS for m in ("arq", "fec")]
RATES = (0.01, 0.02, 0.05, 0.10, 0.15)


def _percent(x):
    return "%.1f %%" % (x * 100)


def code_section():
    words = code.codewords()
    enumerator = code.weight_enumerator(words)
    swaps = {
        "adjacent transpositions (5 pairs)": [(i, i + 1) for i in range(5)],
        "adjacent data transpositions": [(0, 1), (1, 2), (2, 3)],
        "arbitrary data swaps": list(itertools.combinations(range(4), 2)),
        "all 15 swaps": list(itertools.combinations(range(6), 2)),
    }
    lines = [
        "GF(5) code [6,4,3]",
        "weight enumerator A_w: %s" % enumerator,
        "minimum distance: %d" % code.minimum_weight(enumerator),
        "Singleton bound n-k+1: %d; sphere size 1+n(q-1): %d; syndromes q^(n-k): %d" % (
            code.singleton_bound(6, 4), code.hamming_sphere_size(6, 5), code.syndrome_count(6, 4, 5)),
        "auth-symbol-unchanged enumerator: %s" % code.weight_enumerator(words, auth_unchanged=True),
    ]
    for weight, name in ((1, "single"), (2, "double")):
        lines.append("%s errors: %d tried, %d undetected" % ((name,) + code.count_errors(words, 5, weight)))
    for name, pairs in swaps.items():
        lines.append("%s: %d tried, %d undetected" % ((name,) + code.count_swaps(words, pairs)))
    lines += [
        "single-error correction: %d tried, %d corrected" % code.single_error_correction_counts(),
        "printed 5x5 table correct: %s" % code.published_table_is_correct(),
        "trace frame, data (0,1,0,1), salt 2: %s" % (code.encode((0, 1, 0, 1), 2),),
        "syndrome after wind flip: %s; after s1/s4 swap: %s" % (
            code.syndrome((0, 1, 0, 2, 2, 3), 2), code.syndrome((1, 1, 0, 0, 2, 3), 2)),
        "blind correction of double errors: %d of %d give wrong data" % tuple(
            reversed(code.blind_correction_double_errors())),
    ]
    return lines


def draft_section():
    words = draft_v2.codewords()
    return [
        "Draft v2 over Z4",
        "minimum distance: %d" % draft_v2.minimum_distance(words),
        "weight enumerator: %s" % code.weight_enumerator(words),
        "auth-symbol-unchanged enumerator: %s" % code.weight_enumerator(words, auth_unchanged=True),
        "draft v2 single errors: %d tried, %d undetected" % code.count_errors(words, 4, 1),
        "draft v2 double errors: %d tried, %d undetected" % code.count_errors(words, 4, 2),
        "draft v2 adjacent transpositions: %d tried, %d undetected" % code.count_swaps(
            words, [(i, i + 1) for i in range(5)]),
        "draft v2 data swaps: %d tried, %d undetected" % code.count_swaps(
            words, list(itertools.combinations(range(4), 2))),
        "trace frame, data (0,1,0,1), salt 2: %s" % (draft_v2.encode((0, 1, 0, 1), 2),),
    ]


def undetected_section():
    full3 = code.weight_enumerator(code.codewords())
    full2 = code.weight_enumerator(draft_v2.codewords())
    auth3 = code.weight_enumerator(code.codewords(), auth_unchanged=True)
    auth2 = code.weight_enumerator(draft_v2.codewords(), auth_unchanged=True)
    lines = ["Undetected-error probability, symmetric channel (all words | auth symbol unchanged)"]
    for p in RATES:
        u2, u3 = channel.undetected_probability(full2, p, 4), channel.undetected_probability(full3, p, 5)
        a2, a3 = channel.undetected_probability(auth2, p, 4), channel.undetected_probability(auth3, p, 5)
        lines.append(
            "p=%.2f all: v2 %.6f %% v3 %.7f %% ratio %.1f | auth: v2 %.4f %% v3 %.6f %% ratio %.1f | "
            ">=2 errors %.3f %%" % (p, u2 * 100, u3 * 100, u2 / u3, a2 * 100, a3 * 100, a2 / a3,
                                    channel.at_least_two_errors(p) * 100))
    return lines


def channel_section():
    lines = ["5-ary symmetric channel"]
    lines += ["capacity at p=%s: %.3f bits/symbol" % (p, channel.capacity(p))
              for p in (0.01, 0.05, 0.10, 0.15, 0.25, 0.35, 0.415, 0.5)]
    lines.append("rates mode 1, 2, 3: %s bits/symbol" % " ".join("%.3f" % channel.rate(m) for m in (1, 2, 3)))
    lines.append("capacity crossings p: %s" % " ".join(_percent(channel.crossing(m)) for m in (1, 2, 3)))
    lines.append("625/256 = %.5f; log2(625) = %.4f bits" % (625 / 256, channel.bits_per_frame()))
    return lines


def modes_section():
    lines = ["Modes"]
    for m in (1, 2, 3):
        lines.append("mode %d: cycle %.2f min, %.3f bits/min, net %.3f bits/min" % (
            m, modes.cycle_minutes(m), modes.bits_per_minute(m), modes.net_bits_per_minute(m)))
    lines.append("720 km at 14 km per hop: %d hops, mode 1 %.1f h, mode 2 %.1f h" % (
        modes.hops(720, 14), modes.latency_hours(720, 14, 1), modes.latency_hours(720, 14, 2)))
    lines.append("heartbeat load per hour: " + ", ".join(
        "mode %d %d %%" % (m, modes.heartbeat_load_percent(m)) for m in (1, 2, 3)))
    lines.append("Frame success at the ceilings (auth-symbol rule)")
    for case in modes.CEILING_CASES:
        out = modes.frame_outcome(case)
        lines.append("%s: p_eff %.3f x%d clean %.1f %% wrong accepted %.2f %% wrong share %.1f %% "
                     "cycles %.1f (%.0f min/hop)" % (
                         case.name, case.p_effective, case.copies, out.clean * 100, out.wrong * 100,
                         out.wrong_share * 100, out.cycles, out.minutes_per_hop))
    return lines


def hearths_section():
    lines = ["Hearth states: " + " ".join("%s=%s" % (n, b) for n, b in hearths.STATES.items())]
    for name in ("ACK", "NACK", "QUIET"):
        lines.append("%s misread as: %s" % (name, " ".join(hearths.one_hearth_misreadings(name))))
    return lines


def simulation_section(trials=None):
    plain_n, auth_n = trials or PLAIN_TRIALS, trials or AUTH_TRIALS
    lines = ["Monte Carlo, seed %d, %d messages each (no auth rule)" % (PLAIN_SEED, plain_n)]
    for (p, mode), r in zip(CASES, arq.simulate_sequence(PLAIN_SEED, CASES, plain_n)):
        lines.append("p=%.2f %s clean %.2f silent %.4f undelivered %.2f attempts %.2f" % ((p, mode) + tuple(r)))
    lines.append("Monte Carlo, seed %d, %d messages each (auth rule)" % (AUTH_SEED, auth_n))
    for (p, mode), r in zip(CASES, arq.simulate_sequence(AUTH_SEED, CASES, auth_n, auth_rule=True)):
        lines.append("p=%.2f %s clean %.2f silent %.4f attempts %.2f" % (p, mode, r.clean, r.silent, r.attempts))
    return lines


def physics_section():
    lines = ["Physics"]
    lines += ["bulge %d km: %.2f m" % (d, physics.bulge_m(d)) for d in (8, 12, 14, 20)]
    lines.append("line of sight, 20 m and 20 m: %.1f km geometric, %.1f km with k=7/6" % (
        physics.line_of_sight_km(20, 20), physics.line_of_sight_km(20, 20, k=7 / 6)))
    lines.append("refraction factor for 34.2 km: %.4f" % physics.refraction_factor(34.2, 20))
    lines += ["%d m spacing at 14 km: %.2f arcmin" % (s, physics.visual_angle_arcmin(s, 14)) for s in (4, 6, 10)]
    lines.append("distance for 10 m at 3 and 5 arcmin: %.1f km, %.1f km" % (
        physics.distance_km(10, 3), physics.distance_km(10, 5)))
    lines.append("viscosity change 0 to 30 C: %.1f %%; 10 to 20 C: %.1f %% (%.1f min per hour)" % (
        physics.percent_increase(1.792, 0.798), physics.percent_increase(1.3059, 1.0016),
        physics.drift_minutes_per_hour(1.3059, 1.0016)))
    lines.append("water clock: v %.2f m/s, Q %.2f L/h" % (
        physics.jet_velocity(0.25), physics.flow_litres_per_hour(1.5, 0.25, 0.61)))
    lines += ["Reynolds at %d C: %d" % (t, round(physics.reynolds(t, 1.5, 0.25))) for t in (0, 10, 20, 30)]
    old, pilot, new = physics.hearth_fuel_kg(3, 0.4, 14), physics.hearth_fuel_kg(1, 0.25, 14), physics.pilot_plan_kg(0.25, 14, 141)
    lines.append("fuel: %.1f kg, pilot %.1f kg, new plan %.1f kg, saving %.1f %% (pilot alone %.1f %%)" % (
        old, pilot, new, physics.saving_percent(new, old), physics.saving_percent(pilot, old)))
    lines.append("crew: 2 observers %d (resilient %d), 3 observers %d (resilient %d)" % (
        physics.minimum_crew(2), physics.RESILIENT_CREW[2], physics.minimum_crew(3), physics.RESILIENT_CREW[3]))
    lines.append("solar noon offset, 14 km at 45 N: %.1f s" % physics.solar_noon_offset_s(14, 45))
    return lines


def damm_section():
    return [
        "Damm check digit",
        "table is a Latin square: %s" % damm.is_latin_square(),
        "572 -> check digit %d; 5724 valid: %s" % (damm.check_digit([5, 7, 2]), damm.is_valid([5, 7, 2, 4])),
        "single-digit errors: %d tried, %d undetected" % damm.single_error_counts(),
        "adjacent transpositions: %d tried, %d undetected" % damm.adjacent_swap_counts(),
        "phonetic swaps: %d tried, %d undetected" % damm.phonetic_swap_counts(),
        "undetected 12/20 interim states: %s; 13/30 to 19/90: %s" % (
            damm.phonetic_undetected_states(2), [damm.phonetic_undetected_states(a) for a in range(3, 10)]),
        "EAN-13 adjacent transpositions missed: %d of 90" % damm.ean13_adjacent_misses(),
    ]


def crypto_section():
    return [
        "Cryptography",
        "GNFS RSA-2048: 2^%.1f; RSA-10240: 2^%.1f" % (crypto.gnfs_log2_cost(2048), crypto.gnfs_log2_cost(10240)),
        "Shor, 2048 to 10240 bits: qubits x%.0f, gates x%.0f; %d logical qubits scale to %d" % (
            crypto.shor_qubit_ratio(2048, 10240), crypto.shor_gate_ratio(2048, 10240), 1399,
            crypto.scaled_qubits(1399, 2048, 10240)),
        "MAC forgery: 2 symbols 1/25, 3 symbols 1/125, 4 symbols 1/625 (%s)" % ", ".join(
            "%.2f %%" % (crypto.forgery_bound(t) * 100) for t in (2, 3, 4)),
        "Grover: AES-256 keeps %d bits" % crypto.grover_security_bits(256),
    ]


def render(simulate=True):
    sections = [code_section(), draft_section(), undetected_section(), channel_section(),
                modes_section(), hearths_section()]
    sections.append(simulation_section() if simulate else ["simulation: skipped"])
    sections += [physics_section(), damm_section(), crypto_section()]
    return "\n\n".join("\n".join(section) for section in sections)


def main():
    print(render())
