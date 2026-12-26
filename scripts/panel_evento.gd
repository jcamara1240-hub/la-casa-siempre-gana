class_name PanelEvento
extends Control
## Las salas de evento: trileros, doble o nada, prestamista, barra... Aquí va lo que pasa y los botones;
## lo que se ve lo pinta EscenaEvento con estos mismos datos.

signal cerrado(carta: String)

enum Fase { MENU, ENSENAR, MEZCLA, ELEGIR, RESULTADO, LANZANDO, FIN, ABRIENDO }

const TIPOS := ["trileros", "doble_nada", "prestamista", "barra", "mendigo", "caja_fuerte"]
## Los que no se reparten como los demás: el tablón está en la primera sala de cada piso, y a los
## otros dos te los encuentras muy de vez en cuando (Tablon).
const APARTE := ["tablon", "fantasma", "coleccionista"]
const APUESTAS := [5, 10, 20]
const APUESTAS_TRILEROS := [3, 6, 10]  # quien no pierde de vista la moneda gana siempre: menos en juego
const PAGO_TRILEROS := 2.5
const RONDAS_TRILEROS := 3
## Por ronda: cuántos cruces hace y lo que tarda en cada uno. Al final de cada ronda aprieta más.
const CRUCES_TRILEROS := [9, 12, 16]
const RITMO_TRILEROS := [0.24, 0.18, 0.135]
const APRETON := 0.8  # el último tercio de los cruces
const AMAGO := 0.3  # probabilidad de que dos copas hagan como que se cruzan y vuelvan
const PROB_DOBLAR := 0.47
const MAX_DOBLES := 5
const X_COPAS := [380.0, 475.0, 570.0]
const TIEMPO_MONEDA := 1.1  # lo que está en el aire
const TIEMPO_CAJA := 1.5  # lo que tarda en abrirse la caja fuerte

var _tipo := ""
var _fase := Fase.MENU
var _texto := ""
var _botones: Array = []
var _sobre := -1
var _reloj := 0.0
var _rondas := 0
var _apuesta := 0
var _pote := 0
var _dobles := 0
var _usos := 0
var _carta := ""
var _copas := [0.0, 1.0, 2.0]  # en qué hueco está cada copa
var _bola := 1
var _revelar := -1
var _mezclas := 0
var _ritmo := 0.3
var _amago := false  # este cruce es de mentira
var _a := 0
var _b := 1
var _copa_mando := -1  # con el mando: el hueco (0, 1 o 2) de la copa señalada
var _gesto := 0  # sube cada vez que quien te atiende hace lo suyo (sirve, saca los billetes...)
var _contento := false  # al acabar el doble o nada: si te has ido cobrando
var _premio := {}  # lo que te llevas, para enseñarlo: clase (oro, carta, objeto, corazon, trampa), id y n
var _caja := -1  # la caja fuerte elegida
var _cartas: Array = []  # las que te enseñan para elegir, una por botón
var _notas: Array = []  # los papeles del tablón, uno por botón
var _seguro := 0.0  # al abrirse, un instante sin aceptar con el mando (ver Selector)
## El azar de los juegos de la sala. Sale de la semilla de la sala: en el reto diario la misma
## jugada da el mismo resultado a todo el mundo (y recargar la partida no cambia la suerte).
var _azar := RandomNumberGenerator.new()


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	size = Vector2(640, 304)
	visible = false
	var escena := EscenaEvento.new()
	escena.p = self
	add_child(escena)


func abrir(tipo: String, azar: RandomNumberGenerator = null) -> void:
	_tipo = tipo
	if azar != null:
		_azar = azar
	else:
		_azar.randomize()
	_carta = ""
	_rondas = 0
	_usos = 0
	_pote = 0
	_dobles = 0
	_revelar = -1
	_caja = -1
	_contento = false
	_copas = [0.0, 1.0, 2.0]
	_seguro = Selector.SEGURO_MANDO
	visible = true
	_menu_inicial()


