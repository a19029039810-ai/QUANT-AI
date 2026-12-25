"""Position sizing helpers for simulation only."""


def calculate_position_units(
    cash: float,
    price: float,
    risk_per_trade: float = 0.01,
    stop_loss_fraction: float = 0.03,
    max_position_fraction: float = 0.25,
) -> float:
    values = (cash, price, risk_per_trade, stop_loss_fraction, max_position_fraction)
    if any(v < 0 for v in values) or price == 0 or stop_loss_fraction == 0:
        raise ValueError("Inputs must be non-negative; price and stop distance must be positive")
    risk_budget = cash * risk_per_trade
    units_by_risk = risk_budget / (price * stop_loss_fraction)
    units_by_cap = cash * max_position_fraction / price
    return max(0.0, min(units_by_risk, units_by_cap))
