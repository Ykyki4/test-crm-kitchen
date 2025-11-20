from datetime import date, datetime

from sqlalchemy import DECIMAL, JSON, Boolean, Date, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


# Базовый класс для моделей
class Base(AsyncAttrs, DeclarativeBase):
    pass

# Миксин для временных меток
class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )


class Organization(Base, TimestampMixin):
    __tablename__ = "organizations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False, index=True)

    # Связи
    members = relationship(
        "OrganizationMember",
        back_populates="organization",
        cascade="all, delete-orphan",
        lazy="selectin"  # Явно указываем стратегию загрузки
    )
    contacts = relationship(
        "Contact",
        back_populates="organization",
        cascade="all, delete-orphan",
        lazy="selectin"
    )
    deals = relationship(
        "Deal",
        back_populates="organization",
        cascade="all, delete-orphan",
        lazy="selectin"
    )


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)

    # Связи
    organizations = relationship(
        "OrganizationMember",
        back_populates="user",
        lazy="selectin"
    )
    owned_contacts = relationship(
        "Contact",
        back_populates="owner",
        lazy="selectin"
    )
    owned_deals = relationship(
        "Deal",
        back_populates="owner",
        lazy="selectin"
    )
    authored_activities = relationship(
        "Activity",
        back_populates="author",
        lazy="selectin"
    )


class OrganizationMember(Base, TimestampMixin):
    __tablename__ = "organization_members"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    organization_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )
    role: Mapped[str] = mapped_column(
        String,
        nullable=False,
        default="member"  # member, manager, admin, owner
    )

    # Уникальность пары (organization_id, user_id)
    __table_args__ = (UniqueConstraint('organization_id', 'user_id', name='unique_org_user'),)

    # Связи
    organization = relationship("Organization", back_populates="members", lazy="selectin")
    user = relationship("User", back_populates="organizations", lazy="selectin")


class Contact(Base, TimestampMixin):
    __tablename__ = "contacts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    organization_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False
    )
    owner_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True  # Может быть null если контакт не назначен никому
    )
    name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=True, index=True)
    phone: Mapped[str] = mapped_column(String, nullable=True)

    # Связи
    organization = relationship("Organization", back_populates="contacts", lazy="selectin")
    owner = relationship("User", back_populates="owned_contacts", lazy="selectin")
    deals = relationship("Deal", back_populates="contact", lazy="selectin")


class Deal(Base, TimestampMixin):
    __tablename__ = "deals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    organization_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False
    )
    contact_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("contacts.id", ondelete="CASCADE"),
        nullable=False
    )
    owner_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True
    )
    title: Mapped[str] = mapped_column(String, nullable=False)
    amount: Mapped[float] = mapped_column(DECIMAL(10, 2), nullable=True, default=0)  # Изменил на float для совместимости
    currency: Mapped[str] = mapped_column(String, nullable=False, default="USD")
    status: Mapped[str] = mapped_column(
        String,
        nullable=False,
        default="new"  # new, in_progress, won, lost
    )
    stage: Mapped[str] = mapped_column(
        String,
        nullable=False,
        default="qualification"  # qualification, proposal, negotiation, closed
    )

    # Связи
    organization = relationship("Organization", back_populates="deals", lazy="selectin")
    contact = relationship("Contact", back_populates="deals", lazy="selectin")
    owner = relationship("User", back_populates="owned_deals", lazy="selectin")
    tasks = relationship("Task", back_populates="deal", cascade="all, delete-orphan", lazy="selectin")
    activities = relationship(
        "Activity",
        back_populates="deal",
        cascade="all, delete-orphan",
        lazy="selectin"
    )


class Task(Base, TimestampMixin):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    deal_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("deals.id", ondelete="CASCADE"),
        nullable=False
    )
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(String, nullable=True)
    due_date: Mapped[date] = mapped_column(Date, nullable=True)
    is_done: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Связи
    deal = relationship("Deal", back_populates="tasks", lazy="selectin")


class Activity(Base, TimestampMixin):
    __tablename__ = "activities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    deal_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("deals.id", ondelete="CASCADE"),
        nullable=False
    )
    author_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True  # Может быть null для системных событий
    )
    type: Mapped[str] = mapped_column(
        String,
        nullable=False  # comment, status_changed, task_created, system
    )
    payload: Mapped[dict] = mapped_column(JSON, nullable=True)  # JSONB для произвольных данных

    # Связи
    deal = relationship("Deal", back_populates="activities", lazy="selectin")
    author = relationship("User", back_populates="authored_activities", lazy="selectin")
