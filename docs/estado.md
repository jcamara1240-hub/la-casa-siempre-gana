# Estado del proyecto · La Casa Siempre Gana

Última versión publicada: **2.2** (commit `26bac7c`). Archivos en `builds/` del equipo de Jaime.

## Qué incluye la 2.0
- **Mando** completo (juego, menús, fila de cartas, tragaperras, ruleta), con vibración.
- **Sala de apuestas** (tragaperras, ruleta) con monedas y corazones, nunca dinero real.
- **Enemigos raros y élites** con ocho modificadores; camareros y sprites repasados.
- **Reto diario determinista** con intento puntuable único, racha y botón de "copiar resultado".
- **Tabla mundial y cuentas** construidas (apagadas hasta que se configure Supabase; pasos en `servidor/README.md`).
- **Enganche del TOP 8** del documento `docs/hoja_de_ruta.md` (todos los 8 puntos).
- **Seis idiomas**: español, inglés, portugués de Brasil, francés, alemán, italiano (874 textos cada uno).
- **Cooperativo local** con dos jugadores en la misma pantalla.
- **Cooperativo online** de la PR #4 (el relé está en Cloud Run y la dirección va en `multijugador.cfg`; para montar otro, `servidor/README.md`).
- Arreglos de PRs #2 y #3 de Marcos (tope de 2 copias por carta, tienda sin cobrar por nada, deuda del coop a medias).

## Pruebas
- Cooperativo con inventarios separados: el J2 tiene `cartas2/objetos2/stats2/oro2/transformaciones2` en `Juego` y un motor y una barra de cartas propios; el botín (monedas, élites, tesoros, tienda, eventos) es por jugador. Prueba nueva: `prueba_inventarios`. Online: `Red.VERSION` 2.2-1 (subió a 2.2-2 con el Bote).
- Ranking mundial por mejor mano, login (correo + OAuth) y retos diarios sembrados: ver `servidor/README.md`.
- 23 pruebas de Godot en verde: `tests/correr_pruebas.sh` las lanza todas en paralelo (unos 8 s), cada una con su `XDG_DATA_HOME`. `prueba_pareja` es de integración (cooperativo online, dos procesos y el relé): entra con `--integracion` o con `tests/prueba_pareja.sh`. Aparte, `tests/prueba_sql.py` (PostgreSQL local). Las pruebas que abren el juego lo crean sin tabla mundial (`Online.rutas_al_crear`), haya o no un `online.cfg` en la raíz.
- **El Bote** (`scripts/bote.gd`, nivel en `Juego.bote`): peldaños de 0 a 6; +1 por sala normal o jefe, -1 por golpe. Se cobra quedándose encima 0,6 s. Los premios salen de la semilla de la sala (etiqueta `bote`). Los golpes que se pagan con monedas (Heredera) o con el seguro no lo bajan. `Red.VERSION` 2.2-2. Prueba: `prueba_bote`.
- **Reglas de personaje:** van como estadísticas en `efecto` (`personajes_db.gd`), así que se guardan, viajan al invitado y en pareja cada uno lleva la suya. Las 13 cartas de jefe de la Crupier (`"jefe"` en `cartas_db.gd`) quedan fuera de `CartasDB.baraja()`. El Tahúr es el personaje del reto diario: su regla también cambia el reto. `Red.VERSION` 2.2-3. Prueba: `prueba_personajes`.
- **Desfile de jefes** (Boss Rush): `Juego.desfile` y `Juego.ronda` (1-13). Empieza en una antesala (ronda 0) con una carta y un objeto. El piso va de 1 a 3 con la ronda (con 5, doce recompensas no bastaban y los jefes se eternizaban), así que todo lo que crece con el piso sigue como en una partida normal, y encima los jefes llevan x1,4. Cada ronda es una sola sala (`GeneradorMazmorra.solo_jefe`). Siempre en la Mesa Blanca, sin Contrato, sin Bote; no abre colección, no cuenta como partida ni como victoria y no da los logros de ganar. `Red.VERSION` 2.2-4. Prueba: `prueba_desfile`; el bot lo juega con `desfile=1`.
- **La historia del Dueño** (`frases_db.gd`, `rotulo_dueno.gd`, `epilogo.gd`): 48 bienvenidas, tres comentarios por jefe y tres pistas (a las 5, 10 y 20 partidas, una por partida). Con las tres oídas, ganar lleva antes del marcador un final alternativo. Lo oído va en `Progreso.vistos` (`bienvenidas`, `tras_jefe`, `pistas`). Al invitado le llegan los ids y las ve en su idioma. `Red.VERSION` 2.2-5. Prueba: `prueba_historia`.
- **Hora de cerrar:** si la última oleada dura más de 45 s, cada segundo sube un 6 % el daño que recibe y los vampíricos dejan de curar. Antes, con una fila floja, un vampírico podía hacer una sala imposible de acabar.
- El bot en cooperativo (`coop=1`) tarda unos minutos por partida y solo escribe al final; `traza=1` enseña por dónde va.
- Bot en solitario gana una partida completa en modo invencible.

