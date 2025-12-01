import os, threading, time
from flask import Flask, render_template, request, jsonify, send_file
from agents import PlannerAgent, ResearcherAgent, SynthesizerAgent, MemoryBank
from dotenv import load_dotenv
from io import BytesIO
import zipfile

load_dotenv()

app = Flask(__name__)

run_state = {
    'status': 'idle',
    'progress': [
        {'name': 'Planner', 'state': 'Pending'},
        {'name': 'Researcher', 'state': 'Pending'},
        {'name': 'Synthesizer', 'state': 'Pending'},
    ],
    'logs': [],
    'result': None,
    'stop_requested': False
}

memory = MemoryBank()

def log(msg):
    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
    entry = f"[{timestamp}] {msg}"
    run_state['logs'].append(entry)
    print(entry)

def set_progress(idx, state):
    run_state['progress'][idx]['state'] = state

def worker(topic):
    try:
        run_state['status'] = 'running'
        run_state['stop_requested'] = False

        # Planner
        set_progress(0, 'Running')
        log('PlannerAgent: started')
        planner = PlannerAgent()
        outline = planner.plan(topic)
        log(f'PlannerAgent: outline produced.')
        set_progress(0, 'Complete')
        if run_state['stop_requested']:
            log('Run stopped after Planner')
            run_state['status'] = 'stopped'
            return

        # Researcher (Body only)
        set_progress(1, 'Running')
        log('ResearcherAgent: started (grounded search)')
        researcher = ResearcherAgent()
        body_hint = outline.get('body', '') if isinstance(outline, dict) else ''
        facts = researcher.research(topic, body_hint)
        if facts:
            memory.put('key_fact', facts[0])
            log('ResearcherAgent: stored key_fact in MemoryBank')
        log(f'ResearcherAgent: returned {len(facts)} fact(s)')
        set_progress(1, 'Complete')
        if run_state['stop_requested']:
            log('Run stopped after Researcher')
            run_state['status'] = 'stopped'
            return

        # Synthesizer
        set_progress(2, 'Running')
        log('SynthesizerAgent: started')
        synthesizer = SynthesizerAgent(memory=memory)
        report = synthesizer.synthesize(topic, outline, facts)
        run_state['result'] = report
        log('SynthesizerAgent: synthesis complete')
        set_progress(2, 'Complete')
        run_state['status'] = 'complete'
    except Exception as e:
        log(f'Error in worker: {e}')
        run_state['status'] = 'stopped'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start', methods=['POST'])
def start():
    data = request.json or {}
    topic = data.get('topic','').strip()
    if not topic:
        return jsonify({'error':'topic required'}), 400
    if run_state['status'] == 'running':
        return jsonify({'error':'already running'}), 409
    # reset state
    run_state['progress'] = [
        {'name': 'Planner', 'state': 'Pending'},
        {'name': 'Researcher', 'state': 'Pending'},
        {'name': 'Synthesizer', 'state': 'Pending'},
    ]
    run_state['logs'] = []
    run_state['result'] = None
    run_state['status'] = 'queued'
    t = threading.Thread(target=worker, args=(topic,), daemon=True)
    t.start()
    return jsonify({'status':'started'})

@app.route('/stop', methods=['POST'])
def stop():
    run_state['stop_requested'] = True
    return jsonify({'status':'stop requested'})

@app.route('/status')
def status():
    return jsonify({
        'status': run_state['status'],
        'progress': run_state['progress'],
        'logs': run_state['logs'][-300:],  # last 300 logs
        'result': run_state['result'] if run_state['status']=='complete' else None
    })

@app.route('/download')
def download():
    if not run_state.get('result'):
        return jsonify({'error':'no result available'}), 404
    mem = BytesIO()
    with zipfile.ZipFile(mem, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('report.txt', run_state['result'])
    mem.seek(0)
    return send_file(mem, download_name='crr_g_report.zip', as_attachment=True)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)
