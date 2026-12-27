extends "res://tests/base.gd"
## Lo de la 2.8 que hace que apetezca otra: el ensayo, las manos secretas, el parte del final, los
## encargos y el nivel de cliente, el tablón de tratos, los encuentros raros y los momentos grandes.
##   godot --headless --fixed-fps 60 --path . -s res://tests/prueba_novedades.gd

const IDIOMAS := ["es", "en", "pt", "fr", "de", "it"]

# Las clases que nombran a Juego se cargan ya en marcha: si no, se compilarían antes que los autoloads.
var Consejos: GDScript
var Ensayo: GDScript
var Tablon: GDScript
var PanelEvento: GDScript
var Enemigo: GDScript
var J: Node
var m
var _emitidas: Array = []


func _esperar(n: int) -> void:
	for _i in n:
		await physics_frame


func _tecla(codigo: Key) -> void:
	for pulsada in [true, false]:
		var e := InputEventKey.new()
		e.keycode = codigo
		e.physical_keycode = codigo
		e.pressed = pulsada
		root.push_input(e)
	await process_frame


func _correr() -> void:
	J = root.get_node("Juego")
	load("res://scripts/online.gd").rutas_al_crear = ["user://no_existe_online.cfg"]
	Consejos = load("res://scripts/consejos.gd")
	Ensayo = load("res://scripts/ensayo.gd")
	Tablon = load("res://scripts/tablon.gd")
	PanelEvento = load("res://scripts/panel_evento.gd")
	Enemigo = load("res://scripts/enemigo.gd")
	Idioma.actual = "es"
	m = load("res://scenes/main.tscn").instantiate()
	root.add_child(m)
	await _esperar(2)
	_manos()
	_consejos()
	_encargos()
	_tratos()
	_textos_caben()
	await _ensayo()
	await _mano_en_partida()
	await _tablon()
	await _raros()
	await _enfado()
	await _parte()
	_parte_del_invitado()
	_terminar()


# ------------------------------------------------------------ manos secretas
func _manos() -> void:
	var mal: Array = []
	for id in ManosDB.MANOS:
		var datos: Dictionary = ManosDB.MANOS[id]
		for c in datos.cartas:
			if not CartasDB.CARTAS.has(c) or CartasDB.es_de_jefe(c):
				mal.append(c)
		if datos.cartas.size() > J.RANURAS_INICIALES:
			mal.append(id)
		var campos: Dictionary = Combo.ataque_suelto("bala", 1.0, 1)
		for campo in datos.extra:
			if not campos.has(campo):
				mal.append("%s.%s" % [id, campo])
	_ok(mal.is_empty(), "las %d manos usan cartas y campos que existen %s" % [ManosDB.MANOS.size(), mal])
	var fila := ["molotov", "botella", "corcho"]
	var r := Combo.resolver(fila)
	_ok(r.manos == ["barra_libre"] and is_equal_approx(r.total, (5.0 + 7.0 + 5.0) * 2.0), "barra libre: x2 a todo (%s)" % r.total)
	_ok(r.ataques.all(func(a): return a.quema >= 1) and is_equal_approx(r.ataques[1].dano, 14.0), "y todos los ataques queman")
	_ok(Combo.resolver(["corcho", "molotov", "", "botella"]).manos == ["barra_libre"], "da igual el orden y los huecos")
	_ok(Combo.resolver(["molotov", "botella"]).manos.is_empty(), "si falta una, nada")
	_ok(Combo.resolver(["fiebre", "pelos", "hielo"]).total == 0.0, "sin ataques no hay nada que multiplicar")
	var suma := 0.0
	for a in r.ataques:
		suma += a.dano * a.n
	_ok(is_equal_approx(suma, r.total), "lo que se lanza suma lo que dice el total")
	_ok(ManosDB.completa("corcho", ["molotov", "botella", ""]) == "barra_libre"
			and ManosDB.completa("bala", ["molotov", "botella"]) == "", "se sabe qué carta completa una mano")
	_ok(ManosDB.a_una_carta(["bola", "corcho"])[1] == "rebote", "y cuál falta")
	var iniciales := 0
	for id in ManosDB.MANOS:
		if ManosDB.MANOS[id].cartas.all(func(c): return CartasDB.CARTAS[c].rareza == 0 or Progreso.RARAS_INICIALES.has(c)):
			iniciales += 1
	_ok(iniciales >= 4, "%d manos salen con las cartas del principio" % iniciales)


