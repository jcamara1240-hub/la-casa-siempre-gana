class_name Ensayo
extends Control
## El ensayo: dos minutos en una sala aparte para aprender jugando lo único que hay que saber. Cada
## paso pide UNA cosa y no sigue hasta que se hace; ninguno se explica con más de dos líneas. No se
## puede morir, y se sale con Esc (o el botón SALTAR) cuando se quiera.
##
## Lo monta main.gd (empezar_ensayo): partida con Juego.ensayo, que ni cuenta ni se guarda. La primera
## vez que se pulsa JUGAR sale solo; después está en Opciones → Controles.

signal terminado

enum Paso { MOVER, ATACAR, RODAR, MEJORA, MULTIPLICA, PELEA, ORDAGO, TRAMPA, FIN }

const COLOR_CREMA := Color8(247, 236, 210)
const COLOR_ORO := Color8(247, 198, 74)
const COLOR_GRIS := Color8(168, 154, 142)
const COLOR_FONDO := Color(0.08, 0.06, 0.12, 0.9)
const CAJA := Rect2(90, 30, 460, 46)
const CAJA_SALTAR := Rect2(552, 30, 82, 16)
const ANDAR := 90.0  # lo que hay que moverse para pasar del primer paso
const RESPIRO := 0.9  # entre un paso y el siguiente: que se vea lo que ha pasado
const LEER := 2.0  # antes de que entre el guante: que dé tiempo a leer qué hay que hacer
const BALAS_ORDAGO := 26
const MUNECOS_ORDAGO := ["ficha", "ficha", "ficha", "ficha"]
const VIDA_MUNECO := 2.2

var p  # main.gd (sin tipo: no tiene class_name)

var _paso := Paso.MOVER
var _t := 0.0
var _respiro := 0.0
var _hecho := false
var _desde := Vector2.ZERO
var _andado := 0.0
var _contadores: Dictionary = {}  # lo que llevaba el progreso: aquí nada cuenta


func _ready() -> void:
	size = Vector2(640, 304)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false


func empezar() -> void:
	_contadores = Progreso.contadores.duplicate(true)
	p.jugador.invulnerable = true
	Juego.cartas = ["bala", "", "", "", ""]
	Juego.cartas_cambiadas.emit()
	_desde = p.jugador.position
	_andado = 0.0
	visible = true
	_ir_a(Paso.MOVER)


func saltar() -> void:
	if visible:
		_acabar()


func _acabar() -> void:
	visible = false
	p._trampas.de_ensayo = false
	p._trampas.limpiar()
	p._parar_filas()
	Progreso.contadores = _contadores
	terminado.emit()


func _ir_a(paso: Paso) -> void:
	_paso = paso
	p._trampas.de_ensayo = paso == Paso.TRAMPA
	_t = 0.0
	_respiro = 0.0
	_hecho = false
	match paso:
		Paso.ATACAR:
			_soltar(["ficha", "ficha", "ficha"])
		Paso.RODAR:
			Juego.volteretas = 0
		Paso.MEJORA:
			# La carta nueva entra a la derecha, donde no hace nada: hay que ponerla delante.
			_poner_fila(["bala", "afilar", "", "", ""])
		Paso.MULTIPLICA:
			_poner_fila(["doble_nada", "afilar", "bala", "", ""])
		Paso.PELEA:
			_soltar(["ficha", "ficha", "dado", "ficha", "dado", "ficha", "ficha", "dado"])
		Paso.ORDAGO:
			if Juego.ordagos < 1:  # los gastó antes de tiempo
				Juego.ganar_ordagos(1)
			Juego.ordagos_lanzados = 0
			_soltar(MUNECOS_ORDAGO, true)
			_lanzar_balas()
		Paso.TRAMPA:
			Juego.trampas_pilladas = 0
		Paso.FIN:
			Sonido.tocar("premio_gordo")
	queue_redraw()


func _poner_fila(fila: Array) -> void:
	Juego.cartas = fila
	Juego.cartas_cambiadas.emit()
	Sonido.tocar("carta_coger")


## Los muñecos: enemigos de verdad, lejos de ti y con más vida para que se vea trabajar a las cartas.
func _soltar(tipos: Array, quietos := false) -> void:
	p.en_combate = true
	for i in tipos.size():
		var a := TAU * i / tipos.size() + 0.4
		var sitio: Vector2 = Sala.CENTRO + Vector2(cos(a) * 210.0, sin(a) * 88.0)
		var e: Enemigo = p._horda.crear(tipos[i], sitio, VIDA_MUNECO)
		if quietos:
			e.vel = 0.0
	p._arrancar_filas()