func _boton(texto: String, accion: Callable, activo := true) -> void:
	_botones.append({"texto": texto, "accion": accion, "activo": activo})
	# Con el mando, el cursor empieza en el primer botón que se puede pulsar.
	if Mando.activo and activo and (_sobre == -1 or not _botones[_sobre].activo):
		_sobre = _botones.size() - 1


func _salir() -> void:
	_boton(Idioma.t("MARCHARSE"), _cerrar)


func _cerrar() -> void:
	Sonido.tocar("clic")
	visible = false
	cerrado.emit(_carta)


func _ir_a(fase: Fase, texto: String) -> void:
	_fase = fase
	_texto = texto
	_botones.clear()
	_cartas = []
	_notas = []
	_premio = {}
	_sobre = -1
	_copa_mando = -1


func _titulo() -> String:
	match _tipo:
		"trileros": return Idioma.t("LOS TRILEROS")
		"doble_nada": return Idioma.t("DOBLE O NADA")
		"prestamista": return Idioma.t("EL PRESTAMISTA")
		"mendigo": return Idioma.t("EL MENDIGO")
		"caja_fuerte": return Idioma.t("LA CAJA FUERTE")
		"tablon": return Idioma.t("EL TABLÓN")
		"fantasma": return Idioma.t("TU FANTASMA")
		"coleccionista": return Idioma.t("EL COLECCIONISTA")
	return Idioma.t("LA BARRA")


func _menu_inicial() -> void:
	match _tipo:
		"trileros":
			_ir_a(Fase.MENU, Idioma.t("SIGUE LA MONEDA. SI ACIERTAS, COBRAS DOS VECES Y MEDIA."))
			_botones_apuesta(_apostar_trileros, APUESTAS_TRILEROS)
		"doble_nada":
			_ir_a(Fase.MENU, Idioma.t("PON TUS MONEDAS Y VE DOBLANDO. SI FALLAS, LO PIERDES TODO."))
			_botones_apuesta(_apostar_doble)
		"prestamista":
			_menu_prestamista()
		"barra":
			_menu_barra()
		"mendigo":
			_ir_a(Fase.MENU, Idioma.t("UNA AYUDITA, QUE SE LO DEVUELVO EN LA PRÓXIMA MANO."))
			_boton(Idioma.t("DAR 10 MONEDAS"), _dar_mendigo, Juego.oro_de() >= 10)
			_salir()
		"caja_fuerte":
			_ir_a(Fase.MENU, Idioma.t("TRES CAJAS Y UNA SOLA LLAVE. NO TODAS TRAEN COSAS BUENAS."))
			for i in 3:
				_boton(Idioma.t("ABRIR LA CAJA %s") % "ABC"[i], _elegir_caja.bind(i))
			_salir()
		"tablon":
			_menu_tablon()
		"fantasma":
			_menu_fantasma()
		"coleccionista":
			_menu_coleccionista()


func _botones_apuesta(accion: Callable, cantidades := APUESTAS) -> void:
	for cantidad in cantidades:
		_boton(Idioma.t("APOSTAR %d") % cantidad, accion.bind(cantidad), Juego.oro_de() >= cantidad)
	_salir()


# ---------------------------------------------------------------- trileros
func _apostar_trileros(cantidad: int) -> void:
	Juego.gastar_oro(cantidad)
	Sonido.tocar("clic")
	_apuesta = cantidad
	_bola = _azar.randi() % 3
	_revelar = _bola
	_ir_a(Fase.ENSENAR, Idioma.t("MIRA BIEN..."))
	_reloj = 0.9


func _empezar_mezcla() -> void:
	_revelar = -1
	_mezclas = CRUCES_TRILEROS[_ronda_trileros()]
	_ir_a(Fase.MEZCLA, Idioma.t("MEZCLANDO..."))
	_siguiente_cruce()


func _ronda_trileros() -> int:
	return clampi(_rondas, 0, CRUCES_TRILEROS.size() - 1)


