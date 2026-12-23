class_name UltimaApuesta
extends Control
## La última apuesta: al caer, una vez por partida, el Dueño te ofrece jugártela a la carta más alta.
## Él enseña la suya y tú eliges una de tres tapadas. Si la tuya es mayor, vuelves con medio corazón.
## Y a veces, cuando va a perder, cambia su carta por debajo de la mesa: si ves el guante y gritas
## ¡TRAMPA!, ganas en el acto.
##
## Solo decide y enseña; levantar al jugador o acabar la partida lo hace main.gd con la señal.

signal terminada(gana: bool)

enum Fase { OFERTA, ENSENAR, ELEGIR, VUELTA, TRAMPA, RESULTADO }

const COLOR_CREMA := Color8(247, 236, 210)
const COLOR_ORO := Color8(247, 198, 74)
const COLOR_ROJO := Color8(214, 61, 79)
const COLOR_DUENO := Color8(232, 160, 190)
const COLOR_GRIS := Color8(168, 154, 142)
const CARTA := Vector2(50, 70)
const Y_MIAS := 208.0
const PROB_TRAMPA := 0.6  # de las veces que iba a perder
const TIEMPO_TRAMPA := 2.4  # lo que se ve el guante sobre la mesa
const LETRAS := {11: "J", 12: "Q", 13: "K", 14: "A"}
const SEGURO := 0.6  # al abrirse, un instante sin aceptar: se llega aquí aporreando teclas

var fase := Fase.OFERTA
var opcion := 0
var suya := 8
var mias: Array = [2, 7, 12]
var elegida := -1
var tramposo := false
var gana := false

var _t := 0.0
var _total_t := 0.0
var _azar := RandomNumberGenerator.new()
var _retrato: Texture2D
var _guante: Texture2D
var _suya_falsa := 0


func _ready() -> void:
	size = Vector2(640, 360)
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false
	_retrato = load("res://assets/retratos/dueno_mesa.png")
	_guante = load("res://assets/pisos/guante.png")


## Se puede jugar una vez por partida, y no donde hay marca que comparar ni con otro ordenador.
static func se_puede() -> bool:
	return (Juego.ultima_apuesta_activa and not Juego.apuesta_jugada and not Juego.diario and not Juego.desfile
			and not Juego.ensayo)


func abrir(semilla := 0) -> void:
	if semilla != 0:
		_azar.seed = semilla
	else:
		_azar.randomize()
	Juego.apuesta_jugada = true
	repartir()
	opcion = 0
	elegida = -1
	gana = false
	_total_t = 0.0
	visible = true
	_ir_a(Fase.OFERTA)
	Sonido.tocar("latido")


## Una de tus tres le gana siempre, una nunca y la otra depende: la suya va de 7 a la Q.
func repartir() -> void:
	suya = _azar.randi_range(7, 12)
	mias = [_azar.randi_range(suya + 1, 14), _azar.randi_range(2, suya - 1), _azar.randi_range(2, 14)]
	if mias[2] == suya:
		mias[2] += 1  # nunca hay empate
	for i in range(2, 0, -1):
		var j := _azar.randi_range(0, i)
		var x: int = mias[i]
		mias[i] = mias[j]
		mias[j] = x
	tramposo = _azar.randf() < PROB_TRAMPA


func _ir_a(nueva: Fase) -> void:
	fase = nueva
	_t = 0.0
	queue_redraw()


func _process(delta: float) -> void:
	if not visible:
		return
	_t += delta
	_total_t += delta
	queue_redraw()
	match fase:
		Fase.ENSENAR:
			if _t > 1.0:
				_ir_a(Fase.ELEGIR)
		Fase.VUELTA:
			if _t > 1.25:
				_resolver()
		Fase.TRAMPA:
			if _t > TIEMPO_TRAMPA:  # no lo has visto: su carta es ahora la buena
				suya = _suya_falsa
				gana = false
				_ir_a(Fase.RESULTADO)
				Sonido.tocar("perder")
		Fase.RESULTADO:
			if _t > 2.0:
				_cerrar()


