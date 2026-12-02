from flask_wtf import FlaskForm
from wtforms import HiddenField, SubmitField
from wtforms.validators import DataRequired


class BattleMoveForm(FlaskForm):
    move = HiddenField(validators=[DataRequired(message="Choose a move.")])


class NewBattleForm(FlaskForm):
    submit = SubmitField("New battle")
