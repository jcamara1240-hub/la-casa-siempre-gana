class_name Menu
extends Control
## Menú principal, opciones y pausa. Funciona con ratón, teclado y mando.

signal jugar
signal continuar
signal ir_a_portada
signal ver_coleccion
signal ver_logros
signal ver_reto
signal reanudar
signal ver_online
signal ensayar
signal viajar(sala: Vector2i)

enum Vista { PRINCIPAL, OPCIONES, PAUSA, CONTROLES, CAMBIOS, TECLAS }

const ANCHO_BOTON := 260.0
const ALTO_BOTON := 18.0
const SEPARACION := 22.0
const SEPARACION_JUNTA := 20.0
const COLOR_CREMA := Color8(247, 236, 210)
const COLOR_ORO := Color8(247, 198, 74)
const COLOR_FONDO := Color8(20, 16, 30)
const COLOR_GRIS := Color8(168, 154, 142)
## La pantalla de controles: dónde empieza y cuánto mide cada columna (acción, teclado, mando).
const COLUMNAS := [[40.0, 220.0], [270.0, 190.0], [470.0, 140.0]]
const PANEL_CLIENTE := Rect2(8, 122, 172, 176)
const PANEL_ENCARGOS := Rect2(460, 122, 172, 176)
const NOMBRES_ACCION := {
	"arriba": "ARRIBA", "abajo": "ABAJO", "izquierda": "IZQUIERDA", "derecha": "DERECHA",
	"voltereta": "RODAR", "ordago": "ÓRDAGO", "trampa": "¡TRAMPA!", "interactuar": "INTERACTUAR",
			"cartas": "ORDENAR CARTAS",
}

var solo_titulo := false  # para el final del tráiler
var con_online := false  # hay relé configurado: se ofrece el cooperativo online

var _vista := Vista.PRINCIPAL
var _desde_pausa := false
var _items: Array = []
var _indice := 0
var _caen: Array = []
var _portada: Portada
var _salas := {}  # las del piso, para el mapa de la pausa
var _donde := Vector2i.ZERO
var _viajes: Array = []  # las salas a las que se puede ir desde el mapa
var _viaje := -1  # la señalada
var _cartas_fondo: Array = []
var _tex_premio: Texture2D  # lo que abre la categoría de cliente siguiente
var _objetivo: Dictionary = {}  # Progreso.siguiente_objetivo()
var _esperando := ""  # en CAMBIAR TECLAS: la acción que espera su tecla o botón nuevo


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	size = Vector2(640, 360)
	for id in CartasDB.CARTAS:
		_cartas_fondo.append(CartasDB.textura(id))
	_portada = Portada.new()
	for i in 7:
		_caen.append(_nueva_carta(randf_range(-60.0, 360.0)))


func abrir_principal() -> void:
	Progreso.preparar_encargos()
	_tex_premio = _textura_premio()
	_objetivo = Progreso.siguiente_objetivo()
	_desde_pausa = false
	_ir_a(Vista.PRINCIPAL)
	visible = true


## Con el piso, para enseñar el mapa a un lado; sin él (en el ensayo), solo los botones.
func abrir_pausa(salas := {}, donde := Vector2i.ZERO, viajes: Array = []) -> void:
	_viajes = viajes
	_salas = salas
	_donde = donde
	ResumenPausa.preparar()
	_desde_pausa = true
	_ir_a(Vista.PAUSA)
	visible = true


## Al salir de pantalla completa con la pausa ya abierta: que salga el botón para volver a ella.
func rehacer_pausa() -> void:
	if visible and _vista == Vista.PAUSA:
		_ir_a(Vista.PAUSA)


func cerrar() -> void:
	visible = false


