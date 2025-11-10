import asyncio
from datetime import datetime
from decimal import Decimal

import pandas as pd
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import async_session, engine
from app.models import Base, Credits, Dictionary, Payments, Plans, Users


async def ensure_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def upsert_dictionary(sess: AsyncSession, names: list[str]):
    existing = {name for (name,) in (await sess.execute(select(Dictionary.name))).all()}
    for n in names:
        if n not in existing:
            sess.add(Dictionary(name=n))
    await sess.flush()


def parse_date_or_none(date_str, format="%d.%m.%Y"):
    if pd.isna(date_str) or (isinstance(date_str, str) and not date_str.strip()):
        return None
    return pd.to_datetime(date_str, format=format).date()


async def seed(csv_dir: str = "/app/app/seed"):
    await ensure_tables()
    async with async_session() as sess:
        dict_df = pd.read_csv(f"{csv_dir}/dictionary.csv", sep="\t", engine="python")
        await upsert_dictionary(sess, [str(x) for x in dict_df["name"].tolist()])
        await sess.commit()

        existing_users = {
            uid for (uid,) in (await sess.execute(select(Users.id))).all()
        }
        users_df = pd.read_csv(f"{csv_dir}/users.csv", sep="\t", engine="python")
        for _, r in users_df.iterrows():
            if int(r["id"]) not in existing_users:
                sess.add(
                    Users(
                        id=int(r["id"]),
                        login=str(r["login"]),
                        registration_date=pd.to_datetime(
                            r["registration_date"], format="%d.%m.%Y"
                        ).date(),
                    )
                )
        await sess.flush()

        existing_credits = {
            cid for (cid,) in (await sess.execute(select(Credits.id))).all()
        }
        credits_df = pd.read_csv(
            f"{csv_dir}/credits.csv", sep="\t", engine="python", na_values=["", " "]
        )

        for _, r in credits_df.iterrows():
            if int(r["id"]) not in existing_credits:
                actual_return_date = None
                if pd.notna(r["actual_return_date"]):
                    actual_return_date = pd.to_datetime(
                        r["actual_return_date"], format="%d.%m.%Y"
                    ).date()
                sess.add(
                    Credits(
                        id=int(r["id"]),
                        user_id=int(r["user_id"]),
                        issuance_date=pd.to_datetime(
                            r["issuance_date"], format="%d.%m.%Y"
                        ).date(),
                        return_date=pd.to_datetime(
                            r["return_date"], format="%d.%m.%Y"
                        ).date(),
                        actual_return_date=actual_return_date,
                        body=int(r["body"]),
                        percent=float(r["percent"]),
                    )
                )

        await sess.flush()

        existing_payments = {
            pid for (pid,) in (await sess.execute(select(Payments.id))).all()
        }
        payments_df = pd.read_csv(f"{csv_dir}/payments.csv", sep="\t", engine="python")
        for _, r in payments_df.iterrows():
            if int(r["id"]) not in existing_payments:
                sess.add(
                    Payments(
                        id=int(r["id"]),
                        sum=Decimal(str(r["sum"])),
                        payment_date=pd.to_datetime(
                            r["payment_date"], format="%d.%m.%Y"
                        ).date(),
                        credit_id=int(r["credit_id"]),
                        type_id=int(r["type_id"]),
                    )
                )
        await sess.flush()

        existing_plans = {
            plid for (plid,) in (await sess.execute(select(Plans.id))).all()
        }
        plans_df = pd.read_csv(f"{csv_dir}/plans.csv", sep="\t", engine="python")
        for _, r in plans_df.iterrows():
            if int(r["id"]) not in existing_plans:
                sess.add(
                    Plans(
                        id=int(r["id"]),
                        period=pd.to_datetime(r["period"], format="%d.%m.%Y").date(),
                        sum=Decimal(str(r["sum"])),
                        category_id=int(r["category_id"]),
                    )
                )
        await sess.commit()
    await engine.dispose()
    print("Seed completed.")


if __name__ == "__main__":
    asyncio.run(seed())