# ------------------------------------------------------------ consejos
func _situacion(fila: Array, extra := {}) -> Dictionary:
	return {"fila": fila, "ctx": {}, "ordagos": 0, "volteretas": 99, "tiempo": 60.0, "oro": 0,
		"causa": {"tipo": "bala"}, "salas": 3}.merged(extra, true)


func _consejos() -> void:
	var casos := [
		["mult_izquierda", _situacion(["doble_nada", "bala"])], ["mod_derecha", _situacion(["bala", "propina", "afilar"])],
		["sin_mult", _situacion(["bala", "bala"])], ["ordagos", _situacion(["bala", "propina"], {"ordagos": 2})],
		["rodar", _situacion(["bala", "propina"], {"volteretas": 1})],
		["mano_a_una", _situacion(["bola", "corcho", "propina"])],
		["monedas", _situacion(["bala", "propina"], {"oro": 50})],
		["ranuras", _situacion(["bala", "propina", "", ""], {"salas": 9})],
		["jefe", _situacion(["bala", "propina"], {"causa": {"tipo": "jefe", "id": "pez"}})],
		["contacto", _situacion(["bala", "propina"], {"causa": {"tipo": "enemigo", "id": "ficha"}})],
		["bala", _situacion(["bala", "propina"])]]
	var mal: Array = []
	for caso in casos:
		if Consejos.elegir(caso[1])[0] != caso[0]:
			mal.append([caso[0], Consejos.elegir(caso[1])[0]])
	_ok(mal.is_empty(), "cada derrota da su consejo %s" % [mal])
	_ok(Consejos.elegir(_situacion(["bala", "bala"], {"ordagos": 2}), "sin_mult")[0] == "ordagos", "y no se repite el de la última vez")
	_ok(Consejos.elegir(_situacion(["doble_nada", "bala"]))[1].begins_with("DOBLE O NADA"), "nombrando la carta")


# ------------------------------------------------------------ encargos y nivel de cliente
func _encargos() -> void:
	Progreso.encargos = []
	Progreso.premio = {}
	Progreso.puntos_cliente = 0
	Progreso.nivel_cliente = 0
	Progreso.preparar_encargos()
	var ids: Array = Progreso.encargos.map(func(e): return e.id)
	_ok(ids.size() == 3 and ids[0] != ids[1] and ids[1] != ids[2] and ids[0] != ids[2], "tres encargos distintos: %s" % [ids])
	_ok(not Progreso.premio.is_empty(), "y un premio a la vista: %s" % [Progreso.premio])
	var primero: Dictionary = Progreso.encargos[0]
	_ok(EncargosDB.llevas(primero, Progreso.contadores) == 0, "un encargo empieza a cero aunque el contador ya llevara")
	Progreso.sumar(primero.id, int(primero.meta) - 1)
	_ok(Progreso.cobrar_encargos().is_empty(), "a falta de uno no se cobra")
	Progreso.sumar(primero.id, 1)
	J.encargo_cumplido.connect(func(t): _emitidas.append(t))
	J.revisar_encargos()
	_ok(_emitidas == [EncargosDB.texto(primero)] and Progreso.puntos_cliente == int(primero.puntos), "al cumplirlo se avisa y suma sus puntos")
	_ok(Progreso.encargos.size() == 3 and not Progreso.encargos.has(primero), "y entra otro")
	var antes := Progreso.cartas_libres() + Progreso.objetos_libres()
	var prometido: Dictionary = Progreso.premio
	Progreso.puntos_cliente = EncargosDB.coste(0)
	var dados := Progreso.cobrar_premios()
	_ok(dados == [prometido] and Progreso.nivel_cliente == 1 and Progreso.cartas_libres() + Progreso.objetos_libres() == antes + 1,
			"el nivel nuevo abre justo lo que se anunciaba")
	var vueltas := 0
	while Progreso.premio.tipo != "titulo" and vueltas < 200:
		Progreso.puntos_cliente = EncargosDB.coste(Progreso.nivel_cliente)
		Progreso.cobrar_premios()
		vueltas += 1
	_ok(Progreso.cartas_libres() == CartasDB.baraja().size() and Progreso.premio.tipo == "titulo", "se puede abrir todo, y luego solo queda la categoría (%d niveles)" % vueltas)
	Progreso.guardar()
	var guardados := Progreso.encargos.duplicate(true)
	Progreso.encargos = []
	Progreso.nivel_cliente = 0
	Progreso.cargar()
	_ok(Progreso.encargos == guardados and Progreso.nivel_cliente > 1, "se guardan entre sesiones")
	Progreso.cartas_extra = []
	Progreso.objetos_extra = []
	Progreso.nivel_cliente = 0
	Progreso.premio = {}
	Progreso.encargos = []
	Progreso.preparar_encargos()


