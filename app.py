import streamlit as st
import google.generativeai as genai
import json, pandas as pd, re, time, random, datetime
from PIL import Image
from fpdf import FPDF

st.set_page_config(page_title="🏗️ AI DPR Assistant", layout="wide", initial_sidebar_state="collapsed", page_icon="🏗️")

# ========== CUSTOM CSS - DARK + BOLD + BIG TABS + ANIMATIONS ==========
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@600;800;900&display=swap');
* { font-family: 'Poppins', sans-serif !important; }
.stApp { background: linear-gradient(135deg, #0B0F1A 0%, #1A1F2E 35%, #2D1B4E 70%, #1A3A4A 100%) !important; color: white !important; }
.block-container { padding-top: 0.8rem; padding-bottom: 1rem; max-width: 100% !important; }
h1 { color: #FFB300 !important; font-size: 30px !important; font-weight: 900 !important; text-align: center; text-shadow: 0 0 20px rgba(255,179,0,0.5); animation: fadeIn 0.8s; }
h2 { color: #FFD54F !important; font-weight: 800 !important; font-size: 22px !important; }
h3 { color: #FFCC80 !important; font-weight: 800 !important; }
p, label, span, div { color: #F5F5F5 !important; font-weight: 600 !important; }
.stTabs [data-baseweb="tab-list"] { gap: 10px; background: rgba(255,255,255,0.08); padding: 10px; border-radius: 20px; border: 2px solid #FF6B35; display: flex; flex-wrap: wrap; }
.stTabs [data-baseweb="tab"] { background: #2A2D3E !important; color: white !important; border-radius: 16px !important; padding: 16px 20px !important; font-weight: 900 !important; font-size: 17px !important; border: 2px solid transparent; min-height: 55px; flex: 1; }
.stTabs [aria-selected="true"] { background: linear-gradient(90deg, #FF6B35, #FF9800) !important; color: white !important; transform: scale(1.06); box-shadow: 0 6px 20px rgba(255,107,53,0.6); border: 2px solid white !important; }
.stButton>button { background: linear-gradient(90deg, #FF6B35, #FF9800, #FFB300) !important; color: white !important; font-weight: 900 !important; font-size: 19px !important; border-radius: 18px !important; padding: 14px 20px !important; width: 100%; border: 3px solid white !important; box-shadow: 0 6px 20px rgba(255,107,53,0.4); }
.stButton>button:hover { transform: scale(1.03); }
.card { background: rgba(255,255,255,0.10); backdrop-filter: blur(12px); padding: 20px; border-radius: 22px; border: 2px solid rgba(255,255,255,0.18); margin-bottom: 14px; animation: slideUp 0.6s; box-shadow: 0 8px 25px rgba(0,0,0,0.3); }
.metric-card { background: linear-gradient(90deg, #FF6B35, #FF9800); padding: 18px; border-radius: 18px; text-align: center; color: white; font-weight: 900; font-size: 18px; border: 2px solid white; animation: pulse 2s infinite; }
.green-card { background: linear-gradient(90deg, #00C853, #00E676); padding: 15px; border-radius: 18px; text-align: center; font-weight: 900; color: white !important; }
.blue-card { background: linear-gradient(90deg, #2962FF, #00B0FF); padding: 15px; border-radius: 18px; text-align: center; font-weight: 900; color: white !important; }
.purple-card { background: linear-gradient(90deg, #7B1FA2, #AB47BC); padding: 15px; border-radius: 18px; text-align: center; font-weight: 900; color: white !important; }
.stTextInput>div>div>input, .stTextArea>div>div>textarea, .stSelectbox>div>div>div { background: #1E2436 !important; color: white !important; border-radius: 14px !important; border: 2px solid #FF6B35 !important; font-weight: 700 !important; font-size: 16px !important; }
.stMetric { background: rgba(255,255,255,0.08); padding: 12px; border-radius: 16px; border: 1px solid #FF6B35; }
@keyframes fadeIn { from {opacity: 0;} to {opacity: 1;} }
@keyframes slideUp { from {transform: translateY(25px); opacity: 0;} to {transform: translateY(0); opacity: 1;} }
@keyframes pulse { 0% {transform: scale(1);} 50% {transform: scale(1.03);} 100% {transform: scale(1);} }
@keyframes float { 0% {transform: translateY(0px);} 50% {transform: translateY(-10px);} 100% {transform: translateY(0px);} }
@keyframes bounce { 0%,100% {transform: translateY(0);} 50% {transform: translateY(-8px);} }
.float { animation: float 3s infinite; }
.bounce { animation: bounce 1.5s infinite; }
.pulse { animation: pulse 2s infinite; }
#MainMenu {visibility: hidden;} footer {visibility: hidden;}
@media (max-width: 700px) {
  h1 {font-size: 22px !important;}
  .stTabs [data-baseweb="tab"] {font-size: 14px !important; padding: 12px 8px !important; min-height: 50px;}
  .stButton>button {font-size: 16px !important; padding: 12px !important;}
  .block-container { padding-left: 0.8rem !important; padding-right: 0.8rem !important; }
}
</style>
""", unsafe_allow_html=True)

# ========== BACKUP / OFFLINE MODE ==========
def make_offline_dpr(text, site_name):
    t = text.lower()
    activities, delays, issues, missing = [], [], [], []
    manpower = "Mention nahi hua"; progress = 20
    m = re.search(r'(\d+)\s*(mazdoor|labour|mason|mistri|workers?)', t)
    if m: manpower = f"{m.group(1)} Mazdoor / Labour"; progress += 10
    if any(x in t for x in ["brick","eent","deewar","wall"]):
        q = re.search(r'(\d+)\s*(bricks?|eent)', t); qty = f"{q.group(1)} Bricks" if q else "Quantity mention nahi"
        activities.append({"activity": "🧱 Brick Work / Deewar", "quantity": qty, "photo_match": "Photo 1"}); progress += 25
    if "plaster" in t:
        q = re.search(r'(\d+)\s*(sqft|sq ft|ft)', t); qty = f"{q.group(1)} Sqft Plaster" if q else "Plaster Work"
        activities.append({"activity": "🏠 Plaster Work", "quantity": qty, "photo_match": "Photo 2"}); progress += 25
    if any(x in t for x in ["slab","shuttering","steel","sariya"]):
        activities.append({"activity": "🏗️ Slab / Steel / Shuttering", "quantity": "As per site", "photo_match": "Photo 2"}); progress += 20
    if "cement" in t:
        q = re.search(r'(\d+)\s*(bags?|bag)', t); qty = f"{q.group(1)} Bags Cement" if q else "Cement Used"
        activities.append({"activity": "🧱 Cement Work", "quantity": qty, "photo_match": "Photo 1"})
    if "excavat" in t or "khudai" in t:
        activities.append({"activity": "⛏️ Excavation / Khudai", "quantity": "As per site", "photo_match": "Photo 1"}); progress += 15
    if "paint" in t or "color" in t:
        activities.append({"activity": "🎨 Paint Work", "quantity": "As per site", "photo_match": "Photo 2"}); progress += 15
    if not activities: activities.append({"activity": "🔨 General Site Work", "quantity": "As reported", "photo_match": "Photo 1"})
    if any(x in t for x in ["late","der","ruk"]): delays.append("⏰ Material / Cement Late Aya")
    if any(x in t for x in ["barish","rain","barsaat"]): delays.append("🌧️ Barish ki wajah se kaam ruka (3 ghante)")
    if not delays: delays.append("✅ Koi bara delay nahi hua")
    if "curing" not in t: missing.append("💧 Curing ka zikr nahi hai - Kal check karo!"); issues.append("Curing pending hai")
    if "helmet" in t and "nahi" in t: issues.append("⚠️ SAFETY: Helmet nahi pehna tha")
    if "cement" not in t: missing.append("Cement quantity missing hai")
    safety = "⚠️ Helmet check karo" if "helmet" in t else "✅ Safety OK (Photo se check karo)"
    summary = f"Aaj {site_name} pe {len(activities)} kaam hue. Manpower: {manpower}. Delay: {delays[0]}."
    return {"activities": activities, "manpower": manpower, "equipment": "Mixer / Manual (as per site)", "delays": delays, "issues": issues, "missing_info": missing, "safety_flag": safety, "progress_percent": min(progress, 85), "summary_urdu": summary}

# ========== HEADER ==========
st.markdown("""
<div style='text-align:center;'>
    <div class='float' style='font-size:60px;'>🏗️👷‍♂️🏠</div>
    <h1>🏗️ AI CONSTRUCTION DPR ASSISTANT 🤖</h1>
    <p style='font-size:17px; color:#FFCC80; font-weight:800;'>🎙️ Bol Kar Report Do &nbsp;•&nbsp; 📸 Photo Upload Karo &nbsp;•&nbsp; ✨ AI DPR Bana Dega</p>
    <div style='display:flex; gap:8px; justify-content:center; flex-wrap:wrap;'>
        <span class='pulse' style='background:#FF6B35; padding:7px 16px; border-radius:25px; font-weight:900; font-size:13px;'>🔴 LIVE DEMO</span>
        <span style='background:#00C853; padding:7px 16px; border-radius:25px; font-weight:900; font-size:13px;'>✅ 100% FREE</span>
        <span style='background:#2962FF; padding:7px 16px; border-radius:25px; font-weight:900; font-size:13px;'>📱 MOBILE FRIENDLY</span>
        <span style='background:#7B1FA2; padding:7px 16px; border-radius:25px; font-weight:900; font-size:13px;'>📴 OFFLINE MODE</span>
    </div>
</div>
""", unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

k1,k2,k3,k4 = st.columns(4)
k1.markdown("<div class='green-card'>⏱️<br>80% Time<br>Saved</div>", unsafe_allow_html=True)
k2.markdown("<div class='blue-card'>📸<br>100% Photo<br>Proof</div>", unsafe_allow_html=True)
k3.markdown("<div class='purple-card'>🗣️<br>3 Languages<br>Urdu/Sindhi/Eng</div>", unsafe_allow_html=True)
k4.markdown("<div class='metric-card' style='animation:none;'>✅<br>Human<br>Approval</div>", unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### ⚙️ Settings")
    API_KEY = st.text_input("🔑 Gemini API Key (Free)", type="password", help="aistudio.google.com se free")
    if API_KEY: genai.configure(api_key=API_KEY)
    offline_mode = st.checkbox("📴 Offline / Backup Mode (Bina Internet)", value=False)
    if offline_mode: st.success("✅ Backup Mode ON")
    st.markdown("---")
    st.markdown("### 📋 Project Info")
    site = st.text_input("📍 Site Name", "SPHF House - TMK")
    engineer = st.text_input("👷 Engineer", "Engr. Kapil Dev")
    date = st.date_input("📅 Date")
    lang = st.selectbox("🗣️ Report Language", ["Urdu", "Sindhi", "English", "Roman Urdu"])
    st.markdown("---")
    st.markdown("### 🌤️ Aaj Ka Mausam (Free Demo)")
    st.info("🌤️ Hyderabad: 32°C, Sunny\n☀️ Kaam ke liye best din hai!")

st.markdown("<div class='card'><b>⚡ ⚡ QUICK DEMO - Stage pe time bachao:</b> Neeche ek example dabao, pura DPR khud ban jayega. 👇</div>", unsafe_allow_html=True)
c1,c2,c3 = st.columns(3)
demo_text=""
if c1.button("🏠 Example 1\nPlaster"): demo_text="Aaj 12 mazdoor the, 500 sqft plaster hua, 8 bags cement lage. Cement 2 ghante late aya. Curing nahi hui."
if c2.button("🧱 Example 2\nBrick Wall"): demo_text="Aaj 9 inch ki deewar bani, 1500 bricks lagi, 10 mazdoor the. Steel ka kaam bhi hua. Koi delay nahi hua."
if c3.button("🏗️ Example 3\nSlab"): demo_text="Aaj slab ki shuttering hui, 15 mazdoor the, 1 mixer machine thi. Barish ki wajah se 3 ghante kaam ruka. Helmet kisi ne nahi pehna tha."
if demo_text:
    st.session_state['demo']=demo_text; st.success("✅ Example select ho gaya!")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["🎙️ NEW REPORT", "📄 AI DPR", "🧮 CALCULATOR", "📊 DASHBOARD", "ℹ️ ABOUT"])

with tab1:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("🎙️ Field Se Report Do")
    voice_text = st.text_area("✍️ Yahan Bolo / Likho:", value=st.session_state.get('demo',"Aaj 12 mazdoor the, 500 bricks ki deewar bani, plaster hua. Cement late aya."), height=110)
    st.markdown("**🎤 Voice Note:**")
    audio = st.file_uploader("Voice Upload Karo (MP3 / WAV)", type=["mp3","wav","m4a","ogg"])
    if audio: st.audio(audio)
    photos = st.file_uploader("📸 Site Photos (2-3) - Mobile Camera Se Direct", type=["jpg","png","jpeg"], accept_multiple_files=True)
    if photos:
        cols = st.columns(min(len(photos),3))
        for i,p in enumerate(photos): cols[i%3].image(Image.open(p), caption=f"📸 Photo {i+1}", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("<div class='card'><b>🦺 FREE - Safety Checklist (Tick Karo):</b></div>", unsafe_allow_html=True)
    s1,s2,s3 = st.columns(3)
    chk1 = s1.checkbox("🪖 Helmet Pehna?"); chk2 = s2.checkbox("🧤 Gloves Pehne?"); chk3 = s3.checkbox("💧 Curing Hui?")
    if not chk1: st.warning("⚠️ Helmet check karo!")
    if st.button("✨ DPR BANAO →", type="primary"):
        if offline_mode:
            with st.spinner("📴 Offline Mode me DPR ban raha hai..."):
                time.sleep(0.8); st.session_state['dpr']=make_offline_dpr(voice_text, site)
                st.success("✅ DPR Ban Gaya! (Backup Mode - Bina Internet)"); st.balloons()
        elif API_KEY:
            bar = st.progress(0)
            for i in range(100): time.sleep(0.01); bar.progress(i+1)
            try:
                with st.spinner("🤖 AI soch raha hai..."):
                    prompt = f"""You are Senior Site Engineer in Pakistan. Site:{site}, Engineer:{engineer}, Date:{date}, Lang:{lang}, Safety Helmet:{chk1}, Gloves:{chk2}, Curing:{chk3}
                    Transcript: {voice_text}
                    Extract JSON: {{"activities":[{{"activity":"...","quantity":"...","photo_match":"..."}}],"manpower":"...","equipment":"...","delays":["..."],"issues":["..."],"missing_info":["..."],"safety_flag":"...","progress_percent":0,"summary_urdu":"..."}} Only JSON."""
                    model = genai.GenerativeModel("gemini-2.0-flash")
                    inputs=[prompt]
                    if photos:
                        for p in photos: inputs.append(Image.open(p))
                    res=model.generate_content(inputs); txt=res.text.replace("```json","").replace("```","").strip()
                    st.session_state['dpr']=json.loads(txt); st.success("✅ DPR Ban Gaya! Tab 2 me dekho →"); st.balloons()
            except Exception as e:
                st.warning(f"⚠️ API fail ({e}). Auto Backup ON...")
                st.session_state['dpr']=make_offline_dpr(voice_text, site); st.success("✅ Backup se DPR Ban Gaya!")
        else: st.error("⚠️ Sidebar me API Key dalo YA Offline Mode ON karo!")

with tab2:
    if 'dpr' in st.session_state:
        d=st.session_state['dpr']
        st.markdown(f"<div class='metric-card'>📈 AAJ KI PROGRESS: {d.get('progress_percent',0)}% &nbsp;|&nbsp; 📍 {site} &nbsp;|&nbsp; 👷 {engineer}</div>", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        st.write("### 📝 Activities")
        st.dataframe(pd.DataFrame(d.get('activities',[])), use_container_width=True)
        col1,col2=st.columns(2)
        with col1: st.markdown(f"<div class='card'><b>👷 Manpower</b><br>{d.get('manpower')}<br><br><b>🚜 Equipment</b><br>{d.get('equipment')}<br><br><b>⚠️ Delays</b><br>{', '.join(d.get('delays',[]))}</div>", unsafe_allow_html=True)
        with col2: st.markdown(f"<div class='card'><b>❌ Issues</b><br>{', '.join(d.get('issues',[]))}<br><br><b>🔍 AI Ne Pakra - Missing Info</b><br>{', '.join(d.get('missing_info',[]))}<br><br><b>🦺 Safety</b><br>{d.get('safety_flag')}</div>", unsafe_allow_html=True)
        st.info(f"**🇵🇰 Urdu Summary:** {d.get('summary_urdu')}")
        cc1,cc2=st.columns(2)
        if cc1.button("📥 PDF Download"):
            pdf=FPDF(); pdf.add_page(); pdf.set_font("Arial","B",16); pdf.cell(0,10,"Daily Progress Report",ln=True,align="C")
            pdf.set_font("Arial","",12); pdf.multi_cell(0,10,f"Site: {site}\nEngineer: {engineer}\nDate: {date}\nManpower: {d.get('manpower')}\nDelays: {', '.join(d.get('delays',[]))}\nSummary: {d.get('summary_urdu')}")
            pdf.output("DPR.pdf")
            with open("DPR.pdf","rb") as f: st.download_button("⬇️ PDF Ab Download Karo", f, file_name="DPR.pdf")
        if cc2.button("📊 Excel / CSV Download"):
            pd.DataFrame(d.get('activities',[])).to_csv("DPR.csv", index=False)
            with open("DPR.csv","rb") as f: st.download_button("⬇️ CSV Download", f, file_name="DPR.csv")
        st.markdown("### ✅ Human Approval - AI Final Nahi Karta")
        status=st.radio("Manager:", ["⏳ Pending","✅ Approved","❌ Needs Correction"], horizontal=True)
        if st.button("💾 DPR Save Karo"):
            if 'history' not in st.session_state: st.session_state['history']=[]
            st.session_state['history'].append({"Date":str(date),"Site":site,"Progress":d.get('progress_percent',0),"Status":status})
            st.success(f"🎉 DPR {status} pe save ho gaya! Dashboard me dekho.")
    else: st.info("👆 Pehle Tab 1 se DPR banao. Ya upar Example dabao.")

with tab3:
    st.subheader("🧮 FREE - Material Calculator")
    st.markdown("<div class='card'>Civil ke formulas se - Bilkul Free, Offline bhi chalega!</div>", unsafe_allow_html=True)
    calc = st.selectbox("Kya Calculate Karna Hai?", ["🧱 Brick Wall - Bricks + Cement", "🏠 Plaster - Cement + Sand", "🧱 Slab - Cement Bags (M20)"])
    if "Brick" in calc:
        area = st.number_input("Wall Area (Sqft)", value=1000); bricks = int(area*13.5); cement_bags = int(area*0.25)
        st.markdown(f"<div class='green-card'>🧱 Bricks: {bricks:,} &nbsp;|&nbsp; Cement: {cement_bags} Bags</div>", unsafe_allow_html=True)
    elif "Plaster" in calc:
        area2 = st.number_input("Plaster Area (Sqft)", value=500); cement2 = int(area2*0.009); sand = round(area2*0.04,1)
        st.markdown(f"<div class='blue-card'>Cement: {cement2} Bags &nbsp;|&nbsp; Sand: {sand} Cft</div>", unsafe_allow_html=True)
    else:
        vol = st.number_input("Concrete Volume (m3)", value=10); bags = vol*8
        st.markdown(f"<div class='purple-card'>M20 Concrete: {int(bags)} Bags Cement</div>", unsafe_allow_html=True)
    st.markdown("<br><div class='card'><b>💰 Rate Estimator (Demo Rates - Hyderabad):</b><br>🧱 Cement: Rs 1,450 / Bag &nbsp;|&nbsp; 🧱 Bricks: Rs 18,000 / 1000 &nbsp;|&nbsp; 🏗️ Steel: Rs 260 / Kg<br><i>Note: Hackathon demo ke liye rates fixed hain, real app me live update hoga.</i></div>", unsafe_allow_html=True)

with tab4:
    st.subheader("📊 7 Din Ki Progress")
    df = pd.DataFrame({"Date":["12","13","14","15","16","17","18"],"Progress":[10,22,35,40,58,65,72]})
    st.bar_chart(df.set_index("Date"), color="#FF6B35")
    st.dataframe(df, use_container_width=True)
    if 'history' in st.session_state and st.session_state['history']:
        st.subheader("📂 Saved DPR History")
        st.dataframe(pd.DataFrame(st.session_state['history']), use_container_width=True)
    st.markdown("<div class='card'>💰 <b>Time Saved:</b> Roz 1.5 ghanta → 10 minute &nbsp;|&nbsp; 📸 <b>Photo Proof:</b> 100% &nbsp;|&nbsp; ⚠️ <b>Delays Pakre:</b> 4</div>", unsafe_allow_html=True)
    quotes = ["🏆 Jeetne wali team wohi jo demo me rukti nahi!", "💪 Civil + AI = Unstoppable!", "🚀 Tumhara project sab se real hai!"]
    st.success(random.choice(quotes))

with tab5:
    st.markdown("""
    <div class='card'>
    <h3>👥 Team - Civil Engineering & Construction Management</h3>
    Humne ye app is liye banaya kyunki humne site pe khud ye problem dekhi hai.<br>
    Engineer Urdu me bolta hai, office ko English DPR chahiye. Photos WhatsApp pe gum ho jati hain.<br><br>
    <b>✨ Features - Sab FREE:</b><br>
    ✅ Multilingual (Urdu / Sindhi / English) 🗣️<br>
    ✅ Photo + AI Validation 📸<br>
    ✅ Safety Checklist 🦺<br>
    ✅ PDF + CSV Export 📥<br>
    ✅ Material Calculator 🧮<br>
    ✅ Rate Estimator 💰<br>
    ✅ Offline Backup Mode 📴<br>
    ✅ Mobile Friendly 📱<br>
    ✅ Human Approval ✅<br>
    ✅ DPR History 📂<br><br>
    <b>🎯 Problem:</b> 1.5 ghanta manual reporting<br>
    <b>💡 Solution:</b> 2 minute me AI DPR<br>
    <b>🏆 Impact:</b> Time bachega, dispute khatam, record perfect
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<div style='text-align:center; font-size:40px;'>🏗️ 🇵🇰 🚀 🏆</div>", unsafe_allow_html=True)
