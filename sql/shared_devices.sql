-- Devices used by more than one customer (DuckDB / SQLite).
SELECT
    Device_id                                   AS device_id,
    COUNT(DISTINCT Customer)                    AS n_customers,
    string_agg(DISTINCT Customer, ', ')         AS customers,
    list(txn_id ORDER BY Time_gmt7)             AS txn_ids,
    MIN(Time_gmt7)                              AS first_seen,
    MAX(Time_gmt7)                              AS last_seen
FROM read_csv_auto('data/transactions.csv')
GROUP BY Device_id
HAVING COUNT(DISTINCT Customer) > 1
ORDER BY n_customers DESC;