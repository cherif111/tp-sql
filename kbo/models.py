"""
TP ORM (SQLAlchemy) - KBO
models.py : le modèle des données (une classe = une table).
"""
import os
import datetime

from sqlalchemy import create_engine, String, Integer, Date, Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, foreign
# create_engine : connexion à la base.
# DeclarativeBase : classe de base de tous nos modèles.
# Mapped / mapped_column : déclarer les colonnes.
# relationship : déclarer une relation entre deux tables (accès Python : entreprise.etablissements).
# foreign : indique quelle colonne joue le rôle de clé étrangère dans la relation.

DB_PATH = os.environ.get("KBO_DB", "kbo.db")
# Nom du fichier de la base SQLite (kbo.db par défaut).

engine = create_engine(f"sqlite:///{DB_PATH}")
# Le moteur : l'objet qui parle à la base SQLite.


class Base(DeclarativeBase):
    pass
# Toutes les tables héritent de Base.


class Enterprise(Base):
    __tablename__ = "enterprise"
    # Une entreprise (enterprise.csv).
    enterprise_number: Mapped[str] = mapped_column(String(12), primary_key=True)
    status: Mapped[str] = mapped_column(String(2))                 # AC = active
    juridical_situation: Mapped[str] = mapped_column(String(3))
    type_of_enterprise: Mapped[str] = mapped_column(String(1))
    juridical_form: Mapped[str | None] = mapped_column(String(3))  # forme juridique (code)
    juridical_form_cac: Mapped[str | None] = mapped_column(String(3))
    start_date: Mapped[datetime.date | None] = mapped_column(Date)          # date de création

    # ----- Relations (une entreprise -> plusieurs lignes dans les autres tables) -----
    etablissements: Mapped[list["Establishment"]] = relationship(
        primaryjoin="Enterprise.enterprise_number == foreign(Establishment.enterprise_number)",
        back_populates="entreprise", viewonly=True)
    # 1 entreprise -> N établissements.

    denominations: Mapped[list["Denomination"]] = relationship(
        primaryjoin="Enterprise.enterprise_number == foreign(Denomination.entity_number)", viewonly=True)
    # 1 entreprise -> N dénominations (langues, types de nom).

    adresses: Mapped[list["Address"]] = relationship(
        primaryjoin="Enterprise.enterprise_number == foreign(Address.entity_number)", viewonly=True)
    # 1 entreprise -> N adresses (siège, succursale...).

    activites: Mapped[list["Activity"]] = relationship(
        primaryjoin="Enterprise.enterprise_number == foreign(Activity.entity_number)", viewonly=True)
    # 1 entreprise -> N activités (codes NACE).

    contacts: Mapped[list["Contact"]] = relationship(
        primaryjoin="Enterprise.enterprise_number == foreign(Contact.entity_number)", viewonly=True)
    # 1 entreprise -> N contacts (téléphone, e-mail...).

    forme_juridique: Mapped["Code | None"] = relationship(
        primaryjoin="and_(foreign(Enterprise.juridical_form) == Code.code, "
                    "Code.category == 'JuridicalForm', Code.language == 'FR')",
        viewonly=True, uselist=False)
    # N entreprises -> 1 libellé de forme juridique (en français).

# Remarque : entity_number (denomination, address, activity, contact) peut pointer
# vers une ENTREPRISE ou vers un ÉTABLISSEMENT. On ne peut donc pas mettre une vraie
# clé étrangère (ForeignKey) en base : on déclare la relation côté ORM avec foreign().


