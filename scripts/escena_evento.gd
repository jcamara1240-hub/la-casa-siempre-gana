class_name EscenaEvento
extends Control
## Lo que se ve en los encuentros (los trileros, la caja fuerte, el prestamista...): el sitio, quién te
## atiende, los cubiletes, la moneda, las puertas que se abren y lo que te llevas. Mira los datos de
## PanelEvento y los pinta; no decide nada. Por eso en pareja, en el ordenador del invitado, se mueve
## igual: allí solo llegan los datos.

const CARPETA := "res://assets/encuentros/"
const CREMA := Color8(247, 236, 210)
const ORO := Color8(247, 198, 74)
const ROJO := Color8(214, 61, 79)
const NEGRO := Color8(20, 16, 30)
const MENTA := Color8(111, 208, 140)
const GRIS := Color8(120, 110, 120)
const MORADO := Color8(180, 140, 220)
const X_TEXTO := 322.0  # de aquí a la derecha, el texto y los botones
const ANCHO_TEXTO := 306.0
const CENTRO := Vector2(475, 150)  # lo que se juega o lo que te dan
const CARTERA := Vector2(18, 15)  # donde se ve lo que llevas: allí van y de allí salen las monedas
const LETRAS_SEG := 90.0
const CONFETI := [ORO, ROJO, MENTA, CREMA, MORADO]

var p: PanelEvento

var _t := 0.0
var _entrada := 0.0  # de 0 a 1: el personaje entra y el resto aparece
var _tipo := ""
var _fondo: Texture2D
var _busto: Texture2D
var _cuadros := 10
var _gesto := 0.0  # por qué fotograma va el personaje, de 0 a 1
var _gesto_visto := 0
var _gesto_t := 99.0
var _texto := ""
var _lineas: PackedStringArray = []
var _letras := 0.0
var _fase := -1
var _oro := 0
var _vida := 0
var _vida_max := 0
var _premio_t := 0.0
var _hubo_premio := false
var _sacude := 0.0
var _destello := Color.TRANSPARENT
var _subida := [0.0, 0.0, 0.0]  # cuánto está levantado cada cubilete
var _alto := [0.0, 0.0, 0.0, 0.0]  # cuánto se levanta lo que señalas
var _vuelos: Array = []  # monedas y corazones que van de un sitio a otro
var _trozos: Array = []  # confeti y humo

var _moneda: Texture2D = load("res://assets/objetos/moneda.png")
var _corazon: Texture2D = load("res://assets/objetos/corazon.png")
var _dorso: Texture2D = load("res://assets/objetos/carta_suelo.png")
var _simbolos: Texture2D = load("res://assets/objetos/simbolos_grandes.png")
var _ordago: Texture2D = load("res://assets/objetos/tienda_ordago.png")
var _grande: Texture2D = load(CARPETA + "moneda_grande.png")
var _tumbada: Texture2D = load(CARPETA + "moneda_mesa.png")
var _cubilete: Texture2D = load(CARPETA + "cubilete.png")
var _caja: Texture2D = load(CARPETA + "caja_fuerte.png")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	size = Vector2(640, 304)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## Al abrirse el panel: se carga el sitio y quien atiende.
func _empezar() -> void:
	_tipo = p._tipo
	_fondo = load(CARPETA + "fondo_%s.png" % _tipo)
	_cuadros = 10
	match _tipo:
		"caja_fuerte", "tablon":
			_busto = null
		"fantasma":
			var pj: String = Progreso.ultimo_personaje if Progreso.ultimo_personaje != "" else "tahur"
			_busto = load("res://assets/retratos/pj_%s.png" % pj)
			_cuadros = 5
		_:
			_busto = load(CARPETA + "busto_%s.png" % _tipo)
	_t = 0.0
	_entrada = 0.0
	_gesto = 0.0
	_gesto_t = 99.0
	_gesto_visto = p._gesto
	_texto = ""
	_fase = p._fase
	_hubo_premio = false
	_sacude = 0.0
	_destello = Color.TRANSPARENT
	_subida = [0.0, 0.0, 0.0]
	_vuelos.clear()
	_trozos.clear()
	_oro = Juego.oro_de()
	_vida = Juego.vida_titular()
	_vida_max = Juego.vida_max_titular()


