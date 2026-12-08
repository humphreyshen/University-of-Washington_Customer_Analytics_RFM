/*Checking Total Number of Customers*/
SELECT 
COUNT(DISTINCT(CUSTNO)) AS customer_count
FROM customer_analytics.orders;

/*Checking Total Number of Orders*/
SELECT COUNT(*) AS order_count
FROM (SELECT DISTINCT CUSTNO, ORDER_DATE FROM customer_analytics.orders) t;

/*Checking Total Number of Records*/
SELECT
COUNT(*) AS total_rows
FROM customer_analytics.orders;

/*Checking Duplicate OrderNum*/
SELECT
*
FROM customer_analytics.orders
WHERE ORDER_NO = '124375736';

/*Checking the meaning of offer and mail*/
SELECT
o.OFFER_DESC
FROM customer_analytics.offers AS o
INNER JOIN customer_analytics.mail AS m
ON (o.OFFER_ID=m.OFFER_ID)
GROUP BY o.OFFER_DESC
LIMIT 10;

/*Checking Duplicated Orders*/
WITH orderNumber AS (
	SELECT
    ORDER_NO,
    ORDER_DATE
    FROM customer_analytics.orders
),
orderCount AS (
SELECT
ORDER_NO,
MIN(ORDER_DATE) AS minDate,
MAX(ORDER_DATE) AS maxDate,
DATEDIFF(MAX(ORDER_DATE),MIN(ORDER_DATE)) AS dateDiff,
COUNT(ORDER_NO) AS orderCount
FROM customer_analytics.orders 
GROUP BY ORDER_NO)

SELECT
o.ORDER_NO,
o.ORDER_DATE,
c.orderCount,
c.maxDate,
c.minDate,
c.dateDiff
FROM orderNumber AS o 
INNER JOIN orderCount AS c on o.ORDER_NO = c.ORDER_NO
WHERE c.orderCount > 1 AND c.dateDiff > 0;

/* Ship Check */
SELECT
ORDER_NO,
SHIP_QUANTITY,
QUANTITY
FROM customer_analytics.orders
WHERE SHIP_QUANTITY != QUANTITY
AND SHIP_QUANTITY != 0;

/* EXT_PRICE Check */
SELECT
ORDER_NO,
EXT_PRICE
FROM customer_analytics.orders
WHERE EXT_PRICE < 0;

/* Checking Records */
SELECT * FROM customer_analytics.orders
WHERE ORDER_NO = '123456799'

/*Creating RFM List*/
/* R */
WITH last_orders AS (
    SELECT
        CUSTNO,
        ORDER_DATE,
        ROW_NUMBER() OVER (
            PARTITION BY CUSTNO
            ORDER BY ORDER_DATE DESC
        ) AS row_n
    FROM customer_analytics.orders
)
SELECT
    CUSTNO,
    ORDER_DATE
FROM ranked_orders
WHERE row_n = 1;

/* F */
SELECT
CUSTNO,
COUNT(DISTINCT ORDER_NO) AS purchaseCount
FROM orders
GROUP BY CUSTNO;

/* M */
SELECT
CUSTNO,
SUM(EXT_PRICE) AS monetary
FROM orders
GROUP BY CUSTNO;

/* RFM */
WITH rfm_base AS (
    SELECT
        CUSTNO,
        MAX(ORDER_DATE) AS last_order_date,
        COUNT(DISTINCT ORDER_NO) AS frequency,
        SUM(EXT_PRICE) AS monetary
    FROM orders
    GROUP BY CUSTNO
)
SELECT
    CUSTNO,
    last_order_date,
    DATEDIFF(CURRENT_DATE, last_order_date) AS recency_days,
    frequency,
    monetary
FROM rfm_base;