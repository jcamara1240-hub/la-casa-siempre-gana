class_name CinematicaJefe
extends CanvasLayer
## La presentación de cada jefe, como en los juegos de lucha y sin una palabra que traducir:
##   1. la pantalla se raja y asoman sus ojos,
##   2. pantalla partida: tú contra él, y el VS que cae en medio,
##   3. él te echa de tu mitad y hace lo suyo (muerde, dispara, enseña el póker...),
##   4. se te viene encima y empieza la pelea.
## El cartel con el nombre lo pone main.gd después.
##
## Los retratos los dibuja tools/generar_retratos.py: tiras de fotogramas de 320x300. Todo el tiempo va
## a mano (sin tweens): así se comporta igual en el juego y en las pruebas, con pausa o sin ella. El
## guion está escrito en segundos de los de DURACION; si dura menos, se cuenta entero más deprisa.

signal terminada

const DURACION := 3.6
const DURACION_DESFILE := 2.0  # en el desfile hay 13 jefes seguidos: más corta
const CAPA := 95
const PANTALLA := Rect2(0, 0, 640, 360)
const TAM := Vector2(320, 300)  # un fotograma
const COLUMNAS := 5
const FOTOGRAMAS := 10
const FOTOGRAMAS_PJ := 5

# El guion
const T_OJOS := 0.16
const T_BRILLO := 0.55
const T_PARTIDA := 0.95
const T_CHOQUE := 1.2
const T_VS := 1.32
const T_EMPUJA := 2.05
const T_GOLPE := 2.62
const T_FIN := 3.3
## Lo que se ve seguro antes de que una tecla la salte: se entra aporreando botones.
const VER := 1.35

const CREMA := Color8(247, 236, 210)
const ORO := Color8(247, 198, 74)
const TINTA := Color8(14, 10, 22)
const TECLAS_SALTAR := [KEY_ENTER, KEY_KP_ENTER, KEY_SPACE, KEY_ESCAPE]
const BOTONES_SALTAR := [JOY_BUTTON_A, JOY_BUTTON_START]

## Por jefe: su color, dónde tiene los ojos y la boca en el retrato, qué suelta y cómo suena.
const ESTILOS := {
	"pez": {"color": Color8(64, 150, 220), "ojos": Vector2(112, 104), "boca": Vector2(70, 180),
		"suelta": "burbuja", "suena": "remate"},
	"tragaperras": {"color": Color8(224, 168, 48), "ojos": Vector2(150, 122), "boca": Vector2(150, 220),
		"suelta": "moneda", "suena": "premio_gordo"},
	"ruleta": {"color": Color8(196, 48, 66), "ojos": Vector2(160, 136), "boca": Vector2(160, 185), "suelta": "ficha",
		"suena": "bola"},
	"baccarat": {"color": Color8(150, 96, 200), "ojos": Vector2(160, 108), "boca": Vector2(74, 220), "suelta": "carta",
		"suena": "mezclar"},
	"blackjack": {"color": Color8(46, 150, 104), "ojos": Vector2(160, 136), "boca": Vector2(220, 170), "suelta": "tajo",
		"suena": "barrido"},
	"dados": {"color": Color8(232, 120, 52), "ojos": Vector2(142, 172), "boca": Vector2(142, 250), "suelta": "grieta",
		"suena": "mesa_rota"},
	"revolver": {"color": Color8(206, 84, 48), "ojos": Vector2(160, 140), "boca": Vector2(68, 236), "suelta": "balazo",
		"suena": "escopeta"},
	"bingo": {"color": Color8(224, 92, 164), "ojos": Vector2(160, 114), "boca": Vector2(120, 250), "suelta": "bola",
		"suena": "rodillo"},
	"trilero": {"color": Color8(206, 160, 56), "ojos": Vector2(160, 214), "boca": Vector2(160, 280), "suelta": "ficha",
		"suena": "carta_coger"},
	"cajero": {"color": Color8(92, 172, 112), "ojos": Vector2(160, 64), "boca": Vector2(160, 262), "suelta": "moneda",
		"suena": "comprar"},
	"coctelero": {"color": Color8(56, 170, 190), "ojos": Vector2(160, 124), "boca": Vector2(60, 90),
			"suelta": "burbuja",
		"suena": "explosion"},
	"poker": {"color": Color8(40, 132, 92), "ojos": Vector2(160, 126), "boca": Vector2(150, 250), "suelta": "carta",
		"suena": "mult"},
	"dueno": {"color": Color8(150, 30, 60), "ojos": Vector2(160, 138), "boca": Vector2(70, 170), "suelta": "todo",
		"suena": "transformacion"},
}
const POR_DEFECTO := {"color": Color8(200, 50, 60), "ojos": Vector2(160, 130), "boca": Vector2(160, 200),
	"suelta": "ficha", "suena": "remate"}