# ------------------------------------------------------------ tratos
func _tratos() -> void:
	var azar := RandomNumberGenerator.new()
	var mal := 0
	for s in 60:
		azar.seed = s
		var o := TratosDB.ofertas(azar)
		if o.size() != 3 or o[0].id == o[1].id or not TratosDB.es_objetivo(o[2]) or TratosDB.es_objetivo(o[0]):
			mal += 1
	_ok(mal == 0, "el tablón ofrece dos mutaciones distintas y un reto")
	var plan := TratosDB.aplicar({"presupuesto": 1.0, "vida": 1.0, "vel": 1.0, "elites": 1.0}, {"id": "gigantes"})
	_ok(plan.presupuesto < 1.0 and plan.vida > 1.0 and plan.talla > 1.0, "gente grande: menos, más duros y más grandes")
	var trato := {"id": "propinas", "premio": "monedas", "hecho": false, "base": int(Progreso.contadores.get("propinas", 0))}
	_ok(not TratosDB.cumplido(trato, Progreso.contadores), "un reto empieza a cero")
	Progreso.sumar("propinas", 3)
	_ok(TratosDB.cumplido(trato, Progreso.contadores), "y se cumple al llegar")


## En los seis idiomas, lo nuevo cabe donde va.
func _textos_caben() -> void:
	var largos: Array = []
	var ancho := func(t: String) -> float: return J.fuente.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 8).x
	var lineas := func(t: String, w: float) -> int:
		return roundi(J.fuente.get_multiline_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, w, 8).y / J.fuente.get_height(8))
	for idioma in IDIOMAS:
		Idioma.actual = idioma
		for id in TratosDB.MUTACIONES.keys() + TratosDB.OBJETIVOS.keys():
			for premio in TratosDB.PREMIOS:
				var t := {"id": id, "premio": premio}
				var texto := TratosDB.nombre(t) + ("" if TratosDB.es_objetivo(t) else " (%s)" % TratosDB.descripcion(t))
				# En el papel del tablón: hasta siete líneas de texto y dos de premio.
				if (lineas.call(TratosDB.nombre(t), 114.0) + lineas.call(TratosDB.descripcion(t), 114.0) > 7
						or lineas.call(TratosDB.texto_premio(t, 5), 114.0) > 2):
					largos.append([idioma, texto])
		for id in EncargosDB.ENCARGOS:
			var e := {"id": id, "meta": EncargosDB.ENCARGOS[id].metas[2]}
			if lineas.call(EncargosDB.texto(e), 160.0) > 2 or ancho.call(EncargosDB.texto(e)) > 194.0:
				largos.append([idioma, EncargosDB.texto(e)])
		for id in Consejos.TEXTOS:
			var t := Idioma.t("LA PRÓXIMA VEZ:") + " " + Idioma.t(Consejos.TEXTOS[id]).replace("%s", "UNA CARTA LARGA")
			if lineas.call(t, 560.0) > 2:
				largos.append([idioma, t])
		for id in ManosDB.MANOS:
			if (ancho.call(ManosDB.nombre(id).to_upper()) > 176.0 or lineas.call(ManosDB.descripcion(id), 176.0) > 2
					or lineas.call(Idioma.t(ManosDB.MANOS[id].pista), 176.0) > 2):
				largos.append([idioma, id])
			if ancho.call("%s  %s" % [Idioma.t("MANO SECRETA:"), ManosDB.descripcion(id).to_upper()]) > 630.0:
				largos.append([idioma, "cartel " + id])
		for paso in Ensayo.Paso.size():
			m._ensayo._paso = paso
			var textos: Array = m._ensayo.textos()
			if ancho.call(textos[0]) > 440.0 or lineas.call(textos[1], Ensayo.CAJA.size.x - 20.0) > 2:
				largos.append([idioma, textos])
		for n in EncargosDB.CATEGORIAS.size():
			if ancho.call(Idioma.t(EncargosDB.CATEGORIAS[n])) > 168.0:
				largos.append([idioma, EncargosDB.CATEGORIAS[n]])
		if ancho.call(Idioma.t("F: GUARDAR FOTO")) > 94.0:
			largos.append([idioma, "foto"])
	Idioma.actual = "es"
	_ok(largos.is_empty(), "los textos nuevos caben en los seis idiomas %s" % [largos])