## El órdago solo se lanza peleando: hasta que lo pruebes, la pelea no se acaba aunque no quede nadie.
func retiene_pelea() -> bool:
	return visible and _paso == Paso.ORDAGO and not _hecho


func _parar_pelea() -> void:
	p.en_combate = false
	p._parar_filas()


func _lanzar_balas() -> void:
	for i in BALAS_ORDAGO:
		var dir := Vector2.RIGHT.rotated(TAU * i / BALAS_ORDAGO)
		p._ataques.bala_enemiga(p.jugador.position + dir * 120.0, -dir * 22.0, "moneda")


func _physics_process(delta: float) -> void:
	if not visible or get_tree().paused:
		return
	_t += delta
	queue_redraw()
	if _hecho:
		_respiro -= delta
		if _respiro <= 0.0:
			if _paso == Paso.FIN:
				_acabar()
			else:
				_ir_a((_paso + 1) as Paso)
		return
	if (_paso == Paso.ORDAGO and Juego.ordagos_lanzados == 0
			and p._ataques.balas_enemigas_cerca(p.jugador.position, 700.0) < 8):
		_lanzar_balas()  # si las deja pasar todas, vienen otras: hay que probarlo
	if retiene_pelea() and p._horda.enemigos.is_empty():
		_soltar(MUNECOS_ORDAGO, true)  # y si las cartas acaban con los muñecos, también
	if _paso == Paso.TRAMPA and _t > LEER:
		p._trampas.ensenar()
	if _cumplido():
		_hecho = true
		_respiro = RESPIRO if _paso != Paso.FIN else 0.0
		Sonido.tocar("ganar")
		if [Paso.ATACAR, Paso.PELEA, Paso.ORDAGO].has(_paso):
			_parar_pelea()
		if _paso == Paso.ORDAGO:
			p._horda.limpiar()


func _cumplido() -> bool:
	match _paso:
		Paso.MOVER:
			_andado += _desde.distance_to(p.jugador.position)
			_desde = p.jugador.position
			return _andado >= ANDAR
		Paso.ATACAR, Paso.PELEA:
			return p._horda.enemigos.is_empty()
		Paso.RODAR:
			return Juego.volteretas > 0
		Paso.MEJORA:
			return _total() > 5
		Paso.MULTIPLICA:
			return _total() >= 16
		Paso.ORDAGO:
			return Juego.ordagos_lanzados > 0
		Paso.TRAMPA:
			return Juego.trampas_pilladas > 0
		Paso.FIN:
			return _t > 4.5
	return false


## Lo que haría la fila tal como está puesta: es el mismo número que sale en la barra.
static func _total() -> int:
	return roundi(Combo.resolver(Juego.cartas).total)


## [título, explicación] del paso, con los botones de lo que se esté usando.
func textos() -> Array:
	var ordenar := Idioma.t("ARRÁSTRALA CON EL RATÓN.")
	if Mando.activo:
		ordenar = Idioma.t("%s: ORDENAR LAS CARTAS.") % Mando.nombre("cartas")
	elif Juego.tactil:
		ordenar = Idioma.t("ARRÁSTRALA CON EL DEDO.")
	match _paso:
		Paso.MOVER:
			var como := (Idioma.t("CON EL STICK O LA CRUCETA.") if Mando.activo
					else Idioma.t("DESLIZA EL DEDO POR LA SALA.") if Juego.tactil
					else Idioma.t("CON %s.") % Teclas.texto_mover())
			return [Idioma.t("MUÉVETE"), como]
		Paso.ATACAR:
			return [Idioma.t("TU PERSONAJE ATACA SOLO"),
				Idioma.t("ABAJO ESTÁ TU FILA DE CARTAS. LA QUE TIENES LANZA UNA MONEDA CADA POCO.")]
		Paso.RODAR:
			return [Idioma.t("RUEDA"), Idioma.t("%s: MIENTRAS RUEDAS NO TE TOCA NADA.") % _boton("voltereta")]
		Paso.MEJORA:
			return [Idioma.t("UNA CARTA QUE MEJORA OTRA"),
				Idioma.t("SOLO VALE SI ESTÁ A LA IZQUIERDA DEL ATAQUE. PONLA LA PRIMERA.") + " " + ordenar]
		Paso.MULTIPLICA:
			return [Idioma.t("UN MULTIPLICADOR"),
				Idioma.t("ESTE CUENTA LO QUE TIENE A SU IZQUIERDA. PONLO EL ÚLTIMO.") + " " + ordenar]
		Paso.PELEA:
			return [Idioma.t("DE 5 A 16 DE DAÑO, CON LAS MISMAS CARTAS"),
				Idioma.t("ESE ES EL JUEGO: QUÉ CARTAS COGES Y EN QUÉ ORDEN LAS PONES.")]
		Paso.ORDAGO:
			return [Idioma.t("EL ÓRDAGO"), Idioma.t("%s: BORRA TODAS LAS BALAS. TIENES POCOS.") % _boton("ordago")]
		Paso.TRAMPA:
			return [Idioma.t("LA CASA HACE TRAMPA"),
				Idioma.t("PULSA %s AL VER EL GUANTE BLANCO: LO DESHACE Y TE PAGA. SI ACUSAS POR ACUSAR, PAGAS TÚ.")
						% _boton("trampa")]
	return [Idioma.t("YA SABES JUGAR"), Idioma.t("LO DEMÁS YA TE LO ENSEÑARÁ LA CASA. A SU MANERA.")]


