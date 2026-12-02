# batalla-pokemon-martinhorjales

### Aplicación de batallas pokemon de Martín Horjales UDAW2 

Repo: https://github.com/martinhorjales/batalla-pokemon-martinhorjales.git

### Creación entorno virtual: 
```bash
python -m venv venv
```

### Instalación de flask con los requerimientos:
```bash
.\venv\Scripts\pip install -r requirements.txt
```

### Estructura del Proyecto (Arquitectura por Capas):
```text
mi_proyecto/
├─ requirements.txt
├─ venv/
├─ data/
│  └─ pokemons-starters.json
└─ app/
   ├─ main.py
   ├─ deps.py
   ├─ forms/        — Formularios de Flask-WTF para validación segura.
   ├─ models/       — Clases POO que representan el dominio (Pokemon, Move, Battle, Trainer).
   ├─ repositories/ — Lógica de acceso a datos (lectura del JSON).
   ├─ routes/       — Controladores organizados en Blueprints.
   ├─ services/     — Lógica de negocio: filtros, búsqueda y preparación de la batalla.
   ├─ static/       — Archivos CSS, JavaScript e imágenes de la interfaz.
   └─ templates/    — Plantillas HTML renderizadas con Jinja2.
```

## Arquitectura y Blueprints (Fase IV)
Para mantener el código modular y escalable, el sistema de rutas se ha dividido en dos *Blueprints* principales:
1. **`usuario_bp` (`/usuario_routes.py`):** Aisla toda la lógica de sesión. Se encarga de la pantalla de bienvenida, la validación del nombre a través de Flask-WTF y el cierre de sesión (`logout`).
2. **`pokemon_bp` (`/pokemons_route.py`):** Agrupa todo el dominio principal de la aplicación. Gestiona el listado, los filtros de búsqueda por GET, la visualización de detalles por ID y el sistema de batalla.

## Flujo de Interacción y Vistas
1. **Página Principal:** Pantalla de aterrizaje estática.
2. **Identificación:** Vista con un formulario seguro (protección CSRF) donde el usuario introduce su nombre. Si ya está identificado, redirige automáticamente.
3. **Listado de Pokémon (Pokedex):** Muestra todos los Pokémon. Permite filtrar por tipo, peso y altura enviando los datos por `GET` en la URL. Solo accesible para entrenadores registrados.
4. **Detalle Pokémon:** Muestra la información extendida de un Pokémon específico según su ID.
5. **Batalla (`/battle`):** Vista inmersiva donde el Pokémon seleccionado por el usuario se enfrenta a un rival aleatorio (excluyendo al propio Pokémon del usuario). Permite atacar por turnos, muestra el log y el estado de la batalla, y ofrece una nueva batalla o volver al listado al terminar.

## Uso de la Sesión (Justificación Fase III)
Se ha implementado `Flask-Session` configurado para guardar los datos en ficheros locales (`.flask_session`). Se almacenan los siguientes datos con sus respectivas justificaciones:

* **`trainer`**: Guarda el nombre del usuario validado. **Motivo:** Es esencial para proteger las rutas. Un decorador `@login_required` comprueba su existencia; si no está, bloquea el acceso al listado y la batalla, redirigiendo a la pantalla de identificación. Además, se usa para mostrar el nombre en la interfaz.
* **`battle`**: Almacena el estado completo de la batalla en formato JSON (`participants`, `turns`, `winner` y `move_options`). **Motivo:** Permite que al recargar `/battle` la batalla siga exactamente en el mismo punto, sin repetir ataques ni cambiar el rival ni los 4 movimientos disponibles.

## Arquitectura y Refactorización (Fase IV)
Para preparar el proyecto para futuras ampliaciones, el código ha sido reorganizado siguiendo una arquitectura en capas dentro del directorio `app/`, separando claramente la lógica de presentación, negocio y datos.

* **Modelos (POO):** La representación del dominio de la aplicación (entidades como `Pokemon`, `Move` o `Trainer`) se ha implementado utilizando Programación Orientada a Objetos (clases y *dataclasses*) dentro de la carpeta `models/`. Los cálculos propios de una entidad, como la altura en metros o la categoría de peso, son métodos o propiedades de la clase.
* **Repositorio y servicio:** El repositorio solo lee el JSON y devuelve objetos `Pokemon` (con sus `Move`), mientras que el servicio concentra los filtros del listado, la búsqueda por nombre/ID y la creación de la batalla. Las rutas no acceden directamente al repositorio.
* **Blueprints:** La lógica de enrutamiento se ha extraído a la carpeta `routes/` utilizando dos *Blueprints* distintos. Se ha estructurado así para aislar la gestión del usuario y la sesión (`usuario_bp`) de la lógica principal de la aplicación, que es la visualización y el combate de las criaturas (`pokemon_bp`).
* **Formularios con Flask-WTF:** Para gestionar las entradas del usuario de forma segura y modular, se creó el directorio `forms/`. Se migró el formulario HTML de identificación a una clase de Flask-WTF (`EntrenadorForm`), añadiendo validación en el backend y protección CSRF.
* **Flujo de Interacción:** El usuario debe registrarse a través de la vista de identificación (controlada de forma segura por WTF). Una vez validados sus datos, el flujo le permite navegar por el listado de Pokémon y acceder a las batallas.