func _siguiente_cruce() -> void:
	var ronda := _ronda_trileros()
	# Sin compás fijo, que no se le coja el tranquillo.
	_ritmo = RITMO_TRILEROS[ronda] * _azar.randf_range(0.85, 1.15)
	if _mezclas <= CRUCES_TRILEROS[ronda] / 3:
		_ritmo *= APRETON
	_mezclas -= 1
	_reloj = _ritmo
	_amago = _azar.randf() < AMAGO
	_a = _azar.randi() % 3
	_b = (_a + 1 + _azar.randi() % 2) % 3
	Sonido.tocar("mezclar")


func _terminar_cruce() -> void:
	if _amago:
		return
	var t: float = _copas[_a]
	_copas[_a] = _copas[_b]
	_copas[_b] = t


func _elegir(copa: int) -> void:
	_revelar = copa
	_rondas += 1
	var acierto := copa == _bola
	if acierto:
		var premio := floori(_apuesta * PAGO_TRILEROS)
		Juego.ganar_oro(premio)
		Juego.marcar_logro("trilero")
		Sonido.tocar("ganar")
		_ir_a(Fase.RESULTADO, Idioma.t("¡BIEN VISTO! COBRAS %d.") % premio)
	else:
		Sonido.tocar("perder")
		_ir_a(Fase.RESULTADO, Idioma.t("LA CASA SIEMPRE GANA."))
	if _rondas < RONDAS_TRILEROS:
		_boton(Idioma.t("OTRA RONDA"), _otra_ronda)
	_salir()


func _otra_ronda() -> void:
	_revelar = -1
	_menu_inicial()


# ---------------------------------------------------------------- doble o nada
func _apostar_doble(cantidad: int) -> void:
	Juego.gastar_oro(cantidad)
	Sonido.tocar("clic")
	_pote = cantidad
	_menu_doble(Idioma.t("EN JUEGO: %d") % _pote)


func _menu_doble(texto: String) -> void:
	_ir_a(Fase.MENU, texto)
	_boton(Idioma.t("DOBLAR"), _lanzar, _dobles < MAX_DOBLES)
	_boton(Idioma.t("COBRAR %d") % _pote, _cobrar)


func _lanzar() -> void:
	Sonido.tocar("mezclar")
	_ir_a(Fase.LANZANDO, Idioma.t("LA MONEDA ESTÁ EN EL AIRE..."))
	_reloj = TIEMPO_MONEDA


func _resolver_lanzamiento() -> void:
	if _azar.randf() < PROB_DOBLAR:
		_pote *= 2
		_dobles += 1
		if _dobles >= MAX_DOBLES:
			Juego.marcar_logro("doble_cinco")
		Sonido.tocar("ganar")
		_menu_doble(Idioma.t("¡CARA! EN JUEGO: %d") % _pote)
	else:
		_pote = 0
		Sonido.tocar("perder")
		_ir_a(Fase.FIN, Idioma.t("CRUZ. LO HAS PERDIDO TODO."))
		_salir()


func _cobrar() -> void:
	Juego.ganar_oro(_pote)
	Sonido.tocar("comprar")
	_ir_a(Fase.FIN, Idioma.t("TE LLEVAS %d MONEDAS.") % _pote)
	_contento = true
	_pote = 0
	_salir()


# ---------------------------------------------------------------- prestamista
func _menu_prestamista() -> void:
	_ir_a(Fase.MENU, Idioma.t("YO SIEMPRE TENGO DINERO. OTRA COSA ES LO QUE ME DES A CAMBIO."))
	_boton(Idioma.t("VENDER UN CORAZÓN: +30 MONEDAS"), _vender_corazon, Juego.vida_max_titular() > 2)
	_boton(Idioma.t("PRÉSTAMO: +40 AHORA, DEBES 60 AL BAJAR DE PISO"), _prestamo, Juego.deuda == 0)
	_salir()


func _vender_corazon() -> void:
	Juego.vender_corazon()
	Sonido.tocar("comprar")
	_ir_a(Fase.FIN, Idioma.t("UN PLACER HACER NEGOCIOS."))
	_dar({"clase": "oro", "n": 30})
	_salir()