func elegir(i: int) -> void:
	if fase != Fase.ELEGIR:
		return
	elegida = i
	Sonido.tocar("mezclar")
	_ir_a(Fase.VUELTA)


func _resolver() -> void:
	gana = int(mias[elegida]) > suya
	Sonido.tocar("carta")
	if gana and tramposo and int(mias[elegida]) < 14:
		_suya_falsa = _azar.randi_range(int(mias[elegida]) + 1, 14)
		_ir_a(Fase.TRAMPA)
		return
	_ir_a(Fase.RESULTADO)
	Sonido.tocar("premio_gordo" if gana else "perder")


## ¡TRAMPA!: solo vale mientras está el guante en la mesa. Gritar antes de tiempo no cuesta nada.
func acusar() -> bool:
	if fase != Fase.TRAMPA:
		return false
	Progreso.sumar("trampas", 1)
	Juego.trampas_pilladas += 1
	gana = true
	_ir_a(Fase.RESULTADO)
	Sonido.tocar("impacto_fuerte", 0.8)
	Sonido.tocar("premio_gordo")
	return true


func _cerrar() -> void:
	visible = false
	terminada.emit(gana)


func _aceptar() -> void:
	if _total_t < SEGURO:
		return
	match fase:
		Fase.OFERTA:
			Sonido.tocar("clic")
			if opcion == 0:
				_ir_a(Fase.ENSENAR)
			else:
				gana = false
				_cerrar()
		Fase.ELEGIR:
			elegir(opcion)
		Fase.RESULTADO:
			if _t > 0.6:
				_cerrar()


# ------------------------------------------------------------ entrada
func _unhandled_input(evento: InputEvent) -> void:
	if not visible:
		return
	get_viewport().set_input_as_handled()
	if ((evento is InputEventKey and evento.pressed and not evento.echo and Teclas.es("trampa",
			evento.physical_keycode))
			or (fase == Fase.TRAMPA and Mando.accion(evento) == "trampa")):
		acusar()
		return
	var cuantas := 2 if fase == Fase.OFERTA else 3
	match Mando.tecla_panel(evento, true):
		KEY_LEFT, KEY_UP:
			opcion = wrapi(opcion - 1, 0, cuantas)
			Sonido.tocar("mover")
		KEY_RIGHT, KEY_DOWN:
			opcion = wrapi(opcion + 1, 0, cuantas)
			Sonido.tocar("mover")
		KEY_ENTER:
			_aceptar()


func _gui_input(evento: InputEvent) -> void:
	if not (evento is InputEventMouse):
		return
	var sobre := _opcion_en(evento.position)
	if sobre >= 0 and sobre != opcion and fase in [Fase.OFERTA, Fase.ELEGIR]:
		opcion = sobre
		Sonido.tocar("mover")
	if evento is InputEventMouseButton and evento.pressed and evento.button_index == MOUSE_BUTTON_LEFT:
		if fase == Fase.TRAMPA:
			acusar()  # con el ratón o el dedo, señalar el guante es acusarlo
		elif sobre >= 0 or fase == Fase.RESULTADO:
			_aceptar()


func _opcion_en(punto: Vector2) -> int:
	for i in (2 if fase == Fase.OFERTA else 3 if fase == Fase.ELEGIR else 0):
		if (_caja_boton(i) if fase == Fase.OFERTA else _caja_mia(i)).has_point(punto):
			return i
	return -1


# ------------------------------------------------------------ dibujo
func _caja_boton(i: int) -> Rect2:
	return Rect2(150.0 + i * 180.0, 292, 160, 22)


func _caja_mia(i: int) -> Rect2:
	return Rect2(Vector2(195.0 + i * 100.0, Y_MIAS), CARTA)