const LETRA_V: PackedVector2Array = [Vector2(-52, -36), Vector2(-32, -36), Vector2(-27, 4), Vector2(-9, -36),
	Vector2(11, -36), Vector2(-22, 36), Vector2(-42, 36)]
const LETRA_S: PackedVector2Array = [Vector2(59, -36), Vector2(25, -36), Vector2(15, -27), Vector2(11, -4),
	Vector2(17, 5), Vector2(33, 5), Vector2(31, 19), Vector2(5, 19), Vector2(1, 36), Vector2(37, 36),
	Vector2(47, 27), Vector2(52, 1),
	Vector2(46, -9), Vector2(30, -9), Vector2(32, -20), Vector2(56, -20)]
const COLOR_PJ := {
	"tahur": Color8(112, 72, 156), "borracho": Color8(200, 104, 44), "crupier": Color8(38, 118, 92),
	"guarda": Color8(66, 52, 96), "heredera": Color8(60, 140, 190), "mago": Color8(44, 92, 160),
}

var _activa := false
var _t := 0.0
var _u := 0.0  # el tiempo del guion
var _dur := DURACION
var _estilo: Dictionary = POR_DEFECTO
var _textura: Texture2D
var _grande := false  # hay retrato; si no, se amplía el muñeco de la partida
var _hframes := 1
var _rivales: Array = []  # [textura, color] de quien juega: uno o dos
var _sonado := {}
var _temblor := Vector2.ZERO
var _lienzo: Control


func _init() -> void:
	layer = CAPA


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_lienzo = Control.new()
	_lienzo.size = PANTALLA.size
	_lienzo.clip_contents = true
	_lienzo.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_lienzo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_lienzo.draw.connect(_pintar)
	add_child(_lienzo)
	visible = false


## La lanza y vuelve en seguida; emite "terminada" al acabar o al saltarla. Si no hay textura, o las
## pruebas la tienen apagada, termina en el acto: quien quiera esperarla mira antes en_curso(), porque
## esa "terminada" ya ha pasado. "quienes" son los personajes que se le enfrentan.
func lanzar(id: String, textura: Texture2D, hframes: int, duracion := -1.0, quienes: Array = []) -> void:
	if not Juego.cinematica_jefe or textura == null:
		terminada.emit()
		return
	_estilo = ESTILOS.get(id, POR_DEFECTO)
	var ruta := "res://assets/retratos/%s.png" % id
	_grande = ResourceLoader.exists(ruta)
	_textura = load(ruta) if _grande else textura
	_hframes = maxi(hframes, 1)
	_rivales = []
	for pj in (quienes if not quienes.is_empty() else [Juego.personaje]):
		var suya := "res://assets/retratos/pj_%s.png" % pj
		if ResourceLoader.exists(suya):
			_rivales.append([load(suya), COLOR_PJ.get(pj, COLOR_PJ.tahur)])
	_dur = duracion if duracion > 0.0 else DURACION
	_t = 0.0
	_u = 0.0
	_sonado = {}
	_lienzo.self_modulate.a = 1.0
	visible = true
	_activa = true
	_lienzo.queue_redraw()


func en_curso() -> bool:
	return _activa


