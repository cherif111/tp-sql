"""
TP ORM (SQLAlchemy) - KBO
questions.py : une fonction par question.

Lancement :  python questions.py
(il faut d'abord avoir lancé : python load.py)
"""
import time
from datetime import date

from sqlalchemy import select, func, exists, text, and_
from sqlalchemy.orm import Session

from models import (engine, Enterprise, Establishment, Denomination, Address,
                    Activity, Contact, Code)


# -----------------------------------------------------------------------------
# Q1 - Entreprises dont le siège social (REGO) est dans la commune de Bruxelles,
#      avec leur dénomination officielle (001) en français (langue 1).
# -----------------------------------------------------------------------------
def q1(session):
    stmt = (
        select(Enterprise.enterprise_number, Denomination.denomination)
        .join(Address, Address.entity_number == Enterprise.enterprise_number)
        # Jointure entreprise -> adresse.
        .join(Denomination, Denomination.entity_number == Enterprise.enterprise_number)
        # Jointure entreprise -> dénomination.
        .where(
            Address.type_of_address == "REGO",          # siège social
            Address.municipality_fr == "Bruxelles",     # commune de Bruxelles
            Denomination.type_of_denomination == "001", # nom officiel
            Denomination.language == "1",               # en français
        )
        .order_by(Denomination.denomination)
    )
    return session.execute(stmt).all()


# -----------------------------------------------------------------------------
# Q2 - Entreprises actives (AC), créées il y a plus de 100 ans,
#      qui n'ont AUCUN numéro de téléphone.
# -----------------------------------------------------------------------------
def q2(session):
    aujourd_hui = date.today()
    limite = aujourd_hui.replace(year=aujourd_hui.year - 100, day=min(aujourd_hui.day, 28))
    # Date limite : il y a 100 ans.

    a_un_telephone = exists().where(
        Contact.entity_number == Enterprise.enterprise_number,
        Contact.contact_type == "TEL",
    )
    # Sous-requête : "il existe un contact TEL pour cette entreprise".

    stmt = (
        select(Enterprise.enterprise_number, Enterprise.start_date)
        .where(
            Enterprise.status == "AC",       # active
            Enterprise.start_date < limite,  # plus de 100 ans
            ~a_un_telephone,                 # ~ = NOT : NOT EXISTS (anti-jointure)
        )
        .order_by(Enterprise.start_date)
    )
    return session.execute(stmt).all()


# -----------------------------------------------------------------------------
# Q3 - Top 10 des entreprises qui ont le plus d'établissements.
# -----------------------------------------------------------------------------
def q3(session):
    nb = func.count(Establishment.establishment_number).label("nb_etablissements")
    # COUNT des établissements.

    nom = (
        select(func.min(Denomination.denomination))
        .where(
            Denomination.entity_number == Establishment.enterprise_number,
            Denomination.type_of_denomination == "001",
        )
        .scalar_subquery()
    )
    # Sous-requête qui renvoie le nom officiel de l'entreprise (pour l'affichage).

    stmt = (
        select(Establishment.enterprise_number, nom.label("nom"), nb)
        .group_by(Establishment.enterprise_number)   # GROUP BY entreprise
        .order_by(nb.desc())                         # du plus grand au plus petit
        .limit(10)                                   # les 10 premiers
    )
    return session.execute(stmt).all()


# -----------------------------------------------------------------------------
# Q4 - Nombre d'entreprises actives par forme juridique.
# -----------------------------------------------------------------------------
def q4(session):
    nb = func.count(Enterprise.enterprise_number).label("nb")
    stmt = (
        select(Enterprise.juridical_form, Code.description, nb)
        .outerjoin(
            Code,
            and_(
                Code.category == "JuridicalForm",
                Code.code == Enterprise.juridical_form,
                Code.language == "FR",
            ),
        )
        # LEFT JOIN vers le dictionnaire des codes pour avoir le libellé en français.
        .where(Enterprise.status == "AC")
        .group_by(Enterprise.juridical_form, Code.description)
        .order_by(nb.desc())
    )
    return session.execute(stmt).all()


# -----------------------------------------------------------------------------
# Q5 - Entreprises dont l'activité principale (MAIN) est
#      « Restauration à service complet » dans la nomenclature NACE 2025.
# -----------------------------------------------------------------------------
def code_restauration(session):
    return session.execute(
        select(Code.code).where(
            Code.category == "Nace2025",
            Code.language == "FR",
            Code.description == "Restauration à service complet",
        )
    ).scalar()
