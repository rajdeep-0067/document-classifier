import os
import json
import random
import docx
from PIL import Image, ImageDraw
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

CLASSES = [
    "Invoice",
    "Receipt",
    "Resume",
    "Legal Document",
    "Research Paper",
    "Medical Record",
    "Bank Statement",
    "Other"
]

# Vocabulary lists for synthetic generation
COMPANIES = ["Acme Corp", "Globex Solutions", "Initech LLC", "Umbrella Corp", "Stark Industries", "Hooli Inc", "Wayne Enterprises", "Cyberdyne Systems", "Massive Dynamic", "Aperture Science"]
ITEMS = ["Cloud Infrastructure Hosting", "Software Development Consulting", "Enterprise Software Licensing", "Data Analytics Setup", "UI/UX Design Services", "Project Management Consulting", "Network Security Audit", "Database Administration", "Staff Augmentation Services", "Technical Support Agreement"]
PEOPLE = ["John Doe", "Jane Smith", "Alice Johnson", "Bob Brown", "Charlie Green", "David White", "Emma Black", "Frank Grey", "Grace Silver", "Henry Gold"]
UNIVERSITIES = ["Harvard University", "Stanford University", "MIT", "University of California, Berkeley", "Oxford University", "Cambridge University", "Carnegie Mellon", "Caltech"]
JOURNALS = ["IEEE Transactions on Software Engineering", "Journal of Machine Learning Research", "ACM Computing Surveys", "Nature Machine Intelligence", "Science Robotics", "Neural Computation"]
SYMPTOMS = ["fever", "cough", "shortness of breath", "fatigue", "muscle aches", "headache", "loss of taste", "sore throat", "congestion", "nausea"]
DIAGNOSES = ["Acute Bronchitis", "Essential Hypertension", "Type 2 Diabetes Mellitus", "Gastroesophageal Reflux Disease", "Hyperlipidemia", "Vitamin D Deficiency", "Migraine Disorder", "Allergic Rhinitis"]
DRUGS = ["Lisinopril 10mg", "Metformin 500mg", "Atorvastatin 20mg", "Levothyroxine 50mcg", "Amlodipine 5mg", "Albuterol HFA", "Gabapentin 300mg", "Omeprazole 20mg"]
LAWS = ["Delaware General Corporation Law", "California Civil Code", "New York Uniform Commercial Code", "GDPR Compliance Act", "Federal Arbitration Act"]
MERCHANTS = ["Target Store #283", "Walmart Supercenter", "Starbucks Coffee", "Shell Oil Gas Station", "Costco Wholesale", "McDonald's Restaurant", "Home Depot", "Amazon Retail"]


def generate_invoice_text(idx):
    invoice_num = f"INV-2026-{idx:04d}"
    company = random.choice(COMPANIES)
    client = random.choice(COMPANIES)
    while client == company:
        client = random.choice(COMPANIES)
    
    item1 = random.choice(ITEMS)
    item2 = random.choice(ITEMS)
    while item2 == item1:
        item2 = random.choice(ITEMS)
        
    rate1 = random.randint(100, 250)
    qty1 = random.randint(5, 40)
    rate2 = random.randint(75, 180)
    qty2 = random.randint(10, 50)
    
    subtotal = (rate1 * qty1) + (rate2 * qty2)
    tax = round(subtotal * 0.08, 2)
    total = subtotal + tax
    
    text = f"""
    {company}
    100 Business Parkway, Suite 500
    Silicon Valley, CA 94025
    contact@{company.lower().replace(' ', '')}.com
    
    INVOICE
    
    Invoice Date: June 23, 2026
    Invoice Number: {invoice_num}
    Payment Due Date: July 23, 2026
    
    BILL TO:
    {client}
    Attn: Accounts Payable
    456 Client Boulevard
    New York, NY 10001
    
    DESCRIPTION                          QTY    RATE/UNIT    AMOUNT
    1. {item1}                          {qty1}      ${rate1}.00      ${rate1*qty1}.00
    2. {item2}                          {qty2}      ${rate2}.00      ${rate2*qty2}.00
    
    ------------------------------------------------------------------
    SUBTOTAL:                                                 ${subtotal}.00
    TAX (8.0%):                                               ${tax:.2f}
    TOTAL AMOUNT DUE:                                         ${total:.2f}
    ------------------------------------------------------------------
    
    Payment Instructions:
    Please send bank wire transfers to:
    Bank of America
    Routing Number: 121000248
    Account Number: 987654321
    
    Thank you for your business!
    """
    return text


