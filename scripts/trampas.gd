class_name Trampas
extends Control
## La casa hace trampas de verdad, y se la puede pillar. De vez en cuando un guante blanco se cuela en
## la pantalla y hace una faena: te cambia dos cartas de sitio, te sisa monedas, baja el Bote, sube un
## precio o cuela una oleada de más. Si gritas ¡TRAMPA! a tiempo (T, o B en el mando) se deshace y la
## casa paga. Si gritas sin motivo, pagas tú. Si no te enteras, la trampa se queda.
##
## main.gd le avisa de lo que pasa. La lleva siempre quien lleva la partida: al invitado online le
## llega el guante como un evento y su grito viaja como una petición.

signal pillada(tipo: String)

enum Fase { NADA, ESPERA, ENTRA, HECHA, HUYE, CAZADO }

const ENTRAR := 0.85  # lo que tarda el guante en llegar
const FAENA := 0.55  # lo que se queda haciendo lo suyo
const HUIR := 0.7
const MARGEN := 3.5  # segundos para acusar después de la faena
const CAZADO := 1.5
const ENFRIAR := 4.0  # entre una acusación falsa y la siguiente
const PRIMERA_SALA := 1  # salas limpias antes de la primera trampa de la partida
const PROB := 0.3
const MULTA := 6
const MONEDAS_SISA := 6
const RECARGO := 1.6
const PREMIO := 5  # lo que paga la casa si la pillas, y lo que sube por piso
const PREMIO_PISO := 2
const CASTIGO_PIEZA := 3  # a la tercera pillada, la casa se disculpa con un objeto
const COLOR_ROJO := Color8(214, 61, 79)
const COLOR_ORO := Color8(247, 198, 74)
const COLOR_CREMA := Color8(247, 236, 210)

var p  # main.gd (sin tipo: no tiene class_name)

var fase := Fase.NADA
var de_ensayo := false  # el paso del ensayo que enseña a pillarla: ahí sí hay, y sin consecuencias
var tipo := ""
var _t := 0.0
var _reloj := 0.0
var _ventana := 0.0  # segundos que quedan para acusar
var _frio := 0.0
var _antes := {}  # lo que hay que devolver si te pillan
var _sitio := Vector2.ZERO
var _desde_arriba := false
var _sello_t := 0.0
var _sello := ""
var _sello_color := COLOR_ROJO
var _falsa := false
var _sala_con := false  # en esta sala ya ha habido una
var _tex: Texture2D


func _ready() -> void:
	size = Vector2(640, 360)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tex = load("res://assets/pisos/guante.png")


## Ni en el reto diario (igual para todos), ni en el desfile, ni en el ensayo.
static func hay() -> bool:
	return Juego.trampas_activas and not Juego.diario and not Juego.desfile and not Juego.ensayo and not Red.espejo


func limpiar() -> void:
	fase = Fase.NADA
	tipo = ""
	_ventana = 0.0
	_antes = {}
	_sala_con = false
	queue_redraw()


func se_puede_acusar() -> bool:
	return _ventana > 0.0


# ------------------------------------------------------------ cuándo
## Al cerrarse las puertas: puede que esta sala traiga trampa. La primera de la partida es segura.
func al_empezar_combate(azar: RandomNumberGenerator) -> void:
	if not hay() or Juego.salas_total < PRIMERA_SALA:
		return
	if Juego.trampas_hechas > 0 and azar.randf() >= PROB:
		return
	var posibles := _posibles()
	if posibles.is_empty():
		return
	tipo = posibles[azar.randi() % posibles.size()]
	fase = Fase.ESPERA
	_reloj = azar.randf_range(2.0, 5.0)


func _posibles() -> Array:
	var lista: Array = ["oleada"]
	if not _peor_cambio().is_empty():
		lista += ["cartas", "cartas"]  # la que más se ve
	if Juego.oro_de(0) >= MONEDAS_SISA:
		lista.append("monedas")
	if Juego.bote >= 2:
		lista.append("bote")
	return lista


## En la tienda: al acercarte por primera vez a algo que puedes pagar, a veces sube de precio.
func al_mirar_articulo(r: Recogible) -> void:
	if not hay() or fase != Fase.NADA or _sala_con or Juego.trampas_hechas == 0 or r == null:
		return
	_sala_con = true
	if Juego.azar_combate.randf() >= 0.5 or int(r.datos.precio) > Juego.oro_de(0):
		return
	tipo = "precio"
	_antes = {"articulo": r}
	_sitio = r.position + Vector2(0, 6)
	_entrar(true)