func _prestamo() -> void:
	Juego.pedir_prestamo()
	Sonido.tocar("comprar")
	_ir_a(Fase.FIN, Idioma.t("SI NO PAGAS, TE COBRO UN CORAZÓN."))
	_dar({"clase": "oro", "n": 40})
	_salir()


# ---------------------------------------------------------------- mendigo y caja fuerte
func _dar_mendigo() -> void:
	Juego.gastar_oro(10)
	Juego.marcar_logro("mendigo")
	var objeto := Juego.robar_objeto([], _azar) if _azar.randf() < 0.5 else ""
	if objeto != "":
		Juego.dar_objeto(objeto)
		Sonido.tocar("objeto")
		_ir_a(Fase.FIN, Idioma.t("A CAMBIO TE DA ESTO: %s.") % ObjetosDB.nombre(objeto).to_upper())
		_dar({"clase": "objeto", "id": objeto})
	else:
		Sonido.tocar("clic")
		_ir_a(Fase.FIN, Idioma.t("TE LO AGRADECE MUCHO. Y YA ESTÁ."))
		_gesto += 1
	_salir()


## Se gira la rueda y la puerta tarda un poco: lo de dentro se sabe cuando se abre.
func _elegir_caja(i: int) -> void:
	_caja = i
	Sonido.tocar("rodillo")
	_ir_a(Fase.ABRIENDO, Idioma.t("CLIC... CLIC... CLIC..."))
	_reloj = TIEMPO_CAJA


func _abrir_caja() -> void:
	var texto := ""
	var premio := {}
	match _azar.randi() % 3:
		0:
			Juego.ganar_oro(25)
			premio = {"clase": "oro", "n": 25}
			Sonido.tocar("ganar")
			texto = Idioma.t("DENTRO HAY 25 MONEDAS.")
		1:
			_carta = Juego.robar_cartas(1, 1.0, _azar)[0]
			premio = {"clase": "carta", "id": _carta}
			Sonido.tocar("carta_coger")
			texto = Idioma.t("DENTRO HAY UNA CARTA: %s.") % CartasDB.nombre(_carta).to_upper()
		_:
			premio = {"clase": "trampa", "n": -(Juego.oro_de() / 2)}
			Juego.gastar_oro(Juego.oro_de() / 2)
			Sonido.tocar("perder")
			texto = Idioma.t("ERA UNA TRAMPA: PIERDES LA MITAD DE TUS MONEDAS.")
	_ir_a(Fase.FIN, texto)
	_dar(premio)
	_salir()


## Lo que se enseña en grande, con quien te lo da haciendo su gesto.
func _dar(premio: Dictionary) -> void:
	_premio = premio
	_gesto += 1


# ---------------------------------------------------------------- el tablón
func _menu_tablon() -> void:
	_ir_a(Fase.MENU, Idioma.t("FIRMA UNO PARA ESTE PISO, O NINGUNO. SE COBRA AL CUMPLIRLO O AL CAER EL JEFE."))
	for trato in TratosDB.ofertas(_azar):
		var texto := TratosDB.nombre(trato)
		if not TratosDB.es_objetivo(trato):
			texto += " (%s)" % TratosDB.descripcion(trato)
		_boton("%s: %s" % [texto, TratosDB.texto_premio(trato, Juego.piso)], _firmar.bind(trato))
		_notas.append({"titulo": TratosDB.nombre(trato), "desc": TratosDB.descripcion(trato),
			"objetivo": TratosDB.es_objetivo(trato), "premio": trato.premio,
			"pago": TratosDB.texto_premio(trato, Juego.piso)})
	_boton(Idioma.t("NO FIRMAR NADA"), _cerrar)


func _firmar(trato: Dictionary) -> void:
	if TratosDB.es_objetivo(trato):
		trato["base"] = int(Progreso.contadores.get(TratosDB.OBJETIVOS[trato.id].clave, 0))
	Juego.trato = trato
	Sonido.tocar("comprar")
	_cerrar()


