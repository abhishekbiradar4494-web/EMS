import streamlit as st
import json
import os
import time
from datetime import datetime


DATA_FILE = "meter_data.json"


st.set_page_config(
    page_title="ElMeasure LG 6400P",
    page_icon="⚡",
    layout="wide"
)


st.title("⚡ ElMeasure LG 6400P")
st.caption("RS485 Energy Meter Monitoring Dashboard")


def load_data():

    if not os.path.exists(DATA_FILE):
        return None

    try:
        with open(DATA_FILE, "r") as file:
            return json.load(file)

    except Exception:
        return None


data = load_data()


if data is None:

    st.warning("Waiting for meter data...")

    st.info(
        "Start meter_gateway.py first and keep it running."
    )

    st.stop()


values = data.get("values", {})


def get_value(address):

    value = values.get(str(address))

    if value is None:
        value = values.get(address)

    if value is None:
        return None

    try:
        return float(value)

    except Exception:
        return None


# ------------------------------------------------------------
# HEADER INFORMATION
# ------------------------------------------------------------

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Meter",
        "LG 6400P"
    )

with col2:
    st.metric(
        "Device ID",
        data.get("slave_id", 1)
    )

with col3:
    st.metric(
        "Serial Number",
        data.get("serial_number", "5455859LG0623")
    )

with col4:
    timestamp = data.get("timestamp", "")

    try:
        formatted_time = datetime.fromisoformat(
            timestamp
        ).strftime("%H:%M:%S")
    except Exception:
        formatted_time = "Unknown"

    st.metric(
        "Last Update",
        formatted_time
    )


st.divider()


# ------------------------------------------------------------
# KNOWN / DETECTED VALUES
# ------------------------------------------------------------

st.subheader("📊 Meter Data")


# Current detected values
current_1 = get_value(2998)
current_2 = get_value(3000)
current_3 = get_value(3002)
current_avg = get_value(3008)


# Voltage detected values
voltage_1 = get_value(3026)
voltage_2 = get_value(3028)
voltage_3 = get_value(3030)
voltage_4 = get_value(3034)


# Frequency
frequency = get_value(3108)


# ------------------------------------------------------------
# VOLTAGE
# ------------------------------------------------------------

st.markdown("### Voltage")

v1, v2, v3, v4 = st.columns(4)

with v1:
    st.metric(
        "Voltage 1",
        f"{voltage_1:.2f} V" if voltage_1 is not None else "N/A"
    )

with v2:
    st.metric(
        "Voltage 2",
        f"{voltage_2:.2f} V" if voltage_2 is not None else "N/A"
    )

with v3:
    st.metric(
        "Voltage 3",
        f"{voltage_3:.2f} V" if voltage_3 is not None else "N/A"
    )

with v4:
    st.metric(
        "Voltage",
        f"{voltage_4:.2f} V" if voltage_4 is not None else "N/A"
    )


# ------------------------------------------------------------
# CURRENT
# ------------------------------------------------------------

st.markdown("### Current")

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.metric(
        "Current 1",
        f"{current_1:.2f} A" if current_1 is not None else "N/A"
    )

with c2:
    st.metric(
        "Current 2",
        f"{current_2:.2f} A" if current_2 is not None else "N/A"
    )

with c3:
    st.metric(
        "Current 3",
        f"{current_3:.2f} A" if current_3 is not None else "N/A"
    )

with c4:
    st.metric(
        "Average Current",
        f"{current_avg:.2f} A" if current_avg is not None else "N/A"
    )


# ------------------------------------------------------------
# FREQUENCY
# ------------------------------------------------------------

st.markdown("### Frequency")

if frequency is not None:

    st.metric(
        "Frequency",
        f"{frequency:.2f} Hz"
    )

else:

    st.metric(
        "Frequency",
        "N/A"
    )


st.divider()


# ------------------------------------------------------------
# RAW REGISTER DATA
# ------------------------------------------------------------

with st.expander("🔍 Raw Modbus Data"):

    rows = []

    for address, value in values.items():

        try:
            value = float(value)
        except Exception:
            continue

        rows.append(
            {
                "Register": address,
                "Float Value": round(value, 4)
            }
        )

    rows.sort(
        key=lambda x: int(x["Register"])
    )

    st.dataframe(
        rows,
        use_container_width=True
    )


# ------------------------------------------------------------
# AUTO REFRESH
# ------------------------------------------------------------

time.sleep(2)

st.rerun()