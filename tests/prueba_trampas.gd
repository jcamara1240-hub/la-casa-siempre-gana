extends "res://tests/base.gd"
## Las trampas de la casa (el guante, acusar, deshacer, la multa) y la última apuesta.
##   godot --headless --fixed-fps 60 --path . -s res://tests/prueba_trampas.gd

# Se cargan ya en marcha: nombran a Juego y se compilarían antes que los autoloads.
var T: GDScript
var U: GDScript
var J: Node
var m


func _esperar(n: int) -> void:
	for _i in n:
		await physics_frame


func _correr() -> void:
	J = root.get_node("Juego")
	load("res://scripts/online.gd").rutas_al_crear = ["user://no_existe_online.cfg"]
	T = load("res://scripts/trampas.gd")
	U = load("res://scripts/ultima_apuesta.gd")
	m = load("res://scenes/main.tscn").instantiate()
	root.add_child(m)
	m._menu.cerrar()
	await _probar_faenas()
	await _probar_oleada()
	await _probar_precio()
	await _probar_acusar()
	_probar_donde_no()
	await _probar_apuesta()
	_terminar()


## Una sala normal, con el combate en marcha y nadie que moleste.
func _sala() -> void:
	J.trampas_activas = false
	m.empezar_partida("tahur", 0)
	m.jugador.invulnerable = true
	for c in m.salas:
		if m.salas[c].tipo == 1 and m.salas[c].get("raro", "") == "":
			m.entrar_sala(c, Vector2i.ZERO)
			break
	await _esperar(100)
	J.trampas_activas = true


func _preparar(tipo: String) -> void:
	await _sala()
	J.cartas = ["recortada", "tommy", "propina", "bala", ""]
	J.oro = 30
	J.poner_bote(3)
	m._trampas.limpiar()
	m._trampas.tipo = tipo
	m._trampas._empezar()


func _probar_faenas() -> void:
	for tipo in ["cartas", "monedas", "bote"]:
		await _preparar(tipo)
		var fila: Array = J.cartas.duplicate()
		var antes: float = Combo.resolver(fila, J.contexto_combo(false, 0)).total
		_ok(m._trampas.fase == T.Fase.ENTRA, "%s: el guante entra antes de hacer nada" % tipo)
		_ok(J.oro == 30 and J.bote == 3, "%s: mientras entra no ha tocado nada" % tipo)
		await _esperar(75)
		match tipo:
			"cartas":
				_ok(J.cartas != fila, "cartas: cambia dos de sitio")
				var ahora: Dictionary = J.contexto_combo(false, 0)  # las dos filas, con lo mismo alrededor
				_ok(Combo.resolver(J.cartas, ahora).total < Combo.resolver(fila, ahora).total, "cartas: y a peor")
			"monedas": _ok(J.oro < 30, "monedas: sisa")
			"bote": _ok(J.bote == 2, "bote: baja un paso")
		_ok(m._trampas.se_puede_acusar(), "%s: después de la faena aún hay tiempo" % tipo)
		var oro_antes: int = J.oro
		_ok(m._trampas.acusar(m.jugador), "%s: se la pilla" % tipo)
		_ok(J.oro > maxi(oro_antes, 30), "%s: la casa paga" % tipo)
		_ok(J.cartas == fila and J.bote >= 3, "%s: y todo vuelve a su sitio" % tipo)
	# Si cambias la fila mientras llega el guante, nunca te la deja mejor de lo que estaba.
	await _preparar("cartas")
	J.cartas = ["propina", "tommy", "recortada", "bala", ""]
	var movida: float = Combo.resolver(J.cartas, J.contexto_combo(false, 0)).total
	await _esperar(75)
	_ok(Combo.resolver(J.cartas, J.contexto_combo(false, 0)).total <= movida, "cartas: mover la fila no la arregla")
	# Sin acusar, se queda como la dejó.
	await _preparar("bote")
	for _i in 420:  # si algo para la partida (una frase, un aviso), la ventana también se para
		paused = false
		await _esperar(1)
	_ok(J.trampas_pilladas == 0 and not m._trampas.se_puede_acusar(), "pasado el rato ya no se la puede pillar")


