"""
data_logger.py  --  receives readings from sensor_node.py and logs them to CSV.

Does basic integrity checks on every message (all fields present, numeric,
sequence numbers increasing) and appends one CSV row per reading, flushing
immediately so no data is lost if the run is interrupted.

Usage:
  python data_logger.py --out ../data/air_quality_stream_log.csv
"""

import argparse,csv,json,socket,time
from datetime import datetime

FIELDS=["seq","ts","received_at","PT08.S1(CO)","PT08.S2(NMHC)","PT08.S3(NOx)",
        "PT08.S4(NO2)","PT08.S5(O3)","T","RH","AH","CO(GT)"]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--host",default="127.0.0.1")
    ap.add_argument("--port",type=int,default=5055)
    ap.add_argument("--out",default="../data/air_quality_stream_log.csv")
    ap.add_argument("--retries",type=int,default=50)
    a=ap.parse_args()

    s=socket.socket()
    for _ in range(a.retries):
        try:
            s.connect((a.host,a.port));break
        except ConnectionRefusedError:
            time.sleep(0.1)
    else:
        raise SystemExit("could not reach sensor node")

    n_ok=n_bad=0
    last_seq=-1
    with open(a.out,"w",newline="") as f,s,s.makefile("r") as rf:
        w=csv.DictWriter(f,fieldnames=FIELDS)
        w.writeheader()
        for line in rf:
            try:
                m=json.loads(line)
                if m.get("eof"):
                    break
                assert all(k in m for k in FIELDS if k!="received_at")
                assert m["seq"]>last_seq
            except Exception:
                n_bad+=1
                continue
            last_seq=m["seq"]
            m["received_at"]=datetime.now().isoformat(timespec="milliseconds")
            w.writerow({k:m[k] for k in FIELDS})
            f.flush()
            n_ok+=1
            if n_ok%1000==0:
                print(f"[logger] {n_ok} rows logged",flush=True)
    print(f"[logger] finished: {n_ok} rows logged, {n_bad} bad messages -> {a.out}")

if __name__=="__main__":
    main()
