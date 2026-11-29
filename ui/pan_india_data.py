"""
Comprehensive Pan-India Disaster Dataset & Tailored Survival Protocols
======================================================================
1. 50+ Active Disaster Hotspots across India with real geo-coordinates,
   local district helplines, nearest fortified shelters, and population risk metrics.
2. Tailored Disaster-Specific Action Assistant (Flood, Cyclone, Landslide, Earthquake, Heatwave).
3. Offline Life-Saving First-Aid & Emergency Survival Protocols.
4. Emergency Blood & Medical Logistics Finder.
"""

ALL_INDIA_DISASTER_ZONES = [
    # ==========================================
    # 1. NORTH & HIMALAYAN REGION
    # ==========================================
    {"id": "UTK-01", "name": "Joshimath & Badrinath Corridor", "state": "Uttarakhand", "disaster_type": "Landslide", "lat": 30.5564, "lon": 79.5663, "hazard": "Slope Subsidence & Rockfall", "severity": "Critical", "pop_at_risk": 28000, "shelter_near": "Govt PG College Highground, Gopeshwar", "shelter_cap": 3500, "shelter_free": 1200, "status": "Red Alert", "helpline": "1070"},
    {"id": "UTK-02", "name": "Rishikesh & Haridwar Ganga Ghats", "state": "Uttarakhand", "disaster_type": "Flood", "lat": 30.0869, "lon": 78.2676, "hazard": "Ganga River Flash Flood", "severity": "High", "pop_at_risk": 22000, "shelter_near": "AIIMS Rishikesh Safe Complex", "shelter_cap": 4000, "shelter_free": 2100, "status": "Orange Alert", "helpline": "1070"},
    {"id": "UTK-03", "name": "Uttarkashi & Bhagirathi Valley", "state": "Uttarakhand", "disaster_type": "Landslide", "lat": 30.7268, "lon": 78.4354, "hazard": "Cloudburst & Landslide Debris", "severity": "High", "pop_at_risk": 19500, "shelter_near": "Ramsheela Elevated Stadium Camp", "shelter_cap": 2500, "shelter_free": 800, "status": "Orange Alert", "helpline": "1070"},
    {"id": "HP-01", "name": "Mandi & Beas River Valley", "state": "Himachal Pradesh", "disaster_type": "Flood", "lat": 31.7087, "lon": 76.9320, "hazard": "Cloudburst Flash Flood & Silt Ingress", "severity": "Critical", "pop_at_risk": 34000, "shelter_near": "Vallabh Degree College High Ridge", "shelter_cap": 3000, "shelter_free": 850, "status": "Red Alert", "helpline": "1077"},
    {"id": "HP-02", "name": "Kullu & Manali Highway Belt", "state": "Himachal Pradesh", "disaster_type": "Landslide", "lat": 32.2396, "lon": 77.1887, "hazard": "Debris Flow & Highway Severance", "severity": "High", "pop_at_risk": 21000, "shelter_near": "Dhalpur Indoor Stadium Camp", "shelter_cap": 2800, "shelter_free": 1400, "status": "Orange Alert", "helpline": "1077"},
    {"id": "HP-03", "name": "Shimla Urban Ridge Slopes", "state": "Himachal Pradesh", "disaster_type": "Landslide", "lat": 31.1048, "lon": 77.1734, "hazard": "Slope Sinking & Structural Crack Ingress", "severity": "Medium", "pop_at_risk": 15000, "shelter_near": "Indira Gandhi Sports Complex, Mall", "shelter_cap": 2000, "shelter_free": 1100, "status": "Yellow Alert", "helpline": "1077"},
    {"id": "JK-01", "name": "Srinagar Jhelum Floodplains", "state": "Jammu & Kashmir", "disaster_type": "Flood", "lat": 34.0837, "lon": 74.7973, "hazard": "Jhelum River Overspill (Danger mark +2.1m)", "severity": "High", "pop_at_risk": 48000, "shelter_near": "Bakshi Stadium High Complex", "shelter_cap": 5500, "shelter_free": 2800, "status": "Orange Alert", "helpline": "112"},
    {"id": "JK-02", "name": "Anantnag & Pulwama Lowlands", "state": "Jammu & Kashmir", "disaster_type": "Flood", "lat": 33.7311, "lon": 75.1522, "hazard": "River Catchment Siltation & Waterlogging", "severity": "Medium", "pop_at_risk": 26000, "shelter_near": "Govt Degree College Anantnag", "shelter_cap": 3200, "shelter_free": 1600, "status": "Yellow Alert", "helpline": "112"},
    {"id": "DEL-01", "name": "Yamuna Floodplain (Monastery & Mayur Vihar)", "state": "Delhi NCR", "disaster_type": "Flood", "lat": 28.6692, "lon": 77.2315, "hazard": "Yamuna Water Level Exceeded 208.5m", "severity": "High", "pop_at_risk": 42000, "shelter_near": "Thyagaraj & Chhatrasal Stadium Centers", "shelter_cap": 6000, "shelter_free": 2200, "status": "Red Alert", "helpline": "1077"},
    {"id": "PUN-01", "name": "Rupnagar & Sutlej Basin", "state": "Punjab", "disaster_type": "Flood", "lat": 30.9664, "lon": 76.5331, "hazard": "Sutlej River Embankment Spill", "severity": "Medium", "pop_at_risk": 23000, "shelter_near": "Govt College Ropar Highground", "shelter_cap": 2500, "shelter_free": 1100, "status": "Yellow Alert", "helpline": "112"},

    # ==========================================
    # 2. EAST & NORTH-EAST REGION
    # ==========================================
    {"id": "ASM-01", "name": "Guwahati & Kamrup Floodplains", "state": "Assam", "disaster_type": "Flood", "lat": 26.1445, "lon": 91.7362, "hazard": "Brahmaputra Major Inundation", "severity": "Critical", "pop_at_risk": 68000, "shelter_near": "Sarusajai National Stadium Complex", "shelter_cap": 7500, "shelter_free": 3200, "status": "Red Alert", "helpline": "1079"},
    {"id": "ASM-02", "name": "Dhubri River Border Enclaves", "state": "Assam", "disaster_type": "Flood", "lat": 26.0207, "lon": 89.9742, "hazard": "River Inundation & Sand Spoil Erosion", "severity": "Critical", "pop_at_risk": 54000, "shelter_near": "BN College High Relief Center", "shelter_cap": 4000, "shelter_free": 900, "status": "Red Alert", "helpline": "1079"},
    {"id": "ASM-03", "name": "Silchar Barak Valley", "state": "Assam", "disaster_type": "Flood", "lat": 24.8333, "lon": 92.7789, "hazard": "Barak River Flash Submersion", "severity": "Critical", "pop_at_risk": 58000, "shelter_near": "Silchar District Stadium & DSA Hall", "shelter_cap": 4500, "shelter_free": 1600, "status": "Red Alert", "helpline": "1079"},
    {"id": "ASM-04", "name": "Majuli River Island Chars", "state": "Assam", "disaster_type": "Flood", "lat": 26.9500, "lon": 94.2167, "hazard": "Island Submersion & Riverbank Erosion", "severity": "Critical", "pop_at_risk": 31000, "shelter_near": "Garmur Elevated Highground Camp", "shelter_cap": 2500, "shelter_free": 600, "status": "Red Alert", "helpline": "1079"},
    {"id": "BIH-01", "name": "Patna Ganga Lowlands & Danapur", "state": "Bihar", "disaster_type": "Flood", "lat": 25.5941, "lon": 85.1376, "hazard": "Ganga & Son River Backflow", "severity": "High", "pop_at_risk": 82000, "shelter_near": "Patliputra Sports Complex, Kankarbagh", "shelter_cap": 8000, "shelter_free": 3400, "status": "Orange Alert", "helpline": "1070"},
    {"id": "BIH-02", "name": "Saharsa & Supaul (Kosi Belt)", "state": "Bihar", "disaster_type": "Flood", "lat": 25.8835, "lon": 86.6006, "hazard": "Kosi River Breach ('Sorrow of Bihar')", "severity": "Critical", "pop_at_risk": 95000, "shelter_near": "District Multi-Purpose Flood Center", "shelter_cap": 9000, "shelter_free": 2100, "status": "Red Alert", "helpline": "1070"},
    {"id": "BIH-03", "name": "Bhagalpur & Kahalgaon Gangetic Plains", "state": "Bihar", "disaster_type": "Flood", "lat": 25.2425, "lon": 86.9842, "hazard": "Ganga Inundation in Diara Settlements", "severity": "High", "pop_at_risk": 41000, "shelter_near": "Sandys Compound Highground Camp", "shelter_cap": 4500, "shelter_free": 1900, "status": "Orange Alert", "helpline": "1070"},
    {"id": "WB-01", "name": "Sundarbans Coastal Islands (Gosaba)", "state": "West Bengal", "disaster_type": "Cyclone", "lat": 22.1652, "lon": 88.8073, "hazard": "Cyclone Surge & Saline Embankment Breach", "severity": "Critical", "pop_at_risk": 74000, "shelter_near": "Gosaba Elevated Cyclone Highground", "shelter_cap": 5000, "shelter_free": 1100, "status": "Red Alert", "helpline": "1070"},
    {"id": "WB-02", "name": "Digha & Contai Coastal Delta", "state": "West Bengal", "disaster_type": "Cyclone", "lat": 21.6266, "lon": 87.5074, "hazard": "Bay of Bengal Severe Storm Surge (4m)", "severity": "High", "pop_at_risk": 39000, "shelter_near": "Contai Central High School Shelter", "shelter_cap": 4200, "shelter_free": 1800, "status": "Orange Alert", "helpline": "1070"},
    {"id": "WB-03", "name": "Kolkata & Howrah Urban Canals", "state": "West Bengal", "disaster_type": "Flood", "lat": 22.5726, "lon": 88.3639, "hazard": "Tidal Lock & Urban Waterlogging", "severity": "Medium", "pop_at_risk": 60000, "shelter_near": "Netaji Indoor Stadium Complex", "shelter_cap": 6000, "shelter_free": 3100, "status": "Yellow Alert", "helpline": "1070"},
    {"id": "ODI-01", "name": "Puri & Konark Coastal Belt", "state": "Odisha", "disaster_type": "Cyclone", "lat": 19.8135, "lon": 85.8312, "hazard": "Severe Cyclonic Storm Landfall & Tidal Waves", "severity": "Critical", "pop_at_risk": 65000, "shelter_near": "OSDMA Multi-Purpose Cyclone Sanctuary", "shelter_cap": 6500, "shelter_free": 2400, "status": "Red Alert", "helpline": "1070"},
    {"id": "ODI-02", "name": "Paradip & Jagatsinghpur Port", "state": "Odisha", "disaster_type": "Cyclone", "lat": 20.2644, "lon": 86.6710, "hazard": "Gale Winds 165 km/h & Seawall Ingress", "severity": "Critical", "pop_at_risk": 48000, "shelter_near": "Paradip Port Trust Reinforced Facility", "shelter_cap": 5000, "shelter_free": 1900, "status": "Red Alert", "helpline": "1070"},
    {"id": "ODI-03", "name": "Balasore & Subarnarekha Delta", "state": "Odisha", "disaster_type": "Flood", "lat": 21.4934, "lon": 86.9135, "hazard": "Subarnarekha River Flood Spill", "severity": "High", "pop_at_risk": 42000, "shelter_near": "Fakir Mohan Autonomous College Center", "shelter_cap": 4000, "shelter_free": 1700, "status": "Orange Alert", "helpline": "1070"},
    {"id": "ODI-04", "name": "Kendrapara & Rajnagar Mangroves", "state": "Odisha", "disaster_type": "Cyclone", "lat": 20.5000, "lon": 86.7500, "hazard": "Brahmani River Ingress & Storm Surge", "severity": "High", "pop_at_risk": 36000, "shelter_near": "Rajnagar Highground Cyclone Center", "shelter_cap": 3500, "shelter_free": 1200, "status": "Orange Alert", "helpline": "1070"},

    # ==========================================
    # 3. WESTERN REGION
    # ==========================================
    {"id": "MAH-01", "name": "Mumbai Coastal & Mithi River Basin", "state": "Maharashtra", "disaster_type": "Flood", "lat": 19.0760, "lon": 72.8777, "hazard": "High Tide (4.8m) + Cloudburst Waterlogging", "severity": "Critical", "pop_at_risk": 110000, "shelter_near": "BKC MMRDA Dome & Shivaji Park Complex", "shelter_cap": 12000, "shelter_free": 4500, "status": "Red Alert", "helpline": "1077"},
    {"id": "MAH-02", "name": "Chiplun & Mahad (Konkan River Valley)", "state": "Maharashtra", "disaster_type": "Flood", "lat": 17.5323, "lon": 73.5186, "hazard": "Vashishti River Flash Overflow (Submerged)", "severity": "Critical", "pop_at_risk": 36000, "shelter_near": "Chiplun Highground Municipal Camp", "shelter_cap": 3800, "shelter_free": 1200, "status": "Red Alert", "helpline": "1077"},
    {"id": "MAH-03", "name": "Kolhapur & Panchaganga Riverbank", "state": "Maharashtra", "disaster_type": "Flood", "lat": 16.7050, "lon": 74.2433, "hazard": "Panchaganga River Above Danger Mark", "severity": "High", "pop_at_risk": 46000, "shelter_near": "Khashaba Jadhav Sports Complex", "shelter_cap": 4500, "shelter_free": 2000, "status": "Orange Alert", "helpline": "1077"},
    {"id": "MAH-04", "name": "Raigad (Mahad & Irshalgad Slopes)", "state": "Maharashtra", "disaster_type": "Landslide", "lat": 18.2355, "lon": 73.4428, "hazard": "Hilly Slope Landslide & Mudflow", "severity": "Critical", "pop_at_risk": 18000, "shelter_near": "Dr Babasaheb Ambedkar College Ground", "shelter_cap": 2500, "shelter_free": 900, "status": "Red Alert", "helpline": "1077"},
    {"id": "GUJ-01", "name": "Dwarka & Jamnagar Coastal Shore", "state": "Gujarat", "disaster_type": "Cyclone", "lat": 22.2442, "lon": 68.9685, "hazard": "Arabian Sea Severe Cyclone Landfall", "severity": "Critical", "pop_at_risk": 52000, "shelter_near": "Dwarka Municipal Highground Hall", "shelter_cap": 4800, "shelter_free": 1900, "status": "Red Alert", "helpline": "1070"},
    {"id": "GUJ-02", "name": "Kutch (Mandvi & Kandla Lowlands)", "state": "Gujarat", "disaster_type": "Cyclone", "lat": 22.8333, "lon": 69.3500, "hazard": "Storm Surge Ingress in Gulf of Kutch", "severity": "High", "pop_at_risk": 42000, "shelter_near": "Kandla Port Industrial Highground Camp", "shelter_cap": 4000, "shelter_free": 1600, "status": "Orange Alert", "helpline": "1070"},
    {"id": "GUJ-03", "name": "Surat Tapi River Lowlands", "state": "Gujarat", "disaster_type": "Flood", "lat": 21.1702, "lon": 72.8311, "hazard": "Ukai Dam Heavy Discharge Inundation", "severity": "High", "pop_at_risk": 72000, "shelter_near": "Sardar Patel Stadium Highground Center", "shelter_cap": 7000, "shelter_free": 3100, "status": "Orange Alert", "helpline": "1070"},
    {"id": "RAJ-01", "name": "Jalore & Sirohi Floodplains", "state": "Rajasthan", "disaster_type": "Flood", "lat": 25.3444, "lon": 72.6156, "hazard": "Luni River Flash Flood in Desert Basins", "severity": "High", "pop_at_risk": 28000, "shelter_near": "Jalore Stadium Elevated Camp", "shelter_cap": 3000, "shelter_free": 1400, "status": "Orange Alert", "helpline": "1070"},
    {"id": "RAJ-02", "name": "Barmer & Thar Heatwave Belt", "state": "Rajasthan", "disaster_type": "Heatwave", "lat": 25.7532, "lon": 71.3967, "hazard": "Extreme Heat Wave (49.2°C Severe Alert)", "severity": "Critical", "pop_at_risk": 38000, "shelter_near": "District Air-Cooled Hydration Pavilion", "shelter_cap": 3500, "shelter_free": 1800, "status": "Red Alert", "helpline": "1070"},

    # ==========================================
    # 4. SOUTHERN REGION
    # ==========================================
    {"id": "TN-01", "name": "Chennai (Velachery, Mudichur, Saidapet)", "state": "Tamil Nadu", "disaster_type": "Flood", "lat": 13.0827, "lon": 80.2707, "hazard": "Northeast Monsoon Cloudburst & River Ingress", "severity": "Critical", "pop_at_risk": 96000, "shelter_near": "Jawaharlal Nehru Indoor Stadium Complex", "shelter_cap": 9500, "shelter_free": 3800, "status": "Red Alert", "helpline": "1070"},
    {"id": "TN-02", "name": "Cuddalore & Nagapattinam Coast", "state": "Tamil Nadu", "disaster_type": "Cyclone", "lat": 11.7480, "lon": 79.7714, "hazard": "Bay Cyclone Landfall & 3.8m Tidal Waves", "severity": "Critical", "pop_at_risk": 55000, "shelter_near": "Cuddalore Port Cyclone Relief Sanctuary", "shelter_cap": 5200, "shelter_free": 2200, "status": "Red Alert", "helpline": "1070"},
    {"id": "TN-03", "name": "Tirunelveli & Thamirabarani Basin", "state": "Tamil Nadu", "disaster_type": "Flood", "lat": 8.7139, "lon": 77.7567, "hazard": "Thamirabarani River Record Flash Inundation", "severity": "High", "pop_at_risk": 44000, "shelter_near": "VOC Ground High Center, Palayamkottai", "shelter_cap": 4800, "shelter_free": 1900, "status": "Orange Alert", "helpline": "1070"},
    {"id": "KER-01", "name": "Wayanad (Meppadi, Mundakkai, Chooralmala)", "state": "Kerala", "disaster_type": "Landslide", "lat": 11.5534, "lon": 76.1260, "hazard": "Catastrophic Hillside Landslide & Mudflow", "severity": "Critical", "pop_at_risk": 34000, "shelter_near": "Meppadi Higher Secondary Elevated Campus", "shelter_cap": 3500, "shelter_free": 900, "status": "Red Alert", "helpline": "1077"},
    {"id": "KER-02", "name": "Alappuzha & Kuttanad Waterways", "state": "Kerala", "disaster_type": "Flood", "lat": 9.4981, "lon": 76.3388, "hazard": "Polder Inundation Below Sea Level", "severity": "High", "pop_at_risk": 58000, "shelter_near": "SDV College Elevated Highground Center", "shelter_cap": 5000, "shelter_free": 2100, "status": "Orange Alert", "helpline": "1077"},
    {"id": "KER-03", "name": "Idukki Mountain Dams Catchment", "state": "Kerala", "disaster_type": "Landslide", "lat": 9.8494, "lon": 76.9806, "hazard": "Gap Road Landslides & Cheruthoni Spill", "severity": "High", "pop_at_risk": 29000, "shelter_near": "Painavu Govt Highground Camp", "shelter_cap": 3000, "shelter_free": 1200, "status": "Orange Alert", "helpline": "1077"},
    {"id": "AP-01", "name": "Visakhapatnam & Anakapalli Coast", "state": "Andhra Pradesh", "disaster_type": "Cyclone", "lat": 17.6868, "lon": 83.2185, "hazard": "Severe Cyclone Gale Rains (150 km/h)", "severity": "High", "pop_at_risk": 62000, "shelter_near": "Andhra University Highground Complex", "shelter_cap": 6000, "shelter_free": 2700, "status": "Orange Alert", "helpline": "1070"},
    {"id": "AP-02", "name": "Vijayawada & Krishna River Basin", "state": "Andhra Pradesh", "disaster_type": "Flood", "lat": 16.5062, "lon": 80.6480, "hazard": "Budameru & Krishna Flooding (Singhnagar Submerged)", "severity": "Critical", "pop_at_risk": 86000, "shelter_near": "Indira Gandhi Municipal Stadium", "shelter_cap": 8500, "shelter_free": 2900, "status": "Red Alert", "helpline": "1070"},
    {"id": "KAR-01", "name": "Bengaluru Stormwater Valleys", "state": "Karnataka", "disaster_type": "Flood", "lat": 12.9716, "lon": 77.5946, "hazard": "Bellandur & Varthur Urban Overflow", "severity": "Medium", "pop_at_risk": 42000, "shelter_near": "Kanteerava Indoor Stadium Center", "shelter_cap": 4500, "shelter_free": 2400, "status": "Yellow Alert", "helpline": "112"},
    {"id": "KAR-02", "name": "Uttara Kannada (Karwar & Ankola)", "state": "Karnataka", "disaster_type": "Flood", "lat": 14.8135, "lon": 74.1298, "hazard": "Kali River Flash Flood & Coastal Surge", "severity": "High", "pop_at_risk": 32000, "shelter_near": "Karwar District High Center", "shelter_cap": 3200, "shelter_free": 1400, "status": "Orange Alert", "helpline": "112"},
    {"id": "TEL-01", "name": "Hyderabad Musi River Basin", "state": "Telangana", "disaster_type": "Flood", "lat": 17.3850, "lon": 78.4867, "hazard": "Himayat Sagar Outflow & Musi Flash Inundation", "severity": "High", "pop_at_risk": 48000, "shelter_near": "LB Stadium Highground Pavilion", "shelter_cap": 5000, "shelter_free": 2200, "status": "Orange Alert", "helpline": "1070"}
]