# ------------------------------------------------------------ el ensayo
func _ensayo() -> void:
	Progreso.partidas = 0
	Progreso.vistos.erase("ensayo")
	var contadores: Dictionary = Progreso.contadores.duplicate(true)
	m._menu.jugar.emit()
	m._menu.cerrar()
	await _esperar(3)
	var e = m._ensayo
	_ok(e.visible and J.ensayo and not paused and not m._seleccion.visible, "la primera vez, JUGAR lleva al ensayo")
	_ok(not load("res://scripts/guardado.gd").hay_partida(), "que no se guarda como partida")
	m.jugador.position += Vector2(60, 0)
	await _esperar(2)
	m.jugador.position += Vector2(60, 0)
	await _esperar(70)
	_ok(e._paso == e.Paso.ATACAR and m._horda.enemigos.size() == 3, "moverse pasa a atacar, con tres muñecos")
	m.lanzar_ordago()
	m.lanzar_ordago()
	_ok(J.ordagos == 0, "se gastan los dos órdagos antes de tiempo")
	var t := 0
	while e._paso == e.Paso.ATACAR and t < 3000:
		await physics_frame
		t += 1
	_ok(e._paso == e.Paso.RODAR, "el personaje los tumba él solo (%.1f s)" % (t / 60.0))
	J.marcar_voltereta(0)
	await _esperar(70)
	_ok(e._paso == e.Paso.MEJORA and e._total() == 5, "la carta nueva, mal puesta, no hace nada")
	J.mover_carta(1, 0)
	await _esperar(70)
	_ok(e._paso == e.Paso.MULTIPLICA and e._total() == 8, "delante del ataque, sí")
	_ok(m._barra.puede_ordenar(), "y las cartas se pueden ordenar de verdad")
	J.mover_carta(0, 2)
	await _esperar(70)
	_ok(e._paso == e.Paso.PELEA and e._total() == 16, "el multiplicador al final: 16")
	t = 0
	while e._paso == e.Paso.PELEA and t < 4000:
		await physics_frame
		t += 1
	_ok(e._paso == e.Paso.ORDAGO, "se gana la pelea (%.1f s)" % (t / 60.0))
	await _esperar(5)
	_ok(m._ataques.balas_enemigas_cerca(m.jugador.position, 700.0) > 10, "llegan balas")
	_ok(J.ordagos == 1, "y uno de regalo, que no quedaban")
	t = 0
	for vez in 3:  # las cartas tumban a los muñecos antes de que se lance: la pelea tiene que seguir
		for enemigo in m._horda.enemigos.duplicate():
			m._horda.danar(enemigo, 9999.0, Vector2.ZERO)
		await _esperar(200)
	_ok(m.en_combate and not m._horda.enemigos.is_empty() and e._paso == e.Paso.ORDAGO, "sin muñecos, vienen otros")
	m.lanzar_ordago()
	await _esperar(70)
	_ok(e._paso == e.Paso.TRAMPA and J.vida == J.vida_max, "el órdago las borra, y no se ha perdido vida")
	t = 0
	while not m._trampas.se_puede_acusar() and t < 300:
		await physics_frame
		t += 1
	_ok(m._trampas.se_puede_acusar(), "entra el guante a por las monedas")
	t = 0
	while m._trampas.se_puede_acusar() and t < 600:
		await physics_frame
		t += 1
	await _esperar(90)
	_ok(e._paso == e.Paso.TRAMPA and m._trampas.se_puede_acusar(), "si se le escapa, vuelve")
	await _tecla(KEY_T)
	t = 0
	while e._paso == e.Paso.TRAMPA and t < 200:
		await physics_frame
		t += 1
	_ok(e._paso == e.Paso.FIN and not m._trampas.de_ensayo, "con la T se la pilla y se acaba")
	await _esperar(320)
	_ok(not e.visible and not J.ensayo and m._seleccion.visible and Progreso.visto("ensayo", "hecho"), "al acabar, a elegir personaje")
	_ok(Progreso.contadores == contadores and Progreso.partidas == 0, "y no ha contado para nada")
	m._seleccion.visible = false
	m._menu.jugar.emit()
	_ok(m._seleccion.visible and not J.ensayo, "la segunda vez, JUGAR ya va directo")
	m._seleccion.visible = false
	m.empezar_ensayo()
	await _esperar(3)
	await _tecla(KEY_ESCAPE)
	_ok(not e.visible and m._seleccion.visible, "Esc lo salta en cualquier momento")
	m._seleccion.visible = false


