class_name CambiosDB
extends RefCounted
## Qué trae cada versión, para Opciones → QUÉ HAY NUEVO. La primera es la más nueva y la pantalla
## enseña las que caben. Cada línea es un texto de Idioma (la clave en español, traducida como
## todos). Al publicar una versión: una entrada nueva arriba, con lo que nota quien juega, no los
## arreglos por dentro.

const VERSIONES := [
	# Al publicar, subir también version/name y las versiones de Windows en export_presets.cfg.
	{"version": "2.9", "lineas": [
		"VES EL DAÑO QUE TE DA CADA CARTA ANTES DE COGERLA.",
		"DESDE LA PAUSA: EL MAPA, TUS OBJETOS Y VIAJE A LAS SALAS YA VISITADAS.",
		"CADA JEFE TIENE SU PROPIA ARENA.",
		"CARTAS, OBJETOS, PUERTAS, MESAS Y SALAS DIBUJADOS DE NUEVO.",
		"LAS BALAS ENEMIGAS SE DISTINGUEN MUCHO MEJOR.",
		"CAEN MENOS MONEDAS: AHORA TOCA ELEGIR QUÉ COMPRAS.",
		"LOS TRILEROS MUEVEN LOS CUBILETES MÁS DEPRISA, Y AMAGAN.",
		"LA P TAMBIÉN PAUSA: EN EL NAVEGADOR, SIN SALIR DE PANTALLA COMPLETA.",
	]},
	{"version": "2.8", "lineas": [
		"CADA PISO ES UN SITIO DISTINTO, DEL GRAN SALÓN A UN SÓTANO DE LAVA.",
		"JEFES CON PRESENTACIÓN NUEVA Y TODOS LOS PERSONAJES REDIBUJADOS.",
		"LA CASA HACE TRAMPAS: SI VES EL GUANTE BLANCO, ACÚSALA.",
		"LA ÚLTIMA APUESTA: AL CAER, TE JUEGAS LA VIDA A UNA CARTA.",
		"LOS ENCUENTROS, CON SU SITIO, SU GENTE Y SUS ANIMACIONES.",
		"DIEZ MANOS SECRETAS: CARTAS QUE JUNTAS HACEN MUCHO MÁS.",
		"LAS TECLAS Y LOS BOTONES SE PUEDEN CAMBIAR.",
	]},
	{"version": "2.7", "lineas": [
		"EL PIXEL ART SE VE NÍTIDO EN MONITORES GRANDES.",
		"ARREGLOS AL CRUZAR PUERTAS Y AL CERRAR EL JUEGO.",
	]},
	{"version": "2.6", "lineas": [
		"LA PRESENTACIÓN DEL JEFE SALE SIEMPRE Y SE SALTA CON CUALQUIER BOTÓN.",
	]},
	{"version": "2.5", "lineas": [
		"CADA JEFE ENTRA CON SU PROPIA PRESENTACIÓN DE CÓMIC.",
	]},
	{"version": "2.4", "lineas": [
		"CADA PERSONAJE TIENE SU PROPIA REGLA.",
		"NUEVO MODO: EL DESFILE DE JEFES.",
		"EL DUEÑO DEL CASINO TIENE UNA HISTORIA QUE CONTAR, Y UN FINAL DISTINTO.",
	]},
	{"version": "2.3", "lineas": [
		"EN PAREJA, CADA UNO CON SUS CARTAS, OBJETOS Y MONEDAS.",
		"TABLA MUNDIAL DE LA MEJOR MANO, Y CUENTAS PARA NO PERDER TU SITIO.",
		"LAS SALAS YA NO SE ETERNIZAN.",
	]},
]
