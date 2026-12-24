extends "res://tests/base.gd"
## Monta las escenas del tráiler dentro del juego real, una detrás de otra y con margen de sobra: los
## cortes, los rótulos y la música van aparte (tools/montar_trailer.py). Escribe dónde empieza y acaba
## cada escena en líneas MARCA.
##   godot --path . --fixed-fps 60 --write-movie carpeta/f.png -s res://tests/trailer.gd -- idioma=en

var m
var J: Node
var _args := {}
var _pulsadas := {}
var _mover := true
var _t := 0.0
var _repone: Array = []  # [tipos, cuántos, vida]: la sala no se vacía mientras se graba
var _portada_sola: Control
var _portada
var _stick := Vector2(9, 9)
var _quieto := false  # la pausa la he puesto yo


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var t := a.split("=")
		_args[t[0]] = t[1] if t.size() > 1 else "1"
	_correr.call_deferred()


# ------------------------------------------------------------ el tiempo y las manos
func _cuadros(n: int) -> void:
	for i in n:
		await process_frame
		_t += 1.0 / 60.0
		if not _quieto:
			_que_no_pare()
		if m._sala != null and not paused:  # para que la cámara del montaje los siga
			var j = m._horda.jefe if is_instance_valid(m._horda.jefe) else null
			var yo: Vector2 = m.jugador.position
			var otro: Vector2 = j.position if j != null else (m.jugador2.position if J.coop and m.jugador2 != null else yo)
			print("P %d %d %d %d %d" % [Engine.get_process_frames(), yo.x, yo.y, otro.x, otro.y])
		if paused:
			continue
		if _mover:
			_andar()
		if not _repone.is_empty() and i % 12 == 0 and m._horda.enemigos.size() < int(_repone[1]):
			_horda(_repone[0], mini(6, int(_repone[1]) - m._horda.enemigos.size()), _repone[2])


## Nada de elegir cartas ni de avisos en mitad de una toma.
func _que_no_pare() -> void:
	for x in m._recogibles.get_children():
		if x.clase == 2:  # Recogible.Clase.CARTA
			x.queue_free()
	if m._selector.visible:
		m._selector.visible = false
	_quieto = false
	paused = false
	if not _repone.is_empty():
		m._oleadas = [["ficha"], ["ficha"]]


func _andar() -> void:
	_hacia(m.jugador, Sala.CENTRO + Vector2(cos(_t * 1.25) * 190.0, sin(_t * 1.9) * 78.0))
	if fmod(_t, 1.9) < 0.017:
		m.jugador.pedir_voltereta()
	if J.coop and m.jugador2 != null:
		var d: Vector2 = (Sala.CENTRO + Vector2(cos(_t * 1.25 + 2.6) * 200.0, sin(_t * 1.7 + 1.0) * 80.0)
				- m.jugador2.position)
		_stick_j2(d.normalized() if d.length() > 8.0 else Vector2.ZERO)


func _hacia(quien: Node2D, sitio: Vector2) -> void:
	var d: Vector2 = sitio - quien.position
	_tecla(KEY_D, d.x > 8.0)
	_tecla(KEY_A, d.x < -8.0)
	_tecla(KEY_S, d.y > 8.0)
	_tecla(KEY_W, d.y < -8.0)


func _tecla(codigo: Key, si: bool) -> void:
	if _pulsadas.get(codigo, false) == si:
		return
	_pulsadas[codigo] = si
	var e := InputEventKey.new()
	e.physical_keycode = codigo
	e.pressed = si
	Input.parse_input_event(e)


func _soltar_teclas() -> void:
	for k in [KEY_W, KEY_A, KEY_S, KEY_D]:
		_tecla(k, false)


func _stick_j2(v: Vector2) -> void:
	v = (v * 4.0).round() / 4.0
	if v == _stick:
		return
	_stick = v
	for eje in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y]:
		var e := InputEventJoypadMotion.new()
		e.device = 1
		e.axis = eje
		e.axis_value = v.x if eje == JOY_AXIS_LEFT_X else v.y
		Input.parse_input_event(e)


func _marca(nombre: String) -> void:
	print("MARCA %s %d" % [nombre, Engine.get_process_frames()])


# ------------------------------------------------------------ preparar salas
func _sala_de(tipo: int) -> Vector2i:
	for c in m.salas:
		if m.salas[c].tipo == tipo:
			return c
	return Vector2i.ZERO


func _callar() -> void:
	m._cartel.text = ""
	m._cartel_sub.text = ""
	m._aviso.text = ""
	m._rotulo.callar()


