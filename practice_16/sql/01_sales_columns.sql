-- sales_lh

SELECT
    COLUMN_NAME AS column_name,
    DATA_TYPE AS data_type,
    CASE
        WHEN DATA_TYPE IN ('char', 'varchar', 'nchar', 'nvarchar')
            THEN CHARACTER_MAXIMUM_LENGTH
        ELSE NULL
    END AS max_length,
    IS_NULLABLE AS is_nullable
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = 'dbo'
  AND TABLE_NAME = 'sales'
ORDER BY ORDINAL_POSITION;
