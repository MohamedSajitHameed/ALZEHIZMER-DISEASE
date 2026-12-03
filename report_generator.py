from fpdf import FPDF
import os
import datetime

class PDF(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=15)
        self.margin_left = 15
        self.margin_right = 15

    def header(self):
        # Draw border frame
        self.set_draw_color(0, 51, 102)  # Dark Blue
        self.set_line_width(1)
        self.rect(5, 5, 200, 287)  # Outer frame

        # Hospital Name
        self.set_font("Arial", "B", 18)
        self.set_text_color(0, 51, 102)
        self.cell(0, 10, "Ctrl Alt Elite HOSPITAL", ln=True, align="C")

        # Hospital Contact
        self.set_font("Arial", "", 11)
        self.set_text_color(80, 80, 80)
        self.cell(0, 8, "Contact: 7904253526 | Email: gayathriharikik@gmail.com", ln=True, align="C")
        self.cell(0, 8, "Address: 123 Health Avenue, City, State, ZIP", ln=True, align="C")
        self.ln(4)

        # Horizontal line
        self.set_draw_color(0, 51, 102)
        self.set_line_width(0.6)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

        # Report Title
        self.set_font("Arial", "B", 14)
        self.set_text_color(0, 0, 0)
        self.cell(0, 10, "Alzheimer's Test Report", ln=True, align="C")
        self.ln(5)

    def footer(self):
        self.set_y(-20)
        self.set_font("Arial", "I", 8)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, f'Page {self.page_no()}', align='C')

def generate_pdf(user_name, result_data):
    pdf = PDF()
    pdf.add_page()

    # Patient Information Section
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "Patient Information", ln=True)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, f"Name: {user_name}", ln=True)
    pdf.cell(0, 8, f"Test Date: {result_data['timestamp']}", ln=True)
    pdf.ln(4)

    # Divider line
    pdf.set_draw_color(150, 150, 150)
    pdf.set_line_width(0.3)
    pdf.line(pdf.margin_left, pdf.get_y(), 210 - pdf.margin_right, pdf.get_y())
    pdf.ln(4)

    # Test Summary
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "Test Summary", ln=True)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, f"MMSE Score: {result_data['mmse']}", ln=True)
    pdf.cell(0, 8, f"CDR: {result_data['cdr']}", ln=True)
    pdf.cell(0, 8, f"nWBV: {result_data['nwbv']}", ln=True)
    pdf.cell(0, 8, f"Age: {result_data['age']}", ln=True)
    pdf.cell(0, 8, f"Education (Years): {result_data['education']}", ln=True)
    pdf.ln(4)

    # Prediction Result (Colored)
    pdf.set_font("Arial", "B", 12)
    _res_text = str(result_data.get('result', '')).lower()
    if ("no" in _res_text) or ("non" in _res_text):
        pdf.set_text_color(0, 102, 0)  # Green
    else:
        pdf.set_text_color(204, 0, 0)  # Red
    pdf.cell(0, 10, f"Prediction Result: {result_data['result']}", ln=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(4)
    # About the Test
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "About the Test", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.multi_cell(0, 8,
        "This Alzheimer's screening combines clinical and cognitive indicators:\n"
        "- MMSE: Mini-Mental State Examination, measures cognitive function.\n"
        "- CDR: Clinical Dementia Rating, gauges dementia severity.\n"
        "- nWBV: Normalized Whole Brain Volume, measures brain atrophy.\n"
        "- Age & Education: Help assess cognitive reserve and risk factors.\n\n"
        "An AI model processes these values to provide a likelihood of Alzheimer's presence."
    )

    # Personalized Care & Prevention
    pdf.ln(6)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "Personalized Care & Prevention", ln=True)
    pdf.set_font("Arial", "", 11)

    result_text = str(result_data.get('result', '')).lower()
    is_non_alz = ("non" in result_text) or ("no" in result_text)

    if is_non_alz:
        pdf.multi_cell(0, 8,
            "Based on your results, Alzheimer's is not indicated. To maintain brain health and reduce future risk, consider:\n"
            "- Stay mentally active: puzzles, reading, learning new skills.\n"
            "- Regular physical activity: at least 150 minutes/week of moderate exercise.\n"
            "- Heart-healthy diet: Mediterranean or DASH diet; manage blood pressure, sugars, and cholesterol.\n"
            "- Consistent sleep: 7-9 hours/night and good sleep hygiene.\n"
            "- Social engagement: maintain strong social connections and activities.\n"
            "- Avoid smoking and limit alcohol consumption.\n"
            "- Routine check-ups: monitor hearing, vision, thyroid, B12, depression, and vascular risks.\n\n"
            "If you notice new memory concerns or functional changes, consult a healthcare professional for evaluation."
        )
    else:
        pdf.multi_cell(0, 8,
            "Your results indicate features consistent with Alzheimer's. Recommended next steps and care tips:\n"
            "- Medical follow-up: consult a neurologist/psychiatrist for comprehensive assessment and management plan.\n"
            "- Medications and management: discuss FDA-approved symptomatic treatments and management of comorbidities.\n"
            "- Cognitive stimulation: structured routines, memory aids (calendars, labels), and meaningful activities.\n"
            "- Safety planning: review home safety, fall prevention, driving evaluation, and medication organization.\n"
            "- Caregiver support: involve family/caregivers; consider support groups, respite care, and advance care planning.\n"
            "- Lifestyle optimization: balanced diet, regular light-to-moderate exercise as tolerated, and adequate sleep.\n"
            "- Legal/financial planning: discuss power of attorney, healthcare proxy, and future care preferences early.\n\n"
            "Urgent symptoms (sudden confusion, severe agitation, new neurological deficits) warrant immediate medical attention."
        )

    # Disclaimer
    pdf.ln(4)
    pdf.set_font("Arial", "I", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.multi_cell(0, 7,
        "Note: This report is for informational purposes and should not replace clinical judgment. "
        "Please follow up with your healthcare provider for personalized medical advice."
    )
    pdf.set_text_color(0, 0, 0)

    # Signature Section
    pdf.ln(12)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, "Doctor/Technician Signature: __________________________", ln=True)
    pdf.cell(0, 8, "Authorized by: ______________________________________", ln=True)

    # Save PDF
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    filename = f"static/report_{timestamp}.pdf"
    os.makedirs("static", exist_ok=True)
    pdf.output(filename)

    return filename