func _probar_oleada() -> void:
	await _sala()
	m._oleadas.clear()
	m._por_nacer.clear()
	m._trampas.limpiar()
	m._trampas.tipo = "oleada"
	m._trampas.fase = T.Fase.ESPERA
	m._horda.limpiar()
	await _esperar(5)
	_ok(m.en_combate and m._por_nacer.size() + m._horda.enemigos.size() > 0, "oleada: entra una de más")
	m._trampas.acusar(m.jugador)
	await _esperar(30)
	_ok(not m.en_combate, "oleada: al pillarla se van y la sala queda limpia")


func _probar_precio() -> void:
	await _sala()
	J.trampas_hechas = 1
	J.oro = 99
	for c in m.salas:
		if m.salas[c].tipo == m.TIPO.TIENDA:
			m.entrar_sala(c, Vector2i.ZERO)
			break
	await _esperar(40)
	var r = null
	var Rec: GDScript = load("res://scripts/recogible.gd")
	for x in m._recogibles.get_children():
		if x.clase == Rec.Clase.ARTICULO and not x.is_queued_for_deletion():
			r = x
			break
	_ok(r != null, "precio: hay algo en la tienda")
	var datos: Dictionary = r.datos
	var precio := int(datos.precio)
	m._trampas.limpiar()
	m._trampas.tipo = "precio"
	m._trampas._antes = {"articulo": r}
	m._trampas._entrar(true)
	await _esperar(75)
	_ok(int(datos.precio) > precio, "precio: sube")
	m._trampas.acusar(m.jugador)
	_ok(int(datos.precio) == maxi(1, precio / 2), "precio: al pillarla, a mitad")
	# Si ya lo habías comprado con el recargo, te devuelven la diferencia.
	m._trampas.limpiar()
	m._trampas.tipo = "precio"
	m._trampas._antes = {"datos": {"precio": 32, "vendido": true}, "precio": 20}
	m._trampas._ventana = 1.0
	J.oro = 0
	m._trampas._deshacer()
	_ok(J.oro == 22, "precio: lo comprado de más se devuelve")


func _probar_acusar() -> void:
	await _sala()
	m._trampas.limpiar()
	m._trampas._frio = 0.0
	J.oro = 20
	_ok(not m._trampas.acusar(m.jugador) and J.oro == 14, "acusar sin motivo cuesta %d" % T.MULTA)
	m._trampas.acusar(m.jugador)
	_ok(J.oro == 14, "y aporrear la tecla no cobra dos veces")
	J.oro = 0
	m._trampas._frio = 0.0
	m._trampas.acusar(m.jugador)
	_ok(J.oro == 0, "sin monedas no se queda a deber")


func _probar_donde_no() -> void:
	for campo in ["diario", "desfile", "ensayo"]:
		J.set(campo, true)
		J.ultima_apuesta_activa = true
		J.apuesta_jugada = false
		_ok(not T.hay(), "%s: sin trampas" % campo)
		_ok(not U.se_puede(), "%s: sin última apuesta" % campo)
		J.set(campo, false)
	_ok(J.CAMPOS_PARTIDA.has("apuesta_jugada"), "la apuesta gastada se guarda con la partida")


func _caer() -> void:
	await _sala()
	J.trampas_activas = false
	J.ultima_apuesta_activa = true
	m.jugador.invulnerable = false
	J.poner_vida(0, 0, J.vida_max)
	m._perder()


func _probar_apuesta() -> void:
	var a = m._apuesta
	for i in 300:  # el reparto siempre es justo
		a.repartir()
		if not (a.mias.max() > a.suya and a.mias.min() < a.suya and not a.mias.has(a.suya)):
			_ok(false, "reparto raro: %s contra %d" % [a.mias, a.suya])
			break
	await _caer()
	_ok(a.visible and paused, "al caer se abre la última apuesta")
	a.suya = 8
	a.mias = [12, 3, 5]
	a._ir_a(U.Fase.ELEGIR)
	a.elegir(0)
	await _esperar(260)
	_ok(not a.visible and not paused, "ganar te devuelve a la partida")
	_ok(J.vida == 1, "con medio corazón")
	_ok(J.apuesta_jugada and not U.se_puede(), "y ya no hay otra")
	m._perder()
	await _esperar(5)
	_ok(not a.visible, "la segunda vez no se ofrece")

	await _caer()
	a.suya = 8
	a.mias = [12, 3, 5]
	a._ir_a(U.Fase.ELEGIR)
	a.elegir(1)
	await _esperar(260)
	_ok(not a.visible and not a.gana, "con una más baja, pierdes")
	_ok(m._pantalla.visible, "y sale el final de siempre")
	paused = false