func _draw() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color8(8, 4, 12))
	var vela := 0.9 + 0.1 * sin(_total_t * 11.0) * sin(_total_t * 7.3)
	for i in 7:  # la única lámpara, encima de la mesa
		draw_set_transform(Vector2(320, 170), 0.0, Vector2(1.0, 0.62))
		draw_circle(Vector2.ZERO, 330.0 - i * 40.0, Color(0.75, 0.32, 0.2, 0.052 * vela))
	draw_set_transform(Vector2(320, 226), 0.0, Vector2(1.0, 0.42))
	draw_circle(Vector2.ZERO, 262.0, Color8(60, 30, 26))
	draw_circle(Vector2.ZERO, 252.0, Color8(24, 72, 58))
	draw_arc(Vector2.ZERO, 236.0, 0.0, TAU, 72, Color(COLOR_ORO, 0.3), 1.5)
	draw_set_transform(Vector2.ZERO)
	# Él, enorme, al otro lado de la mesa. Se inclina cuando le toca perder.
	var acerca := 1.0 if fase == Fase.TRAMPA else 0.0
	# Se le va viendo la sonrisa según la cosa se decide; al hacer trampa, enseña la carta de la manga.
	var cuadro := 0
	match fase:
		Fase.ELEGIR, Fase.VUELTA: cuadro = 3
		Fase.TRAMPA: cuadro = mini(4 + int(_t * 8.0), 9)
		Fase.RESULTADO: cuadro = 0 if gana else 9
	draw_texture_rect_region(_retrato, Rect2(240.0, -2.0 + roundf(sin(_total_t * 1.4) * 2.0 + acerca * 4.0), 160, 150),
			Rect2(cuadro % 5 * 160, cuadro / 5 * 150, 160, 150), Color(vela, vela, vela))
	_carta(Rect2(Vector2(295, 128), CARTA), suya, _giro_suya(), false)
	if fase != Fase.OFERTA:
		for i in 3:
			var caja := _caja_mia(i)
			if i == opcion and fase == Fase.ELEGIR:
				caja.position.y -= 8.0
				draw_rect(caja.grow(3.0), Color(COLOR_ORO, 0.6 + 0.4 * sin(_total_t * 8.0)))
			if i == elegida:
				caja.position.y -= 14.0
			var giro := 0.0
			if i == elegida and fase == Fase.VUELTA:
				giro = clampf((_t - 0.75) / 0.4, 0.0, 1.0)
			elif elegida >= 0 and fase in [Fase.TRAMPA, Fase.RESULTADO] and (i == elegida or fase == Fase.RESULTADO):
				giro = 1.0
			_carta(caja, int(mias[i]), giro, elegida >= 0 and i != elegida)
	if fase == Fase.TRAMPA:
		_dibujar_guante()
	_dibujar_textos()


func _giro_suya() -> float:
	match fase:
		Fase.OFERTA: return 0.0
		Fase.ENSENAR: return clampf((_t - 0.3) / 0.4, 0.0, 1.0)
	return 1.0


## giro: 0 tapada, 1 descubierta; por el medio se estrecha, como al darle la vuelta.
func _carta(caja: Rect2, valor: int, giro: float, apagada: bool) -> void:
	var ancho := absf(cos(giro * PI))
	var c := caja.get_center()
	var r := Rect2(c.x - caja.size.x * 0.5 * ancho, caja.position.y, maxf(caja.size.x * ancho, 2.0), caja.size.y)
	draw_rect(Rect2(r.position + Vector2(3, 4), r.size), Color(0, 0, 0, 0.4))
	var tinte := Color(0.45, 0.42, 0.5) if apagada else Color.WHITE
	if giro < 0.5:
		draw_rect(r, Color8(143, 35, 64) * tinte)
		draw_rect(r, COLOR_ORO * tinte, false, 1.0)
		if ancho > 0.5:
			draw_rect(r.grow(-5.0), Color(COLOR_ORO * tinte, 0.7), false, 1.0)
			Portada._palo(self, c, 3, COLOR_ORO * tinte)
		return
	draw_rect(r, COLOR_CREMA * tinte)
	draw_rect(r, Color8(20, 16, 30), false, 1.0)
	if ancho < 0.5:
		return
	var palo := valor % 4
	var color: Color = (COLOR_ROJO if palo in [0, 2] else Color8(20, 16, 30)) * tinte
	var letra: String = LETRAS.get(valor, str(valor))
	draw_string(Juego.fuente_grande, r.position + Vector2(4, 17), letra, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, color)
	Portada._palo(self, c + Vector2(0, 8), palo, color)


