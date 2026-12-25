class_name Selector
extends Control
## "Elige una carta": cofres, cartas del suelo. Pausa el juego mientras está abierto.

signal elegida(id: String)
signal saltada

const ANCHO := 64
const ALTO := 88
const SEPARACION := 44

const SALTAR := -1
# Al abrirse, un instante en el que el botón de aceptar del mando no elige: si vienes
# aporreando A para rodar, no te llevas una carta sin mirarla.
const SEGURO_MANDO := 0.25

var _ids: Array = []
var _texturas: Array = []
var _titulo := ""
var _completan: Array = []  # por carta, la mano secreta que completaría con tu fila ("" si ninguna)
var _sobre := -2

var _seguro := 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	position = Vector2.ZERO
	size = Vector2(640, 304)
	visible = false


func abrir(ids: Array, titulo: String) -> void:
	_ids = ids
	_titulo = titulo
	# Se cargan aquí y no al pintar: una textura cargada durante _draw sale en blanco.
	_texturas = ids.map(func(id): return CartasDB.textura_grande(id))
	_completan = ids.map(func(id): return ManosDB.completa(id, Juego.cartas_de()))
	_sobre = 0 if Mando.activo else -2
	_seguro = SEGURO_MANDO
	visible = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	queue_redraw()


func _process(delta: float) -> void:
	if visible:
		_seguro = maxf(_seguro - delta, 0.0)
		queue_redraw()


func cerrar() -> void:
	visible = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _caja(i: int) -> Rect2:
	var total: int = _ids.size() * ANCHO + (_ids.size() - 1) * SEPARACION
	return Rect2(320 - total * 0.5 + i * (ANCHO + SEPARACION), 44, ANCHO, ALTO)


func _caja_saltar() -> Rect2:
	return Rect2(280, 262, 80, 18)


func _elemento_en(p: Vector2) -> int:
	if _caja_saltar().has_point(p):
		return SALTAR
	for i in _ids.size():
		if _caja(i).has_point(p):
			return i
	return -2


func _gui_input(evento: InputEvent) -> void:
	if evento is InputEventMouseMotion:
		_sobre = _elemento_en(evento.position)
		queue_redraw()
	elif evento is InputEventMouseButton and evento.pressed and evento.button_index == MOUSE_BUTTON_LEFT:
		var e := _elemento_en(evento.position)
		if e == SALTAR:
			saltada.emit()
		elif e >= 0:
			elegida.emit(_ids[e])


## Con el mando: izquierda y derecha recorren las cartas, abajo va a "Saltar", A elige
## y B lleva el cursor a "Saltar" (sin saltar: así no se pierde la carta sin querer).
## En cooperativo, también con el teclado (el J2 del teclado repartido no tiene ratón).
func _unhandled_input(evento: InputEvent) -> void:
	if not visible:
		return
	var tecla := Mando.tecla_panel(evento, Juego.coop)
	if tecla == KEY_NONE:
		return
	get_viewport().set_input_as_handled()
	var n := _ids.size()
	match tecla:
		KEY_LEFT, KEY_RIGHT:
			var paso := -1 if tecla == KEY_LEFT else 1
			_sobre = wrapi(_sobre + paso, 0, n) if _sobre >= 0 else (0 if paso > 0 else n - 1)
			Sonido.tocar("mover")
		KEY_DOWN, KEY_ESCAPE:
			if _sobre != SALTAR:
				_sobre = SALTAR
				Sonido.tocar("mover")
		KEY_UP:
			if _sobre < 0:
				_sobre = (n - 1) / 2
				Sonido.tocar("mover")
		KEY_ENTER:
			if _seguro > 0.0:
				return
			if _sobre == SALTAR:
				saltada.emit()
			elif _sobre >= 0 and _sobre < n:
				elegida.emit(_ids[_sobre])
			else:
				_sobre = 0
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(0, 0, 640, 304), Color(0.06, 0.05, 0.1, 0.86))
	var ancho_t := Juego.fuente_grande.get_string_size(_titulo, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	draw_string(Juego.fuente_grande, Vector2(320 - ancho_t * 0.5, 30), _titulo,
			HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color8(247, 198, 74))
	for i in _ids.size():
		var caja := _caja(i)
		if i == _sobre:
			caja.position.y -= 4
		var id: String = _ids[i]
		var carta: Dictionary = CartasDB.CARTAS[id]
		_dibujar_brillo(caja, int(carta.rareza), i == _sobre)
		if _completan[i] != "":
			_dibujar_completa(_completan[i], caja)
		draw_texture_rect(_texturas[i], caja, false)
		if i == _sobre and (Mando.activo or Juego.coop):
			draw_rect(caja.grow(3.0), Color8(247, 198, 74), false, 2.0)
		var y := 44 + ALTO + 14.0
		var cx := caja.position.x - 20
		var cw := caja.size.x + 40
		draw_string(Juego.fuente, Vector2(cx, y), CartasDB.nombre(id), HORIZONTAL_ALIGNMENT_CENTER, cw, 8,
				Color8(247, 236, 210))
		draw_string(Juego.fuente, Vector2(cx, y + 9), Idioma.t(CartasDB.NOMBRE_RAREZA[carta.rareza]),
				HORIZONTAL_ALIGNMENT_CENTER, cw, 8, Color8(168, 154, 142))
		draw_multiline_string(Juego.fuente, Vector2(cx, y + 22), CartasDB.descripcion(id), HORIZONTAL_ALIGNMENT_CENTER,
				cw, 8, 5,
				Color8(247, 236, 210))
	var saltar := _caja_saltar()
	Portada.boton(self, saltar, Idioma.t("SALTAR"), true, _sobre == SALTAR)


## Rayos que giran detrás de la carta: ninguno en las comunes, azules en las raras y dorados en las
## legendarias. De un vistazo se sabe lo que te han puesto delante.
func _dibujar_brillo(caja: Rect2, rareza: int, senalada: bool) -> void:
	if rareza <= 0:
		return
	var color := Color8(247, 198, 74) if rareza >= 2 else Color8(111, 195, 232)
	var t := Time.get_ticks_msec() / 1000.0
	var c := caja.get_center()
	var largo := (74.0 if rareza >= 2 else 62.0) + 3.0 * sin(t * 3.0) + (6.0 if senalada else 0.0)
	var rayos := 10
	for k in rayos:
		var a := t * 0.35 + TAU * k / rayos
		draw_colored_polygon(PackedVector2Array([c, c + Vector2.from_angle(a) * largo,
			c + Vector2.from_angle(a + TAU / rayos * 0.5) * largo]), Color(color, 0.17 if rareza >= 2 else 0.11))


## Esta carta, con las que ya llevas, forma una mano secreta: un halo que late y su nombre (o "¿?" si
## aún no la has descubierto: que apetezca probarla).
func _dibujar_completa(mano: String, caja: Rect2) -> void:
	var color := Color.html(ManosDB.MANOS[mano].color)
	var pulso := 0.5 + 0.5 * sin(Time.get_ticks_msec() / 160.0)
	for k in 3:
		draw_rect(caja.grow(2.0 + k * 3.0 + pulso * 2.0), Color(color, 0.32 - k * 0.09))
	var texto := ManosDB.nombre(mano).to_upper() if ManosDB.conocida(mano) else Idioma.t("¿MANO SECRETA?")
	draw_string(Juego.fuente, Vector2(caja.position.x - 30, 246), texto, HORIZONTAL_ALIGNMENT_CENTER,
			caja.size.x + 60, 8, color)
