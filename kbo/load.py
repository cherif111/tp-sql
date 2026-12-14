"""
TP ORM (SQLAlchemy) - KBO
load.py : ingestion des CSV dans la base SQLite.

Lancement :  python load.py
"""
import csv
import os
import time
from datetime import datetime

from sqlalchemy import insert, event

from models import (engine, Base, Enterprise, Establishment, Branch, Denomination,
                    Address, Activity, Contact, Code, DB_PATH)

DATA_DIR = os.environ.get("KBO_DATA", "data_echantillon")
# Dossier où se trouvent les CSV.

BATCH = 50_000
# On insère les lignes par paquets de 50 000 (bulk load) : beaucoup plus rapide.


@event.listens_for(engine, "connect")
def _pragmas(dbapi_conn, _):
    cur = dbapi_conn.cursor()
    cur.execute("PRAGMA journal_mode=OFF")
    cur.execute("PRAGMA synchronous=OFF")
    cur.close()
# Réglages SQLite pour accélérer le chargement (pas de journal pendant l'import).


def to_date(s):
    return datetime.strptime(s, "%d-%m-%Y").date() if s else None
# Les dates du CSV sont au format JJ-MM-AAAA -> on les transforme en vraie date.


def empty_to_none(s):
    return s if s != "" else None
# Une case vide devient NULL dans la base.


# Pour chaque CSV : le modèle, et comment transformer une ligne en dictionnaire.
FICHIERS = [
    ("code.csv", Code, lambda r: dict(
        category=r["Category"], code=r["Code"], language=r["Language"], description=r["Description"])),
    ("enterprise.csv", Enterprise, lambda r: dict(
        enterprise_number=r["EnterpriseNumber"], status=r["Status"],
        juridical_situation=r["JuridicalSituation"], type_of_enterprise=r["TypeOfEnterprise"],
        juridical_form=empty_to_none(r["JuridicalForm"]), juridical_form_cac=empty_to_none(r["JuridicalFormCAC"]),
        start_date=to_date(r["StartDate"]))),
    ("establishment.csv", Establishment, lambda r: dict(
        establishment_number=r["EstablishmentNumber"], start_date=to_date(r["StartDate"]),
        enterprise_number=r["EnterpriseNumber"])),
    ("branch.csv", Branch, lambda r: dict(
        id=r["Id"], start_date=to_date(r["StartDate"]), enterprise_number=r["EnterpriseNumber"])),
    ("denomination.csv", Denomination, lambda r: dict(
        entity_number=r["EntityNumber"], language=r["Language"],
        type_of_denomination=r["TypeOfDenomination"], denomination=r["Denomination"])),
    ("address.csv", Address, lambda r: dict(
        entity_number=r["EntityNumber"], type_of_address=r["TypeOfAddress"],
        country_nl=empty_to_none(r["CountryNL"]), country_fr=empty_to_none(r["CountryFR"]),
        zipcode=empty_to_none(r["Zipcode"]), municipality_nl=empty_to_none(r["MunicipalityNL"]),
        municipality_fr=empty_to_none(r["MunicipalityFR"]), street_nl=empty_to_none(r["StreetNL"]),
        street_fr=empty_to_none(r["StreetFR"]), house_number=empty_to_none(r["HouseNumber"]),
        box=empty_to_none(r["Box"]), extra_address_info=empty_to_none(r["ExtraAddressInfo"]),
        date_striking_off=to_date(r["DateStrikingOff"]))),
    ("contact.csv", Contact, lambda r: dict(
        entity_number=r["EntityNumber"], entity_contact=r["EntityContact"],
        contact_type=r["ContactType"], value=r["Value"])),
    ("activity.csv", Activity, lambda r: dict(
        entity_number=r["EntityNumber"], activity_group=r["ActivityGroup"],
        nace_version=r["NaceVersion"], nace_code=r["NaceCode"], classification=r["Classification"])),
]


def charger(conn, nom_fichier, modele, transformer):
    chemin = os.path.join(DATA_DIR, nom_fichier)
    debut = time.time()
    total = 0
    paquet = []
    with open(chemin, encoding="utf-8", newline="") as f:
        for ligne in csv.DictReader(f):
            # DictReader lit chaque ligne comme un dictionnaire {colonne: valeur}.
            paquet.append(transformer(ligne))
            if len(paquet) >= BATCH:
                conn.execute(insert(modele), paquet)
                # Un seul INSERT pour tout le paquet (executemany).
                total += len(paquet)
                paquet = []
                print(f"  {nom_fichier} : {total:,} lignes...", end="\r")
    if paquet:
        conn.execute(insert(modele), paquet)
        total += len(paquet)
    print(f"  {nom_fichier} : {total:,} lignes chargées en {time.time() - debut:.0f} s")


def main():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    # On repart d'une base vide à chaque lancement.

    Base.metadata.create_all(engine)
    # Crée toutes les tables à partir des modèles.

    index = [i for t in Base.metadata.sorted_tables for i in t.indexes]
    with engine.begin() as conn:
        for i in index:
            i.drop(conn)
    # On enlève les index pendant le chargement : l'import va beaucoup plus vite.

    debut = time.time()
    with engine.begin() as conn:
        # engine.begin() : une transaction, validée (COMMIT) à la fin du bloc.
        for nom, modele, transformer in FICHIERS:
            charger(conn, nom, modele, transformer)

        print("  Création des index...")
        for i in index:
            i.create(conn)
        # On remet les index une fois les données chargées.
    print(f"\nTerminé en {(time.time() - debut) / 60:.1f} minutes. Base : {DB_PATH}")


if __name__ == "__main__":
    main()