func _dibujar_guante() -> void:
	var dentro := smoothstep(0.0, 1.0, _t / 0.7)
	var punta := Vector2(330.0 + 70.0 * (1.0 - dentro), 150)
	draw_circle(punta + Vector2(20, 8), 34.0, Color(1, 1, 1, 0.08))
	draw_set_transform(punta, -PI * 0.5, Vector2(2.0, 2.0))
	draw_texture_rect_region(_guante, Rect2(-16, 0, 32, 40), Rect2(32 if _t > 0.8 else 0, 0, 32, 40))
	draw_rect(Rect2(-5, 40, 11, 130), Color8(42, 31, 61))
	draw_set_transform(Vector2.ZERO)


func _dibujar_textos() -> void:
	var titulo := ""
	var pie := ""
	var color := COLOR_DUENO
	match fase:
		Fase.OFERTA:
			titulo = Idioma.t("LA ÚLTIMA APUESTA")
			pie = Idioma.t("TU VIDA, A LA CARTA MÁS ALTA. SOLO TE LO OFREZCO UNA VEZ.")
		Fase.ENSENAR, Fase.ELEGIR:
			titulo = Idioma.t("SUPERA MI CARTA")
			pie = Idioma.t("UNA DE LAS TRES ME GANA SEGURO. OTRA, NUNCA.")
		Fase.VUELTA:
			titulo = Idioma.t("VAMOS A VER...")
		Fase.TRAMPA:
			titulo = Idioma.t("UN MOMENTO. ESA CARTA ESTABA MAL PUESTA.")
			pie = (Idioma.t("¡TÓCALO!") if Juego.tactil else Idioma.t("%s: ¡TRAMPA!")
					% (Mando.nombre("trampa") if Mando.activo else Teclas.nombre("trampa")))
			color = COLOR_ROJO if int(_t * 8.0) % 2 == 0 else COLOR_CREMA
		Fase.RESULTADO:
			titulo = Idioma.t("SIGUES EN LA PARTIDA") if gana else Idioma.t("LA CASA SIEMPRE GANA")
			pie = Idioma.t("NO TE ACOSTUMBRES.") if gana else Idioma.t("HA SIDO UN PLACER.")
			color = COLOR_ORO if gana else COLOR_ROJO
	draw_rect(Rect2(0, 316, 640, 44), Color(0.03, 0.02, 0.05, 0.85))
	draw_string(Juego.fuente_grande, Vector2(0, 334), titulo, HORIZONTAL_ALIGNMENT_CENTER, 640, 16, color)
	draw_string(Juego.fuente, Vector2(0, 350), pie, HORIZONTAL_ALIGNMENT_CENTER, 640, 8,
			color if fase == Fase.TRAMPA else COLOR_GRIS)
	if fase != Fase.OFERTA:
		return
	for i in 2:
		var caja := _caja_boton(i)
		draw_rect(caja, (Color8(143, 35, 64) if i == 0 else Color8(74, 52, 102)) if i == opcion else Color8(42, 31, 61))
		draw_rect(caja, COLOR_ORO if i == opcion else COLOR_GRIS, false, 1.0)
		draw_string(Juego.fuente, caja.position + Vector2(0, 14), [Idioma.t("ACEPTO"), Idioma.t("ME RETIRO")][i],
				HORIZONTAL_ALIGNMENT_CENTER, caja.size.x, 8, COLOR_CREMA)
