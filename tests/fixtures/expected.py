import polars as pl


filtered = df.filter(pl.col("status") == "active").select("customer_id", "status")

enriched = df.with_columns(
    (pl.col("price") * pl.col("quantity")).alias("total"),
    pl.col("ordered_at").dt.date().alias("order_date"),
).filter(pl.col("total") > 0)

summary = (
    df
    .group_by("region")
    .agg(
        pl.col("total").sum().alias("revenue"),
        pl.col("customer_id").n_unique().alias("customers"),
    )
    .sort("revenue", descending=True)
)

joined = orders.join(customers, on="customer_id", how="left").select(
    "order_id",
    "customer_id",
    pl.col("name").alias("customer_name"),
)

labelled = df.with_columns(
    pl
    .when(pl.col("score") >= 90)
    .then(pl.lit("high"))
    .when(pl.col("score") >= 70)
    .then(pl.lit("medium"))
    .otherwise(pl.lit("low"))
    .alias("band"),
)