## Qué trae la 2.8 (rama `mejoras`, sobre la de teclas y música)
- **El ensayo** (`scripts/ensayo.gd`): la primera vez que se pulsa JUGAR, nueve pasos en una sala aparte (moverse, atacar, rodar, mejorar, multiplicar, pelear, órdago, pillar una trampa). `Juego.ensayo` hace que no cuente ni se guarde; al salir se devuelven los contadores. Esc lo salta. Después está en Opciones → Controles.
- **Manos secretas** (`scripts/manos_db.gd`): diez combinaciones de dos o tres cartas. `Combo.resolver` las aplica al final como un paso más (`"mano"`), así que el desglose sigue cuadrando. Lo descubierto va en `Progreso.vistos.manos` y sale en la colección, pestaña MANOS. Al elegir carta, la que completa una brilla.
- **El parte del final** (`scripts/pantalla.gd`, `scripts/consejos.gd`): daño real por carta (`Juego.anotar_dano`, desde `Ataques.golpear` y las quemaduras), quién te ha ganado, comparación con la mejor partida y un consejo según lo que ha pasado. F guarda una foto en Imágenes.
- **Encargos y nivel de cliente** (`scripts/encargos_db.gd`, `Progreso`): tres en marcha, a la vista en el menú y en el final. Miran `Progreso.contadores` y apuntan lo que llevaba al empezar. Cada nivel abre una carta o un objeto que se ve de antemano.
- **Tablón de tratos y encuentros raros** (`scripts/tratos_db.gd`, `scripts/tablon.gd`): en la primera sala de cada piso, seis mutaciones y cinco retos posibles. Los raros (el fantasma de tu última partida, el coleccionista, la noche de suerte) salen en un 7 % de los pisos. Nada de esto en el reto diario, el desfile ni la primera partida.
- **Momentos grandes** (`Jugo.onda_color`, `lluvia_monedas`, `lluvia_cartas`): élite que cae, jefe a media vida (`Jefe.enfurecido`, que además borra sus balas), récord de combo y mano secreta.
- **Música**: `piso4`, `jefe3` y `dueno` (solo para el Dueño), con sus capas.
- `Red.VERSION` 2.8-4: el invitado recibe el parte del final y descubre las manos. Los encargos que miran contadores que solo lleva el anfitrión no le avanzan.
- Con el bot (60 partidas normales, antes y después) el piso medio pasa de 1,28 a 1,33: la dificultad no ha cambiado.
- Prueba nueva: `prueba_novedades`.

## Qué se añade después (rama `casa-tramposa`, sobre `mejoras`)
- **Cinco sitios** (`Sala.ESTILOS_PISO`, `scripts/decorado.gd`, `assets/pisos/`): Gran Salón, Acuario, Invernadero, Cámara del Oro y Sótano del Dueño. Suelo, pared, columnas y luz propios, más un decorado animado que no choca con nada. Los dibuja `tools/generar_pisos.py`. Con la sacudida suave o quitada, el decorado va despacio.
- **Ascensor** (`scripts/ascensor.gd`): al empezar y al bajar de piso. Solo tapa: la partida no espera por él.
- **Portada** (`scripts/portada.gd`): el casino de noche detrás del menú, con marquesina.
- **Presentación de los jefes** (`scripts/cinematica_jefe.gd`, `assets/retratos/`): sus ojos, pantalla partida con el VS, su gesto y a pelear. 3,6 s (2 en el desfile). Retratos animados de 320x300 que dibuja `tools/generar_retratos.py`. Se salta con Intro, Espacio, Esc, A, Start o un toque, pero solo pasados 1,35 s. El jefe espera a que acabe y el invitado online la ve a la vez.
- **Enemigos y jefes redibujados** (`tools/generar_enemigos.py`): fichas, dados, naipes, bufón, cubilete, cámara y los trece jefes, a juego con sus retratos. Los radios de choque no cambian. El Trilero tiene dibujo propio (`trilero.png`).
- **Personajes redibujados** (`tools/generar_personajes.py`): los seis protagonistas (con su traje de gala), los enemigos con cara, los clientes, el coleccionista y el Dueño. Los protagonistas van en cuadros de 24x24 (`PersonajesDB.CUADRO`); la caja de choque no cambia. Los bustos de la presentación son los mismos personajes.
- **Trampas** (`scripts/trampas.gd`): un guante blanco cambia dos cartas, sisa monedas, baja el Bote, sube un precio o cuela una oleada. Acción nueva `trampa` (T, B en el mando, botón táctil). Pillarla lo deshace y paga; acusar sin motivo cuesta 6. La primera de la partida es segura. No salen en el reto diario, el desfile ni el ensayo. Las lleva el anfitrión; el invitado ve el guante y acusa por la red.
- **La última apuesta** (`scripts/ultima_apuesta.gd`): al caer, una vez por partida, a la carta más alta contra el Dueño, sin trampas. Tampoco sale en el reto diario, el desfile, el ensayo ni en línea.
- Con `-s` las dos cosas arrancan apagadas, como la presentación de los jefes; el bot las enciende con `trampas=N` y `apuesta=1`.
- Prueba nueva: `prueba_trampas`.

