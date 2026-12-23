class_name Ascensor
extends Control
## El viaje entre piso y piso: las puertas doradas se cierran, el ascensor baja con las luces de cada
## planta pasando de largo y se abren en el sitio nuevo. Por debajo la partida ya está lista: esto solo
## la tapa un momento, y cualquier tecla lo salta.

const CERRAR := 0.22
const VIAJE := 1.25
const ABRIR := 0.45
const COLOR_ORO := Color8(247, 198, 74)
const COLOR_CREMA := Color8(247, 236, 210)
## El color de la luz que entra por la rendija en cada planta.
const LUCES := [Color8(240, 129, 60), Color8(111, 195, 232), Color8(108, 207, 148), Color8(247, 198, 74),
	Color8(214, 61, 79)]

var _t := 99.0
var _de := 1
var _a := 1
var _nombre := ""
var _parado := false  # ya ha sonado la campanilla de llegar


func _ready() -> void:
	size = Vector2(640, 360)
	process_mode = Node.PROCESS_MODE_ALWAYS
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false


## Baja de una planta a otra. Con de == a solo se abren las puertas (al empezar la partida).
func viajar(de: int, a: int, nombre: String) -> void:
	_de = de
	_a = a
	_nombre = nombre
	_t = 0.0 if de != a else CERRAR + VIAJE * 0.55
	_parado = false
	visible = true
	queue_redraw()


func en_marcha() -> bool:
	return visible


func saltar() -> void:
	if visible:
		_t = maxf(_t, CERRAR + VIAJE)


func _process(delta: float) -> void:
	if not visible or (get_tree().paused and _t > CERRAR + VIAJE):
		return
	_t += delta / maxf(Engine.time_scale, 0.001)
	if not _parado and _t >= CERRAR + VIAJE * 0.8:
		_parado = true
		Sonido.tocar("comprar", 0.8)
	if _t >= CERRAR + VIAJE + ABRIR:
		visible = false
	queue_redraw()


func _input(evento: InputEvent) -> void:
	if not visible or _t < 0.35:
		return
	if ((evento is InputEventKey or evento is InputEventJoypadButton or evento is InputEventMouseButton
			or evento is InputEventScreenTouch) and evento.pressed):
		saltar()


func _draw() -> void:
	var abiertas := 0.0
	if _t < CERRAR:
		abiertas = 1.0 - ease(_t / CERRAR, 2.5)
		draw_rect(Rect2(0, 0, 640, 360), Color8(12, 8, 18))  # la planta que dejas ya no se ve
	elif _t > CERRAR + VIAJE:
		abiertas = ease((_t - CERRAR - VIAJE) / ABRIR, 2.2)
	var viaje := clampf((_t - CERRAR) / (VIAJE * 0.8), 0.0, 1.0)
	var golpe := maxf(0.0, 1.0 - absf(_t - CERRAR - VIAJE * 0.8) * 9.0)
	var temblor := Vector2(0, roundf(sin(_t * 60.0) * 2.0 * golpe)) if Juego.sacudida else Vector2.ZERO
	var ancho := roundf(320.0 * (1.0 - abiertas))
	for lado in 2:
		_puerta(Rect2(0.0 if lado == 0 else 640.0 - ancho, 0, ancho, 360), lado, viaje)
	if abiertas > 0.02:
		return
	# La rendija del medio: la luz de cada planta que pasa.
	var fase := fmod(viaje * (absi(_a - _de) + 2.0) * 1.5, 1.0)
	var luz: Color = LUCES[(_a - 1) % 5] if viaje > 0.75 else LUCES[(_de - 1) % 5]
	if viaje < 1.0:
		draw_rect(Rect2(318, 360.0 - fase * 480.0, 4, 120), Color(luz, 0.9))
	else:
		draw_rect(Rect2(318, 0, 4, 360), Color(luz, 0.9))
	_indicador(temblor, viaje)


