-- Project 3: SQL Data Analysis queries for Dataset for Data Analytics

-- 1. Total orders and total revenue
SELECT COUNT(*) AS TotalOrders, SUM(TotalPrice) AS TotalRevenue
FROM orders;

-- 2. Orders by status
SELECT OrderStatus, COUNT(*) AS OrderCount
FROM orders
GROUP BY OrderStatus
ORDER BY OrderCount DESC;

-- 3. Total revenue by product
SELECT Product, SUM(TotalPrice) AS TotalRevenue
FROM orders
GROUP BY Product
ORDER BY TotalRevenue DESC;

-- 4. Average order value by payment method
SELECT PaymentMethod, AVG(TotalPrice) AS AvgOrderValue
FROM orders
GROUP BY PaymentMethod
ORDER BY AvgOrderValue DESC;

-- 5. Revenue and order count by referral source
SELECT ReferralSource, COUNT(*) AS Orders, SUM(TotalPrice) AS TotalRevenue
FROM orders
GROUP BY ReferralSource
ORDER BY TotalRevenue DESC;

-- 6. Monthly revenue and orders
SELECT YEAR(Date) AS Year, MONTH(Date) AS Month, COUNT(*) AS Orders, SUM(TotalPrice) AS Revenue
FROM orders
GROUP BY YEAR(Date), MONTH(Date)
ORDER BY Year, Month;

-- 7. Orders using a coupon code
SELECT CouponCode, COUNT(*) AS Orders, SUM(TotalPrice) AS Revenue
FROM orders
WHERE CouponCode IS NOT NULL AND CouponCode <> ''
GROUP BY CouponCode
ORDER BY Revenue DESC;