def generate_receipt_text(idx):
    merchant = random.choice(MERCHANTS)
    cashier = random.choice(PEOPLE)
    item1 = "Organic Whole Milk"
    item2 = "Whole Wheat Sourdough"
    item3 = "Premium Dark Roast Coffee"
    item4 = "Fresh Avocado Bag"
    
    price1 = random.randint(3, 6) + 0.99
    price2 = random.randint(2, 5) + 0.49
    price3 = random.randint(8, 14) + 0.99
    price4 = random.randint(4, 8) + 0.49
    
    subtotal = price1 + price2 + price3 + price4
    tax = round(subtotal * 0.06, 2)
    total = subtotal + tax
    cash_paid = math_ceil(total)
    change = cash_paid - total
    
    text = f"""
    {merchant.upper()}
    Store Location: {idx + 100} Mall Drive
    Phone: (555) 019-2831
    
    RECEIPT
    
    Date: 23-Jun-2026  Time: {random.randint(9, 21)}:{random.randint(10, 59):02d}
    Register: #0{random.randint(1, 9)}  Cashier: {cashier}
    
    ITEMS:
    1. {item1:<25} ${price1:.2f}  F
    2. {item2:<25} ${price2:.2f}  F
    3. {item3:<25} ${price3:.2f}  N
    4. {item4:<25} ${price4:.2f}  F
    
    ---------------------------------------------
    SUBTOTAL                               ${subtotal:.2f}
    TAX (6%)                               ${tax:.2f}
    TOTAL                                  ${total:.2f}
    ---------------------------------------------
    CASH PAID                              ${cash_paid:.2f}
    CHANGE DUE                             ${change:.2f}
    
    ITEMS SOLD: 4
    
    TC# {random.randint(1000, 9999)} {random.randint(1000, 9999)} {random.randint(1000, 9999)}
    
    THANK YOU FOR SHOPPING AT {merchant.upper()}!
    PLEASE VISIT US AGAIN.
    """
    return text


def math_ceil(val):
    return int(val) + 1


def generate_resume_text(idx):
    person = random.choice(PEOPLE)
    job_title = random.choice(["Senior Software Engineer", "Full Stack Developer", "Data Scientist", "DevOps Engineer", "Product Manager", "Machine Learning Engineer"])
    uni = random.choice(UNIVERSITIES)
    comp1 = random.choice(COMPANIES)
    comp2 = random.choice(COMPANIES)
    while comp2 == comp1:
        comp2 = random.choice(COMPANIES)
        
    skills = ["Python", "Java", "C++", "SQL", "JavaScript", "React", "Docker", "Kubernetes", "AWS", "Git", "Machine Learning", "FastAPI"]
    selected_skills = random.sample(skills, 6)
    
    text = f"""
    {person}
    123 Professional Avenue, San Francisco, CA 94107
    phone: (555) 302-9102 | email: {person.lower().replace(' ', '')}@gmail.com
    
    SUMMARY
    Highly motivated and results-driven {job_title} with over {random.randint(3, 12)} years of experience designing, building, and deploying scalable software applications. Strong background in software engineering, system architecture, and team leadership.
    
    PROFESSIONAL EXPERIENCE
    
    {comp1} - San Francisco, CA
    Lead Developer | Jan 2022 - Present
    - Designed and implemented a scalable microservices architecture using Python, FastAPI and Kubernetes, reducing latency by 35%.
    - Led a team of 6 engineers to deliver critical backend systems, ensuring high availability and code quality.
    - Optimized database queries and index schemas, improving application throughput by 40%.
    
    {comp2} - Seattle, WA
    Software Engineer II | Aug 2018 - Dec 2021
    - Developed and maintained RESTful APIs and frontend interfaces, servicing over 100,000 active daily users.
    - Implemented automated CI/CD pipelines using GitHub Actions, decreasing release cycle times by 50%.
    - Collaborated with product owners to deliver key product features on time and under budget.
    
    EDUCATION
    {uni}
    Bachelor of Science in Computer Science | GPA: {random.uniform(3.5, 4.0):.2f}
    Graduated: May 2018
    
    SKILLS
    Languages: {", ".join(selected_skills[:3])}
    Technologies & Frameworks: {", ".join(selected_skills[3:])}
    """
    return text


