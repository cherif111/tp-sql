SELECT ville_nom_reel, ville_population_2012
FROM villes_france_free
ORDER BY ville_population_2012 DESC
LIMIT 10;

SELECT ville_nom_reel, ville_surface
FROM villes_france_free
ORDER BY ville_surface ASC
LIMIT 50;

SELECT *
FROM departement
WHERE departement_code LIKE '97%';

SELECT v.ville_nom_reel, v.ville_population_2012, d.departement_nom
FROM villes_france_free v
JOIN departement d ON v.ville_departement = d.departement_code
ORDER BY v.ville_population_2012 DESC
LIMIT 10;

SELECT d.departement_nom, d.departement_code, COUNT(*) AS nb_communes
FROM villes_france_free v
JOIN departement d ON v.ville_departement = d.departement_code
GROUP BY d.departement_code, d.departement_nom
ORDER BY nb_communes DESC;

SELECT d.departement_nom, d.departement_code, SUM(v.ville_surface) AS superficie
FROM villes_france_free v
JOIN departement d ON v.ville_departement = d.departement_code
GROUP BY d.departement_code, d.departement_nom
ORDER BY superficie DESC
LIMIT 10;

SELECT COUNT(*) AS nb_villes_saint
FROM villes_france_free
WHERE ville_nom LIKE 'SAINT%';

SELECT ville_nom, COUNT(*) AS nb_occurrences
FROM villes_france_free
GROUP BY ville_nom
HAVING COUNT(*) > 1
ORDER BY nb_occurrences DESC;

SELECT ville_nom_reel, ville_surface
FROM villes_france_free
WHERE ville_surface > (SELECT AVG(ville_surface) FROM villes_france_free)
ORDER BY ville_surface DESC;

SELECT d.departement_nom, d.departement_code, SUM(v.ville_population_2012) AS population
FROM villes_france_free v
JOIN departement d ON v.ville_departement = d.departement_code
GROUP BY d.departement_code, d.departement_nom
HAVING population > 2000000
ORDER BY population DESC;

SET SQL_SAFE_UPDATES = 0;

UPDATE villes_france_free
SET ville_nom = REPLACE(ville_nom, '-', ' ')
WHERE ville_nom LIKE 'SAINT-%';