## ¿Cuela una oleada de más? main lo pregunta justo antes de dar la sala por limpia.
func cuela_oleada() -> bool:
	if tipo != "oleada" or fase != Fase.ESPERA:
		return false
	_sitio = Vector2(320, 60)  # antes de entrar: es lo que se le manda al invitado online
	_entrar(true)
	_ventana = MARGEN + 3.0
	Juego.trampas_hechas += 1
	return true


## Las dos cartas que, cambiadas de sitio, más estropean la fila: [i, j], o [] si nada empeora.
func _peor_cambio() -> Array:
	var fila: Array = Juego.cartas_de(0)
	var ahora: float = Combo.resolver(fila, Juego.contexto_combo(false, 0)).total
	var peor := ahora * 0.9
	var elegido: Array = []
	for i in fila.size():
		for j in range(i + 1, fila.size()):
			if fila[i] == "" or fila[j] == "" or fila[i] == fila[j]:
				continue
			var otra := _cambiadas(fila, i, j)
			var total: float = Combo.resolver(otra, Juego.contexto_combo(false, 0)).total
			if total < peor and total > 0.0:
				peor = total
				elegido = [i, j]
	return elegido


static func _cambiadas(fila: Array, i: int, j: int) -> Array:
	var otra := fila.duplicate()
	otra[i] = fila[j]
	otra[j] = fila[i]
	return otra


# ------------------------------------------------------------ la faena
func _entrar(arriba: bool) -> void:
	fase = Fase.ENTRA
	_t = 0.0
	_desde_arriba = arriba
	_sala_con = true
	_ventana = ENTRAR + FAENA + MARGEN
	Sonido.tocar("mezclar", 0.6)
	Pareja.evento([Pareja.TRAMPA, tipo, _sitio, arriba])


## El invitado online: ve el guante y tiene el mismo rato para gritar.
func mostrar_espejo(que: String, sitio: Vector2, arriba: bool) -> void:
	tipo = que
	_sitio = sitio
	_entrar(arriba)


func _empezar() -> void:
	match tipo:
		"cartas":
			var cual := _peor_cambio()
			if cual.is_empty():
				limpiar()
				return
			_antes = {"i": cual[0], "j": cual[1], "vista": Juego.cartas_de(0).duplicate()}
			_sitio = Vector2(_x_ranura((cual[0] + cual[1]) * 0.5), 292)
			_entrar(false)
		"monedas":
			_sitio = Vector2(24, 36)
			_entrar(true)
		"bote":
			_sitio = Vector2(170, 296)
			_entrar(false)
		"oleada":
			pass  # esta espera a que la sala esté casi limpia


## El ensayo: el guante va a por tus monedas, y vuelve las veces que haga falta hasta que lo pilles.
func ensenar() -> void:
	if fase != Fase.NADA:
		return
	Juego.oro = maxi(Juego.oro, 20)
	tipo = "monedas"
	_empezar()


func _x_ranura(i: float) -> float:
	var b = p.barra_de(0)
	return b.position.x + b._origen.x + i * b._ancho + 16.0 if b != null else 100.0


func _hacer() -> void:
	if Red.espejo:
		return
	if tipo == "cartas" and Juego.cartas_de(0) != _antes.vista:
		# Has movido la fila mientras llegaba el guante: que no te la arregle sin querer.
		var cual := _peor_cambio()
		if cual.is_empty():
			limpiar()
			_sala_con = true
			return
		_antes = {"i": cual[0], "j": cual[1]}
	if tipo != "oleada":
		Juego.trampas_hechas += 1
	match tipo:
		"cartas":
			var fila := Juego.cartas_de(0)
			var otra := _cambiadas(fila, _antes.i, _antes.j)
			_antes["fila"] = otra.duplicate()
			Juego.cartas = otra
			Juego.cartas_cambiadas.emit()
			Sonido.tocar("carta", 0.7)
		"monedas":
			var quita := mini(MONEDAS_SISA + Juego.piso * 2, Juego.oro_de(0))
			_antes = {"oro": quita}
			Juego.gastar_oro(quita, 0)
			Sonido.tocar("moneda", 0.6)
		"bote":
			_antes = {"bote": 1}
			Juego.poner_bote(Juego.bote - 1)
			Sonido.tocar("moneda", 0.5)
		"precio":
			var r = _antes.articulo
			if not is_instance_valid(r) or r.is_queued_for_deletion():
				return
			_antes = {"datos": r.datos, "precio": int(r.datos.precio)}
			r.datos["precio"] = ceili(int(r.datos.precio) * RECARGO)
			p.repintar_tienda()
			Sonido.tocar("tick", 0.7)