func _ir_a(vista: Vista) -> void:
	_vista = vista
	_indice = 0
	_esperando = ""
	_viaje = -1
	var web := OS.has_feature("web")
	match vista:
		Vista.PRINCIPAL:
			# En el navegador un juego no puede cerrar la pestaña: el botón no haría nada.
			_items = ["jugar", "reto", "coleccion", "logros", "opciones"]
			if con_online:
				_items.insert(1, "online")
			if Guardado.hay_partida():
				_items.push_front("reanudar")
			if not web:
				_items.append("salir")
		Vista.PAUSA:
			_items = ["continuar", "opciones", "portada"]
			if web and not Juego.tactil and not PantallaWeb.completa:
				_items.insert(1, "pantalla")
		Vista.OPCIONES:
			_items = ["idioma", "musica", "efectos", "sacudida", "subtitulos", "numeros", "desglose", "vibracion",
				"controles", "cambios", "volver"]
			if not web:
				_items.insert(3, "pantalla")
		Vista.CONTROLES:
			_items = ["teclas", "volver"] if _desde_pausa else ["ensayo", "teclas", "volver"]
		Vista.CAMBIOS:
			_items = ["volver"]
		Vista.TECLAS:
			_items = Teclas.ACCIONES.map(func(a): return "tecla:" + a)
			_items.append_array(["fabrica", "volver"])
	queue_redraw()


func _nueva_carta(y: float) -> Dictionary:
	return {
		"pos": Vector2(randf_range(10.0, 630.0), y),
		"vel": randf_range(14.0, 34.0),
		"giro": randf_range(-0.8, 0.8),
		"ang": randf() * TAU,
		"tex": _cartas_fondo[randi() % _cartas_fondo.size()],
	}


func _process(delta: float) -> void:
	if not visible:
		return
	_portada.avanzar(delta)
	for i in _caen.size():
		var c: Dictionary = _caen[i]
		c.pos.y += c.vel * delta
		c.ang += c.giro * delta
		if c.pos.y > 400.0:
			_caen[i] = _nueva_carta(-40.0)
	queue_redraw()


func _inicio_botones() -> float:
	match _vista:
		Vista.PRINCIPAL: return 122.0
		Vista.CONTROLES: return 292.0 if _items.size() < 3 else 278.0
		Vista.CAMBIOS: return 318.0
	return 104.0


func _caja(i: int) -> Rect2:
	# Con muchas opciones (Opciones fuera de la web) se juntan un poco para que quepan todas.
	var paso := SEPARACION if _items.size() <= 10 else SEPARACION_JUNTA
	return Rect2(320.0 - ANCHO_BOTON * 0.5, _inicio_botones() + i * paso, ANCHO_BOTON, ALTO_BOTON)


func _boton_en(p: Vector2) -> int:
	for i in _items.size():
		if _caja(i).has_point(p):
			return i
	return -1


func _gui_input(evento: InputEvent) -> void:
	if _esperando != "":
		if evento is InputEventMouseButton and evento.pressed:  # un clic fuera la deja como estaba
			_esperando = ""
			accept_event()
			queue_redraw()
		return
	if evento is InputEventMouseMotion:
		var i := _boton_en(evento.position)
		if i != -1 and i != _indice:
			_indice = i
			Sonido.tocar("mover")
		var sala := _viaje_en(evento.position)
		if sala != _viaje:
			_viaje = sala
			if sala != -1:
				Sonido.tocar("mover")
	elif evento is InputEventMouseButton and evento.pressed and evento.button_index == MOUSE_BUTTON_LEFT:
		var i := _boton_en(evento.position)
		if i != -1:
			_indice = i
			_activar(_items[i], 1)
			return
		_viaje = _viaje_en(evento.position)
		if _viaje != -1:
			_viajar()


## La sala del mapa de la pausa que hay en ese punto, si se puede ir (-1: ninguna).
func _viaje_en(p: Vector2) -> int:
	if _vista == Vista.PAUSA:
		for i in _viajes.size():
			if ResumenPausa.casilla_sala(_viajes[i]).grow(2.0).has_point(p):
				return i
	return -1


func _viajar() -> void:
	Sonido.tocar("clic")
	cerrar()
	viajar.emit(_viajes[_viaje])


