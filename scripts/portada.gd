class_name Portada
extends RefCounted
## El fondo del menú: el casino de noche con todo encendido. La imagen fija la hace
## tools/generar_pisos.py; aquí se pinta lo que vive: los focos del cielo, la marquesina de bombillas,
## los neones de la fachada, los coches y la lluvia. El menú le presta el lienzo.

const TELON: Texture2D = preload("res://assets/pantallas/telon.png")
const ORO_BOTON := Color8(247, 198, 74)
const COLOR_ORO := Color8(247, 198, 74)
const MARQUESINA := Rect2(112, 50, 416, 60)
const NEONES := [Color8(232, 110, 200), Color8(111, 195, 232), Color8(247, 198, 74), Color8(108, 207, 148)]

var _fondo: Texture2D = load("res://assets/pisos/portada.png")
var _t := 0.0
var _gotas: Array = []


## El telón de las pantallas del menú: el mismo fondo para todas.
static func telon(l: CanvasItem) -> void:
	l.draw_texture(TELON, Vector2.ZERO)


## Una caja oscura con las esquinas cortadas, para leer encima de un decorado.
static func caja(l: CanvasItem, r: Rect2, color := Color(0.05, 0.03, 0.08, 0.72)) -> void:
	l.draw_rect(Rect2(r.position + Vector2(2, 0), Vector2(r.size.x - 4, r.size.y)), color)
	l.draw_rect(Rect2(r.position + Vector2(0, 2), Vector2(2, r.size.y - 4)), color)
	l.draw_rect(Rect2(r.end.x - 2, r.position.y + 2, 2, r.size.y - 4), color)


## El botón de las pantallas de juego: con cuerpo, y dorado cuando lo señalas.
static func boton(l: CanvasItem, r: Rect2, texto: String, activo := true, encima := false, marcado := false) -> void:
	caja(l, Rect2(r.position + Vector2(0, 2), r.size).grow(1.0), Color8(20, 16, 30))
	caja(l, r, ORO_BOTON if encima or marcado else (Color8(92, 66, 128) if activo else Color8(52, 44, 62)))
	var dentro := r.grow(-1.0)
	caja(l, dentro, Color8(143, 35, 64) if encima else (Color8(110, 74, 30) if marcado
			else (Color8(53, 37, 80) if activo else Color8(34, 28, 42))))
	l.draw_rect(Rect2(dentro.position + Vector2(3, 1), Vector2(dentro.size.x - 6, 1)),
			Color(1, 1, 1, 0.16 if activo else 0.05))
	l.draw_string(Juego.fuente, Vector2(r.position.x, roundf(r.get_center().y + 4.0)), texto,
			HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 8, Color8(247, 236, 210) if activo else Color8(120, 110, 120))


func _init() -> void:
	for i in 90:
		_gotas.append([Vector2(randf() * 660.0, randf() * 370.0), randf_range(0.7, 1.3)])


func avanzar(delta: float) -> void:
	_t += delta


func pintar(l: CanvasItem) -> void:
	l.draw_texture(_fondo, Vector2.ZERO)
	# Dos focos que barren el cielo desde los tejados.
	for i in 4:
		var origen := Vector2([140.0, 500.0, 250.0, 392.0][i], [126.0, 126.0, 60.0, 60.0][i])
		var a := -PI * 0.5 + sin(_t * (0.35 + i * 0.07) + i * 1.8) * 0.75
		for capa in [[0.10, 0.05], [0.045, 0.07]]:
			l.draw_colored_polygon(PackedVector2Array([origen, origen + Vector2.from_angle(a - capa[0]) * 420.0,
				origen + Vector2.from_angle(a + capa[0]) * 420.0]), Color(1.0, 0.92, 0.75, capa[1]))
	_fachada(l)
	_calle(l)
	for g in _gotas:
		var p := Vector2(fposmod(g[0].x - _t * 60.0 * g[1], 660.0) - 10.0, fposmod(g[0].y + _t * 330.0 * g[1],
				370.0) - 5.0)
		l.draw_line(p, p + Vector2(-1.5, 7.0), Color(0.7, 0.75, 1.0, 0.16), 1.0)


func _fachada(l: CanvasItem) -> void:
	# Tubos de neón que recorren las aristas del edificio.
	for i in 3:
		var caja: Rect2 = [Rect2(112, 128, 416, 172), Rect2(152, 96, 336, 204), Rect2(232, 60, 176, 240)][i]
		var color: Color = NEONES[i]
		var k := 0.75 + 0.25 * sin(_t * 2.0 + i * 2.1)
		if i == 1 and fmod(_t, 7.0) < 0.5 and int(_t * 22.0) % 3 == 0:
			k = 0.15  # un tubo que falla de vez en cuando
		for lado in [caja.position.x, caja.end.x - 1.0]:
			l.draw_rect(Rect2(lado - 2.0, caja.position.y, 5, caja.size.y), Color(color, 0.14 * k))
			l.draw_rect(Rect2(lado, caja.position.y, 1, caja.size.y), Color(color, 0.95 * k))
		l.draw_rect(Rect2(caja.position.x, caja.position.y - 2.0, caja.size.x, 5), Color(color, 0.14 * k))
	# Los cuatro palos, uno tras otro, a los lados del cuerpo central.
	for i in 8:
		var lado := i / 4
		var c := Vector2(192.0 if lado == 0 else 448.0, 142.0 + (i % 4) * 38.0)
		var encendido := int(_t * 2.5) % 4 == i % 4
		_palo(l, c, i % 4, Color(NEONES[i % 4], 1.0 if encendido else 0.28))
		if encendido:
			l.draw_circle(c, 15.0, Color(NEONES[i % 4], 0.12))


