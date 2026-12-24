class_name Decorado
extends Node2D
## Lo que se mueve en el decorado de cada piso: las máquinas del salón, los peces y el agua del
## acuario, las luciérnagas del invernadero, los destellos de la cámara del oro y la lava del sótano.
## Solo es aspecto. Lo crea la sala, debajo de las mesas y de todo lo que se pelea.
## No nombra a Juego (ver sala.gd).

const PISOS := 5
const ANCHO := 640.0
const SUELO := Rect2(16, 32, 608, 256)
const MAQUINAS := [68, 100, 164, 196, 228, 396, 428, 460, 524, 556]
const COLOR_PECES := [Color8(240, 129, 60), Color8(247, 198, 74), Color8(214, 61, 79), Color8(232, 160, 190),
	Color8(143, 216, 255)]
const LUCES_MAQUINA := [Color8(247, 198, 74), Color8(111, 195, 232), Color8(232, 110, 200), Color8(108, 207, 148)]

var piso := 1
var con_suelo := true  # el agua y la lava, solo donde se ve el suelo del piso
var puerta_arriba := false
var tranquilo := false  # sin sacudida o con ella suave (accesibilidad): todo va despacio

var tendero := Vector2.ZERO  # en la tienda, dónde está quien despacha

var _t := 0.0
var _cosas: Array = []  # partículas: {"p", "v", "f"}
var _causticas: Texture2D
var _lava: Texture2D
var _pez: Texture2D
var _tendero: Texture2D


func _ready() -> void:
	_causticas = load("res://assets/pisos/causticas.png")
	_lava = load("res://assets/pisos/5_lava.png")
	_pez = load("res://assets/pisos/pez.png")
	_tendero = load("res://assets/encuentros/tendero.png")
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED


func preparar(nuevo: int, suelo: bool, arriba: bool) -> void:
	piso = nuevo
	con_suelo = suelo
	puerta_arriba = arriba
	_cosas.clear()
	var cuantas: int = [16, 26, 24, 26, 34][piso - 1]
	for i in cuantas:
		_cosas.append({"p": Vector2(randf_range(20.0, 620.0), randf_range(36.0, 284.0)), "f": randf() * TAU,
			"v": randf_range(0.6, 1.4)})
	queue_redraw()


func _process(delta: float) -> void:
	_t += delta * (0.3 if tranquilo else 1.0)
	queue_redraw()


func _draw() -> void:
	match piso:
		1: _salon()
		2: _acuario()
		3: _invernadero()
		4: _oro()
		5: _sotano()
	if tendero != Vector2.ZERO:
		var ciclo := fmod(_t, 3.6)  # respira y, de vez en cuando, parpadea
		var cuadro := 3 if ciclo > 3.45 else (1 if fmod(_t, 1.2) > 0.6 else 0)
		draw_texture_rect_region(_tendero, Rect2(tendero - Vector2(48, 30), Vector2(96, 60)),
				Rect2(cuadro * 96, 0, 96, 60))


## ¿Está eso delante del hueco de la puerta de arriba?
func _en_puerta(x: float, margen := 0.0) -> bool:
	return puerta_arriba and x > 300.0 - margen and x < 340.0


func _salon() -> void:
	# Las máquinas de la pared: rodillos que giran, el rótulo que cambia y la bombilla de arriba.
	for i in MAQUINAS.size():
		var x: float = MAQUINAS[i]
		var gira := fmod(_t * 0.6 + i * 0.37, 2.0) < 1.2
		for r in 3:
			var paso := int(_t * 14.0 + r * 3 + i) if gira else i * 7 + r * int(fmod(_t * 0.6 + i * 0.37, 100.0) / 2.0)
			var color: Color = LUCES_MAQUINA[posmod(paso, 4)]
			draw_rect(Rect2(x + 4 + r * 4, 14 + (posmod(paso, 3) if gira else 1), 3, 2), color.darkened(0.15))
		var k := 0.5 + 0.5 * sin(_t * 5.0 + i * 1.7)
		draw_rect(Rect2(x + 2, 6, 16, 5), Color(LUCES_MAQUINA[(i + int(_t * 0.7)) % 4], 0.35 + 0.4 * k))
		draw_rect(Rect2(x + 4, 32, 14, 3), Color(LUCES_MAQUINA[(i + int(_t * 0.7)) % 4], 0.10 + 0.10 * k))
	_bombillas(Color8(247, 198, 74))
	# Humo de puro que cruza la sala, muy bajo.
	for c in _cosas:
		var x := fmod(c.p.x + _t * 7.0 * c.v, 700.0) - 30.0
		var y: float = c.p.y + sin(_t * 0.5 + c.f) * 10.0
		draw_circle(Vector2(x, y).floor(), 13.0 + 4.0 * sin(c.f), Color(0.8, 0.7, 0.9, 0.018))


