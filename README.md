# IberStay Hotels
An educational overbooking demo using fictional hotel data.

Open the app to see a recorded PostgreSQL and Kafka run. Change demand or channels and press Run simulation for an in-memory Python model. The same dates and starting capacity apply to each request. Request order determines simulated acceptance. No database, live broker or external booking site is connected.

Try one room and five requests with four channels, then one. Compare excess confirmations. The Business impact tab has 16 saved test cases. Cost estimates are hypothetical. Hotel history uses monthly aggregates of synthetic 2024 and 2025 stays.

Run with Python 3.12, pip install -r requirements.txt and streamlit run streamlit_app.py.
