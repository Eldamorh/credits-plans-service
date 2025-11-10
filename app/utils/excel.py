from datetime import date
from decimal import Decimal
from io import BytesIO

import pandas as pd


class PlanRow:
    def __init__(self, period: date, category: str, sum_: Decimal):
        self.period = period
        self.category = category
        self.sum = sum_


EXPECTED_COLS = {
    "period": {"місяць плану", "period", "month"},
    "category": {"категорія", "category", "категорія плану"},
    "sum": {"сума", "sum", "amount"},
}


def parse_plans_excel(data: bytes) -> list[PlanRow]:
    df = pd.read_excel(BytesIO(data))
    cols = {c.lower().strip(): c for c in df.columns}

    def pick(colkey: str) -> str:
        options = EXPECTED_COLS[colkey]
        for opt in options:
            for k, original in cols.items():
                if k == opt:
                    return original
        raise ValueError(f"Missing required column: {colkey} ({options})")

    c_period = pick("period")
    c_category = pick("category")
    c_sum = pick("sum")

    rows: list[PlanRow] = []
    for _, r in df.iterrows():
        if pd.isna(r[c_sum]):
            raise ValueError(
                "Column 'sum' contains empty value (NaN). Zero is allowed, blank is not)."
            )
        p = pd.to_datetime(r[c_period]).date()
        p = date(p.year, p.month, 1)
        cat = str(r[c_category]).strip()
        amount = Decimal(str(r[c_sum])).quantize(Decimal("0.01"))
        rows.append(PlanRow(period=p, category=cat, sum_=amount))
    return rows
