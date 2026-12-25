"""Pure simulation execution helpers. No exchange order endpoints are used."""
from dataclasses import dataclass


@dataclass
class PaperAccount:
    cash: float = 10_000.0
    units: float = 0.0
    entry_price: float = 0.0

    def equity(self, mark_price: float) -> float:
        return self.cash + self.units * mark_price


def simulated_buy(account: PaperAccount, price: float, units: float,
                  fee_rate: float = 0.001, slippage_rate: float = 0.0005) -> PaperAccount:
    fill = price * (1 + slippage_rate)
    cost = fill * units
    fee = cost * fee_rate
    if price <= 0 or units <= 0 or cost + fee > account.cash:
        raise ValueError("Invalid simulated buy or insufficient cash")
    account.cash -= cost + fee
    account.entry_price = fill
    account.units += units
    return account


def simulated_sell(account: PaperAccount, price: float, fee_rate: float = 0.001,
                   slippage_rate: float = 0.0005) -> PaperAccount:
    if price <= 0 or account.units <= 0:
        return account
    fill = price * (1 - slippage_rate)
    proceeds = fill * account.units
    account.cash += proceeds - proceeds * fee_rate
    account.units = 0.0
    account.entry_price = 0.0
    return account
