"""The report prints every figure; these tests check that the lines carry the numbers."""
import pytest

from aegis_zero import report


@pytest.fixture(scope="module")
def text():
    return report.render(simulate=False)


@pytest.mark.parametrize(
    "fragment",
    [
        "weight enumerator A_w: [1, 0, 0, 80, 120, 264, 160]",
        "single errors: 15000 tried, 0 undetected",
        "double errors: 150000 tried, 0 undetected",
        "adjacent transpositions (5 pairs): 2500 tried, 0 undetected",
        "blind correction of double errors: 12000 of 12000 give wrong data",
        "draft v2 double errors: 34560 tried, 1536 undetected",
        "capacity crossings p: 12.1 % 32.1 % 41.4 %",
        "mode 1: cycle 5.25 min",
        "720 km at 14 km per hop: 51 hops, mode 1 4.5 h, mode 2 16.7 h",
        "heartbeat load per hour: mode 1 9 %, mode 2 32 %, mode 3 95 %",
        "ACK misread as: S0 S2 NACK",
        "NACK misread as: S3 S4 ACK",
        "QUIET misread as: S0 S1 S2",
        "water clock: v 2.21 m/s, Q 8.59 L/h",
        "Reynolds at 20 C: 3315",
        "fuel: 403.2 kg, pilot 84.0 kg, new plan 225.0 kg, saving 44.2 %",
        "572 -> check digit 4",
        "single-digit errors: 36000 tried, 0 undetected",
        "phonetic swaps: 480 tried, 22 undetected",
        "EAN-13 adjacent transpositions missed: 10 of 90",
        "GNFS RSA-2048: 2^116.9",
        "MAC forgery: 2 symbols 1/25, 3 symbols 1/125, 4 symbols 1/625",
        "solar noon offset, 14 km at 45 N: 42.7 s",
    ],
)
def test_report_line(text, fragment):
    assert fragment in text


def test_report_without_simulation_says_so(text):
    assert "simulation: skipped" in text


def test_simulation_section_uses_the_seeded_runs():
    lines = report.simulation_section(trials=500)
    assert any(line.startswith("p=0.02 arq") for line in lines)
    assert len(lines) == 1 + 8 + 1 + 8


def test_main_prints_the_report(capsys, monkeypatch):
    monkeypatch.setattr(report, "render", lambda simulate=True: "REPORT")
    report.main()
    assert capsys.readouterr().out == "REPORT\n"


def test_render_with_simulation_includes_its_section(monkeypatch):
    monkeypatch.setattr(report, "simulation_section", lambda: ["simulation lines"])
    assert "simulation lines" in report.render(simulate=True)


def test_python_dash_m_entry_point_calls_main(monkeypatch, capsys):
    import runpy
    monkeypatch.setattr(report, "main", lambda: print("ENTRY"))
    runpy.run_module("aegis_zero", run_name="__main__")
    assert capsys.readouterr().out == "ENTRY\n"