func _process(delta: float) -> void:
	if not _activa:
		return
	# Su propio reloj, sin la cámara lenta ni las paradas del juego: siempre acaba en _dur segundos.
	_t += delta / maxf(Engine.time_scale, 0.001)
	_u = _t * DURACION / _dur
	_sonar()
	_temblor = Vector2.ZERO
	if Juego.sacudida:
		var fuerza := (_golpe(T_PARTIDA, 0.18) * 4.0 + _golpe(T_CHOQUE, 0.3) * 8.0 + _golpe(T_VS, 0.2) * 5.0
				+ _golpe(T_GOLPE, 0.45) * 10.0) * (Juego.SACUDIDA_SUAVE if Juego.sacudida_suave else 1.0)
		_temblor = (Vector2(sin(_t * 97.0), cos(_t * 83.0)) * fuerza).round()
	_lienzo.queue_redraw()
	if _t >= _dur:
		_cerrar()


## De 1 a 0 a partir de un momento del guion: destellos, temblores.
func _golpe(cuando: float, dura: float) -> float:
	return 1.0 - (_u - cuando) / dura if _u >= cuando and _u < cuando + dura else 0.0


## Cuánto lleva hecho un tramo, de 0 a 1.
func _tramo(desde: float, hasta: float) -> float:
	return clampf((_u - desde) / (hasta - desde), 0.0, 1.0)


func _sonar() -> void:
	_suena(0.0, "rajo")
	_suena(T_BRILLO, "por_los_pelos", 1.5)
	_suena(T_PARTIDA, "voltereta", 0.7)
	_suena(T_CHOQUE, "metralla")
	_suena(T_CHOQUE, "impacto_fuerte", 0.8)
	_suena(T_VS, "oleada")
	_suena(T_EMPUJA, "barrido", 0.6)
	_suena(T_GOLPE, _estilo.suena)
	_suena(T_GOLPE, "impacto_fuerte", 0.6)


func _suena(cuando: float, nombre: String, tono := 1.0) -> void:
	var clave := "%s%.2f" % [nombre, cuando]
	if _u >= cuando and not _sonado.has(clave):
		_sonado[clave] = true
		var eco := Red.eco
		Red.eco = false  # en línea, el invitado tiene su propia presentación: que no la oiga dos veces
		Sonido.tocar(nombre, tono)
		Red.eco = eco


## Se puede saltar, pero no sin haberla visto: lo primero sale siempre, y las teclas de moverse no valen.
func _input(evento: InputEvent) -> void:
	if not _activa or not evento.is_pressed() or evento.is_echo():
		return
	var vale: bool = ((evento is InputEventKey and TECLAS_SALTAR.has(evento.keycode))
			or (evento is InputEventJoypadButton and BOTONES_SALTAR.has(evento.button_index))
			or evento is InputEventMouseButton or evento is InputEventScreenTouch)
	if not vale:
		return
	get_viewport().set_input_as_handled()
	if _u >= VER:
		saltar()


## Fuerza el fin (menú, tecla, lo que sea). Emite "terminada".
func saltar() -> void:
	if _activa:
		_cerrar()


func _cerrar() -> void:
	_activa = false
	visible = false
	_textura = null
	_rivales = []
	terminada.emit()


# ---------------------------------------------------------------- pintado
func _pintar() -> void:
	if not _activa or _textura == null:
		return
	if _u < T_PARTIDA:
		_pintar_ojos()
	else:
		_pintar_duelo()
	var fogonazo := maxf(maxf(_golpe(T_PARTIDA, 0.16), _golpe(T_CHOQUE, 0.14) * 0.9), _golpe(T_GOLPE, 0.2) * 0.85)
	var fuerte := Juego.sacudida and not Juego.sacudida_suave  # accesibilidad: sin fogonazos en blanco
	if fogonazo > 0.0:
		_lienzo.draw_rect(PANTALLA, Color(1, 1, 1, fogonazo * (1.0 if fuerte else 0.35)))