func _limpiar_mesa() -> void:
	_repone = []
	m.en_combate = false
	m._barra.en_combate = false
	m._motor.parar()
	m._barra.parar_animacion()
	m._oleadas = []
	m._por_nacer.clear()
	m._trampas.limpiar()
	m._horda.limpiar()
	m._ataques.limpiar()
	for r in m._recogibles.get_children():
		r.queue_free()
	_callar()


func _fila(cartas: Array) -> void:
	J.cartas = cartas
	J.cartas_cambiadas.emit()


func _horda(tipos: Array, cuantos: int, vida := 1.0) -> void:
	for i in cuantos:
		var a := randf() * TAU
		var p: Vector2 = Sala.CENTRO + Vector2(cos(a) * randf_range(170.0, 285.0), sin(a) * randf_range(80.0, 112.0))
		m._horda.crear(tipos[randi() % tipos.size()], p, vida)


func _partida(pj: String, piso: int) -> void:
	_quieto = false
	paused = false
	_repone = []
	m.empezar_partida(pj, 0)
	J.trampas_activas = false
	m.jugador.invulnerable = true
	if J.piso != piso:
		J.piso = piso
		m._generar_piso()
	m._ascensor.visible = false
	for c in m.salas:
		m.salas[c].visitada = true
	J.objetos = []
	_callar()


func _combate(cartas: Array, tipos: Array, cuantos: int, vida := 1.0) -> void:
	await _cuadros(3)
	_limpiar_mesa()
	var c := _sala_de(GeneradorMazmorra.Tipo.NORMAL)
	m.salas[c].limpia = false
	m.entrar_sala(c, Vector2i.ZERO)
	m._ascensor.visible = false
	_fila(cartas)
	m._por_nacer.clear()
	m._oleadas = [["ficha"], ["ficha"]]
	_horda(tipos, cuantos, vida)
	_repone = [tipos, cuantos, vida]
	_mover = true
	await _cuadros(70)
	_callar()


func _pelea(id: String, piso: int, cartas: Array) -> void:
	_partida(_quien(), piso)
	await _cuadros(3)
	_limpiar_mesa()
	J.cinematica_jefe = false
	J.orden_jefes = [id]
	J.poner_ronda(1)
	J.piso = piso
	_fila(cartas)
	var c := _sala_de(GeneradorMazmorra.Tipo.JEFE)
	m.salas[c].limpia = false
	m.entrar_sala(c, Vector2i.ZERO)
	m._ascensor.visible = false
	m.jugador.position = Vector2(320, 240)
	await _cuadros(4)
	if m._horda.jefe == null:
		m._empezar_jefe()
	var j = m._horda.jefe
	j.vida *= 60.0
	j.vida_max *= 60.0
	_mover = true
	await _cuadros(230)
	if is_instance_valid(j):
		j.vida = j.vida_max * 0.45  # enfadado, que es como más tira
	_callar()


var _turno := -1


func _quien() -> String:
	_turno += 1
	return ["tahur", "crupier", "heredera", "borracho", "mago", "guarda"][_turno % 6]


# ------------------------------------------------------------ las escenas
func _panel(tipo: String, semilla: int) -> void:
	var a := RandomNumberGenerator.new()
	a.seed = semilla
	J.oro = 60
	m._panel.visible = false
	await _cuadros(3)
	m._panel.abrir(tipo, a)
	_marca("panel_" + tipo)
	await _cuadros(50)


func _pulsa(i: int) -> void:
	m._panel._sobre = i
	await _cuadros(16)
	m._panel._botones[i].accion.call()


func _encuentros() -> void:
	_partida("tahur", 1)
	_fila(["bala", "afilar", "as_picas", "doble", ""])
	J.vida = 6
	_mover = false
	_soltar_teclas()
	await _cuadros(30)
	_quieto = true
	paused = true
	var p = m._panel
	await _panel("caja_fuerte", 2)
	await _pulsa(1)
	_marca("caja_gira")
	await _cuadros(200)
	await _panel("trileros", 3)
	await _pulsa(2)
	_marca("trile_mezcla")
	while p._fase != 3:
		await _cuadros(1)
	p._copa_mando = 1
	await _cuadros(20)
	p._elegir(p._bola)
	_marca("trile_gana")
	await _cuadros(110)
	await _panel("doble_nada", 1)
	await _pulsa(2)
	for i in 3:
		if p._pote == 0:
			break
		p._azar.seed = [1, 5, 9][i]
		while true:  # una semilla con la que salga cara
			var s: int = p._azar.seed
			if p._azar.randf() < 0.4:
				p._azar.seed = s
				break
			p._azar.seed = s + 1
		await _pulsa(0)
		_marca("doble_%d" % i)
		await _cuadros(95)
	await _panel("prestamista", 1)
	await _pulsa(0)
	_marca("presta_da")
	await _cuadros(110)
	await _panel("barra", 1)
	J.vida = 4
	await _pulsa(0)
	_marca("barra_da")
	await _cuadros(110)
	Progreso.ultima_fila = ["as_picas", "bala", "doble"]
	await _panel("coleccionista", 4)
	await _pulsa(0)
	_marca("colec_da")
	await _cuadros(110)
	await _panel("tablon", 3)
	p._sobre = 1
	await _cuadros(60)
	p.visible = false
	_quieto = false
	paused = false


