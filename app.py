from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from rapidfuzz import fuzz
from datetime import datetime
import sqlite3
import os

# -----------------------------
# LOAD ENV VARIABLES
# -----------------------------

load_dotenv()

# -----------------------------
# FLASK APP
# -----------------------------

app = Flask(__name__)
CORS(app)

# -----------------------------
# SQLITE DATABASE
# -----------------------------

conn = sqlite3.connect(
    'chatbot.db',
    check_same_thread=False
)

cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS chat_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_message TEXT,
    bot_reply TEXT,
    timestamp TEXT
)
''')

conn.commit()

# -----------------------------
# FAQ DATA
# -----------------------------

faq_data = {

    # Admissions

    "admission":
    "Admissions are based on CET/JEE scores. Application forms start in June every year.",

    "apply":
    "Students can apply online through the college admission portal.",

    "eligibility":
    "Students must pass 12th with PCM subjects and qualifying entrance exam scores.",

    "cet":
    "MHT-CET scores are accepted for engineering admissions.",

    "jee":
    "JEE Main scores are also accepted for admissions.",

    # Placements

    "placement":
    "Top recruiters include TCS, Infosys, Wipro, Accenture, Capgemini, and Cognizant.",

    "package":
    "Average placement package ranges from ₹4 LPA to ₹8 LPA.",

    "internship":
    "Internship opportunities are provided from third year onward.",

    "company":
    "Many product-based and service-based companies visit the campus every year.",

    # Fees

    "fees":
    "Annual engineering fees are approximately ₹1,20,000.",

    "scholarship":
    "Scholarships are available for eligible students based on merit and category.",

    "loan":
    "Education loan assistance is available through partnered banks.",

    # Exams

    "exam":
    "Semester exams are conducted twice every academic year.",

    "result":
    "Results are usually declared within one month after examinations.",

    "backlog":
    "Students can clear backlog subjects in supplementary examinations.",

    "attendance":
    "Students must maintain at least 75% attendance.",

    # Departments

    "department":
    "Departments include Computer Engineering, IT, AI&DS, ENTC, Mechanical, and Civil.",

    "computer":
    "Computer Engineering department focuses on software, AI, web, and system technologies.",

    "it":
    "IT department focuses on networking, databases, cloud computing, and web technologies.",

    "ai":
    "AI&DS department focuses on Artificial Intelligence, Machine Learning, and Data Science.",

    # Hostel

    "hostel":
    "Separate hostel facilities are available for boys and girls.",

    "room":
    "Hostel rooms are available in shared and individual occupancy.",

    "mess":
    "Hostel mess provides breakfast, lunch, snacks, and dinner.",

    # Library

    "library":
    "Library timing is 9 AM to 6 PM from Monday to Saturday.",

    "books":
    "The library contains academic books, journals, and digital resources.",

    # Faculty

    "faculty":
    "Experienced faculty members are available in every department.",

    "teacher":
    "Faculty members guide students in academics, projects, and placements.",

    # Campus

    "canteen":
    "The canteen provides breakfast, lunch, snacks, and beverages.",

    "wifi":
    "Campus-wide WiFi facility is available for students.",

    "lab":
    "Modern computer and engineering laboratories are available for practical sessions.",

    "sports":
    "Sports facilities include cricket, football, badminton, and gymnasium.",

    "gym":
    "The college gym is available for students during working hours.",

    "event":
    "Technical and cultural events are organized every semester.",

    "fest":
    "Annual technical and cultural fests are conducted with competitions and workshops.",

    # Timings

    "timing":
    "College timing is generally from 9 AM to 5 PM.",

    "holiday":
    "Public holidays and semester breaks are declared by the college administration.",

    # Transport

    "bus":
    "College bus facilities are available for nearby cities and towns.",

    "transport":
    "Transport facilities are available for students and staff.",

    # Contact

    "contact":
    "You can contact the college office at +91-9876543210.",

    "email":
    "Official college email: info@college.edu",

    "website":
    "Official website: www.college.edu",

    # Courses

    "course":
    "The college offers undergraduate and postgraduate engineering courses.",

    "branch":
    "Available branches include Computer, IT, AI&DS, ENTC, Mechanical, and Civil.",

    # General

    "hello":
    "Hello 👋 How can I help you today?",

    "hi":
    "Hi there! Ask me anything about the college.",

    "thanks":
    "You're welcome 😊",

    "bye":
    "Goodbye 👋 Have a great day!",

    # Academics

    "syllabus":
    "The syllabus is updated every academic year according to university guidelines.",

    "assignment":
    "Assignments are provided by subject faculty and must be submitted before deadlines.",

    "project":
    "Mini projects and final year projects are compulsory for engineering students.",

    "seminar":
    "Students must present seminars on technical topics during the semester.",

    "practical":
    "Practical lab sessions are conducted weekly for every subject.",

    "cgpa":
    "CGPA is calculated based on semester performance and university grading rules.",

    "credit":
    "Each subject carries specific academic credits based on theory and practical hours.",

    "notes":
    "Study notes and materials are provided by faculty through LMS or classroom groups.",

    "study":
    "The college provides study resources, tutorials, and library support.",

    # Placement Related

    "resume":
    "The Training and Placement Cell helps students build resumes and prepare for interviews.",

    "interview":
    "Mock interviews and aptitude training sessions are conducted regularly.",

    "training":
    "Technical and soft-skill training programs are organized for students.",

    "coding":
    "Coding competitions and hackathons are conducted frequently.",

    "hackathon":
    "Students participate in national and college-level hackathons.",

    "startup":
    "The college encourages startup ideas and entrepreneurship activities.",

    # Campus Facilities

    "parking":
    "Parking facilities are available for students and staff members.",

    "medical":
    "Medical assistance and first-aid facilities are available on campus.",

    "security":
    "Campus security and CCTV surveillance are available for student safety.",

    "atm":
    "ATM facilities are available near the campus.",

    "water":
    "Clean drinking water facilities are available throughout the campus.",

    "lift":
    "Lift facilities are available in academic buildings.",

    # Student Activities

    "club":
    "Technical, cultural, coding, robotics, and sports clubs are available.",

    "robotics":
    "Robotics and innovation clubs organize workshops and competitions.",

    "dance":
    "Cultural clubs conduct dance, music, and drama activities.",

    "music":
    "Music and performing arts activities are organized during college events.",

    "volunteer":
    "Students can participate in NSS and social volunteering activities.",

    # Faculty & Support

    "hod":
    "Each department has a Head of Department responsible for academic activities.",

    "mentor":
    "Every student is assigned a faculty mentor for academic guidance.",

    "counselling":
    "Career guidance and counselling sessions are organized regularly.",

    # Online Services

    "portal":
    "Students can access attendance, results, and notices through the student portal.",

    "login":
    "Students receive login credentials during admission.",

    "id card":
    "College ID cards are issued after admission confirmation.",

    # Examination

    "revaluation":
    "Students can apply for revaluation after result declaration.",

    "exam form":
    "Exam forms must be filled online before semester examinations.",

    "hall ticket":
    "Hall tickets are available before examinations through the student portal.",

    # Scholarships

    "ews":
    "EWS scholarships are available for eligible students.",

    "obc":
    "OBC category students can apply for government scholarships.",

    "sc":
    "SC category scholarships are available as per government policies.",

    "st":
    "ST category scholarships are available for eligible students.",

    # Hostel

    "hostel fee":
    "Hostel fees vary depending on room type and facilities.",

    "warden":
    "Hostel wardens are available for student assistance and supervision.",

    # Transportation

    "route":
    "Bus routes cover nearby cities and important locations.",

    "pickup":
    "Pickup and drop facilities are available through college buses.",

    # Miscellaneous

    "holiday list":
    "Holiday lists are released at the beginning of every academic year.",

    "notice":
    "Important notices are displayed on the notice board and student portal.",

    "certificate":
    "Bonafide and academic certificates can be collected from the administration office.",

    "migration":
    "Migration certificates are provided after completing required formalities.",

    "tc":
    "Transfer certificates are issued upon request from the admin office.",

    # AI & Tech Related

    "ai lab":
    "The AI laboratory contains systems for machine learning and deep learning practice.",

    "cloud":
    "Cloud computing workshops and training sessions are conducted regularly.",

    "web development":
    "Students learn frontend and backend web development technologies.",

    "python":
    "Python programming is taught for AI, ML, automation, and development.",

    "machine learning":
    "Machine Learning concepts are covered through practical projects and assignments.",

    # Greetings

    "how are you":
    "I'm doing great 😊 How can I help you today?",

    "who are you":
    "I am your College AI Assistant chatbot.",

    "your name":
    "My name is College AI Assistant.",

    "good morning":
    "Good morning ☀️ How can I help you?",

    "good evening":
    "Good evening 🌙 How can I assist you today?",

    "good night":
    "Good night 🌙 Have a nice day ahead!",

    # -----------------------------
# ACADEMICS
# -----------------------------

"lecture":
"Lectures are conducted daily according to the academic timetable.",

"semester":
"Each academic year consists of two semesters.",

"unit test":
"Unit tests are conducted periodically for performance evaluation.",

"internal marks":
"Internal marks are based on attendance, assignments, and tests.",

"viva":
"Viva examinations are conducted during practical assessments.",

"lab exam":
"Lab exams are conducted at the end of each practical course.",

"academic calendar":
"The academic calendar includes exam schedules, holidays, and events.",

"reappear":
"Students can appear for backlog examinations in supplementary exams.",

"improvement exam":
"Improvement exams help students improve their academic grades.",

"classroom":
"Smart classrooms are available with projectors and digital boards.",

"smart class":
"Digital smart classrooms enhance interactive learning.",

"faculty notes":
"Faculty members provide notes and presentations for subjects.",

"attendance shortage":
"Students with low attendance may need additional permissions.",

"attendance criteria":
"Minimum 75% attendance is mandatory.",

"practical file":
"Practical records must be submitted before lab examinations.",

"mini project":
"Mini projects are assigned to improve practical skills.",

"major project":
"Final year students must complete a major project.",

"project guide":
"Faculty mentors guide students during project development.",

"research":
"Students are encouraged to participate in research activities.",

"paper presentation":
"Technical paper presentation events are organized regularly.",

"technical seminar":
"Technical seminars help students improve presentation skills.",

"industrial training":
"Industrial training programs are conducted during vacations.",

"certification":
"Certification courses are available in AI, Cloud, and Web Development.",

"online course":
"Students can enroll in online certification programs.",

"elective":
"Elective subjects are offered based on specialization interests.",

"minor degree":
"Students can pursue minor specializations in emerging technologies.",

"major degree":
"The college offers major degrees in engineering disciplines.",

"academic support":
"Academic support sessions are conducted for difficult subjects.",

"remedial class":
"Remedial classes are arranged for academically weak students.",

"question bank":
"Question banks are available for exam preparation.",

"model paper":
"Model question papers are shared before exams.",

"university exam":
"University examinations are conducted at semester end.",

"lab manual":
"Lab manuals are provided for practical subjects.",

"study room":
"Quiet study rooms are available in the library.",

"group study":
"Students often participate in collaborative group study sessions.",

"coding practice":
"The college encourages regular coding practice and competitions.",

"workshop":
"Technical workshops are conducted throughout the year.",

"guest lecture":
"Industry experts conduct guest lectures for students.",

"conference":
"Students can participate in technical conferences and symposiums.",

"academic performance":
"Academic performance is evaluated through exams and assignments.",

# -----------------------------
# PLACEMENTS
# -----------------------------

"placement cell":
"The Training and Placement Cell coordinates recruitment activities.",

"campus placement":
"Campus placements are conducted every academic year.",

"placement training":
"Placement training includes aptitude, coding, and interview preparation.",

"aptitude":
"Aptitude training sessions help students prepare for placement tests.",

"group discussion":
"Group discussion sessions are conducted for placement preparation.",

"soft skills":
"Soft skill training improves communication and teamwork abilities.",

"technical interview":
"Technical interview preparation sessions are conducted regularly.",

"hr interview":
"HR interview guidance is provided to final year students.",

"mock test":
"Mock aptitude and technical tests are conducted regularly.",

"mock interview":
"Mock interviews help students improve confidence.",

"coding round":
"Many companies conduct coding rounds during placements.",

"placement percentage":
"The college maintains a good placement percentage every year.",

"highest package":
"The highest package varies depending on company recruitment.",

"average package":
"The average package ranges from ₹4 LPA to ₹8 LPA.",

"placement statistics":
"Placement statistics are updated yearly by the Training and Placement Cell.",

"mnc":
"Many multinational companies recruit students from the campus.",

"dream company":
"Students prepare for dream companies through special training programs.",

"internship offer":
"Internship opportunities are available through campus recruitment.",

"paid internship":
"Paid internships are offered by several companies.",

"startup internship":
"Startup companies also provide internship opportunities.",

"career guidance":
"Career guidance sessions are conducted regularly.",

"resume building":
"Resume-building workshops are organized by placement coordinators.",

"linkedin":
"Students are encouraged to maintain professional LinkedIn profiles.",

"github":
"Students are encouraged to maintain GitHub project portfolios.",

"leetcode":
"Coding platforms like LeetCode are recommended for practice.",

"hackerrank":
"HackerRank contests are used for placement preparation.",

"interview preparation":
"Special interview preparation sessions are conducted before placements.",

"placement coordinator":
"Placement coordinators manage recruitment activities.",

"recruitment drive":
"Recruitment drives are conducted by multiple companies annually.",

"job opportunity":
"Various job opportunities are available for students across domains.",

"software company":
"Software companies frequently recruit Computer and IT students.",

"product company":
"Product-based companies conduct advanced coding interviews.",

"service company":
"Service-based companies recruit students through aptitude and interview rounds.",

"technical skills":
"Students are trained in technical skills required for industry.",

"communication skills":
"Communication skill development sessions are regularly conducted.",

"industrial visit":
"Industrial visits help students understand real-world technologies.",

"placement eligibility":
"Eligibility criteria vary according to company requirements.",

"placement process":
"Placement process includes aptitude, technical, and HR rounds.",

"placement support":
"Placement support is available throughout the recruitment season.",

# -----------------------------
# HOSTEL
# -----------------------------

"hostel timing":
"Hostel entry and exit timings must be followed strictly.",

"hostel rules":
"Students must follow hostel discipline and regulations.",

"laundry":
"Laundry services are available in the hostel.",

"wifi hostel":
"WiFi facility is available in hostel rooms.",

"electricity":
"24/7 electricity facility is available in the hostel.",

"water supply":
"Continuous water supply is available in hostel premises.",

"cleaning":
"Regular room cleaning and maintenance services are provided.",

"security hostel":
"Hostel security is available round the clock.",

"hostel registration":
"Hostel registration is done during admission.",

"visitor":
"Visitors must follow hostel visiting rules.",

# -----------------------------
# LIBRARY
# -----------------------------

"library card":
"Students receive library cards for issuing books.",

"issue book":
"Books can be issued using the library card.",

"return book":
"Books must be returned before the due date.",

"digital library":
"Digital library resources are available online.",

"journal":
"The library provides national and international journals.",

"newspaper":
"Daily newspapers and magazines are available in the library.",

"reference book":
"Reference books are available for competitive exam preparation.",

"ebook":
"E-books and digital study resources are accessible online.",

"reading room":
"Dedicated reading rooms are available for students.",

"library fine":
"Late book returns may result in library fines.",

# -----------------------------
# CAMPUS FACILITIES
# -----------------------------

"wifi speed":
"High-speed internet is available throughout the campus.",

"computer lab":
"Modern computer laboratories are equipped with updated systems.",

"internet":
"Internet facilities are available for academic purposes.",

"printer":
"Printing and scanning facilities are available on campus.",

"xerox":
"Xerox facilities are available near the college premises.",

"cafeteria":
"The cafeteria serves hygienic food and beverages.",

"sports ground":
"Large sports grounds are available for outdoor games.",

"auditorium":
"The college auditorium is used for seminars and events.",

"seminar hall":
"Seminar halls are equipped with audio-visual systems.",

"innovation lab":
"Innovation labs support project and startup activities.",

# -----------------------------
# EVENTS & CLUBS
# -----------------------------

"coding club":
"The coding club organizes coding competitions and workshops.",

"robotics club":
"The robotics club works on automation and robotics projects.",

"music club":
"The music club organizes musical performances and competitions.",

"dance club":
"The dance club participates in cultural events and competitions.",

"photography club":
"The photography club organizes creative photography activities.",

"sports club":
"The sports club conducts tournaments and training sessions.",

"nss":
"NSS activities focus on community service and social work.",

"ieee":
"IEEE student chapter organizes technical events and workshops.",

"csi":
"CSI chapter helps students improve technical and networking skills.",

"hackathon event":
"Hackathons encourage students to solve real-world problems through coding."

}
# -----------------------------
# HOME ROUTE
# -----------------------------

@app.route('/chat', methods=['POST'])
def chat():

    user_message = request.json.get('message').lower()

    # --------------------------------
    # EXACT FAQ MATCH
    # --------------------------------

    matched = False

    for keyword in faq_data:

        if keyword in user_message:

            bot_reply = faq_data[keyword]

            matched = True

            break

    # --------------------------------
    # FUZZY MATCHING
    # --------------------------------

    if not matched:

        best_match = None
        highest_score = 0

        for keyword in faq_data:

            score = fuzz.partial_ratio(
                user_message,
                keyword
            )

            if score > highest_score:

                highest_score = score
                best_match = keyword

        # --------------------------------
        # FUZZY FAQ RESPONSE
        # --------------------------------

        if highest_score > 85:

            bot_reply = faq_data[best_match]

        else:

            # --------------------------------
            # GEMINI AI RESPONSE
            # --------------------------------

            try:

                import requests
                import os
                import json

                invoke_url = "https://integrate.api.nvidia.com/v1/chat/completions"

                headers = {

                    "Authorization": f"Bearer {os.getenv('NVIDIA_API_KEY')}",

                    "Accept": "application/json",

                    "Content-Type": "application/json"
                }

                payload = {

                    "model": "meta/llama3-70b-instruct",

                    "messages": [

                        {
                            "role": "system",
                            "content": (
                                "You are a smart college assistant chatbot. "
                                "Answer politely and briefly."
                            )
                        },

                        {
                            "role": "user",
                            "content": user_message
                        }
                    ],

                    "temperature": 0.7,

                    "top_p": 0.9,

                    "max_tokens": 300,

                    "stream": False
                }

                response = requests.post(
                    invoke_url,
                    headers=headers,
                    json=payload
                )

                # --------------------------------
                # RAW TEXT RESPONSE
                # --------------------------------

                response_text = response.text

                print(response_text)

                # --------------------------------
                # PARSE JSON SAFELY
                # --------------------------------

                data = json.loads(response_text)

                if "choices" in data:

                    bot_reply = data["choices"][0]["message"]["content"]

                elif "error" in data:

                    bot_reply = f"API Error: {data['error']}"

                else:

                    bot_reply = "Unexpected AI response."

            except Exception as e:

                bot_reply = f"Error invoking AI: {str(e)}"

    # --------------------------------
    # SAVE CHAT HISTORY
    # --------------------------------

    cursor.execute(
        '''
        INSERT INTO chat_history
        (user_message, bot_reply, timestamp)
        VALUES (?, ?, ?)
        ''',
        (
            user_message,
            bot_reply,
            datetime.now().strftime(
                '%Y-%m-%d %H:%M:%S'
            )
        )
    )

    conn.commit()

    return jsonify({
        'reply': bot_reply
    })

# -----------------------------
# CHAT HISTORY ROUTE
# -----------------------------



@app.route('/')
def home():
    return render_template('index.html')


@app.route('/history')
def history():

    cursor.execute(
        "SELECT * FROM chat_history ORDER BY id DESC"
    )

    chats = cursor.fetchall()

    return jsonify(chats)

# -----------------------------
# MAIN
# -----------------------------

if __name__ == '__main__':
    app.run(debug=True)