# On cherche le code NACE dans le dictionnaire au lieu de l'écrire en dur (-> 56111).


def requete_q5(code_nace):
    nom = (
        select(func.min(Denomination.denomination))
        .where(
            Denomination.entity_number == Enterprise.enterprise_number,
            Denomination.type_of_denomination == "001",
        )
        .scalar_subquery()
    )
    # Sous-requête : le nom officiel de l'entreprise (pour l'affichage).

    return (
        select(Enterprise.enterprise_number, nom.label("nom"))
        .join(Activity, Activity.entity_number == Enterprise.enterprise_number)
        # Jointure entreprise -> activité.
        .where(
            Activity.nace_version == "2025",     # nomenclature NACE 2025
            Activity.classification == "MAIN",   # activité principale
            Activity.nace_code == code_nace,     # Restauration à service complet
        )
        .distinct()
        .order_by(Enterprise.enterprise_number)
    )
# Requête séparée pour pouvoir la réutiliser dans la Q6.


def q5(session):
    code_nace = code_restauration(session)
    # Étape 1 : retrouver le code exact dans la table code.
    entreprises = session.execute(requete_q5(code_nace)).all()
    # Étape 2 : obtenir les entreprises qui ont ce code en activité principale.
    return code_nace, entreprises


# -----------------------------------------------------------------------------
# Q6 - Créer un index sur activity.nace_code et comparer
#      le plan d'exécution (EXPLAIN QUERY PLAN) et le temps, avant / après.
# -----------------------------------------------------------------------------
def plan_et_temps(session, stmt):
    sql = str(stmt.compile(engine, compile_kwargs={"literal_binds": True}))
    # On transforme la requête ORM en texte SQL.
    plan = session.execute(text("EXPLAIN QUERY PLAN " + sql)).all()
    # SQLite explique comment il va lire les données.
    debut = time.perf_counter()
    session.execute(stmt).all()
    duree = time.perf_counter() - debut
    return [ligne[-1] for ligne in plan], duree


def q6(session):
    stmt = requete_q5(code_restauration(session))

    session.execute(text("DROP INDEX IF EXISTS ix_activity_nace_code"))
    avant = plan_et_temps(session, stmt)
    # AVANT : sans index -> SQLite parcourt toute la table (SCAN).

    session.execute(text("CREATE INDEX ix_activity_nace_code ON activity (nace_code)"))
    session.commit()
    apres = plan_et_temps(session, stmt)
    # APRÈS : avec index -> SQLite va directement aux bonnes lignes (SEARCH ... USING INDEX).

    return avant, apres


# -----------------------------------------------------------------------------
# Affichage des résultats
# -----------------------------------------------------------------------------
def main():
    with Session(engine) as session:
        print("=== Q1 - Siège à Bruxelles, nom officiel en français ===")
        r = q1(session)
        print(f"{len(r)} entreprises. Les 10 premières :")
        for ligne in r[:10]:
            print("  ", ligne.enterprise_number, "|", ligne.denomination)

        print("\n=== Q2 - Actives, plus de 100 ans, sans téléphone ===")
        r = q2(session)
        print(f"{len(r)} entreprises. Les 10 plus anciennes :")
        for ligne in r[:10]:
            print("  ", ligne.enterprise_number, "| créée le", ligne.start_date)

        print("\n=== Q3 - Top 10 des entreprises par nombre d'établissements ===")
        for ligne in q3(session):
            print("  ", ligne.enterprise_number, "|", ligne.nom, "|", ligne.nb_etablissements)

        print("\n=== Q4 - Entreprises actives par forme juridique (10 premières) ===")
        for ligne in q4(session)[:10]:
            print("  ", ligne.juridical_form, "|", ligne.description, "|", ligne.nb)

        print("\n=== Q5 - Activité principale « Restauration à service complet » (NACE 2025) ===")
        code_nace, r = q5(session)
        print(f"   code NACE 2025 = {code_nace} -> {len(r)} entreprises. Les 10 premières :")
        for ligne in r[:10]:
            print("  ", ligne.enterprise_number, "|", ligne.nom)

        print("\n=== Q6 - Index sur activity.nace_code ===")
        (plan_avant, t_avant), (plan_apres, t_apres) = q6(session)
        print(f"   AVANT : {plan_avant} -> {t_avant:.3f} s")
        print(f"   APRÈS : {plan_apres} -> {t_apres:.3f} s")


if __name__ == "__main__":
    main()