## Un fotograma del jefe con el punto "ancla" del retrato en "donde".
func _jefe(donde: Vector2, ancla: Vector2, escala: float, fotograma: int, tinte := Color.WHITE, giro := 0.0) -> void:
	_lienzo.draw_set_transform(donde, giro, Vector2(escala, escala))
	if _grande:
		_lienzo.draw_texture_rect_region(_textura, Rect2(-ancla, TAM), _recorte(fotograma), tinte)
	else:
		var tam := Vector2(_textura.get_width() / float(_hframes), _textura.get_height())
		var k := 260.0 / tam.y
		_lienzo.draw_texture_rect_region(_textura, Rect2(-tam * k * 0.5, tam * k), Rect2(Vector2.ZERO, tam), tinte)
	_lienzo.draw_set_transform(Vector2.ZERO)


func _recorte(fotograma: int) -> Rect2:
	return Rect2(Vector2((fotograma % COLUMNAS) * TAM.x, (fotograma / COLUMNAS) * TAM.y), TAM)


## 1. Oscuridad, un tajo en diagonal y, por la raja, sus ojos.
func _pintar_ojos() -> void:
	_lienzo.draw_rect(PANTALLA, Color(TINTA, clampf(_u / 0.1, 0.0, 1.0) * 0.97))
	var color: Color = _estilo.color
	# El tajo cruza la pantalla de lado a lado...
	var tajo := _tramo(0.02, 0.16)
	var a := Vector2(-20, 262)
	var b := Vector2(660, 98)
	if _u < 0.3:
		var punta := a.lerp(b, tajo)
		_lienzo.draw_line(a.lerp(b, maxf(tajo - 0.6, 0.0)), punta, Color(color.lightened(0.5), 1.0), 5.0)
		_lienzo.draw_line(a.lerp(b, maxf(tajo - 0.6, 0.0)), punta, Color.WHITE, 2.0)
	if _u < T_OJOS:
		return
	# ...y se abre. Dentro, él, muy cerca y moviéndose despacio.
	var abre := 1.0 - pow(1.0 - _tramo(T_OJOS, 0.34), 3.0)
	var medio := 74.0 * abre + 6.0 * _tramo(0.34, T_PARTIDA)
	var cierra := _tramo(T_PARTIDA - 0.09, T_PARTIDA)
	medio += 260.0 * cierra * cierra
	_lienzo.draw_rect(PANTALLA, color.darkened(0.62))
	_rayas(color, 1.0)
	var corre := lerpf(26.0, -14.0, _tramo(T_OJOS, T_PARTIDA))
	_jefe(Vector2(320 + corre, 184) + _temblor, _estilo.ojos, 3.1 + 0.35 * _tramo(T_OJOS, T_PARTIDA), 0)
	var brillo := _golpe(T_BRILLO, 0.32)
	if brillo > 0.0:
		_destello_estrella(Vector2(320 + corre - 44.0, 168), 66.0 * sin(brillo * PI), color)
	# Lo de fuera de la raja, encima.
	var alto := Vector2(0, medio)
	_lienzo.draw_colored_polygon(PackedVector2Array([Vector2(-20, -400), Vector2(660, -400), b - alto,
			a - alto]), TINTA)
	_lienzo.draw_colored_polygon(PackedVector2Array([a + alto, b + alto, Vector2(660, 800), Vector2(-20, 800)]), TINTA)
	for s in [-1.0, 1.0]:
		_lienzo.draw_line(a + alto * s, b + alto * s, color.lightened(0.35), 4.0)
		_lienzo.draw_line(a + alto * s * 1.09, b + alto * s * 1.09, Color(color, 0.6), 2.0)