def generate_pdf_accident(user_name, data):
    pdf = PDF()
    pdf.add_page()

    # Patient Information
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "Client Information", ln=True)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, f"Name: {user_name}", ln=True)
    pdf.cell(0, 8, f"Assessment Date: {data['timestamp']}", ln=True)
    pdf.ln(4)

    # Divider
    pdf.set_draw_color(150, 150, 150)
    pdf.set_line_width(0.3)
    pdf.line(pdf.margin_left, pdf.get_y(), 210 - pdf.margin_right, pdf.get_y())
    pdf.ln(4)

    # Summary
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "Accident Risk Summary", ln=True)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, f"Speeding: {data['speeding']}", ln=True)
    pdf.cell(0, 8, f"Drowsy: {data['drowsy']}", ln=True)
    pdf.cell(0, 8, f"Alcohol: {data['alcohol']}", ln=True)
    pdf.cell(0, 8, f"Distraction: {data['distraction']}", ln=True)
    pdf.cell(0, 8, f"Age: {data['age']}", ln=True)
    pdf.cell(0, 8, f"Experience: {data['experience']} years", ln=True)
    pdf.ln(4)

    # Prediction Result
    pdf.set_font("Arial", "B", 12)
    _res = str(data.get('result', '')).lower()
    if ("low" in _res):
        pdf.set_text_color(0, 102, 0)
    else:
        pdf.set_text_color(204, 0, 0)
    pdf.cell(0, 10, f"Prediction Result: {data['result']}", ln=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(4)

    # About
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "About This Assessment", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.multi_cell(0, 8,
        "This assessment evaluates key behavioral and demographic factors related to road accident risk.\n"
        "Inputs include speeding, drowsiness, alcohol influence, distraction, age, and experience.\n"
        "An AI model processes these values to estimate risk level."
    )

    # Tips
    pdf.ln(6)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "Prevention and Safety Tips", ln=True)
    pdf.set_font("Arial", "", 11)
    if ("low" in _res):
        pdf.multi_cell(0, 8,
            "Your risk is low. Maintain safe driving habits: \n"
            "- Obey speed limits and road signs.\n"
            "- Avoid driving when drowsy or after alcohol use.\n"
            "- Minimize distractions: keep phones and devices away.\n"
            "- Regular breaks on long trips and routine vehicle maintenance.\n"
            "- Continue defensive driving practices."
        )
    else:
        pdf.multi_cell(0, 8,
            "Your risk is elevated. Recommended actions: \n"
            "- Do not drive under the influence of alcohol or sedatives.\n"
            "- Address sleepiness: rest before driving and take breaks.\n"
            "- Reduce distractions: use hands free only when safe; avoid texting.\n"
            "- Consider a defensive driving course and review speed discipline.\n"
            "- If issues persist, seek professional evaluation for sleep or attention disorders."
        )

    # Disclaimer and Signature
    pdf.ln(4)
    pdf.set_font("Arial", "I", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.multi_cell(0, 7, "Note: This report is informational and does not replace professional driving evaluation.")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(10)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, "Reviewer Signature: __________________________", ln=True)

    # Save
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    filename = f"static/accident_report_{timestamp}.pdf"
    os.makedirs("static", exist_ok=True)
    pdf.output(filename)
    return filename


