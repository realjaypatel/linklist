from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
import math

# -------------------------------
# CONFIG
# -------------------------------
app = Flask(__name__)
MONGO_URI = "mongodb+srv://user:user@cluster0.u3fdtma.mongodb.net/fileogle0.1"
client = MongoClient(MONGO_URI)
db = client["fileogle"]
col = db["files2"]

# -------------------------------
# CONSTANTS
# -------------------------------
ITEMS_PER_PAGE = 30

# -------------------------------
# ROUTES
# -------------------------------

@app.route('/')
def home():
    """Home page — show all shared links with pagination"""
    page = int(request.args.get('page', 1))
    total_items = col.count_documents({})
    total_pages = math.ceil(total_items / ITEMS_PER_PAGE)

    skip = (page - 1) * ITEMS_PER_PAGE
    links = list(col.find().sort("_id", -1).skip(skip).limit(ITEMS_PER_PAGE))

    for l in links:
        l["_id"] = str(l["_id"])  # Convert ObjectId to string

    return render_template(
        'home.html',
        links=links,
        page=page,
        total_pages=total_pages
    )


@app.route('/add', methods=['GET', 'POST'])
def add_link():
    """Add a new link"""
    if request.method == 'POST':
        title = request.form['title']
        link = request.form['link']
        size = request.form.get('size')
        category = request.form.get('category')
        desc = request.form.get('desc')

        data = {
            "title": title,
            "url": link,
            "size": size,
            "category": category,
            "desc": desc,
            "fetched_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "status": 'active',
        }
        col.insert_one(data)
        return redirect(url_for('home'))
    return render_template('add.html')


@app.route('/link/<link_id>')
def view_link(link_id):
    """View a single link"""
    try:
        link = col.find_one({"_id": ObjectId(link_id)})
    except:
        return "Invalid link ID", 400
    if not link:
        return "Link not found", 404

    link["_id"] = str(link["_id"])
    return render_template('view.html', link=link)


@app.route('/search')
def search():
    query = request.args.get('q', '').strip()
    category = request.args.get('category', 'all')
    page = int(request.args.get('page', 1))

    filters = {}
    if query:
        filters["$or"] = [
            {"title": {"$regex": query, "$options": "i"}},
            {"desc": {"$regex": query, "$options": "i"}}
        ]
    if category and category.lower() != "all":
        filters["category"] = {"$regex": f"^{category}$", "$options": "i"}

    total_items = col.count_documents(filters)
    total_pages = math.ceil(total_items / ITEMS_PER_PAGE)
    skip = (page - 1) * ITEMS_PER_PAGE

    results = list(col.find(filters).sort("_id", -1).skip(skip).limit(ITEMS_PER_PAGE))
    for r in results:
        r["_id"] = str(r["_id"])

    categories = sorted(set(l.get('category', 'General') for l in col.find()))

    return render_template(
        'search.html',
        query=query,
        category=category,
        results=results,
        categories=categories,
        page=page,
        total_pages=total_pages
    )

# -------------------------------
# RUN
# -------------------------------
if __name__ == '__main__':
    app.run(debug=True)