## 2, 3 y 4. Tú contra él; te echa; hace lo suyo; se te viene encima.
func _pintar_duelo() -> void:
	var color: Color = _estilo.color
	var empuje := smoothstep(0.0, 1.0, _tramo(T_EMPUJA, T_EMPUJA + 0.3))
	var fin := _tramo(T_FIN, DURACION)
	var velo := 1.0 - fin * fin
	_lienzo.self_modulate.a = velo
	# --- su mitad
	_lienzo.draw_rect(PANTALLA, color.darkened(0.5))
	_rayos(Vector2(lerpf(480.0, 330.0, empuje), 190), color, 0.5 + 0.5 * empuje)
	_dibujo_de_fondo(color, -1.0)
	var entra := 1.0 - pow(1.0 - _tramo(T_PARTIDA, T_CHOQUE), 3.0)
	var bota := sin(_u * 5.0) * 2.5
	var gesto := _tramo(T_EMPUJA + 0.15, T_GOLPE + 0.12)
	var cuadro := roundi(gesto * (FOTOGRAMAS - 1))
	var sitio := Vector2(lerpf(lerpf(860.0, 492.0, entra), 330.0, empuje), lerpf(212.0, 200.0,
			empuje) + bota) + _temblor
	var escala := lerpf(1.0, 1.16, empuje) + 0.08 * _golpe(T_GOLPE, 0.3) + 2.6 * fin * fin
	var ancla := Vector2(160, 150)
	if fin > 0.0:  # se acerca por la boca, no por el centro
		ancla = ancla.lerp(_estilo.boca, fin)
		sitio = sitio.lerp(Vector2(320, 190), fin)
	if entra < 1.0:  # la estela de la entrada
		for i in range(3, 0, -1):
			_jefe(sitio + Vector2(60.0 * i * (1.0 - entra) + 14.0 * i, 0), ancla, escala, 0, Color(color, 0.28))
	_jefe(sitio + Vector2(9, 9), ancla, escala, cuadro, Color(0, 0, 0, 0.45))
	_jefe(sitio, ancla, escala, cuadro)
	if _u >= T_GOLPE - 0.1:
		_soltar(sitio + (_estilo.boca - ancla) * escala, color)
	# --- tu mitad
	if empuje < 1.0:
		_pintar_lado_mio(entra, empuje, bota)
	# --- las franjas de cine
	var franja := 20.0 * _tramo(T_PARTIDA, T_CHOQUE)
	_lienzo.draw_rect(Rect2(0, 0, 640, franja), TINTA)
	_lienzo.draw_rect(Rect2(0, 360.0 - franja, 640, franja), TINTA)


func _pintar_lado_mio(entra: float, empuje: float, bota: float) -> void:
	var mio: Color = _rivales[0][1] if not _rivales.is_empty() else Color8(112, 72, 156)
	var corte := 320.0 - 760.0 * empuje - 700.0 * (1.0 - entra)
	var arriba := Vector2(corte + 46.0, -10)
	var abajo := Vector2(corte - 46.0, 370)
	_lienzo.draw_colored_polygon(PackedVector2Array([Vector2(-1200, -10), arriba, abajo, Vector2(-1200, 370)]),
			mio.darkened(0.45))
	# Bandas a juego con el corte: se mueven hacia él.
	for i in 6:
		var x := fposmod(i * 90.0 + _u * 160.0, 540.0) - 540.0 + corte
		var hasta := minf(x + 80.0, corte)
		if hasta - x > 1.0:
			_lienzo.draw_colored_polygon(PackedVector2Array([Vector2(x + 46, -10), Vector2(hasta + 46, -10),
					Vector2(hasta - 46, 370), Vector2(x - 46, 370)]), Color(mio.lightened(0.1), 0.35))
	var n := _rivales.size()
	for i in range(n - 1, -1, -1):
		var x: float = lerpf(-240.0, 146.0, entra) - 760.0 * empuje + (0.0 if n == 1 else [-34.0, 74.0][i])
		var p := Vector2(x, 212.0 - bota + (0.0 if i == 0 else -16.0)) + _temblor
		var cuadro := roundi(_tramo(T_CHOQUE, T_EMPUJA) * (FOTOGRAMAS_PJ - 1))
		for sombra in [true, false]:
			_lienzo.draw_set_transform(p + (Vector2(8, 8) if sombra else Vector2.ZERO), 0.0,
					Vector2.ONE * (1.0 if i == 0 else 0.9))
			_lienzo.draw_texture_rect_region(_rivales[i][0], Rect2(-TAM * 0.5, TAM), _recorte(cuadro),
					Color(0, 0, 0, 0.45) if sombra else Color.WHITE)
		_lienzo.draw_set_transform(Vector2.ZERO)
	_rayo_del_medio(arriba, abajo)
	if _u >= T_VS - 0.12:
		_pintar_vs(Vector2(corte, 186))