# ---------------------------------------------------------------- los encuentros raros
## El de tu última partida: te deja una de las cartas con las que cayó, aunque no la hayas visto
## salir en esta.
func _menu_fantasma() -> void:
	_ir_a(Fase.MENU, Idioma.t("SOY TÚ, LA ÚLTIMA VEZ. LLÉVATE UNA CARTA: A MÍ YA NO ME SIRVEN."))
	var cartas: Array = []
	for id in Progreso.ultima_fila:
		if CartasDB.CARTAS.has(id) and not CartasDB.es_de_jefe(id) and not cartas.has(id):
			cartas.append(id)
	cartas.sort_custom(func(a, b): return CartasDB.CARTAS[a].rareza > CartasDB.CARTAS[b].rareza)
	for id in cartas.slice(0, 3):
		_boton(CartasDB.nombre(id).to_upper(), _llevarse.bind(id), not Juego.carta_al_tope(id))
		_cartas.append(id)
	_salir()


func _llevarse(id: String) -> void:
	_carta = id
	Sonido.tocar("carta_coger")
	_ir_a(Fase.FIN, Idioma.t("ESTA VEZ, LLEGA MÁS LEJOS."))
	_dar({"clase": "carta", "id": id})
	_salir()


## Cambia tu carta más floja por una legendaria, aunque no la tengas desbloqueada.
func _menu_coleccionista() -> void:
	var mia := peor_carta(Juego.cartas_de())
	if mia < 0:
		_ir_a(Fase.FIN, Idioma.t("NO TIENES NADA QUE ME INTERESE."))
		_salir()
		return
	_ir_a(Fase.MENU, Idioma.t("ME FALTA %s PARA LA COLECCIÓN. ELIGE QUÉ QUIERES A CAMBIO.")
			% CartasDB.nombre(Juego.cartas_de()[mia]).to_upper())
	var legendarias: Array = CartasDB.baraja().filter(func(id): return CartasDB.CARTAS[id].rareza == 2)
	for _i in 3:
		var id: String = legendarias.pop_at(_azar.randi() % legendarias.size())
		_boton(CartasDB.nombre(id).to_upper(), _cambiar_carta.bind(mia, id),
				not Juego.dejaria_sin_ataques(mia, id) and not Juego.carta_al_tope(id, mia))
		_cartas.append(id)
	_salir()


func _cambiar_carta(ranura: int, id: String) -> void:
	Juego.sustituir_carta(ranura, id)
	Sonido.tocar("transformacion")
	_ir_a(Fase.FIN, CartasDB.descripcion(id).to_upper())
	_dar({"clase": "carta", "id": id})
	_salir()


## La ranura de la carta menos rara de la fila; entre iguales, la primera que no sea un ataque. -1 si
## no hay ninguna que cambiar (o si solo llevas legendarias).
static func peor_carta(fila: Array) -> int:
	var mejor := -1
	var nota_mejor := 99.0
	for i in fila.size():
		if fila[i] == "" or CartasDB.CARTAS[fila[i]].rareza >= 2:
			continue
		var es_ataque: bool = CartasDB.CARTAS[fila[i]].tipo == CartasDB.Tipo.ATAQUE
		var nota: float = CartasDB.CARTAS[fila[i]].rareza + (0.5 if es_ataque else 0.0)
		if nota < nota_mejor:
			nota_mejor = nota
			mejor = i
	return mejor


# ---------------------------------------------------------------- barra
func _menu_barra() -> void:
	_ir_a(Fase.MENU, Idioma.t("¿QUÉ TE PONGO?"))
	_boton(Idioma.t("COPA DE LA CASA (8): CURA UN CORAZÓN"), _copa,
			Juego.oro_de() >= 8 and Juego.vida_titular() < Juego.vida_max_titular() and _usos < 2)
	_boton(Idioma.t("CHUPITO MISTERIOSO (5)"), _chupito, Juego.oro_de() >= 5 and _usos < 2)
	_salir()


func _copa() -> void:
	Juego.gastar_oro(8)
	Juego.curar(2)
	_usos += 1
	_gesto += 1
	Sonido.tocar("ganar")
	_menu_barra()