# ------------------------------------------------------------ en la partida
func _sala_normal() -> void:
	for c in m.salas:
		if m.salas[c].tipo == 1 and not m.salas[c].limpia and not m.salas[c].has("raro"):
			m.entrar_sala(c, Vector2i.ZERO)
			return


func _mano_en_partida() -> void:
	Progreso.vistos.erase("manos")
	m.empezar_partida("tahur", 0)
	m.jugador.invulnerable = true
	_emitidas = []
	J.mano_secreta.connect(func(id, nueva, _i): _emitidas.append([id, nueva]))
	J.cartas = ["molotov", "botella", "corcho", "", ""]
	J.cartas_cambiadas.emit()
	_sala_normal()
	await _esperar(90)
	_ok(_emitidas == [["barra_libre", true]] and Progreso.visto("manos", "barra_libre"), "la mano se descubre al jugarla, una vez: %s" % [_emitidas])
	_ok(J.mejor_fila.has("corcho"), "la fila del mejor combo queda apuntada")
	await _esperar(500)
	_ok(J.dano_total > 0.0 and J.dano_cartas.size() >= 2, "el daño se apunta a cada carta: %s" % [J.dano_cartas])
	var suma := 0.0
	for id in J.dano_cartas:
		suma += J.dano_cartas[id]
	_ok(suma <= J.dano_total + 0.01, "y nunca suma más que el total")
	m._selector.abrir(["rayo"], "X")
	_ok(m._selector._completan == [""], "una carta que no completa nada no brilla")
	J.cartas = ["molotov", "botella", "", "", ""]
	m._selector.abrir(["corcho", "rayo"], "X")
	_ok(m._selector._completan == ["barra_libre", ""], "la que completa una mano, sí")
	m._selector.cerrar()