func _process(delta: float) -> void:
	if not p.visible:
		_tipo = ""
		return
	if p._tipo == "":
		return
	if _tipo != p._tipo:
		_empezar()
	for id in p._cartas:  # en el invitado online llegan ya puestas
		CartasDB.textura_grande(String(id))
	if p._premio.get("clase", "") == "carta":
		CartasDB.textura_grande(String(p._premio.id))
	elif p._premio.get("clase", "") == "objeto":
		ObjetosDB.ilustracion(String(p._premio.id), "grandes")
	queue_redraw()
	_t += delta
	_entrada = minf(_entrada + delta / 0.35, 1.0)
	_sacude = maxf(_sacude - delta * 14.0, 0.0)
	_destello.a = maxf(_destello.a - delta * 1.8, 0.0)
	if _texto != p._texto:
		_texto = p._texto
		_lineas = partir(_texto, _ancho_texto())
		_letras = 0.0
	_letras += delta * LETRAS_SEG
	_mirar_cambios()
	_mover_gesto(delta)
	for i in 3:
		var arriba: bool = i == p._revelar or (p._fase == PanelEvento.Fase.RESULTADO and i == p._bola)
		_subida[i] = move_toward(_subida[i], 1.0 if arriba else 0.0, delta * 6.0)
	for i in 4:
		_alto[i] = move_toward(_alto[i], 1.0 if i == p._sobre else 0.0, delta * 8.0)
	_mover_trozos(delta)


## Lo que ha pasado desde el fotograma anterior: de ahí salen las monedas, el confeti y las sacudidas.
func _mirar_cambios() -> void:
	var fase: int = p._fase
	if fase != _fase:
		var antes := _fase
		_fase = fase
		if _tipo == "trileros" and fase == PanelEvento.Fase.RESULTADO:
			_celebrar(CENTRO) if p._revelar == p._bola else _golpe()
		if _tipo == "doble_nada" and antes == PanelEvento.Fase.LANZANDO:
			_celebrar(CENTRO) if p._pote > 0 else _golpe()
	if not p._premio.is_empty() and not _hubo_premio:
		_premio_t = 0.0
		_golpe() if p._premio.clase == "trampa" else _celebrar(_sitio_premio())
	_hubo_premio = not p._premio.is_empty()
	_premio_t += get_process_delta_time()
	var oro: int = Juego.oro_de()
	if oro != _oro:
		_volar(_moneda, 4, mini(absi(oro - _oro), 14), oro > _oro)
		_oro = oro
	var vida: int = Juego.vida_titular()
	if vida != _vida:
		_volar(_corazon, 3, clampi(absi(vida - _vida), 1, 4), vida > _vida)
		_vida = vida
	if Juego.vida_max_titular() < _vida_max:
		_volar(_corazon, 3, 1, false)
	_vida_max = Juego.vida_max_titular()


func _mover_gesto(delta: float) -> void:
	if _gesto_visto != p._gesto:
		_gesto_visto = p._gesto
		_gesto_t = 0.0
	_gesto_t += delta
	var meta := _gesto_t < 2.2
	match _tipo:
		"trileros": meta = p._fase in [PanelEvento.Fase.ENSENAR, PanelEvento.Fase.RESULTADO]
		"doble_nada": meta = p._pote > 0 and p._fase != PanelEvento.Fase.LANZANDO
	_gesto = move_toward(_gesto, 1.0 if meta else 0.0, delta / 0.5)


# ------------------------------------------------------------ monedas, confeti y golpes
func _sitio_premio() -> Vector2:
	return Vector2(160.0 + 160.0 * maxi(p._caja, 0), 126) if _tipo == "caja_fuerte" else CENTRO


func _volar(tex: Texture2D, cuadros: int, cuantas: int, vienen: bool) -> void:
	for i in cuantas:
		var lejos := _sitio_premio() + Vector2(randf_range(-22, 22), randf_range(-16, 16))
		_vuelos.append({"tex": tex, "n": cuadros, "de": lejos if vienen else CARTERA,
			"a": CARTERA if vienen else lejos, "t": -0.04 * i, "alto": randf_range(20, 70)})