def generate_legal_text(idx):
    party_a = random.choice(COMPANIES)
    party_b = random.choice(COMPANIES)
    while party_b == party_a:
        party_b = random.choice(COMPANIES)
        
    law = random.choice(LAWS)
    
    text = f"""
    MUTUAL NON-DISCLOSURE AGREEMENT
    
    This Mutual Non-Disclosure Agreement ("Agreement") is entered into as of June 23, 2026 ("Effective Date"), by and between:
    
    {party_a}, a corporation organized under the laws of Delaware ("Party A"), and
    {party_b}, a corporation organized under the laws of California ("Party B").
    
    WHEREAS, the Parties wish to evaluate a potential business relationship or transaction (the "Purpose"), and in connection therewith, may disclose confidential information to each other.
    
    NOW, THEREFORE, the Parties agree as follows:
    
    1. Definition of Confidential Information. "Confidential Information" means any proprietary information disclosed by either party (the "Disclosing Party") to the other party (the "Receiving Party") that is marked as confidential or should reasonably be understood to be confidential given the nature of the information.
    
    2. Obligation of Confidentiality. The Receiving Party agrees:
       (a) to hold the Disclosing Party's Confidential Information in strict confidence;
       (b) to use the Confidential Information solely for the Purpose;
       (c) not to disclose such Confidential Information to any third party except to its employees, advisors, or representatives who have a need to know.
    
    3. Exclusions. Confidential Information does not include information that:
       (a) is or becomes publicly available through no breach of this Agreement;
       (b) was already in the possession of the Receiving Party prior to disclosure;
       (c) is independently developed by the Receiving Party without reference to the Confidential Information.
    
    4. Term. This Agreement shall remain in effect for a term of {random.randint(2, 5)} years from the Effective Date, after which the Receiving Party's obligations under this Agreement shall expire.
    
    5. Governing Law. This Agreement shall be governed by, and construed in accordance with, the laws of the State of {law.split(' ')[0]}.
    
    IN WITNESS WHEREOF, the Parties have executed this Mutual Non-Disclosure Agreement as of the Effective Date.
    
    For {party_a}:
    By: ___________________________
    Name: Johnathan Stark, CEO
    
    For {party_b}:
    By: ___________________________
    Name: Richard Henderson, President
    """
    return text


def generate_research_text(idx):
    author1 = random.choice(PEOPLE)
    author2 = random.choice(PEOPLE)
    while author2 == author1:
        author2 = random.choice(PEOPLE)
        
    uni1 = random.choice(UNIVERSITIES)
    uni2 = random.choice(UNIVERSITIES)
    journal = random.choice(JOURNALS)
    
    keywords = ["Neural Networks", "Deep Learning", "Transformer Models", "Generative AI", "Optimization Algorithms", "Supervised Learning", "Reinforcement Learning"]
    selected_kws = random.sample(keywords, 3)
    
    title = f"Optimizing {selected_kws[0]} for Large-Scale Text Classification"
    if idx % 2 == 0:
        title = f"A Novel Approach to {selected_kws[0]} using {selected_kws[1]}"
        
    text = f"""
    {title}
    
    {author1}
    Department of Computer Science
    {uni1}
    
    {author2}
    School of Information
    {uni2}
    
    ABSTRACT
    This paper presents a novel methodology for optimizing {selected_kws[0]} and {selected_kws[1]} specifically tailored for complex text categorization tasks. Traditional models often suffer from scaling limitations and high computational costs when dealing with high-dimensional feature spaces. We introduce a new gradient optimization algorithm that significantly accelerates training times while maintaining state-of-the-art accuracy. Our experimental results on three standard benchmarks demonstrate speedups of up to 40% compared to standard SGD and Adam optimizers.
    
    Keywords: {", ".join(selected_kws)}, {journal.split(' ')[0]}
    
    1. INTRODUCTION
    In recent years, the exponential growth of digital documents has created a critical demand for automated classification systems. Various domains, such as legal, medical, and financial, require highly precise classification models to handle high volumes of data. Early approaches relied heavily on manual rule-based heuristics and term-frequency models. The advent of modern {selected_kws[0]} has revolutionized this field, enabling models to capture semantic representations and contextual information.
    
    2. METHODOLOGY
    Our proposed model architecture is built upon the foundational concepts of {selected_kws[2]}. Given an input text document, we vectorize the tokens using a multi-scale embedding layer. We then apply our novel objective function, defined as:
    
        L(theta) = E_{{x, y}} [ log P(y | x; theta) ] - lambda * ||theta||^2
        
    This regularized log-likelihood objective ensures that the neural network weights do not overfit to the training set.
    
    3. EXPERIMENTS & RESULTS
    We evaluated our approach against established baselines. The results are summarized in Table 1, showing that our method outperforms previous architectures in terms of accuracy, precision, and recall.
    
    REFERENCES
    [1] Smith, J. and Doe, A. "Advances in Large-Scale Machine Learning." {journal}, 2024.
    [2] Johnson, R. "Foundations of Neural Classifiers." MIT Press, 2021.
    """
    return text


