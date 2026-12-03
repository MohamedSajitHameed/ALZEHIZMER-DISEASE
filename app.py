from flask import Flask, render_template, request, redirect, session, jsonify
import pandas as pd
import os
import datetime
import joblib
from report_generator import generate_pdf, generate_pdf_accident, generate_pdf_coma

app = Flask(__name__)
app.secret_key = 'secret_key'
USER_CSV = 'data/users.csv'
RESULTS_CSV = 'data/results.csv'
ACCIDENT_RESULTS_CSV = 'data/accident_results.csv'
COMA_RESULTS_CSV = 'data/coma_results.csv'
MODEL_PATH = 'model/alzheimer_model.joblib'  # ✅ updated to .joblib
ACCIDENT_MODEL_PATH = 'model/accident_model.joblib'
COMA_MODEL_PATH = 'model/coma_model.joblib'

# Ensure folders exist
os.makedirs('data', exist_ok=True)
os.makedirs('model', exist_ok=True)
os.makedirs('static', exist_ok=True)

# Ensure CSVs exist
if not os.path.exists(USER_CSV):
    pd.DataFrame(columns=['user_id', 'name', 'email', 'password']).to_csv(USER_CSV, index=False)

if not os.path.exists(RESULTS_CSV):
    pd.DataFrame(columns=['user_id', 'MMSE', 'CDR', 'nWBV', 'Age', 'Education', 'Prediction', 'Timestamp']).to_csv(RESULTS_CSV, index=False)
if not os.path.exists(ACCIDENT_RESULTS_CSV):
    pd.DataFrame(columns=['user_id', 'speeding', 'drowsy', 'alcohol', 'distraction', 'age', 'experience', 'Prediction', 'Timestamp']).to_csv(ACCIDENT_RESULTS_CSV, index=False)
if not os.path.exists(COMA_RESULTS_CSV):
    pd.DataFrame(columns=['user_id', 'gcs_eye', 'gcs_verbal', 'gcs_motor', 'pupils', 'age', 'Prediction', 'Timestamp']).to_csv(COMA_RESULTS_CSV, index=False)

# Load model
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError("🚫 Model not found! Please run `train_model.py` to generate it.")
if not os.path.exists(ACCIDENT_MODEL_PATH) or not os.path.exists(COMA_MODEL_PATH):
    # We will allow app to run Alzheimer-only if others are missing, but warn in console
    pass

model = joblib.load(MODEL_PATH)  # ✅ consistent with train_model.py
accident_model = joblib.load(ACCIDENT_MODEL_PATH) if os.path.exists(ACCIDENT_MODEL_PATH) else None
coma_model = joblib.load(COMA_MODEL_PATH) if os.path.exists(COMA_MODEL_PATH) else None

@app.route('/')
def index():
    return render_template('index.html')  # Shows index page