## Una tira de bombillas que corren por el canto de los muros.
func _bombillas(color: Color) -> void:
	for i in 80:
		var encendida := posmod(i - int(_t * 6.0), 4) == 0
		draw_rect(Rect2(4 + i * 8, 1, 2, 2), color if encendida else color.darkened(0.6))
		if i < 38:
			for x in [1.0, 637.0]:
				draw_rect(Rect2(x, 6 + i * 8, 2, 2), color if encendida else color.darkened(0.6))


func _acuario() -> void:
	# Los peces de las peceras: van y vienen, y pasan por detrás de los marcos.
	for i in 22:
		var vel := 9.0 + fmod(i * 7.3, 14.0)
		var hacia := 1.0 if i % 2 == 0 else -1.0
		var x := fposmod(i * 97.0 + _t * vel * hacia, 640.0) - 8.0
		var y := 8.0 + fmod(i * 5.7, 13.0) + sin(_t * 1.3 + i) * 1.5
		if x < 16.0 or x > 610.0 or fposmod(x + 6.0 - 16.0, 76.0) < 9.0 or _en_puerta(x, 12.0):
			continue
		draw_set_transform(Vector2(x + 6.0, y).floor(), 0.0, Vector2(hacia, 1.0))
		draw_texture_rect_region(_pez, Rect2(-7, -4, 14, 8), Rect2(14 * (int(_t * 6.0 + i) % 2), 0, 14, 8),
				COLOR_PECES[i % COLOR_PECES.size()])
	draw_set_transform(Vector2.ZERO)
	if con_suelo:
		# La luz del agua: dos redes que se cruzan. Es lo que hace que la sala parezca sumergida.
		var tam := SUELO.size
		draw_texture_rect_region(_causticas, SUELO, Rect2(Vector2(_t * 7.0, _t * 4.0), tam), Color(0.45, 0.9,
				1.0, 0.085))
		draw_texture_rect_region(_causticas, SUELO, Rect2(Vector2(-_t * 5.0 + 60.0, _t * 6.0), tam * 0.8),
				Color(0.5, 0.95, 1.0, 0.065))
	for c in _cosas:
		var y := 288.0 - fposmod(288.0 - c.p.y + _t * 16.0 * c.v, 256.0)
		var x: float = c.p.x + sin(_t * 1.5 + c.f) * 5.0
		draw_arc(Vector2(x, y).floor(), 2.0 if c.v > 1.0 else 1.0, 0.0, TAU, 8, Color(0.7, 0.95, 1.0, 0.28), 1.0)


func _invernadero() -> void:
	if con_suelo:
		for i in 4:  # la luna entra por la cristalera en franjas
			var x := 60.0 + i * 160.0 + sin(_t * 0.15) * 12.0
			draw_colored_polygon(PackedVector2Array([Vector2(x, 32), Vector2(x + 34, 32), Vector2(x - 46, 288),
				Vector2(x - 110, 288)]), Color(0.75, 1.0, 0.85, 0.035))
	for i in _cosas.size():
		var c: Dictionary = _cosas[i]
		if i % 3 == 0:  # una hoja que cae
			var y := 32.0 + fposmod(c.p.y + _t * 11.0 * c.v, 256.0)
			var x: float = c.p.x + sin(_t * 1.1 + c.f) * 14.0
			draw_rect(Rect2(Vector2(x, y).floor(), Vector2(3, 1) if sin(_t * 3.0 + c.f) > 0.0 else Vector2(2, 2)),
					Color(0.42, 0.62, 0.3, 0.5))
			continue
		var brillo := pow(maxf(sin(_t * 1.6 * c.v + c.f), 0.0), 2.0)  # una luciérnaga
		var p: Vector2 = c.p + Vector2(sin(_t * 0.5 * c.v + c.f) * 26.0, cos(_t * 0.7 * c.v + c.f * 2.0) * 16.0)
		draw_circle(p, 5.0, Color(0.75, 1.0, 0.4, 0.10 * brillo))
		draw_rect(Rect2(p.floor(), Vector2(1, 1)), Color(0.9, 1.0, 0.6, 0.25 + 0.7 * brillo))


