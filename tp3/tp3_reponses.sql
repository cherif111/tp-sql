SELECT *
FROM client
WHERE prenom = 'Muriel'
  AND password = SHA1('test11');

SELECT nom, COUNT(*) AS nb_commandes
FROM commande_ligne
GROUP BY nom
HAVING COUNT(*) > 1;

SELECT nom, COUNT(*) AS nb_commandes,
       GROUP_CONCAT(commande_id) AS liste_commandes
FROM commande_ligne
GROUP BY nom
HAVING COUNT(*) > 1;

SET SQL_SAFE_UPDATES = 0;

UPDATE commande_ligne
SET prix_total = quantite * prix_unitaire;

SELECT co.id, co.date_achat, cl.prenom, cl.nom,
       SUM(li.prix_total) AS prix_total
FROM commande co
JOIN client cl ON cl.id = co.client_id
JOIN commande_ligne li ON li.commande_id = co.id
GROUP BY co.id, co.date_achat, cl.prenom, cl.nom;

UPDATE commande co
JOIN (
    SELECT commande_id, SUM(prix_total) AS total
    FROM commande_ligne
    GROUP BY commande_id
) t ON t.commande_id = co.id
SET co.cache_prix_total = t.total;

SELECT YEAR(date_achat) AS annee, MONTH(date_achat) AS mois,
       SUM(cache_prix_total) AS montant_total
FROM commande
GROUP BY YEAR(date_achat), MONTH(date_achat)
ORDER BY annee, mois;

SELECT cl.id, cl.prenom, cl.nom,
       SUM(co.cache_prix_total) AS montant_total
FROM commande co
JOIN client cl ON cl.id = co.client_id
GROUP BY cl.id, cl.prenom, cl.nom
ORDER BY montant_total DESC
LIMIT 10;

SELECT date_achat, SUM(cache_prix_total) AS montant_total
FROM commande
GROUP BY date_achat
ORDER BY date_achat;

ALTER TABLE commande
ADD category TINYINT UNSIGNED NOT NULL DEFAULT 0 AFTER cache_prix_total;

UPDATE commande
SET category = CASE
    WHEN cache_prix_total < 200  THEN 1
    WHEN cache_prix_total < 500  THEN 2
    WHEN cache_prix_total < 1000 THEN 3
    ELSE 4
END;

CREATE TABLE commande_category (
    id TINYINT UNSIGNED NOT NULL PRIMARY KEY,
    descriptif VARCHAR(255) NOT NULL
);

INSERT INTO commande_category (id, descriptif) VALUES
(1, 'Commandes de moins de 200 euros'),
(2, 'Commandes entre 200 et 500 euros'),
(3, 'Commandes entre 500 et 1000 euros'),
(4, 'Commandes superieures a 1000 euros');

DELETE FROM commande_ligne
WHERE commande_id IN (
    SELECT id FROM commande WHERE date_achat < '2019-02-01'
);

DELETE FROM commande
WHERE date_achat < '2019-02-01';