## Una hoja de latón con dibujo art déco: rayos que salen de la rendija y remaches.
func _puerta(caja: Rect2, lado: int, viaje: float) -> void:
	if caja.size.x < 1.0:
		return
	draw_rect(caja, Color8(74, 44, 30))
	var borde := caja.end.x if lado == 0 else caja.position.x
	var hacia := -1.0 if lado == 0 else 1.0
	for i in 9:
		var y := i * 45.0
		draw_rect(Rect2(caja.position.x, y, caja.size.x, 1), Color8(122, 78, 42))
	for i in 7:
		var x := borde + hacia * (18.0 + i * 46.0)
		if x > caja.position.x + 2.0 and x < caja.end.x - 2.0:
			draw_rect(Rect2(x - 3, 0, 6, 360), Color8(104, 64, 36))
			draw_rect(Rect2(x - 3, 0, 1, 360), Color8(168, 112, 56))
	for r in [40.0, 70.0, 104.0, 142.0]:
		draw_arc(Vector2(borde, 190), minf(r, caja.size.x - 2.0) if caja.size.x > r else 0.0,
				PI * 0.5 * (1 if lado == 0 else -1),
				PI * 0.5 * (3 if lado == 0 else 1), 24, Color8(200, 144, 64), 2.0)
	# El brillo que sube por el metal mientras baja.
	var y_luz := 360.0 - fmod(viaje * 3.0, 1.0) * 520.0
	draw_rect(Rect2(caja.position.x, y_luz, caja.size.x, 60).intersection(caja), Color(1.0, 0.85, 0.5, 0.07))
	draw_rect(Rect2(borde - (4.0 if lado == 0 else 0.0), 0, 4, 360), Color8(247, 198, 74))


## El arco de los números, con la aguja, y el nombre de la planta al llegar.
func _indicador(temblor: Vector2, viaje: float) -> void:
	var c := Vector2(320, 118) + temblor
	var ancho := Juego.fuente_grande.get_string_size(_nombre, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 24.0
	var cartel := maxf(160.0, ancho + 24.0)  # los nombres largos (y los traducidos) también caben
	var fondo := Rect2(c + Vector2(-cartel * 0.5, 0), Vector2(cartel, 80))
	draw_circle(c, 74.0, Color8(20, 16, 30))
	draw_rect(fondo, Color8(20, 16, 30))
	draw_arc(c, 74.0, PI, TAU, 40, COLOR_ORO, 3.0)
	draw_rect(fondo, COLOR_ORO, false, 1.0)
	var pisos := 5
	for i in pisos:
		var a := PI + PI * (i + 0.5) / pisos
		var p := c + Vector2.from_angle(a) * 56.0
		var aqui := (_a - 1) % pisos == i and viaje >= 1.0
		draw_string(Juego.fuente_grande, p + Vector2(-10, 6), str(i + 1 + (_a - 1) / pisos * pisos),
				HORIZONTAL_ALIGNMENT_CENTER, 20, 16, LUCES[i] if aqui else Color8(120, 100, 110))
	var de := PI + PI * (posmod(_de - 1, pisos) + 0.5) / pisos
	var a_donde := PI + PI * (posmod(_a - 1, pisos) + 0.5) / pisos
	var rebote := sin(viaje * PI) * 0.0 + (sin(viaje * 14.0) * 0.03 if viaje < 1.0 else 0.0)
	var aguja := lerp_angle(de, a_donde, smoothstep(0.0, 1.0, viaje)) if _de != _a else a_donde
	draw_line(c, c + Vector2.from_angle(aguja + rebote) * 40.0, Color8(214, 61, 79), 3.0)
	draw_circle(c, 6.0, COLOR_ORO)
	draw_string(Juego.fuente, c + Vector2(-80, 24), Idioma.t("PISO %d") % _a, HORIZONTAL_ALIGNMENT_CENTER, 160, 8,
			Color8(168, 154, 142))
	if viaje >= 0.75:
		var placa := Rect2(320.0 - ancho * 0.5, c.y + 36.0, ancho, 26)
		draw_rect(placa, Color8(20, 16, 30))
		draw_rect(placa, COLOR_ORO, false, 1.0)
		draw_string(Juego.fuente_grande, placa.position + Vector2(0, 18), _nombre, HORIZONTAL_ALIGNMENT_CENTER, ancho,
				16, LUCES[(_a - 1) % 5])
