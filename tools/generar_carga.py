#!/usr/bin/env python3
"""La pantalla de carga de la versión web: web/carga.html, la página que usa Godot al exportar.

Parte de la plantilla de Godot (web/fuentes/plantilla.html, la godot.html de sus plantillas de
exportación) y le mete dentro la portada, el título en el idioma del navegador y la fila de ocho
cartas que se va llenando con la descarga. Las imágenes van incrustadas: se ven desde el primer
instante, sin esperar a otro fichero.

    python3 tools/generar_carga.py
"""
import base64
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent / "web"
IDIOMAS = ["es", "en", "pt", "fr", "de", "it"]

ESTILO = """
#status { background-color: #0a0814; }
#carga { position: relative; width: min(100vw, 177.78vh); aspect-ratio: 16 / 9; overflow: hidden; }
#carga * { position: absolute; image-rendering: pixelated; }
#carga .fondo { inset: 0; width: 100%; height: 100%; }
#carga .titulo { left: 13.125%; top: 7.222%; width: 73.75%; }
#carga .panel { left: 26%; width: 48%; top: 49%; height: 25.5%; background: rgba(20, 16, 30, 0.92); border: 1px solid #4a3466; }
#carga .hueco, #carga .carta { width: 5%; aspect-ratio: 32 / 44; top: 52%; box-sizing: border-box; }
#carga .hueco { background: rgba(20, 16, 30, 0.75); border: 1px solid #4a3466; }
#carga .carta { background-repeat: no-repeat; background-size: 825% 100%; opacity: 0;
	transform: translateY(-60%) rotate(-8deg); transition: transform 0.25s cubic-bezier(0.2, 1.6, 0.4, 1), opacity 0.15s; }
#carga .carta.puesta { opacity: 1; transform: none; }
#carga .barra { left: 27.5%; width: 45%; top: 69%; height: 2.2%; background: #14101e; border: 1px solid #4a3466; }
#carga .llena { left: 0; top: 0; bottom: 0; width: 0; background: #f7c64a; box-shadow: 0 0 12px rgba(247, 198, 74, 0.6); }
#carga .espera .llena { animation: late 0.9s ease-in-out infinite alternate; }
@keyframes late { from { opacity: 1; } to { opacity: 0.45; } }
#status-notice { position: absolute; }
"""

MONTAR = """
	const carga = (function () {
		const T = %(titulos)s;
		const idioma = (navigator.language || 'en').slice(0, 2).toLowerCase();
		const caja = document.getElementById('carga');
		caja.querySelector('.titulo').src = T[idioma] || T.en;
		const cartas = [];
		for (let i = 0; i < 8; i++) {
			for (const clase of ['hueco', 'carta']) {
				const e = document.createElement('div');
				e.className = clase;
				e.style.left = (27.5 + i * 5.714) + '%%';
				if (clase === 'carta') {
					e.style.backgroundImage = "url('%(cartas)s')";
					e.style.backgroundPosition = (i * 33 / 232 * 100) + '%% 0';
					cartas.push(e);
				}
				caja.appendChild(e);
			}
		}
		const llena = caja.querySelector('.llena');
		return function (parte) {
			llena.style.width = (parte * 100) + '%%';
			cartas.forEach((c, i) => c.classList.toggle('puesta', parte >= (i + 1) / 8 - 0.001));
			caja.classList.toggle('espera', parte >= 0.999);  // descargado: queda arrancar
		};
	}());
"""

CUERPO = """<div id="carga">
				<img class="fondo" src="%(fondo)s" alt="">
				<img class="titulo" src="" alt="La Casa Siempre Gana">
				<div class="panel"></div>
				<div class="barra"><div class="llena"></div></div>
			</div>
"""


def incrustar(nombre: str) -> str:
    datos = (WEB / "fuentes" / nombre).read_bytes()
    return "data:image/png;base64," + base64.b64encode(datos).decode()


def cambiar(texto: str, viejo: str, nuevo: str) -> str:
    assert texto.count(viejo) == 1, f"la plantilla de Godot ha cambiado: {viejo!r}"
    return texto.replace(viejo, nuevo)


def main() -> None:
    pagina = (WEB / "fuentes" / "plantilla.html").read_text()
    titulos = "{" + ", ".join(f"{i}: '{incrustar(f'titulo_{i}.png')}'" for i in IDIOMAS) + "}"
    pagina = cambiar(pagina, "\t\t</style>", ESTILO + "\t\t</style>")
    pagina = cambiar(pagina, '<progress id="status-progress"></progress>',
                     CUERPO % {"fondo": incrustar("fondo.png")} + '\t\t\t<progress id="status-progress" hidden></progress>')
    pagina = cambiar(pagina, "\tlet initializing = true;",
                     MONTAR % {"titulos": titulos, "cartas": incrustar("cartas.png")} + "\n\tlet initializing = true;")
    pagina = cambiar(pagina, "statusProgress.style.display = mode === 'progress' ? 'block' : 'none';", "")
    pagina = cambiar(pagina, "\t\t\t\t\tstatusProgress.value = current;", "\t\t\t\t\tcarga(current / total);\n\t\t\t\t\tstatusProgress.value = current;")
    (WEB / "carga.html").write_text(pagina)


if __name__ == "__main__":
    main()