class Establishment(Base):
    __tablename__ = "establishment"
    # Un établissement (lieu d'activité) d'une entreprise.
    establishment_number: Mapped[str] = mapped_column(String(13), primary_key=True)
    start_date: Mapped[datetime.date | None] = mapped_column(Date)
    enterprise_number: Mapped[str] = mapped_column(String(12), index=True)
    # Index : accélère le comptage des établissements par entreprise (Q3).

    entreprise: Mapped["Enterprise"] = relationship(
        primaryjoin="foreign(Establishment.enterprise_number) == Enterprise.enterprise_number",
        back_populates="etablissements", viewonly=True)
    # N établissements -> 1 entreprise.

    denominations: Mapped[list["Denomination"]] = relationship(
        primaryjoin="Establishment.establishment_number == foreign(Denomination.entity_number)", viewonly=True)
    adresses: Mapped[list["Address"]] = relationship(
        primaryjoin="Establishment.establishment_number == foreign(Address.entity_number)", viewonly=True)
    activites: Mapped[list["Activity"]] = relationship(
        primaryjoin="Establishment.establishment_number == foreign(Activity.entity_number)", viewonly=True)
    contacts: Mapped[list["Contact"]] = relationship(
        primaryjoin="Establishment.establishment_number == foreign(Contact.entity_number)", viewonly=True)
    # Un établissement a lui aussi ses noms, adresses, activités et contacts.


class Branch(Base):
    __tablename__ = "branch"
    # Une succursale d'entreprise étrangère.
    id: Mapped[str] = mapped_column(String(13), primary_key=True)
    start_date: Mapped[datetime.date | None] = mapped_column(Date)
    enterprise_number: Mapped[str] = mapped_column(String(12))

    entreprise: Mapped["Enterprise"] = relationship(
        primaryjoin="foreign(Branch.enterprise_number) == Enterprise.enterprise_number", viewonly=True)
    # N succursales -> 1 entreprise.


class Denomination(Base):
    __tablename__ = "denomination"
    # Les noms d'une entreprise (plusieurs langues, plusieurs types).
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entity_number: Mapped[str] = mapped_column(String(13), index=True)
    language: Mapped[str] = mapped_column(String(1))               # 1 = français
    type_of_denomination: Mapped[str] = mapped_column(String(3))   # 001 = nom officiel
    denomination: Mapped[str] = mapped_column(String(320))


class Address(Base):
    __tablename__ = "address"
    # Les adresses (REGO = siège social).
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entity_number: Mapped[str] = mapped_column(String(13), index=True)
    type_of_address: Mapped[str] = mapped_column(String(4))
    country_nl: Mapped[str | None] = mapped_column(String(100))
    country_fr: Mapped[str | None] = mapped_column(String(100))
    zipcode: Mapped[str | None] = mapped_column(String(20))
    municipality_nl: Mapped[str | None] = mapped_column(String(200))
    municipality_fr: Mapped[str | None] = mapped_column(String(200), index=True)
    street_nl: Mapped[str | None] = mapped_column(String(200))
    street_fr: Mapped[str | None] = mapped_column(String(200))
    house_number: Mapped[str | None] = mapped_column(String(22))
    box: Mapped[str | None] = mapped_column(String(20))
    extra_address_info: Mapped[str | None] = mapped_column(String(80))
    date_striking_off: Mapped[datetime.date | None] = mapped_column(Date)


class Activity(Base):
    __tablename__ = "activity"
    # Les activités (codes NACE) d'une entreprise ou d'un établissement.
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entity_number: Mapped[str] = mapped_column(String(13), index=True)
    activity_group: Mapped[str] = mapped_column(String(6))
    nace_version: Mapped[str] = mapped_column(String(4))           # 2003, 2008 ou 2025
    nace_code: Mapped[str] = mapped_column(String(10))             # PAS d'index ici : c'est la Q6
    classification: Mapped[str] = mapped_column(String(4))        # MAIN = activité principale


class Contact(Base):
    __tablename__ = "contact"
    # Les contacts : téléphone, e-mail, site web...
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entity_number: Mapped[str] = mapped_column(String(13), index=True)
    entity_contact: Mapped[str] = mapped_column(String(3))
    contact_type: Mapped[str] = mapped_column(String(5))           # TEL, EMAIL, WEB...
    value: Mapped[str] = mapped_column(String(254))


class Code(Base):
    __tablename__ = "code"
    # Le dictionnaire des codes : traduit un code en texte.
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    category: Mapped[str] = mapped_column(String(50))
    code: Mapped[str] = mapped_column(String(20))
    language: Mapped[str] = mapped_column(String(2))
    description: Mapped[str] = mapped_column(String(500))
    __table_args__ = (Index("ix_code_cat_code_lang", "category", "code", "language"),)
