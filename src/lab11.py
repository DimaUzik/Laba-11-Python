import os

import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)

DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "sales_data.csv")


def load_data(path=DATA_PATH):
    return pd.read_csv(path, parse_dates=["date"])


def filter_stores(df):
    """Рядки, де store_id дорівнює 1 або 3."""
    return df[df["store_id"].isin([1, 3])]


def sort_data(df):
    """Спочатку store_id за зростанням, потім date за спаданням."""
    return df.sort_values(by=["store_id", "date"], ascending=[True, False])


def unique_products_by_date(df):
    """Кількість унікальних product_id, проданих у кожен день."""
    return df.groupby("date")["product_id"].nunique().reset_index(name="unique_products")


def add_total_amount(df):
    df = df.copy()
    df["total_amount"] = df["quantity"] * df["price"]
    return df


def add_sale_rank(df):
    """Ранг замовлення за total_amount в межах store_id (1 це найбільша сума)."""
    df = df.copy()
    df["sale_rank"] = df.groupby("store_id")["total_amount"].rank(ascending=False, method="min")
    return df


def drop_small_quantity(df):
    """Видаляє рядки, де quantity дорівнює 1 або 2."""
    return df[~df["quantity"].isin([1, 2])]


def fill_total_amount(df):
    df = df.copy()
    df["total_amount"] = df["total_amount"].fillna(0)
    return df


def make_pivot(df):
    """Середній sale_rank: рядки це дати, стовпці це магазини."""
    return df.pivot_table(values="sale_rank", index="date", columns="store_id", aggfunc="mean")


def main():
    # 1. Завантаження даних
    df = load_data()

    # 2. Первинний аналіз даних
    print("Перші 5 рядків:")
    print(df.head())
    print("\nЗагальна інформація:")
    df.info()
    print("\nСтатистичні характеристики:")
    print(df.describe())

    # 3. Вибір рядків, де store_id дорівнює 1 або 3
    df = filter_stores(df)
    print("\nВідфільтровані дані (store_id 1 або 3):")
    print(df)

    # 4. Сортування
    df = sort_data(df)
    print("\nВідсортовані дані:")
    print(df)

    # 5. Групування за датою
    print("\nКількість унікальних product_id за днями:")
    print(unique_products_by_date(df))

    # 6. Новий стовпець sale_rank (спочатку потрібен total_amount)
    df = add_total_amount(df)
    df = add_sale_rank(df)
    print("\nДані зі стовпцями total_amount і sale_rank:")
    print(df)

    # 7. Видалення рядків, де quantity дорівнює 1 або 2
    df = drop_small_quantity(df)
    print("\nДані після видалення рядків з quantity 1 або 2:")
    print(df)

    # 8. Пропущені значення в total_amount
    df = fill_total_amount(df)
    print("\nПропущені значення після заповнення:")
    print(df.isna().sum())

    # 9. Зведена таблиця
    print("\nЗведена таблиця (середній sale_rank):")
    print(make_pivot(df))


if __name__ == "__main__":
    main()
