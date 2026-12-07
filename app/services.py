import re
from datetime import date
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import Beneficiario, Entrega, LoteCesta


class RegraNegocioError(Exception):
    def __init__(self, mensagem: str, codigo: str = "REGRA_NEGOCIO"):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.codigo = codigo


def normalizar_cpf(cpf_bruto: str) -> str:
    digitos = re.sub(r"\D", "", cpf_bruto or "")
    if len(digitos) != 11 or len(set(digitos)) == 1:
        raise RegraNegocioError("CPF inválido. Verifique os 11 dígitos.", codigo="CPF_INVALIDO")
    return digitos


def formatar_cpf(cpf_11: str) -> str:
    return f"{cpf_11[:3]}.{cpf_11[3:6]}.{cpf_11[6:9]}-{cpf_11[9:]}"


def cadastrar_lote(
    db: Session, codigo_lote: str, data_validade: date, quantidade: int
) -> LoteCesta:
    codigo_limpo = codigo_lote.strip().upper()
    existente = db.scalar(select(LoteCesta).where(LoteCesta.codigo_lote == codigo_limpo))
    if existente:
        raise RegraNegocioError(
            f"Já existe um lote cadastrado com o código '{codigo_limpo}'.",
            codigo="LOTE_DUPLICADO",
        )

    lote = LoteCesta(
        codigo_lote=codigo_limpo,
        data_validade=data_validade,
        quantidade_inicial=quantidade,
        quantidade_disponivel=quantidade,
    )
    db.add(lote)
    db.commit()
    db.refresh(lote)
    return lote


def obter_lote_peps(db: Session, hoje: date | None = None) -> LoteCesta:
    data_base = hoje or date.today()
    lote = db.scalar(
        select(LoteCesta)
        .where(
            LoteCesta.quantidade_disponivel > 0,
            LoteCesta.data_validade >= data_base,
        )
        .order_by(LoteCesta.data_validade.asc(), LoteCesta.id.asc())
    )
    if not lote:
        raise RegraNegocioError(
            "Não há cestas válidas disponíveis em estoque para atendimento.",
            codigo="SEM_ESTOQUE",
        )
    return lote


def registrar_entrega_ciclo(
    db: Session,
    cpf_bruto: str,
    nome: str,
    bairro: str,
    ciclo_referencia: str = "Dezembro/2026",
    hoje: date | None = None,
) -> Entrega:
    cpf_11 = normalizar_cpf(cpf_bruto)
    ciclo_limpo = ciclo_referencia.strip() or "Dezembro/2026"

    beneficiario = db.scalar(select(Beneficiario).where(Beneficiario.cpf == cpf_11))
    if not beneficiario:
        beneficiario = Beneficiario(
            cpf=cpf_11,
            nome=nome.strip(),
            bairro=bairro.strip(),
        )
        db.add(beneficiario)
        db.flush()
    else:
        beneficiario.nome = nome.strip()
        beneficiario.bairro = bairro.strip()

    entrega_existente = db.scalar(
        select(Entrega).where(
            Entrega.beneficiario_id == beneficiario.id,
            Entrega.ciclo_referencia == ciclo_limpo,
        )
    )
    if entrega_existente:
        raise RegraNegocioError(
            f"Alerta de duplicidade: o CPF {formatar_cpf(cpf_11)} já recebeu cesta no ciclo '{ciclo_limpo}'.",
            codigo="ENTREGA_DUPLICADA",
        )

    lote = obter_lote_peps(db=db, hoje=hoje)
    lote.quantidade_disponivel -= 1

    entrega = Entrega(
        beneficiario_id=beneficiario.id,
        lote_id=lote.id,
        ciclo_referencia=ciclo_limpo,
        quantidade=1,
    )
    db.add(entrega)
    db.commit()
    db.refresh(entrega)
    return entrega