func _celebrar(sitio: Vector2) -> void:
	_destello = Color(ORO, 0.22)
	for _i in 34:
		_trozos.append({"p": sitio, "v": Vector2(randf_range(-150, 150), randf_range(-210, -40)),
			"t": randf_range(0.7, 1.3),
			"c": CONFETI.pick_random(), "r": randf_range(1.5, 3.0), "g": 330.0})


func _golpe() -> void:
	_sacude = 6.0 if Juego.sacudida and not Juego.sacudida_suave else 1.5
	_destello = Color(ROJO, 0.4)
	for _i in 18:
		_trozos.append({"p": _sitio_premio(), "v": Vector2.from_angle(randf() * TAU) * randf_range(20, 90),
			"t": randf_range(0.4, 0.9), "c": Color8(74, 68, 86), "r": randf_range(3.0, 7.0), "g": -40.0})


func _mover_trozos(delta: float) -> void:
	for v in _vuelos:
		v.t += delta / 0.55
	_vuelos = _vuelos.filter(func(v): return v.t < 1.0)
	for q in _trozos:
		q.t -= delta
		q.v.y += q.g * delta
		q.p += q.v * delta
	_trozos = _trozos.filter(func(q): return q.t > 0.0)


# ------------------------------------------------------------ dibujo
func _draw() -> void:
	if _tipo == "" or _fondo == null:
		return
	draw_set_transform(Vector2(randf_range(-1, 1), randf_range(-1, 1)) * _sacude)
	draw_texture(_fondo, Vector2.ZERO)
	_dibujar_busto()
	match _tipo:
		"trileros": _dibujar_trileros()
		"doble_nada": _dibujar_doble()
		"caja_fuerte": _dibujar_cajas()
		"tablon": _dibujar_tablon()
	_dibujar_cartas()
	_dibujar_titulo()
	_dibujar_texto()
	if not p._premio.is_empty() and p._premio.get("clase", "") != "":
		_dibujar_premio()
	if _tipo != "tablon":
		for i in p._botones.size():
			_dibujar_boton(i)
	else:
		_dibujar_boton(p._botones.size() - 1)
	_dibujar_cartera()
	_dibujar_trozos()
	draw_set_transform(Vector2.ZERO)
	if _destello.a > 0.0:
		draw_rect(Rect2(0, 0, 640, 304), _destello)
	if _entrada < 1.0:
		draw_rect(Rect2(0, 0, 640, 304), Color(0.03, 0.02, 0.05, 1.0 - _entrada))


func _dibujar_busto() -> void:
	if _busto == null:
		return
	var cuadro := roundi(_gesto * (_cuadros - 1))
	var trozo := Rect2(cuadro % 5 * 320, cuadro / 5 * 300, 320, 300)
	var x := -90.0 * pow(1.0 - _entrada, 3.0)
	var y := 4.0 + roundf(sin(_t * 1.8) * 1.6 + 1.0)
	if _tipo != "fantasma":
		draw_texture_rect_region(_busto, Rect2(x, y, 320, 300), trozo)
		return
	y += sin(_t * 1.1) * 5.0
	for i in 2:  # tu fantasma: se transparenta y deja estela
		var d := Vector2(sin(_t * 1.3 + i * PI) * 9.0, cos(_t * 0.9 + i * PI) * 5.0)
		draw_texture_rect_region(_busto, Rect2(Vector2(x, y) + d, Vector2(320, 300)), trozo,
				Color(0.35, 0.7, 1.0, 0.16))
	draw_texture_rect_region(_busto, Rect2(x, y, 320, 300), trozo, Color(0.55, 0.85, 1.0, 0.62 + 0.1 * sin(_t * 3.0)))


func _centrado() -> bool:
	return _tipo in ["caja_fuerte", "tablon"]


func _ancho_texto() -> float:
	return (420.0 if _centrado() else ANCHO_TEXTO) - 20.0