func _oro() -> void:
	_bombillas(Color8(255, 240, 176))
	if con_suelo:
		# Un reflejo que barre el suelo de lado a lado, como en una moneda recién acuñada.
		var x := fposmod(_t * 90.0, 1100.0) - 160.0
		for franja in [[0.0, 46.0, 0.05], [60.0, 14.0, 0.07]]:
			var a := x + float(franja[0])
			var izq := clampf(a, 16.0, 624.0)
			var der := clampf(a + float(franja[1]), 16.0, 624.0)
			if der > izq:
				draw_colored_polygon(PackedVector2Array([Vector2(izq, 32), Vector2(der, 32),
					Vector2(clampf(der - 70.0, 16.0, 624.0), 288), Vector2(clampf(izq - 70.0, 16.0, 624.0) - 0.5,
							288)]),
					Color(1.0, 0.9, 0.55, franja[2]))
	for c in _cosas:
		var k := pow(maxf(sin(_t * 1.4 * c.v + c.f), 0.0), 12.0)
		if k < 0.05:
			continue
		var p: Vector2 = c.p.floor() if c.f < 4.0 else Vector2(c.p.x, 12.0 + c.v * 10.0).floor()
		var r := roundf(3.0 * k)
		draw_rect(Rect2(p - Vector2(r, 0), Vector2(r * 2.0 + 1.0, 1)), Color(1.0, 0.95, 0.7, 0.75 * k))
		draw_rect(Rect2(p - Vector2(0, r), Vector2(1, r * 2.0 + 1.0)), Color(1.0, 0.95, 0.7, 0.75 * k))


func _sotano() -> void:
	if con_suelo:
		# La lava respira por las grietas, y una ola de calor la recorre de abajo arriba.
		var late := 0.5 + 0.5 * sin(_t * 1.6)
		draw_texture(_lava, SUELO.position, Color(1.0, 1.0, 1.0, 0.16 + 0.22 * late))
		var y := 256.0 - fposmod(_t * 70.0, 420.0)
		var franja := Rect2(0, y, 608, 60).intersection(Rect2(0, 0, 608, 256))
		if franja.size.y > 1.0:
			draw_texture_rect_region(_lava, Rect2(franja.position + SUELO.position, franja.size), franja,
					Color(1.0, 0.8, 0.4, 0.32))
	for i in 76:  # las llamas de detrás de las rejas
		var x := 18.0 + i * 8.0
		if _en_puerta(x):
			continue
		var alto := 5.0 + 5.0 * absf(sin(_t * 5.0 + i * 1.9)) + 3.0 * sin(_t * 9.0 + i * 4.1)
		draw_rect(Rect2(x, 30.0 - alto, 3, alto), Color(0.97, 0.55, 0.2, 0.4))
		draw_rect(Rect2(x + 1.0, 30.0 - alto * 0.6, 2, alto * 0.6), Color(1.0, 0.85, 0.45, 0.5))
	for c in _cosas:  # pavesas
		var sube := fposmod(288.0 - c.p.y + _t * 26.0 * c.v, 256.0)
		var x: float = c.p.x + sin(_t * 1.8 + c.f) * 9.0
		draw_rect(Rect2(Vector2(x, 288.0 - sube).floor(), Vector2(1, 1) if c.v < 1.1 else Vector2(2, 1)),
				Color(1.0, 0.55, 0.2, 0.6 * (1.0 - sube / 256.0)))