def generate_medical_text(idx):
    patient = random.choice(PEOPLE)
    physician = random.choice(PEOPLE)
    while physician == patient:
        physician = random.choice(PEOPLE)
        
    symptom1 = random.choice(SYMPTOMS)
    symptom2 = random.choice(SYMPTOMS)
    while symptom2 == symptom1:
        symptom2 = random.choice(SYMPTOMS)
        
    diagnosis = random.choice(DIAGNOSES)
    drug = random.choice(DRUGS)
    
    bp_sys = random.randint(110, 145)
    bp_dia = random.randint(70, 95)
    hr = random.randint(60, 95)
    temp = round(random.uniform(97.5, 101.5), 1)
    
    text = f"""
    METROPOLITAN HOSPITAL MEDICAL CLINIC
    Patient Clinical Summary Record
    
    PATIENT INFORMATION:
    Patient Name: {patient}
    Date of Birth: October 14, 198{random.randint(0, 9)}
    Gender: {"Male" if idx % 2 == 0 else "Female"}
    Medical Record Number (MRN): MRN-{idx:06d}-26
    Date of Visit: June 23, 2026
    
    VITAL SIGNS:
    Blood Pressure: {bp_sys}/{bp_dia} mmHg
    Heart Rate: {hr} bpm
    Temperature: {temp} F
    Weight: {random.randint(130, 210)} lbs
    
    CHIEF COMPLAINT:
    Patient presents with complaints of persistent {symptom1} and mild {symptom2} for the past {random.randint(3, 10)} days.
    
    CLINICAL ASSESSMENT & DIAGNOSIS:
    Upon examination, patient shows mild congestion and inflammation. Chest sounds are clear.
    Primary Diagnosis: {diagnosis}
    Secondary ICD-10 Code: {idx + 400}.9
    
    TREATMENT PLAN & PRESCRIPTION:
    1. Prescribed {drug} - Take 1 tablet daily by mouth.
    2. Patient advised to rest and maintain high fluid intake.
    3. Follow-up in 2 weeks if symptoms do not improve.
    
    Physician Signature: Dr. {physician}, M.D.
    License Number: LIC-9283-0{idx}
    """
    return text


def generate_bank_text(idx):
    person = random.choice(PEOPLE)
    account_num = f"ACT-9827-{idx:04d}"
    routing_num = "021000021"
    
    prev_bal = random.randint(2500, 15000)
    deposits = random.randint(1000, 5000)
    withdrawals = random.randint(800, 4500)
    curr_bal = prev_bal + deposits - withdrawals
    
    text = f"""
    CHASE BANKING GROUP
    Monthly Account Statement
    
    Statement Period: May 15, 2026 - June 15, 2026
    Account Holder: {person}
    Mailing Address: 789 Residential Way, Boston, MA 02116
    Account Number: {account_num}
    Routing Transit Number: {routing_num}
    
    ACCOUNT SUMMARY
    Starting Balance:                       ${prev_bal:.2f}
    Total Electronic Deposits:              ${deposits:.2f}
    Total ATM & Debit Card Withdrawals:     -${withdrawals:.2f}
    Ending Balance:                         ${curr_bal:.2f}
    
    TRANSACTION HISTORY
    Date       Description                        Amount       Balance
    18-May     Payroll Deposit - ACME CORP       +$1500.00     ${prev_bal+1500:.2f}
    22-May     ATM Cash Withdrawal                 -$200.00     ${prev_bal+1300:.2f}
    28-May     Supermarket Retail Purchase          -$85.50     ${prev_bal+1214.50:.2f}
    02-Jun     Online ACH Utility Payment          -$120.00     ${prev_bal+1094.50:.2f}
    10-Jun     Transfer to Checking Account        -$500.00     ${prev_bal+594.50:.2f}
    
    For customer service or billing disputes, call 1-800-CHASE-1.
    Member FDIC. Equal Housing Lender.
    """
    return text