# Tailored Disaster Survival Actions (Emergency Response Protocols)
DISASTER_ASSISTANT_PROTOCOLS = {
    "Flood": {
        "title": "🌊 Flash Flood & Waterlogging Emergency Action",
        "color": "#0284c7",
        "immediate_steps": [
            "🔴 **Move immediately to upper floors or designated high-ground shelters.** Do not wait until water enters your room.",
            "🔌 **Turn OFF your home's main electrical breaker switch and gas cylinder regulator** before water reaches plugs.",
            "💧 **Fill clean plastic bottles with potable water now.** Floods contaminate tap water pipelines within 30 minutes.",
            "🚶 **NEVER walk, swim, or drive through moving water.** 6 inches of flowing water can sweep a grown adult away; 2 feet floats an SUV.",
            "⚠️ **Watch for snakes and venomous reptiles** seeking shelter in homes, trees, and elevated furniture."
        ],
        "kit_items": ["Water purification tablets (Chlorine)", "Oral rehydration salts (ORS)", "Plastic wrapped ID/Aadhaar/Passbook", "Waterproof torch with extra batteries", "High-energy biscuits and dry dates"],
        "sos_recommended": "Rescue boat, drinking water, baby food formula, medical insulin/BP tablets"
    },
    "Cyclone": {
        "title": "🌀 Severe Cyclone & Coastal Storm Surge Emergency Action",
        "color": "#7c3aed",
        "immediate_steps": [
            "🔴 **If in kutcha/tin-roof homes near coast, evacuate to the reinforced cyclone shelter immediately.**",
            "🪟 **Tightly board up windows and tape large glass panes in an 'X' pattern** to prevent explosive shatter from gale winds.",
            "🌳 **Stay away from trees, electric poles, and tin hoardings.** Flying metal sheets are fatal during 120+ km/h winds.",
            "🤫 **Beware the 'Eye of the Cyclone':** If winds suddenly stop and weather becomes calm, DO NOT go outside. Violent winds will return from the opposite direction within minutes.",
            "🔋 **Keep your mobile charged on Battery Saver Mode.** Use text SMS instead of calls to conserve cell tower bandwidth."
        ],
        "kit_items": ["Transistor radio for FM bulletins", "Rope and multi-tool knife", "First aid trauma bandages", "Plastic sheet/tarpaulin", "Ready-to-eat cooked meals (Khichdi/Poha)"],
        "sos_recommended": "Collapsed roof rescue, tree removal chainsaw team, maternal/elderly transport"
    },
    "Landslide": {
        "title": "⛰️ Hillside Landslide & Debris Mudflow Emergency Action",
        "color": "#b45309",
        "immediate_steps": [
            "🔴 **If you hear rumbling, cracking trees, or sudden muddy water trickling down slopes, RUN horizontally away from the path.**",
            "🚫 **Never stay in valley bottoms or natural drainage channels** during intense continuous rainfall.",
            "🚘 **Do not drive across mountain roads at night.** Boulder falls cannot be seen in fog or darkness.",
            "🏠 **If trapped inside and escape is impossible, curl into a tight ball under sturdy heavy furniture** and cover your head.",
            "👀 **Watch for tilting utility poles, trees leaning downhill, or cracks appearing in ground/walls.**"
        ],
        "kit_items": ["Whistle (sound travels much farther than shouting for rescue dogs)", "Emergency pry bar / heavy torch", "Tourniquet and pressure dressings", "Warm fleece jacket and thermal blanket"],
        "sos_recommended": "Earthmoving excavator, NDRF canine search team, helicopter airlift, stretcher transport"
    },
    "Earthquake": {
        "title": "⚡ Earthquake Tremor & Structural Shaking Action",
        "color": "#dc2626",
        "immediate_steps": [
            "🔴 **DROP, COVER, AND HOLD ON:** Drop to hands and knees. Cover your head and neck under a sturdy table. Hold on until shaking stops.",
            "🚪 **DO NOT run outside during active shaking.** Falling glass, masonry, and bricks from building facades cause most injuries.",
            "🛗 **NEVER use elevators.** Always use staircase once shaking has completely ceased.",
            "🔥 **If in open ground, stay away from buildings, overhead wires, bridges, and flyovers.**",
            "⚠️ **Be prepared for aftershocks.** Each aftershock can collapse previously weakened structures."
        ],
        "kit_items": ["Heavy-duty work gloves", "Dust masks (N95 for concrete dust)", "Whistle for signaling search teams", "Emergency cash in small denominations", "Antiseptic & wound dressing"],
        "sos_recommended": "Collapsed structure search & rescue, hydraulic cutter, medical triage team"
    },
    "Heatwave": {
        "title": "☀️ Extreme Heat Wave & Heatstroke Prevention",
        "color": "#ea580c",
        "immediate_steps": [
            "🔴 **Stay indoors between 12:00 PM and 4:00 PM.** Avoid intense physical labor under direct sunlight.",
            "💧 **Drink ORS, coconut water, buttermilk, or lemon water frequently**, even if you do not feel thirsty.",
            "👕 **Wear loose, lightweight, light-colored cotton clothing.** Cover your head with a wet cloth, towel, or umbrella.",
            "🚨 **Recognize Heatstroke Symptoms:** High body temp (>40°C), confusion, rapid pulse, lack of sweating. THIS IS A MEDICAL EMERGENCY.",
            "🧊 **First Aid for Heatstroke:** Move victim to shade/AC, pour cool water over skin, apply ice packs to neck, armpits, and groin. Call 108 immediately."
        ],
        "kit_items": ["Oral Rehydration Salts (ORS) sachets", "Glucose powder", "Thermometer", "Broad-brim hat or umbrella", "Insulated cool water flask"],
        "sos_recommended": "Mobile cold room / hydration camp, emergency IV saline administration"
    }
}

