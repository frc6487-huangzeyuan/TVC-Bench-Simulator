import json, math, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OUT=Path(__file__).resolve().parent
BASE=OUT.parent/"control-law-fix-20261121"
OLD=OUT.parent/"flight-logic-audit-20261121"
FW=Path("C:/Projects")/"\u5de5\u4f5c\u53f0/01_\u786c\u4ef6\u98de\u63a7/TVC_Electronics"
sys.path.insert(0,str(OLD))
import sil_audit as sil
sil.DLL=BASE/"flight-2511.dll"

def verify_source():
    generated=(BASE/"host/TVC_Electronics.ino.cpp").read_text(encoding="utf-8")
    main=(FW/"TVC_Electronics.ino").read_text(encoding="utf-8").splitlines()
    assert "\n".join(main[:110]).strip() in generated and "\n".join(main[110:]).strip() in generated
    for ino in FW.glob("*.ino"):
        if ino.name!="TVC_Electronics.ino":
            assert ino.read_text(encoding="utf-8").strip() in generated,ino
    for p in FW.glob("*.h"):
        if p.name not in {"NetworkSecrets.h","NetworkSecrets.example.h","WebAssets.h"}:
            assert p.read_bytes()==(BASE/"host"/p.name).read_bytes(),p

def tilt(x,y):
    u=sil.unit((-math.tan(math.radians(x)),-math.tan(math.radians(y)),1))
    return tuple(u[0]*sil.X2[k]+u[1]*sil.Y2[k]+u[2]*sil.UP2[k] for k in range(3))

def nvs(az=None,el=175,reverse=False):
    return {"tvc-servo/cal-v7":list(struct.pack("<10H",1868,el,int(reverse),1,*(az or [0,0,0]),0,0,0))}

def collect(b):
    p=b.telemetry
    o=p["outputs"]; c=p["control"]
    return dict(firmware=p["firmware"],t_us=p["t_us"],mode=p["operating_mode"],algorithm=c["algorithm"],
                lean_xy=b.state["lean_deg"],pid_xy=[c["pid"][a]["output_deg"] for a in ("x","y")],
                pid_limited=c["pid"]["limited"],az_el_deg=o["servo_deg"],command_us=o["servo_us"],
                physical_command_us=o["servo_pwm_us"],virtual_wire_us=b.state["pwm_us"],
                az_limits=o["azimuth_limits_deg"],el_limits=o["elevation_limits_deg"],
                saved_az_us=c["servo_travel"]["saved_us"][0],effective_az_us=c["servo_travel"]["effective_us"][0],
                imu_history=p["control_imu"]["history_state"],source=c["source_id"],fault=p["fault"],
                warning=p["warning"],esc_armed=o["esc_armed"],esc_us=o["esc_us"])

def ordinary(x,y,stored=None):
    b=sil.Bench(nvs=stored)
    b.up=(sil.UP1,tilt(x,y));b.wait(125)
    b.command("auto_enable");b.wait(700)
    p=collect(b)
    assert abs(p["lean_xy"][0]-x)<.08 and abs(p["lean_xy"][1]-y)<.08,p
    return b,p

def manual(limited,reverse=False):
    b=sil.Bench(nvs=nvs([1250,1500,1750],reverse=reverse) if limited else None);b.wait(120)
    b.ack("servo","MODE_LOCKED",x=1500,y=1500)
    b.command("set_mode",mode="MANUAL");b.command("servo_enable")
    out=[]
    for us in (500,2500):
        b.command("servo",x=us,y=1500);b.wait(1000);out.append(collect(b))
    expect=[135,225] if limited else [0,360]
    assert [p["az_el_deg"][0] for p in out]==expect
    if limited:
        assert [p["physical_command_us"][0] for p in out]==([1750,1250] if reverse else [1250,1750])
    return out

def wrong_mount():
    b=sil.Bench();b.wait(150)
    b.command("mount_config",source_id=2,direction=2,upright=sil.UP2,leaned=tilt(20,0),bias=[0,0,0])
    b.wait(200)
    b.up=(sil.UP1,tilt(5,0));b.wait(4000)
    b.command("auto_enable");b.wait(500)
    p=collect(b);assert abs(p["lean_xy"][0])<.15 and p["lean_xy"][1]>4.8,p
    return dict(physical_tilt_in_fixture=[5,0],registered_direction="+Y",output=p)

def direction_pid():
    b=sil.Bench();b.up=(sil.UP1,tilt(5,0));b.wait(150)
    params=dict(kp_x=.6,ki_x=0,kd_x=.03,kp_y=.6,ki_y=0,kd_y=.03,max_tilt_deg=15,azimuth_zero_deg=180,sign_x=1,sign_y=-1)
    b.command("auto_enable");b.wait(700);before=collect(b)
    b.command("stop")
    b.command("pid_config",**{**params,"sign_x":-1});b.command("auto_enable");b.wait(700);after=collect(b)
    assert before["az_el_deg"][1]<135 and after["az_el_deg"][1]>135
    assert before["az_el_deg"][0]==after["az_el_deg"][0]==180
    return dict(before=before,after=after)

