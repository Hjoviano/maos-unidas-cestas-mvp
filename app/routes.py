from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from sqlalchemy import select
from app import SessionLocal
from app.forms import EntregaForm, LoteForm
from app.models import Entrega, LoteCesta
from app.services import RegraNegocioError, cadastrar_lote, formatar_cpf, registrar_entrega_ciclo

bp = Blueprint("main", __name__)


@bp.route("/")
def menu():
    with SessionLocal() as db:
        lotes = db.scalars(
            select(LoteCesta).order_by(LoteCesta.data_validade.asc(), LoteCesta.id.asc())
        ).all()
        total_disponivel = sum(l.quantidade_disponivel for l in lotes)
        total_entregas = len(db.scalars(select(Entrega)).all())
    return render_template(
        "menu.html",
        lotes=lotes,
        total_disponivel=total_disponivel,
        total_entregas=total_entregas,
    )


@bp.route("/atendimento", methods=["GET", "POST"])
def atendimento():
    form = EntregaForm()
    if form.validate_on_submit():
        with SessionLocal() as db:
            try:
                entrega = registrar_entrega_ciclo(
                    db=db,
                    cpf_bruto=form.cpf.data,
                    nome=form.nome.data,
                    bairro=form.bairro.data,
                    ciclo_referencia=form.ciclo_referencia.data,
                )
                session["ultimo_resultado"] = {
                    "tipo": "sucesso",
                    "titulo": "Entrega registrada com sucesso",
                    "mensagem": f"Cesta entregue para {entrega.beneficiario.nome} (CPF {formatar_cpf(entrega.beneficiario.cpf)}) no ciclo {entrega.ciclo_referencia}.",
                    "lote": entrega.lote.codigo_lote,
                    "saldo_lote": entrega.lote.quantidade_disponivel,
                }
                return redirect(url_for("main.resultado"))
            except RegraNegocioError as erro:
                flash(erro.mensagem, "alerta")
    return render_template("atendimento.html", form=form)


@bp.route("/estoque", methods=["GET", "POST"])
def estoque():
    form = LoteForm()
    with SessionLocal() as db:
        if form.validate_on_submit():
            try:
                lote = cadastrar_lote(
                    db=db,
                    codigo_lote=form.codigo_lote.data,
                    data_validade=form.data_validade.data,
                    quantidade=form.quantidade.data,
                )
                flash(f"Lote {lote.codigo_lote} adicionado ao estoque PEPS.", "sucesso")
                return redirect(url_for("main.estoque"))
            except RegraNegocioError as erro:
                flash(erro.mensagem, "alerta")

        lotes = db.scalars(
            select(LoteCesta).order_by(LoteCesta.data_validade.asc(), LoteCesta.id.asc())
        ).all()
    return render_template("menu.html", form_lote=form, lotes=lotes, modo_estoque=True)


@bp.route("/resultado")
def resultado():
    dados = session.pop("ultimo_resultado", None)
    if not dados:
        return redirect(url_for("main.menu"))
    return render_template("resultado.html", resultado=dados)