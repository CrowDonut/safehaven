"""
Pan-India Comprehensive Disaster Database
==========================================
Covers major disaster-prone states and union territories across India with:
- Coastal Storm Surge & Cyclones
- Himalayan Flash Floods, Cloudbursts & Landslides
- Major River Basins (Ganga, Brahmaputra, Kosi, Godavari, Krishna, Mahanadi)
- Urban Flood Inundation Centers (Mumbai, Chennai, Bengaluru, Delhi NCR, Kolkata, Hyderabad)
- Drought & Extreme Heatwave Corridors
"""

# Extensive Pan-India Disaster Points (All Major States & UTs)
ALL_INDIA_DISASTER_ZONES = [
    # --- NORTH & HIMALAYAN REGION ---
    {"id": "UTK-01", "name": "Joshimath & Badrinath Corridor", "state": "Uttarakhand", "lat": 30.5564, "lon": 79.5663, "hazard": "Landslide & Slope Subsidence", "severity": "Critical", "pop_at_risk": 24000, "shelter_near": "Govt PG College Highground, Gopeshwar", "shelter_cap": 3500, "shelter_free": 1200, "status": "Red Alert", "helpline": "1070"},
    {"id": "UTK-02", "name": "Rishikesh & Haridwar Ganga Ghats", "state": "Uttarakhand", "lat": 30.0869, "lon": 78.2676, "hazard": "Ganga River Flash Flood", "severity": "High", "pop_at_risk": 18500, "shelter_near": "AIIMS Rishikesh Safe Complex", "shelter_cap": 4000, "shelter_free": 2100, "status": "Orange Alert", "helpline": "1070"},
    {"id": "HP-01", "name": "Mandi & Beas River Valley", "state": "Himachal Pradesh", "lat": 31.7087, "lon": 76.9320, "hazard": "Cloudburst & Flash Flood", "severity": "Critical", "pop_at_risk": 31000, "shelter_near": "Vallabh Degree College High Ridge", "shelter_cap": 3000, "shelter_free": 850, "status": "Red Alert", "helpline": "1077"},
    {"id": "HP-02", "name": "Kullu & Manali Highway Belt", "state": "Himachal Pradesh", "lat": 32.2396, "lon": 77.1887, "hazard": "Debris Flow & Highway Severance", "severity": "High", "pop_at_risk": 16000, "shelter_near": "Dhalpur Indoor Stadium", "shelter_cap": 2500, "shelter_free": 1400, "status": "Orange Alert", "helpline": "1077"},
    {"id": "JK-01", "name": "Srinagar Jhelum Floodplains", "state": "Jammu & Kashmir", "lat": 34.0837, "lon": 74.7973, "hazard": "Jhelum River Overspill", "severity": "High", "pop_at_risk": 45000, "shelter_near": "Bakshi Stadium High Complex", "shelter_cap": 5500, "shelter_free": 2800, "status": "Orange Alert", "helpline": "112"},
    {"id": "DEL-01", "name": "Yamuna Floodplain (Monastery & Mayur Vihar)", "state": "Delhi NCR", "lat": 28.6692, "lon": 77.2315, "hazard": "Yamuna Water Level Above 208.5m", "severity": "High", "pop_at_risk": 38000, "shelter_near": "Thyagaraj & Chhatrasal Stadium Centers", "shelter_cap": 6000, "shelter_free": 2200, "status": "Red Alert", "helpline": "1077"},
    {"id": "PUN-01", "name": "Rupnagar & Sutlej Basin", "state": "Punjab", "lat": 30.9664, "lon": 76.5331, "hazard": "Sutlej River Embankment Spill", "severity": "Medium", "pop_at_risk": 19000, "shelter_near": "Govt College Ropar Highground", "shelter_cap": 2200, "shelter_free": 1100, "status": "Yellow Alert", "helpline": "112"},

    # --- EAST & NORTH-EAST REGION ---
    {"id": "ASM-01", "name": "Guwahati & Kamrup Floodplains", "state": "Assam", "lat": 26.1445, "lon": 91.7362, "hazard": "Brahmaputra Major Inundation", "severity": "Critical", "pop_at_risk": 62000, "shelter_near": "Sarusajai National Stadium Complex", "shelter_cap": 7500, "shelter_free": 3200, "status": "Red Alert", "helpline": "1079"},
    {"id": "ASM-02", "name": "Dhubri River Border Enclaves", "state": "Assam", "lat": 26.0207, "lon": 89.9742, "hazard": "Massive River Inundation & Erosion", "severity": "Critical", "pop_at_risk": 48000, "shelter_near": "BN College High Relief Center", "shelter_cap": 4000, "shelter_free": 900, "status": "Red Alert", "helpline": "1079"},
    {"id": "ASM-03", "name": "Silchar Barak Valley", "state": "Assam", "lat": 24.8333, "lon": 92.7789, "hazard": "Barak River Flash Submersion", "severity": "Critical", "pop_at_risk": 52000, "shelter_near": "Silchar District Stadium & DSA Hall", "shelter_cap": 4500, "shelter_free": 1600, "status": "Red Alert", "helpline": "1079"},
    {"id": "BIH-01", "name": "Patna Ganga Lowlands & Danapur", "state": "Bihar", "lat": 25.5941, "lon": 85.1376, "hazard": "Ganga & Son River Backflow", "severity": "High", "pop_at_risk": 75000, "shelter_near": "Patliputra Sports Complex, Kankarbagh", "shelter_cap": 8000, "shelter_free": 3400, "status": "Orange Alert", "helpline": "1070"},
    {"id": "BIH-02", "name": "Saharsa & Supaul (Kosi Belt)", "state": "Bihar", "lat": 25.8835, "lon": 86.6006, "hazard": "Kosi River Breach ('Sorrow of Bihar')", "severity": "Critical", "pop_at_risk": 84000, "shelter_near": "District Multi-Purpose Flood Center", "shelter_cap": 9000, "shelter_free": 2100, "status": "Red Alert", "helpline": "1070"},
    {"id": "WB-01", "name": "Sundarbans Coastal Islands (Gosaba)", "state": "West Bengal", "lat": 22.1652, "lon": 88.8073, "hazard": "Cyclone Surge & Embankment Collapse", "severity": "Critical", "pop_at_risk": 68000, "shelter_near": "Gosaba Elevated Cyclone Highground", "shelter_cap": 5000, "shelter_free": 1100, "status": "Red Alert", "helpline": "1070"},
    {"id": "WB-02", "name": "Digha & Contai Coastal Delta", "state": "West Bengal", "lat": 21.6266, "lon": 87.5074, "hazard": "Bay of Bengal Severe Storm Surge", "severity": "High", "pop_at_risk": 35000, "shelter_near": "Contai Central High School Shelter", "shelter_cap": 4200, "shelter_free": 1800, "status": "Orange Alert", "helpline": "1070"},
    {"id": "WB-03", "name": "Kolkata & Howrah Urban Canals", "state": "West Bengal", "lat": 22.5726, "lon": 88.3639, "hazard": "Tidal Lock & Urban Waterlogging", "severity": "Medium", "pop_at_risk": 55000, "shelter_near": "Netaji Indoor Stadium Complex", "shelter_cap": 6000, "shelter_free": 3100, "status": "Yellow Alert", "helpline": "1070"},
    {"id": "ODI-01", "name": "Puri & Konark Coastal Belt", "state": "Odisha", "lat": 19.8135, "lon": 85.8312, "hazard": "Severe Cyclonic Storm & Surge (3.5m)", "severity": "Critical", "pop_at_risk": 58000, "shelter_near": "OSDMA Multi-Purpose Cyclone Sanctuary", "shelter_cap": 6500, "shelter_free": 2400, "status": "Red Alert", "helpline": "1070"},
    {"id": "ODI-02", "name": "Paradip & Jagatsinghpur Port", "state": "Odisha", "lat": 20.2644, "lon": 86.6710, "hazard": "Gale Winds (160km/h) & Sea Ingress", "severity": "Critical", "pop_at_risk": 42000, "shelter_near": "Paradip Port Trust Reinforced Facility", "shelter_cap": 5000, "shelter_free": 1900, "status": "Red Alert", "helpline": "1070"},
    {"id": "ODI-03", "name": "Balasore & Subarnarekha Delta", "state": "Odisha", "lat": 21.4934, "lon": 86.9135, "hazard": "Flash River Surge & Estuary Flood", "severity": "High", "pop_at_risk": 39000, "shelter_near": "Fakir Mohan Autonomous College Center", "shelter_cap": 4000, "shelter_free": 1700, "status": "Orange Alert", "helpline": "1070"},

    # --- WESTERN REGION ---
    {"id": "MAH-01", "name": "Mumbai Coastal & Mithi River Basin", "state": "Maharashtra", "lat": 19.0760, "lon": 72.8777, "hazard": "Coastal High Tide (4.8m) + Cloudburst", "severity": "Critical", "pop_at_risk": 95000, "shelter_near": "BKC MMRDA Dome & Shivaji Park Complex", "shelter_cap": 12000, "shelter_free": 4500, "status": "Red Alert", "helpline": "1077"},
    {"id": "MAH-02", "name": "Chiplun & Mahad (Konkan River Valley)", "state": "Maharashtra", "lat": 17.5323, "lon": 73.5186, "hazard": "Vashishti River Flash Overflow", "severity": "Critical", "pop_at_risk": 32000, "shelter_near": "Chiplun Highground Municipal Camp", "shelter_cap": 3800, "shelter_free": 1200, "status": "Red Alert", "helpline": "1077"},
    {"id": "MAH-03", "name": "Kolhapur & Panchaganga Riverbank", "state": "Maharashtra", "lat": 16.7050, "lon": 74.2433, "hazard": "Almatti Dam Backwater Submersion", "severity": "High", "pop_at_risk": 41000, "shelter_near": "Khashaba Jadhav Sports Complex", "shelter_cap": 4500, "shelter_free": 2000, "status": "Orange Alert", "helpline": "1077"},
    {"id": "GUJ-01", "name": "Dwarka & Jamnagar Coastal Shore", "state": "Gujarat", "lat": 22.2442, "lon": 68.9685, "hazard": "Arabian Sea Cyclone Landfall", "severity": "Critical", "pop_at_risk": 46000, "shelter_near": "Dwarka Municipal Highground Hall", "shelter_cap": 4800, "shelter_free": 1900, "status": "Red Alert", "helpline": "1070"},
    {"id": "GUJ-02", "name": "Kutch (Mandvi & Kandla Lowlands)", "state": "Gujarat", "lat": 22.8333, "lon": 69.3500, "hazard": "Storm Tidal Surge in Gulf of Kutch", "severity": "High", "pop_at_risk": 38000, "shelter_near": "Kandla Port Industrial Highground Camp", "shelter_cap": 4000, "shelter_free": 1600, "status": "Orange Alert", "helpline": "1070"},
    {"id": "GUJ-03", "name": "Surat Tapi River Lowlands", "state": "Gujarat", "lat": 21.1702, "lon": 72.8311, "hazard": "Ukai Dam Discharge Inundation", "severity": "High", "pop_at_risk": 64000, "shelter_near": "Sardar Patel Stadium Highground Center", "shelter_cap": 7000, "shelter_free": 3100, "status": "Orange Alert", "helpline": "1070"},

    # --- SOUTHERN REGION ---
    {"id": "TN-01", "name": "Chennai (Velachery, Mudichur, Saidapet)", "state": "Tamil Nadu", "lat": 13.0827, "lon": 80.2707, "hazard": "Northeast Monsoon Urban Deluge", "severity": "Critical", "pop_at_risk": 88000, "shelter_near": "Jawaharlal Nehru Indoor Stadium Complex", "shelter_cap": 9500, "shelter_free": 3800, "status": "Red Alert", "helpline": "1070"},
    {"id": "TN-02", "name": "Cuddalore & Nagapattinam Coast", "state": "Tamil Nadu", "lat": 11.7480, "lon": 79.7714, "hazard": "Severe Coastal Cyclone Surge & Rains", "severity": "Critical", "pop_at_risk": 47000, "shelter_near": "Cuddalore Port Cyclone Center", "shelter_cap": 5200, "shelter_free": 2200, "status": "Red Alert", "helpline": "1070"},
    {"id": "KER-01", "name": "Wayanad (Meppadi & Chooralmala)", "state": "Kerala", "lat": 11.5534, "lon": 76.1260, "hazard": "Catastrophic Debris Landslide & Flash Mudflow", "severity": "Critical", "pop_at_risk": 29000, "shelter_near": "Meppadi Higher Secondary Elevated Campus", "shelter_cap": 3500, "shelter_free": 900, "status": "Red Alert", "helpline": "1077"},
    {"id": "KER-02", "name": "Alappuzha & Kuttanad Waterways", "state": "Kerala", "lat": 9.4981, "lon": 76.3388, "hazard": "Below-Sea-Level Polder Inundation", "severity": "High", "pop_at_risk": 51000, "shelter_near": "SDV College Elevated Highground Center", "shelter_cap": 5000, "shelter_free": 2100, "status": "Orange Alert", "helpline": "1077"},
    {"id": "KER-03", "name": "Ernakulam & Periyar Basin", "state": "Kerala", "lat": 9.9816, "lon": 76.2999, "hazard": "Idukki Dam Water Flow & Coastal Ingress", "severity": "High", "pop_at_risk": 43000, "shelter_near": "Jawaharlal Nehru International Stadium", "shelter_cap": 6500, "shelter_free": 3200, "status": "Orange Alert", "helpline": "1077"},
    {"id": "AP-01", "name": "Visakhapatnam & Anakapalli Coast", "state": "Andhra Pradesh", "lat": 17.6868, "lon": 83.2185, "hazard": "Bay Cyclone Landfall & Heavy Gale", "severity": "High", "pop_at_risk": 54000, "shelter_near": "Andhra University Highground Complex", "shelter_cap": 6000, "shelter_free": 2700, "status": "Orange Alert", "helpline": "1070"},
    {"id": "AP-02", "name": "Vijayawada & Krishna River Basin", "state": "Andhra Pradesh", "lat": 16.5062, "lon": 80.6480, "hazard": "Prakasam Barrage Inundation (Singhnagar)", "severity": "Critical", "pop_at_risk": 78000, "shelter_near": "Indira Gandhi Municipal Stadium", "shelter_cap": 8500, "shelter_free": 2900, "status": "Red Alert", "helpline": "1070"},
    {"id": "KAR-01", "name": "Bengaluru Low-Lying Stormwater Valleys", "state": "Karnataka", "lat": 12.9716, "lon": 77.5946, "hazard": "Stormwater Drain Overflow & Lake Breaches", "severity": "Medium", "pop_at_risk": 36000, "shelter_near": "Kanteerava Indoor Stadium", "shelter_cap": 4500, "shelter_free": 2400, "status": "Yellow Alert", "helpline": "112"},
    {"id": "KAR-02", "name": "Uttara Kannada (Karwar & Ankola)", "state": "Karnataka", "lat": 14.8135, "lon": 74.1298, "hazard": "Kali River Flash Flood & Coastal Surge", "severity": "High", "pop_at_risk": 28000, "shelter_near": "Karwar District High Center", "shelter_cap": 3200, "shelter_free": 1400, "status": "Orange Alert", "helpline": "112"}
]