func _dibujar_titulo() -> void:
	var x := 0.0 if _centrado() else X_TEXTO
	var ancho := 640.0 if _centrado() else ANCHO_TEXTO
	var y := 24.0 - 20.0 * (1.0 - _entrada)
	for d in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1), Vector2(1, 2), Vector2(0, 2)]:
		draw_string(Juego.fuente_grande, Vector2(x, y) + d, p._titulo(), HORIZONTAL_ALIGNMENT_CENTER, ancho, 16, NEGRO)
	draw_string(Juego.fuente_grande, Vector2(x, y), p._titulo(), HORIZONTAL_ALIGNMENT_CENTER, ancho, 16, ORO)


## Lo que te dicen, en un bocadillo que sale del personaje, letra a letra.
func _dibujar_texto() -> void:
	if _lineas.is_empty():
		return
	var ancho := _ancho_texto() + 20.0
	var caja := Rect2(110.0 if _centrado() else X_TEXTO, 34, ancho, _lineas.size() * 11.0 + 10.0)
	_redondeado(caja.grow(2.0), NEGRO)
	if not _centrado():
		var y := caja.position.y + 12.0
		draw_colored_polygon(PackedVector2Array([Vector2(X_TEXTO + 1, y - 7), Vector2(X_TEXTO - 17, y + 7),
			Vector2(X_TEXTO + 1, y + 7)]), NEGRO)
	_redondeado(caja, CREMA)
	if not _centrado():
		var y := caja.position.y + 12.0
		draw_colored_polygon(PackedVector2Array([Vector2(X_TEXTO + 2, y - 4), Vector2(X_TEXTO - 11, y + 5),
			Vector2(X_TEXTO + 2, y + 5)]), CREMA)
	var quedan := int(_letras)
	for i in _lineas.size():
		var linea := _lineas[i]
		var w: float = Juego.fuente.get_string_size(linea, HORIZONTAL_ALIGNMENT_LEFT, -1, 8).x
		draw_string(Juego.fuente, Vector2(roundf(caja.get_center().x - w * 0.5), caja.position.y + 13.0 + i * 11.0),
				linea.left(quedan), HORIZONTAL_ALIGNMENT_LEFT, -1, 8, NEGRO)
		quedan = maxi(quedan - linea.length(), 0)


func _redondeado(r: Rect2, color: Color) -> void:
	draw_rect(Rect2(r.position + Vector2(3, 0), r.size - Vector2(6, 0)), color)
	draw_rect(Rect2(r.position + Vector2(1, 1), r.size - Vector2(2, 2)), color)
	draw_rect(Rect2(r.position + Vector2(0, 3), r.size - Vector2(0, 6)), color)


func _dibujar_boton(i: int) -> void:
	if i < 0 or i >= p._botones.size():
		return
	var caja: Rect2 = p._caja_boton(i)
	var activo: bool = p._botones[i].activo
	var encima: bool = i == p._sobre and activo
	if not _centrado():
		caja.position.x += 60.0 * pow(1.0 - clampf(_entrada * 1.6 - i * 0.12, 0.0, 1.0), 2.0)
	if encima:
		caja.position.y -= 1.0
	_redondeado(Rect2(caja.position + Vector2(0, 2), caja.size).grow(1.0), NEGRO)
	_redondeado(caja, ORO if encima else (Color8(92, 66, 128) if activo else Color8(52, 44, 62)))
	var dentro := caja.grow(-1.0)
	_redondeado(dentro, Color8(143, 35, 64) if encima else (Color8(53, 37, 80) if activo else Color8(34, 28, 42)))
	draw_rect(Rect2(dentro.position + Vector2(3, 1), Vector2(dentro.size.x - 6, 1)),
			Color(1, 1, 1, 0.16 if activo else 0.05))
	if encima:
		for x in [caja.position.x + 8.0, caja.end.x - 8.0]:
			_rombo(Vector2(x, caja.get_center().y), 3.0, ORO)
	draw_string(Juego.fuente, Vector2(caja.position.x, roundf(caja.get_center().y + 4.0)), p._botones[i].texto,
			HORIZONTAL_ALIGNMENT_CENTER, caja.size.x, 8, CREMA if activo else GRIS)


