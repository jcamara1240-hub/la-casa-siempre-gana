class_name PanelEvento
extends Control
## Las salas de evento: trileros, doble o nada, prestamista y barra.

signal cerrado(carta: String)

enum Fase { MENU, ENSENAR, MEZCLA, ELEGIR, RESULTADO, LANZANDO, FIN }

const TIPOS := ["trileros", "doble_nada", "prestamista", "barra", "mendigo", "caja_fuerte"]
## Los que no se reparten como los demás: el tablón está en la primera sala de cada piso, y a los
## otros dos te los encuentras muy de vez en cuando (Tablon).
const APARTE := ["tablon", "fantasma", "coleccionista"]
const APUESTAS := [5, 10, 20]
const PAGO_TRILEROS := 2.5
const RONDAS_TRILEROS := 3
const PROB_DOBLAR := 0.47
const MAX_DOBLES := 5
const X_COPAS := [220.0, 320.0, 420.0]
const COLOR_CREMA := Color8(247, 236, 210)
const COLOR_ORO := Color8(247, 198, 74)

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
var _a := 0
var _b := 1
var _copa_mando := -1  # con el mando: el hueco (0, 1 o 2) de la copa señalada
var _seguro := 0.0  # al abrirse, un instante sin aceptar con el mando (ver Selector)
## El azar de los juegos de la sala. Sale de la semilla de la sala: en el reto diario la misma
## jugada da el mismo resultado a todo el mundo (y recargar la partida no cambia la suerte).
var _azar := RandomNumberGenerator.new()
var _tex_copa: Texture2D = load("res://assets/objetos/copa_trile.png")
var _tex_moneda: Texture2D = load("res://assets/objetos/moneda.png")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	size = Vector2(640, 304)
	visible = false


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
			_botones_apuesta(_apostar_trileros)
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
			for letra in ["A", "B", "C"]:
				_boton(Idioma.t("ABRIR LA CAJA %s") % letra, _abrir_caja)
			_salir()
		"tablon":
			_menu_tablon()
		"fantasma":
			_menu_fantasma()
		"coleccionista":
			_menu_coleccionista()


func _botones_apuesta(accion: Callable) -> void:
	for cantidad in APUESTAS:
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
	_mezclas = 6 + _rondas * 3
	_ritmo = 0.3 - _rondas * 0.06
	_ir_a(Fase.MEZCLA, Idioma.t("MEZCLANDO..."))
	_siguiente_cruce()


func _siguiente_cruce() -> void:
	_mezclas -= 1
	_reloj = _ritmo
	_a = _azar.randi() % 3
	_b = (_a + 1 + _azar.randi() % 2) % 3
	Sonido.tocar("mezclar")


func _terminar_cruce() -> void:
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
	_reloj = 0.8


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
	_salir()


func _prestamo() -> void:
	Juego.pedir_prestamo()
	Sonido.tocar("comprar")
	_ir_a(Fase.FIN, Idioma.t("SI NO PAGAS, TE COBRO UN CORAZÓN."))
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
	else:
		Sonido.tocar("clic")
		_ir_a(Fase.FIN, Idioma.t("TE LO AGRADECE MUCHO. Y YA ESTÁ."))
	_salir()


func _abrir_caja() -> void:
	var texto := ""
	match _azar.randi() % 3:
		0:
			Juego.ganar_oro(25)
			Sonido.tocar("ganar")
			texto = Idioma.t("DENTRO HAY 25 MONEDAS.")
		1:
			_carta = Juego.robar_cartas(1, 1.0, _azar)[0]
			Sonido.tocar("carta_coger")
			texto = Idioma.t("DENTRO HAY UNA CARTA: %s.") % CartasDB.nombre(_carta).to_upper()
		_:
			Juego.gastar_oro(Juego.oro_de() / 2)
			Sonido.tocar("perder")
			texto = Idioma.t("ERA UNA TRAMPA: PIERDES LA MITAD DE TUS MONEDAS.")
	_ir_a(Fase.FIN, texto)
	_salir()


# ---------------------------------------------------------------- el tablón
func _menu_tablon() -> void:
	_ir_a(Fase.MENU, Idioma.t("FIRMA UNO PARA ESTE PISO, O NINGUNO. SE COBRA AL CUMPLIRLO O AL CAER EL JEFE."))
	for trato in TratosDB.ofertas(_azar):
		var texto := TratosDB.nombre(trato)
		if not TratosDB.es_objetivo(trato):
			texto += " (%s)" % TratosDB.descripcion(trato)
		_boton("%s: %s" % [texto, TratosDB.texto_premio(trato, Juego.piso)], _firmar.bind(trato))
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
	_salir()


func _llevarse(id: String) -> void:
	_carta = id
	Sonido.tocar("carta_coger")
	_ir_a(Fase.FIN, Idioma.t("ESTA VEZ, LLEGA MÁS LEJOS."))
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
	_salir()


func _cambiar_carta(ranura: int, id: String) -> void:
	Juego.sustituir_carta(ranura, id)
	Sonido.tocar("transformacion")
	_ir_a(Fase.FIN, CartasDB.descripcion(id).to_upper())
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
	Sonido.tocar("ganar")
	_menu_barra()


