from flask_sqlalchemy import SQLAlchemy
import datetime
db= SQLAlchemy()

class Network(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    vertices = db.Column(db.Integer, nullable=False)
    edges_json = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    network_id = db.Column(db.Integer, db.ForeignKey('network.id'))
    algorithm = db.Column(db.String(20), nullable=False)
    mst_cost = db.Column(db.Float, nullable=False)
    mst_edges_json = db.Column(db.Text, nullable=False)
    execution_time = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