func _boton(accion: String) -> String:
	if Juego.tactil and not Mando.activo:
		if accion == "trampa":
			return Idioma.t("EL BOTÓN") + " !"
		return Idioma.t("RODAR") if accion == "voltereta" else Idioma.t("ÓRDAGO")
	return Mando.nombre(accion) if Mando.activo else Teclas.nombre(accion)


## SALTAR se pulsa con el ratón o con el dedo; el resto de la pantalla es del juego.
func _input(evento: InputEvent) -> void:
	if (visible and evento is InputEventMouseButton and evento.pressed and evento.button_index == MOUSE_BUTTON_LEFT
			and not p._menu.visible and CAJA_SALTAR.has_point(evento.position)):
		get_viewport().set_input_as_handled()
		saltar()


func _draw() -> void:
	draw_rect(CAJA, COLOR_FONDO)
	draw_rect(CAJA, Color8(108, 207, 148) if _hecho else COLOR_ORO, false, 1.0)
	var lineas := textos()
	draw_string(Juego.fuente, CAJA.position + Vector2(0, 13), lineas[0], HORIZONTAL_ALIGNMENT_CENTER, CAJA.size.x, 8,
			Color8(108, 207, 148) if _hecho else COLOR_ORO)
	draw_multiline_string(Juego.fuente, CAJA.position + Vector2(10, 26), lineas[1], HORIZONTAL_ALIGNMENT_CENTER,
			CAJA.size.x - 20, 8, 2, COLOR_CREMA)
	for i in Paso.size():
		var punto := Rect2(320.0 - Paso.size() * 5.0 + i * 10.0, CAJA.end.y + 4.0, 6, 3)
		draw_rect(punto, COLOR_ORO if i <= _paso else Color8(74, 52, 102))
	draw_rect(CAJA_SALTAR, COLOR_FONDO)
	draw_rect(CAJA_SALTAR, Color8(74, 52, 102), false, 1.0)
	var tecla := Mando.nombre("pausa") if Mando.activo else Teclas.texto_pausa().get_slice(" ", 0)
	draw_string(Juego.fuente, CAJA_SALTAR.position + Vector2(0, 11),
			Idioma.t("SALTAR") if Juego.tactil else "%s: %s" % [tecla, Idioma.t("SALTAR")],
			HORIZONTAL_ALIGNMENT_CENTER, CAJA_SALTAR.size.x, 8, COLOR_GRIS)
	if _paso == Paso.TRAMPA and not _hecho and p._trampas.se_puede_acusar():
		var hacia := Vector2(52.0 + absf(sin(_t * 6.0)) * 6.0, 18.0)  # ahí está el guante
		draw_colored_polygon(PackedVector2Array([hacia, hacia + Vector2(10, -8), hacia + Vector2(10, 8)]), COLOR_ORO)
		draw_rect(Rect2(hacia + Vector2(9, -3), Vector2(11, 6)), COLOR_ORO)
	if [Paso.ATACAR, Paso.MEJORA, Paso.MULTIPLICA].has(_paso) and not _hecho:
		# La flecha que señala la fila de cartas: ahí es donde pasa todo.
		var salto := absf(sin(_t * 4.0)) * 6.0
		var punta := Vector2(24.0, 298.0 - salto)
		draw_colored_polygon(PackedVector2Array([punta, punta + Vector2(-8, -10), punta + Vector2(8, -10)]), COLOR_ORO)
		draw_rect(Rect2(punta + Vector2(-3, -20), Vector2(6, 11)), COLOR_ORO)
