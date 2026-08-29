from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import random
from datetime import datetime

app = Flask(__name__)  
CORS(app)

lamps = {
    1: {"id": 1, "status": "off", "brightness": 0, "power": 0, "location":"" },
    2: {"id": 2, "status": "off", "brightness": 0, "power": 0, "location":"" },
    3: {"id": 3, "status": "off", "brightness": 0, "power": 0, "location":"" }
}


maintenance_logs = []
alerts = []

@app.route('/api/sensor', methods=['POST'])
def sensor():
  data = request.json
  lamp_id = data.get('lamp_id')
  motion = data.get('motion')
  light_level = data.get('light_level')

  if lamp_id not in lamps:
    return jsonify({"error": "Lamp not found"}), 404
    
    should_turn_on = motion and light_level < 50
    if should_turn_on:
         alerts.insert(...)
    lamps[lamp_id]['status'] = 'on'
    lamps[lamp_id]['brightness'] = 80
    lamps[lamp_id]['power'] = 80
  else:
    lamps[lamp_id]['status'] = 'off'
    lamps[lamp_id]['brightness'] = 0
    lamps[lamp_id]['power'] = 0
    

    if motion and light_level < 50:
        alerts.insert(0, {"lamp": lamp_id, "msg": f"العمود {lamp_id} اشتغل تلقائياً (حركة + ظلام)", "time": datetime.now().strftime("%H:%M:%S")})
        alerts = alerts[:50]


        return jsonify({"status": "ok"}), 200

@app.route('/api/lamps', methods=['GET'])
def get_lamps():
    return jsonify(lamps), 200

@app.route('/api/lamps/<int:lamp_id>/control', methods=['POST'])  
def control_lamp(lamp_id):
    if lamp_id not in lamps:
     return jsonify({"error": "Lamp not found"}), 404
    data = request.json
    action = data.get('action')

    if action == 'on':
        lamps[lamp_id]['status'] = 'on'
        lamps[lamp_id]['brightness'] = 100
        lamps[lamp_id]['power'] = 100
        alerts.insert(0, {"lamp": lamp_id, "msg": f"تم تشغيل العمود {lamp_id} يدوياً", "time": datetime.now().strftime("%H:%M:%S")})
        alerts = alerts[:50]
    elif action == 'off':
        lamps[lamp_id]['status'] = 'off'
        lamps[lamp_id]['brightness'] = 0
        lamps[lamp_id]['power'] = 0
        alerts.insert(0, {"lamp": lamp_id, "msg": f"تم إطفاء العمود {lamp_id} يدوياً", "time": datetime.now().strftime("%H:%M:%S")})
        alerts = alerts[:50]

    return jsonify({"status": "ok"}), 200

@app.route('/api/report-fault', methods=['POST'])
def report_fault():
    data = request.json or {}
    lamp_id = data.get('lamp_id')
    fault_msg = data.get('message')

    log = {
        "lamp": lamp_id,
        "fault": fault_msg,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "resolved": False
    }
    maintenance_logs.insert(0, log)
    alerts.insert(0, {"lamp": lamp_id, "msg": f"عطل في العمود {lamp_id}: {fault_msg}", "time": datetime.now().strftime("%H:%M:%S")})
    alerts = alerts[:50]
    
    return jsonify({"status": "ok"}), 200

@app.route('/api/resolve-fault/<int:index>', methods=['POST'])  
def resolve_fault(index):
    if index < len(maintenance_logs):
        maintenance_logs[index]['resolved'] = True
        maintenance_logs[index]['resolved_time'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return jsonify({"status": "ok"}), 200
    return jsonify({"error": "Index not found"}), 404

@app.route('/api/maintenance-logs', methods=['GET'])
def get_logs():
    return jsonify(maintenance_logs), 200

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    return jsonify(alerts[:10]), 200

@app.route('/api/stats', methods=['GET'])
def get_stats():
    lamps_on = sum(1 for l in lamps.values() if l['status'] == 'on')
    total_power = sum(l['power'] for l in lamps.values())
    return jsonify({
        "total": len(lamps),
        "on": lamps_on,
        "off": len(lamps) - lamps_on,
        "power": total_power,
        "faults": len([l for l in maintenance_logs if not l['resolved']])
    }), 200

HTML = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>نظام إضاءة الشوارع الذكي</title>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
<style>
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}
body {
    font-family: 'Cairo', sans-serif;
    background: #0f172a;
    color: #fff;
    padding: 20px;
}
.container {
    max-width: 1400px;
    margin: 0 auto;
}
h1 {
    text-align: center;
    margin-bottom: 30px;
    color: #facc15;
}
h1 i {
    margin-left: 10px;
}