func _tablon() -> void:
	Progreso.partidas = 0
	m.empezar_partida("tahur", 0)
	await _esperar(3)
	_ok(not _hay_tablon(), "en la primera partida de la vida no hay tablón")
	Progreso.partidas = 3
	m.empezar_reto()
	await _esperar(3)
	_ok(not _hay_tablon() and J.trato.is_empty(), "ni en el reto diario")
	m.empezar_partida("tahur", 0)
	await _esperar(3)
	_ok(_hay_tablon(), "en las demás, en la primera sala")
	m.jugador.position = Tablon.SITIO
	await _esperar(4)
	_ok(m._panel.visible and m._panel._tipo == "tablon" and m._panel._botones.size() == 4, "al tocarlo, tres tratos y no firmar")
	m._panel._botones[0].accion.call()
	await _esperar(3)
	_ok(not paused and TratosDB.MUTACIONES.has(J.trato.id) and not _hay_tablon(), "firmar uno lo pone en marcha y quita el tablón")
	var volcado: Dictionary = J.volcar()
	_ok(volcado.trato == J.trato, "y se guarda con la partida")
	J.trato = {"id": "gigantes", "premio": "objeto", "hecho": false}
	m.jugador.invulnerable = true
	_sala_normal()
	await _esperar(80)
	_ok(m._horda.enemigos.any(func(e): return e.scale.x > 1.2), "gente grande: se nota en la sala")
	m._horda.limpiar()
	J.trato = {"id": "propinas", "premio": "monedas", "hecho": false, "base": int(Progreso.contadores.get("propinas", 0)) - 3}
	var oro: int = J.oro
	m._tablon.al_limpiar(false)
	_ok(J.trato.hecho and J.oro == oro + TratosDB.monedas(1), "un reto cumplido se paga en el acto")
	m._tablon.al_limpiar(false)
	_ok(J.oro == oro + TratosDB.monedas(1), "una sola vez")
	J.trato = {"id": "polvora", "premio": "carta", "hecho": false}
	m._tablon.limpiar()
	for _i in 400:
		m._tablon.al_morir(Sala.CENTRO, "ficha")
	_ok(m._tablon._polvora.size() == 12, "la pólvora tiene tope (%d)" % m._tablon._polvora.size())
	await _esperar(60)
	_ok(m._tablon._polvora.is_empty(), "y acaba de estallar")
	m._bajar_piso()
	_ok(J.trato.is_empty(), "al bajar de piso, el trato caduca")


func _hay_tablon() -> bool:
	return m._recogibles.get_children().any(func(r): return r.datos.has("tablon") and not r.is_queued_for_deletion())


func _raros() -> void:
	var salen := 0
	var azar := RandomNumberGenerator.new()
	azar.seed = 5
	Progreso.ultima_fila = ["bala", "as_picas"]
	for _i in 400:
		var salas := GeneradorMazmorra.generar(azar, 13)
		m._tablon.al_generar_piso(salas)
		if salas.values().any(func(s): return s.has("raro") or PanelEvento.APARTE.has(s.get("evento", ""))):
			salen += 1
	_ok(salen > 12 and salen < 50, "los encuentros raros salen en un 7 %% de los pisos (%d de 400)" % salen)
	# El fantasma da una carta de la última partida, aunque esté bloqueada.
	J.cartas = ["bala", "afilar", "", "", ""]
	m._panel.abrir("fantasma")
	_ok(m._panel._botones.size() == 3, "el fantasma ofrece las dos con las que caíste")
	m._panel._botones[0].accion.call()
	_ok(m._panel._carta == "as_picas", "primero la mejor")
	m._panel._cerrar()
	await _esperar(2)
	_ok(J.cartas.has("as_picas"), "y te la quedas")
	J.cartas = ["bala", "afilar", "", "", ""]
	m._panel.abrir("coleccionista")
	m._panel._botones[0].accion.call()
	_ok(not J.cartas.has("afilar") and J.cartas.any(func(c): return c != "" and CartasDB.CARTAS[c].rareza == 2), "el coleccionista cambia la peor por una legendaria: %s" % [J.cartas])
	m._panel._cerrar()
	paused = false
	for c in m.salas:
		if m.salas[c].tipo == 1 and not m.salas[c].limpia:
			m.salas[c]["raro"] = "oro"
			m.entrar_sala(c, Vector2i.ZERO)
			break
	await _esperar(80)
	_ok(m._horda.enemigos.size() > 0 and m._horda.enemigos.all(func(e): return e.tipo == "ficha_oro"), "la noche de suerte solo trae fichas de oro")
	m._horda.limpiar()


