from functools import wraps

from flask import Blueprint, redirect, render_template, request, session, url_for

from app.deps import POKEMON_SERVICE

pokemon_bp = Blueprint("pokemon", __name__)


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("trainer"):
            return redirect(url_for('usuario.identificarse'))
        return f(*args, **kwargs)
    return decorated_function


@pokemon_bp.route("/pokemons", methods=["GET", "POST"])
@login_required
def listadoPokemons():
    if request.method == "POST":
        pokemon = POKEMON_SERVICE.buscar_por_nombre_o_id(request.form.get("pokemon", ""))

        if pokemon:
            session["pokemon_id"] = pokemon.id
            session.pop("rival_id", None)
            session.pop("ataques", None)
            return redirect(url_for('pokemon.combatir'))

        return render_template(
            "pokemons.html",
            DATOS=POKEMON_SERVICE.listar_pokemons(),
            pokemonPermitido=False,
        )

    pokemons = POKEMON_SERVICE.listar_pokemons(
        tipo=request.args.get("pokemon-type-filter", ""),
        altura_min=request.args.get("min-height-filter", ""),
        peso_max=request.args.get("max-weight-filter", ""),
    )

    return render_template("pokemons.html", DATOS=pokemons, pokemonPermitido=True)


@pokemon_bp.route("/pokemons/ID/<int:id>")
@login_required
def listarPokemon(id):
    pokemon_seleccionado = POKEMON_SERVICE.obtener_pokemon(id)

    if pokemon_seleccionado is None:
        return render_template("error-pokemon.html")

    return render_template("pokemon.html", pokemon=pokemon_seleccionado)


@pokemon_bp.route("/batalla-pokemon", methods=["GET"])
@login_required
def combatir():
    resultado = POKEMON_SERVICE.preparar_batalla(
        session.get("pokemon_id"),
        session.get("rival_id"),
        session.get("ataques"),
    )

    if resultado is None:
        return render_template("error-sesion.html")

    pokemon, rival, ataques = resultado
    session["rival_id"] = rival.id
    session["ataques"] = ataques

    return render_template(
        "batalla-pokemon.html",
        pokemon=pokemon,
        rival=rival,
        ataques=[pokemon.moves[indice] for indice in ataques],
    )
