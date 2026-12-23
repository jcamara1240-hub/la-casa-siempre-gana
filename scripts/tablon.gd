class_name Tablon
extends Node
## El tablón de tratos (TratosDB) y los encuentros raros: lo que hace que un piso no se parezca al
## anterior. main.gd le avisa de lo que pasa y él pone las cosas en el suelo y paga.
##
## Ni en el reto diario (la mazmorra es igual para todos) ni en el desfile, y tampoco en la primera
## partida de la vida: bastante hay que aprender ya.

const SITIO := Vector2(320, 84)
## Los encuentros raros: la probabilidad por piso de que salga uno (un 30 % por partida entera).
const PROB_RARO := 0.07
const RAROS := ["fantasma", "coleccionista", "oro"]
const OLEADAS_ORO := [5, 6]  # las fichas de oro de cada oleada en la noche de suerte
const COLOR_ORO := Color8(247, 198, 74)
const COLOR_ROJO := Color8(214, 61, 79)

var p  # main.gd (sin tipo: no tiene class_name)

var _polvora: Array = []  # [segundos que faltan, dónde] de cada ficha que va a estallar


static func hay() -> bool:
	return not Juego.diario and not Juego.desfile and not Juego.ensayo and Progreso.partidas >= 1


## Al generar un piso: los tratos del anterior caducan y se decide si hay encuentro raro.
func al_generar_piso(salas: Dictionary) -> void:
	Juego.trato = {}
	if not hay():
		return
	var azar := Juego.azar_para(int(salas[GeneradorMazmorra.INICIO].semilla), "raro")
	if azar.randf() >= PROB_RARO:
		return
	var cual: String = RAROS[azar.randi() % RAROS.size()]
	if cual == "fantasma" and Progreso.ultima_fila.is_empty():
		cual = "coleccionista"
	poner_raro(salas, cual, azar)


## Un encuentro ocupa una sala de evento; la noche de suerte, una de combate.
func poner_raro(salas: Dictionary, cual: String, azar: RandomNumberGenerator) -> void:
	var tipo: int = GeneradorMazmorra.Tipo.NORMAL if cual == "oro" else GeneradorMazmorra.Tipo.EVENTO
	var sitios: Array = salas.keys().filter(func(c): return salas[c].tipo == tipo)
	if sitios.is_empty():
		return
	var sala: Dictionary = salas[sitios[azar.randi() % sitios.size()]]
	if cual == "oro":
		sala["raro"] = cual
	else:
		sala["evento"] = cual


# ------------------------------------------------------------ el tablón
func crear() -> void:
	if not hay() or p.actual.get("tablon_visto", false):
		return
	var r: Recogible = p._crear_recogible(Recogible.Clase.EVENTO, "res://assets/objetos/tablon.png", SITIO)
	r.datos = {"tablon": true}


func abrir(r: Recogible, quien: Node2D) -> void:
	if p.actual.get("tablon_visto", false) or p._panel.visible:
		return
	p.actual["tablon_visto"] = true
	r.queue_free()
	p._tomar_panel(quien)
	get_tree().paused = true
	p._panel.abrir("tablon", Juego.azar_para(int(p.actual.semilla), "tablon"))


## La sala de la noche de suerte: solo fichas de oro, que salen corriendo y sueltan un buen premio.
static func oleadas_de_oro() -> Array:
	return OLEADAS_ORO.map(func(n: int) -> Array:
		var grupo: Array = []
		grupo.resize(n)
		grupo.fill("ficha_oro")
		return grupo)


# ------------------------------------------------------------ mientras se juega
func _physics_process(delta: float) -> void:
	for i in range(_polvora.size() - 1, -1, -1):
		_polvora[i][0] -= delta
		if _polvora[i][0] <= 0.0:
			var sitio: Vector2 = _polvora[i][1]
			_polvora.remove_at(i)
			_estallar(sitio)


func limpiar() -> void:
	_polvora.clear()


## El que muere puede dejar la mecha encendida: avisa en el suelo, y al estallar da a todos.
func al_morir(posicion: Vector2, tipo: String) -> void:
	if TratosDB.es(Juego.trato, "codicia") and tipo != "jefe" and Juego.azar_combate.randf() < 0.5:
		p._soltar_moneda(posicion)
	if not TratosDB.es(Juego.trato, "polvora") or tipo == "jefe" or _polvora.size() >= 12:
		return
	if Juego.azar_combate.randf() >= TratosDB.POLVORA_PROB:
		return
	_polvora.append([TratosDB.POLVORA_ESPERA, posicion])
	# La zona de peligro es la que te da a ti; el aviso y el estallido son suyos.
	p._ataques.zona_peligro(posicion, TratosDB.POLVORA_RADIO, TratosDB.POLVORA_ESPERA)


func _estallar(sitio: Vector2) -> void:
	var a := Combo.ataque_suelto("explosion", 8.0 + (Juego.piso - 1) * 7.0, 1)
	a.radio = TratosDB.POLVORA_RADIO + 6.0
	p._ataques.estallar(a, sitio)


func al_golpear(i: int) -> void:
	if not TratosDB.es(Juego.trato, "codicia"):
		return
	var pierde := mini(TratosDB.CODICIA_GOLPE, Juego.oro_de(i))
	if pierde > 0 and Juego.gastar_oro(pierde, i):
		p._jugo.texto(p.jugadores[i].position + Vector2(0, -34), "-%d" % pierde, COLOR_ROJO)


## Al limpiar una sala: los objetivos cumplidos se pagan ahí mismo y las mutaciones, tras el jefe.
func al_limpiar(es_jefe: bool) -> void:
	if Juego.trato.is_empty() or Juego.trato.hecho:
		return
	if not (TratosDB.cumplido(Juego.trato, Progreso.contadores) or (es_jefe and not TratosDB.es_objetivo(Juego.trato))):
		return
	Juego.trato["hecho"] = true
	Progreso.sumar("tratos", 1)
	p.mostrar_cartel(Idioma.t("TRATO CUMPLIDO"), TratosDB.texto_premio(Juego.trato, Juego.piso))
	Sonido.tocar("premio_gordo")
	_pagar(String(Juego.trato.premio))


func _pagar(premio: String) -> void:
	var quienes: Array = p._indices_botin()
	match premio:
		"monedas":
			for i in quienes:
				Juego.ganar_oro(Bote.parte(TratosDB.monedas(Juego.piso), quienes.size()), i)
		"ordagos":
			Juego.ganar_ordagos(2)
		"carta", "objeto":
			var dados: Array = []
			for i in quienes:
				_dejar_en_el_suelo(premio, i, quienes.size() > 1, dados)


## La carta o el objeto, delante de la salida (en pareja, uno a cada lado).
func _dejar_en_el_suelo(premio: String, i: int, en_pareja: bool, dados: Array) -> void:
	var sitio := Sala.CENTRO + Vector2(-26 + 52 * i if en_pareja else 0, -58)
	if premio == "objeto":
		var azar := Juego.azar_para(int(p.actual.semilla), "trato" + Juego.sufijo(i))
		var id := Juego.robar_objeto(dados + [String(p.actual.get("premio", ""))], azar)
		if id != "":
			dados.append(id)
			p._crear_objeto_suelo(id, sitio, i if en_pareja else -1, true)
		return
	var carta: Recogible = p._crear_recogible(Recogible.Clase.CARTA, Progreso.ruta_dorso(), sitio)
	carta.datos = {"cuantas": 3, "suerte": 1.2, "etiqueta": "trato"}
	if en_pareja:
		p._dar_dueno(carta, i)
