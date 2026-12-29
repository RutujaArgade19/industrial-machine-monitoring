import json
import random
import time
import paho.mqtt.client as mqtt
from model import ASSETS

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect_async("broker")
client.loop_start()
tick = 0
while True:
    for asset, capacity in ASSETS.items():
        if asset == "Packaging-003" and 30 <= tick % 60 < 36:
            continue
        running = int(random.random() > .1)
        units = running * random.randint(capacity-2, capacity)
        row = dict(ts=int(time.time()), running=running, units=units,
                   rejects=int(units > 0 and random.random() < .15),
                   temperature=round(random.uniform(55, 75), 1),
                   vibration=round(random.uniform(1, 4)*running, 2),
                   power=round(1+random.uniform(6, 12)*running, 2))
        if asset == "CNC-001" and tick % 12 == 5:
            row["temperature"] = 999
        topic = "plant/" + asset
        client.publish(topic, json.dumps(row))
        if asset == "Assembly-002" and tick % 15 == 7:
            client.publish(topic, json.dumps(row))
    tick += 1
    time.sleep(5)
