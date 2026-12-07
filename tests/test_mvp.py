from datetime import date, timedelta
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app import Base, create_app
from app.services import (
    RegraNegocioError,
    cadastrar_lote,
    normalizar_cpf,
    obter_lote_peps,
    registrar_entrega_ciclo,
)


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    SessionTest = sessionmaker(autoflush=False, autocommit=False, bind=engine)
    with SessionTest() as session:
        yield session
    Base.metadata.drop_all(bind=engine)


def test_normalizar_cpf_valido_e_invalido():
    assert normalizar_cpf("123.456.789-01") == "12345678901"
    with pytest.raises(RegraNegocioError) as exc:
        normalizar_cpf("111.111.111-11")
    assert exc.value.codigo == "CPF_INVALIDO"


def test_peps_seleciona_lote_com_validade_mais_proxima(db_session):
    hoje = date(2026, 12, 7)
    cadastrar_lote(db_session, "LOTE-TARDE", hoje + timedelta(days=45), 5)
    lote_cedo = cadastrar_lote(db_session, "LOTE-CEDO", hoje + timedelta(days=10), 3)

    escolhido = obter_lote_peps(db_session, hoje=hoje)
    assert escolhido.id == lote_cedo.id
    assert escolhido.codigo_lote == "LOTE-CEDO"


def test_entrega_baixa_estoque_e_bloqueia_duplicidade_no_ciclo(db_session):
    hoje = date(2026, 12, 7)
    lote = cadastrar_lote(db_session, "LOTE-DEZ-01", hoje + timedelta(days=20), 2)

    entrega = registrar_entrega_ciclo(
        db=db_session,
        cpf_bruto="12345678901",
        nome="Maria da Silva",
        bairro="Centro",
        ciclo_referencia="Dezembro/2026",
        hoje=hoje,
    )
    assert entrega.lote_id == lote.id
    assert lote.quantidade_disponivel == 1

    with pytest.raises(RegraNegocioError) as exc:
        registrar_entrega_ciclo(
            db=db_session,
            cpf_bruto="123.456.789-01",
            nome="Maria da Silva",
            bairro="Centro",
            ciclo_referencia="Dezembro/2026",
            hoje=hoje,
        )
    assert exc.value.codigo == "ENTREGA_DUPLICADA"


def test_rotas_principais_respondem():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
    client = app.test_client()

    resp_menu = client.get("/")
    assert resp_menu.status_code == 200

    resp_atend = client.get("/atendimento")
    assert resp_atend.status_code == 200

    resp_estoque = client.get("/estoque")
    assert resp_estoque.status_code == 200# Cobertura: cadastro CPF, duplicidade por ciclo e baixa PEPS.