@app.route('/home')
def home():
    return render_template('home.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        df = pd.read_csv(USER_CSV)
        if email.lower() in df['email'].str.lower().values:
            return "Email already registered."

        user_id = len(df) + 1
        df.loc[len(df)] = [user_id, name, email, password]
        df.to_csv(USER_CSV, index=False)
        return redirect('/login')

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        df = pd.read_csv(USER_CSV)
        user = df[(df['email'].str.lower() == email.lower()) & (df['password'] == password)]

        if not user.empty:
            session['user_id'] = int(user.iloc[0]['user_id'])
            session['name'] = user.iloc[0]['name']
            return redirect('/home')
        else:
            return "Invalid credentials"

    return render_template('login.html')

@app.route('/test', methods=['GET', 'POST'])
def test():
    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':
        try:
            required_qs = [f'q{i}' for i in range(1, 11)]
            for q in required_qs:
                if not request.form.get(q):
                    return f"Please answer all questions. Missing: {q}"

            today = datetime.datetime.now()
            day = today.strftime('%d')
            month = today.strftime('%B').lower()
            slash = today.strftime('%d/%m')
            dash = today.strftime('%d-%m')
            rev = today.strftime('%B %d').lower()
            q1_answers = {f"{month} {day}", f"{day} {month}", slash, dash, rev}
            q8_answer = str(today.year)

            correct_answers = {
                'q1': list(q1_answers),
                'q2': ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'],
                'q3': ['chennai', 'mumbai', 'delhi', 'bangalore'],
                'q4': ['apple table penny', 'apple, table, penny'],
                'q5': ['dlrow'],
                'q6': ['apple table penny', 'apple, table, penny'],
                'q7': ['93'],
                'q8': [q8_answer],
                'q9': ['summer', 'winter', 'spring', 'rainy'],
                'q10': ['   ', 'watch pen', 'pen and watch']
            }

            mmse_score = 0
            for q, valid in correct_answers.items():
                ans = request.form.get(q, '').strip().lower()
                if any(v in ans for v in valid):
                    mmse_score += 3
            mmse_score = min(mmse_score, 30)

            cdr = float(request.form['cdr'])
            nwbv = float(request.form['nwbv'])
            age = int(request.form['age'])
            education = int(request.form['education'])

            if not (0 <= mmse_score <= 30 and 0 <= cdr <= 3 and 0.5 <= nwbv <= 0.9 and 0 <= age <= 120 and 0 <= education <= 30):
                return "Invalid input ranges."

            input_data = [[mmse_score, cdr, nwbv, age, education]]
            prediction = model.predict(input_data)[0]
            result = 'Alzheimer' if prediction == 1 else 'No Alzheimer'
            timestamp = today.strftime('%Y-%m-%d %H:%M:%S')

            try:
                df = pd.read_csv(RESULTS_CSV)
            except pd.errors.EmptyDataError:
                df = pd.DataFrame(columns=['user_id', 'MMSE', 'CDR', 'nWBV', 'Age', 'Education', 'Prediction', 'Timestamp'])

            df.loc[len(df)] = [session['user_id'], mmse_score, cdr, nwbv, age, education, result, timestamp]
            df.to_csv(RESULTS_CSV, index=False)

            session['result_data'] = {
                'mmse': mmse_score,
                'cdr': cdr,
                'nwbv': nwbv,
                'age': age,
                'education': education,
                'result': result,
                'timestamp': timestamp
            }

            return redirect('/result')

        except Exception as e:
            return f"Error during test processing: {e}"

    return render_template('test.html')
@app.route('/view_users')
def view_users():
    try:
        df = pd.read_csv(USER_CSV)
    except pd.errors.EmptyDataError:
        df = pd.DataFrame(columns=['user_id', 'name', 'email', 'password'])
    table_html = df.to_html(classes="table table-bordered table-striped", index=False)
    return render_template('users.html', table_html=table_html)

@app.route('/view_results')
def view_results():
    try:
        df = pd.read_csv(RESULTS_CSV)
    except pd.errors.EmptyDataError:
        df = pd.DataFrame(columns=['user_id', 'MMSE', 'CDR', 'nWBV', 'Age', 'Education', 'Prediction', 'Timestamp'])
    table_html = df.to_html(classes="table table-bordered table-striped", index=False)
    return render_template('results.html', table_html=table_html)

@app.route('/result')
def result():
    if 'result_data' not in session:
        return redirect('/test')
    return render_template('result.html', data=session['result_data'])
# ============================
# Accident Module
# ============================
@app.route('/accident_test', methods=['GET', 'POST'])
def accident_test():
    if 'user_id' not in session:
        return redirect('/login')
    if request.method == 'POST':
        try:
            if accident_model is None:
                return "Accident model not available. Please run train_model.py."
            speeding = int(request.form['speeding'])
            drowsy = int(request.form['drowsy'])
            alcohol = int(request.form['alcohol'])
            distraction = int(request.form['distraction'])
            age = int(request.form['age'])
            experience = int(request.form['experience'])

            if not (0 <= speeding <= 1 and 0 <= drowsy <= 1 and 0 <= alcohol <= 1 and 0 <= distraction <= 1):
                return "Binary fields must be 0 or 1."
            if not (16 <= age <= 100 and 0 <= experience <= 60):
                return "Out of valid range."

            X = [[speeding, drowsy, alcohol, distraction, age, experience]]
            pred = accident_model.predict(X)[0]
            result = 'High Accident Risk' if pred == 1 else 'Low Accident Risk'
            timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            try:
                df = pd.read_csv(ACCIDENT_RESULTS_CSV)
            except pd.errors.EmptyDataError:
                df = pd.DataFrame(columns=['user_id', 'speeding', 'drowsy', 'alcohol', 'distraction', 'age', 'experience', 'Prediction', 'Timestamp'])

            df.loc[len(df)] = [session['user_id'], speeding, drowsy, alcohol, distraction, age, experience, result, timestamp]
            df.to_csv(ACCIDENT_RESULTS_CSV, index=False)

            session['accident_result'] = {
                'speeding': speeding,
                'drowsy': drowsy,
                'alcohol': alcohol,
                'distraction': distraction,
                'age': age,
                'experience': experience,
                'result': result,
                'timestamp': timestamp
            }
            return redirect('/accident_result')
        except Exception as e:
            return f"Error during accident test processing: {e}"
    return render_template('accident_test.html')

@app.route('/accident_result')
def accident_result():
    if 'accident_result' not in session:
        return redirect('/accident_test')
    return render_template('accident_result.html', data=session['accident_result'])

@app.route('/accident_download_report')
def accident_download_report():
    if 'accident_result' in session and 'name' in session:
        filename = generate_pdf_accident(session['name'], session['accident_result'])
        return redirect(f'/{filename}')
    return redirect('/accident_test')

# ============================
# Coma Module
# ============================
@app.route('/coma_test', methods=['GET', 'POST'])
def coma_test():
    if 'user_id' not in session:
        return redirect('/login')
    if request.method == 'POST':
        try:
            if coma_model is None:
                return "Coma model not available. Please run train_model.py."
            gcs_eye = int(request.form['gcs_eye'])
            gcs_verbal = int(request.form['gcs_verbal'])
            gcs_motor = int(request.form['gcs_motor'])
            pupils = int(request.form['pupils'])
            age = int(request.form['age'])

            if not (1 <= gcs_eye <= 4 and 1 <= gcs_verbal <= 5 and 1 <= gcs_motor <= 6 and 0 <= pupils <= 1 and 0 <= age <= 120):
                return "Out of valid range."

            X = [[gcs_eye, gcs_verbal, gcs_motor, pupils, age]]
            pred = coma_model.predict(X)[0]
            result = 'High Coma Severity Risk' if pred == 1 else 'Low Coma Severity Risk'
            timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            try:
                df = pd.read_csv(COMA_RESULTS_CSV)
            except pd.errors.EmptyDataError:
                df = pd.DataFrame(columns=['user_id', 'gcs_eye', 'gcs_verbal', 'gcs_motor', 'pupils', 'age', 'Prediction', 'Timestamp'])

            df.loc[len(df)] = [session['user_id'], gcs_eye, gcs_verbal, gcs_motor, pupils, age, result, timestamp]
            df.to_csv(COMA_RESULTS_CSV, index=False)

            session['coma_result'] = {
                'gcs_eye': gcs_eye,
                'gcs_verbal': gcs_verbal,
                'gcs_motor': gcs_motor,
                'pupils': pupils,
                'age': age,
                'result': result,
                'timestamp': timestamp
            }
            return redirect('/coma_result')
        except Exception as e:
            return f"Error during coma assessment processing: {e}"
    return render_template('coma_test.html')

@app.route('/coma_result')
def coma_result():
    if 'coma_result' not in session:
        return redirect('/coma_test')
    return render_template('coma_result.html', data=session['coma_result'])

@app.route('/coma_download_report')
def coma_download_report():
    if 'coma_result' in session and 'name' in session:
        filename = generate_pdf_coma(session['name'], session['coma_result'])
        return redirect(f'/{filename}')
    return redirect('/coma_test')

@app.route('/download_report')
def download_report():
    if 'result_data' in session and 'name' in session:
        filename = generate_pdf(session['name'], session['result_data'])
        return redirect(f'/{filename}')
    return redirect('/test')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

import re

import re

@app.route('/chat', methods=['POST'])
def chat():
    import re
    data = request.get_json()
    message = data.get("message", "").lower().strip()
    words = set(re.findall(r'\b\w+\b', message))

    response = "🤖 I'm EduBot! You can ask me about MMSE, CDR, nWBV, education, age, reports, or how the test works."

    if any(word in words for word in {"hi", "hello", "hey"}):
        response = "👋 Hello! How can I assist you today?"
    elif "mmse" in words:
        response = "🧠 MMSE (Mini-Mental State Examination) checks orientation, memory, and recall abilities."
    elif "cdr" in words:
        response = "📊 CDR (Clinical Dementia Rating) is used to assess the severity of cognitive impairment."
    elif "nwbv" in words or {"normalized", "brain", "volume"}.intersection(words):
        response = "🧬 nWBV (Normalized Whole Brain Volume) is a brain volume metric used in Alzheimer’s diagnosis."
    elif "education" in words:
        response = "📚 Education (in years) contributes to cognitive reserve and is considered in diagnosis."
    elif "age" in words:
        response = "👴 Age is one of the most important risk factors for Alzheimer’s."
    elif "risk" in words:
        response = "⚠️ Risk factors include age, genetics, lifestyle, and cognitive decline."
    elif "symptoms" in words or "signs" in words:
        response = "🧩 Symptoms include memory loss, confusion, trouble speaking, and personality changes."
    elif "prevent" in words or "prevention" in words:
        response = "🥗 Healthy diet, exercise, mental stimulation, and regular checkups may help reduce risk."
    elif "cure" in words:
        response = "💊 There is no cure, but early diagnosis helps manage symptoms more effectively."
    elif "model" in words:
        response = "🤖 Our model uses machine learning to analyze MMSE, CDR, nWBV, age & education to predict Alzheimer’s likelihood."
    elif "how" in words and "work" in words:
        response = "💡 The system evaluates your inputs and uses an AI model to predict Alzheimer’s risk level."
    elif {"start", "begin", "take", "test"}.intersection(words):
        response = "🧪 You can start the test by clicking the 'Start the Test' button on the home page."
    elif {"result", "score", "prediction"}.intersection(words):
        response = "📊 After completing the test, you’ll get a prediction result and detailed metrics."
    elif {"pdf", "report", "download"}.intersection(words):
        response = "📄 You can download your report as a PDF after the test from the result page."
    elif {"faq", "help", "questions", "support"}.intersection(words):
        response = "❓ I'm here to help! You can ask about any metric, test process, or diagnosis support."
    elif {"bye", "exit", "goodbye"}.intersection(words):
        response = "👋 Take care! EduBot is here whenever you need help again."
    elif "who" in words and "you" in words:
        response = "🤖 I'm EduBot, your smart assistant built to help you understand Alzheimer screening better."

    return jsonify(response=response)





if __name__ == '__main__':
    app.run(debug=True)