## Encuentros con escena (rama `encuentros`)
- **El panel** (`scripts/panel_evento.gd`) solo lleva la lógica y los botones. Lo que se ve lo pinta `scripts/escena_evento.gd`, que mira sus datos: por eso el invitado online ve las mismas animaciones. Un encuentro nuevo necesita `fondo_X.png` y, si hay quien atienda, `busto_X.png` (10 fotogramas de 320x300) en `assets/encuentros/`.
- La caja fuerte pasa por la fase `ABRIENDO` (1,5 s): lo de dentro se decide al abrirse la puerta, con el mismo azar de siempre.
- **En la sala**, cada encuentro es un puesto entero animado (`puestos.png`, 6 columnas por 4 fotogramas) y la tienda tiene tendero (lo pinta `decorado.gd`).
- Todo lo dibuja `tools/generar_encuentros.py`, también la moneda, el cofre, el pedestal, la trampilla, el Bote, la tragaperras, la ruleta y el tablón.

### Repaso general
- **Pantallas con decorado** (`assets/pantallas`, las dibuja `tools/generar_pantallas.py`): tragaperras, ruleta, derrota, victoria, epílogo, elegir personaje y el telón de los menús. `Portada.telon/caja/boton` son las piezas comunes. En el selector, las cartas raras y legendarias llevan rayos detrás.
- **Cartas ilustradas:** las 88 redibujadas con `tools/generar_cartas.py`, en 32x44 (`assets/cartas`) y en 64x88 (`assets/cartas/grandes`, `CartasDB.textura_grande`) para cuando se elige.
- **Objetos ilustrados** a 24 (`assets/pasivos/medianos`: pedestales, tienda, colección) y a 48 (`grandes`: cuando te lo dan), con `ObjetosDB.ilustracion`. Símbolos de los rodillos a 32 y puertas del ascensor nuevas.
- **Avisos** (logros, "a un paso de"): esperan a que acabe la pelea. Cada transformación tiene su emblema (`Hud.EMBLEMAS`).
- **Rendimiento:** `Horda._separar_y_contener` mira cada pareja una vez; con 105 enemigos cuesta la mitad.
- **Para quien empieza:** al elegir carta y en la tienda se ve en cuánto se queda el daño (`Combo.mejor_con`); la pausa enseña el mapa con leyenda y los objetos (`ResumenPausa`); balas enemigas con el centro claro y aro rosa.
- **En el navegador (`PantallaWeb`):** la P también pausa (el Esc a pantalla completa es del navegador), salir de pantalla completa pausa solo, la pausa tiene el botón de pantalla completa y el juego llena el hueco aunque la escala no sea entera.
- **Pantalla de carga de la web:** `web/carga.html` (la usa `html/custom_html_shell`), con la portada, el título en el idioma del navegador y ocho cartas que se van poniendo. La monta `tools/generar_carga.py`; si cambia la versión de Godot, hay que renovar `web/fuentes/plantilla.html`.
- **Dibujos de todas las salas:** `tools/generar_mobiliario.py` hace puertas, mesas (póker, dados y ruleta, una fila cada una), columnas, explosión, tajo y onda. Tienda, tesoro, encuentro y apuestas tienen suelo propio (`assets/pisos/sala_*.png`, de `generar_pisos.py`).
- **Una arena por jefe:** `tools/generar_arenas.py` dibuja las trece (`assets/pisos/arena_<jefe>.png`); `Sala.jefe` dice cuál toca. Las bombillas que corren alrededor las pinta `Decorado` (`AROS`): rojas con el jefe enfadado, doradas al vencerlo.
- **Decoración que se mueve:** `tools/generar_decoracion.py` (palmeras, candelabros, lámparas, braseros...), una por piso en las esquinas. No choca con nada. También las cortinas y el montacargas de la salida.
- **El Trilero Mayor:** mientras mezcla y mientras eliges, nada delata al bueno (`Jefe.oculto`, `dobles`): ni foco, ni sombra, ni tus cartas le apuntan. Antes se sabía siempre cuál era.
- **Fila llena (`CambioCarta`):** pantalla propia con la que sale, la que entra y el daño. En solitario, los paneles (elegir carta, cambiar carta, encuentros) ya se manejan también con el teclado: antes solo con ratón o mando, y con la fila llena el juego parecía colgado.
- **Letreros:** `Jugo._hueco_de_letrero` no los deja salirse por los lados ni pisarse.
- **Viaje rápido:** desde el mapa de la pausa se va a cualquier sala ya pisada si aquí las puertas están abiertas (`Main.salas_a_mano`, `_viajar_a`). El invitado online no: las salas las lleva el anfitrión.
- **Marcador:** los objetos van en su bandeja y el recién cogido se señala; los rótulos de la partida (reto, extremo, deuda, calor, trato) se apilan (`Hud._dibujar_rotulos`).
- **Botones:** todas las pantallas usan `Portada.boton`. El cooperativo online y el reto llevan a sus personajes a los lados.
- **Cartas del suelo:** la del élite tiene su propio azar y lo ya ofrecido en una sala no se repite (`_oferta_de`; en el reto diario, solo lo primero).
- **Trileros más difíciles:** más cruces, más rápidos, sin compás fijo y con amagos.
- **Comprar con la fila llena y cancelar** devuelve el dinero y la carta sigue a la venta (`_devolver_compra`).
- **Trampas:** el guante de la oleada sale en su sitio también para el invitado; si mueves la fila mientras llega, vuelve a elegir; lo comprado con recargo se devuelve al pillarla.
- **Monedas que seguían como antes del recorte:** codicia (ahora agranda la bolsa), trileros, tratos y el premio por pillar una trampa.
- **Guardado a prueba de cortes:** la partida y el progreso se escriben aparte y se cambian de nombre al acabar.
- **La última apuesta ya no tiene trampas**: gana la carta más alta y punto.
- `Red.VERSION` 2.9-3: con la 2.8 no se puede jugar en línea.