func _rombo(c: Vector2, r: float, color: Color) -> void:
	draw_colored_polygon(PackedVector2Array([c - Vector2(0, r), c + Vector2(r, 0), c + Vector2(0, r),
		c - Vector2(r, 0)]), color)


## Arriba a la izquierda, lo que llevas: aquí es con lo que se paga.
func _dibujar_cartera() -> void:
	var corazones := ceili(_vida_max / 2.0)
	var texto := str(_oro)
	var w: float = Juego.fuente.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 8).x
	_redondeado(Rect2(6, 6, maxf(corazones * 10.0 + 10.0, w + 26.0), 30), Color(0.05, 0.03, 0.08, 0.85))
	draw_texture_rect_region(_moneda, Rect2(12, 11, 8, 8), Rect2(int(_t * 6.0) % 4 * 8, 0, 8, 8))
	draw_string(Juego.fuente, Vector2(24, 19), texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, ORO)
	for i in corazones:
		var cuadro := 0 if _vida >= i * 2 + 2 else (1 if _vida == i * 2 + 1 else 2)
		draw_texture_rect_region(_corazon, Rect2(11 + i * 10, 24, 9, 7), Rect2(cuadro * 9, 0, 9, 7))


func _dibujar_trozos() -> void:
	for q in _trozos:
		var a: float = clampf(q.t * 2.5, 0.0, 1.0)
		if q.g < 0.0:
			draw_circle(q.p, q.r, Color(q.c, a * 0.8))
		else:
			draw_rect(Rect2(q.p, Vector2(q.r, q.r * absf(sin(q.t * 9.0)) + 1.0)), Color(q.c, a))
	for v in _vuelos:
		if v.t < 0.0:
			continue
		var k := smoothstep(0.0, 1.0, v.t)
		var c: Vector2 = v.de.lerp(v.a, k) - Vector2(0, sin(k * PI) * v.alto)
		var lado: Vector2 = Vector2(v.tex.get_width() / float(v.n), v.tex.get_height())
		var cuadro := int(_t * 14.0) % 4 if v.n == 4 else 0
		draw_texture_rect_region(v.tex, Rect2(c - lado, lado * 2.0), Rect2(Vector2(cuadro * lado.x, 0), lado))


# ------------------------------------------------------------ lo que te llevas
func _rayos(c: Vector2, color: Color, radio: float) -> void:
	for i in 10:
		var a := _t * 0.7 + i * TAU / 10.0
		draw_colored_polygon(PackedVector2Array([c, c + Vector2.from_angle(a) * radio,
			c + Vector2.from_angle(a + 0.3) * radio]),
				Color(color, 0.16))


func _dibujar_premio() -> void:
	var sale := clampf(_premio_t / 0.35, 0.0, 1.0)
	var k := 1.0 + 2.7 * pow(sale - 1.0, 3.0) + 1.7 * pow(sale - 1.0, 2.0)  # se pasa un poco y vuelve
	var c := _sitio_premio() + Vector2(0, roundf(sin(_t * 2.4) * 2.0))
	var malo: bool = p._premio.clase == "trampa"
	_rayos(c, ROJO if malo else ORO, 62.0 * k)
	match p._premio.clase:
		"carta":
			_carta(String(p._premio.id), c, 2.0 * k)
		"objeto":
			var tex := ObjetosDB.ilustracion(String(p._premio.id), "grandes")
			var lado := tex.get_size() * k
			draw_texture_rect(tex, Rect2(c - lado * 0.5, lado), false)
		"corazon":
			draw_texture_rect_region(_simbolos, Rect2(c - Vector2(24, 24) * k, Vector2(48, 48) * k),
					Rect2(64, 0, 32, 32))
		"trampa":
			draw_texture_rect_region(_simbolos, Rect2(c - Vector2(24, 24) * k, Vector2(48, 48) * k),
					Rect2(192, 0, 32, 32))
		"oro":
			_moneda_grande(c, int(_t * 7.0) % 8, k)
	if p._premio.has("n"):
		_cifra(c + Vector2(0, 50), "%+d" % int(p._premio.n), ROJO if malo else ORO)


