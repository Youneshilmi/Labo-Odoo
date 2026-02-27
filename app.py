from flask import Flask, render_template, request, redirect
import xmlrpc.client

app = Flask(__name__)

# -------- CONFIG ODOO --------

URL = "http://localhost:8069"
DB = "odoo_db"
USER = "admin"
PASSWORD = "Yoyo020499"

common = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/common")
uid = common.authenticate(DB, USER, PASSWORD, {})
models = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/object")


# -------- ROUTES --------

@app.route("/")
def products():
    products = models.execute_kw(
        DB, uid, PASSWORD,
        'product.product', 'search_read',
        [[]],
        {'fields': ['name', 'list_price']}
    )
    return render_template("products.html", products=products)


@app.route("/order", methods=["POST"])
def create_order():
    product_ids = request.form.getlist("products")

    order_id = models.execute_kw(
        DB, uid, PASSWORD,
        'sale.order', 'create',
        [{
            'partner_id': 1,  # client existant
            'order_line': [
                (0, 0, {
                    'product_id': int(pid),
                    'product_uom_qty': 1
                }) for pid in product_ids
            ]
        }]
    )

    return redirect(f"/order/{order_id}")


@app.route("/order/<int:order_id>")
def order_status(order_id):
    order = models.execute_kw(
        DB, uid, PASSWORD,
        'sale.order', 'read',
        [[order_id]],
        {'fields': ['name', 'state']}
    )[0]

    return render_template("order.html", order=order)


# -------- START --------
if __name__ == "__main__":
    app.run(debug=True)
