class_name CambioCarta
extends Control
## La fila está llena y llega una carta: encima de la sala, la que entra y la que saldría, para que se
## vea que el juego espera a que elijas. La carta se señala en la fila (BarraCartas); aquí solo se
## pinta y se cancela.

signal cancelada

const COLOR_ORO := Color8(247, 198, 74)
const COLOR_CREMA := Color8(247, 236, 210)
const COLOR_GRIS := Color8(168, 154, 142)
const COLOR_VERDE := Color8(108, 207, 148)
const COLOR_ROJO := Color8(232, 90, 90)
const SALE := Rect2(188, 62, 64, 88)
const ENTRA := Rect2(388, 62, 64, 88)
const CAJA_CANCELAR := Rect2(270, 266, 100, 18)

var barras: Array = []  # las dos filas: se mira cuál espera
var aviso: Label  # el de la sala, que queda debajo: por qué no se puede cambiar esa
var _barra: BarraCartas
var _texturas := {}
var _raton := Vector2(-1, -1)
var _t := 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	size = Vector2(640, 304)
	visible = false


func _process(delta: float) -> void:
	_barra = null
	for b in barras:
		if b.modo_sustituir and b.carta_nueva != "":
			_barra = b
	visible = _barra != null
	if not visible:
		return
	_t += delta
	# Se cargan aquí y no al pintar: una textura cargada durante _draw sale en blanco.
	for id in [_barra.carta_nueva, _barra.carta_senalada()]:
		if id != "" and not _texturas.has(id):
			_texturas[id] = CartasDB.textura_grande(id)
	queue_redraw()


func _gui_input(evento: InputEvent) -> void:
	if evento is InputEventMouseMotion:
		_raton = evento.position
	elif evento is InputEventMouseButton and evento.pressed:
		accept_event()
		if evento.button_index == MOUSE_BUTTON_RIGHT or CAJA_CANCELAR.has_point(evento.position):
			cancelada.emit()


func _draw() -> void:
	if _barra == null:
		return
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.06, 0.05, 0.1, 0.86))
	draw_string(Juego.fuente_grande, Vector2(0, 30), Idioma.t("FILA LLENA: ¿CUÁL CAMBIAS?"),
			HORIZONTAL_ALIGNMENT_CENTER, 640, 16, COLOR_ORO)
	var sale := _barra.carta_senalada()
	_dibujar_carta(ENTRA, _barra.carta_nueva, Idioma.t("ENTRA"), COLOR_VERDE)
	_dibujar_carta(SALE, sale, Idioma.t("SALE"), COLOR_ROJO)
	# La flecha, de la que sale a la que entra.
	var y := ENTRA.get_center().y
	draw_colored_polygon(PackedVector2Array([Vector2(312, y - 9), Vector2(328, y), Vector2(312, y + 9)]), COLOR_ORO)
	if sale == "" and (aviso == null or aviso.text == ""):
		var baja := roundf(absf(sin(_t * 4.0)) * 4.0)
		draw_string(Juego.fuente, Vector2(0, 236), Idioma.t("SEÑALA EN TU FILA LA CARTA QUE QUITAS"),
				HORIZONTAL_ALIGNMENT_CENTER, 640, 8, COLOR_CREMA)
		draw_colored_polygon(PackedVector2Array([Vector2(314, 243 + baja), Vector2(326, 243 + baja), Vector2(320,
				251 + baja)]), COLOR_ORO)
	elif sale != "":
		_dibujar_dano(236)
	if aviso != null and aviso.text != "":
		draw_string(Juego.fuente, Vector2(0, 256), aviso.text, HORIZONTAL_ALIGNMENT_CENTER, 640, 8, COLOR_ROJO)
	Portada.boton(self, CAJA_CANCELAR, Idioma.t("CANCELAR"), true, CAJA_CANCELAR.has_point(_raton))
	if not Juego.tactil:
		var pie := Idioma.t("<  > Y %s: CAMBIAR.  %s: CANCELAR.") % ([Mando.nombre("aceptar"), Mando.nombre("volver")]
				if Mando.activo else [Idioma.t("INTRO"), "ESC"])
		draw_string(Juego.fuente, Vector2(0, 299), pie, HORIZONTAL_ALIGNMENT_CENTER, 640, 8, COLOR_GRIS)


func _dibujar_carta(caja: Rect2, id: String, rotulo: String, color: Color) -> void:
	draw_string(Juego.fuente, Vector2(caja.position.x - 40, caja.position.y - 7), rotulo, HORIZONTAL_ALIGNMENT_CENTER,
			caja.size.x + 80, 8, color)
	if id == "" or not _texturas.has(id):
		draw_rect(caja, Color8(42, 31, 61, 160))
		draw_rect(caja, Color8(74, 52, 102), false, 1.0)
		draw_string(Juego.fuente_grande, Vector2(caja.position.x, caja.get_center().y + 6), "?",
				HORIZONTAL_ALIGNMENT_CENTER, caja.size.x, 16, COLOR_GRIS)
		return
	draw_texture_rect(_texturas[id], caja, false)
	draw_string(Juego.fuente, Vector2(caja.position.x - 44, caja.end.y + 14), CartasDB.nombre(id),
			HORIZONTAL_ALIGNMENT_CENTER, caja.size.x + 88, 8, COLOR_CREMA)
	draw_multiline_string(Juego.fuente, Vector2(caja.position.x - 44, caja.end.y + 27), CartasDB.descripcion(id),
			HORIZONTAL_ALIGNMENT_CENTER, caja.size.x + 88, 8, 4, COLOR_GRIS)


func _dibujar_dano(y: float) -> void:
	var dano := _barra.dano_al_cambiar()
	var color := COLOR_VERDE if dano.y > dano.x else (COLOR_GRIS if dano.y == dano.x else COLOR_ROJO)
	var texto := "%s %d" % [Idioma.t("DAÑO"), dano.x]
	var a := Juego.fuente.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 8).x
	var b := Juego.fuente.get_string_size(str(dano.y), HORIZONTAL_ALIGNMENT_LEFT, -1, 8).x
	var x := roundf(320.0 - (a + b + 16.0) * 0.5)
	draw_string(Juego.fuente, Vector2(x, y), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, COLOR_CREMA)
	draw_colored_polygon(PackedVector2Array([Vector2(x + a + 5, y - 7), Vector2(x + a + 11, y - 3.5), Vector2(x + a + 5,
			y)]), color)
	draw_string(Juego.fuente, Vector2(x + a + 16, y), str(dano.y), HORIZONTAL_ALIGNMENT_LEFT, -1, 8, color)
