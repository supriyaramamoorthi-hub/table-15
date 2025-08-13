from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
from bson.objectid import ObjectId

app = Flask(__name__)

# MongoDB connection
client = MongoClient("mongodb://localhost:27017/")
db = client["freelance_platform"]
projects_col = db["projects"]
bids_col = db["bids"]
milestones_col = db["milestones"]

@app.route("/")
def index():
    projects = list(projects_col.find())
    return render_template("index.html", projects=projects)

@app.route("/project/<project_id>")
def view_project(project_id):
    project = projects_col.find_one({"_id": ObjectId(project_id)})
    bids = list(bids_col.find({"project_id": project_id}))
    return render_template("project.html", project=project, bids=bids)

@app.route("/add_project", methods=["POST"])
def add_project():
    project_data = {
        "title": request.form["title"],
        "description": request.form["description"],
        "budget": request.form["budget"]
    }
    projects_col.insert_one(project_data)
    return redirect(url_for("index"))

@app.route("/add_bid/<project_id>", methods=["POST"])
def add_bid(project_id):
    bid_data = {
        "project_id": project_id,
        "freelancer_name": request.form["freelancer_name"],
        "bid_amount": request.form["bid_amount"],
        "proposal": request.form["proposal"]
    }
    bids_col.insert_one(bid_data)
    return redirect(url_for("view_project", project_id=project_id))

@app.route("/milestones/<project_id>")
def view_milestones(project_id):
    project = projects_col.find_one({"_id": ObjectId(project_id)})
    milestones = list(milestones_col.find({"project_id": project_id}))
    return render_template("milestones.html", project=project, milestones=milestones)

@app.route("/add_milestone/<project_id>", methods=["POST"])
def add_milestone(project_id):
    milestone_data = {
        "project_id": project_id,
        "title": request.form["title"],
        "status": "Pending"
    }
    milestones_col.insert_one(milestone_data)
    return redirect(url_for("view_milestones", project_id=project_id))

@app.route("/update_milestone/<milestone_id>")
def update_milestone(milestone_id):
    milestones_col.update_one({"_id": ObjectId(milestone_id)}, {"$set": {"status": "Completed"}})
    milestone = milestones_col.find_one({"_id": ObjectId(milestone_id)})
    return redirect(url_for("view_milestones", project_id=milestone["project_id"]))

if __name__ == "__main__":
    app.run(debug=True)