## Lo que falta
El detalle, en `docs/hoja_de_ruta_pendientes.md`:

1. ~~**Personajes con mecánica propia.**~~ Hechos (decisiones en `docs/hoja_de_ruta_pendientes.md`; prueba `prueba_personajes`).
2. **Ediciones de carta estilo Balatro.** Normal, Foil (+6 fijo), Holo (+4 mult), Policromo (×1.4), Negativo (+1 ranura efectiva). Migrar `Juego.cartas` a `Array[Dictionary]`.
3. ~~**Narrativa del Dueño.**~~ Hecha (decisiones en `docs/hoja_de_ruta_pendientes.md`; prueba `prueba_historia`).
4. ~~**Boss Rush.**~~ Hecho: el desfile de jefes (prueba `prueba_desfile`).
5. ~~**12 logros secretos.**~~ Hechos (`LogrosDB` con `"secreto"` y `"pista"`; prueba `prueba_secretos`).

## Lo que no está en el repositorio
- La clave del keystore de Android. Nunca se sube.
- El relé del cooperativo online está desplegado en Cloud Run (`/salud` responde). La tabla mundial y las cuentas siguen apagadas hasta configurar Supabase. Los pasos de ambos, en `servidor/README.md`.

## Convenciones
- Código y comentarios en **español**. Textos visibles por `Idioma.t()` con traducción EN y los cuatro idiomas secundarios (pt, fr, de, it).
- Godot 4.7, GDScript, renderer Compatibility, viewport 640×360.
- No autoloads nuevos. No tocar `project.godot` salvo imprescindible. No tocar `export_presets.cfg` salvo para subir versión.
- Pruebas: `GODOT=$G tests/correr_pruebas.sh` (todas) o `tests/correr_pruebas.sh prueba_X` (una). Cada prueba extiende `tests/base.gd` (`_correr`, `_ok`, `_terminar`). Scripts de test no deben nombrar clases que usen `Juego` directamente (los autoloads cargan después).
- Estilo: `gdlint scripts/` sin avisos (configuración en `gdlintrc`).