func _chupito() -> void:
	Juego.gastar_oro(5)
	_usos += 1
	var texto := ""
	match _azar.randi() % 4:
		0:
			Juego.curar(2)
			texto = Idioma.t("SIENTA BIEN: RECUPERAS UN CORAZÓN.")
			Sonido.tocar("ganar")
		1:
			Juego.ganar_oro(15)
			texto = Idioma.t("ENCUENTRAS 15 MONEDAS EN EL FONDO DEL VASO.")
			Sonido.tocar("ganar")
		2:
			_carta = Juego.robar_cartas(1, 0.0, _azar)[0]
			texto = Idioma.t("APARECE UNA CARTA BAJO EL POSAVASOS: %s.") % CartasDB.nombre(_carta).to_upper()
			Sonido.tocar("carta_coger")
		_:
			if Juego.vida_titular() > 1:
				Juego.herir(1)
			texto = Idioma.t("NO DEBISTE BEBER ESO: PIERDES MEDIO CORAZÓN.")
			Sonido.tocar("perder")
	_ir_a(Fase.FIN, texto)
	_salir()


# ---------------------------------------------------------------- animación y entrada
func _process(delta: float) -> void:
	if not visible:
		return
	_seguro = maxf(_seguro - delta, 0.0)
	queue_redraw()
	if _fase not in [Fase.ENSENAR, Fase.MEZCLA, Fase.LANZANDO]:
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


func _x_copa(i: int) -> float:
	var hueco: float = _copas[i]
	if _fase == Fase.MEZCLA and (i == _a or i == _b):
		var otro: int = _b if i == _a else _a
		var avance := 1.0 - clampf(_reloj / _ritmo, 0.0, 1.0)
		hueco = lerpf(_copas[i], _copas[otro], avance)
	return lerpf(X_COPAS[0], X_COPAS[2], hueco / 2.0)


func _y_arco(i: int) -> float:
	if _fase != Fase.MEZCLA or (i != _a and i != _b):
		return 0.0
	var avance := 1.0 - clampf(_reloj / _ritmo, 0.0, 1.0)
	return sin(avance * PI) * (-14.0 if i == _a else 14.0)


func _caja_copa(i: int) -> Rect2:
	return Rect2(_x_copa(i) - 18.0, 118.0, 36.0, 44.0)


func _caja_boton(i: int) -> Rect2:
	return Rect2(150.0, 208.0 + i * 20.0, 340.0, 17.0)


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
		KEY_UP, KEY_DOWN:
			var k := activos.find(_sobre)
			k = ((0 if tecla == KEY_DOWN else activos.size() - 1) if k == -1
					else wrapi(k + (1 if tecla == KEY_DOWN else -1), 0, activos.size()))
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
		if _caja_boton(i).has_point(p):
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


func _draw() -> void:
	draw_rect(Rect2(0, 0, 640, 304), Color(0.06, 0.05, 0.1, 0.9))
	draw_string(Juego.fuente_grande, Vector2(0, 42), _titulo(), HORIZONTAL_ALIGNMENT_CENTER, 640, 16, COLOR_ORO)
	draw_multiline_string(Juego.fuente, Vector2(60, 66), _texto, HORIZONTAL_ALIGNMENT_CENTER, 520, 8, 2, COLOR_CREMA)
	draw_texture_rect_region(_tex_moneda, Rect2(296, 80, 8, 8), Rect2(0, 0, 8, 8))
	draw_string(Juego.fuente, Vector2(308, 88), str(Juego.oro_de()), HORIZONTAL_ALIGNMENT_LEFT, -1, 8, COLOR_ORO)
	match _tipo:
		"trileros": _dibujar_trileros()
		"doble_nada": _dibujar_doble()
	for i in _botones.size():
		var caja := _caja_boton(i)
		var activo: bool = _botones[i].activo
		var color := Color8(122, 90, 160) if i == _sobre and activo else Color8(42, 31, 61)
		draw_rect(caja, color)
		draw_rect(caja, Color8(74, 52, 102), false, 1.0)
		draw_string(Juego.fuente, caja.position + Vector2(0, 12), _botones[i].texto, HORIZONTAL_ALIGNMENT_CENTER,
				caja.size.x, 8, COLOR_CREMA if activo else Color8(120, 110, 120))


func _dibujar_trileros() -> void:
	draw_rect(Rect2(170, 150, 300, 22), Color8(31, 92, 80))
	var hay_moneda := _revelar != -1 or _fase == Fase.RESULTADO
	if hay_moneda:
		draw_texture_rect_region(_tex_moneda, Rect2(_x_copa(_bola) - 8, 146, 16, 16), Rect2(0, 0, 8, 8))
	for i in 3:
		var subir := -26.0 if i == _revelar or (_fase == Fase.RESULTADO and i == _bola) else 0.0
		var y := 124.0 + subir + _y_arco(i)
		var resaltar := (_fase == Fase.ELEGIR
				and (_caja_copa(i).has_point(get_local_mouse_position()) or int(_copas[i]) == _copa_mando))
		draw_texture(_tex_copa, Vector2(_x_copa(i) - 16.0, y), Color(1.25, 1.25, 1.25) if resaltar else Color.WHITE)


func _dibujar_doble() -> void:
	var ancho := 32.0
	if _fase == Fase.LANZANDO:
		ancho = 4.0 + abs(sin(_reloj * 16.0)) * 28.0
	draw_texture_rect_region(_tex_moneda, Rect2(320 - ancho * 0.5, 118, ancho, 32), Rect2(0, 0, 8, 8))
	if _pote > 0:
		draw_string(Juego.fuente_grande, Vector2(0, 182), str(_pote), HORIZONTAL_ALIGNMENT_CENTER, 640, 16, COLOR_ORO)
