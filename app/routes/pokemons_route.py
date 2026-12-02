from functools import wraps

from flask import (
    Blueprint,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from app.deps import POKEMON_SERVICE
from app.forms.battle_form import BattleMoveForm, NewBattleForm
from app.models.battle import Battle, BattleFinishedError, InvalidMoveError

pokemon_bp = Blueprint("pokemon", __name__)


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("trainer"):
            return redirect(url_for('usuario.identificarse'))
        return f(*args, **kwargs)
    return decorated_function


def _get_battle():
    battle_data = session.get("battle")
    if not battle_data:
        return None

    try:
        return Battle.from_dict(battle_data)
    except (KeyError, TypeError, ValueError):
        session.pop("battle", None)
        return None


@pokemon_bp.route("/pokemons", methods=["GET", "POST"])
@login_required
def listadoPokemons():
    if request.method == "POST":
        pokemon = POKEMON_SERVICE.find_pokemon(request.form.get("pokemon", ""))

        if pokemon:
            battle = POKEMON_SERVICE.create_battle(pokemon.id, session["trainer"])

            if battle is None:
                flash("Could not start a battle. Try another Pokémon.", "error")
                return redirect(url_for("pokemon.listadoPokemons"))

            session["battle"] = battle.to_dict()
            for key in ("pokemon_id", "rival_id", "ataques"):
                session.pop(key, None)

            return redirect(url_for("pokemon.battle"))

        return render_template(
            "pokemons.html",
            DATOS=POKEMON_SERVICE.list_pokemons(),
            pokemonPermitido=False,
        )

    pokemons = POKEMON_SERVICE.list_pokemons(
        pokemon_type=request.args.get("pokemon-type-filter", ""),
        min_height=request.args.get("min-height-filter", ""),
        max_weight=request.args.get("max-weight-filter", ""),
    )

    return render_template("pokemons.html", DATOS=pokemons, pokemonPermitido=True)


@pokemon_bp.route("/pokemons/ID/<int:id>")
@login_required
def listarPokemon(id):
    pokemon_seleccionado = POKEMON_SERVICE.get_pokemon(id)

    if pokemon_seleccionado is None:
        return render_template("error-pokemon.html")

    return render_template("pokemon.html", pokemon=pokemon_seleccionado)


@pokemon_bp.route("/battle")
@login_required
def battle():
    current_battle = _get_battle()

    if current_battle is None:
        flash("Choose a Pokémon to start a battle.", "error")
        return redirect(url_for("pokemon.listadoPokemons"))

    return render_template(
        "battle.html",
        battle=current_battle,
        move_form=BattleMoveForm(),
        new_battle_form=NewBattleForm(),
    )


@pokemon_bp.route("/battle/attack", methods=["POST"])
@login_required
def attack():
    form = BattleMoveForm()

    if not form.validate_on_submit():
        flash("Invalid attack request.", "error")
        return redirect(url_for("pokemon.battle"))

    current_battle = _get_battle()
    if current_battle is None:
        flash("Choose a Pokémon to start a battle.", "error")
        return redirect(url_for("pokemon.listadoPokemons"))

    try:
        current_battle.attack(form.move.data)
    except BattleFinishedError:
        flash("The battle is already over.", "error")
        return redirect(url_for("pokemon.battle"))
    except InvalidMoveError:
        flash("That move does not belong to your Pokémon.", "error")
        return redirect(url_for("pokemon.battle"))

    session["battle"] = current_battle.to_dict()
    return redirect(url_for("pokemon.battle"))


@pokemon_bp.route("/battle/new", methods=["POST"])
@login_required
def new_battle():
    form = NewBattleForm()

    if not form.validate_on_submit():
        flash("Invalid request.", "error")
        return redirect(url_for("pokemon.battle"))

    current_battle = _get_battle()
    if current_battle is None:
        flash("Choose a Pokémon to start a battle.", "error")
        return redirect(url_for("pokemon.listadoPokemons"))

    player = current_battle.participants[0]
    rival = current_battle.participants[1]
    new_battle = POKEMON_SERVICE.create_battle(
        player.pokemon.id,
        player.trainer,
        exclude_rival_id=rival.pokemon.id,
    )

    if new_battle is None:
        flash("Could not create a new battle.", "error")
        return redirect(url_for("pokemon.listadoPokemons"))

    session["battle"] = new_battle.to_dict()
    return redirect(url_for("pokemon.battle"))


@pokemon_bp.route("/battle/json")
@login_required
def battle_json():
    current_battle = _get_battle()

    if current_battle is None:
        return jsonify({"error": "No active battle"}), 404

    return jsonify(current_battle.to_dict())


@pokemon_bp.route("/batalla-pokemon")
@login_required
def combatir():
    return redirect(url_for("pokemon.battle"))
