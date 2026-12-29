from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from .compiler import compile_profile
from .models import Profile, RoleBrief
from .store import ProfileStore

app = FastAPI(title="HR Resume", version="0.1.0", description="Evidence-first resume workspace")
store = ProfileStore()

DEMO_PROFILE = Profile.model_validate({
  "id":"demo-people-lead", "full_name":"Jordan Rivera", "headline":"People Operations Lead",
  "email":"jordan@example.test", "location":"Portland, OR", "skills":["onboarding","people analytics","HRIS","employee relations"],
  "experience":[{"role":"People Operations Lead","organization":"Northstar Labs","start":"2021-04","end":"Present"}],
  "achievements":[
    {"id":"onboarding-scale","text":"Redesigned onboarding for 180 annual hires, reducing time to productivity by 22%.","skills":["onboarding","process design"],"evidence":[{"kind":"metric","label":"Quarterly onboarding report"},{"kind":"work_sample","label":"Onboarding playbook"}]},
    {"id":"hris-analytics","text":"Built monthly workforce dashboards from HRIS data for a 900-person organization.","skills":["people analytics","HRIS","SQL"],"evidence":[{"kind":"work_sample","label":"People metrics dashboard"}]},
    {"id":"relations","text":"Partnered with managers on employee relations cases and updated policy guidance.","skills":["employee relations","policy"],"evidence":[]}
  ], "education":[{"institution":"Cascade State University","credential":"B.A. Human Resources"}]})
DEMO_ROLE = RoleBrief.model_validate({"title":"Director, People Operations","requirements":[
  {"label":"Build scalable employee onboarding","skills":["onboarding","process design"]},
  {"label":"Use workforce analytics and HR systems","skills":["people analytics","HRIS"]},
  {"label":"Guide employee relations and policy","skills":["employee relations","policy"]},
  {"label":"Lead global compensation strategy","skills":["compensation","global"]}
]})

@app.get("/healthz")
def healthz(): return {"status":"ok"}

@app.get("/readyz")
def readyz(): return {"status":"ready","storage":"sqlite"}

@app.get("/api/v1/demo")
def demo():
    store.save(DEMO_PROFILE)
    return {"profile":DEMO_PROFILE.model_dump(mode="json"),"role":DEMO_ROLE.model_dump(mode="json")}

@app.post("/api/v1/profiles", status_code=201)
def save_profile(profile: Profile):
    store.save(profile)
    return {"id":profile.id,"saved":True}

@app.get("/api/v1/profiles/{profile_id}")
def get_profile(profile_id: str):
    profile=store.get(profile_id)
    if not profile: raise HTTPException(404,"profile not found")
    return profile

@app.post("/api/v1/profiles/{profile_id}/compile")
def compile_for_role(profile_id: str, role: RoleBrief):
    profile=store.get(profile_id)
    if not profile: raise HTTPException(404,"profile not found")
    return compile_profile(profile,role)

@app.get("/")
def index():
    return FileResponse(Path(__file__).parent / "static" / "index.html")
