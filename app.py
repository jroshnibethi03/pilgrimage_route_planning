from flask import Flask, render_template, request,redirect,session,url_for
import sqlite3
import os
app = Flask(__name__)
app.secret_key = "secret123"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(BASE_DIR, "database.db")
def get_db_connection():
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bookings(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_email TEXT,
        hotel_name TEXT,
        name TEXT,
        phone TEXT,
        date TEXT,
        beds TEXT,
        people TEXT
    )
    """)

    conn.commit()
    conn.close()

create_tables()

def get_temples():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM temples")
    temples = cursor.fetchall()
    conn.close()
    return temples

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/route")
def route():

    temple_location = request.args.get("temple")

    return render_template(
        "route.html",
        temple_location=temple_location
    )

@app.route("/hotels/<temple_id>")
def hotels(temple_id):

    import sqlite3

    conn = sqlite3.connect("temple.db")
    cursor = conn.cursor()

    cursor.execute("SELECT name,price,image FROM hotels WHERE temple_id=?", (temple_id,))
    hotels = cursor.fetchall()

    conn.close()

    temple_name = temple_id.replace("-", " ").title()

    return render_template("hotels.html", hotels=hotels, temple_name=temple_name)
@app.route("/hotels")
def temples_for_hotels():

    conn = get_db_connection()

    temples = conn.execute("SELECT name FROM temples").fetchall()

    conn.close()

    return render_template("temples_hotels.html", temples=temples)

@app.route("/temples")
def temples():
    conn = get_db_connection()

    search = request.args.get("search", "").strip()
    category = request.args.get("category", "all").strip()

    query = "SELECT * FROM temples WHERE 1=1"
    params = []

    # Search filter
    if search:
        query += " AND (name LIKE ? OR location LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])

    # Category filter
    if category != "all":
        query += " AND LOWER(category) = ?"
        params.append(category.lower())


    temples = conn.execute(query, params).fetchall()
    conn.close()

    return render_template("temples.html",
                           temples=temples,
                           search=search,
                           selected_category=category)

@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()

        conn.execute(
        "INSERT INTO users (name,email,password) VALUES (?,?,?)",
        (name,email,password)
        )

        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")

from flask import session

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()

        user = conn.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (email,password)
        ).fetchone()

        conn.close()

        if user:

            session["user"] = user["email"]

            # check if user came from booking
            if "selected_hotel" in session:

                hotel = session["selected_hotel"]
                session.pop("selected_hotel", None)

                return redirect(f"/booking/{hotel}")

            return redirect("/")

        else:
            return "Invalid login"

    return render_template("login.html")
@app.route("/booking/<hotel_name>", methods=["GET","POST"])
def booking(hotel_name):

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        name = request.form["name"]
        phone = request.form["phone"]
        date = request.form["date"]
        beds = request.form["beds"]
        people = request.form["people"]

        conn = get_db_connection()

        conn.execute(
        "INSERT INTO bookings(user_email,hotel_name,name,phone,date,beds,people) VALUES (?,?,?,?,?,?,?)",
        (session["user"],hotel_name,name,phone,date,beds,people)
        )

        conn.commit()
        conn.close()

        return redirect("/booking-confirmed")

    return render_template("booking.html", hotel_name=hotel_name)

@app.route("/booking-confirmed")
def booking_confirmed():
    return render_template("booking_confirmed.html")

@app.route("/thanks")
def thanks():

    session.pop("user", None)   # logout user

    return render_template("thanks.html")

@app.route("/book/<hotel_name>")
def book(hotel_name):

    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("booking.html", hotel_name=hotel_name)

@app.route("/climate/<location>")
def climate(location):
    return render_template("climate.html", location=location)

@app.route("/map")
def map_view():
    temples = get_temples()
    return render_template("map.html", temples=temples)

@app.route("/temple/<temple_id>")
def temple_detail(temple_id):
    temples_data = {
        "somnath": {
            "id":"somnath",
            "name": "Somnath Jyotirlinga",
            "location": "Veraval, Gujarat",
            "image": "somnath.jpg",
            "history": [" Somnath Temple, located in Prabhas Patan, Gujarat, is revered as the first of the twelve holy Jyotirlingas of Lord Shiva. Situated on the Arabian Sea coast, it is a significant pilgrimage site, historically destroyed and rebuilt multiple times, symbolizing resilience. The current structure, completed in 1951, showcases Chalukya-style architecture",
"Significance: Known as the shrine eternal ,it is believed to be the first Jyotirlinga, where Shiva appeared to cure the Moon God (Chandra).",
"History: The temple has been famously destroyed by invaders like Mahmud of Ghazni (1024) and rebuilt multiple times, with the modern temple spearheaded by Sardar Vallabhbhai Patel.",
"Architecture: Built in the Kailash Mahameru Prasad style (Chalukya/Solanki), featuring a 155-foot high shikhara.",
"Location: Situated in Veraval, Gir Somnath district, Gujarat, on the coast.",
"Unique Feature: A pillar within the temple marks a straight line of land to Antarctica, highlighting its coastal location.",
"Best Time to Visit: October to March, particularly during Mahashivratri."
                ],
            "route": "Nearest railway station is Veraval. The temple is about 7 km from Veraval station. Buses and taxis are easily available.",

            "hotels": "Nearby hotels include Lords Inn Somnath, The Fern Residency, and several dharamshalas for pilgrims.",

            "climate": "Best time to visit is October to March when the weather is pleasant.",

            "traffic": "Traffic is usually moderate but increases during Shivratri and major festivals."
        },

        "mallikarjuna": {
            "id":"mallikarjuna",
            "name": "Mallikarjuna Jyotirlinga",
            "location": "Srisailam, Andhra Pradesh",
            "image": "mallikarjuna.jpg",
            "history": [ 
" Mallikarjuna Jyotirlinga, located in Srisailam, Andhra Pradesh, is a highly sacred Hindu temple honoring Lord Shiva and Goddess Parvati.Situated on the Nallamala Hills along the Krishna River, this ancient site is unique as one of the 12 Jyotirlingas and 18 Shakti Peethas combined.It features stunning Dravidian architecture, with major contributions from the Vijayanagara rulers",
"Location: Srisailam, Kurnool district, Andhra Pradesh.",
"Significance: Known as the 'Kailash of the South,'it is believed to be one of the few places housing both a Jyotirlinga (Mallikarjuna) and a Shakti Peetha (Bhramaramba).",
"Legend: The name combines Mallika (Parvati) and Arjuna(Shiva). Legend suggests Shiva and Parvati assumed these forms to stay near their son, Kartikeya.",
"Architecture: The temple complex features tall 7th-century stone structures, intricate carvings, and towering gopurams.",
"Best Time to Visit: October to March."
            ]
        },

        "mahakaleshwar": {
            "id": "mahakaleshwar",
            "name": "Mahakaleshwar Jyotirlinga",
            "location": "Ujjain, Madhya Pradesh",
            "image": "mahakaleshwar.jpg",
            "history": ["Mahakaleshwar Jyotirlinga in Ujjain, Madhya Pradesh, is one of India's 12 sacred Jyotirlingas, dedicated to Lord Shiva as the 'Lord of Time'. It is a swayambhu (self-manifested) lingam situated on the Kshipra River's banks, famous for its daily 4 AM Bhasma Aarti. The temple, featuring Maratha/Chalukya architecture, is central to Hindu spirituality and the 12-year Kumbh Mela. ",
"Significance: It is believed to be the central point (Nabhi) of the earth.",
"Unique Feature: The Bhasma Aarti (offering sacred ash) is a major ritual symbolizing the cycle of life and death.",
"Architecture: The current 5-story structure, largely rebuilt in the 18th century by Maratha General Ranoji Shinde, blends Maratha, Bhumija, and Chalukya styles.",
"Location: Situated in the ancient city of Ujjain, known for its deep spiritual and historical importance.",
"Accessibility: The temple is open from 4 AM to 11 PM "         
 ]
        },
       "omkareshwar": {
            "id": "omkareshwar",
            "name": "Omkareshwar Jyotirlinga",
            "location": "Khandwa, Madhya Pradesh",
            "image": "omkareshwar.jpg",
            "history": ["Omkareshwar is a sacred Hindu temple dedicated to Lord Shiva, located on Mandhata Island (shaped like the Om symbol) in the Narmada River, Khandwa district, Madhya Pradesh. It is one of the 12 revered Jyotirlingas, featuring a Swayambhu (self-manifested) linga, and is usually visited along with the nearby Mamleshwar Temple",
"Significance: Known as the 4th of the 12 Jyotirlingas, representing the sound of Om.",
"Location: Mandhata Island in the Narmada River, Madhya Pradesh.",
"Architecture: The main temple has a 5-story structure with different deities, built in a North Indian style.",
"Key Ritual: Pilgrims often visit both the Omkareshwar (island) and Mamleshwar (mainland) temples to complete their pilgrimage.",
"Best Time to Visit: October to March, particularly during Mahashivratri"
            ]
        },
        "kedarnath": {
            "id":"kedarnath",
            "name": "Kedarnath Jyotirlinga",
            "location": "Kedarnath, Uttarakhand",
            "image": "kedarnath.jpg",
            "history": [
                "Located in the Himalayan range near the Mandakini River.",
                "Associated with the Pandavas from the Mahabharata.",
                "It is accessible only for part of the year due to snowfall."
            ]
        },

        "bhimashankar": {
            "id":"bhimashankar",
            "name": "Bhimashankar Jyotirlinga",
            "location": "Pune, Maharashtra",
            "image": "bhimashankar.jpg",
            "history": [
                "Located in the Sahyadri hills of Maharashtra.",
                "Associated with the legend of demon Bhima.",
                "The Bhima River originates near this temple."
            ]
        },

        "kashi": {
            "name": "Kashi Vishwanath Jyotirlinga",
            "location": "Varanasi, Uttar Pradesh",
            "image": "kashi.jpg",
            "history": [
                "Located on the banks of the holy Ganga River.",
                "Kashi is considered the spiritual capital of India.",
                "It is believed that Lord Shiva whispers the mantra of liberation here."
            ]
        },

        "trimbakeshwar": {
            "name": "Trimbakeshwar Jyotirlinga",
            "location": "Nashik, Maharashtra",
            "image": "trimbakeshwar.jpg",
            "history": [
                "Located near the origin of the Godavari River.",
                "The linga has three faces representing Brahma, Vishnu, and Mahesh.",
                "It is an important site for performing rituals."
            ]
        },

        "vaidyanath": {
            "name": "Vaidyanath Jyotirlinga",
            "location": "Deoghar, Jharkhand",
            "image": "vaidyanath.jpg",
            "history": [
                "Also known as Baidyanath Dham.",
                "Lord Shiva is worshipped here as the divine healer.",
                "Devotees believe it grants health and well-being."
            ]
        },

        "nageshwar": {
            "name": "Nageshwar Jyotirlinga",
            "location": "Dwarka, Gujarat",
            "image": "nageshwar.jpg",
            "history": [
                "Associated with protection from poison and negativity.",
                "Mentioned in the Shiva Purana.",
                "Symbolizes strength and protection."
            ]
        },

        "rameshwaram": {
            "name": "Rameshwaram Jyotirlinga",
            "location": "Rameswaram, Tamil Nadu",
            "image": "rameshwaram.jpg",
            "history": [
                "Associated with Lord Rama and the Ramayana.",
                "The temple is famous for its long corridors.",
                "It is one of the Char Dham pilgrimage sites."
            ]
        },

        "grishneshwar": {
            "name": "Grishneshwar Jyotirlinga",
            "location": "Aurangabad, Maharashtra",
            "image": "grishneshwar.jpg",
            "history": [
                "Located near the Ellora Caves.",
                "It is the last of the 12 Jyotirlingas.",
                "Represents compassion and devotion."
            ]
        },
# =========================
# CHAR DHAM
# =========================

"badrinath": {
    "name": "Badrinath Temple",
    "location": "Uttarakhand",
    "image": "badrinath.jpg",
    "history": [
        "Badrinath is dedicated to Lord Vishnu.",
        "It is one of the four Char Dham pilgrimage sites.",
        "The temple is situated between Nar and Narayana mountain ranges.",
        "Adi Shankaracharya re-established this temple in the 8th century."
    ]
},

"dwarka": {
    "name": "Dwarkadhish Temple",
    "location": "Gujarat",
    "image": "dwarka.jpg",
    "history": [
        "Dwarka is dedicated to Lord Krishna.",
        "It is believed to be the ancient kingdom of Lord Krishna.",
        "The temple is also known as Jagat Mandir.",
        "It is one of the four sacred Char Dham pilgrimage sites."
    ]
},

"jagannath": {
    "name": "Jagannath Temple",
    "location": "Odisha",
    "image": "jagannath.jpg",
    "history": [
        "Jagannath Temple is dedicated to Lord Jagannath (a form of Vishnu).",
        "It is famous for the annual Rath Yatra festival.",
        "The temple was built in the 12th century.",
        "It is one of the four Char Dham pilgrimage destinations."
    ]
},

"rameshwaram": {
    "name": "Rameshwaram Temple",
    "location": "Tamil Nadu",
    "image": "rameshwaram.jpg",
    "history": [
        "Rameshwaram is dedicated to Lord Shiva.",
        "Lord Rama worshipped Shiva here before going to Lanka.",
        "It has the longest temple corridor in India.",
        "It is both a Char Dham and Jyotirlinga site."
    ]
},
# =========================
# SHAKTI PEETHAS
# =========================

"kamakhya": {
    "name": "Kamakhya Temple",
    "location": "Assam",
    "image": "kamakhya.jpg",
    "history": [
        "Kamakhya Temple is one of the most powerful Shakti Peethas.",
        "It is dedicated to Goddess Kamakhya.",
        "The temple represents feminine energy and fertility.",
        "Ambubachi Mela is a famous annual festival here."
    ]
},

"kalighat": {
    "name": "Kalighat Kali Temple",
    "location": "West Bengal",
    "image": "kalighat.jpg",
    "history": [
        "Kalighat is dedicated to Goddess Kali.",
        "It is one of the 18 major Shakti Peethas.",
        "It is believed that Sati's right toe fell here.",
        "The temple is located in Kolkata."
    ]
},

"vaishno": {
    "name": "Vaishno Devi",
    "location": "Jammu & Kashmir",
    "image": "vaishno.jpg",
    "history": [
        "Vaishno Devi is dedicated to Goddess Durga.",
        "The shrine is located in the Trikuta Mountains.",
        "Millions of devotees visit every year.",
        "It is one of the most visited pilgrimage sites in India."
    ]
},

"meenakshi": {
    "name": "Meenakshi Temple",
    "location": "Tamil Nadu",
    "image": "meenakshi.jpg",
    "history": [
        "Meenakshi Temple is dedicated to Goddess Meenakshi.",
        "It is located in Madurai.",
        "The temple is famous for its colorful gopurams.",
        "It represents Dravidian architecture."
    ]
},

"jwala": {
    "name": "Jwala Devi Temple",
    "location": "Himachal Pradesh",
    "image": "jwala.jpg",
    "history": [
        "Jwala Devi is known for its eternal flame.",
        "The flame burns without oil or wick.",
        "It is one of the major Shakti Peethas.",
        "It symbolizes divine power."
    ]
},

"chamunda": {
    "name": "Chamunda Devi Temple",
    "location": "Himachal Pradesh",
    "image": "chamundi.jpg",
    "history": [
        "Chamunda Devi is a form of Goddess Durga.",
        "The temple is located near Dharamshala.",
        "It is considered very powerful among devotees.",
        "It is one of the important Shakti Peethas."
    ]
},

"ambaji": {
    "name": "Ambaji Temple",
    "location": "Gujarat",
    "image": "ambaji.jpg",
    "history": [
        "Ambaji Temple is dedicated to Goddess Amba.",
        "It is one of the 51 Shakti Peethas.",
        "No idol is worshipped; a sacred Yantra is installed.",
        "It is located in the Aravalli Hills."
    ]
},

"hinglaj": {
    "name": "Hinglaj Mata",
    "location": "Pakistan",
    "image": "hinglaj.jpg",
    "history": [
        "Hinglaj Mata is one of the oldest Shakti Peethas.",
        "It is located in Balochistan, Pakistan.",
        "It is believed that Sati's head fell here.",
        "Pilgrims visit during annual Hinglaj Yatra."
    ]
},

"kanyakumari": {
    "name": "Kanyakumari Temple",
    "location": "Tamil Nadu",
    "image": "kanyakumari.jpg",
    "history": [
        "Kanyakumari Temple is dedicated to Goddess Devi.",
        "It is located at the southernmost tip of India.",
        "The temple overlooks the Arabian Sea.",
        "It is associated with the legend of Goddess Parvati."
    ]
},

"vishalakshi": {
    "name": "Vishalakshi Temple",
    "location": "Uttar Pradesh",
    "image": "vishalakshi.jpg",
    "history": [
        "Vishalakshi Temple is located in Varanasi.",
        "It is considered a Shakti Peetha.",
        "The temple is dedicated to Goddess Vishalakshi.",
        "It is closely associated with Kashi Vishwanath."
    ]
},

"mahalakshmi_kolhapur": {
    "name": "Mahalakshmi Temple Kolhapur",
    "location": "Maharashtra",
    "image": "mahalakshmi.jpg",
    "history": [
        "Dedicated to Goddess Mahalakshmi.",
        "It is one of the Shakti Peethas.",
        "The temple is over 1300 years old.",
        "It is an important pilgrimage center in Maharashtra."
    ]
},

"srisailam_shakti": {
    "name": "Bhramaramba Devi",
    "location": "Andhra Pradesh",
    "image": "bhramaramba.jpg",
    "history": [
        "Bhramaramba Devi is located at Srisailam.",
        "It is one of the 18 Shakti Peethas.",
        "The temple is associated with Mallikarjuna Jyotirlinga.",
        "It is dedicated to Goddess Parvati."
    ]
},

"ujjaini_harsiddhi": {
    "name": "Harsiddhi Temple",
    "location": "Madhya Pradesh",
    "image": "harsiddhi.jpg",
    "history": [
        "Harsiddhi Temple is located in Ujjain.",
        "It is dedicated to Goddess Annapurna.",
        "It is considered a powerful Shakti Peetha.",
        "The temple is known for its lamp towers."
    ]
},

"tara_tarini": {
    "name": "Tara Tarini Temple",
    "location": "Odisha",
    "image": "taratarini.jpg",
    "history": [
        "Tara Tarini Temple is one of the oldest Shakti Peethas.",
        "It is located on Kumari hills.",
        "The temple is dedicated to twin goddesses Tara and Tarini.",
        "It is an important pilgrimage site in Odisha."
    ]
},

"naina_devi": {
    "name": "Naina Devi Temple",
    "location": "Himachal Pradesh",
    "image": "naina.jpg",
    "history": [
        "Naina Devi is one of the 51 Shakti Peethas.",
        "It is believed that Sati's eyes fell here.",
        "The temple is located on a hilltop.",
        "It attracts thousands of devotees yearly."
    ]
},

"manasa_devi": {
    "name": "Manasa Devi Temple",
    "location": "Uttarakhand",
    "image": "manasa.jpg",
    "history": [
        "Manasa Devi Temple is located in Haridwar.",
        "It is dedicated to Goddess Manasa.",
        "Devotees tie threads for wish fulfillment.",
        "It is one of the Panch Tirth in Haridwar."
    ]
},

"mangalagauri": {
    "name": "Mangala Gauri Temple",
    "location": "Bihar",
    "image": "mangalagauri.jpg",
    "history": [
        "Mangala Gauri is one of the Shakti Peethas.",
        "It is located in Gaya.",
        "It is believed Sati's breast fell here.",
        "The temple is considered very sacred for women."
    ]
},

"bhadrakali": {
    "name": "Bhadrakali Temple",
    "location": "Haryana",
    "image": "bhadrakali.jpg",
    "history": [
        "Bhadrakali Temple is dedicated to Goddess Kali.",
        "It is one of the sacred Shakti Peethas.",
        "The temple is located in Kurukshetra.",
        "Devotees visit especially during Navratri."
    ]
}
}

    temple = temples_data.get(temple_id)

    if not temple:
        return "Temple not found", 404

    return render_template("temple_detail.html", temple=temple)
  

@app.route("/add-jyotirlingas")
def add_jyotirlingas():
    conn = get_db_connection()

    temples = [

    # =========================
    # 12 JYOTIRLINGAS
    # =========================
    {"id": "somnath", "name": "Somnath Jyotirlinga", "location": "Gujarat", "category": "jyotirlinga", "image": "somnath.jpg"},
    {"id": "mallikarjuna", "name": "Mallikarjuna Jyotirlinga", "location": "Andhra Pradesh", "category": "jyotirlinga", "image": "mallikarjuna.jpg"},
    {"id": "mahakaleshwar", "name": "Mahakaleshwar Jyotirlinga", "location": "Madhya Pradesh", "category": "jyotirlinga", "image": "mahakaleshwar.jpg"},
    {"id": "omkareshwar", "name": "Omkareshwar Jyotirlinga", "location": "Madhya Pradesh", "category": "jyotirlinga", "image": "omkareshwar.jpg"},
    {"id": "kedarnath", "name": "Kedarnath Jyotirlinga", "location": "Uttarakhand", "category": "jyotirlinga", "image": "kedarnath.jpg"},
    {"id": "bhimashankar", "name": "Bhimashankar Jyotirlinga", "location": "Maharashtra", "category": "jyotirlinga", "image": "bhimashankar.jpg"},
    {"id": "kashi_vishwanath", "name": "Kashi Vishwanath", "location": "Uttar Pradesh", "category": "jyotirlinga", "image": "kashi.jpg"},
    {"id": "trimbakeshwar", "name": "Trimbakeshwar Jyotirlinga", "location": "Maharashtra", "category": "jyotirlinga", "image": "trimbakeshwar.jpg"},
    {"id": "vaidyanath", "name": "Vaidyanath Jyotirlinga", "location": "Jharkhand", "category": "jyotirlinga", "image": "vaidyanath.jpg"},
    {"id": "nageshwar", "name": "Nageshwar Jyotirlinga", "location": "Gujarat", "category": "jyotirlinga", "image": "nageshwar.jpg"},
    {"id": "rameshwaram_jyotirlinga", "name": "Ramanathaswamy (Rameshwaram)", "location": "Tamil Nadu", "category": "jyotirlinga", "image": "rameshwaram.jpg"},
    {"id": "grishneshwar", "name": "Grishneshwar Jyotirlinga", "location": "Maharashtra", "category": "jyotirlinga", "image": "grishneshwar.jpg"},


    # =========================
    # CHAR DHAM
    # =========================
    {"id": "badrinath", "name": "Badrinath", "location": "Uttarakhand", "category": "chardham", "image": "badrinath.jpg"},
    {"id": "dwarka", "name": "Dwarkadhish Temple", "location": "Gujarat", "category": "chardham", "image": "dwarka.jpg"},
    {"id": "jagannath", "name": "Jagannath Puri", "location": "Odisha", "category": "chardham", "image": "jagannath.jpg"},
    {"id": "rameshwaram", "name": "Rameshwaram", "location": "Tamil Nadu", "category": "chardham", "image": "rameshwaram.jpg"},


    # =========================
    # 18 SHAKTI PEETHAS
    # =========================
    {"id": "kamakhya", "name": "Kamakhya Temple", "location": "Assam", "category": "shakti", "image": "kamakhya.jpg"},
    {"id": "kalighat", "name": "Kalighat Kali Temple", "location": "West Bengal", "category": "shakti", "image": "kalighat.jpg"},
    {"id": "vaishno", "name": "Vaishno Devi", "location": "Jammu & Kashmir", "category": "shakti", "image": "vaishno.jpg"},
    {"id": "meenakshi", "name": "Meenakshi Temple", "location": "Tamil Nadu", "category": "shakti", "image": "meenakshi.jpg"},
    {"id": "jwala", "name": "Jwala Devi", "location": "Himachal Pradesh", "category": "shakti", "image": "jwala.jpg"},
    {"id": "chamunda", "name": "Chamunda Devi", "location": "Himachal Pradesh", "category": "shakti", "image": "chamundi.jpg"},
    {"id": "ambaji", "name": "Ambaji Temple", "location": "Gujarat", "category": "shakti", "image": "ambaji.jpg"},
    {"id": "hinglaj", "name": "Hinglaj Mata", "location": "Pakistan", "category": "shakti", "image": "hinglaj.jpg"},
    {"id": "kanyakumari", "name": "Kanyakumari Temple", "location": "Tamil Nadu", "category": "shakti", "image": "kanyakumari.jpg"},
    {"id": "vishalakshi", "name": "Vishalakshi Temple", "location": "Uttar Pradesh", "category": "shakti", "image": "vishalakshi.jpg"},
    {"id": "mahalakshmi_kolhapur", "name": "Mahalakshmi Temple Kolhapur", "location": "Maharashtra", "category": "shakti", "image": "mahalakshmi.jpg"},
    {"id": "srisailam_shakti", "name": "Bhramaramba Devi", "location": "Andhra Pradesh", "category": "shakti", "image": "bhramaramba.jpg"},
    {"id": "ujjaini_harsiddhi", "name": "Harsiddhi Temple", "location": "Madhya Pradesh", "category": "shakti", "image": "harsiddhi.jpg"},
    {"id": "tara_tarini", "name": "Tara Tarini Temple", "location": "Odisha", "category": "shakti", "image": "taratarini.jpg"},
    {"id": "naina_devi", "name": "Naina Devi", "location": "Himachal Pradesh", "category": "shakti", "image": "naina.jpg"},
    {"id": "manasa_devi", "name": "Manasa Devi", "location": "Uttarakhand", "category": "shakti", "image": "manasa.jpg"},
    {"id": "mangalagauri", "name": "Mangala Gauri", "location": "Bihar", "category": "shakti", "image": "mangalagauri.jpg"},
    {"id": "bhadrakali", "name": "Bhadrakali Temple", "location": "Haryana", "category": "shakti", "image": "bhadrakali.jpg"}

]


    if category == "all":
        filtered = all_temples
    else:
        filtered = [t for t in all_temples if t["category"] == category]

    return render_template("temples.html", temples=filtered)


if __name__ == "__main__":
    app.run(debug=True, port=8000)