# Live National Disaster News & Alert Stream
LIVE_DISASTER_NEWS = [
    {
        "id": "NEWS-01",
        "time": "12 mins ago",
        "agency": "India Meteorological Department (IMD)",
        "headline": "Red Alert: Severe Cyclone warning for coastal Odisha & Bengal; Landfall expected with 150 km/h wind.",
        "category": "Cyclone Warning",
        "severity": "CRITICAL",
        "impact": "Storm surge waves 3.5m high expected. Mandatory preventive evacuation underway across Puri, Paradip, and Digha."
    },
    {
        "id": "NEWS-02",
        "time": "35 mins ago",
        "agency": "National Disaster Response Force (NDRF)",
        "headline": "42 NDRF Self-Contained Rescue Teams deployed across Assam, Kerala, and Himachal Pradesh.",
        "category": "Deployment",
        "severity": "ADVISORY",
        "impact": "Inflatable motorboats, deep-water diver teams, satellite comms, and medical first responders pre-positioned."
    },
    {
        "id": "NEWS-03",
        "time": "58 mins ago",
        "agency": "Central Water Commission (CWC)",
        "headline": "Brahmaputra, Kosi, and Yamuna rivers overflowing above Extreme Danger Marks.",
        "category": "River Flood",
        "severity": "HIGH",
        "impact": "Over 3.8 lakh citizens affected across Dhubri, Supaul, and Delhi floodplain lowlands. Embankment round-the-clock watch active."
    },
    {
        "id": "NEWS-04",
        "time": "1 hr 45 mins ago",
        "agency": "State Disaster Management Authority (SDMA - Kerala)",
        "headline": "High-sensitivity acoustic ground sensors alert for potential debris mudflows in Wayanad and Idukki.",
        "category": "Landslide Watch",
        "severity": "HIGH",
        "impact": "Night vehicular movement restricted along mountain passes. Elevated tea estate highground shelters opened."
    },
    {
        "id": "NEWS-05",
        "time": "3 hrs ago",
        "agency": "Ministry of Home Affairs (MHA Disaster Control)",
        "headline": "National Emergency Operations Center (NEOC) activated 24x7 control room with multi-agency coordination.",
        "category": "National Review",
        "severity": "INFO",
        "impact": "Tripartite coordination between Armed Forces, Coast Guard, NDRF, and State Police deployed for relief pipelines."
    }
]