## La raya que separa las dos mitades: un relámpago que no para quieto.
func _rayo_del_medio(arriba: Vector2, abajo: Vector2) -> void:
	var puntos := PackedVector2Array()
	var paso := int(_u * 22.0)
	for i in 13:
		var lado := (_azar(paso * 13 + i) - 0.5) * (30.0 if i % 12 != 0 else 0.0)
		puntos.append(arriba.lerp(abajo, i / 12.0) + Vector2(lado, 0))
	_lienzo.draw_line(arriba, abajo, TINTA, 12.0)
	_lienzo.draw_line(arriba, abajo, ORO, 6.0)
	_lienzo.draw_polyline(puntos, Color(1.0, 0.85, 0.45, 0.7), 5.0)
	_lienzo.draw_polyline(puntos, Color.WHITE, 2.0)
	var chispa := _golpe(T_CHOQUE, 0.55)
	if chispa > 0.0:
		for i in 26:
			var dir := Vector2.RIGHT.rotated(_azar(i) * TAU)
			var lejos := (1.0 - chispa) * (90.0 + 190.0 * _azar(i + 50))
			var p := arriba.lerp(abajo, 0.5) + dir * lejos
			_lienzo.draw_line(p, p + dir * 16.0 * chispa, Color(1, 0.9, 0.6, chispa), 3.0)


## "VS" se entiende en todas partes. Cae de golpe, como un sello. Las letras van dibujadas: la fuente
## del juego es tan pequeña que ampliada no se lee.
func _pintar_vs(centro: Vector2) -> void:
	var cae := _tramo(T_VS - 0.12, T_VS)
	var escala := lerpf(4.5, 1.25, ease(cae, 0.5)) + 0.35 * _golpe(T_VS, 0.18)
	var onda := _golpe(T_VS, 0.4)
	if onda > 0.0:
		_lienzo.draw_arc(centro, 40.0 + 200.0 * (1.0 - onda), 0.0, TAU, 48, Color(ORO, onda), 6.0 * onda + 1.0)
	_lienzo.draw_set_transform(centro + _temblor, -0.08, Vector2(escala, escala))
	for letra in [LETRA_V, LETRA_S]:
		var borde := PackedVector2Array(letra)
		borde.append(letra[0])
		borde.append(letra[1])
		_lienzo.draw_polyline(borde, Color(TINTA, cae), 13.0)
		_lienzo.draw_set_transform(centro + _temblor + Vector2(4, 6) * escala, -0.08, Vector2(escala, escala))
		_lienzo.draw_polyline(borde, Color(TINTA, cae), 11.0)
		_lienzo.draw_colored_polygon(letra, Color(Color8(143, 35, 64), cae))
		_lienzo.draw_set_transform(centro + _temblor, -0.08, Vector2(escala, escala))
	for letra in [LETRA_V, LETRA_S]:
		_lienzo.draw_colored_polygon(letra, Color(Color8(240, 129, 60), cae))
		var arriba := Geometry2D.intersect_polygons(letra, PackedVector2Array([Vector2(-80, -60), Vector2(80, -60),
				Vector2(80, 2), Vector2(-80, 8)]))
		for trozo in arriba:
			_lienzo.draw_colored_polygon(trozo, Color(ORO if _golpe(T_VS, 0.12) <= 0.0 else Color.WHITE, cae))
	_lienzo.draw_set_transform(Vector2.ZERO)


# ---------------------------------------------------------------- fondos
## Azar que no cambia de un fotograma a otro.
static func _azar(i: int) -> float:
	return fposmod(sin(i * 127.1 + 11.7) * 43758.5453, 1.0)


## Rayas de velocidad, de derecha a izquierda.
func _rayas(color: Color, alfa: float) -> void:
	for i in 34:
		var y := _azar(i) * 360.0
		var largo := 90.0 + _azar(i + 99) * 240.0
		var x := 760.0 - fposmod(_u * (900.0 + 900.0 * _azar(i + 7)) + _azar(i + 31) * 1100.0, 1100.0)
		_lienzo.draw_rect(Rect2(x, y, largo, 1.0 + roundf(_azar(i + 5) * 3.0)),
				Color(color.lightened(0.35 * _azar(i + 3)), alfa * 0.6))