.lamps-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
    margin-bottom: 30px;
}
.lamp-card {
    background: #1e293b;
    border-radius: 15px;
    padding: 20px;
    text-align: center;
    transition: 0.3s;
    border: 2px solid transparent;
}
.lamp-card.on {
    border-color: #facc15;
    box-shadow: 0 0 20px rgba(250,204,21,0.3);
}
.lamp-icon {
    font-size: 50px;
    margin: 15px 0;
}
.lamp-card.on .lamp-icon {
    color: #facc15;
    text-shadow: 0 0 10px #facc15;
}
.status-badge {
    display: inline-block;
    padding: 5px 15px;
    border-radius: 20px;
    font-size: 14px;
    margin: 10px 0;
}
.status-on {
    background: #facc15;
    color: #000;
}
.status-off {
    background: #475569;
}
.brightness-bar {
    background: #334155;
    border-radius: 10px;
    height: 8px;
    margin: 10px 0;
    overflow: hidden;
}
.brightness-fill {
    background: #facc15;
    height: 100%;
    width: 0%;
    transition: width 0.3s;
}
.controls {
    display: flex;
    gap: 10px;
    margin-top: 15px;
}
.btn {
    flex: 1;
    padding: 8px;
    border: none;
    border-radius: 8px;
    cursor: pointer;
    font-family: 'Cairo', sans-serif;
    font-weight: 600;
}
.btn-on { background: #22c55e; color: white; }
.btn-off { background: #ef4444; color: white; }
.btn-fault { background: #f59e0b; color: white; }

.row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
    margin-bottom: 30px;
}
.panel {
    background: #1e293b;
    border-radius: 15px;
    padding: 20px;
}
.panel h3 {
    margin-bottom: 15px;
    color: #facc15;
}
.map-placeholder {
    background: #0f172a;
    height: 250px;
    border-radius: 10px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 10px;
}
.map-placeholder i {
    font-size: 50px;
    color: #facc15;
}


.alert-item {
    background: rgba(250,204,21,0.1);
    padding: 10px;
    border-radius: 8px;
    margin-bottom: 8px;
    border-right: 3px solid #facc15;
}
.alert-time {
    font-size: 11px;
    color: #94a3b8;
}


.stats-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 15px;
    margin-bottom: 30px;
}
.stat-card {
    background: #1e293b;
    padding: 15px;
    border-radius: 15px;
    text-align: center;
}
.stat-card i {
    font-size: 30px;
    color: #facc15;
    margin-bottom: 10px;
}
.stat-value {
    font-size: 28px;
    font-weight: bold;
}

.log-item {
    background: #0f172a;
    padding: 10px;
    border-radius: 8px;
    margin-bottom: 8px;
    font-size: 14px;
}
.log-resolved {
    color: #22c55e;
}
.log-pending {
    color: #f59e0b;
}
.resolve-btn {
    background: #22c55e;
    border: none;
    padding: 3px 10px;
    border-radius: 5px;
    cursor: pointer;
    margin-top: 5px;
}
@media (max-width: 768px) {
    .lamps-grid, .row, .stats-grid {
        grid-template-columns: 1fr;
    }
}
</style>
</head>
<body>
<div class="container">
    <h1><i class="fas fa-lightbulb"></i></h1>
    
    
    <div class="stats-grid" id="stats">
        <div class="stat-card"><i class="fas fa-lightbulb"></i><div class="stat-value" id="statOn">0</div><div>أعمدة مضاءة</div></div>
        <div class="stat-card"><i class="fas fa-bolt"></i><div class="stat-value" id="statPower">0</div><div>واط مستهلك</div></div>
        <div class="stat-card"><i class="fas fa-chart-line"></i><div class="stat-value" id="statEfficiency">0%</div><div>كفاءة</div></div>
        <div class="stat-card"><i class="fas fa-wrench"></i><div class="stat-value" id="statFaults">0</div><div>أعطال نشطة</div></div>
    </div>
    
    
    <div class="lamps-grid" id="lampsGrid"></div>
    
    

    <div class="row">
        <div class="panel">
            <h3><i class="fas fa-map"></i> الخريطة</h3>
            <div class="map-placeholder">
                <i class="fas fa-map-marked-alt"></i>
                <p></p>
                <small></small>
            </div>
        </div>
        <div class="panel">
            <h3><i class="fas fa-bell"></i></h3>
            <div id="alertsList"></div>
        </div>
    </div>
    

    <div class="panel">
        <h3><i class="fas fa-clipboard-list"></i></h3>
        <div id="logsList">لا توجد سجلات</div>
    </div>
</div>

<script>

async function loadLamps() {
    const res = await fetch('/api/lamps');
    const lamps = await res.json();
    const container = document.getElementById('lampsGrid');
    container.innerHTML = '';
    
    for (const [id, lamp] of Object.entries(lamps)) {
        container.innerHTML += `
            <div class="lamp-card ${lamp.status}">
                <h3>💡 عمود ${lamp.id}</h3>
                <div class="lamp-icon"><i class="fas ${lamp.status === 'on' ? 'fa-sun' : 'fa-moon'}"></i></div>
                <div class="status-badge ${lamp.status === 'on' ? 'status-on' : 'status-off'}">
                    ${lamp.status === 'on' ? 'مضاء' : 'مطفأ'}
                </div>
                <div class="brightness-bar">
                    <div class="brightness-fill" style="width: ${lamp.brightness}%"></div>
                </div>
                <div>📍 ${lamp.location}</div>
                <div>⚡ ${lamp.power} واط</div>
                <div class="controls">
                    <button class="btn btn-on" onclick="controlLamp(${lamp.id}, 'on')">🟢 تشغيل</button>
                    <button class="btn btn-off" onclick="controlLamp(${lamp.id}, 'off')">🔴 إطفاء</button>
                    <button class="btn btn-fault" onclick="reportFault(${lamp.id})">⚠️ عطل</button>
                </div>
            </div>
        `;
    }
}


async function controlLamp(id, action) {
    await fetch(`/api/lamps/${id}/control`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({action})
    });
    refresh();
}


