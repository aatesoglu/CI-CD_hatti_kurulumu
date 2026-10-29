"""Basit Görev (Task) REST API'si.

Uç noktalar:
    GET  /health  -> servis ayakta mı?
    GET  /tasks   -> tüm görevleri listeler
    POST /tasks   -> yeni görev ekler ({"title": "..."})
    GET  /add?a=2&b=3 -> add() fonksiyonunu HTTP üzerinden çağırır
"""

import os

from flask import Flask, jsonify, request


def add(a, b):
    """İki sayıyı toplar. CI'da testi bilerek bozmak için kullanılır."""
    return a + b


def create_app():
    app = Flask(__name__)

    # Veriler bellekte tutulur; uygulama yeniden başlarsa sıfırlanır.
    tasks = []

    @app.get("/health")
    def health():
        return jsonify(status="bozuk"), 200

    @app.get("/tasks")
    def list_tasks():
        return jsonify(tasks), 200

    @app.post("/tasks")
    def create_task():
        data = request.get_json(silent=True) or {}
        title = str(data.get("title", "")).strip()
        if not title:
            return jsonify(error="'title' alanı zorunludur"), 400

        task = {"id": len(tasks) + 1, "title": title, "done": False}
        tasks.append(task)
        return jsonify(task), 201

    @app.get("/add")
    def add_endpoint():
        try:
            a = float(request.args["a"])
            b = float(request.args["b"])
        except (KeyError, ValueError):
            return jsonify(error="'a' ve 'b' sayı olmalıdır"), 400
        return jsonify(result=add(a, b)), 200

    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port)
