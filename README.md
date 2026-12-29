# Monitoring simulated machines



    docker compose up -d --build
    docker compose ps

docker compose exec broker mosquitto_sub -t 'plant/+' -v


Factory overview -(http://localhost:3000/d/factory/factory-overview)

## Follow one reading

1. Read simulator.py. Every five seconds it sends JSON to plant/<asset> via Mosquitto. Inspect six messages with the following command.

       docker compose exec broker mosquitto_sub -t 'plant/+' -v -C 6

2. Read model.py. ASSETS maps machine IDs to ideal units per five seconds. Each message contains Unix time in seconds (ts), temperature in °C, vibration in mm/s, power in kW, running (1 or 0), units and rejects for that interval.
3. Read collector.py. It checks each message before writing to InfluxDB. Compare the raw messages with rejection logs.

       docker compose logs -f collector

   
4. Inspect dashboard.json for the InfluxQL queries. Stats show the latest recorded values within the selected range and may remain visible during a disconnect.

## KPI calculations

KPIs use up to 60 accepted samples per machine since collector startup. Availability is running samples divided by accepted samples. Downtime counts five seconds per stopped sample. Output sums units. Defect rate divides rejects by output (displayed as zero for no output). OEE divides good units by ideal capacity across all accepted intervals. Missing samples are excluded, so long outages can overstate availability. These are demo metrics.

For two CNC intervals with five units, one reject and one stopped interval, expect 40% OEE, 50% availability and 5 seconds downtime.

    docker compose run --rm --no-deps collector python -m unittest -v




Stop with `docker compose down`. The history volume persists. 