## El sol de rayos que gira detrás de él.
func _rayos(centro: Vector2, color: Color, fuerza: float) -> void:
	for i in 14:
		var a := i * TAU / 14.0 + _u * 0.35
		_lienzo.draw_colored_polygon(PackedVector2Array([centro, centro + Vector2.from_angle(a) * 640.0,
				centro + Vector2.from_angle(a + TAU / 28.0) * 640.0]), Color(color.lightened(0.12), 0.55 * fuerza))
	for i in 5:
		_lienzo.draw_circle(centro, 210.0 - i * 34.0, Color(color.lightened(0.3), 0.07))
	var golpe := _golpe(T_GOLPE, 0.6)
	if golpe > 0.0:
		for i in 40:
			var a := _azar(i) * TAU
			var r := 170.0 + 60.0 * _azar(i + 9)
			_lienzo.draw_line(centro + Vector2.from_angle(a) * r, centro + Vector2.from_angle(a) * 660.0,
					Color(1, 1, 1, golpe * 0.75), 1.0 + 4.0 * _azar(i + 4))


## Palos de la baraja en filas, desfilando en diagonal.
func _dibujo_de_fondo(color: Color, hacia: float) -> void:
	var c := Color(color.darkened(0.25), 0.5)
	for f in 7:
		for k in 12:
			var p := Vector2(fposmod(k * 64.0 + (f % 2) * 32.0 + hacia * _u * 46.0, 768.0) - 64.0,
					fposmod(f * 60.0 + _u * 22.0, 420.0) - 30.0)
			Portada._palo(_lienzo, p, (f + k) % 4, c)


func _destello_estrella(p: Vector2, r: float, color: Color) -> void:
	for capa in [[r, Color(color.lightened(0.6), 0.8)], [r * 0.6, Color.WHITE]]:
		var largo: float = capa[0]
		var g := largo * 0.09
		_lienzo.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -largo), p + Vector2(g, -g),
				p + Vector2(largo, 0),
				p + Vector2(g, g), p + Vector2(0, largo), p + Vector2(-g, g), p + Vector2(-largo, 0),
						p + Vector2(-g, -g)]),
				capa[1])


# ---------------------------------------------------------------- lo que suelta cada uno
func _soltar(origen: Vector2, color: Color) -> void:
	var k := _u - T_GOLPE
	var que: String = _estilo.suelta
	if que == "grieta" or que == "balazo":
		_cristal_roto(origen if que == "balazo" else Vector2(320, 200), k)
		que = "poco"
	elif que == "tajo":
		_tajo(k)
		que = "carta"
	if k <= 0.0:
		return
	for i in 12 if que == "poco" else 30:  # salen disparadas hacia los bordes: que no le tapen la cara
		var dir := Vector2.from_angle(_azar(i) * TAU)
		var vel := 420.0 + 620.0 * _azar(i + 40)
		var p := origen + dir * (24.0 + vel * k) + Vector2(0, -120.0 * k + 420.0 * k * k)
		if que == "burbuja":
			p = origen + dir * (24.0 + vel * k * 0.7) + Vector2(sin(_u * 6.0 + i) * 8.0, -150.0 * k)
		var cual := que
		if que == "todo":
			cual = ["carta", "moneda", "ficha"][i % 3]
		_cosa(cual, p, 7.0 + 9.0 * _azar(i + 20) + 16.0 * k * _azar(i + 60), _u * (6.0 + 6.0 * _azar(i)) + i, i, color)


