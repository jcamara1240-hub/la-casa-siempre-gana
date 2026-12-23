class_name EncargosDB
extends RefCounted
## Los encargos de la casa: siempre hay tres en marcha, a la vista en el menú y en el final. Al
## cumplir uno se cobran sus puntos de cliente y entra otro. Con los puntos se sube de categoría, y
## cada categoría abre una carta o un objeto que ya se ve de antemano (Progreso.premio).
##
## Todos miran un contador de Progreso.contadores: el encargo apunta cuánto llevabas al salir, y lo
## que has hecho es la diferencia. "metas": corto, medio y largo; los puntos son 1, 2 y 3.

const ACTIVOS := 3
const ENCARGOS := {
	"enemigos": {"texto": "ELIMINA A %d ENEMIGOS", "metas": [150, 400, 900]},
	"salas": {"texto": "LIMPIA %d SALAS", "metas": [8, 20, 45]},
	"salas_limpias": {"texto": "LIMPIA %d SALAS SIN QUE TE DEN", "metas": [4, 10, 25]},
	"jefes": {"texto": "VENCE JEFES: %d", "metas": [1, 3, 6]},
	"rangos": {"texto": "ELIMINA A %d RAROS O ÉLITES", "metas": [10, 30, 70]},
	"propinas": {"texto": "COBRA %d PROPINAS", "metas": [3, 8, 20]},
	"botes": {"texto": "COBRA BOTES: %d", "metas": [1, 4, 9]},
	"mesas": {"texto": "VUELCA %d MESAS", "metas": [4, 12, 30]},
	"roces": {"texto": "DEJA QUE TE ROCEN %d BALAS", "metas": [15, 45, 100]},
	"por_los_pelos": {"texto": "ESQUIVA %d BALAS RODANDO", "metas": [5, 15, 40]},
	"desatados": {"texto": "DESÁTATE %d VECES", "metas": [2, 6, 15]},
	"monedas": {"texto": "RECOGE %d MONEDAS", "metas": [120, 300, 700]},
	"tratos": {"texto": "CUMPLE TRATOS DEL TABLÓN: %d", "metas": [1, 3, 6]},
	"manos": {"texto": "SACA MANOS SECRETAS: %d", "metas": [1, 2, 4]},
	"trampas": {"texto": "PILLA A LA CASA HACIENDO TRAMPA: %d", "metas": [1, 3, 8]},
	"ordagos": {"texto": "LANZA %d ÓRDAGOS", "metas": [4, 12, 30]},
}
const CATEGORIAS := ["CLIENTE NUEVO", "CLIENTE HABITUAL", "CLIENTE DE CONFIANZA", "CLIENTE DISTINGUIDO",
	"MESA RESERVADA", "SALA PRIVADA", "ALTA BANCA", "LEYENDA DE LA CASA"]
const NIVELES_POR_CATEGORIA := 5


## Un encargo nuevo que no repita los que ya hay: {"id", "meta", "base", "puntos"}.
static func nuevo(ya: Array, contadores: Dictionary, nivel: int, azar: RandomNumberGenerator) -> Dictionary:
	var ids: Array = ENCARGOS.keys().filter(func(id): return not ya.has(id))
	# Al principio, los que se entienden sin conocer el juego; los del tablón y las manos, después.
	if nivel < 1:
		ids = ids.filter(func(id): return not ["tratos", "manos", "roces", "desatados", "botes"].has(id))
	var id: String = ids[azar.randi() % ids.size()]
	var largo := azar.randi() % (1 if nivel < 1 else 2 if nivel < 4 else 3)
	return {"id": id, "meta": int(ENCARGOS[id].metas[largo]), "base": int(contadores.get(id, 0)), "puntos": largo + 1}


static func llevas(encargo: Dictionary, contadores: Dictionary) -> int:
	return clampi(int(contadores.get(encargo.id, 0)) - int(encargo.base), 0, int(encargo.meta))


static func cumplido(encargo: Dictionary, contadores: Dictionary) -> bool:
	return llevas(encargo, contadores) >= int(encargo.meta)


static func texto(encargo: Dictionary) -> String:
	return Idioma.t(ENCARGOS[encargo.id].texto) % int(encargo.meta)


## Los puntos que pide pasar de ese nivel al siguiente: el primero llega en la primera tarde.
static func coste(nivel: int) -> int:
	return mini(2 + nivel, 8)


static func categoria(nivel: int) -> String:
	return Idioma.t(CATEGORIAS[mini(nivel / NIVELES_POR_CATEGORIA, CATEGORIAS.size() - 1)])