# Real-Time National Disaster News & Alert Stream
LIVE_DISASTER_NEWS = [
    {
        "id": "NEWS-01",
        "time": "18 mins ago",
        "agency": "India Meteorological Department (IMD)",
        "headline": "Red Alert: Deep Depression over Bay of Bengal intensifies into Severe Cyclone; Landfall expected along Odisha-Bengal coast.",
        "category": "Cyclone Warning",
        "severity": "CRITICAL",
        "impact": "Wind speeds 140-155 km/h with 3.5m tidal waves. Coastal districts advised mandatory evacuation."
    },
    {
        "id": "NEWS-02",
        "time": "42 mins ago",
        "agency": "National Disaster Response Force (NDRF)",
        "headline": "36 NDRF Battalions pre-positioned across Odisha, West Bengal, and Andhra Pradesh for rapid response.",
        "category": "Deployment",
        "severity": "ADVISORY",
        "impact": "Inflatable motorboats, tree cutters, and satellite communications dispatched to vulnerable coastal panchayats."
    },
    {
        "id": "NEWS-03",
        "time": "1 hr ago",
        "agency": "Central Water Commission (CWC)",
        "headline": "Brahmaputra and tributaries flowing 1.8 meters above Danger Mark in Assam; 14 districts on high alert.",
        "category": "River Flood",
        "severity": "HIGH",
        "impact": "Over 2.4 lakh citizens affected across Dhubri, Barpeta, and Dhemaji. Sluice gates open."
    },
    {
        "id": "NEWS-04",
        "time": "2 hrs ago",
        "agency": "State Disaster Management Authority (SDMA - Kerala)",
        "headline": "Heavy cloudburst alert issued for Idukki and Wayanad; Landslide early warning sensors triggered.",
        "category": "Landslide Watch",
        "severity": "HIGH",
        "impact": "Night vehicular movement restricted along mountain passes. Safe high-ground shelters opened."
    },
    {
        "id": "NEWS-05",
        "time": "3 hrs ago",
        "agency": "Press Information Bureau (PIB / MHA)",
        "headline": "Cabinet Secretary chairs National Crisis Management Committee (NCMC) review meeting on monsoon disaster preparedness.",
        "category": "National Review",
        "severity": "INFO",
        "impact": "Armed Forces, Coast Guard, and NDRF placed on 24x7 immediate standby for airborne and amphibious relief."
    }
]