def generate_pdf_coma(user_name, data):
    pdf = PDF()
    pdf.add_page()

    # Patient Information
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "Patient Information", ln=True)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, f"Name: {user_name}", ln=True)
    pdf.cell(0, 8, f"Assessment Date: {data['timestamp']}", ln=True)
    pdf.ln(4)

    # Divider
    pdf.set_draw_color(150, 150, 150)
    pdf.set_line_width(0.3)
    pdf.line(pdf.margin_left, pdf.get_y(), 210 - pdf.margin_right, pdf.get_y())
    pdf.ln(4)

    # Summary
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "Coma Severity Summary", ln=True)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, f"GCS Eye: {data['gcs_eye']}", ln=True)
    pdf.cell(0, 8, f"GCS Verbal: {data['gcs_verbal']}", ln=True)
    pdf.cell(0, 8, f"GCS Motor: {data['gcs_motor']}", ln=True)
    pdf.cell(0, 8, f"Pupillary Reflex Present: {data['pupils']}", ln=True)
    pdf.cell(0, 8, f"Age: {data['age']}", ln=True)
    pdf.ln(4)

    # Prediction Result
    pdf.set_font("Arial", "B", 12)
    _res = str(data.get('result', '')).lower()
    if ("low" in _res):
        pdf.set_text_color(0, 102, 0)
    else:
        pdf.set_text_color(204, 0, 0)
    pdf.cell(0, 10, f"Prediction Result: {data['result']}", ln=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(4)

    # About
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "About This Assessment", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.multi_cell(0, 8,
        "This assessment considers Glasgow Coma Scale components and pupillary response, along with age,\n"
        "to estimate risk of severe outcomes. An AI model provides a risk indication based on input values."
    )

    # Tips
    pdf.ln(6)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "Care and Monitoring Tips", ln=True)
    pdf.set_font("Arial", "", 11)
    if ("low" in _res):
        pdf.multi_cell(0, 8,
            "Lower risk indication. Suggested actions: \n"
            "- Continue monitoring GCS regularly and watch for any worsening signs.\n"
            "- Ensure airway, breathing, and circulation are stable.\n"
            "- Follow medical advice and attend follow up appointments.\n"
            "- Maintain adequate hydration and nutrition as advised."
        )
    else:
        pdf.multi_cell(0, 8,
            "Higher risk indication. Suggested actions: \n"
            "- Seek immediate medical care and close monitoring in an appropriate setting.\n"
            "- Maintain airway and consider escalation per clinical protocols.\n"
            "- Monitor pupils, vital signs, and GCS frequently.\n"
            "- Engage caregivers and plan for supportive care and safety."
        )

    # Disclaimer and Signature
    pdf.ln(4)
    pdf.set_font("Arial", "I", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.multi_cell(0, 7, "Note: This report is informational and must be interpreted by qualified clinicians.")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(10)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, "Clinician Signature: __________________________", ln=True)

    # Save
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    filename = f"static/coma_report_{timestamp}.pdf"
    os.makedirs("static", exist_ok=True)
    pdf.output(filename)
    return filename