func _cosa(cual: String, p: Vector2, r: float, giro: float, i: int, color: Color) -> void:
	match cual:
		"burbuja":
			_lienzo.draw_circle(p, r, Color(color.lightened(0.45), 0.35))
			_lienzo.draw_arc(p, r, 0.0, TAU, 20, Color(color.lightened(0.75), 0.95), 2.0)
			_lienzo.draw_rect(Rect2(p + Vector2(-r * 0.45, -r * 0.5), Vector2(3, 3)), Color.WHITE)
		"moneda":
			var ancho := maxf(absf(cos(giro)), 0.15)
			_lienzo.draw_set_transform(p, 0.0, Vector2(ancho, 1.0))
			_lienzo.draw_circle(Vector2.ZERO, r + 2.0, TINTA)
			_lienzo.draw_circle(Vector2.ZERO, r, ORO)
			_lienzo.draw_circle(Vector2.ZERO, r * 0.62, Color8(200, 140, 44))
			_lienzo.draw_circle(Vector2.ZERO, r * 0.42, ORO)
			_lienzo.draw_set_transform(Vector2.ZERO)
		"carta":
			_lienzo.draw_set_transform(p, giro * 0.5, Vector2(maxf(absf(cos(giro * 0.7)), 0.12), 1.0) * (r / 11.0))
			_lienzo.draw_rect(Rect2(-12, -17, 24, 34), TINTA)
			_lienzo.draw_rect(Rect2(-10, -15, 20, 30), CREMA)
			Portada._palo(_lienzo, Vector2.ZERO, i % 4, Color8(214, 61, 79) if i % 4 in [0, 2] else TINTA)
			_lienzo.draw_set_transform(Vector2.ZERO)
		_:  # ficha o bola
			var tono: Color = [Color8(214, 61, 79), Color8(46, 139, 107), ORO, Color8(127, 90, 166)][i % 4]
			_lienzo.draw_circle(p, r + 2.0, TINTA)
			_lienzo.draw_circle(p, r, tono)
			if cual != "bola":
				for q in 6:
					var a := giro + q * TAU / 6.0
					_lienzo.draw_line(p + Vector2.from_angle(a) * r * 0.65, p + Vector2.from_angle(a) * r, CREMA, 3.0)
			_lienzo.draw_circle(p, r * 0.5, CREMA)


## La pantalla se astilla: el dado que cae, la bala que te da.
func _cristal_roto(centro: Vector2, k: float) -> void:
	if k < 0.0:
		return
	var crece := clampf(k / 0.08, 0.0, 1.0)
	for i in 13:
		var a := i * TAU / 13.0 + _azar(i) * 0.35
		var p := centro
		var largo := (150.0 + 260.0 * _azar(i + 3)) * crece
		for j in 5:
			var q := centro + Vector2.from_angle(a + (_azar(i * 5 + j) - 0.5) * 0.3) * largo * (j + 1) / 5.0
			_lienzo.draw_line(p + Vector2(2, 2), q + Vector2(2, 2), Color(TINTA, 0.7), 3.0)
			_lienzo.draw_line(p, q, Color(1, 1, 1, 0.95), 2.0)
			p = q
	for anillo in [46.0, 104.0]:
		var puntos := PackedVector2Array()
		for i in 14:
			var a := (i % 13) * TAU / 13.0 + _azar(i % 13) * 0.35
			puntos.append(centro + Vector2.from_angle(a) * anillo * crece * (0.8 + 0.4 * _azar(i % 13 + 70)))
		_lienzo.draw_polyline(puntos, Color(1, 1, 1, 0.8), 1.0)
	_lienzo.draw_circle(centro, 9.0 * crece, TINTA)


## El mandoble del rey: un arco de luz de lado a lado.
func _tajo(k: float) -> void:
	var va := clampf((k + 0.1) / 0.16, 0.0, 1.0)
	var queda := 1.0 - clampf((k - 0.1) / 0.4, 0.0, 1.0)
	if queda <= 0.02 or va <= 0.02:
		return
	var a := Vector2(700, -40)
	var b := Vector2(-60, 380)
	var punta := a.lerp(b, va)
	var normal := (b - a).orthogonal().normalized()
	for capa in [[26.0, Color8(108, 207, 148, 120)], [12.0, Color.WHITE]]:
		var g: float = capa[0] * queda
		var c: Color = capa[1]
		_lienzo.draw_colored_polygon(PackedVector2Array([a, a.lerp(punta, 0.5) + normal * g, punta,
				a.lerp(punta, 0.5) - normal * g]), Color(c, c.a * queda))