## Fase V: Batalla por turnos

### Flujo de la batalla

1. En el listado, el usuario elige un Pokémon y se crea una batalla contra un rival aleatorio (`CPU`).
2. La batalla se guarda en la sesión como un diccionario JSON y se redirige a `GET /battle`.
3. La página muestra los dos Pokémon, su vida actual, los 4 movimientos disponibles del jugador y el log completo.
4. Al pulsar un movimiento se envía `POST /battle/attack`. El servidor ejecuta el turno del jugador y, si el rival sigue vivo, el del rival; después guarda el estado y redirige a `/battle` (POST-Redirect-GET).
5. Al recargar la página no se ejecuta ningún ataque: se muestra el estado guardado.
6. Si el ataque no pertenece al Pokémon o la batalla ya terminó, no se modifica nada y se muestra un mensaje flash.
7. Al terminar, se muestra el ganador y se puede iniciar una nueva batalla contra otro rival aleatorio o volver al listado.

### Estructura JSON

```json
{
  "participants": [
    {
      "trainer": "Roi",
      "pokemon": {
        "id": 25,
        "name": "pikachu",
        "types": ["electric"],
        "stats": [{"name": "hp", "value": 35}],
        "moves": [{"name": "volt-tackle", "type": "electric", "power": 120, "accuracy": 100}],
        "max_hp": 105
      },
      "current_hp": 83
    },
    {
      "trainer": "CPU",
      "pokemon": {}
    }
  ],
  "turns": [
    {"number": 1, "attacker": 0, "move": "volt-tackle", "hit": true, "damage": 22, "remaining_hp": 83}
  ],
  "winner": null,
  "move_options": ["volt-tackle", "quick-attack", "thunder-shock", "iron-tail"]
}
```

Las claves `critical`, `effectiveness` y `stab` se añaden a cada turno como información extra. `move_options` guarda los 4 movimientos aleatorios que se muestran al jugador.

### Modelo

- `Move`: movimiento del Pokémon (`name`, `url`, `accuracy`, `power`, `type`).
- `Pokemon`: incluye `max_hp` calculado como `hp * 3`, `height_m`, `weight_kg` y `weight_category()`.
- `Participant`: entrenador, Pokémon y vida actual.
- `Turn`: número, atacante, movimiento, acierto, daño, vida restante y datos extra.
- `Battle`: dos participantes, lista de turnos, ganador y `move_options`.
- Excepciones: `BattleError`, `InvalidMoveError` y `BattleFinishedError`.

Métodos principales de `Battle`:

- `attack(move_name: str) -> None`
- `current_hp(participant: int) -> int`
- `is_over() -> bool`
- `log() -> list[str]`
- `to_dict()` / `from_dict()` para la sesión y el JSON.

### Mecánicas de combate

- **Acierto:** si `accuracy` es `null`, el ataque acierta siempre; si no, acierta con probabilidad `accuracy%`.
- **Daño:** siempre entre el 15 % y el 30 % de la vida máxima del defensor. La potencia del movimiento acerca el daño al 30 %; los movimientos más débiles se quedan cerca del 15 %.
- **Eficacia de tipos:** tabla simplificada para los tipos del dataset. Un ataque supereficaz suma 4 puntos porcentuales y uno poco eficaz resta 4, siempre dentro del rango obligatorio.
- **STAB:** +2 puntos porcentuales si el tipo del movimiento coincide con el del Pokémon atacante.
- **Golpe crítico:** 10 % de probabilidad; fuerza el daño al 30 % máximo.
- **IA del rival:** el 70 % de las veces elige el movimiento con mejor potencia × eficacia; el 30 % restante elige al azar.
- **Log:** una frase por turno en inglés, con atacante, movimiento, resultado, daño, crítico, eficacia y vida restante del defensor.

Se eligieron estas mecánicas porque reutilizan los datos existentes (`types`, `power`, `accuracy`, `stats`), mantienen las batallas de varios turnos y añaden variedad sin romper el rango de daño obligatorio.

### Rutas

- `GET /battle`: muestra la batalla actual.
- `POST /battle/attack`: ejecuta un turno.
- `POST /battle/new`: crea una nueva batalla con el mismo Pokémon y otro rival aleatorio.
- `GET /battle/json`: devuelve el estado actual en JSON (útil para comprobar la estructura).
- `GET /batalla-pokemon`: redirección compatible a `/battle`.

Los formularios de ataque y nueva batalla usan Flask-WTF y protección CSRF. El formulario de ataque renderiza solo el token CSRF y el botón pulsado aporta el nombre del movimiento.