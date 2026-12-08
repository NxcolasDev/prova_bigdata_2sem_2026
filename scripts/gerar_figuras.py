"""Gera os três PNGs usando Pillow e fontes locais."""
import argparse
import csv
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


INK = "#16243a"
MUTED = "#495a71"
BLUE = "#245ac7"
TEAL = "#127c77"
BG = "#f4f7fc"
GRID = "#dce4ee"
WHITE = "#ffffff"


def canvas(size, fonts):
    image = Image.new("RGB", size, BG)
    draw = ImageDraw.Draw(image)

    def label(x, y, text, size=22, color=INK, bold=False, anchor=None):
        font = ImageFont.truetype(str(fonts[bold]), size)
        draw.text((x, y), text, fill=color, font=font, anchor=anchor)

    return image, draw, label


def architecture(target, fonts):
    image, draw, label = canvas((1440, 840), fonts)
    label(60, 44, "MercadoFacil | Arquitetura de dados", 39, bold=True)
    label(62, 103, "Indicadores de catálogo, interação, compras e avaliações", 23, MUTED)

    def box(x, y, w, title, detail, color=BLUE):
        draw.rounded_rectangle((x, y, x + w, y + 88), 12, fill=WHITE, outline=GRID, width=2)
        draw.rectangle((x + 1, y + 14, x + 5, y + 73), fill=color)
        label(x + 16, y + 13, title, 23, bold=True)
        label(x + 16, y + 49, detail, 17, MUTED)

    def arrow(x1, y1, x2, y2, color=MUTED):
        draw.line((x1, y1, x2, y2), fill=color, width=3)
        if y1 == y2:
            head = [(x2, y2), (x2 - 9, y2 - 6), (x2 - 9, y2 + 6)]
        else:
            head = [(x2, y2), (x2 - 6, y2 - 9), (x2 + 6, y2 - 9)]
        draw.polygon(head, fill=color)

    draw.rounded_rectangle((50, 155, 1390, 408), 20, fill="#e8effc")
    draw.rounded_rectangle((50, 433, 1390, 778), 20, fill="#e6f3f1")
    label(78, 178, "LOCAL  /  CONTAINER", 20, BLUE, True)
    label(78, 456, "AWS ACADEMY  /  US-EAST-1", 20, TEAL, True)

    box(78, 236, 250, "Amostra", "JSONL · JSON · Parquet · TXT")
    box(359, 236, 355, "Estágios e pipeline", "RDD · Spark SQL · RxPY · SQLite · ML")
    box(745, 236, 252, "Resultados", "CSV e JSON em disco")
    box(1028, 236, 333, "Consumo", "API HTTP · gráficos · análise")
    for start, end in ((328, 359), (714, 745), (997, 1028)):
        arrow(start, 280, end, 280)
    label(81, 352, "Também executa o ETL com Spark e caminhos de disco.", 20, MUTED)

    box(78, 516, 205, "S3 raw", "Upload dos arquivos", TEAL)
    box(314, 516, 230, "Job Glue 4.0", "Validação e agregação", TEAL)
    box(575, 516, 237, "S3 silver", "Parquet de eventos", TEAL)
    box(843, 516, 230, "S3 gold", "Receita e eventos/dia", TEAL)
    box(1104, 516, 257, "Athena", "Consultas sobre gold", TEAL)
    for start, end in ((283, 314), (544, 575), (812, 843), (1073, 1104)):
        arrow(start, 560, end, 560)
    box(314, 646, 230, "S3 quarentena", "Payload e motivo", TEAL)
    box(843, 646, 230, "Crawler + catálogo", "Tabelas de consumo", TEAL)
    arrow(428, 604, 428, 646)
    arrow(958, 604, 958, 646)
    arrow(1073, 687, 1230, 687)
    draw.line((1230, 687, 1230, 604), fill=MUTED, width=3)
    draw.polygon([(1230, 605), (1224, 615), (1236, 615)], fill=MUTED)

    label(61, 801, "Origem sintética de escala → upload pela AWS CLI. Terraform provisiona S3 e Glue.", 18, MUTED)
    image.save(target)


def currency(value):
    return f"R$ {value:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def bars(target, fonts, title, subtitle, pairs, maximum, step, formatter, unit, color):
    image, draw, label = canvas((1140, 590), fonts)
    label(54, 37, title, 36, bold=True)
    label(56, 91, subtitle, 23, MUTED)
    left, right, top, bottom = 198, 936, 156, 478
    for value in range(0, maximum + 1, step):
        x = left + (right - left) * value / maximum
        draw.line((x, top, x, bottom), fill=GRID, width=2)
        label(x, bottom + 22, f"{value:,}".replace(",", "."), 19, MUTED, anchor="mt")
    height = (bottom - top) / len(pairs)
    for index, (name, value) in enumerate(pairs):
        y = top + height * (index + 0.5)
        x = left + (right - left) * value / maximum
        label(left - 16, y, name, 23, anchor="rm")
        draw.rounded_rectangle((left, y - 16, x, y + 16), 5, fill=color)
        label(x + 12, y, formatter(value), 20, INK, True, anchor="lm")
    label(568, 548, unit, 20, MUTED, anchor="mt")
    image.save(target)


def rows(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--font", required=True, type=Path)
    parser.add_argument("--font-bold", required=True, type=Path)
    parser.add_argument("--resultados", type=Path)
    parser.add_argument("--saida", type=Path, default=Path("docs/img"))
    args = parser.parse_args()
    args.saida.mkdir(parents=True, exist_ok=True)
    fonts = {False: args.font, True: args.font_bold}
    architecture(args.saida / "arquitetura.png", fonts)
    if args.resultados:
        revenue = [(r["category"], float(r["revenue"]))
                   for r in rows(args.resultados / "top_categories.csv")]
        events = sorted(((r["event_type"], int(r["count"]))
                         for r in rows(args.resultados / "event_counts.csv")),
                        key=lambda pair: -pair[1])
        names = {"view": "Visualização", "add_to_cart": "Carrinho", "purchase": "Compra"}
        bars(args.saida / "receita_categorias.png", fonts, "Receita por categoria",
             "Categorias ranqueadas na amostra", revenue,
             1000, 250, currency, "Receita de compras (R$)", BLUE)
        bars(args.saida / "eventos_por_tipo.png", fonts, "Interações por tipo",
             "Contagem de eventos da amostra", [(names[k], v) for k, v in events],
             50, 10, str, "Número de eventos", TEAL)


if __name__ == "__main__":
    main()

