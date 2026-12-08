USE tp2;

SELECT salesman_id, name, city, commission
FROM salesman
WHERE city IN ('Paris', 'Rome');

SELECT ord_no, purch_amt, ord_date, customer_id, salesman_id
FROM orders
WHERE purch_amt BETWEEN 500 AND 4000
  AND purch_amt NOT IN (948.50, 1983.43);

INSERT INTO salesman (salesman_id, name, city, commission) VALUES
(5017, 'OJ Simpsons', 'Florida', 0.15);

SELECT c.cust_name AS client, c.city AS ville_client,
       s.name AS vendeur, s.city AS ville_vendeur, s.commission
FROM customer c
JOIN salesman s ON c.salesman_id = s.salesman_id
WHERE c.city <> s.city
  AND s.commission > 0.12;

SELECT o.ord_no, o.ord_date, o.purch_amt,
       c.cust_name AS client, c.grade,
       s.name AS vendeur, s.commission
FROM orders o
JOIN customer c ON o.customer_id = c.customer_id
JOIN salesman s ON o.salesman_id = s.salesman_id;

SELECT *
FROM orders
NATURAL JOIN customer
NATURAL JOIN salesman;

SELECT c.cust_name AS client, c.city AS ville,
       o.ord_no AS num_commande, o.ord_date AS date_commande,
       o.purch_amt AS montant
FROM customer c
LEFT JOIN orders o ON c.customer_id = o.customer_id
ORDER BY o.ord_date ASC;