static func _palo(l: CanvasItem, c: Vector2, cual: int, color: Color) -> void:
	match cual:
		0:  # diamante
			l.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -9), c + Vector2(7, 0), c + Vector2(0, 9),
				c + Vector2(-7, 0)]), color)
		1:  # trébol
			for d in [Vector2(0, -4), Vector2(-4.5, 2), Vector2(4.5, 2)]:
				l.draw_circle(c + d, 4.0, color)
			l.draw_rect(Rect2(c + Vector2(-1, 2), Vector2(2, 7)), color)
		2:  # corazón
			l.draw_circle(c + Vector2(-3.5, -3), 4.0, color)
			l.draw_circle(c + Vector2(3.5, -3), 4.0, color)
			l.draw_colored_polygon(PackedVector2Array([c + Vector2(-7, -1), c + Vector2(7, -1), c + Vector2(0, 8)]),
					color)
		_:  # picas
			l.draw_circle(c + Vector2(-3.5, 2), 4.0, color)
			l.draw_circle(c + Vector2(3.5, 2), 4.0, color)
			l.draw_colored_polygon(PackedVector2Array([c + Vector2(-7, 0), c + Vector2(0, -9), c + Vector2(7, 0)]),
					color)
			l.draw_rect(Rect2(c + Vector2(-1, 3), Vector2(2, 6)), color)


func _calle(l: CanvasItem) -> void:
	# Coches: faros blancos hacia un lado, pilotos rojos hacia el otro, y su reflejo en el asfalto.
	for i in 6:
		var va := i % 2 == 0
		var x := fposmod(i * 131.0 + _t * (58.0 + i * 9.0) * (1.0 if va else -1.0), 760.0) - 60.0
		var y := 338.0 if va else 318.0
		l.draw_rect(Rect2(x, y - 5, 26, 6), Color8(16, 10, 24))
		l.draw_rect(Rect2(x + 6, y - 9, 13, 4), Color8(16, 10, 24))
		var delante := x + 26.0 if va else x - 2.0
		l.draw_rect(Rect2(delante, y - 4, 2, 2), Color(1.0, 0.95, 0.75))
		l.draw_rect(Rect2(x - 2.0 if va else x + 26.0, y - 4, 2, 2), Color(1.0, 0.25, 0.3))
		var punta := delante + (54.0 if va else -52.0)
		l.draw_colored_polygon(PackedVector2Array([Vector2(delante, y - 3), Vector2(punta, y - 9), Vector2(punta,
				y + 5)]),
				Color(1.0, 0.95, 0.75, 0.09))
		l.draw_rect(Rect2(delante, y + 3, 2, 12), Color(1.0, 0.95, 0.75, 0.16))


## La marquesina del título: placa oscura, dos hileras de bombillas que corren y el halo del neón.
func pintar_marquesina(l: CanvasItem, ancho_titulo: float) -> void:
	var caja := MARQUESINA
	var falta := ancho_titulo + 44.0 - caja.size.x
	if falta > 0.0:
		caja = caja.grow_individual(falta * 0.5, 0, falta * 0.5, 0)
	for i in 4:
		l.draw_rect(caja.grow(4.0 + i * 5.0), Color(1.0, 0.45, 0.6, 0.05))
	l.draw_rect(caja, Color8(20, 10, 28))
	l.draw_rect(caja, Color8(143, 35, 64), false, 5.0)
	var hueco := 9.0
	var n := int(caja.size.x / hueco)
	var paso := int(_t * 9.0)
	for i in n + 1:
		for y in [caja.position.y, caja.end.y]:
			_bombilla(l, Vector2(caja.position.x + i * caja.size.x / n, y), posmod(i - paso, 3) == 0)
	var m := int(caja.size.y / hueco)
	for i in range(1, m):
		for x in [caja.position.x, caja.end.x]:
			_bombilla(l, Vector2(x, caja.position.y + i * caja.size.y / m), posmod(i + paso, 3) == 0)


func _bombilla(l: CanvasItem, p: Vector2, encendida: bool) -> void:
	if encendida:
		l.draw_circle(p, 5.0, Color(1.0, 0.8, 0.35, 0.22))
	l.draw_rect(Rect2(p.floor() - Vector2.ONE, Vector2(3, 3)), Color(1.0, 0.93,
			0.68) if encendida else Color8(122, 72, 40))


## Lo que brilla el título: casi siempre todo, y a ratos un parpadeo de neón viejo.
func brillo() -> float:
	var ciclo := fmod(_t, 9.0)
	if ciclo > 0.7:
		return 1.0
	return 0.45 if int(ciclo * 24.0) % 4 == 0 else 1.0