func _cifra(c: Vector2, texto: String, color: Color) -> void:
	for d in [Vector2(1, 1), Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 2)]:
		draw_string(Juego.fuente_grande, c + Vector2(-60, 0) + d, texto, HORIZONTAL_ALIGNMENT_CENTER, 120, 16, NEGRO)
	draw_string(Juego.fuente_grande, c + Vector2(-60, 0), texto, HORIZONTAL_ALIGNMENT_CENTER, 120, 16, color)


func _carta(id: String, c: Vector2, escala: float, tinte := Color.WHITE) -> void:
	var tex := CartasDB.textura_grande(id)
	var lado := tex.get_size() * escala * 0.5  # la escala se da sobre la carta pequeña
	draw_rect(Rect2(c - lado * 0.5 + Vector2(3, 4), lado), Color(0, 0, 0, 0.45))
	draw_texture_rect(tex, Rect2(c - lado * 0.5, lado), false, tinte)


## Las cartas a elegir (el fantasma y el coleccionista): la señalada se levanta y dice qué hace.
func _dibujar_cartas() -> void:
	for i in p._cartas.size():
		var caja: Rect2 = p._caja_carta(i)
		var activo: bool = i < p._botones.size() and p._botones[i].activo
		var c := caja.get_center() - Vector2(0, _alto[i] * 6.0 if activo else 0.0)
		c.y += 40.0 * pow(1.0 - clampf(_entrada * 1.4 - i * 0.13, 0.0, 1.0), 2.0)
		if i == p._sobre and activo:
			_rayos(c, ORO, 58.0)
			draw_rect(Rect2(c - caja.size * 0.5, caja.size).grow(3.0), Color(ORO, 0.6 + 0.4 * sin(_t * 8.0)))
		_carta(String(p._cartas[i]), c, 2.0, Color.WHITE if activo else Color(0.4, 0.38, 0.46))


# ------------------------------------------------------------ los trileros
func _dibujar_trileros() -> void:
	draw_rect(Rect2(332, 164, 286, 34), NEGRO)
	draw_rect(Rect2(334, 166, 282, 22), Color8(47, 138, 107))
	draw_rect(Rect2(334, 166, 282, 2), Color8(111, 208, 140))
	draw_rect(Rect2(334, 188, 282, 8), Color8(125, 70, 48))
	draw_rect(Rect2(334, 188, 282, 2), ORO)
	var hay_moneda: bool = p._revelar != -1 or p._fase == PanelEvento.Fase.RESULTADO
	if hay_moneda:
		draw_texture(_tumbada, Vector2(roundf(p._x_copa(p._bola)) - 16.0, 166))
	var orden := [0, 1, 2]
	if p._fase == PanelEvento.Fase.MEZCLA:  # el que pasa por delante, el último
		orden = [p._a, 3 - p._a - p._b, p._b]
	for i in orden:
		_dibujar_cubilete(i)


func _dibujar_cubilete(i: int) -> void:
	var x := roundf(p._x_copa(i))
	var arco: float = p._y_arco(i)
	var senalado: bool = (p._fase == PanelEvento.Fase.ELEGIR
			and (p._caja_copa(i).has_point(get_local_mouse_position()) or int(p._copas[i]) == p._copa_mando))
	var y := 126.0 + arco - smoothstep(0.0, 1.0, _subida[i]) * 30.0 - (3.0 if senalado else 0.0)
	draw_set_transform(Vector2(x, 178 + arco * 0.5), 0.0, Vector2(1.0, 0.3))
	draw_circle(Vector2.ZERO, 23.0, Color(0, 0, 0, 0.35))
	draw_set_transform(Vector2.ZERO)
	if arco != 0.0:  # la estela
		var lado := signf(p._copas[p._b] - p._copas[p._a]) * (1.0 if i == p._a else -1.0)
		for k in 2:
			draw_texture(_cubilete, Vector2(x - 24.0 - lado * (k + 1) * 9.0, y), Color(1, 1, 1, 0.22 - k * 0.09))
	if senalado:
		draw_texture_rect(_cubilete, Rect2(x - 26.0, y - 2.0, 52, 58), false, ORO)
	draw_texture(_cubilete, Vector2(x - 24.0, y), Color(1.2, 1.2, 1.2) if senalado else Color.WHITE)


