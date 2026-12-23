class_name ManosDB
extends RefCounted
## Las manos secretas: juntar ciertas cartas en la fila (da igual dónde) suelta un premio que ninguna
## de ellas da por separado. No se anuncian: se descubren jugando, y quedan apuntadas en la colección.
##
## "cartas": las que tienen que estar. "mult": lo que multiplica todo el ciclo. "extra": lo que gana
## cada ataque de la fila (los mismos campos que en Combo). "pista": lo que se lee en la colección
## antes de descubrirla.

const MANOS := {
	"barra_libre": {"nombre": "Barra Libre", "cartas": ["molotov", "botella", "corcho"], "mult": 2.0,
		"extra": {"quema": 1}, "color": "f0813c",
		"desc": "x2 y todos los ataques queman.",
		"pista": "Todo lo que se sirve detrás de la barra."},
	"tres_bandas": {"nombre": "Carambola a Tres Bandas", "cartas": ["bola", "corcho", "rebote"], "mult": 2.0,
		"extra": {"rebote": 2, "paredes": 2}, "color": "6fc3e8",
		"desc": "x2 y todos los ataques rebotan 2 veces más.",
		"pista": "Todo lo que rebota, junto."},
	"tiroteo": {"nombre": "Tiroteo en el Casino", "cartas": ["tommy", "recortada", "trucada"], "mult": 1.5,
		"extra": {"busca": 1, "metralla": 1}, "color": "d63d4f",
		"desc": "x1.5, todos los ataques persiguen y sueltan esquirlas.",
		"pista": "Dos armas de fuego y una bala que no falla."},
	"tormenta": {"nombre": "Tormenta de Neón", "cartas": ["rayo", "hielo", "nova"], "mult": 2.0,
		"extra": {"frio": 1}, "color": "8fd8ff",
		"desc": "x2 y todos los ataques ralentizan.",
		"pista": "Un chispazo, algo de frío y una ronda para todos."},
	"discoteca": {"nombre": "Noche de Discoteca", "cartas": ["fiebre", "pelos", "rayo"], "mult": 2.0,
		"extra": {"crit": 0.2}, "color": "e8a0be",
		"desc": "x2 y un 20% más de hacer daño doble.",
		"pista": "Luces de neón, fiebre y saber moverse."},
	"suerte_echada": {"nombre": "La Suerte Está Echada", "cartas": ["dados", "ruleta_rusa", "cara_cruz"], "mult": 2.0,
		"extra": {"crit": 0.35}, "color": "f7c64a",
		"desc": "x2 y un 35% más de hacer daño doble.",
		"pista": "Tres formas distintas de dejarlo todo al azar."},
	"caja_fuerte": {"nombre": "Volar la Caja Fuerte", "cartas": ["dinamita", "explosion", "ficha_oro"], "mult": 2.0,
		"extra": {"oro": 1, "metralla": 1}, "color": "f7c64a",
		"desc": "x2, esquirlas, y todo lo que muere suelta una moneda.",
		"pista": "Un cartucho, un bote y la ficha que lo paga."},
	"doble_fondo": {"nombre": "Doble Fondo", "cartas": ["comodin", "eco"], "mult": 2.5, "extra": {},
		"color": "7a5aa0",
		"desc": "x2.5 a todo.",
		"pista": "Una que copia y otra que repite."},
	"luces_cartel": {"nombre": "Las Luces del Cartel", "cartas": ["laser", "rayo", "tapete"], "mult": 2.5,
		"extra": {"perfora": 1, "quema": 1}, "color": "6ccf94",
		"desc": "x2.5, todos los ataques queman y atraviesan 1 más.",
		"pista": "Dos luces que matan, sobre el tapete."},
	"ases_ochos": {"nombre": "Ases y Ochos", "cartas": ["as_picas", "bola8", "mano_muerta"], "mult": 4.0,
		"extra": {"perfora": 2}, "color": "f7ecd2",
		"desc": "x4 a todo. Dicen que da mala suerte.",
		"pista": "La mano que llevaba el pistolero cuando le dispararon por la espalda."},
}


## Las manos que forma esa fila, en el orden de la tabla.
static func de_la_fila(fila: Array) -> Array:
	var hechas: Array = []
	for id in MANOS:
		if (MANOS[id].cartas as Array).all(func(c): return fila.has(c)):
			hechas.append(id)
	return hechas


## La mano que completaría esa carta si entrara en la fila (con las demás ya puestas), o "".
static func completa(carta: String, fila: Array) -> String:
	if fila.has(carta):
		return ""
	for id in MANOS:
		var cartas: Array = MANOS[id].cartas
		if cartas.has(carta) and cartas.all(func(c): return c == carta or fila.has(c)):
			return id
	return ""


## Una mano a la que solo le falta una carta: [id de la mano, carta que falta], o [].
static func a_una_carta(fila: Array) -> Array:
	for id in MANOS:
		var faltan: Array = (MANOS[id].cartas as Array).filter(func(c): return not fila.has(c))
		if faltan.size() == 1 and MANOS[id].cartas.size() > 2:
			return [id, faltan[0]]
	return []


## La ranura de la última carta de esa mano: ahí se enseña su multiplicador.
static func ranura(id: String, fila: Array) -> int:
	var ultima := 0
	for carta in MANOS[id].cartas:
		ultima = maxi(ultima, fila.find(carta))
	return ultima


static func nombre(id: String) -> String:
	return Idioma.t(MANOS[id].nombre)


static func descripcion(id: String) -> String:
	return Idioma.t(MANOS[id].desc)


static func conocida(id: String) -> bool:
	return Progreso.visto("manos", id)
