class_name ResumenPausa
extends RefCounted
## Lo que se ve a los lados de la pausa: el mapa del piso en grande, con lo que hay en cada sala, y los
## objetos que llevas, con lo que hace el que señalas. Lo pinta el menú; aquí no se guarda nada.

const ADORNOS: Texture2D = preload("res://assets/baldosas/adornos.png")
const PANEL_MAPA := Rect2(8, 96, 172, 208)
const PANEL_OBJETOS := Rect2(460, 96, 172, 208)
const CASILLA := Vector2(20, 16)
const PASO := Vector2(23, 19)
const COLOR_J2 := Color8(108, 194, 232)
const COLUMNAS := 6
const CADA_MS := 2500.0
const COLOR_CREMA := Color8(247, 236, 210)
const COLOR_ORO := Color8(247, 198, 74)
const COLOR_GRIS := Color8(168, 154, 142)
const NOMBRES := {
	GeneradorMazmorra.Tipo.TIENDA: "TIENDA", GeneradorMazmorra.Tipo.TESORO: "TESORO",
	GeneradorMazmorra.Tipo.EVENTO: "ENCUENTRO", GeneradorMazmorra.Tipo.APUESTAS: "SALA DE APUESTAS",
	GeneradorMazmorra.Tipo.JEFE: "EL JEFE",
}


## Hay que llamarlo antes de pintar: una textura cargada durante _draw sale en blanco.
static func preparar() -> void:
	for id in _objetos():
		ObjetosDB.ilustracion(id)


## "viajes" son las salas a las que se puede ir desde aquí y "elegida", cuál de ellas está señalada (-1: ninguna).
static func pintar(l: CanvasItem, salas: Dictionary, donde: Vector2i, raton: Vector2, viajes: Array,
		elegida: int) -> void:
	_pintar_mapa(l, salas, donde)
	if not viajes.is_empty():
		_pintar_viaje(l, viajes, elegida)
	_pintar_objetos(l, raton)


## Una sala sale en el mapa si has estado o si está pegada a una en la que has estado.
static func se_ve(salas: Dictionary, c: Vector2i) -> bool:
	if salas[c].visitada:
		return true
	return GeneradorMazmorra.DIRECCIONES.any(func(d): return salas.has(c + d) and salas[c + d].visitada)


## Dónde se dibuja cada sala en el mapa.
static func casilla_sala(c: Vector2i) -> Rect2:
	var ancho := GeneradorMazmorra.ANCHO * PASO.x - (PASO.x - CASILLA.x)
	var origen := PANEL_MAPA.position + Vector2(roundf((PANEL_MAPA.size.x - ancho) * 0.5), 22)
	return Rect2(origen + Vector2(c) * PASO, CASILLA)


static func _pintar_viaje(l: CanvasItem, viajes: Array, elegida: int) -> void:
	var texto := Idioma.t("TOCA UNA SALA PARA IR") if Juego.tactil else Idioma.t("<  >   IR A OTRA SALA")
	if elegida != -1:
		var caja := casilla_sala(viajes[elegida]).grow(2.0)
		l.draw_rect(caja, Color(COLOR_ORO, 0.18 + 0.12 * sin(Time.get_ticks_msec() * 0.008)))
		l.draw_rect(caja, COLOR_ORO, false, 1.0)
		texto = Idioma.t("%s: IR A ESTA SALA") % (Mando.nombre("aceptar") if Mando.activo else Idioma.t("INTRO"))
	l.draw_string(Juego.fuente, PANEL_MAPA.position + Vector2(0, 201), texto, HORIZONTAL_ALIGNMENT_CENTER,
			PANEL_MAPA.size.x, 8, COLOR_ORO if elegida != -1 else COLOR_GRIS)


static func _panel(l: CanvasItem, caja: Rect2, titulo: String) -> void:
	Portada.caja(l, caja.grow(1.0), Color8(74, 52, 102))
	Portada.caja(l, caja, Color8(24, 18, 36))
	l.draw_string(Juego.fuente, caja.position + Vector2(0, 14), titulo, HORIZONTAL_ALIGNMENT_CENTER, caja.size.x, 8,
			COLOR_ORO)


