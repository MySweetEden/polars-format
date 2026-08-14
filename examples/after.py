import polars as pl


result = (
    df
    .filter(pl.col("status") == "active")
    .with_columns((pl.col("price") * pl.col("quantity")).alias("total"))
    .select("customer_id", "total")
)

summary = (
    df
    .group_by("region")
    .agg(
        pl.col("total").sum().alias("revenue"),
        pl.col("customer_id").n_unique().alias("customers"),
    )
    .sort("revenue", descending=True)
)

customer_orders = (
    orders
    .join(customers, on="customer_id", how="left")
    .filter(pl.col("total") > 0)
    .select("order_id", "customer_id", "name", "total")
)

daily_revenue = (
    orders
    .lazy()
    .with_columns(
        (pl.col("price") * pl.col("quantity")).alias("total"),
        pl.col("ordered_at").dt.date().alias("order_date"),
    )
    .group_by("order_date")
    .agg(pl.col("total").sum().alias("revenue"))
    .sort("order_date")
    .collect()
)