async function reportFault(id) {
    const msg = prompt('وصف العطل:', 'اللمبة لا تعمل');
    if (msg) {
        await fetch('/api/report-fault', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({lamp_id: id, message: msg})
        });
        refresh();
    }
}


async function resolveFault(index) {
    await fetch(`/api/resolve-fault/${index}`, {method: 'POST'});
    refresh();
}


async function loadStats() {
    const res = await fetch('/api/stats');
    const stats = await res.json();
    document.getElementById('statOn').innerText = stats.on;
    document.getElementById('statPower').innerText = stats.power;
    document.getElementById('statFaults').innerText = stats.faults;
    const efficiency = stats.on > 0 ? Math.round((stats.on / stats.total) * 100) : 0;
    document.getElementById('statEfficiency').innerText = efficiency;
}


async function loadAlerts() {
    const res = await fetch('/api/alerts');
    const alerts = await res.json();
    const container = document.getElementById('alertsList');
    if (alerts.length === 0) {
        container.innerHTML = 'لا توجد تنبيهات';
        return;
    }
    container.innerHTML = alerts.map(a => `
        <div class="alert-item">
            <div>⚠️ ${a.msg}</div>
            <div class="alert-time">${a.time}</div>
        </div>
    `).join('');
}


async function loadLogs() {
    const res = await fetch('/api/maintenance-logs');
    const logs = await res.json();
    const container = document.getElementById('logsList');
    if (logs.length === 0) {
        container.innerHTML = 'لا توجد سجلات صيانة';
        return;
    }
    container.innerHTML = logs.map((log, idx) => `
        <div class="log-item">
            <div><strong>عمود ${log.lamp}</strong> - ${log.fault}</div>
            <div>📅 ${log.time}</div>
            <div class="${log.resolved ? 'log-resolved' : 'log-pending'}">
                ${log.resolved ? '✅ تم الإصلاح' : '⚠️ في انتظار الإصلاح'}
                ${log.resolved ? ` (${log.resolved_time})` : ''}
            </div>
            ${!log.resolved ? `<button class="resolve-btn" onclick="resolveFault(${idx})">🔧 تم الإصلاح</button>` : ''}
        </div>
    `).join('');
}


function refresh() {
    loadLamps();
    loadStats();
    loadAlerts();
    loadLogs();
}


setInterval(() => {
    const lampId = Math.floor(Math.random() * 3) + 1;
    const motion = Math.random() > 0.7;  // 30% chance of motion
    const lightLevel = Math.random() * 100;
    
    fetch('/api/sensor', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            lamp_id: lampId,
            motion: motion,
            light_level: lightLevel
        })
    }).then(() => {
       
        refresh();
    });
}, 10000);

refresh();
setInterval(refresh, 3000);
</script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML)

if __name__ == '__main__': 
    app.run(debug=True, host='0.0.0.0', port=5000)