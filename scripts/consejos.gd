class_name Consejos
extends RefCounted
## "La próxima vez": al perder, un consejo sobre lo que ha pasado en ESA partida, no uno al azar.
## Todo sale de un diccionario (Consejos.situacion lo rellena con Juego), así que se prueba solo.

const MONEDAS_SIN_GASTAR := 30
const POCAS_VOLTERETAS := 6  # por minuto

const TEXTOS := {
	"mult_izquierda": "%s NO HACÍA NADA: LOS MULTIPLICADORES VAN A LA DERECHA DE LOS ATAQUES.",
	"mod_derecha": "%s NO HACÍA NADA: LAS QUE MEJORAN UN ATAQUE VAN A SU IZQUIERDA.",
	"sin_mult": "NO LLEVABAS NINGÚN MULTIPLICADOR. UNO AL FINAL DE LA FILA CAMBIA LA PARTIDA.",
	"ordagos": "TE QUEDABAN %d ÓRDAGOS SIN LANZAR. BORRAN TODAS LAS BALAS: NO LOS GUARDES TANTO.",
	"rodar": "CASI NO HAS RODADO. MIENTRAS RUEDAS NO TE TOCA NADA, NI LAS BALAS.",
	"mano_a_una": "%s Y %s SE LLEVAN MUY BIEN CON OTRA CARTA. BUSCA CUÁL.",
	"monedas": "TE HAS IDO CON %d MONEDAS EN EL BOLSILLO. EN LA TIENDA HABRÍAN HECHO MÁS.",
	"ranuras": "TENÍAS %d HUECOS LIBRES EN LA FILA. MÁS CARTAS ES MÁS DAÑO: NO TE LAS SALTES.",
	"jefe": "A MEDIA VIDA LOS JEFES SE ENFADAN Y VAN MÁS RÁPIDO. GUARDA UN ÓRDAGO PARA ENTONCES.",
	"bala": "UNA MESA VOLCADA PARA LAS BALAS. PONTE DETRÁS Y DEJA QUE TUS CARTAS TRABAJEN.",
	"contacto": "NO TE QUEDES QUIETO: TU PERSONAJE DISPARA IGUAL MIENTRAS TE MUEVES.",
}


## Lo que hay que saber de la partida que acaba de terminar.
static func situacion() -> Dictionary:
	return {"fila": Juego.cartas, "ctx": Juego.contexto_combo(false, 0), "ordagos": Juego.ordagos,
		"volteretas": Juego.volteretas, "tiempo": Juego.tiempo_partida, "oro": Juego.oro_de(0),
		"causa": Juego.ultima_causa, "salas": Juego.salas_total}


## Los consejos que vienen a cuento, del más útil al más general: [[id, [argumentos]], ...].
static func candidatos(s: Dictionary) -> Array:
	var lista: Array = []
	var fila: Array = s.fila
	lista += _de_la_fila(fila, s.ctx)
	if int(s.ordagos) >= 2:
		lista.append(["ordagos", [int(s.ordagos)]])
	if float(s.tiempo) > 45.0 and int(s.volteretas) < POCAS_VOLTERETAS * float(s.tiempo) / 60.0:
		lista.append(["rodar", []])
	var casi := ManosDB.a_una_carta(fila)
	if not casi.is_empty():
		var tengo: Array = (ManosDB.MANOS[casi[0]].cartas as Array).filter(func(c): return c != casi[1])
		lista.append(["mano_a_una", tengo.map(func(c): return CartasDB.nombre(c).to_upper())])
	if int(s.oro) >= MONEDAS_SIN_GASTAR:
		lista.append(["monedas", [int(s.oro)]])
	var huecos := fila.count("")
	if huecos >= 2 and int(s.salas) >= 5:
		lista.append(["ranuras", [huecos]])
	match String(s.causa.get("tipo", "bala")):
		"jefe": lista.append(["jefe", []])
		"enemigo": lista.append(["contacto", []])
	lista.append(["bala", []])
	return lista


## Cartas de la fila que no hacían nada por estar mal colocadas (no por mala suerte).
static func _de_la_fila(fila: Array, ctx: Dictionary) -> Array:
	var ataques: Array = []
	for i in fila.size():
		if fila[i] != "" and CartasDB.CARTAS[fila[i]].tipo == CartasDB.Tipo.ATAQUE:
			ataques.append(i)
	if ataques.is_empty():
		return []
	var lista: Array = []
	var hay_mult := false
	for paso in Combo.resolver(fila, ctx).pasos:
		if paso.has("mano"):
			continue
		var i: int = paso.ranura
		if paso.tipo == CartasDB.Tipo.MULTIPLICADOR:
			hay_mult = true
			if paso.sin_efecto and i < ataques[0]:
				lista.append(["mult_izquierda", [CartasDB.nombre(fila[i]).to_upper()]])
		elif paso.tipo == CartasDB.Tipo.MODIFICADOR and paso.sin_efecto and i > ataques[-1]:
			lista.append(["mod_derecha", [CartasDB.nombre(fila[i]).to_upper()]])
	if not hay_mult:
		lista.append(["sin_mult", []])
	return lista


## El primero que venga a cuento y no sea el que se dio la última vez. Devuelve [id, texto].
static func elegir(s: Dictionary, ultimo := "") -> Array:
	var lista := candidatos(s)
	var elegido: Array = lista[0]
	for c in lista:
		if c[0] != ultimo:
			elegido = c
			break
	var texto := Idioma.t(TEXTOS[elegido[0]])
	return [elegido[0], texto % elegido[1] if not elegido[1].is_empty() else texto]