def generate_other_text(idx):
    subjects = [
        "Summer Company Newsletter: Updates from Leadership",
        "Recipe for the Perfect Chocolate Chip Cookies",
        "A Short Story: The Clockmaker's Secret",
        "How to Change a Flat Tire: A Step-by-Step Guide",
        "Travel Blog: A Weekend Exploring the Streets of Tokyo",
        "User Manual: Operating Your New Smart Coffee Maker",
        "Movie Review: The Sci-Fi Masterpiece We've Been Waiting For",
        "Productivity Hacks: How to Better Organize Your Calendar"
    ]
    
    sub = subjects[idx % len(subjects)]
    
    texts = [
        f"""
        Subject: {sub}
        
        Hello Team,
        
        As we approach the middle of the summer, I want to take a moment to reflect on our achievements. Our sales numbers are up by 12% quarter-over-quarter, and we've successfully onboarded three new major enterprise accounts.
        
        In addition, we're planning a company picnic next Friday at Golden Gate Park. Please RSVP by Tuesday so we can get an accurate count for catering.
        
        Keep up the great work!
        
        Best regards,
        Corporate HR Team
        """,
        f"""
        {sub}
        
        Ingredients:
        - 2 1/4 cups all-purpose flour
        - 1/2 tsp baking soda
        - 1 cup unsalted butter, softened
        - 1/2 cup granulated sugar
        - 1 cup packed brown sugar
        - 1 tsp salt
        - 2 tsp vanilla extract
        - 2 large eggs
        - 2 cups semi-sweet chocolate chips
        
        Instructions:
        Preheat oven to 375 degrees F. In a small bowl, whisk together flour and baking soda. In a large bowl, cream together butter, granulated sugar, and brown sugar until smooth. Add eggs one at a time, then stir in vanilla and salt. Gradually blend in the dry ingredients. Fold in the chocolate chips. Drop by rounded spoonfuls onto baking sheets. Bake for 9 to 11 minutes until golden brown.
        """,
        f"""
        {sub}
        
        The town of Blackwood was known for its quiet streets and its ancient clock tower. At the center of it all was Master Barnaby, the clockmaker. For forty years, Barnaby had wound the gears of the city clock, keeping the town in perfect synchrony.
        
        But Barnaby had a secret. In the back of his shop, hidden behind a heavy velvet curtain, stood a clock that did not measure hours or minutes. Its hands moved backwards, and its tick was like a heartbeat.
        """
    ]
    
    return texts[idx % len(texts)].strip()


def generate_synthetic_corpus():
    """Generates 30 synthetic text documents for each of the 8 classes (240 total)."""
    corpus = []
    
    for i in range(30):
        corpus.append({"text": generate_invoice_text(i), "label": "Invoice"})
        corpus.append({"text": generate_receipt_text(i), "label": "Receipt"})
        corpus.append({"text": generate_resume_text(i), "label": "Resume"})
        corpus.append({"text": generate_legal_text(i), "label": "Legal Document"})
        corpus.append({"text": generate_research_text(i), "label": "Research Paper"})
        corpus.append({"text": generate_medical_text(i), "label": "Medical Record"})
        corpus.append({"text": generate_bank_text(i), "label": "Bank Statement"})
        corpus.append({"text": generate_other_text(i), "label": "Other"})
        
    return corpus


