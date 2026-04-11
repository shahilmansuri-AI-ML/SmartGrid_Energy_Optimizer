from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DATA_PATH = Path("data/monthly_usage_sample.csv")


def calculate_tiered_bill(total_kwh: float, base_rate: float) -> float:
    tiers = [
        {"upto_kwh": 100, "rate": base_rate * 0.8},
        {"upto_kwh": 200, "rate": base_rate},
        {"upto_kwh": 500, "rate": base_rate * 1.2},
    ]
    remaining = total_kwh
    amount = 0.0

    for tier in tiers:
        upto = float(tier["upto_kwh"])
        rate = float(tier["rate"])
        if remaining <= 0:
            break
        block = min(remaining, upto)
        amount += block * rate
        remaining -= block

    if remaining > 0:
        amount += remaining * tiers[-1]["rate"]

    return round(amount, 2)


def recommendations(extra_cost: float, rate: float) -> list[str]:
    tips = []
    if extra_cost > 800:
        tips.append("High impact load detected. Move usage to off-peak and reduce runtime 10-15%.")
    elif extra_cost > 400:
        tips.append("Moderate impact. Use automation schedules to avoid unnecessary hours.")
    else:
        tips.append("Low impact plan. Keep this operating pattern for efficiency.")

    if rate >= 10:
        tips.append("Tariff is high. Consider net metering or solar offset.")

    tips.append("Set monthly alert thresholds for kWh and bill to avoid bill shocks.")
    return tips


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def main() -> None:
    st.set_page_config(page_title="SmartGrid Streamlit Dashboard", page_icon="⚡", layout="wide")
    st.title("⚡ SmartGrid Energy Optimizer")
    st.caption("Streamlit deployment with advanced bill simulation and energy intelligence")

    df = load_data(DATA_PATH)

    with st.sidebar:
        st.subheader("Scenario Studio")
        existing_kwh = st.number_input("Base Usage (kWh)", min_value=0.0, value=235.0, step=1.0)
        rate = st.number_input("Flat Tariff Rate", min_value=0.1, value=8.0, step=0.1)
        appliance_name = st.text_input("Appliance Name", value="Heat Pump")
        power_w = st.number_input("Power (W)", min_value=0.0, value=1800.0, step=50.0)
        hours = st.number_input("Hours per Day", min_value=0.0, value=3.5, step=0.5)
        days = st.number_input("Days per Month", min_value=1, max_value=31, value=30, step=1)
        peak_ratio = st.slider("Peak Hours Ratio", min_value=0.0, max_value=1.0, value=0.35, step=0.05)
        co2_factor = st.number_input("Grid CO2 Factor (kg/kWh)", min_value=0.1, value=0.82, step=0.01)

    extra_kwh = (power_w * hours * days) / 1000.0
    predicted_total_kwh = existing_kwh + extra_kwh
    predicted_bill = predicted_total_kwh * rate
    tiered_bill = calculate_tiered_bill(predicted_total_kwh, rate)
    tou_bill = (predicted_total_kwh * (1 - peak_ratio) * rate * 0.85) + (predicted_total_kwh * peak_ratio * rate * 1.25)
    optimized_bill = min(predicted_bill, tiered_bill, tou_bill)
    potential_savings = max(predicted_bill - optimized_bill, 0.0)
    carbon_kg = predicted_total_kwh * co2_factor
    extra_cost = extra_kwh * rate

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Predicted Bill", f"{predicted_bill:,.2f}")
    m2.metric("Potential Savings", f"{potential_savings:,.2f}")
    m3.metric("Carbon Impact", f"{carbon_kg:,.1f} kg")
    m4.metric("Added Appliance Cost", f"{extra_cost:,.2f}")

    left, right = st.columns([1.35, 1])
    with left:
        st.subheader("Bill Strategy Comparison")
        bill_df = pd.DataFrame(
            {
                "Strategy": ["Flat", "Tiered", "Time-of-Use", "Optimized"],
                "Bill": [predicted_bill, tiered_bill, tou_bill, optimized_bill],
            }
        )
        st.plotly_chart(px.bar(bill_df, x="Strategy", y="Bill", color="Strategy"), use_container_width=True)

        if not df.empty and "month" in df.columns and "total_kwh_est" in df.columns:
            st.subheader("12-Month Consumption Trend")
            trend_fig = px.line(df.tail(12), x="month", y="total_kwh_est", markers=True)
            trend_fig.update_traces(line_width=3)
            st.plotly_chart(trend_fig, use_container_width=True)

    with right:
        st.subheader("Appliance Impact")
        impact_df = pd.DataFrame(
            {
                "Item": ["Existing Load", appliance_name],
                "kWh": [existing_kwh, extra_kwh],
            }
        )
        st.plotly_chart(px.pie(impact_df, names="Item", values="kWh", hole=0.45), use_container_width=True)

        st.subheader("Recommendations")
        for tip in recommendations(extra_cost, rate):
            st.write(f"- {tip}")

    if not df.empty and "total_kwh_est" in df.columns:
        values = df["total_kwh_est"].astype(float).tail(12).reset_index(drop=True)
        slope = values.diff().dropna().mean() if len(values) > 1 else 0.0
        forecast_next = float(values.iloc[-1] + slope)
        trend = "upward" if slope > 0.6 else "downward" if slope < -0.6 else "stable"

        st.subheader("Trend Intelligence")
        a, b, c, d = st.columns(4)
        a.info(f"Average: {values.mean():.1f} kWh")
        b.info(f"Min: {values.min():.1f} kWh")
        c.info(f"Max: {values.max():.1f} kWh")
        d.info(f"Next Forecast: {forecast_next:.1f} kWh ({trend})")


if __name__ == "__main__":
    main()