func _enfado() -> void:
	m.empezar_partida("tahur", 0)
	m.jugador.invulnerable = true
	for c in m.salas:
		if m.salas[c].tipo == 4:
			m.entrar_sala(c, Vector2i.ZERO)
			break
	await _esperar(60)
	var veces: Array = []
	var jefe = m._horda.jefe
	jefe.enfurecido.connect(func(): veces.append(1))
	jefe.vida = jefe.vida_max * 0.45
	await _esperar(90)
	_ok(veces.size() == 1, "el jefe se enfada una sola vez al bajar de media vida")


# ------------------------------------------------------------ el parte del final
func _parte() -> void:
	Progreso.mejor_partida = {}
	Progreso.partidas = 3
	m.empezar_partida("tahur", 0)
	J.cartas = ["doble_nada", "bala", "", "", ""]
	J.dano_cartas = {"bala": 300.0, "rayo": 500.0}
	J.dano_total = 1000.0
	J.salas_total = 4
	J.mejor_fila = ["bala", "rayo"]
	J.vida = 1
	m.jugador.invulnerable = false
	m.jugador.recibir_golpe(1, {"tipo": "jefe", "id": "pez"})
	await _esperar(2)
	var p = m._pantalla
	_ok(p.visible and p._cartas.size() == 2 and is_equal_approx(p._cartas[0].parte, 0.5), "las cartas, de más a menos daño y con su parte")
	_ok(p._nombre_causa == "EL PEZ ROJO" and p._tex_causa != null, "quién te ha ganado: %s" % p._nombre_causa)
	_ok(p._consejo.begins_with("DOBLE O NADA"), "el consejo es de esta partida: %s" % p._consejo)
	_ok(p.anterior.is_empty() and Progreso.mejor_partida.salas == 4, "la primera partida se queda como la mejor")
	_ok(Progreso.ultima_fila == ["doble_nada", "bala"], "y la fila queda para el fantasma")
	for tipo in ["enemigo", "jefe"]:
		for id in (Enemigo.TIPOS if tipo == "enemigo" else PersonajesDB.JEFES):
			J.ultima_causa = {"tipo": tipo, "id": id}
			p._preparar_causa()
			if p._nombre_causa == Idioma.t("UNA BALA PERDIDA") or p._tex_causa.get_width() % p._marcos_causa != 0:
				_ok(false, "el parte sabe dibujar a %s" % id)
	p.visible = false
	m.empezar_partida("tahur", 0)
	J.salas_total = 2
	m._acabar(false)
	_ok(int(p.anterior.salas) == 4 and Progreso.mejor_partida.salas == 4, "una peor se compara y no la pisa")
	_ok(Progreso.mas_lejos({"gano": true, "salas": 1, "tiempo": 9, "dano": 1}, {"gano": false, "salas": 9, "tiempo": 9, "dano": 9}),
			"ganar vale más que durar")
	p.visible = false


## Lo que llega de otro ordenador se limpia antes de usarlo.
func _parte_del_invitado() -> void:
	J.recibir_parte({"dano_cartas": {"bala": 20.0, "no_existe": 9.0, "rayo": "x"}, "dano_total": 50.0,
		"mejor_fila": ["bala", 3, "nada"], "salas_total": 7, "ultima_causa": {"tipo": "jefe", "id": "pez", "rango": "x"}})
	_ok(J.dano_cartas == {"bala": 20.0} and J.mejor_fila == ["bala"] and J.salas_total == 7 and J.ultima_causa.rango == 0,
			"el parte del anfitrión llega limpio")
	J.recibir_parte({"dano_cartas": 5, "ultima_causa": [1]})
	_ok(J.dano_cartas.is_empty() and J.ultima_causa.is_empty(), "y uno roto no rompe nada")