def generate_sample_files(output_dir):
    """
    Generates realistic sample files of different formats (PDF, DOCX, PNG)
    for each document class to allow immediate user upload testing.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Invoice PDF
    invoice_pdf_path = os.path.join(output_dir, "sample_invoice.pdf")
    invoice_text = generate_invoice_text(99)
    create_pdf_file(invoice_pdf_path, invoice_text)
    
    # 2. Receipt PNG (for OCR testing)
    receipt_png_path = os.path.join(output_dir, "sample_receipt.png")
    receipt_text = generate_receipt_text(99)
    create_png_file(receipt_png_path, receipt_text)
    
    # 3. Resume DOCX
    resume_docx_path = os.path.join(output_dir, "sample_resume.docx")
    resume_text = generate_resume_text(99)
    create_docx_file(resume_docx_path, resume_text)
    
    # 4. Legal Document PDF
    legal_pdf_path = os.path.join(output_dir, "sample_legal_document.pdf")
    legal_text = generate_legal_text(99)
    create_pdf_file(legal_pdf_path, legal_text)
    
    # 5. Research Paper PDF
    research_pdf_path = os.path.join(output_dir, "sample_research_paper.pdf")
    research_text = generate_research_text(99)
    create_pdf_file(research_pdf_path, research_text)
    
    # 6. Medical Record PDF
    medical_pdf_path = os.path.join(output_dir, "sample_medical_record.pdf")
    medical_text = generate_medical_text(99)
    create_pdf_file(medical_pdf_path, medical_text)
    
    # 7. Bank Statement PDF
    bank_pdf_path = os.path.join(output_dir, "sample_bank_statement.pdf")
    bank_text = generate_bank_text(99)
    create_pdf_file(bank_pdf_path, bank_text)
    
    # 8. Other DOCX
    other_docx_path = os.path.join(output_dir, "sample_other_document.docx")
    other_text = generate_other_text(99)
    create_docx_file(other_docx_path, other_text)


def create_pdf_file(filepath, text):
    """Writes a text to a PDF file using ReportLab."""
    c = canvas.Canvas(filepath, pagesize=letter)
    width, height = letter
    y = height - 50
    c.setFont("Helvetica", 10)
    for line in text.split('\n'):
        # simple clipping or page break
        if y < 50:
            c.showPage()
            y = height - 50
            c.setFont("Helvetica", 10)
        c.drawString(50, y, line)
        y -= 15
    c.save()


def create_docx_file(filepath, text):
    """Writes a text to a DOCX file using python-docx."""
    doc = docx.Document()
    for paragraph in text.split('\n'):
        if paragraph.strip():
            doc.add_paragraph(paragraph.strip())
    doc.save(filepath)


def create_png_file(filepath, text):
    """Draws text on a PNG image using PIL."""
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    # Calculate dimensions
    width = 500
    line_height = 20
    height = len(lines) * line_height + 40
    
    img = Image.new('RGB', (width, height), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    y = 20
    for line in lines:
        draw.text((25, y), line, fill=(0, 0, 0))
        y += line_height
        
    img.save(filepath)


class DatasetManager:
    def __init__(self, data_dir):
        self.data_dir = data_dir
        self.dataset_path = os.path.join(data_dir, "dataset.json")
        self.examples = []
        
    def load_or_create(self):
        """Loads dataset from file, or generates synthetic data if not found."""
        os.makedirs(self.data_dir, exist_ok=True)
        
        if os.path.exists(self.dataset_path):
            try:
                with open(self.dataset_path, "r", encoding='utf-8') as f:
                    self.examples = json.load(f)
            except Exception:
                self.examples = []
                
        if not self.examples:
            self.examples = generate_synthetic_corpus()
            self.save()
            
        return self.examples

    def add_example(self, text, label):
        """Adds a single example to the dataset."""
        if label not in CLASSES:
            raise ValueError(f"Label must be one of {CLASSES}")
            
        self.examples.append({
            "text": text,
            "label": label
        })
        self.save()

    def get_all(self):
        return self.examples

    def save(self):
        """Saves current dataset to disk."""
        os.makedirs(self.data_dir, exist_ok=True)
        with open(self.dataset_path, "w", encoding='utf-8') as f:
            json.dump(self.examples, f, indent=2, ensure_ascii=False)
