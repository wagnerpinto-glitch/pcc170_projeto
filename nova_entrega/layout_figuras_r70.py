"""Elementos de layout compartilhados pelas figuras de apresentação e relatório."""

from matplotlib.transforms import Bbox


def rotulos_barras_ajustados(ax, barras, rotulos, cor):
    textos = []
    for barra, rotulo in zip(barras, rotulos):
        texto = ax.text(
            barra.get_x() + barra.get_width() / 2,
            barra.get_y() + barra.get_height() / 2,
            rotulo, ha='center', va='center', color=cor, weight='bold', fontsize=14,
        )
        textos.append((barra, texto))
    ax.figure.canvas.draw()
    renderer = ax.figure.canvas.get_renderer()
    for barra, texto in textos:
        limites = barra.get_window_extent(renderer)
        texto_limites = texto.get_window_extent(renderer)
        escala = min(1, 0.9 * limites.width / texto_limites.width,
                     0.8 * limites.height / texto_limites.height)
        texto.set_fontsize(texto.get_fontsize() * escala)


def margem_ponto(ax, x, y):
    xmin, xmax = ax.get_xlim()
    ymin, ymax = ax.get_ylim()
    dx, dy = (xmax - xmin) * 0.04, (ymax - ymin) * 0.04
    ax.set_xlim(min(xmin, x - dx), max(xmax, x + dx))
    ax.set_ylim(min(ymin, y - dy), max(ymax, y + dy))


def afastar_rotulos_contorno(ax, rotulos, x, y, tamanho):
    ax.figure.canvas.draw()
    renderer = ax.figure.canvas.get_renderer()
    px, py = ax.transData.transform((x, y))
    raio = tamanho ** 0.5 * ax.figure.dpi / 72
    area = Bbox.from_extents(px - raio, py - raio, px + raio, py + raio)
    for rotulo in rotulos:
        if area.overlaps(rotulo.get_window_extent(renderer)):
            rotulo.remove()
