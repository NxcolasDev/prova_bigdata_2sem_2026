import json
from decimal import Decimal
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit

from .stages import csv_rows


def money(value):
    return f"{Decimal(value):.2f}"


def make_server(source, port):
    revenue = {
        row["category"]: {"category": row["category"], "revenue": money(row["revenue"])}
        for row in csv_rows(source / "revenue_by_category.csv")
    }
    csv_rows(source / "top_categories.csv")
    top = [{"category": row["category"], "rank": int(row["rank"]),
            "revenue": money(row["revenue"]), "pct_share": money(row["pct_share"])}
           for row in csv_rows(source / "dashboard_dataset.csv")]
    routes = {
        "/health": {"status": "ok"},
        "/receita-por-categoria": [revenue[key] for key in sorted(revenue)],
        "/top-categorias": sorted(top, key=lambda row: row["rank"]),
        "/resumo": json.loads((source / "pipeline_summary.json").read_text(encoding="utf-8")),
    }

    class Handler(BaseHTTPRequestHandler):
        def respond(self, status, payload):
            body = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            if status == HTTPStatus.METHOD_NOT_ALLOWED:
                self.send_header("Allow", "GET")
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def __getattr__(self, name):
            if name.startswith("do_"):
                return self.method_not_allowed
            raise AttributeError(name)

        def method_not_allowed(self):
            self.respond(HTTPStatus.METHOD_NOT_ALLOWED, {"erro": "Método permitido: GET"})

        def do_GET(self):
            route = urlsplit(self.path).path
            if route in routes:
                self.respond(HTTPStatus.OK, routes[route])
                return
            prefix = "/receita-por-categoria/"
            if route.startswith(prefix):
                category = unquote(route[len(prefix):])
                if category in revenue:
                    self.respond(HTTPStatus.OK, revenue[category])
                else:
                    self.respond(HTTPStatus.NOT_FOUND, {"erro": "Categoria inexistente"})
                return
            self.respond(HTTPStatus.NOT_FOUND, {"erro": "Caminho inexistente"})

    return ThreadingHTTPServer(("0.0.0.0", port), Handler)


def serve(source, port):
    with make_server(source, port) as server:
        server.serve_forever()