func _unhandled_input(evento: InputEvent) -> void:
	if not visible:
		return
	if _esperando != "":
		_recibir_tecla(evento)
		return
	# Start o la P en la pausa (o en las opciones abiertas desde ella) vuelve a la partida.
	var con_p: bool = Teclas.es_pausa(evento) and evento.keycode != KEY_ESCAPE
	if (con_p or Mando.accion(evento) == "pausa") and _vista != Vista.PRINCIPAL:
		if _desde_pausa:
			Sonido.tocar("clic")
			cerrar()
			continuar.emit()
		else:
			_atras()
		get_viewport().set_input_as_handled()
		return
	match Mando.tecla(evento):
		KEY_UP, KEY_W:
			_viaje = -1
			_indice = wrapi(_indice - 1, 0, _items.size())
			Sonido.tocar("mover")
		KEY_DOWN, KEY_S:
			_viaje = -1
			_indice = wrapi(_indice + 1, 0, _items.size())
			Sonido.tocar("mover")
		KEY_ENTER, KEY_KP_ENTER, KEY_SPACE:
			if _viaje != -1:
				_viajar()
			else:
				_activar(_items[_indice], 1)
		KEY_LEFT, KEY_A:
			_cambiar_con_flechas(-1)
		KEY_RIGHT, KEY_D:
			_cambiar_con_flechas(1)
		KEY_ESCAPE:
			_atras()
		_:
			return
	get_viewport().set_input_as_handled()


## CAMBIAR TECLAS, esperando: la tecla (o el botón) que llegue es la nueva de la acción. Esc o
## Start la dejan como estaba; lo que no vale para esa acción (un botón para moverse) no cuenta.
func _recibir_tecla(evento: InputEvent) -> void:
	var hecho := false
	var cancelar := false
	if evento is InputEventKey and evento.pressed and not evento.echo:
		var k: Key = evento.physical_keycode if evento.physical_keycode != KEY_NONE else evento.keycode
		cancelar = k == KEY_ESCAPE
		hecho = not cancelar and Teclas.asignar(_esperando, k)
	elif evento is InputEventJoypadButton and evento.pressed:
		cancelar = evento.button_index == JOY_BUTTON_START
		hecho = not cancelar and Teclas.asignar_boton(_esperando, evento.button_index)
	if not (hecho or cancelar):
		return
	get_viewport().set_input_as_handled()
	_esperando = ""
	if hecho:
		Juego.guardar_ajustes()
	Sonido.tocar("clic" if hecho else "mover")
	queue_redraw()


func _cambiar_con_flechas(sentido: int) -> void:
	if _vista == Vista.OPCIONES and _items[_indice] != "volver":
		_activar(_items[_indice], sentido)
	elif _vista == Vista.PAUSA and not _viajes.is_empty():
		if _viaje == -1:
			_viaje = 0 if sentido > 0 else _viajes.size() - 1
		else:
			_viaje = wrapi(_viaje + sentido, 0, _viajes.size())
		Sonido.tocar("mover")


func _atras() -> void:
	match _vista:
		Vista.OPCIONES:
			_ir_a(Vista.PAUSA if _desde_pausa else Vista.PRINCIPAL)
		Vista.CONTROLES, Vista.CAMBIOS:
			_ir_a(Vista.OPCIONES)
		Vista.TECLAS:
			_ir_a(Vista.CONTROLES)
		Vista.PAUSA:
			cerrar()
			continuar.emit()