func _deshacer() -> void:
	match tipo:
		"cartas":
			if _antes.has("fila") and Juego.cartas == _antes.fila:
				Juego.cartas = _cambiadas(Juego.cartas, _antes.i, _antes.j)
				Juego.cartas_cambiadas.emit()
		"monedas": Juego.ganar_oro(int(_antes.get("oro", 0)), 0)
		"bote": Juego.poner_bote(Juego.bote + int(_antes.get("bote", 0)))
		"precio":
			if _antes.has("datos") and _antes.datos.get("vendido", false):
				# Ya lo habías pagado con el recargo: te devuelven lo que te han cobrado de más.
				Juego.poner_oro(0, Juego.oro_de(0) + int(_antes.datos.precio) - maxi(1, int(_antes.precio) / 2))
			elif _antes.has("datos"):
				_antes.datos["precio"] = maxi(1, int(_antes.precio) / 2)  # y encima, a mitad de precio
				p.repintar_tienda()
		"oleada":
			p.retirar_oleada()


# ------------------------------------------------------------ acusar
## Lo pide quien juega. Devuelve true si había trampa.
func acusar(quien: Node2D = null) -> bool:
	if get_tree().paused or not (hay() or de_ensayo) or fase == Fase.CAZADO:
		return false
	if _ventana > 0.0:
		_cazar(quien)
		return true
	if _frio > 0.0:
		return false
	_frio = ENFRIAR
	var multa := mini(MULTA, Juego.oro_de(0))
	if multa > 0:
		Juego.gastar_oro(multa, 0)
	sellar(Idioma.t("¿TRAMPAS? ¿AQUÍ? -%d") % multa, false)
	return false


func _cazar(quien: Node2D) -> void:
	_deshacer()
	var premio := PREMIO + PREMIO_PISO * Juego.piso
	Juego.trampas_pilladas += 1
	Progreso.sumar("trampas", 1)
	Juego.ganar_oro(premio, 0)
	sellar(Idioma.t("¡TRAMPA! +%d") % premio, true)
	fase = Fase.CAZADO
	_t = 0.0
	_ventana = 0.0
	pillada.emit(tipo)
	p.al_pillar_trampa(quien, Juego.trampas_pilladas % CASTIGO_PIEZA == 0)
	if Juego.fiebre < Juego.FIEBRE_MAX and p.en_combate:
		Juego.subir_fiebre(1.0)


## El sello que cae en mitad de la pantalla. "bien": la has pillado; si no, te ríen la gracia.
func sellar(texto: String, bien: bool) -> void:
	_sello = texto
	_sello_t = 1.5
	_falsa = not bien
	_sello_color = COLOR_ROJO if bien else Color8(168, 154, 142)
	Sonido.tocar("impacto_fuerte" if bien else "perder", 0.8)
	Pareja.evento([Pareja.SELLO, texto, bien])
	if bien:
		fase = Fase.CAZADO if fase != Fase.NADA else fase
		_t = 0.0


# ------------------------------------------------------------ cada fotograma
func _process(delta: float) -> void:
	var real := delta / maxf(Engine.time_scale, 0.001)
	if _sello_t > 0.0:
		_sello_t = maxf(_sello_t - real, 0.0)
		queue_redraw()
	if get_tree().paused:
		return
	_frio = maxf(_frio - delta, 0.0)
	if fase == Fase.NADA:
		return
	queue_redraw()
	if fase == Fase.ESPERA:
		_reloj -= delta
		if _reloj <= 0.0 and tipo != "oleada":
			if p.en_combate:
				_empezar()
			else:
				limpiar()
		return
	_t += real
	if _ventana > 0.0:
		_ventana -= real
		if _ventana <= 0.0:
			_se_salio_con_la_suya()
	match fase:
		Fase.ENTRA:
			if _t >= ENTRAR:
				fase = Fase.HECHA
				_t = 0.0
				_hacer()
		Fase.HECHA:
			if _t >= FAENA:
				fase = Fase.HUYE
				_t = 0.0
		Fase.HUYE:
			if _t >= HUIR and _ventana <= 0.0:
				fase = Fase.NADA
		Fase.CAZADO:
			if _t >= CAZADO:
				limpiar()
				_sala_con = true