static func _pintar_mapa(l: CanvasItem, salas: Dictionary, donde: Vector2i) -> void:
	_panel(l, PANEL_MAPA, Idioma.t("PISO %d") % Juego.piso if Juego.infinito
			else Idioma.t("PISO %d/%d") % [Juego.piso, Juego.PISOS_TOTALES])
	var vistas: Array = salas.keys().filter(func(c): return se_ve(salas, c))
	for c: Vector2i in vistas:  # los pasillos, debajo
		for d: Vector2i in [Vector2i.RIGHT, Vector2i.DOWN]:
			if vistas.has(c + d):
				var a := casilla_sala(c).get_center()
				l.draw_line(a, a + Vector2(d) * PASO, Color8(74, 52, 102), 4.0)
	var hay := {}
	for c: Vector2i in vistas:
		var s: Dictionary = salas[c]
		var caja := casilla_sala(c)
		var color: Color = Hud.COLOR_MAPA[s.tipo]
		l.draw_rect(caja, color.darkened(0.45 if s.visitada else 0.75))
		l.draw_rect(caja, color if s.visitada else color.darkened(0.4), false, 1.0)
		if Sala.ROTULOS.has(s.tipo):
			hay[s.tipo] = true
			_icono(l, s.tipo, caja.get_center(), Color.WHITE)
		if c == donde:
			l.draw_rect(caja.grow(1.5), COLOR_CREMA, false, 1.0)
			l.draw_circle(caja.get_center() + Vector2(0, 0 if not Sala.ROTULOS.has(s.tipo) else 6), 2.5, COLOR_CREMA)
	# La leyenda, solo de lo que hay a la vista
	var y := PANEL_MAPA.position.y + 128.0
	for tipo in NOMBRES:
		if hay.has(tipo):
			_icono(l, tipo, Vector2(PANEL_MAPA.position.x + 18, y), Hud.COLOR_MAPA[tipo])
			l.draw_string(Juego.fuente, Vector2(PANEL_MAPA.position.x + 32, y + 3), Idioma.t(NOMBRES[tipo]),
					HORIZONTAL_ALIGNMENT_LEFT, PANEL_MAPA.size.x - 36, 8, COLOR_CREMA)
			y += 14.0
	if hay.is_empty():
		l.draw_multiline_string(Juego.fuente, Vector2(PANEL_MAPA.position.x + 8, y),
				Idioma.t("SOLO SE VEN LAS SALAS PEGADAS A LAS QUE YA HAS PISADO."), HORIZONTAL_ALIGNMENT_CENTER,
				PANEL_MAPA.size.x - 16, 8, 3, COLOR_GRIS)


static func _icono(l: CanvasItem, tipo: int, centro: Vector2, color: Color) -> void:
	l.draw_texture_rect_region(ADORNOS, Rect2(centro.round() - Vector2(8, 7), Vector2(16, 16)),
			Rect2(int(Sala.ROTULOS[tipo][0]) * 16, 0, 16, 16), color)


## En pareja, los de los dos: primero los del titular.
## En línea, solo los míos. En el mismo ordenador, los de los dos.
static func _objetos() -> Array:
	if Red.espejo:
		return Juego.objetos2
	return Juego.objetos + (Juego.objetos2 if _de_los_dos() else [])


static func _de_los_dos() -> bool:
	return Juego.coop and not Red.espejo and not Red.reenviando


static func _pintar_objetos(l: CanvasItem, raton: Vector2) -> void:
	_panel(l, PANEL_OBJETOS, Idioma.t("OBJETOS") if _de_los_dos() else Idioma.t("TUS OBJETOS"))
	var lista := _objetos()
	var x := PANEL_OBJETOS.position.x + 8.0
	var ancho := PANEL_OBJETOS.size.x - 16.0
	var abajo := PANEL_OBJETOS.position.y + 146.0
	if lista.is_empty():
		l.draw_multiline_string(Juego.fuente, Vector2(x, PANEL_OBJETOS.position.y + 40),
				Idioma.t("NINGUNO TODAVÍA. LOS DAN LOS TESOROS, LAS TIENDAS Y LOS JEFES."), HORIZONTAL_ALIGNMENT_CENTER,
				ancho, 8, 4, COLOR_GRIS)
		return
	# Sin ratón encima (con el mando, siempre), van pasando de uno en uno, del último al primero.
	var elegido := lista.size() - 1 - int(Time.get_ticks_msec() / CADA_MS) % lista.size()
	for i in lista.size():
		var caja := casilla(i, lista.size())
		if caja.has_point(raton):
			elegido = i
	for i in lista.size():
		var caja := casilla(i, lista.size())
		l.draw_rect(caja, Color8(74, 52, 102) if i == elegido else Color8(38, 28, 56))
		l.draw_texture(ObjetosDB.ilustracion(lista[i]), caja.position)
		if _de_los_dos():  # el borde dice de quién es
			l.draw_rect(caja, COLOR_ORO if i < Juego.objetos.size() else COLOR_J2, false, 1.0)
	l.draw_string(Juego.fuente, Vector2(x, abajo), ObjetosDB.nombre(lista[elegido]), HORIZONTAL_ALIGNMENT_CENTER,
			ancho, 8, COLOR_ORO)
	l.draw_multiline_string(Juego.fuente, Vector2(x, abajo + 12), ObjetosDB.descripcion(lista[elegido]),
			HORIZONTAL_ALIGNMENT_CENTER, ancho, 8, 3, COLOR_CREMA)


## Seis por fila y cuatro filas; con más, se van montando para que quepan.
static func casilla(i: int, cuantos: int) -> Rect2:
	var filas := ceili(float(cuantos) / COLUMNAS)
	var alto := minf(27.0, 108.0 / maxi(filas, 1))
	var sitio := Vector2(6 + i % COLUMNAS * 27, 22 + roundf(i / COLUMNAS * alto))
	return Rect2(PANEL_OBJETOS.position + sitio, Vector2(24, 24))