def turning_projection():
    b=sil.Bench();b.up=(sil.UP1,tilt(0,5));b.wait(120)
    start=b.now;b.command("auto_enable")
    trace=[]
    for _ in range(28):
        b.wait(10)
        trace.append(dict(ms=(b.now-start)/1000,wire_us=b.state["pwm_us"][:2]))
    assert max(abs(a["wire_us"][0]-z["wire_us"][0]) for a,z in zip(trace,trace[1:]))<51
    assert abs(trace[0]["wire_us"][1]-1796)<2
    final=collect(b);assert abs(final["az_el_deg"][0]-180)>=89 and abs(final["az_el_deg"][1]-135)>2
    return dict(trace=trace,final=final)

def stale_control():
    b,_=ordinary(0,5)
    b.wait(400,input2="drop");h=collect(b)
    assert h["imu_history"]=="HELD" and not h["fault"] and b.state["servo_enabled"]
    b.wait(1730,input2="drop");p=collect(b)
    assert p["fault"]=="IMU_TIMEOUT" and p["virtual_wire_us"][:2]==[0,0]
    return dict(held=h,stopped=p)

def pwm_fault():
    b,_=ordinary(0,5)
    b.lib.audit_fail_pwm_write(0,1)
    b.wait(160);p=collect(b)
    assert p["fault"]=="PWM_INIT" and p["virtual_wire_us"][:2]==[0,0]
    return p

def torque_narrow():
    b=sil.Bench(nvs=nvs([1250,1500,1750]));b.wait(120)
    b.configure(torque=True);b.command("attitude_target",x_deg=0,y_deg=-5);b.arm(torque=True)
    b.command("auto_enable",thrust_torque=True);b.wait(800)
    t=b.telemetry["control"]["thrust_torque"]; p=collect(b)
    assert t["travel_limited"] and t["limited"] and abs(p["az_el_deg"][0]-180)>=44.9,p
    return dict(output=p,torque=t)

def batch(case):
    if case.startswith("auto:"):
        coordinates=case.split(":")[1]
        x,y=map(float,coordinates.split(","))
        return ordinary(x,y)[1]
    if case=="auto_narrow":
        b,p=ordinary(0,5,nvs([1250,1500,1750]))
        assert p["pid_limited"] and p["az_limits"]==[135,225] and abs(p["az_el_deg"][0]-180)>=44.9,p
        return p
    if case=="pitch_one_side":
        b,p=ordinary(5,0,nvs(el=210))
        assert p["el_limits"][0]==135 and abs(p["az_el_deg"][0]-180)>170,p
        return p
    if case=="two_axis_limits":
        b,p=ordinary(5,0,nvs([1250,1500,1750],el=210))
        assert p["pid_limited"] and abs(p["az_el_deg"][1]-135)<.01,p
        return p
    if case=="small_projection":
        b,p=ordinary(0,.18)
        assert p["az_el_deg"][0]==180 and abs(p["az_el_deg"][1]-135)<.01
        return p
    if case=="manual_full":return manual(False)
    if case=="manual_narrow":return manual(True,True)
    if case in ("boot","stop_during_arming","source_switch","pwm_write_failure","gpio_esc","session_reject"):
        aliases={"source_switch":"guided_mount","gpio_esc":"torque_stop_and_stale","session_reject":"protocol_rejections"}
        return sil.CASES[aliases.get(case,case)]()
    return globals()[case]()

ALL=["auto:5,0","auto:-5,0","auto:0,5","auto:0,-5","auto:5,5","auto:-5,-5",
     "auto_narrow","pitch_one_side","two_axis_limits","small_projection","manual_full","manual_narrow","wrong_mount","direction_pid",
     "turning_projection","stale_control","pwm_fault","torque_narrow","boot","stop_during_arming","source_switch",
     "pwm_write_failure","gpio_esc","session_reject"]

if __name__=="__main__":
    if len(sys.argv)>1:print(json.dumps(batch(sys.argv[1])))
    else:
        verify_source()
        def run(case):
            r=subprocess.run([sys.executable,__file__,case],capture_output=True,text=True,timeout=30)
            return case,dict(ok=r.returncode==0,data=json.loads(r.stdout) if r.returncode==0 else r.stderr)
        with ThreadPoolExecutor(max_workers=5) as pool:results=dict(pool.map(run,ALL))
        (OUT/"sil-cases.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
        for k,v in results.items():print(k,v["ok"],v["data"] if not v["ok"] else "")
        assert all(v["ok"] for v in results.values())
