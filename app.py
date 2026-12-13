
from flask import Flask, request, render_template_string, jsonify
import re
from datetime import datetime

app = Flask(__name__)

HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>JobShield AI | Job Scam Detector</title>
<style>
:root {
 --bg:#08111f;--panel:#111e30;--panel2:#172840;
 --text:#eef5ff;--muted:#9aabc1;--blue:#38a5ff;
 --green:#20d69a;--red:#ff6275;--border:#263a54;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);
 font-family:Arial,sans-serif;line-height:1.6}
header{padding:18px 6%;display:flex;justify-content:space-between;
 align-items:center;border-bottom:1px solid var(--border)}
.logo{font-size:23px;font-weight:bold;color:#fff}
.logo span{color:var(--blue)}
.tag{color:var(--green);font-size:12px}
.hero{text-align:center;padding:42px 15px 25px}
.hero h1{font-size:35px;margin:0 0 8px}
.hero h1 span{color:var(--blue)}
.hero p{color:var(--muted);max-width:650px;margin:auto}
.container{max-width:1050px;margin:auto;padding:20px}
.card{background:var(--panel);border:1px solid var(--border);
 border-radius:15px;padding:23px;margin-bottom:20px}
.card h2{margin-top:0;font-size:20px}
label{display:block;font-size:13px;color:#c6d4e7;margin:14px 0 6px}
input,textarea{width:100%;padding:13px;background:#091626;
 border:1px solid var(--border);border-radius:9px;
 color:white;font-size:14px;outline:none}
input:focus,textarea:focus{border-color:var(--blue)}
textarea{min-height:150px;resize:vertical}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}
button{border:0;padding:13px 19px;border-radius:9px;
 cursor:pointer;font-weight:bold;font-size:14px}
.primary{background:var(--blue);color:#061426;width:100%;margin-top:20px}
.secondary{background:var(--panel2);color:white;border:1px solid var(--border)}
.buttons{display:flex;gap:10px;flex-wrap:wrap;margin-top:15px}
.small{font-size:12px;color:var(--muted)}
.hidden{display:none}
.result{margin-top:25px}
.scorebox{text-align:center;padding:25px;background:var(--panel2);
 border-radius:12px}
.score{font-size:58px;font-weight:bold}
.status{font-size:20px;font-weight:bold}
.bar{height:10px;background:#273b54;border-radius:20px;overflow:hidden;margin:15px 0}
.fill{height:100%;width:0;background:var(--red);transition:width .5s}
ul{padding-left:22px}
li{margin:7px 0}
.flag{padding:9px 12px;border-radius:8px;background:#1b3048;
 margin:8px 0;font-size:13px}
.good{border-left:4px solid var(--green)}
.bad{border-left:4px solid var(--red)}
.info{border-left:4px solid var(--blue)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:15px}
footer{text-align:center;padding:30px;color:var(--muted);font-size:12px}
#history{color:var(--muted);font-size:13px}
@media(max-width:650px){
 .grid,.two{grid-template-columns:1fr}
 .hero h1{font-size:28px}
 header{padding:15px}
 .container{padding:12px}
 .card{padding:16px}
}
</style>
</head>
<body>

<header>
 <div class="logo">🛡️ JobShield <span>AI</span></div>
 <div class="tag">● SMART JOB SAFETY</div>
</header>

<section class="hero">
 <h1>Detect Fake Jobs with <span>AI</span></h1>
 <p>Analyze job offers, identify recruitment scams and protect
 yourself from fraudulent employment opportunities.</p>
</section>

<div class="container">

<div class="card">
 <h2>🔍 Job Analysis</h2>
 <p class="small">Enter the available job information below.</p>

 <div class="grid">
  <div>
   <label>Job Title</label>
   <input id="title" placeholder="e.g. Software Developer">
  </div>
  <div>
   <label>Company Name</label>
   <input id="company" placeholder="e.g. ABC Technologies">
  </div>
  <div>
   <label>Recruiter Email</label>
   <input id="email" placeholder="recruiter@example.com">
  </div>
  <div>
   <label>Job Website / URL</label>
   <input id="url" placeholder="https://company.com/jobs">
  </div>
  <div>
   <label>Monthly Salary (optional)</label>
   <input id="salary" placeholder="e.g. 150000">
  </div>
  <div>
   <label>Job Location</label>
   <input id="location" placeholder="e.g. Bengaluru">
  </div>
 </div>

 <label>Full Job Description / Message</label>
 <textarea id="description"
 placeholder="Paste the complete job advertisement, WhatsApp message or email here..."></textarea>

 <div class="buttons">
  <button class="secondary" onclick="sample()">Try Sample Job</button>
  <button class="secondary" onclick="clearForm()">Clear Form</button>
 </div>

 <button class="primary" onclick="analyze()">🔍 ANALYZE JOB NOW</button>
 <p class="small">Your entered information is analyzed locally by
 this demo. Avoid pasting passwords, OTPs or sensitive personal data.</p>
</div>

<div id="result" class="result hidden">
 <div class="card">
  <h2>📊 Analysis Results</h2>
  <div class="scorebox">
   <div class="small">FAKE JOB RISK SCORE</div>
   <div class="score" id="score">0%</div>
   <div class="status" id="status"></div>
   <div class="bar"><div class="fill" id="fill"></div></div>
   <div class="small" id="summary"></div>
  </div>
  <div class="two" style="margin-top:20px">
   <div>
    <h3>🚨 Red Flags</h3>
    <div id="redflags"></div>
   </div>
   <div>
    <h3>✅ Positive Signals</h3>
    <div id="greenflags"></div>
   </div>
  </div>
 </div>

 <div class="card">
  <h2>🧠 Detailed Safety Recommendations</h2>
  <div id="advice"></div>
  <div class="buttons">
   <button class="secondary" onclick="copyReport()">📋 Copy Report</button>
   <button class="secondary" onclick="downloadReport()">⬇ Download Report</button>
  </div>
 </div>
</div>

<div class="card">
 <h2>📚 Job Safety Checklist</h2>
 <div class="flag good">✓ Verify the company through its official website.</div>
 <div class="flag good">✓ Check whether the recruiter uses an official company email.</div>
 <div class="flag good">✓ Read the employment contract carefully.</div>
 <div class="flag bad">✗ Never pay registration or interview fees.</div>
 <div class="flag bad">✗ Never share OTPs, passwords or banking PINs.</div>
 <div class="flag bad">✗ Be careful with unrealistic salary promises.</div>
</div>

<div class="card">
 <h2>🕘 Recent Analysis History</h2>
 <div id="history">No analysis yet.</div>
 <button class="secondary" onclick="clearHistory()">Clear History</button>
</div>

<div class="card">
 <h2>ℹ️ About JobShield AI</h2>
 <p class="small">JobShield AI is an educational job-safety tool.
 It uses text-based rules and risk indicators to identify suspicious
 recruitment patterns. It does not verify company registration,
 recruiter identity or live website reputation.</p>
</div>
</div>

<footer>
 JobShield AI © 2026 | Stay Alert. Stay Safe.<br>
 Built for educational purposes.
</footer>

<script>
let lastReport = "";

function sample(){
 document.getElementById("title").value="Work From Home Executive";
 document.getElementById("company").value="Global Hiring Services";
 document.getElementById("email").value="globalhiring@gmail.com";
 document.getElementById("url").value="http://example.com";
 document.getElementById("salary").value="150000";
 document.getElementById("location").value="Remote";
 document.getElementById("description").value=
 "Congratulations! You are selected without an interview. Earn 150000 per month working from home. Pay 2500 registration fee immediately to confirm your job. Limited vacancies! Send your Aadhaar, bank details and OTP for verification.";
}

function clearForm(){
 ["title","company","email","url","salary","location","description"]
 .forEach(id=>document.getElementById(id).value="");
 document.getElementById("result").classList.add("hidden");
}

function addFlag(container,text,type){
 let div=document.createElement("div");
 div.className="flag "+type;
 div.textContent=text;
 document.getElementById(container).appendChild(div);
}

async function analyze(){
 const data={
 title:document.getElementById("title").value,
 company:document.getElementById("company").value,
 email:document.getElementById("email").value,
 url:document.getElementById("url").value,
 salary:document.getElementById("salary").value,
 location:document.getElementById("location").value,
 description:document.getElementById("description").value
 };

 if(!data.description.trim() && !data.title.trim()){
  alert("Please enter a job title or job description.");
  return;
 }

 const btn=document.querySelector(".primary");
 btn.disabled=true;
 btn.textContent="Analyzing...";

 try{
  const response=await fetch("/analyze",{
   method:"POST",
   headers:{"Content-Type":"application/json"},
   body:JSON.stringify(data)
  });
  const result=await response.json();
  showResult(result,data);
 }catch(e){
  alert("Could not connect to the analysis server.");
 }finally{
  btn.disabled=false;
  btn.textContent="🔍 ANALYZE JOB NOW";
 }
}

function showResult(r,d){
 document.getElementById("result").classList.remove("hidden");
 document.getElementById("score").textContent=r.score+"%";
 document.getElementById("status").textContent=r.status;
 document.getElementById("status").style.color=
 r.score>=60?"#ff6275":r.score>=30?"#ffc46a":"#20d69a";
 document.getElementById("score").style.color=
 r.score>=60?"#ff6275":r.score>=30?"#ffc46a":"#20d69a";
 document.getElementById("fill").style.width=r.score+"%";
 document.getElementById("summary").textContent=r.summary;

 ["redflags","greenflags","advice"].forEach(
  id=>document.getElementById(id).replaceChildren()
 );

 r.red_flags.forEach(x=>addFlag("redflags","⚠ "+x,"bad"));
 if(!r.red_flags.length) addFlag("redflags","No obvious red flags detected.","good");
 r.green_flags.forEach(x=>addFlag("greenflags","✓ "+x,"good"));
 if(!r.green_flags.length) addFlag("greenflags","No strong positive signals detected.","info");
 r.advice.forEach(x=>addFlag("advice","→ "+x,"info"));

 lastReport=
 "JOBSHIELD AI REPORT\n"+
 "Company: "+(d.company||"Not provided")+"\n"+
 "Job: "+(d.title||"Not provided")+"\n"+
 "Risk Score: "+r.score+"%\n"+
 "Assessment: "+r.status+"\n\n"+
 "RED FLAGS:\n"+r.red_flags.join("\n")+
 "\n\nPOSITIVE SIGNALS:\n"+r.green_flags.join("\n")+
 "\n\nRECOMMENDATIONS:\n"+r.advice.join("\n")+
 "\n\nNote: Automated preliminary assessment, not proof of fraud.";

 let history=JSON.parse(localStorage.getItem("jobHistory")||"[]");
 history.unshift({
  company:d.company||"Unknown",
  job:d.title||"Untitled",
  score:r.score,
  date:new Date().toLocaleString()
 });
 localStorage.setItem("jobHistory",JSON.stringify(history.slice(0,10)));
 showHistory();

 document.getElementById("result").scrollIntoView({behavior:"smooth"});
}

function showHistory(){
 let h=JSON.parse(localStorage.getItem("jobHistory")||"[]");
 let box=document.getElementById("history");
 box.replaceChildren();
 if(!h.length){box.textContent="No analysis yet.";return;}
 h.forEach(x=>{
  let p=document.createElement("p");
  p.textContent=x.date+" | "+x.company+" | "+x.job+" | Risk: "+x.score+"%";
  box.appendChild(p);
 });
}

function clearHistory(){
 localStorage.removeItem("jobHistory");
 showHistory();
}

function copyReport(){
 if(!lastReport)return;
 navigator.clipboard.writeText(lastReport)
 .then(()=>alert("Report copied!"))
 .catch(()=>alert("Copy not supported by this browser."));
}

function downloadReport(){
 if(!lastReport)return;
 let blob=new Blob([lastReport],{type:"text/plain"});
 let a=document.createElement("a");
 a.href=URL.createObjectURL(blob);
 a.download="JobShield_Report.txt";
 a.click();
 URL.revokeObjectURL(a.href);
}

showHistory();
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/analyze", methods=["POST"])
def analyze():
    d = request.get_json() or {}

    title = str(d.get("title", "")).lower()
    company = str(d.get("company", "")).lower()
    email = str(d.get("email", "")).lower()
    url = str(d.get("url", "")).lower()
    salary = str(d.get("salary", "")).lower()
    location = str(d.get("location", "")).lower()
    desc = str(d.get("description", "")).lower()

    text = " ".join([title, company, email, url,
                     salary, location, desc])

    score = 0
    red = []
    green = []
    advice = []

    def flag(points, message):
        nonlocal score
        score += points
        red.append(message)

    # 1. Registration or payment scam
    if re.search(r'\b(registration fee|joining fee|processing fee|'
                 r'interview fee|training fee|security deposit|'
                 r'pay.*fee|payment required)\b', text):
        flag(30, "Job appears to request payment or a recruitment fee.")
        advice.append("Do not pay money to obtain a job.")

    # 2. Sensitive information requests
    if re.search(r'\b(otp|bank pin|password|atm pin|'
                 r'card cvv|net banking password)\b', desc):
        flag(30, "The message mentions highly sensitive financial or account information.")
        advice.append("Never share OTPs, passwords, PINs or card security details.")

    if re.search(r'\b(aadhaar|pan card|bank details|passport copy)\b', desc):
        flag(12, "The advertisement requests sensitive identity or financial details.")
        advice.append("Verify the employer before sharing identity documents.")

    # 3. Unrealistic salary promises
    if re.search(r'\b(earn|salary|income)\b.{0,40}'
                 r'\b(50000|100000|150000|200000|500000|'
                 r'1 lakh|2 lakh)\b', desc):
        flag(12, "High income promises may be unrealistic for the described role.")

    # 4. Urgency and pressure
    if re.search(r'\b(urgent|immediately|limited vacancies|'
                 r'last chance|apply now|today only|'
                 r'act fast|within 1 hour)\b', desc):
        flag(10, "Urgent language or pressure to act quickly.")
        advice.append("Take time to verify the offer before responding.")

    # 5. No interview selection
    if re.search(r'\b(no interview|without interview|'
                 r'direct selection|selected immediately)\b', desc):
        flag(12, "Claims of selection without a proper interview.")

    # 6. Free work or easy money claims
    if re.search(r'\b(no experience.*high salary|'
                 r'easy money|guaranteed income|'
                 r'earn money instantly)\b', desc):
        flag(10, "Unusually easy income or guaranteed earning claims.")

    # 7. Suspicious recruiter email
    if email:
        if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
            flag(10, "Recruiter email format looks invalid.")
        elif email.endswith(("@gmail.com", "@yahoo.com",
                             "@hotmail.com", "@outlook.com")):
            flag(7, "Recruiter uses a free email provider instead of a company domain.")
            advice.append("Check the recruiter's identity through the company's official contact details.")
        else:
            green.append("Recruiter email uses a custom domain. This alone does not prove authenticity.")

    # 8. Suspicious website
    if url:
        if not url.startswith("https://"):
            flag(8, "Job website does not use HTTPS or has no secure URL.")
        if re.search(r'\b(bit\.ly|tinyurl\.com|'
                     r'cutt\.ly|shorturl\.at)\b', url):
            flag(12, "Shortened website URL hides the destination.")
            advice.append("Avoid unknown shortened links.")

    # 9. No company details
    if not company.strip():
        flag(5, "Company name is missing.")
        advice.append("Find the actual employer's registered name.")

    # 10. Vague job description
    if len(desc.strip()) < 80:
        flag(7, "Job description contains very little information.")
        advice.append("Ask for a detailed job description and written employment terms.")
    else:
        green.append("A job description with substantial text was provided.")

    # 11. Work-from-home claim
    if re.search(r'\b(work from home|work remotely|'
                 r'remote job|online job)\b', desc):
        if re.search(r'\b(no work|no skills|easy task|'
                     r'earn daily|daily payment)\b', desc):
            flag(10, "Remote-work offer combines easy-money claims with limited work details.")
        else:
            green.append("Remote work is mentioned; verify the employer and actual duties.")

    # 12. Fake guarantee claims
    if re.search(r'\b(100% guaranteed job|guaranteed placement|'
                 r'job guaranteed|assured job)\b', desc):
        flag(12, "Guaranteed employment claims require careful verification.")

    # 13. Generic greetings
    if re.search(r'\b(dear candidate|dear applicant|'
                 r'congratulations dear)\b', desc):
        flag(5, "Generic recruitment message with little personalized information.")

    # 14. Suspicious requests to contact privately
    if re.search(r'\b(whatsapp only|telegram only|'
                 r'contact on telegram|message on whatsapp)\b', desc):
        flag(8, "Recruitment communication is directed to private messaging channels.")

    # 15. Positive signals
    if company and re.search(r'\b(job description|responsibilities|'
                             r'requirements|qualifications|experience)\b', desc):
        green.append("Company name and role-related information are provided.")

    if len(desc.strip()) >= 200:
        green.append("Detailed advertisement text is available.")

    score = min(score, 100)

    if score >= 60:
        status = "HIGH RISK - SUSPICIOUS JOB"
        summary = "Multiple warning signs detected. Avoid proceeding until independently verified."
    elif score >= 30:
        status = "MEDIUM RISK - NEEDS VERIFICATION"
        summary = "Some warning signs were found. Verify the company and recruiter carefully."
    else:
        status = "LOW DETECTED RISK - NOT VERIFIED"
        summary = "Few warning signs were detected. This does not establish that the job is genuine."

    advice.append("Visit the company's official website independently.")
    advice.append("Confirm the vacancy through an official HR contact.")
    advice.append("Never share OTPs, passwords or banking PINs.")
    advice.append("Do not install unknown apps or open suspicious attachments.")

    return jsonify({
        "score": score,
        "status": status,
        "summary": summary,
        "red_flags": red,
        "green_flags": green,
        "advice": advice
    })


if __name__ == "__main__":
    print("=" * 45)
    print("       JOBSHIELD AI IS RUNNING")
    print("       Open http://127.0.0.1:5000")
    print("=" * 45)
    app.run(host="127.0.0.1", port=5000, debug=False)