## Se acabó el tiempo: la trampa se queda. La primera vez de la vida, el Dueño se delata para que se
## aprenda que se le puede pillar.
func _se_salio_con_la_suya() -> void:
	if de_ensayo or Red.espejo or Progreso.visto("trampas", "explicada"):
		return
	Progreso.ver("trampas", "explicada")
	Progreso.guardar()
	p.mostrar_cartel(Idioma.t("LA CASA TE HA HECHO TRAMPA"),
			Idioma.t("CUANDO VEAS EL GUANTE BLANCO, PULSA %s Y LO PAGA") % p.tecla_trampa(), 3.2)


# ------------------------------------------------------------ dibujo
func _draw() -> void:
	if [Fase.ENTRA, Fase.HECHA, Fase.HUYE, Fase.CAZADO].has(fase) and not (fase == Fase.HUYE and _t > HUIR):
		_dibujar_guante()
	if _sello_t > 0.0:
		_dibujar_sello()


func _dibujar_guante() -> void:
	var dentro := 1.0
	match fase:
		Fase.ENTRA: dentro = smoothstep(0.0, 1.0, _t / ENTRAR)
		Fase.HUYE: dentro = 1.0 - ease(_t / HUIR, 2.0)
		Fase.CAZADO: dentro = 1.0 - smoothstep(0.6, 1.0, _t / CAZADO)
	var cuadro := 0
	if fase == Fase.HECHA:
		cuadro = 1
	elif fase == Fase.CAZADO:
		cuadro = 2
	elif fase == Fase.HUYE:
		cuadro = 1
	var sentido := -1.0 if _desde_arriba else 1.0
	var fuera := 74.0 * (1.0 - dentro)
	var temblor := Vector2(roundf(sin(_t * 70.0) * 3.0), 0) if fase == Fase.CAZADO else \
			Vector2(roundf(sin(_t * 9.0) * 4.0), 0) if fase == Fase.HECHA else Vector2.ZERO
	var punta := _sitio + Vector2(0, fuera * sentido) + temblor
	# Se le ve: un halo claro detrás, y al pillarlo, un foco.
	if fase == Fase.CAZADO:
		draw_circle(punta + Vector2(0, 22.0 * sentido), 44.0, Color(1.0, 0.9, 0.6, 0.16))
		draw_circle(punta + Vector2(0, 22.0 * sentido), 30.0, Color(1.0, 0.95, 0.75, 0.22))
	else:
		draw_circle(punta + Vector2(0, 16.0 * sentido), 22.0, Color(1.0, 1.0, 1.0, 0.09 * dentro))
	draw_set_transform(punta, 0.0, Vector2(1.5, 1.5 * sentido))
	draw_texture_rect_region(_tex, Rect2(-16, 0, 32, 40), Rect2(cuadro * 32, 0, 32, 40))
	draw_rect(Rect2(-5, 40, 11, 40), Color8(42, 31, 61))  # la manga, que sigue hasta fuera
	draw_set_transform(Vector2.ZERO)


func _dibujar_sello() -> void:
	var pasado := 1.5 - _sello_t
	var escala := lerpf(4.0, 2.0, ease(clampf(pasado / 0.14, 0.0, 1.0), 0.4)) * (1.0 if not _falsa else 0.6)
	var a := clampf(_sello_t / 0.3, 0.0, 1.0)
	var ancho := Juego.fuente_grande.get_string_size(_sello, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	draw_set_transform(Vector2(320, 150), -0.09 if not _falsa else 0.0, Vector2(escala, escala))
	var caja := Rect2(-ancho * 0.5 - 8.0, -14, ancho + 16.0, 22)
	draw_rect(caja, Color(0.08, 0.04, 0.08, 0.82 * a))
	draw_rect(caja, Color(_sello_color, a), false, 2.0)
	draw_string(Juego.fuente_grande, Vector2(-ancho * 0.5 + 1.0, 4), _sello, HORIZONTAL_ALIGNMENT_LEFT, -1, 16,
			Color(0.3, 0.05, 0.1, a))
	draw_string(Juego.fuente_grande, Vector2(-ancho * 0.5, 3), _sello, HORIZONTAL_ALIGNMENT_LEFT, -1, 16,
			Color(_sello_color.lightened(0.25), a))
	draw_set_transform(Vector2.ZERO)
