from pathlib import Path

import cv2
import numpy as np
import pytest

from zoom_out_infinito.motor import ConfigTexto, Configuracion, Renderizador, exportar
from zoom_out_infinito.motor.caras import CarasFoto, DetectorCaras
from zoom_out_infinito.motor.posiciones import elegir_posiciones, generar_posiciones
from zoom_out_infinito.motor.render import LineaDeTiempo

ANCHO, ALTO = 180, 320


@pytest.fixture
def fotos(tmp_path: Path) -> list[Path]:
    """Fotos sintéticas con gradientes y un número, de tamaños y proporciones distintas."""
    rutas = []
    rng = np.random.default_rng(1)
    for i, (w, h) in enumerate([(800, 600), (600, 900), (1000, 1000), (640, 480), (900, 1600)]):
        x = np.linspace(0, 255, w, dtype=np.float32)
        y = np.linspace(0, 255, h, dtype=np.float32)[:, None]
        color = rng.integers(60, 255, 3)
        img = np.dstack([(x * 0 + y) * color[0] / 255, x + y * 0, np.full((h, w), color[2])])
        img = img.astype(np.uint8)
        cv2.putText(img, str(i), (w // 3, h // 2), cv2.FONT_HERSHEY_SIMPLEX, w / 150,
                    (255, 255, 255), max(2, w // 80))
        ruta = tmp_path / f"foto_{i}.png"
        cv2.imwrite(str(ruta), img)
        rutas.append(ruta)
    return rutas


def _cfg(fotos: list[Path], **extra) -> Configuracion:
    return Configuracion(fotos=fotos, ancho=ANCHO, alto=ALTO, fps=24, **extra)


def test_posiciones_dentro_de_los_margenes_y_deterministas():
    a = generar_posiciones(50, 0.3, 0.05, semilla=7)
    assert a == generar_posiciones(50, 0.3, 0.05, semilla=7)
    assert a != generar_posiciones(50, 0.3, 0.05, semilla=8)
    for x, y in a:
        assert 0.05 - 1e-9 <= x <= 1 - 0.3 - 0.05 + 1e-9
        assert 0.05 - 1e-9 <= y <= 1 - 0.3 - 0.05 + 1e-9
    # No siempre en el mismo lugar
    assert len({(round(x, 1), round(y, 1)) for x, y in a}) > 4


def test_linea_de_tiempo(fotos):
    cfg = _cfg(fotos, pausa_inicial=0.5, duracion_transicion=2, pausa_por_foto=1, pausa_final=1)
    linea = LineaDeTiempo(cfg)
    assert linea.duracion == pytest.approx(0.5 + 4 * 2 + 3 * 1 + 1)
    assert linea.momento(0.2).transicion == 0 and linea.momento(0.2).progreso == 0
    assert linea.momento(1.5).progreso == pytest.approx(0.5)
    assert linea.momento(3.0).progreso == 1.0  # pausa sobre la foto 1
    assert linea.momento(3.5).transicion == 1
    assert linea.momento(999).transicion == 3 and linea.momento(999).progreso == 1.0


def test_inicio_y_fin_de_transiciones_coinciden(fotos):
    """El final de una transición tiene que ser idéntico al inicio de la siguiente."""
    r = Renderizador(_cfg(fotos))
    for i in range(len(fotos) - 2):
        fin = r.componer(i, 1.0).astype(np.int16)
        inicio = r.componer(i + 1, 0.0).astype(np.int16)
        assert np.abs(fin - inicio).mean() < 1.0


def test_el_primer_cuadro_es_la_primera_foto_a_pantalla_completa(fotos):
    r = Renderizador(_cfg(fotos, borde=0))
    sola = Renderizador(_cfg(fotos[:1]))
    diferencia = np.abs(r.cuadro(0).astype(np.int16) - sola.cuadro(0).astype(np.int16))
    assert diferencia.mean() < 1.0


def test_cambio_entre_cuadros_consecutivos_es_gradual(fotos):
    r = Renderizador(_cfg(fotos, pasos_por_segundo=None))
    anterior = r.cuadro(0).astype(np.int16)
    for k in range(1, r.total_cuadros):
        actual = r.cuadro(k).astype(np.int16)
        assert np.abs(actual - anterior).mean() < 40
        anterior = actual


def test_cuadro_a_cuadro_repite_cuadros_entre_pasos():
    """Con 9.2 pasos por segundo a 30 fps, la imagen cambia cada 3 o 4 cuadros."""
    r = Renderizador.__new__(Renderizador)
    r.cfg = Configuracion(fotos=[], fps=30, pasos_por_segundo=9.2)
    tiempos = [r.tiempo_animado(k / 30) for k in range(300)]
    cambios = [k for k in range(1, 300) if tiempos[k] != tiempos[k - 1]]
    assert {b - a for a, b in zip(cambios, cambios[1:])} <= {3, 4}


def test_texto_se_dibuja(fotos):
    sin = Renderizador(_cfg(fotos)).cuadro(0)
    texto = ConfigTexto(izquierda="my 2026", derecha="in pictures")
    con = Renderizador(_cfg(fotos, texto=texto)).cuadro(0)
    diferencia = np.abs(con.astype(np.int16) - sin.astype(np.int16)).max(axis=2) > 0
    columnas = np.flatnonzero(diferencia.any(axis=0))
    # Una parte a cada lado y el centro libre
    assert columnas.min() < ANCHO * 0.3 and columnas.max() > ANCHO * 0.7
    assert not diferencia[:, int(ANCHO * 0.45):int(ANCHO * 0.55)].any()


def test_exportar_genera_mp4_con_la_cantidad_de_cuadros(fotos, tmp_path):
    cfg = _cfg(fotos[:3], duracion_transicion=0.5, pausa_inicial=0.25, pausa_final=0.25)
    salida = exportar(cfg, tmp_path / "video.mp4", preset="ultrafast")
    video = cv2.VideoCapture(str(salida))
    cuadros = 0
    while video.read()[0]:
        cuadros += 1
    video.release()
    assert cuadros == Renderizador(cfg).total_cuadros
    assert not (tmp_path / "video.parcial.mp4").exists()


def test_elegir_posiciones_esquiva_caras():
    # Una cara grande en la mitad izquierda de todas las fotos: ningún recuadro debe taparla
    cara = (0.0, 0.0, 0.5, 1.0)
    pos = elegir_posiciones(20, 0.29, 0.015, semilla=3, caras=[[cara]] * 20)
    assert all(x >= 0.5 - 1e-9 for x, _ in pos)
    assert pos == elegir_posiciones(20, 0.29, 0.015, semilla=3, caras=[[cara]] * 20)


def test_posicion_fija_se_respeta_y_no_cambia_las_demas():
    libre = elegir_posiciones(8, 0.3, 0.02, semilla=5)
    fija = elegir_posiciones(8, 0.3, 0.02, semilla=5, fijas={3: (0.4, 0.1)})
    assert fija[3] == (0.4, 0.1)
    assert sum(a != b for a, b in zip(libre, fija)) <= 3  # solo se acomodan los vecinos


def test_caras_se_pasan_al_recorte():
    caras = CarasFoto(2000, 1000, ((0.0, 0.0, 0.25, 0.5), (0.9, 0.5, 1.0, 1.0)))
    # Recorte cuadrado: se pierden 500 px a cada lado
    recorte = caras.en_recorte(1080, 1080)
    # La primera cara (x 0..500 px) queda afuera; la segunda (x 1800..2000) también.
    assert recorte == []
    caras = CarasFoto(2000, 1000, ((0.4, 0.2, 0.6, 0.4),))
    (x0, y0, x1, y1), = caras.en_recorte(1080, 1080)
    assert (round(x0, 3), y0, round(x1, 3), y1) == (0.3, 0.2, 0.7, 0.4)


def test_detector_yunet_carga_y_no_inventa_caras(tmp_path):
    ruta = tmp_path / "liso.jpg"
    cv2.imwrite(str(ruta), np.full((480, 640, 3), 128, np.uint8))
    assert DetectorCaras().caras(ruta).caras == ()
