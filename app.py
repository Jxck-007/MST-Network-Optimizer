from flask import Flask, render_template, request, jsonify
from models import db, Network, Result
from algorithms import compute_mst
import json

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mst_network.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JSONIFY_PRETTYPRINT_REGULAR'] = False
db.init_app(app)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/networks', methods=['POST'])
def create_network():
    data = request.json
    edges = data['edges']
    n = data['vertices']

    network = Network(name=data['name'], vertices=n, edges_json=json.dumps(edges))
    db.session.add(network)
    db.session.commit()

    return jsonify({'network_id': network.id}), 201

@app.route('/api/compute', methods=['POST'])
def compute_mst_route():
    data = request.json
    network_id = data.get('network_id')
    algorithm = data.get('algorithm', 'kruskal')

    network = Network.query.get(network_id)
    if not network:
        return jsonify({'error': 'Network not found'}), 404

    try:
        edges = json.loads(network.edges_json) if isinstance(network.edges_json, str) else network.edges_json
    except Exception:
        edges = network.edges_json

    n = network.vertices


    result_data = compute_mst(n, edges, algorithm)

    # normalize MST edges to lists (JSON-friendly) and build ordered response
    mst_list = [list(edge) for edge in result_data.get('mst', [])]
    total_cost = result_data.get('total_cost', 0)
    execution_time = result_data.get('execution_time', 0)

    # persist a simple result record for history
    result = Result(network_id=network_id,
                    algorithm=algorithm,
                    mst_cost=total_cost,
                    mst_edges_json=json.dumps(mst_list),
                    execution_time=execution_time)
    db.session.add(result)
    db.session.commit()

    response = {
        'mst': mst_list,
        'total_cost': total_cost,
        'algorithm': algorithm,
        'execution_time': round(execution_time, 6),
        'edges_count': len(mst_list),
        'is_complete': result_data.get('is_complete', False),
        'error': result_data.get('error')
    }

    return jsonify(response)

@app.route('/api/networks/<int:network_id>/results', methods=['GET'])
def get_results(network_id):
    results = Result.query.filter_by(network_id=network_id).all()
    return jsonify([{
        'algorithm': r.algorithm,
        'cost': r.mst_cost,
        'time': r.execution_time,
        'edges': json.loads(r.mst_edges_json)
    } for r in results])


@app.route('/api/networks/<int:network_id>', methods=['GET'])
def get_network(network_id):
    network = Network.query.get(network_id)
    if not network:
        return jsonify({'error': 'Network not found'}), 404

    try:
        edges = json.loads(network.edges_json) if isinstance(network.edges_json, str) else network.edges_json
    except Exception:
        edges = network.edges_json

    return jsonify({
        'id': network.id,
        'name': network.name,
        'vertices': network.vertices,
        'edges': edges,
        'created_at': network.created_at.isoformat()
    })

@app.route('/api/history', methods=['GET'])
def get_history():
    networks = Network.query.all()
    return jsonify([{
        'id': n.id,
        'name': n.name,
        'vertices': n.vertices,
        'created_at': n.created_at.isoformat()
    } for n in networks])

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