# ------------------------------------------------------------ doble o nada
func _moneda_grande(c: Vector2, cuadro: int, escala := 1.0) -> void:
	draw_texture_rect_region(_grande, Rect2(c - Vector2(36, 36) * escala, Vector2(72, 72) * escala),
			Rect2(cuadro * 72, 0, 72, 72))


func _dibujar_doble() -> void:
	# Lo que hay en juego, amontonado
	if p._pote > 0:
		var cuantas := clampi(ceili(p._pote / 5.0), 1, 36)
		for i in cuantas:
			draw_texture(_tumbada, Vector2(334.0 + i % 3 * 24.0, 182.0 - i / 3 * 6.0 + (i % 3) % 2 * 5.0))
		_cifra(Vector2(374, 176.0 - (cuantas - 1) / 3 * 6.0), str(p._pote), ORO)
	# Cuántas veces has doblado
	for i in PanelEvento.MAX_DOBLES:
		var caja := Rect2(574, 184 - i * 21, 44, 17)
		var dado: bool = i < p._dobles
		_redondeado(caja.grow(1.0), NEGRO)
		_redondeado(caja, (ORO if dado else Color8(74, 28, 58)))
		draw_string(Juego.fuente, Vector2(caja.position.x, caja.position.y + 12.0), "X%d" % (2 << i),
				HORIZONTAL_ALIGNMENT_CENTER, caja.size.x, 8, NEGRO if dado else Color8(170, 110, 140))
	var c := CENTRO + Vector2(16, 8)
	var cuadro := 0
	var alto := 0.0
	if p._fase == PanelEvento.Fase.LANZANDO:
		var k := 1.0 - clampf(p._reloj / PanelEvento.TIEMPO_MONEDA, 0.0, 1.0)
		alto = sin(k * PI)
		cuadro = int(k * 40.0) % 8
	elif p._fase == PanelEvento.Fase.FIN and p._pote == 0 and not p._contento:
		cuadro = 4
	draw_set_transform(Vector2(c.x, 194), 0.0, Vector2(1.0, 0.22))
	draw_circle(Vector2.ZERO, 32.0 - alto * 14.0, Color(0, 0, 0, 0.4))
	draw_set_transform(Vector2.ZERO)
	_moneda_grande(c - Vector2(0, alto * 74.0), cuadro)


# ------------------------------------------------------------ la caja fuerte
func _dibujar_cajas() -> void:
	for i in 3:
		var sitio: Vector2 = p._caja_grande(i).position
		var cuadro := 0
		var tinte := Color.WHITE
		var encima: bool = i == p._sobre and p._caja < 0 and p._fase == PanelEvento.Fase.MENU
		if p._caja >= 0 and i != p._caja:
			tinte = Color(0.42, 0.4, 0.5)
		elif p._caja == i and p._fase == PanelEvento.Fase.ABRIENDO:
			var k := 1.0 - clampf(p._reloj / PanelEvento.TIEMPO_CAJA, 0.0, 1.0)
			cuadro = int(k * 16.0) % 3 if k < 0.72 else (3 if k < 0.88 else 4)
			if k < 0.72:
				sitio.x += roundf(sin(_t * 60.0))
		elif p._caja == i:
			cuadro = 4
		draw_set_transform(Vector2(sitio.x + 56, 196), 0.0, Vector2(1.0, 0.16))
		draw_circle(Vector2.ZERO, 58.0, Color(0, 0, 0, 0.5))
		draw_set_transform(Vector2.ZERO)
		if encima:
			_redondeado(Rect2(sitio + Vector2(5, 3), Vector2(102, 102)), Color(ORO, 0.7 + 0.3 * sin(_t * 8.0)))
		draw_texture_rect_region(_caja, Rect2(sitio, Vector2(112, 112)), Rect2(cuadro * 112, 0, 112, 112),
				Color(1.15, 1.15, 1.15) if encima else tinte)
		if cuadro >= 3:
			draw_rect(Rect2(sitio + Vector2(20, 18), Vector2(72, 72)), Color(ORO, 0.18 + 0.05 * sin(_t * 5.0)))
			if p._premio.get("clase", "") == "oro":
				for k in 12:
					draw_texture(_tumbada, sitio + Vector2(18.0 + (k * 13) % 44, 72.0 - k / 4 * 6.0))


