"""
sensor_node.py  --  simulated low-cost air-quality sensor node (software track)

Plays the role of the ESP32/Arduino in the hardware track. It replays the UCI
Air Quality recordings in chronological order and sends ONE reading per tick
as a JSON line over a TCP socket (the same framing a serial port would give).

Each message contains what a real node would report:
  * 5 metal-oxide sensor channels  (PT08.S1..S5)
  * temperature, relative humidity, absolute humidity
  * the co-located reference analyser value CO(GT)  -> the label
Missing readings are sent as the original -200 code, like a faulty sensor.

Usage:
  python sensor_node.py --csv ../data/AirQualityUCI.csv --interval 0.0
  python sensor_node.py --interval 1.0 --limit 60     # 1 reading per second demo
"""

import argparse,json,socket,time
import pandas as pd

COLS=["PT08.S1(CO)","PT08.S2(NMHC)","PT08.S3(NOx)","PT08.S4(NO2)",
      "PT08.S5(O3)","T","RH","AH","CO(GT)"]

def load(csv_path):
    df=pd.read_csv(csv_path,sep=";",decimal=",")
    df=df.dropna(axis=1,how="all").dropna(how="all")
    ts=pd.to_datetime(df["Date"]+" "+df["Time"].str.replace(".",":",regex=False),
                      format="%d/%m/%Y %H:%M:%S")
    df.insert(0,"timestamp",ts)
    return df.sort_values("timestamp").reset_index(drop=True)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--csv",default="../data/AirQualityUCI.csv")
    ap.add_argument("--host",default="127.0.0.1")
    ap.add_argument("--port",type=int,default=5055)
    ap.add_argument("--interval",type=float,default=0.0)
    ap.add_argument("--limit",type=int,default=0)
    a=ap.parse_args()

    df=load(a.csv)
    if a.limit:
        df=df.head(a.limit)

    srv=socket.socket()
    srv.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
    srv.bind((a.host,a.port))
    srv.listen(1)
    print(f"[node] {len(df)} readings ready, waiting for logger on {a.host}:{a.port} ...",flush=True)

    conn,_=srv.accept()
    print("[node] logger connected, streaming",flush=True)

    with conn:
        for seq,row in df.iterrows():
            msg={"seq":int(seq),"ts":row["timestamp"].isoformat()}
            msg.update({c:float(row[c]) for c in COLS})
            conn.sendall((json.dumps(msg)+"\n").encode())
            if a.interval:
                time.sleep(a.interval)
        conn.sendall(b'{"eof": true}\n')

    print("[node] done",flush=True)

if __name__=="__main__":
    main()