func _trampa() -> void:
	_partida("tahur", 2)
	J.trampas_activas = false
	await _combate(["recortada", "tommy", "propina", "bala", "doble"], ["ficha", "dado", "naipe", "crupier"], 16, 1.5)
	J.oro = 48
	J.trampas_activas = true
	J.trampas_hechas = 1
	m._trampas.limpiar()
	m._trampas.tipo = "cartas"
	m._trampas._empezar()
	_marca("trampa_entra")
	await _cuadros(105)
	m.acusar(m.jugador)
	_marca("trampa_pillada")
	await _cuadros(120)
	J.trampas_activas = false


func _orden() -> void:
	_partida("tahur", 1)
	await _cuadros(5)
	_limpiar_mesa()
	m.entrar_sala(GeneradorMazmorra.INICIO, Vector2i.ZERO)
	m._ascensor.visible = false
	_mover = false
	_soltar_teclas()
	m.jugador.position = Vector2(320, 190)
	_fila(["jefe_dueno", "doble_nada", "ciega_grande", "jackpot", "doble", "as_picas", "tommy", ""])
	await _cuadros(70)
	_limpiar_mesa()
	_marca("orden")
	await _cuadros(40)
	await _arrastrar(0, 6, 22)
	_marca("orden_1")
	await _cuadros(24)
	await _arrastrar(0, 6, 22)
	_marca("orden_2")
	await _cuadros(80)


func _arrastrar(desde: int, hasta: int, pasos: int) -> void:
	var barra = m._barra
	var origen := Vector2(6.0 + desde * 36.0 + 16.0, 25.0)
	var fin := Vector2(6.0 + hasta * 36.0 + 16.0, 25.0)
	for fase in [0, 1]:
		var boton := InputEventMouseButton.new()
		boton.button_index = MOUSE_BUTTON_LEFT
		boton.pressed = fase == 0
		boton.position = origen if fase == 0 else fin
		barra._gui_input(boton)
		if fase == 1:
			return
		for i in pasos:
			var raton := InputEventMouseMotion.new()
			raton.position = origen.lerp(fin, ease(float(i + 1) / pasos, -2.0))
			barra._gui_input(raton)
			await _cuadros(1)


func _calle() -> void:
	_quieto = true
	paused = true
	_portada = load("res://scripts/portada.gd").new()
	var capa := CanvasLayer.new()
	capa.layer = 120
	capa.process_mode = Node.PROCESS_MODE_ALWAYS
	root.add_child(capa)
	_portada_sola = Control.new()
	_portada_sola.size = Vector2(640, 360)
	_portada_sola.draw.connect(func(): _portada.pintar(_portada_sola))
	capa.add_child(_portada_sola)
	_marca("calle")
	for _i in 300:
		_portada.avanzar(1.0 / 60.0)
		_portada_sola.queue_redraw()
		await _cuadros(1)
	capa.queue_free()
	await _cuadros(2)


func _apuesta() -> void:
	_partida("tahur", 1)
	await _cuadros(40)
	J.ultima_apuesta_activa = true
	J.apuesta_jugada = false
	_quieto = true
	paused = true
	var a = m._apuesta
	a.abrir(4)
	_marca("apuesta")
	await _cuadros(70)
	a.suya = 12
	a.mias = [5, 14, 9]
	a._ir_a(1)
	_marca("apuesta_ensena")
	await _cuadros(75)
	for i in [1, 2, 1]:
		a.opcion = i
		await _cuadros(18)
	a.elegir(1)
	_marca("apuesta_vuelta")
	await _cuadros(150)
	a.visible = false
	_quieto = false
	paused = false


