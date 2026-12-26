class_name PantallaWeb
extends Node
## Lo de la pantalla que solo pasa en el navegador.
##
## - Pantalla completa: el primer Esc se lo queda el navegador para salir y al juego no le llega.
##   Se avisa al salir, para que la partida se pare sola sin un segundo Esc.
## - Tamaño: a escalas enteras, un hueco algo menor que el doble dejaría el juego a la mitad y
##   rodeado de negro. Ahí se rellena el hueco aunque la escala no sea entera.

signal ha_salido

const BASE := Vector2(640, 360)
const CADA := 0.2
const HUECO_MINIMO := 0.9  # lo que tiene que llenar la escala entera para quedarse con ella
# Dentro de otra página (itch.io), a pantalla completa no hay fullscreenElement aquí: se mira si la
# ventana llena la pantalla y el juego llena la ventana.
const MIRAR_COMPLETA := """(function() {
	if (document.fullscreenElement || document.webkitFullscreenElement) return true;
	if (window.matchMedia('(display-mode: fullscreen)').matches) return true;
	return window.outerWidth >= screen.width - 2 && window.outerHeight >= screen.height - 2
		&& window.innerWidth >= window.outerWidth - 2;
})()"""

static var completa := false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_window().size_changed.connect(_al_cambiar_tamano)
	_al_cambiar_tamano()
	# El tamaño cambia un poco antes de que el navegador diga que está a pantalla completa: se
	# pregunta cada poco en vez de solo al cambiar.
	var reloj := Timer.new()
	reloj.wait_time = CADA
	reloj.autostart = true
	reloj.timeout.connect(_mirar)
	add_child(reloj)


func _al_cambiar_tamano() -> void:
	var ventana := get_window()
	ventana.content_scale_stretch = (Window.CONTENT_SCALE_STRETCH_INTEGER if conviene_entera(ventana.size)
			else Window.CONTENT_SCALE_STRETCH_FRACTIONAL)


func _mirar() -> void:
	var antes := completa
	completa = bool(JavaScriptBridge.eval(MIRAR_COMPLETA, true))
	if antes and not completa:
		ha_salido.emit()


static func conviene_entera(tam: Vector2) -> bool:
	var escala := minf(tam.x / BASE.x, tam.y / BASE.y)
	return floorf(escala) >= escala * HUECO_MINIMO


static func alternar() -> void:
	DisplayServer.window_set_mode(
			DisplayServer.WINDOW_MODE_WINDOWED if completa else DisplayServer.WINDOW_MODE_FULLSCREEN)
