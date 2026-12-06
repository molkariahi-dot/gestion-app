import os
import time
import psycopg2
from flask import Flask, request, render_template_string, redirect

app = Flask(__name__)

def get_conn():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
        dbname=os.getenv("POSTGRES_DB"),
    )

def init_db():
    # on réessaie : la base peut mettre quelques secondes à démarrer
    for _ in range(10):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    quantity INTEGER NOT NULL DEFAULT 0,
                    price NUMERIC(10,2) NOT NULL DEFAULT 0
                );
            """)
            conn.commit()
            cur.close()
            conn.close()
            return
        except Exception as e:
            print("DB pas prête, nouvel essai...", e)
            time.sleep(2)

PAGE = """
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Gestion de stock</title>
<style>
  body { font-family: Segoe UI, Arial, sans-serif; background: #f0f4f8; margin: 0; }
  .card { max-width: 820px; margin: 40px auto; background: #fff; padding: 30px;
          border-radius: 14px; box-shadow: 0 4px 20px rgba(0,0,0,.08); }
  h1 { margin-top: 0; color: #1d3557; }
  .stats { display: flex; gap: 12px; margin-bottom: 20px; }
  .stat { flex: 1; background: #f0f4f8; padding: 12px; border-radius: 8px; text-align: center; }
  .stat b { display: block; font-size: 20px; color: #1d3557; }
  form { display: flex; gap: 8px; margin-bottom: 20px; }
  input { padding: 10px; border: 1px solid #d0d7de; border-radius: 8px; font-size: 14px; }
  input[name=name] { flex: 2; }
  input[type=number] { flex: 1; min-width: 0; }
  button { padding: 10px 18px; background: #2a6fdb; color: #fff; border: 0;
           border-radius: 8px; cursor: pointer; }
  button:hover { background: #1f57ad; }
  table { width: 100%; border-collapse: collapse; }
  th { text-align: left; color: #6c7a89; font-size: 13px; padding: 8px; border-bottom: 2px solid #eef1f4; }
  td { padding: 10px 8px; border-bottom: 1px solid #eef1f4; }
  a { text-decoration: none; font-size: 14px; margin-right: 8px; }
  .plus { color: #2a9d5c; } .minus { color: #e08a00; } .del { color: #d64545; }
  .low { background: #fde8e8; color: #d64545; padding: 2px 8px; border-radius: 10px; font-size: 12px; }
  .empty { text-align: center; color: #9aa5b1; padding: 20px 0; }
  footer { text-align: center; color: #9aa5b1; font-size: 12px; margin-top: 20px; }
</style>
</head>
<body>
<div class="card">
  <h1>Gestion de stock</h1>
  <div class="stats">
    <div class="stat"><b>{{ nb }}</b>produit(s)</div>
    <div class="stat"><b>{{ units }}</b>unités en stock</div>
    <div class="stat"><b>{{ "%.2f"|format(total) }} DT</b>valeur du stock</div>
  </div>
  <form method="post" action="/add">
    <input name="name" placeholder="Nom du produit" required>
    <input name="quantity" type="number" min="0" placeholder="Quantité" required>
    <input name="price" type="number" min="0" step="0.01" placeholder="Prix (DT)" required>
    <button>Ajouter</button>
  </form>
  <table>
    <tr><th>Produit</th><th>Quantité</th><th>Prix</th><th>Actions</th></tr>
    {% for p in products %}
    <tr>
      <td>{{ p[1] }}</td>
      <td>{{ p[2] }} {% if p[2] <= 5 %}<span class="low">stock faible</span>{% endif %}</td>
      <td>{{ "%.2f"|format(p[3]) }} DT</td>
      <td>
        <a class="plus" href="/increase/{{ p[0] }}">+1</a>
        <a class="minus" href="/decrease/{{ p[0] }}">-1</a>
        <a class="del" href="/delete/{{ p[0] }}">supprimer</a>
      </td>
    </tr>
    {% else %}
    <tr><td colspan="4" class="empty">Aucun produit pour le moment</td></tr>
    {% endfor %}
  </table>
  <footer>Flask + PostgreSQL + Docker Compose</footer>
</div>
</body>
</html>
"""

def run(query, params=()):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(query, params)
    conn.commit()
    cur.close()
    conn.close()

@app.route("/")
def index():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, name, quantity, price FROM products ORDER BY id;")
    products = cur.fetchall()
    cur.close()
    conn.close()
    nb = len(products)
    units = sum(p[2] for p in products)
    total = sum(p[2] * p[3] for p in products)
    return render_template_string(PAGE, products=products, nb=nb, units=units, total=total)

@app.route("/add", methods=["POST"])
def add():
    run(
        "INSERT INTO products (name, quantity, price) VALUES (%s, %s, %s);",
        (request.form["name"], int(request.form["quantity"]), float(request.form["price"])),
    )
    return redirect("/")

@app.route("/increase/<int:product_id>")
def increase(product_id):
    run("UPDATE products SET quantity = quantity + 1 WHERE id = %s;", (product_id,))
    return redirect("/")

@app.route("/decrease/<int:product_id>")
def decrease(product_id):
    run("UPDATE products SET quantity = GREATEST(quantity - 1, 0) WHERE id = %s;", (product_id,))
    return redirect("/")

@app.route("/delete/<int:product_id>")
def delete(product_id):
    run("DELETE FROM products WHERE id = %s;", (product_id,))
    return redirect("/")

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)