func _chupito() -> void:
	Juego.gastar_oro(5)
	_usos += 1
	var texto := ""
	var premio := {}
	match _azar.randi() % 4:
		0:
			Juego.curar(2)
			premio = {"clase": "corazon"}
			texto = Idioma.t("SIENTA BIEN: RECUPERAS UN CORAZÓN.")
			Sonido.tocar("ganar")
		1:
			Juego.ganar_oro(15)
			premio = {"clase": "oro", "n": 15}
			texto = Idioma.t("ENCUENTRAS 15 MONEDAS EN EL FONDO DEL VASO.")
			Sonido.tocar("ganar")
		2:
			_carta = Juego.robar_cartas(1, 0.0, _azar)[0]
			premio = {"clase": "carta", "id": _carta}
			texto = Idioma.t("APARECE UNA CARTA BAJO EL POSAVASOS: %s.") % CartasDB.nombre(_carta).to_upper()
			Sonido.tocar("carta_coger")
		_:
			premio = {"clase": "trampa"}
			if Juego.vida_titular() > 1:
				Juego.herir(1)
			texto = Idioma.t("NO DEBISTE BEBER ESO: PIERDES MEDIO CORAZÓN.")
			Sonido.tocar("perder")
	_ir_a(Fase.FIN, texto)
	_dar(premio)
	_salir()


# ---------------------------------------------------------------- animación y entrada
func _process(delta: float) -> void:
	if not visible:
		return
	_seguro = maxf(_seguro - delta, 0.0)
	if _fase not in [Fase.ENSENAR, Fase.MEZCLA, Fase.LANZANDO, Fase.ABRIENDO]:
		return
	_reloj -= delta
	if _reloj > 0.0:
		return
	match _fase:
		Fase.ENSENAR:
			_empezar_mezcla()
		Fase.MEZCLA:
			_terminar_cruce()
			if _mezclas > 0:
				_siguiente_cruce()
			else:
				_ir_a(Fase.ELEGIR,
						Idioma.t("¿DÓNDE ESTÁ? ELIGE UNA COPA.") if Mando.activo
						else Idioma.t("¿DÓNDE ESTÁ? HAZ CLIC EN UNA COPA."))
				if Mando.activo:
					_copa_mando = 1
		Fase.LANZANDO:
			_resolver_lanzamiento()
		Fase.ABRIENDO:
			_abrir_caja()


func _x_copa(i: int) -> float:
	var hueco: float = _copas[i]
	if _fase == Fase.MEZCLA and (i == _a or i == _b):
		var otro: int = _b if i == _a else _a
		var avance := 1.0 - clampf(_reloj / _ritmo, 0.0, 1.0)
		if _amago:  # llega casi a la mitad y se vuelve
			avance = sin(avance * PI) * 0.45
		hueco = lerpf(_copas[i], _copas[otro], avance)
	return lerpf(X_COPAS[0], X_COPAS[2], hueco / 2.0)


func _y_arco(i: int) -> float:
	if _fase != Fase.MEZCLA or (i != _a and i != _b):
		return 0.0
	var avance := 1.0 - clampf(_reloj / _ritmo, 0.0, 1.0)
	return sin(avance * PI) * (-14.0 if i == _a else 14.0)


func _caja_copa(i: int) -> Rect2:
	return Rect2(_x_copa(i) - 26.0, 118.0, 52.0, 66.0)


func _caja_grande(i: int) -> Rect2:
	return Rect2(104.0 + i * 160.0, 84.0, 112.0, 112.0)


func _caja_carta(i: int) -> Rect2:
	return Rect2(443.0 + (i - (_cartas.size() - 1) * 0.5) * 92.0, 108.0, 64.0, 88.0)


