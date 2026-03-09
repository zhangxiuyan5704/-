from flask import Flask, render_template, request, redirect, url_for, flash, send_file
import csv, os, sqlite3, json
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / 'data'
DB_PATH = DATA_DIR / 'submissions.db'
CSV_PATH = DATA_DIR / 'submissions.csv'

app = Flask(__name__)
app.secret_key = 'change-this-secret-key'

FIELDS = [
    'hospital_name','doctor_name','doctor_phone','reviewer_name','reviewer_phone','form_datetime',
    'case_id','patient_name','inpatient_id','contact_relation','contact_phone','sex','age','height_cm',
    'admission_date','discharge_date','usual_weight_kg','recent_weight_kg','etiology','etiology_drug',
    'history','history_other','history_ap_count','local_complications','systemic_complications','systemic_other',
    'severity','outcome_28d','hospital_days','icu_days','hospital_cost','treatments','consciousness','gcs_eye',
    'gcs_verbal','gcs_verbal_flag','gcs_motor','gi_assessment','fasting','fasting_time','gi_decompression_initial',
    'vomit_initial','vomit_initial_count','oral_restarted','oral_restart_reason','oral_restart_datetime','oral24h',
    'oral24h_datetime','oral24h_type','oral24h_ratio','pn_started','pn_start_datetime','pn_reason','en_started',
    'en_not_started_reason','en_start_datetime','en_product','en_density','en_order_ml_day','en_route','en_method',
    'en_position','en_actual_type','en_actual_ml','en_actual_hours','en_grv_times','en_grv_max_ml','en_interrupt_intolerance',
    'en_interrupt_exam','en_interrupt_other','target_kcal','actual_kcal','achievement_rate','nausea','vomit_reflux',
    'gi_decompression_tolerance','gi_decompression_ml','gi_decompression_character','aspiration','abdominal_pain','bloating',
    'iap_measured','iap_value','iap_unit','bowel_sound','stool','stool_count','stool_first_time','stool_ml','stool_shape','stool_bleeding',
    'rbc','hb','hct','platelet','lymph_pct','wbc','crp','albumin','prealbumin','bg_max','bg_min','alb_glob','pct','pao2','paco2','ph','lactate','hco3','bun','creatinine','k','na','chol','tg','ldl','bilirubin','ldh','ddimer','ast','alt',
    'created_at'
]

CREATE_SQL = '''
CREATE TABLE IF NOT EXISTS submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ''' + ',\n    '.join([f"{f} TEXT" for f in FIELDS]) + '\n);'


def init_db():
    DATA_DIR.mkdir(exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(CREATE_SQL)
        conn.commit()
    if not CSV_PATH.exists():
        with open(CSV_PATH, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()


def normalize_value(name: str):
    if name in request.form:
        vals = request.form.getlist(name)
        if len(vals) > 1:
            return ' | '.join([v.strip() for v in vals if v.strip()])
        return request.form.get(name, '').strip()
    return ''

@app.route('/')
def index():
    return render_template('form.html')

@app.route('/submit', methods=['POST'])
def submit():
    data = {f: normalize_value(f) for f in FIELDS if f != 'created_at'}
    data['created_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    required = ['hospital_name','doctor_name','case_id','sex','age','etiology','severity']
    missing = [k for k in required if not data.get(k)]
    if missing:
        flash('以下必填项缺失：' + '、'.join(missing))
        return redirect(url_for('index'))

    with sqlite3.connect(DB_PATH) as conn:
        cols = ','.join(FIELDS)
        placeholders = ','.join(['?'] * len(FIELDS))
        conn.execute(f'INSERT INTO submissions ({cols}) VALUES ({placeholders})', [data.get(f, '') for f in FIELDS])
        conn.commit()

    with open(CSV_PATH, 'a', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writerow(data)

    return render_template('success.html', case_id=data.get('case_id'))

@app.route('/admin/export')
def export_csv():
    init_db()
    return send_file(CSV_PATH, as_attachment=True, download_name='AP_survey_submissions.csv')

@app.route('/admin/stats')
def stats():
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute('SELECT COUNT(*) FROM submissions')
        total = cur.fetchone()[0]
        cur.execute("SELECT hospital_name, COUNT(*) cnt FROM submissions GROUP BY hospital_name ORDER BY cnt DESC")
        centers = cur.fetchall()
    return render_template('stats.html', total=total, centers=centers)

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
