from streamlit_app import calculate_tiered_bill, recommendations


def test_tiered_bill_is_positive():
    bill = calculate_tiered_bill(total_kwh=250, base_rate=8)
    assert bill > 0


def test_recommendations_return_list():
    tips = recommendations(extra_cost=900, rate=12)
    assert isinstance(tips, list)
    assert len(tips) >= 2
