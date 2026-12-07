from flask_wtf import FlaskForm
from wtforms import DateField, IntegerField, StringField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, Regexp


class EntregaForm(FlaskForm):
    cpf = StringField(
        "CPF do beneficiário",
        validators=[
            DataRequired(message="Informe o CPF."),
            Length(min=11, max=14, message="CPF inválido."),
            Regexp(r"^[\d.\-]+$", message="Use apenas números, pontos ou traço."),
        ],
    )
    nome = StringField(
        "Nome completo",
        validators=[
            DataRequired(message="Informe o nome do beneficiário."),
            Length(min=3, max=120),
        ],
    )
    bairro = StringField(
        "Bairro / referência",
        validators=[
            DataRequired(message="Informe o bairro."),
            Length(min=2, max=80),
        ],
    )
    ciclo_referencia = StringField(
        "Ciclo de referência",
        default="Dezembro/2026",
        validators=[DataRequired(), Length(min=4, max=20)],
    )
    submit = SubmitField("Confirmar entrega")


class LoteForm(FlaskForm):
    codigo_lote = StringField(
        "Código do lote",
        validators=[DataRequired(message="Informe o código do lote."), Length(min=2, max=40)],
    )
    data_validade = DateField(
        "Data de validade",
        format="%Y-%m-%d",
        validators=[DataRequired(message="Informe a data de validade.")],
    )
    quantidade = IntegerField(
        "Quantidade de cestas",
        validators=[
            DataRequired(message="Informe a quantidade."),
            NumberRange(min=1, max=10000, message="Quantidade deve ser maior que zero."),
        ],
    )
    submit = SubmitField("Adicionar lote")