## Dónde va cada botón. En el tablón son los papeles; en la caja fuerte, uno debajo de cada caja; en
## los demás, una columna a la derecha del personaje: debajo de lo que haya en juego, si hay algo.
func _caja_boton(i: int) -> Rect2:
	var ultimo := i == _botones.size() - 1
	if _tipo == "tablon":
		return Rect2(230, 253, 180, 20) if ultimo else Rect2(126.0 + i * 131.0, 72.0, 126.0, 170.0)
	if _tipo == "caja_fuerte":
		return Rect2(230, 254, 180, 20) if ultimo else Rect2(96.0 + i * 160.0, 206.0, 128.0, 20.0)
	if _tipo in ["trileros", "doble_nada"] or not _premio.is_empty() or not _cartas.is_empty():
		return Rect2(322.0, 208.0 + i * 23.0, 306.0, 19.0)
	return Rect2(322.0, 128.0 + i * 30.0, 306.0, 24.0)


## Lo que también vale para ese botón: la propia caja fuerte o la carta que te enseñan.
func _caja_dibujo(i: int) -> Rect2:
	if _tipo == "caja_fuerte" and _fase == Fase.MENU and i < 3:
		return _caja_grande(i)
	return _caja_carta(i) if i < _cartas.size() else Rect2()


func _gui_input(evento: InputEvent) -> void:
	if evento is InputEventMouseMotion:
		_sobre = _boton_en(evento.position)
	elif evento is InputEventMouseButton and evento.pressed and evento.button_index == MOUSE_BUTTON_LEFT:
		if _fase == Fase.ELEGIR:
			for i in 3:
				if _caja_copa(i).has_point(evento.position):
					_elegir(i)
					return
		var b := _boton_en(evento.position)
		if b != -1 and _botones[b].activo:
			_botones[b].accion.call()


## Con el mando: arriba y abajo recorren los botones (los que se pueden pulsar), A pulsa
## y B lleva el cursor al último, que es el de marcharse (o el de cobrar). Con las copas,
## izquierda y derecha eligen y A levanta la señalada. En cooperativo, también con el teclado
## (el J2 del teclado repartido no tiene ratón: flechas e Intro).
func _unhandled_input(evento: InputEvent) -> void:
	if not visible:
		return
	var tecla := Mando.tecla_panel(evento, Juego.coop)
	if tecla == KEY_NONE:
		return
	get_viewport().set_input_as_handled()
	if _fase == Fase.ELEGIR:
		match tecla:
			KEY_LEFT, KEY_RIGHT:
				_copa_mando = clampi((_copa_mando if _copa_mando >= 0 else 1) + (-1 if tecla == KEY_LEFT else 1), 0, 2)
				Sonido.tocar("mover")
			KEY_ENTER:
				if _copa_mando < 0:
					_copa_mando = 1
				else:
					_elegir(_copas.find(float(_copa_mando)))
		return
	var activos: Array = []
	for i in _botones.size():
		if _botones[i].activo:
			activos.append(i)
	if activos.is_empty():
		return
	match tecla:
		KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT:
			var baja := tecla in [KEY_DOWN, KEY_RIGHT]
			var k := activos.find(_sobre)
			k = ((0 if baja else activos.size() - 1) if k == -1
					else wrapi(k + (1 if baja else -1), 0, activos.size()))
			_sobre = activos[k]
			Sonido.tocar("mover")
		KEY_ESCAPE:
			_sobre = activos[-1]
			Sonido.tocar("mover")
		KEY_ENTER:
			if _seguro > 0.0:
				return
			if _sobre in activos:
				_botones[_sobre].accion.call()
			else:
				_sobre = activos[0]


func _boton_en(p: Vector2) -> int:
	for i in _botones.size():
		if _caja_boton(i).has_point(p) or _caja_dibujo(i).has_point(p):
			return i
	return -1


## Lo usa el bot de pruebas: hace una acción válida cualquiera. Devuelve false si toca esperar.
func actuar_al_azar() -> bool:
	if _fase == Fase.ELEGIR:
		_elegir(randi() % 3)
		return true
	var validos: Array = _botones.filter(func(b): return b.activo)
	if validos.is_empty():
		return false
	validos[randi() % validos.size()].accion.call()
	return true
