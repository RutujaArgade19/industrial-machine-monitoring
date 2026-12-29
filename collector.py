import json
import time
from collections import deque
from urllib.request import urlopen
import paho.mqtt.client as mqtt
from model import ASSETS, validate, metrics

history = {a: deque(maxlen=60) for a in ASSETS}


def receive(client, userdata, msg):
    asset = msg.topic.split("/")[-1]
    rows = history.get(asset)
    try:
        row = json.loads(msg.payload)
    except ValueError:
        row = None
    reason = validate(asset, row, int(time.time()), rows[-1]["ts"] if rows else 0)
    if reason:
        print(time.strftime("%FT%TZ", time.gmtime()), asset, reason, row)
        return
    rows.append(row)
    data = {**row, **metrics(rows, ASSETS[asset])}
    fields = ",".join(f"{key}={value}" for key, value in data.items())
    point = f"machine,asset={asset} {fields} {row['ts']}"
    try:
        with urlopen("http://db:8086/write?db=plant&precision=s", point.encode(), timeout=3):
            pass
    except OSError as error:
        print("Write failed", error)


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = lambda c, u, flags, code, props: c.subscribe("plant/+")
client.on_message = receive
client.connect_async("broker")
client.loop_forever(retry_first_connection=True)
