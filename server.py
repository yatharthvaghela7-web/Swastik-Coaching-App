import os, uuid, hmac, hashlib
from datetime import datetime, timedelta, timezone
from typing import Optional, Literal, List
from pathlib import Path

import bcrypt
import jwt
from dotenv import load_dotenv
from fastapi import FastAPI, APIRouter, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, EmailStr

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "swastik_education")
JWT_SECRET = os.getenv("JWT_SECRET", "")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_MIN = int(os.getenv("ACCESS_TOKEN_MINUTES", "1440"))
RZP_KEY_ID = os.getenv("RAZORPAY_KEY_ID", "")
RZP_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET", "")
RZP_WEBHOOK_SECRET = os.getenv("RAZORPAY_WEBHOOK_SECRET", "")

client = AsyncIOMotorClient(MONGO_URL)
db = client[DB_NAME]

app = FastAPI(title="Swastik Education API", version="1.0.0")
api = APIRouter(prefix="/api")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[x.strip() for x in os.getenv("CORS_ORIGINS", "*").split(",") if x.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

try:
    import razorpay
    rzp = razorpay.Client(auth=(RZP_KEY_ID, RZP_KEY_SECRET)) if RZP_KEY_ID and RZP_KEY_SECRET else None
except Exception:
    rzp = None

Medium = Literal["English", "Gujarati"]
Standard = Literal["Std 5","Std 6","Std 7","Std 8","Std 9","Std 10","Std 11 Commerce","Std 12 Commerce"]
Role = Literal["admin","teacher","student","parent"]

def now():
    return datetime.now(timezone.utc)

def uid():
    return str(uuid.uuid4())

def hash_pw(p):
    return bcrypt.hashpw(p.encode(), bcrypt.gensalt()).decode()

def check_pw(p, h):
    try: return bcrypt.checkpw(p.encode(), h.encode())
    except Exception: return False

def token_for(u):
    return jwt.encode({
        "sub": u["id"], "role": u["role"], "iat": now(),
        "exp": now() + timedelta(minutes=ACCESS_MIN)
    }, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def current_user(request: Request):
    auth = request.headers.get("Authorization","")
    if not auth.startswith("Bearer "):
        raise HTTPException(401, "Missing bearer token")
    try:
        payload = jwt.decode(auth.split(" ",1)[1], JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError:
        raise HTTPException(401, "Invalid or expired token")
    u = await db.users.find_one({"id": payload.get("sub")}, {"_id":0})
    if not u or u.get("disabled"):
        raise HTTPException(401, "User not found")
    return u

def roles(*allowed):
    async def dep(u=Depends(current_user)):
        if u["role"] not in allowed: raise HTTPException(403, "Insufficient permissions")
        return u
    return dep

class Login(BaseModel):
    email: EmailStr
    password: str

class StudentIn(BaseModel):
    name: str; email: EmailStr; password: str="student123"; phone: str=""
    medium: Medium="Gujarati"; standard: Standard="Std 12 Commerce"; division: str="A"
    parent_name: str=""; parent_phone: str=""; parent_email: Optional[EmailStr]=None; parent_password: str="parent123"; photo_url: str=""

class TeacherIn(BaseModel):
    name: str; email: EmailStr; password: str="teacher123"; phone: str=""
    subjects: List[str]=[]; assigned_classes: List[dict]=[]

class AttendanceBulk(BaseModel):
    medium: Medium; standard: Standard; division: str; date: str
    records: List[dict]

class FeeStructure(BaseModel):
    medium: Medium; standard: Standard; total_amount: int; academic_year: str="2026-27"

class TimetableIn(BaseModel):
    medium: Medium; standard: Standard; division: str; day: str
    time: str; subject: str; teacher: str; classroom: str

class TestIn(BaseModel):
    medium: Medium; standard: Standard; division: str
    subject: str; test_name: str; date: str; total_marks: int; passing_marks: int

class ResultIn(BaseModel):
    test_id: str; student_id: str; obtained_marks: int

class HomeworkIn(BaseModel):
    medium: Medium; standard: Standard; division: str
    subject: str; title: str; description: str; due_date: str

class MaterialIn(BaseModel):
    medium: Medium; standard: Standard; subject: str
    title: str; description: str=""; file_url: str=""

class NoticeIn(BaseModel):
    title: str; body: str; target: str="all"
    medium: Optional[Medium]=None; standard: Optional[Standard]=None; division: Optional[str]=None

class EnquiryIn(BaseModel):
    student_name: str; parent_name: str; mobile: str
    medium: Medium; standard: Standard; preferred_batch: str=""; message: str=""

class PaymentOrderIn(BaseModel):
    amount_rupees: int

class PaymentVerifyIn(BaseModel):
    razorpay_order_id: str; razorpay_payment_id: str; razorpay_signature: str

@api.get("/health")
async def health():
    try:
        await db.command("ping")
        return {"ok":True,"database":"connected"}
    except Exception as e:
        return {"ok":False,"database":"error","detail":str(e)}

@api.post("/auth/login")
async def login(b: Login):
    u = await db.users.find_one({"email":b.email.lower()}, {"_id":0})
    if not u or not check_pw(b.password,u["password_hash"]):
        raise HTTPException(401,"Invalid email or password")
    public = {k:v for k,v in u.items() if k!="password_hash"}
    return {"access_token":token_for(u),"user":public}

@api.get("/auth/me")
async def me(u=Depends(current_user)):
    return {k:v for k,v in u.items() if k!="password_hash"}

@api.post("/enquiries")
async def enquiry(b: EnquiryIn):
    d=b.model_dump(); d.update(id=uid(),status="new",created_at=now().isoformat())
    await db.enquiries.insert_one(d)
    return {"ok":True,"id":d["id"]}

@api.get("/enquiries")
async def enquiries(u=Depends(roles("admin"))):
    return await db.enquiries.find({},{"_id":0}).sort("created_at",-1).to_list(500)

@api.patch("/enquiries/{eid}")
async def enquiry_update(eid: str, body: dict, u=Depends(roles("admin"))):
    await db.enquiries.update_one({"id":eid},{"$set":{"status":body.get("status","contacted")}})
    return {"ok":True}

@api.post("/students")
async def create_student(b: StudentIn,u=Depends(roles("admin"))):
    email=b.email.lower()
    if await db.users.find_one({"email":email}): raise HTTPException(409,"Email already exists")
    if b.parent_email and await db.users.find_one({"email":b.parent_email.lower()}): raise HTTPException(409,"Parent email already exists")
    sid=uid()
    d=b.model_dump(); d.update(id=sid,email=email,created_at=now().isoformat())
    await db.students.insert_one(d)
    await db.users.insert_one({"id":sid,"email":email,"name":b.name,"role":"student",
        "phone":b.phone,"student_id":sid,"password_hash":hash_pw(b.password),"disabled":False})
    if b.parent_email:
        pemail=b.parent_email.lower()
        await db.users.insert_one({"id":uid(),"email":pemail,"name":b.parent_name or "Parent",
            "role":"parent","phone":b.parent_phone,"student_id":sid,"password_hash":hash_pw(b.parent_password),"disabled":False})
    return {"ok":True,"id":sid}

@api.get("/students")
async def students(medium:Optional[str]=None,standard:Optional[str]=None,division:Optional[str]=None,q:Optional[str]=None,u=Depends(current_user)):
    if u["role"] == "student":
        return await db.students.find({"id": u["id"]},{"_id":0}).to_list(1)
    if u["role"] == "parent":
        sid = u.get("student_id")
        return await db.students.find({"id": sid},{"_id":0}).to_list(1) if sid else []
    query={}
    if medium: query["medium"]=medium
    if standard: query["standard"]=standard
    if division: query["division"]=division
    if q: query["name"]={"$regex":q,"$options":"i"}
    return await db.students.find(query,{"_id":0}).sort("name",1).to_list(1000)

@api.get("/students/{sid}")
async def student(sid:str,u=Depends(current_user)):
    if u["role"]=="student" and u["id"]!=sid: raise HTTPException(403,"Access denied")
    if u["role"]=="parent" and u.get("student_id")!=sid: raise HTTPException(403,"Access denied")
    d=await db.students.find_one({"id":sid},{"_id":0})
    if not d: raise HTTPException(404,"Student not found")
    return d

@api.delete("/students/{sid}")
async def delete_student(sid:str,u=Depends(roles("admin"))):
    await db.students.delete_one({"id":sid}); await db.users.delete_one({"id":sid})
    return {"ok":True}

@api.post("/teachers")
async def create_teacher(b:TeacherIn,u=Depends(roles("admin"))):
    email=b.email.lower()
    if await db.users.find_one({"email":email}): raise HTTPException(409,"Email already exists")
    tid=uid(); d=b.model_dump(); d.update(id=tid,email=email,created_at=now().isoformat())
    await db.teachers.insert_one(d)
    await db.users.insert_one({"id":tid,"email":email,"name":b.name,"role":"teacher",
        "phone":b.phone,"password_hash":hash_pw(b.password),"disabled":False})
    return {"ok":True,"id":tid}

@api.get("/teachers")
async def teachers(u=Depends(roles("admin","teacher"))):
    return await db.teachers.find({}, {"_id":0}).sort("name",1).to_list(500)

@api.post("/attendance/bulk")
async def attendance(b:AttendanceBulk,u=Depends(roles("admin","teacher"))):
    for r in b.records:
        key={"student_id":r["student_id"],"date":b.date}
        await db.attendance.update_one(key,{"$set":{**key,"status":r["status"],
            "medium":b.medium,"standard":b.standard,"division":b.division,
            "marked_by":u["id"],"marked_at":now().isoformat()}},upsert=True)
    return {"ok":True,"count":len(b.records)}

@api.get("/attendance/student/{sid}")
async def student_attendance(sid:str,u=Depends(current_user)):
    if u["role"]=="student" and u["id"]!=sid: raise HTTPException(403,"Access denied")
    if u["role"]=="parent" and u.get("student_id")!=sid: raise HTTPException(403,"Access denied")
    docs=await db.attendance.find({"student_id":sid},{"_id":0}).sort("date",-1).to_list(1000)
    total=len(docs); present=sum(x["status"]=="Present" for x in docs)
    return {"records":docs,"total":total,"present":present,
            "absent":sum(x["status"]=="Absent" for x in docs),
            "leave":sum(x["status"]=="Leave" for x in docs),
            "percentage":round(present/total*100,1) if total else 0}

@api.post("/fees/structure")
async def fee_structure(b:FeeStructure,u=Depends(roles("admin"))):
    key={"medium":b.medium,"standard":b.standard,"academic_year":b.academic_year}
    await db.fee_structures.update_one(key,{"$set":{**key,"total_amount":b.total_amount,"id":uid()}},upsert=True)
    return {"ok":True}

@api.get("/fees/me")
async def my_fees(u=Depends(current_user)):
    sid=u.get("student_id") or (u["id"] if u["role"]=="student" else None)
    if not sid: return {"ledgers":[],"payments":[]}
    return {
        "ledgers":await db.fee_ledgers.find({"student_id":sid},{"_id":0}).to_list(50),
        "payments":await db.payments.find({"student_id":sid,"status":"paid"},{"_id":0}).sort("created_at",-1).to_list(100)
    }

@api.get("/fees/summary")
async def fee_summary(u=Depends(roles("admin"))):
    ls=await db.fee_ledgers.find({},{"_id":0}).to_list(5000)
    total=sum(x.get("total_amount",0) for x in ls); paid=sum(x.get("paid_amount",0) for x in ls)
    return {"total_billed":total,"total_collected":paid,"pending":total-paid}

@api.post("/payments/order")
async def payment_order(b:PaymentOrderIn,u=Depends(current_user)):
    sid=u.get("student_id") or (u["id"] if u["role"]=="student" else None)
    if not sid: raise HTTPException(400,"No student linked")
    amount=b.amount_rupees*100
    local_id=uid(); rzp_id=None
    if rzp:
        try:
            order=rzp.order.create({"amount":amount,"currency":"INR","receipt":"swastik_"+local_id[:8],"payment_capture":1})
            rzp_id=order["id"]
        except Exception: pass
    d={"id":local_id,"student_id":sid,"amount_rupees":b.amount_rupees,"amount_paise":amount,
       "currency":"INR","razorpay_order_id":rzp_id,"status":"created","created_at":now().isoformat()}
    await db.payments.insert_one(d)
    return {"order_id":local_id,"razorpay_order_id":rzp_id,"amount":amount,"currency":"INR",
            "key_id":RZP_KEY_ID,"gateway_enabled":bool(rzp)}

@api.post("/payments/verify")
async def payment_verify(b:PaymentVerifyIn,u=Depends(current_user)):
    if not RZP_KEY_SECRET: raise HTTPException(400,"Payment gateway not configured")
    order=await db.payments.find_one({"razorpay_order_id":b.razorpay_order_id})
    if not order: raise HTTPException(404,"Order not found")
    msg=f"{b.razorpay_order_id}|{b.razorpay_payment_id}".encode()
    expected=hmac.new(RZP_KEY_SECRET.encode(),msg,hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected,b.razorpay_signature): raise HTTPException(400,"Invalid signature")
    await db.payments.update_one({"id":order["id"]},{"$set":{"razorpay_payment_id":b.razorpay_payment_id,
        "status":"paid","paid_date":now().strftime("%Y-%m-%d"),"paid_at":now().isoformat()}})
    return {"ok":True,"receipt_id":order["id"]}

@api.post("/payments/manual")
async def manual_payment(body:dict,u=Depends(roles("admin"))):
    sid=body["student_id"]; amount=int(body["amount_rupees"]); pid=uid()
    d={"id":pid,"student_id":sid,"amount_rupees":amount,"amount_paise":amount*100,
       "currency":"INR","status":"paid","method":"offline","paid_date":now().strftime("%Y-%m-%d"),
       "paid_at":now().isoformat(),"created_at":now().isoformat(),"recorded_by":u["id"]}
    await db.payments.insert_one(d)
    ledger=await db.fee_ledgers.find_one({"student_id":sid},sort=[("created_at",-1)])
    if ledger: await db.fee_ledgers.update_one({"id":ledger["id"]},{"$inc":{"paid_amount":amount}})
    return {"ok":True,"id":pid}

@api.get("/timetable")
async def timetable(medium:Optional[str]=None,standard:Optional[str]=None,division:Optional[str]=None,u=Depends(current_user)):
    q={}
    if medium:q["medium"]=medium
    if standard:q["standard"]=standard
    if division:q["division"]=division
    return await db.timetable.find(q,{"_id":0}).sort([("day",1),("time",1)]).to_list(500)

@api.post("/timetable")
async def timetable_create(b:TimetableIn,u=Depends(roles("admin","teacher"))):
    d=b.model_dump(); d["id"]=uid(); await db.timetable.insert_one(d); return {"ok":True,"id":d["id"]}

@api.get("/tests")
async def tests(u=Depends(current_user)):
    q={}
    if u["role"] in ("student","parent"):
        sid=u.get("student_id") or (u["id"] if u["role"]=="student" else None)
        st=await db.students.find_one({"id":sid},{"_id":0}) if sid else None
        if st: q={"medium":st.get("medium"),"standard":st.get("standard"),"division":st.get("division")}
    return await db.tests.find(q,{"_id":0}).sort("date",-1).to_list(500)

@api.post("/tests")
async def test_create(b:TestIn,u=Depends(roles("admin","teacher"))):
    d=b.model_dump();d["id"]=uid();await db.tests.insert_one(d);return {"ok":True,"id":d["id"]}

@api.get("/results/{sid}")
async def results(sid:str,u=Depends(current_user)):
    if u["role"]=="student" and u["id"]!=sid: raise HTTPException(403,"Access denied")
    if u["role"]=="parent" and u.get("student_id")!=sid: raise HTTPException(403,"Access denied")
    return await db.results.find({"student_id":sid},{"_id":0}).sort("test_id",-1).to_list(500)

@api.post("/results")
async def result_create(b:ResultIn,u=Depends(roles("admin","teacher"))):
    d=b.model_dump();d["id"]=uid();await db.results.update_one({"test_id":b.test_id,"student_id":b.student_id},{"$set":d},upsert=True);return {"ok":True}

@api.get("/homework")
async def homework(u=Depends(current_user)):
    return await db.homework.find({},{"_id":0}).sort("due_date",1).to_list(500)

@api.post("/homework")
async def homework_create(b:HomeworkIn,u=Depends(roles("admin","teacher"))):
    d=b.model_dump();d["id"]=uid();await db.homework.insert_one(d);return {"ok":True,"id":d["id"]}

@api.get("/materials")
async def materials(u=Depends(current_user)):
    return await db.materials.find({},{"_id":0}).sort("title",1).to_list(500)

@api.post("/materials")
async def material_create(b:MaterialIn,u=Depends(roles("admin","teacher"))):
    d=b.model_dump();d["id"]=uid();await db.materials.insert_one(d);return {"ok":True,"id":d["id"]}

@api.get("/notices")
async def notices(u=Depends(current_user)):
    return await db.notices.find({},{"_id":0}).sort("created_at",-1).to_list(500)

@api.post("/notices")
async def notice_create(b:NoticeIn,u=Depends(roles("admin","teacher"))):
    d=b.model_dump();d["id"]=uid();d["created_at"]=now().isoformat();await db.notices.insert_one(d);return {"ok":True,"id":d["id"]}

@api.get("/dashboard")
async def dashboard(u=Depends(current_user)):
    role=u["role"]
    if role=="admin":
        return {"role":role,"students":await db.students.count_documents({}),
                "teachers":await db.teachers.count_documents({}),
                "enquiries":await db.enquiries.count_documents({"status":"new"}),
                "notices":await db.notices.count_documents({}),
                "tests":await db.tests.count_documents({}),
                "homework":await db.homework.count_documents({})}
    sid=u.get("student_id") or (u["id"] if role=="student" else None)
    att=await student_attendance(sid,u) if sid else {"percentage":0}
    return {"role":role,"student_id":sid,"attendance":att.get("percentage",0),
            "homework":await db.homework.count_documents({}),
            "tests":await db.tests.count_documents({}),
            "notices":await db.notices.count_documents({})}

async def seed():
    if os.getenv("SEED_DEMO","false").lower()!="true": return
    demos=[
        ("admin@swastik.edu","Admin User","admin","admin123",None),
        ("priya@swastik.edu","Priya Teacher","teacher","teacher123",None),
        ("arjun@swastik.edu","Arjun Student","student","student123",None),
        ("parent@swastik.edu","Arjun Parent","parent","parent123","DEMO_STUDENT")
    ]
    sid=None
    existing=await db.students.find_one({"email":"arjun@swastik.edu"})
    if existing: sid=existing["id"]
    else:
        sid=uid()
        await db.students.insert_one({"id":sid,"name":"Arjun Student","email":"arjun@swastik.edu",
            "phone":"","medium":"Gujarati","standard":"Std 12 Commerce","division":"A",
            "parent_name":"Arjun Parent","parent_phone":"","photo_url":"","created_at":now().isoformat()})
    for email,name,role,pw,link in demos:
        if not await db.users.find_one({"email":email}):
            user_id=uid() if role!="student" else sid
            await db.users.insert_one({"id":user_id,"email":email,"name":name,
                "role":role,"student_id":sid if role in ("student","parent") else None,
                "password_hash":hash_pw(pw),"disabled":False})
            if role=="teacher":
                await db.teachers.update_one({"id":user_id},{"$set":{"id":user_id,"name":name,"email":email,"phone":"","subjects":["Account","Economics","Statistics"],"assigned_classes":[{"medium":"Gujarati","standard":"Std 12 Commerce","division":"A"}],"created_at":now().isoformat()}},upsert=True)
    if await db.timetable.count_documents({})==0:
        for day,time,sub in [("Mon","5:00 PM","Account"),("Tue","5:00 PM","Economics"),
                             ("Wed","5:00 PM","Statistics"),("Thu","5:00 PM","Gujarati"),
                             ("Fri","5:00 PM","English"),("Sat","5:00 PM","Revision")]:
            await db.timetable.insert_one({"id":uid(),"medium":"Gujarati","standard":"Std 12 Commerce",
                "division":"A","day":day,"time":time,"subject":sub,"teacher":"Priya Teacher","classroom":"Room 1"})
    if await db.notices.count_documents({})==0:
        await db.notices.insert_one({"id":uid(),"title":"Welcome to Swastik Education",
            "body":"Your coaching management app is ready.","target":"all","created_at":now().isoformat()})

@app.on_event("startup")
async def startup():
    await seed()

@app.on_event("shutdown")
async def shutdown():
    client.close()

app.include_router(api)
