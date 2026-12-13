import pandas as pd
import pytest

import abtest
import analysis
import forecast
import stats_utils


@pytest.fixture(scope="module")
def orders():
    return analysis.clean_orders(analysis.load_raw("data/orders.csv"))


def test_clean_orders_row_count(orders):
    assert len(orders) == 1196


def test_pct_change_uses_old_value():
    assert stats_utils.pct_change(200, 250) == 25.0


def test_sample_size_per_group():
    assert abtest.sample_size_per_group(0.04, 0.008) == 10317


def test_forecast_split():
    train, test = forecast.time_split(forecast.load_weekly())
    assert (len(train), len(test)) == (88, 16)


# ---- my own tests below ----

def test_pct_change_decrease():
    assert stats_utils.pct_change(250, 200) == -20.0

def test_sample_std_divides_by_n_minus_1():
    assert stats_utils.sample_std([2, 4, 4, 4, 5, 5, 7, 9]) == 2.138

def test_proportion_ci():
    assert stats_utils.proportion_ci(48, 1200) == (0.0289, 0.0511)

def test_two_sided_p_value():
    assert stats_utils.two_sided_p(1.96) == 0.05
    assert stats_utils.two_sided_p(-2.896) == 0.0038
    assert stats_utils.two_sided_p(0) == 1.0

def test_bonferroni_multiplies_and_caps_at_1():
    assert stats_utils.bonferroni([0.0001, 0.1343, 0.0384]) == [0.0003, 0.4029, 0.1152]
    assert stats_utils.bonferroni([0.02, 0.5]) == [0.04, 1.0]

def test_mape_skips_zero_actuals():
    assert stats_utils.mape([100, 0, 200], [90, 5, 230]) == 12.5

# --- analysis.py ---
def test_clean_orders_does_not_change_input():
    raw = analysis.load_raw("data/orders.csv")
    before = raw.copy()
    analysis.clean_orders(raw)
    pd.testing.assert_frame_equal(raw, before)


def test_clean_orders_first_row_and_payment(orders):
    assert orders.loc[0, "order_id"] == "NH25001"
    assert orders.loc[0, "revenue"] == 500
    assert set(orders["payment"]) == {"CARD", "COD", "UPI"}


def test_kpis(orders):
    k = analysis.kpis(orders)
    assert k["customers"] == 329
    assert k["revenue"] == 2926610
    assert k["return_pct"] == 5.9


def test_late_rate_table_all_column(orders):
    table = analysis.late_rate_table(orders)
    assert table.loc["SwiftShip", "All"] == 15.9
    assert table.loc["Vel Couriers", "All"] == 10.8


def test_sql_revenue_by_category(orders):
    results = analysis.run_queries(orders)
    top = results["revenue_by_category"].iloc[0]
    assert top["category"] == "Saree"
    assert top["revenue"] == 2225800


def test_load_raw_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        analysis.load_raw("data/no_such_file.csv")


from pathlib import Path


def test_analysis_main_writes_files(tmp_path, monkeypatch):
    src = str(Path("data/orders.csv").resolve())
    monkeypatch.chdir(tmp_path)
    assert analysis.main([src]) == 0
    assert (tmp_path / "out" / "orders_clean.csv").exists()
    assert (tmp_path / "out" / "late_by_courier.png").exists()

# --- abtest.py ---
def test_srm_check_broken_split():
    assert abtest.srm_check(5000, 5300) == 0.0031


def test_proportion_test_is_two_sided():
    up = abtest.proportion_test(200, 5000, 250, 5000)
    down = abtest.proportion_test(250, 5000, 200, 5000)
    assert up["z"] == 2.412
    assert up["p_value"] == down["p_value"] == 0.0159


def test_abtest_main_prints(capsys):
    assert abtest.main([]) == 0
    out = capsys.readouterr().out
    assert "z = 2.896, p-value = 0.0038" in out

# --- forecast.py ---
def test_mae_and_mape():
    assert forecast.mae([10, 20], [12, 17]) == 2.5
    assert forecast.mape([100, 200], [110, 180]) == 10.0


def test_model_beats_baseline():
    df = forecast.load_weekly()
    train, test = forecast.time_split(df)
    model = forecast.fit_model(train)
    model_mae = forecast.mae(test["orders"], model.predict(test))
    base_mae = forecast.mae(test["orders"], forecast.baseline_forecast(train, test))
    assert model_mae < base_mae


def test_pongal_what_if():
    full = forecast.fit_model(forecast.load_weekly())
    assert forecast.what_if(full, 107, 1, 25, 15) == (721, 680, 761)