import os, json, secrets
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, session, flash
import requests

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-before-deploying")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "change-me")
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
DATA = Path("products.json")
UPLOADS = Path("static/uploads")
UPLOADS.mkdir(parents=True, exist_ok=True)

def get_products():
    if not DATA.exists(): DATA.write_text("[]", encoding="utf-8")
    return json.loads(DATA.read_text(encoding="utf-8"))

def save_products(items):
    DATA.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

@app.route("/")
def home():
    return render_template("index.html", products=get_products())

@app.route("/order/<int:pid>", methods=["POST"])
def order(pid):
    products=get_products()
    product=next((p for p in products if p["id"]==pid), None)
    if not product: return "Product not found",404
    name=request.form.get("name","").strip()
    phone=request.form.get("phone","").strip()
    address=request.form.get("address","").strip()
    size=request.form.get("size","").strip()
    color=request.form.get("color","").strip()
    if not all([name,phone,address,size,color]):
        flash("Please complete all order details.")
        return redirect(url_for("home"))
    msg=f"🖤 ATHEER | NEW ORDER\nProduct: {product['name']}\nPrice: {product['price']} DT\nSize: {size}\nColor: {color}\nCustomer: {name}\nPhone: {phone}\nAddress: {address}"
    if BOT_TOKEN and CHAT_ID:
        try:
            requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                          json={"chat_id":CHAT_ID,"text":msg}, timeout=10).raise_for_status()
        except requests.RequestException:
            flash("Order received, but Telegram notification failed.")
            return redirect(url_for("home"))
    else:
        flash("Order submitted. Telegram is not configured yet.")
    flash("Thank you! Your order has been submitted.")
    return redirect(url_for("home"))

@app.route("/admin", methods=["GET","POST"])
def admin():
    if request.method=="POST":
        if request.form.get("password")==ADMIN_PASSWORD:
            session["admin"]=True
            return redirect(url_for("admin"))
        flash("Wrong password.")
    if not session.get("admin"):
        return render_template("login.html")
    return render_template("admin.html", products=get_products())

@app.route("/admin/add", methods=["POST"])
def add_product():
    if not session.get("admin"): return redirect(url_for("admin"))
    name=request.form.get("name","").strip()
    price=request.form.get("price","").strip()
    sizes=request.form.get("sizes","S, M, L, XL").strip()
    colors=request.form.get("colors","Black").strip()
    photo=request.files.get("photo")
    if not name or not price or not photo or not photo.filename:
        flash("Add product name, price and photo.")
        return redirect(url_for("admin"))
    ext=Path(photo.filename).suffix.lower()
    if ext not in [".jpg",".jpeg",".png",".webp"]: 
        flash("Use JPG, PNG or WEBP images.")
        return redirect(url_for("admin"))
    filename=secrets.token_hex(8)+ext
    photo.save(UPLOADS/filename)
    items=get_products()
    items.append({"id":max([p["id"] for p in items],default=0)+1,
                  "name":name,"price":price,"sizes":sizes,"colors":colors,
                  "image":"/static/uploads/"+filename})
    save_products(items)
    flash("Product published!")
    return redirect(url_for("admin"))

@app.route("/admin/delete/<int:pid>", methods=["POST"])
def delete_product(pid):
    if not session.get("admin"): return redirect(url_for("admin"))
    items=[p for p in get_products() if p["id"]!=pid]
    save_products(items)
    flash("Product deleted.")
    return redirect(url_for("admin"))

@app.route("/admin/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

if __name__=="__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
