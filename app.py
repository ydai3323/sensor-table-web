import streamlit as st
import re
import csv
import io

st.set_page_config(page_title="Sensor Data Table Generator", page_icon="📊", layout="centered")

st.title("Sensor Data Table Generator")
st.write("Paste raw sensor output below, then create and download a clean table.")

st.markdown("**Output columns:** `Index, X_uT, Y_uT, Z_uT`")

raw_text = st.text_area(
    "Paste Raw Data",
    height=300,
    placeholder=(
        "Example:\n"
        "X: 15.30 uT   Y: -49.80   Z: 20.57 uTesla\n"
        "X: 16.20 uT   Y: -50.10   Z: 20.57 uTesla"
    )
)

st.caption("Accepted input is flexible. The app just needs to find X:number, Y:number, and Z:number. Units like uT or uTesla are optional.")

def extract_xyz(text: str):
    pattern = re.compile(
        r"X\s*:\s*(-?\d+(?:\.\d+)?)"
        r".*?"
        r"Y\s*:\s*(-?\d+(?:\.\d+)?)"
        r".*?"
        r"Z\s*:\s*(-?\d+(?:\.\d+)?)",
        re.IGNORECASE | re.DOTALL
    )
    return pattern.findall(text)

if st.button("Create Table", type="primary"):
    if not raw_text.strip():
        st.warning("Please paste the sensor data first.")
    else:
        matches = extract_xyz(raw_text)

        if not matches:
            st.error(
                "No valid X / Y / Z data was found.\n\n"
                "The app looks for values like:\n"
                "X: 15.30   Y: -49.80   Z: 20.57"
            )
        else:
            rows = []
            for i, (x, y, z) in enumerate(matches, start=1):
                rows.append([i, x, y, z])

            st.success(f"Done. Extracted {len(rows)} rows.")

            st.dataframe(
                rows,
                column_config={
                    0: "Index",
                    1: "X_uT",
                    2: "Y_uT",
                    3: "Z_uT",
                },
                use_container_width=True
            )

            output = io.StringIO()
            writer = csv.writer(output)
            writer.writerow(["Index", "X_uT", "Y_uT", "Z_uT"])
            writer.writerows(rows)

            csv_data = output.getvalue().encode("utf-8")

            st.download_button(
                label="Download CSV",
                data=csv_data,
                file_name="sensor_output.csv",
                mime="text/csv"
            )