func _correr() -> void:
	J = root.get_node("Juego")
	seed(7)
	Idioma.actual = _args.get("idioma", "en")
	J.sacudida = true
	J.cinematica_jefe = true
	m = load("res://scenes/main.tscn").instantiate()
	root.add_child(m)
	await process_frame
	await process_frame
	J.cambiar_volumenes(0.0, 0.8)  # la música se pone al montar
	Progreso.partidas = 20
	for id in LogrosDB.LOGROS:
		if not Progreso.logros.has(id):
			Progreso.logros.append(id)
	for id in PersonajesDB.PERSONAJES:
		if not Progreso.personajes.has(id):
			Progreso.personajes.append(id)
	m._menu.cerrar()
	_mover = false
	await _calle()

	# Un combate por piso, cada vez más gordo
	var filas := [
		["bala", "abanico", "", "", ""],
		["afilar", "tommy", "doble", "rayo", "propina"],
		["ciega_grande", "bola", "rebote", "laser", "lluvia", "propina"],
		["ruleta_gira", "doble", "as_picas", "bola8", "metralla", "explosion", "full"],
		["ciega_grande", "as_picas", "doble", "jackpot", "nova", "tommy", "doble_nada", "propina"],
	]
	var gente := [["ficha", "dado", "ficha", "naipe"], ["ficha", "dado", "naipe", "sota", "crupier"],
		["naipe", "sota", "ratero", "botones", "ficha_grande"], ["maton", "reina", "crupier", "dado_bomba", "ficha_oro"],
		["ficha", "dado", "naipe", "ficha_grande", "portero", "maton", "sota", "reina"]]
	for piso in 5:
		_partida(_quien(), piso + 1)
		await _combate(filas[piso], gente[piso], [14, 22, 26, 28, 60][piso], [1.0, 1.2, 1.6, 2.0, 2.4][piso])
		if piso == 4:
			for _i in 3:
				J.subir_fiebre(1.0)
		_marca("piso_%d" % (piso + 1))
		await _cuadros(400 if piso == 4 else 260)
	await _orden()
	await _trampa()
	await _encuentros()

	_partida("tahur", 2)
	_limpiar_mesa()
	_mover = false
	_soltar_teclas()
	await _cuadros(20)
	for piso in [2, 4]:
		m._ascensor.viajar(piso, piso + 1, Idioma.t(Sala.nombre_escenario(piso + 1)))
		J.piso = piso + 1
		m._generar_piso()
		_marca("ascensor_%d" % piso)
		await _cuadros(230)
		_callar()

	J.cinematica_jefe = true
	_quieto = true
	paused = true
	for par in [["poker", "crupier"], ["pez", "heredera"], ["revolver", "borracho"], ["coctelero", "mago"], ["dueno", "tahur"]]:
		m._cinematica.lanzar(par[0], load("res://assets/retratos/%s.png" % par[0]), 1, 3.6, [par[1]])
		_marca("vs_" + par[0])
		await _cuadros(218)
	_quieto = false
	paused = false

	var fuerte := ["ciega_grande", "as_picas", "doble", "tommy", "rayo", "propina", "laser"]
	var piso := 0
	for id in ["pez", "ruleta", "tragaperras", "dados", "bingo", "poker", "coctelero", "revolver", "baccarat", "dueno"]:
		await _pelea(id, 5 if id == "dueno" else piso % 5 + 1, fuerte)
		piso += 1
		_marca("jefe_" + id)
		await _cuadros(200)

	m._coop_cfg = {"personaje2": "heredera", "entrada1": -1, "entrada2": 1}
	_partida("borracho", 3)
	m.jugador2.invulnerable = true
	await _combate(["tommy", "doble", "rayo", "propina", "nova"], gente[2], 34, 1.8)
	J.cartas2 = ["laser", "bola", "doble", "lluvia", "propina"]
	J.cartas_cambiadas.emit()
	await _cuadros(40)
	_marca("coop")
	await _cuadros(320)
	_stick_j2(Vector2.ZERO)
	m._coop_cfg = {}
	J.coop = false

	await _apuesta()

	_partida("tahur", 1)
	_limpiar_mesa()
	_mover = false
	_soltar_teclas()
	_quieto = true
	paused = true
	m._seleccion.abrir()
	_marca("seleccion")
	for i in 6:
		m._seleccion._indice = i
		await _cuadros(25)
	m._seleccion.visible = false
	m._menu.abrir_principal()
	m._menu._items = []
	m._menu.solo_titulo = true
	_marca("final")
	await _cuadros(420)
	_marca("fin")
	await _soltar_audio()
	quit()