# ------------------------------------------------------------ el tablón
func _dibujar_tablon() -> void:
	for i in p._notas.size():
		var nota: Dictionary = p._notas[i]
		var caja: Rect2 = p._caja_boton(i)
		var encima: bool = i == p._sobre
		caja.position.y -= roundf(_alto[i] * 5.0) - 30.0 * pow(1.0 - clampf(_entrada * 1.4 - i * 0.13, 0.0, 1.0), 2.0)
		draw_rect(Rect2(caja.position + Vector2(4, 5), caja.size), Color(0, 0, 0, 0.35))
		if encima:
			draw_rect(caja.grow(2.0), ORO)
		draw_rect(caja, CREMA if encima else Color8(232, 218, 188))
		var tinta: Color = Color8(31, 92, 80) if nota.objetivo else Color8(143, 35, 64)
		draw_rect(Rect2(caja.position, Vector2(caja.size.x, 32)), tinta)
		draw_texture_rect_region(_simbolos, Rect2(caja.position + Vector2(47, 0), Vector2(32, 32)),
				Rect2(128 if nota.objetivo else 192, 0, 32, 32))
		draw_circle(caja.position + Vector2(63, -1), 4.0, NEGRO)  # la chincheta
		draw_circle(caja.position + Vector2(63, -1), 3.0, ROJO)
		var y := caja.position.y + 46.0
		y = _parrafo(nota.titulo, caja, y, tinta) + 4.0
		if nota.desc != "":
			_parrafo(nota.desc, caja, y, Color8(92, 74, 84))
		_dibujar_pago(nota, caja, encima)


func _parrafo(texto: String, caja: Rect2, y: float, color: Color) -> float:
	for linea in partir(texto, caja.size.x - 12.0):
		draw_string(Juego.fuente, Vector2(caja.position.x, y), linea, HORIZONTAL_ALIGNMENT_CENTER,
				caja.size.x, 8, color)
		y += 11.0
	return y


func _dibujar_pago(nota: Dictionary, caja: Rect2, encima: bool) -> void:
	var y := caja.end.y - 50.0
	for x in range(6, int(caja.size.x) - 6, 6):
		draw_rect(Rect2(caja.position.x + x, y, 3, 1), Color8(168, 154, 142))
	var c := Vector2(caja.get_center().x, y + 17.0)
	match nota.premio:
		"monedas": draw_texture(_tumbada, c - Vector2(16, 9))
		"carta": draw_texture(_dorso, c - Vector2(8, 11))
		"ordagos": draw_texture_rect(_ordago, Rect2(c - Vector2(12, 12), Vector2(24, 24)), false)
		_: draw_texture_rect_region(_simbolos, Rect2(c - Vector2(16, 16), Vector2(32, 32)), Rect2(288, 0, 32, 32))
	_parrafo(nota.pago, caja, caja.end.y - 14.0, Color8(168, 100, 44) if encima else NEGRO)


## Un texto en líneas que caben en ese ancho.
static func partir(texto: String, ancho: float) -> PackedStringArray:
	var lineas: PackedStringArray = []
	var linea := ""
	for palabra in texto.split(" ", false):
		var prueba := palabra if linea == "" else linea + " " + palabra
		if linea != "" and Juego.fuente.get_string_size(prueba, HORIZONTAL_ALIGNMENT_LEFT, -1, 8).x > ancho:
			lineas.append(linea)
			linea = palabra
		else:
			linea = prueba
	if linea != "":
		lineas.append(linea)
	return lineas
