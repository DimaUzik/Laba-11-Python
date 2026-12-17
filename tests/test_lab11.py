import os
import sys
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import lab11  # noqa: E402


def sample():
    return pd.DataFrame({
        "order_id": [1, 2, 3, 4, 5, 6],
        "date": pd.to_datetime(["2024-03-01", "2024-03-01", "2024-03-02", "2024-03-02", "2024-03-03", "2024-03-03"]),
        "store_id": [1, 2, 1, 3, 1, 3],
        "product_id": [101, 102, 101, 103, 102, 103],
        "quantity": [3, 2, 1, 4, 5, 6],
        "price": [10.0, 15.0, np.nan, 10.0, 20.0, 5.0],
    })


class Lab11Tests(unittest.TestCase):
    def test_filter_stores(self):
        self.assertEqual(set(lab11.filter_stores(sample())["store_id"]), {1, 3})

    def test_sort_data(self):
        res = lab11.sort_data(lab11.filter_stores(sample()))
        self.assertEqual(list(res["order_id"]), [5, 3, 1, 6, 4])

    def test_unique_products_by_date(self):
        res = lab11.unique_products_by_date(sample())
        self.assertEqual(list(res["unique_products"]), [2, 2, 2])

    def test_sale_rank(self):
        df = lab11.add_sale_rank(lab11.add_total_amount(lab11.filter_stores(sample())))
        store1 = df[df["store_id"] == 1].set_index("order_id")["sale_rank"]
        self.assertEqual(store1[5], 1)   # 5*20 = 100 найбільше
        self.assertEqual(store1[1], 2)   # 3*10 = 30
        self.assertTrue(np.isnan(store1[3]))  # price NaN
        store3 = df[df["store_id"] == 3].set_index("order_id")["sale_rank"]
        self.assertEqual(store3[4], 1)

    def test_drop_small_quantity(self):
        res = lab11.drop_small_quantity(sample())
        self.assertTrue((res["quantity"] > 2).all())
        self.assertEqual(len(res), 4)

    def test_fill_total_amount(self):
        df = lab11.fill_total_amount(lab11.add_total_amount(sample()))
        self.assertEqual(df["total_amount"].isna().sum(), 0)
        self.assertEqual(df.loc[df["order_id"] == 3, "total_amount"].iloc[0], 0)

    def test_pivot(self):
        df = lab11.add_sale_rank(lab11.add_total_amount(lab11.filter_stores(sample())))
        pv = lab11.make_pivot(df)
        self.assertEqual(list(pv.columns), [1, 3])
        self.assertEqual(pv.loc[pd.Timestamp("2024-03-03"), 1], 1)

    def test_real_data_pipeline(self):
        df = lab11.load_data()
        df = lab11.sort_data(lab11.filter_stores(df))
        df = lab11.add_sale_rank(lab11.add_total_amount(df))
        df = lab11.fill_total_amount(lab11.drop_small_quantity(df))
        self.assertEqual(df["total_amount"].isna().sum(), 0)
        self.assertTrue((df["quantity"] > 2).all())
        self.assertFalse(lab11.make_pivot(df).empty)


if __name__ == "__main__":
    unittest.main()
