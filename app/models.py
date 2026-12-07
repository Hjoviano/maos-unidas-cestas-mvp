from datetime import date, datetime
from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app import Base


class Beneficiario(Base):
    __tablename__ = "beneficiarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    cpf: Mapped[str] = mapped_column(String(11), unique=True, nullable=False, index=True)
    nome: Mapped[str] = mapped_column(String(120), nullable=False)
    bairro: Mapped[str] = mapped_column(String(80), nullable=False)
    criado_em: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    entregas: Mapped[list["Entrega"]] = relationship(back_populates="beneficiario")


class LoteCesta(Base):
    __tablename__ = "lotes_cesta"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    codigo_lote: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    data_validade: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    quantidade_inicial: Mapped[int] = mapped_column(Integer, nullable=False)
    quantidade_disponivel: Mapped[int] = mapped_column(Integer, nullable=False)
    criado_em: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    entregas: Mapped[list["Entrega"]] = relationship(back_populates="lote")


class Entrega(Base):
    __tablename__ = "entregas"
    __table_args__ = (
        UniqueConstraint("beneficiario_id", "ciclo_referencia", name="uq_beneficiario_ciclo"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    beneficiario_id: Mapped[int] = mapped_column(ForeignKey("beneficiarios.id"), nullable=False)
    lote_id: Mapped[int] = mapped_column(ForeignKey("lotes_cesta.id"), nullable=False)
    ciclo_referencia: Mapped[str] = mapped_column(String(20), nullable=False, default="Dezembro/2026")
    quantidade: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    entregue_em: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    beneficiario: Mapped["Beneficiario"] = relationship(back_populates="entregas")
    lote: Mapped["LoteCesta"] = relationship(back_populates="entregas")