// Client JS: create networks, run MST algorithms, show history/results
let currentNetworkId = null;

function showMessage(msg, isError = false) {
    const out = document.getElementById('resultsOutput');
    const el = document.createElement('div');
    el.className = isError ? 'msg error' : 'msg';
    el.textContent = msg;
    out.prepend(el);
}

function clearResults() {
    document.getElementById('resultsOutput').innerHTML = '';
}

function parseEdges(text) {
    const lines = text.split(/\r?\n/).map(l => l.trim()).filter(l => l.length);
    const edges = [];
    for (const line of lines) {
        const parts = line.split(/\s+/);
        if (parts.length !== 3) throw new Error('Each edge must have exactly 3 values: u v weight');
        const u = parseInt(parts[0], 10);
        const v = parseInt(parts[1], 10);
        const w = parseFloat(parts[2]);
        if (Number.isNaN(u) || Number.isNaN(v) || Number.isNaN(w)) throw new Error('Edge values must be numeric');
        edges.push([u, v, w]);
    }
    return edges;
}

async function createNetwork(e) {
    e.preventDefault();
    const name = document.getElementById('netName').value.trim();
    const vertices = parseInt(document.getElementById('vertices').value, 10);
    const edgesText = document.getElementById('edgesInput').value;

    if (!name) return alert('Please enter network name');
    if (!vertices || vertices <= 0) return alert('Please enter a valid number of vertices');

    let edges;
    try {
        edges = parseEdges(edgesText);
    } catch (err) {
        return alert(err.message);
    }

    // client-side validation: ensure vertex indices are within range
    const maxIdx = edges.reduce((m, e) => Math.max(m, e[0], e[1]), -Infinity);
    if (maxIdx >= vertices) {
        return alert(`Edge vertex index out of range: found ${maxIdx} but vertices=${vertices}`);
    }

    try {
        const resp = await fetch('/api/networks', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, vertices, edges })
        });
        if (!resp.ok) throw new Error('Failed to create network');
        const data = await resp.json();
        currentNetworkId = data.network_id;
        // populate and update UI
        try {
            const netResp = await fetch(`/api/networks/${currentNetworkId}`);
            if (netResp.ok) {
                const netData = await netResp.json();
                populateFormFromNetwork(netData);
                const info = document.getElementById('selectedNetworkInfo');
                if (info) info.textContent = `Selected: ${netData.name} (id=${netData.id})`;
            }
        } catch (e) {
            // ignore
        }
        clearResults();
        showMessage(`Network created (id=${currentNetworkId})`);
        loadHistory();
    } catch (err) {
        showMessage('Error creating network: ' + err.message, true);
    }
}

async function runAlgorithm(algorithm) {
    if (!currentNetworkId) {
        return alert('No network selected. Create a network or select one from history.');
    }
        clearResults();
    try {
        const resp = await fetch('/api/compute', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ network_id: currentNetworkId, algorithm })
        });
        const data = await resp.json();
            if (data.error) {
                showMessage('Algorithm error: ' + data.error, true);
                return;
            }

            // Show the full result object as a single formatted JSON block
            const out = document.getElementById('resultsOutput');
        const pre = document.createElement('pre');
        // show compact single-line JSON to avoid matrix-like wrapping
        pre.textContent = JSON.stringify(data);
            out.appendChild(pre);

            // bring results into view
            const resultsSection = document.getElementById('resultsSection');
            if (resultsSection) resultsSection.scrollIntoView({ behavior: 'smooth' });
    } catch (err) {
        showMessage('Error running algorithm: ' + err.message, true);
    }
}

async function loadHistory() {
    try {
        const resp = await fetch('/api/history');
        if (!resp.ok) throw new Error('Failed to load history');
        const list = await resp.json();
        const container = document.getElementById('historyList');
        container.innerHTML = '';
        for (const item of list) {
            const row = document.createElement('div');
            row.className = 'history-item';
            row.innerHTML = `<strong>${item.name}</strong> (id=${item.id}, v=${item.vertices}) <span class="muted">${new Date(item.created_at).toLocaleString()}</span>`;

            const selectBtn = document.createElement('button');
            selectBtn.textContent = 'Select';
            selectBtn.onclick = async () => {
                try {
                    const r = await fetch(`/api/networks/${item.id}`);
                    if (!r.ok) throw new Error('Failed to fetch network');
                    const net = await r.json();
                    currentNetworkId = net.id;
                    populateFormFromNetwork(net);
                    const info = document.getElementById('selectedNetworkInfo');
                    if (info) info.textContent = `Selected: ${net.name} (id=${net.id})`;
                } catch (e) {
                    showMessage('Failed to select network: ' + e.message, true);
                }
            };

            const resultsBtn = document.createElement('button');
            resultsBtn.textContent = 'Show Results';
            resultsBtn.onclick = async () => {
                try {
                    const r = await fetch(`/api/networks/${item.id}/results`);
                    if (!r.ok) throw new Error('Failed to fetch results');
                    const data = await r.json();
                    clearResults();
                    if (!data.length) { showMessage('No previous results for this network'); return; }
                    // show only the latest stored result (most recent)
                    const res = data[data.length - 1];
                    const obj = {
                        mst: res.edges,
                        total_cost: res.cost,
                        algorithm: res.algorithm,
                        execution_time: res.time,
                        edges_count: Array.isArray(res.edges) ? res.edges.length : 0,
                        is_complete: true,
                        error: null
                    };
                    const pre = document.createElement('pre');
                    // show compact single-line JSON for saved result
                    pre.textContent = JSON.stringify(obj);
                    document.getElementById('resultsOutput').appendChild(pre);
                    const resultsSection = document.getElementById('resultsSection');
                    if (resultsSection) resultsSection.scrollIntoView({ behavior: 'smooth' });
                } catch (e) {
                    showMessage('Error fetching results: ' + e.message, true);
                }
            };

            row.appendChild(selectBtn);
            row.appendChild(resultsBtn);
            container.appendChild(row);
        }
    } catch (err) {
        showMessage('Error loading history: ' + err.message, true);
    }
}

// helper to populate the form fields from a network object
function populateFormFromNetwork(network) {
    document.getElementById('netName').value = network.name || '';
    document.getElementById('vertices').value = network.vertices || '';
    // convert edges array to textarea lines
    if (Array.isArray(network.edges)) {
        const lines = network.edges.map(e => `${e[0]} ${e[1]} ${e[2]}`);
        document.getElementById('edgesInput').value = lines.join('\n');
    }
}

// wire UI
window.addEventListener('DOMContentLoaded', () => {
    document.getElementById('networkForm').addEventListener('submit', createNetwork);
    // bind top-level algorithm buttons by id
    const krTop = document.getElementById('runKruskalBtn');
    const prTop = document.getElementById('runPrimBtn');
    if (krTop) krTop.onclick = () => runAlgorithm('kruskal');
    if (prTop) prTop.onclick = () => runAlgorithm('prim');

    loadHistory();
});