func _activar(id: String, sentido: int) -> void:
	Sonido.tocar("clic")
	match id:
		"coleccion":
			cerrar()
			ver_coleccion.emit()
		"logros":
			cerrar()
			ver_logros.emit()
		"reto":
			cerrar()
			ver_reto.emit()
		"reanudar":
			cerrar()
			reanudar.emit()
		"online":
			cerrar()
			ver_online.emit()
		"musica":
			Juego.cambiar_volumenes(_siguiente_volumen(Juego.volumen_musica, sentido), Juego.volumen_efectos)
		"efectos":
			Juego.cambiar_volumenes(Juego.volumen_musica, _siguiente_volumen(Juego.volumen_efectos, sentido))
		"jugar":
			cerrar()
			jugar.emit()
		"ensayo":
			cerrar()
			ensayar.emit()
		"continuar":
			cerrar()
			continuar.emit()
		"opciones":
			_ir_a(Vista.OPCIONES)
		"controles":
			_ir_a(Vista.CONTROLES)
		"cambios":
			_ir_a(Vista.CAMBIOS)
		"teclas":
			_ir_a(Vista.TECLAS)
		"fabrica":
			Teclas.de_fabrica()
			Juego.guardar_ajustes()
		"portada":
			ir_a_portada.emit()
		"salir":
			Sonido.salir(get_tree())
		"volver":
			_atras()
		var tecla when tecla.begins_with("tecla:"):
			_esperando = tecla.trim_prefix("tecla:")
		"idioma":
			var i := Idioma.IDIOMAS.find(Idioma.actual)
			Juego.cambiar_idioma(Idioma.IDIOMAS[wrapi(i + sentido, 0, Idioma.IDIOMAS.size())])
		"pantalla":
			if OS.has_feature("web"):
				PantallaWeb.alternar()
			else:
				Juego.cambiar_pantalla_completa(not Juego.pantalla_completa)
		"sacudida":
			Juego.siguiente_sacudida()
		"subtitulos":
			Juego.subtitulos = not Juego.subtitulos
			Juego.guardar_ajustes()
		"numeros":
			Juego.numeros_dano = not Juego.numeros_dano
			Juego.guardar_ajustes()
		"desglose":
			Juego.desglose_ciclo = not Juego.desglose_ciclo
			Juego.guardar_ajustes()
			Juego.guardar_ajustes()
		"vibracion":
			Mando.vibracion = not Mando.vibracion
			Juego.guardar_ajustes()
			Mando.vibrar(Mando.VIBRAR_GOLPE)  # para notar cómo es


## Va de diez en diez y da la vuelta: con Enter se puede llegar a cualquier valor.
func _siguiente_volumen(actual: float, sentido: int) -> float:
	var pasos := wrapi(roundi(actual * 10.0) + sentido, 0, 11)
	return pasos / 10.0


func _si_no(valor: bool) -> String:
	return Idioma.t("SÍ") if valor else Idioma.t("NO")


## SÍ, SUAVE o NO.
func _sacudida() -> String:
	return Idioma.t("SUAVE") if Juego.sacudida and Juego.sacudida_suave else _si_no(Juego.sacudida)


func _texto(id: String) -> String:
	var texto := id
	match id:
		"jugar": texto = Idioma.t("JUGAR")
		"coleccion": texto = Idioma.t("COLECCIÓN")
		"logros": texto = Idioma.t("LOGROS")
		"reto": texto = Idioma.t("RETO DIARIO")
		"online": texto = Idioma.t("COOPERATIVO ONLINE")
		"reanudar": texto = Idioma.t("CONTINUAR PARTIDA")
		"musica": texto = Idioma.t("MÚSICA: %d%%") % roundi(Juego.volumen_musica * 100.0)
		"efectos": texto = Idioma.t("EFECTOS: %d%%") % roundi(Juego.volumen_efectos * 100.0)
		"opciones": texto = Idioma.t("OPCIONES")
		"salir": texto = Idioma.t("SALIR")
		"continuar": texto = Idioma.t("CONTINUAR")
		"portada": texto = Idioma.t("MENÚ PRINCIPAL")
		"volver": texto = Idioma.t("VOLVER")
		"controles": texto = Idioma.t("CONTROLES")
		"cambios": texto = Idioma.t("QUÉ HAY NUEVO")
		"idioma": texto = Idioma.t("IDIOMA: %s") % Idioma.NOMBRES[Idioma.actual]
		"pantalla": texto = Idioma.t("PANTALLA COMPLETA: %s") % _si_no(
				PantallaWeb.completa if OS.has_feature("web") else Juego.pantalla_completa)
		"sacudida": texto = Idioma.t("SACUDIDA DE PANTALLA: %s") % _sacudida()
		"subtitulos": texto = Idioma.t("SUBTÍTULOS: %s") % _si_no(Juego.subtitulos)
		"numeros": texto = Idioma.t("NÚMEROS DE DAÑO: %s") % _si_no(Juego.numeros_dano)
		"vibracion": texto = Idioma.t("VIBRACIÓN DEL MANDO: %s") % _si_no(Mando.vibracion)
		"desglose": texto = Idioma.t("CUENTA DE LAS CARTAS: %s") % _si_no(Juego.desglose_ciclo)
		"ensayo": texto = Idioma.t("APRENDER A JUGAR (2 MINUTOS)")
		"teclas": texto = Idioma.t("CAMBIAR TECLAS Y BOTONES")
		"fabrica": texto = Idioma.t("TECLAS DE FÁBRICA") + ("" if Teclas.es_de_fabrica() else " *")
	if id.begins_with("tecla:"):
		texto = _texto_tecla(id.trim_prefix("tecla:"))
	return texto


