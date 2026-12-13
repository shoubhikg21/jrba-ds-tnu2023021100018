"""Task 3 - Forecast weekly orders and explain what drives them."""
import os
import sys

import matplotlib

matplotlib.use("Agg")  # save the chart to a file without opening a window
import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf

FORMULA = "orders ~ week_no + festival + ad_spend_k + discount_pct"
NO_FESTIVAL = "orders ~ week_no + ad_spend_k + discount_pct"


def load_weekly(path="data/weekly_orders.csv"):
    """Read the 104 weeks and add week_no = 1, 2, ... as the trend."""
    df = pd.read_csv(path, parse_dates=["week_start"])
    df["week_no"] = range(1, len(df) + 1)
    return df


def time_split(df, test_weeks=16):
    """First weeks for training, last weeks for testing - never shuffled."""
    return df.iloc[:-test_weeks], df.iloc[-test_weeks:]


def fit_model(train, formula=FORMULA):
    """Ordinary least squares regression."""
    return smf.ols(formula, data=train).fit()


# AI-assisted (Claude), checked by me against the Check yourself table
def coef_table(results):
    """One row per term: coef, 95% CI and p-value, 3 decimals."""
    ci = results.conf_int(alpha=0.05)
    table = pd.DataFrame({
        "coef": results.params,
        "ci_low": ci[0],
        "ci_high": ci[1],
        "p_value": results.pvalues,
    })
    return table.round(3)


def baseline_forecast(train, test):
    """Simple baseline: mean of the last 8 training weeks, for every test week."""
    value = train["orders"].iloc[-8:].mean()
    return pd.Series(value, index=test.index)


def mae(actual, predicted):
    """Mean absolute error, 1 decimal."""
    actual = pd.Series(actual, dtype=float).reset_index(drop=True)
    predicted = pd.Series(predicted, dtype=float).reset_index(drop=True)
    return round(float((actual - predicted).abs().mean()), 1)


def mape(actual, predicted):
    """Mean absolute percentage error in %, 1 decimal."""
    actual = pd.Series(actual, dtype=float).reset_index(drop=True)
    predicted = pd.Series(predicted, dtype=float).reset_index(drop=True)
    return round(float(((actual - predicted).abs() / actual.abs()).mean() * 100), 1)


# AI-assisted (Claude), checked by me against the Check yourself table
def what_if(results, week_no, festival, ad_spend_k, discount_pct):
    """Forecast one future week with its 95% prediction interval (whole numbers)."""
    row = pd.DataFrame({
        "week_no": [week_no],
        "festival": [festival],
        "ad_spend_k": [ad_spend_k],
        "discount_pct": [discount_pct],
    })
    frame = results.get_prediction(row).summary_frame(alpha=0.05)
    return (int(round(frame["mean"].iloc[0])),
            int(round(frame["obs_ci_lower"].iloc[0])),
            int(round(frame["obs_ci_upper"].iloc[0])))


# AI-assisted (Claude), checked by me against the Check yourself table
def save_chart(df, test, model_pred, base_pred, path="out/forecast.png"):
    """Actual orders for all weeks, model and baseline for the test weeks."""
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(df["week_start"], df["orders"], color="#555555", label="Actual orders")
    ax.plot(test["week_start"], model_pred, color="#4C72B0", linewidth=2,
            label="Model forecast")
    ax.plot(test["week_start"], base_pred, color="#DD8452", linestyle="--",
            linewidth=2, label="Baseline (mean of last 8 weeks)")
    ax.axvline(test["week_start"].iloc[0], color="grey", linestyle=":", linewidth=1)
    ax.set_title("Weekly orders: actual vs forecast on the last 16 weeks")
    ax.set_xlabel("Week")
    ax.set_ylabel("Orders")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = argv[0] if argv else "data/weekly_orders.csv"
    df = load_weekly(path)
    train, test = time_split(df)

    model = fit_model(train)
    model_pred = model.predict(test)
    base_pred = baseline_forecast(train, test)
    no_fest = fit_model(train, NO_FESTIVAL)

    print(f"Train weeks: {len(train)}, test weeks: {len(test)} "
          f"(first test week {test['week_start'].iloc[0]:%Y-%m-%d})")
    print(f"R-squared (training weeks): {model.rsquared:.3f}")
    print()
    print(coef_table(model).to_string())
    print()
    print(f"Test MAE:  model {mae(test['orders'], model_pred):.1f}, "
          f"baseline {mae(test['orders'], base_pred):.1f}")
    print(f"Test MAPE: model {mape(test['orders'], model_pred):.1f}%, "
          f"baseline {mape(test['orders'], base_pred):.1f}%")
    print(f"ad_spend_k coefficient without festival: "
          f"{no_fest.params['ad_spend_k']:.3f}")

    full = fit_model(df)
    forecast, low, high = what_if(full, 107, 1, 25, 15)
    print(f"Pongal 2026 forecast (week 107, festival 1, ads Rs 25k, discount 15%): "
          f"{forecast} orders (95% prediction interval {low} to {high})")

    os.makedirs("out", exist_ok=True)
    save_chart(df, test, model_pred, base_pred)
    return 0


if __name__ == "__main__":
    sys.exit(main())
