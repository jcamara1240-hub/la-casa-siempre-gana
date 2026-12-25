class_name TratosDB
extends RefCounted
## Los tratos del tablón: en la primera sala de cada piso el casino ofrece tres y puedes firmar uno
## (o ninguno). Una mutación cambia todas las salas del piso y paga al caer su jefe; un objetivo no
## cambia nada y paga en cuanto se cumple. Al bajar de piso, lo que no se haya cumplido se pierde.
##
## Juego.trato: {"id", "premio", "hecho"} y, en los objetivos, "base" (lo que llevaba el contador).

## "plan": por cuánto se multiplica cada cosa del plan de la sala (Director.plan_sala).
const MUTACIONES := {
	"gigantes": {"nombre": "GENTE GRANDE", "desc": "POCOS Y ENORMES", "plan": {"presupuesto": 0.6, "vida": 1.8},
		"talla": 1.35},
	"hormigas": {"nombre": "HORMIGUERO", "desc": "MUCHOS Y PEQUEÑOS",
		"plan": {"presupuesto": 1.6, "vida": 0.5, "vel": 1.1},
		"talla": 0.8},
	"prisa": {"nombre": "MÚSICA RÁPIDA", "desc": "TODOS CORREN MÁS", "plan": {"vel": 1.25}},
	"vip": {"nombre": "NOCHE DE GALA", "desc": "EL TRIPLE DE ÉLITES", "plan": {"elites": 3.0}},
	"polvora": {"nombre": "FICHAS DE PÓLVORA", "desc": "ALGUNOS ESTALLAN AL MORIR", "plan": {}},
	"codicia": {"nombre": "CODICIA", "desc": "MÁS MONEDAS, PERO CADA GOLPE CUESTA 8", "plan": {}},
}
## "clave": el contador de Progreso.contadores que se mira.
const OBJETIVOS := {
	"limpias": {"texto": "LIMPIA %d SALAS SIN QUE TE DEN", "clave": "salas_limpias", "meta": 3},
	"rangos": {"texto": "ELIMINA A %d RAROS O ÉLITES", "clave": "rangos", "meta": 5},
	"propinas": {"texto": "COBRA %d PROPINAS", "clave": "propinas", "meta": 3},
	"mesas": {"texto": "VUELCA %d MESAS", "clave": "mesas", "meta": 4},
	"roces": {"texto": "DEJA QUE TE ROCEN %d BALAS", "clave": "roces", "meta": 12},
}
const PREMIOS := {"monedas": "%d MONEDAS", "carta": "UNA CARTA DE TRES", "objeto": "UN OBJETO", "ordagos": "2 ÓRDAGOS"}
## Con lo que paga cada cosa: las mutaciones, que aprietan el piso entero, pagan mejor.
const PREMIOS_MUTACION := ["objeto", "carta", "objeto"]
const PREMIOS_OBJETIVO := ["monedas", "ordagos", "carta"]
const CODICIA_GOLPE := 8
const CODICIA_BOLSA := 2.5  # lo que crece la bolsa de monedas de cada sala
const POLVORA_PROB := 0.4
const POLVORA_RADIO := 30.0
const POLVORA_ESPERA := 0.45


## Lo que ofrece el tablón: dos mutaciones y un objetivo, sin repetir.
static func ofertas(azar: RandomNumberGenerator) -> Array:
	var ids: Array = MUTACIONES.keys()
	var lista: Array = []
	for _i in 2:
		lista.append({"id": ids.pop_at(azar.randi() % ids.size()),
			"premio": PREMIOS_MUTACION[azar.randi() % PREMIOS_MUTACION.size()], "hecho": false})
	var objetivos: Array = OBJETIVOS.keys()
	lista.append({"id": objetivos[azar.randi() % objetivos.size()],
		"premio": PREMIOS_OBJETIVO[azar.randi() % PREMIOS_OBJETIVO.size()], "hecho": false})
	return lista


static func es_objetivo(trato: Dictionary) -> bool:
	return OBJETIVOS.has(trato.get("id", ""))


static func es(trato: Dictionary, id: String) -> bool:
	return trato.get("id", "") == id


## El plan de una sala con la mutación del piso encima.
static func aplicar(plan: Dictionary, trato: Dictionary) -> Dictionary:
	var datos: Dictionary = MUTACIONES.get(trato.get("id", ""), {})
	for clave in datos.get("plan", {}):
		plan[clave] = float(plan.get(clave, 1.0)) * float(datos.plan[clave])
	if datos.has("talla"):
		plan["talla"] = datos.talla
	return plan


static func llevas(trato: Dictionary, contadores: Dictionary) -> int:
	var datos: Dictionary = OBJETIVOS[trato.id]
	return clampi(int(contadores.get(datos.clave, 0)) - int(trato.get("base", 0)), 0, int(datos.meta))


static func cumplido(trato: Dictionary, contadores: Dictionary) -> bool:
	return es_objetivo(trato) and llevas(trato, contadores) >= int(OBJETIVOS[trato.id].meta)


static func monedas(piso: int) -> int:
	return 10 + 5 * piso


static func texto_premio(trato: Dictionary, piso: int) -> String:
	var texto := Idioma.t(PREMIOS[trato.premio])
	return texto % monedas(piso) if trato.premio == "monedas" else texto


## El nombre corto: lo que se ve en el botón del tablón y debajo de los corazones.
static func nombre(trato: Dictionary) -> String:
	if es_objetivo(trato):
		var datos: Dictionary = OBJETIVOS[trato.id]
		return Idioma.t(datos.texto) % int(datos.meta)
	return Idioma.t(MUTACIONES[trato.id].nombre) if MUTACIONES.has(trato.get("id", "")) else ""


static func descripcion(trato: Dictionary) -> String:
	return "" if es_objetivo(trato) else Idioma.t(MUTACIONES[trato.id].desc)