## "RODAR: ESPACIO / A": la tecla y el botón de ahora. Esperando, lo que hay que hacer.
func _texto_tecla(accion: String) -> String:
	if accion == _esperando:
		return Idioma.t("PULSA LA TECLA O EL BOTÓN") if Teclas.BOTONES_FABRICA.has(accion) \
				else Idioma.t("PULSA LA TECLA")
	var partes: Array = []
	if Teclas.TECLAS_FABRICA.has(accion):
		partes.append(Teclas.nombre(accion))
	if Teclas.BOTONES_FABRICA.has(accion):
		partes.append(Mando.nombre(accion))
	return "%s: %s" % [Idioma.t(NOMBRES_ACCION[accion]), " / ".join(partes)]


func _draw() -> void:
	if _desde_pausa:
		draw_rect(Rect2(0, 0, 640, 360), Color(0.06, 0.05, 0.1, 0.88))
	else:
		_dibujar_fondo()
	var cabecera := ""
	match _vista:
		Vista.PRINCIPAL: _dibujar_titulo()
		Vista.OPCIONES: cabecera = Idioma.t("OPCIONES")
		Vista.PAUSA: cabecera = Idioma.t("PAUSA")
		Vista.CONTROLES: cabecera = Idioma.t("CONTROLES")
		Vista.CAMBIOS: cabecera = Idioma.t("QUÉ HAY NUEVO")
		Vista.TECLAS: cabecera = Idioma.t("CAMBIAR TECLAS Y BOTONES")
	if cabecera != "":
		var ancho := Juego.fuente_grande.get_string_size(cabecera, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
		draw_string(Juego.fuente_grande, Vector2(320.0 - ancho * 0.5, 92), cabecera,
				HORIZONTAL_ALIGNMENT_LEFT, -1, 16, COLOR_ORO)
	for i in _items.size():
		_dibujar_boton(i)
	if _vista == Vista.PRINCIPAL and not solo_titulo:
		_dibujar_instrucciones()
		_dibujar_cliente()
		_dibujar_encargos()
	if _vista == Vista.PAUSA and not _salas.is_empty():
		ResumenPausa.pintar(self, _salas, _donde, get_local_mouse_position(), _viajes, _viaje)
	if _vista == Vista.CONTROLES:
		_dibujar_controles()
	if _vista == Vista.CAMBIOS:
		_dibujar_cambios()
	if _vista == Vista.TECLAS:
		var notas := notas_teclas()
		for i in notas.size():
			draw_string(Juego.fuente, Vector2(0, 336 + i * 12), notas[i], HORIZONTAL_ALIGNMENT_CENTER, 640, 8,
					COLOR_GRIS)


func _dibujar_fondo() -> void:
	_portada.pintar(self)
	for c in _caen:
		draw_set_transform(c.pos, c.ang)
		draw_texture(c.tex, Vector2(-16, -22), Color(0.6, 0.55, 0.68))
	draw_set_transform(Vector2.ZERO)
	if _vista != Vista.PRINCIPAL:  # en las opciones, el casino se queda de fondo y a oscuras
		draw_rect(Rect2(0, 0, 640, 360), Color(COLOR_FONDO, 0.84))


func _dibujar_titulo() -> void:
	var titulo := Idioma.t("LA CASA SIEMPRE GANA")
	var ancho := Juego.fuente_grande.get_string_size(titulo, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x * 2.0
	_portada.pintar_marquesina(self, ancho)
	var origen := Vector2(320.0 - ancho * 0.5, 92)
	var neon := COLOR_ORO.darkened(1.0 - _portada.brillo())
	for capa in [[Vector2(2, 2), Color8(143, 35, 64)], [Vector2.ZERO, neon]]:
		draw_set_transform(origen + capa[0], 0.0, Vector2(2, 2))
		draw_string(Juego.fuente_grande, Vector2.ZERO, titulo, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, capa[1])
	draw_set_transform(Vector2.ZERO)


func _dibujar_boton(i: int) -> void:
	var caja := _caja(i)
	var elegido := i == _indice and _viaje == -1
	Portada.boton(self, caja, _texto(_items[i]), true, elegido)


func _textura_premio() -> Texture2D:
	match String(Progreso.premio.get("tipo", "")):
		"carta": return CartasDB.textura(Progreso.premio.id)
		"objeto": return ObjetosDB.textura(Progreso.premio.id)
	return null


## A la izquierda: qué categoría de cliente tienes, qué abre la siguiente y cuánto falta.
func _dibujar_cliente() -> void:
	draw_rect(PANEL_CLIENTE, Color(COLOR_FONDO, 0.92))
	draw_rect(PANEL_CLIENTE, Color8(74, 52, 102), false, 1.0)
	var x := PANEL_CLIENTE.position.x
	var ancho := PANEL_CLIENTE.size.x
	_centrado(EncargosDB.categoria(Progreso.nivel_cliente), x, 135, ancho, COLOR_ORO)
	_centrado(Idioma.t("NIVEL %d") % Progreso.nivel_cliente, x, 146, ancho, COLOR_GRIS)
	var nombre := ""
	match String(Progreso.premio.get("tipo", "")):
		"carta":
			nombre = CartasDB.nombre(Progreso.premio.id)
			draw_texture(_tex_premio, Vector2(x + ancho * 0.5 - 16.0, 166))
		"objeto":
			nombre = ObjetosDB.nombre(Progreso.premio.id)
			draw_texture_rect(_tex_premio, Rect2(x + ancho * 0.5 - 16.0, 172, 32, 32), false)
	if nombre != "":
		_centrado(Idioma.t("PRÓXIMO PREMIO"), x, 161, ancho, COLOR_GRIS)
		_centrado(nombre.to_upper(), x, 222, ancho, COLOR_CREMA)
	var coste := EncargosDB.coste(Progreso.nivel_cliente)
	_barra_progreso(Rect2(x + 14, 230, ancho - 52, 6), Progreso.puntos_cliente, coste)
	if _objetivo.is_empty():
		return
	draw_multiline_string(Juego.fuente, Vector2(x + 6, 252), Idioma.t("SIGUIENTE: %s") % _objetivo.texto,
			HORIZONTAL_ALIGNMENT_CENTER, ancho - 12, 8, 3, COLOR_GRIS)
	_barra_progreso(Rect2(x + 14, 286, ancho - 52, 6), int(_objetivo.actual), int(_objetivo.meta))


## A la derecha: los tres encargos en marcha, con lo que dan y lo que llevas de cada uno.
func _dibujar_encargos() -> void:
	draw_rect(PANEL_ENCARGOS, Color(COLOR_FONDO, 0.92))
	draw_rect(PANEL_ENCARGOS, Color8(74, 52, 102), false, 1.0)
	var x := PANEL_ENCARGOS.position.x
	var ancho := PANEL_ENCARGOS.size.x
	_centrado(Idioma.t("ENCARGOS DE LA CASA"), x, 135, ancho, COLOR_ORO)
	for i in Progreso.encargos.size():
		var e: Dictionary = Progreso.encargos[i]
		var y := 152.0 + i * 48.0
		draw_multiline_string(Juego.fuente, Vector2(x + 6, y), EncargosDB.texto(e), HORIZONTAL_ALIGNMENT_LEFT,
				ancho - 12, 8, 2, COLOR_CREMA)
		_barra_progreso(Rect2(x + 6, y + 18, ancho - 70, 6), EncargosDB.llevas(e, Progreso.contadores), int(e.meta))
		for k in int(e.puntos):  # una ficha por punto
			draw_circle(Vector2(x + ancho - 8.0 - k * 8.0, y + 21), 3.0, COLOR_ORO)
			draw_circle(Vector2(x + ancho - 8.0 - k * 8.0, y + 21), 1.0, Color8(143, 35, 64))


func _centrado(texto: String, x: float, y: float, ancho: float, color: Color) -> void:
	draw_string(Juego.fuente, Vector2(x, y), texto, HORIZONTAL_ALIGNMENT_CENTER, ancho, 8, color)


func _barra_progreso(caja: Rect2, actual: int, meta: int) -> void:
	draw_rect(caja, Color8(42, 31, 61))
	draw_rect(Rect2(caja.position, Vector2(caja.size.x * clampf(float(actual) / maxi(meta, 1), 0.0, 1.0), caja.size.y)),
			COLOR_ORO)
	draw_rect(caja, COLOR_GRIS, false, 1.0)
	draw_string(Juego.fuente, Vector2(caja.end.x + 4, caja.end.y + 1), "%d/%d" % [actual, meta],
			HORIZONTAL_ALIGNMENT_LEFT, -1, 8, COLOR_CREMA)


func _dibujar_instrucciones() -> void:
	var lineas := instrucciones()
	draw_rect(Rect2(100, 300, 440, 50), Color(COLOR_FONDO, 0.82))
	for i in lineas.size():
		draw_string(Juego.fuente, Vector2(0, 306 + i * 12), lineas[i], HORIZONTAL_ALIGNMENT_CENTER, 640, 8,
				COLOR_GRIS)


## La tabla de controles (los botones, los del mando que se está usando) y las notas de debajo.
func _dibujar_controles() -> void:
	var y := 118.0
	for c in [1, 2]:
		draw_string(Juego.fuente, Vector2(COLUMNAS[c][0], y), [Idioma.t("TECLADO"), Idioma.t("MANDO")][c - 1],
				HORIZONTAL_ALIGNMENT_LEFT, COLUMNAS[c][1], 8, COLOR_ORO)
	for fila in filas_controles():
		y += 14.0
		for c in 3:
			draw_string(Juego.fuente, Vector2(COLUMNAS[c][0], y), fila[c], HORIZONTAL_ALIGNMENT_LEFT, COLUMNAS[c][1],
					8, COLOR_CREMA if c == 0 else COLOR_GRIS)
	y += 8.0
	for nota in notas_controles():
		y += 14.0
		draw_string(Juego.fuente, Vector2(0, y), nota, HORIZONTAL_ALIGNMENT_CENTER, 640, 8, COLOR_GRIS)


## Las versiones de CambiosDB, de la más nueva hacia atrás, mientras quepan encima del botón.
func _dibujar_cambios() -> void:
	for bloque in cambios_visibles():
		draw_string(Juego.fuente, Vector2(0, bloque.y), Idioma.t("VERSIÓN %s") % bloque.version,
				HORIZONTAL_ALIGNMENT_CENTER, 640, 8, COLOR_ORO)
		for i in bloque.lineas.size():
			draw_string(Juego.fuente, Vector2(0, bloque.y + 13.0 + i * 11.0), Idioma.t(bloque.lineas[i]),
					HORIZONTAL_ALIGNMENT_CENTER, 640, 8, COLOR_CREMA)


## Las versiones que caben en la pantalla, con la altura de su título: [{version, lineas, y}].
func cambios_visibles() -> Array:
	var y := 118.0
	var fuera: Array = []
	for v in CambiosDB.VERSIONES:
		var alto: float = 13.0 + v.lineas.size() * 11.0
		if y + alto - 11.0 > 304.0:
			break
		fuera.append({"version": v.version, "lineas": v.lineas, "y": y})
		y += alto + 7.0
	return fuera


## Las filas de la pantalla de controles, ya traducidas: [acción, teclado, mando].
func filas_controles() -> Array:
	return [
		[Idioma.t("MOVERSE"), Teclas.texto_mover(), Idioma.t("STICK O CRUCETA")],
		[Idioma.t("RODAR (ESQUIVAS TODO)"), Teclas.texto("voltereta"), Mando.nombre("voltereta")],
		[Idioma.t("ÓRDAGO (BORRA LAS BALAS)"), Teclas.texto("ordago"), Mando.nombre("ordago")],
		[Idioma.t("ACUSAR A LA CASA DE TRAMPA"), Teclas.texto("trampa"), Mando.nombre("trampa")],
		[Idioma.t("VOLCAR MESAS, COMPRAR Y JUGAR"), Teclas.texto("interactuar"), Mando.nombre("interactuar")],
		[Idioma.t("ORDENAR LAS CARTAS"), Idioma.t("ARRASTRARLAS CON EL RATÓN"), Mando.nombre("cartas")],
		[Idioma.t("PAUSAR"), Teclas.texto_pausa(), Mando.nombre("pausa")],
	]


func notas_controles() -> Array:
	return [
		Idioma.t("TU PERSONAJE ATACA SOLO: TÚ ESQUIVAS Y PONES LAS CARTAS EN ORDEN."),
		Idioma.t("PAREJA EN UN TECLADO: TECLAS FIJAS. J1: WASD, ESPACIO, Q Y E."),
		Idioma.t("J2: FLECHAS, INTRO (RODAR), MAYÚS DCHA. (ÓRDAGO) Y FIN (INTERACTUAR)."),
	]


## Debajo de CAMBIAR TECLAS: cómo se hace y a quién no le afecta.
func notas_teclas() -> Array:
	return [
		Idioma.t("ELIGE UNA Y PULSA LA NUEVA. ESC: DEJARLA COMO ESTABA."),
		Idioma.t("CON EL TECLADO REPARTIDO ENTRE DOS, CADA MITAD TIENE SUS TECLAS FIJAS."),
	]


## Las cuatro líneas de abajo, ya traducidas: con el mando enseñan sus botones.
func instrucciones() -> Array:
	if Mando.activo:
		return [
			Idioma.t("MUÉVETE CON EL STICK O LA CRUCETA. TU PERSONAJE ATACA SOLO."),
			Idioma.t("CADA CICLO, TUS CARTAS SE EJECUTAN DE IZQUIERDA A DERECHA."),
			Idioma.t("EL ORDEN IMPORTA: ORDÉNALAS CON %s ENTRE SALA Y SALA.") % Mando.nombre("cartas"),
			Idioma.t("%s: RODAR (ESQUIVAS TODO). %s: ÓRDAGO (BORRA LAS BALAS). %s: VOLCAR MESAS.") % [
				Mando.nombre("voltereta"), Mando.nombre("ordago"), Mando.nombre("interactuar")],
		]
	if Juego.tactil:
		return [
			Idioma.t("DESLIZA EL DEDO POR LA SALA PARA ANDAR. TU PERSONAJE ATACA SOLO."),
			Idioma.t("CADA CICLO, TUS CARTAS SE EJECUTAN DE IZQUIERDA A DERECHA."),
			Idioma.t("EL ORDEN IMPORTA: PONLAS BIEN ENTRE SALA Y SALA."),
			Idioma.t("BOTONES DE LA DERECHA: RODAR (ESQUIVAS TODO) Y ÓRDAGO (BORRA LAS BALAS)."),
		]
	return [
		Idioma.t("MUÉVETE CON %s. TU PERSONAJE ATACA SOLO.") % Teclas.texto_mover(),
		Idioma.t("CADA CICLO, TUS CARTAS SE EJECUTAN DE IZQUIERDA A DERECHA."),
		Idioma.t("EL ORDEN IMPORTA: PONLAS BIEN ENTRE SALA Y SALA."),
		Idioma.t("%s: RODAR (ESQUIVAS TODO). %s: ÓRDAGO (BORRA LAS BALAS). %s: VOLCAR MESAS.") % [
			Teclas.nombre("voltereta"), Teclas.nombre("ordago"), Teclas.nombre("interactuar")],
	]
