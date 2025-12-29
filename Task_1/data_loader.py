import os
from typing import List, Dict, Any, Optional
from PIL import Image
from schemas import Invoice, LineItems

SAMPLE_FOLDER_PATH = "C:\\Users\\Ahmad Raza\\Desktop\\structured_output\\sample"

def load_local_images() -> List[Dict[str, Any]]:
    """
    Loads all supported image files from the local 'sample' folder.
    Returns a list of dictionaries containing 'image' (PIL Object) and 'id' (filename).
    """
    supported_formats = (".jpg", ".jpeg", ".png", ".webp")
    processed_samples = []

    if not os.path.exists(SAMPLE_FOLDER_PATH):
        raise FileNotFoundError(f"The folder '{SAMPLE_FOLDER_PATH}' does not exist. Please create it and add images.")

    print(f"Scanning folder: {SAMPLE_FOLDER_PATH}...")
    
    files = os.listdir(SAMPLE_FOLDER_PATH)
    
    for filename in files:
        if filename.lower().endswith(supported_formats):
            file_path = os.path.join(SAMPLE_FOLDER_PATH, filename)
            try:
                # Open the image
                img = Image.open(file_path)
                
                # We load the data immediately to keep the file content in memory
                # This prevents "Too many open files" errors later
                img.load() 
                
                processed_samples.append({
                    "image": img,
                    "id": filename, # We use the filename as the unique ID
                    "metadata": {}  # No external metadata for local files
                })
            except Exception as e:
                print(f"Error loading image {filename}: {e}")

    print(f"Successfully loaded {len(processed_samples)} images from local folder.")
    return processed_samples

def get_ground_truth(invoice_filename: str) -> Optional[Invoice]:
    """
    Provides a manually curated ground truth based on the filename.
    """
    # MAP YOUR FILES HERE
    # You must look at the file 'invoice_01.jpg' in your folder 
    # and type the correct data below.
    
    sample_ground_truths = {
        
        "X00016469612.jpg": Invoice(
            vendor_name="BOOK TA K",
            invoice_id="TD011667104",
            subtotal=None,
            tax_amount=None,
            cash=10.00,
            change=1.00,
            discount=0.00,
            total_amount=9.00,
            line_items=[
                LineItems(name="KF MODELLING CLAY KIDDY FISH", quantity=1 , price=9.00)
            ]
        ),
        "X00016469619.jpg": Invoice(
            vendor_name="INDAH GIFT & HOME DECO",
            invoice_id=None,
            subtotal=None,
            tax_amount=None,
            cash=None,
            change=None,
            discount=5.59,
            total_amount=9.00,
            line_items=[
                LineItems(name="ST-PRIVILLAGE CARD/GD INDAH ", quantity=1 , price=10.00),
                LineItems(name="GF-TABLE LAMP/STITCH <i>", quantity=1 , price=55.90)
            ]
        ),
        "X00016469620.jpg": Invoice(
            vendor_name="MR D.I.Y SDN BHD",
            invoice_id=None,
            subtotal=None,
            tax_amount=None,
            cash=50.00,
            change=16.10,
            discount=0.02,
            total_amount=33.90,
            line_items=[
                LineItems(name="CHOPPING BOARD 35.5x25.5CM", quantity=1 , price=19.00),
                LineItems(name="AIR PRESSURE SPRAYER SX-575-1 1.5L", quantity=1 , price=8.02),
                LineItems(name="WAXCO WINDSHILED CLEANER 120ML", quantity=1 , price=3.02),
                LineItems(name="BOPP TAPE 48MM*100M CLEAR", quantity=1 , price=3.88)
            ]
        ),
        "X00016469669.png": Invoice(
            vendor_name="ABC HO TRADING",
            invoice_id=None,
            subtotal=None,
            tax_amount=None,
            cash=101.00,
            change=70.00,
            discount=None,
            total_amount=31.00,
            line_items=[
                LineItems(name="Plastic", quantity=2, price=15.50)
            ]
        ),
        "X51005200938.jpg": Invoice(
            vendor_name="PERNIAGAAN ZHENG HUI",
            invoice_id="CS00082552",
            subtotal=106.10,
            tax_amount=6.37,
            cash=112.45,
            change=0.00,
            discount=0.00,
            total_amount=112.45,
            line_items=[
                LineItems(name="11\" PROWESS H/DUTY SILICONE GUN G-D2", quantity=1 , price=15.00),
                LineItems(name="X'TRASEAL RTV ACETIC SILICONE SA-107", quantity=3 , price=21.00),
                LineItems(name="CENTRAL PUNCH SET 3PCS - 1/4\", 5/32\", 1/4\"", quantity=1 , price=18.00),
                LineItems(name="24\" MARKSMAN PIPE WRENCH", quantity=1 , price=50.00),
                LineItems(name="PVC WIRE TAPE 1PC X 7YD", quantity=3 , price=2.10)
            ]
        ),
        "X51005361883.jpg": Invoice(
            vendor_name="TEO HENG STATIONERY & BOOKS",
            invoice_id="CS1801/26874",
            subtotal=4.60,
            tax_amount=0.28,
            cash=4.90,
            change=0.00,
            discount=0.00,
            total_amount=4.90,
            line_items=[
                LineItems(name="JIANYU STELL RULER 30CM THICK", quantity=1 , price=3.30),
                LineItems(name="LAMINATE FILM", quantity=1 , price=1.30)
            ]
        ),    
        "X51005361950.jpg": Invoice(
            vendor_name="99 SPEED MART S/B",
            invoice_id="18287/102/T0049",
            subtotal=2.36,
            tax_amount=0.14,
            cash=5.00,
            change=2.50,
            discount=0.00,
            total_amount=2.50,
            line_items=[
                LineItems(name="1973 GARBAGE BAG (BLUE) 74C", quantity=1 , price=1.25),
                LineItems(name="1974 GARBAGE BAG (GREEN) 74", quantity=1 , price=1.25)
            ]
         ),
         "X51005444033.jpg": Invoice(
            vendor_name="BENS INDEPENDENT GROCER SDN. BHD",
            invoice_id="BAT02201803120255",
            subtotal=74.17,
            tax_amount=3.03,
            cash=100.00,
            change=22.80,
            discount=0.00,
            total_amount=77.20,
            line_items=[
                LineItems(name="Dole Pineapple Pcs", quantity=3 , price=23.70),
                LineItems(name="Evian Mineral Water 6x1.25L", quantity=1 , price=53.50)
            ]
        ),
         "X51005453802.jpg": Invoice(
            vendor_name="LIAN HING STATIONERY SDN BHD",
            invoice_id="CS-20322",
            subtotal=150.00,
            tax_amount=9.00,
            cash=200.00,
            change=41.00,
            discount=0.00,
            total_amount=159.00,
            line_items=[
                LineItems(name="Durafile H399 (110 x 95mm) Name Badge (H)", quantity=200 , price=116.60),
                LineItems(name="809 Metal Name Badge Clip - 100's", quantity=2 , price=42.40)
            ]
        ),
        "X51005453804.jpg": Invoice(
            vendor_name="LIAN HING STATIONERY SDN BHD",
            invoice_id="CS-20243",
            subtotal=11.32,
            tax_amount=0.68,
            cash=20.00,
            change=8.00,
            discount=0.00,
            total_amount=12.00,
            line_items=[
                LineItems(name="F/Castell 187057-75 Tack-It 75g- White (new)", quantity=2 , price=12.00)
            ]
        ),
        "X51005568829.jpg": Invoice(
            vendor_name="THAI DELICIOUS RESTAURANT",
            invoice_id="01-36870",
            subtotal=92.80,
            tax_amount=0.00,
            cash=100.00,
            change=7.20,
            discount=0.00,
            total_amount=92.80,
            line_items=[
                LineItems(name="06S BRAISED PORK LEG SMALL", quantity=1 , price=20.00),
                LineItems(name="32 PHRANAKON SALTED EGG SQUID", quantity=1 , price=28.00),
                LineItems(name="51 GARLIC FRIED KAILAN", quantity=1 , price=13.00),
                LineItems(name="84 THAI STYLE KERABU TOFU", quantity=1 , price=15.00),
                LineItems(name="130 PLAIN RICE", quantity=4 , price=7.20),
                LineItems(name="113 COCONUT THAI", quantity=1 , price=6.50),
                LineItems(name="116 DISTILLED WATER", quantity=1 , price=0.60),
                LineItems(name="106B COLD PANDAN GINGER TEA", quantity=1 , price=2.50)
            ]
        ),
        "X51005605286.jpg": Invoice(
            vendor_name="AEON CO. (M) BHD",
            invoice_id="2018020951320023885",
            subtotal=5.57,
            tax_amount=0.33,
            cash=10.00,
            change=4.10,
            discount=0.00,
            total_amount=5.90,
            line_items=[
                LineItems(name="STERILE FILTRAT", quantity=1 , price=5.90)
            ]
        ),
        "X51005675095.jpg": Invoice(
            vendor_name="SUN VICTORY SDN BHD",
            invoice_id="0207140118000488",
            subtotal=3.77,
            tax_amount=0.23,
            cash=4.00,
            change=0.00,
            discount=0.00,
            total_amount=4.00,
            line_items=[
                LineItems(name="Parking Fee Rate A", quantity=1 , price=4.00)
            ]
        ),   
        "X51005676547.jpg": Invoice(
            vendor_name="SYARIKAT PERNIAGAAN GIN KEE",
            invoice_id="CS00012726",
            subtotal=12.00,
            tax_amount=0.72,
            cash=12.72,
            change=0.00,
            discount=0.00,
            total_amount=12.72,
            line_items=[
                LineItems(name="GLOVE 1200 (PER PAIR)", quantity=6 , price=12.72)
            ]
        ),
        "X51005711452.jpg": Invoice(
            vendor_name="Gerbang Alaf Restaurants Sdn Bhd",
            invoice_id="003621900066840",
            subtotal=23.96,
            tax_amount=1.44,
            cash=26.00,
            change=0.60,
            discount=0.00,
            total_amount=25.40,
            line_items=[
                LineItems(name="M McChicken", quantity=1 , price=9.50),
                LineItems(name="McChicken", quantity=1 , price=5.00),
                LineItems(name="9Nuggets", quantity=1 , price=10.90)
            ]
        ),
        "X51005712021.jpg": Invoice(
            vendor_name="HAPPY SNACKS ENTERPRISE",
            invoice_id="HP01-188357",
            subtotal=25.30,
            tax_amount=1.52,
            cash=50.00,
            change=23.20,
            discount=0.00,
            total_amount=26.80,
            line_items=[
                LineItems(name="350PCS FRUIT PLUS - APPLE", quantity=1 , price=14.31),
                LineItems(name="300PCS LOT100 CANDY - ASSORTED", quantity=1 , price=12.51)
            ]
        ),
        "X51005719862.jpg": Invoice(
            vendor_name="99 SPEED MART S/B",
            invoice_id="18297/102/T0173",
            subtotal=3.49,
            tax_amount=0.21,
            cash=10.00,
            change=6.30,
            discount=0.00,
            total_amount=3.70,
            line_items=[
                LineItems(name="2485 LABOOST DRINKING WATER", quantity=1 , price=0.50),
                LineItems(name="7094 NEOBUN PLASTER 10PCS", quantity=1 , price=3.20)
            ]
        ),
        "X51005806685.jpg": Invoice(
            vendor_name="ADVANCO COMPANY",
            invoice_id="389772",
            subtotal=27.36,
            tax_amount=1.64,
            cash=50.00,
            change=21.00,
            discount=0.00,
            total_amount=29.00,
            line_items=[
                LineItems(name="CANON PG-47BK E400 BLACK FINE (", quantity=1 , price=29.00)
            ]
        ),
        "X51006008197.jpg": Invoice(
            vendor_name="RELAIS TOTAL OULMES",
            invoice_id="V201855892",
            subtotal=56.00,
            tax_amount=None,
            cash=56.00,
            change=0.00,
            discount=0.00,
            total_amount=56.00,
            line_items=[
                LineItems(name="CAFE CREME", quantity=2 , price=24.00),
                LineItems(name="CAFE EXPRESSO", quantity=2 , price=20.00),
                LineItems(name="CHOCOLAT CHAUD", quantity=1 , price=12.00)
            ]
        ),
        "X51006401836.jpg": Invoice(
            vendor_name="FIVE STAR CASH & CARRY",
            invoice_id="00522899",
            subtotal=18.68,
            tax_amount=1.12,
            cash=50.00,
            change=30.20,
            discount=0.00,
            total_amount=19.80,
            line_items=[
                LineItems(name="[MAP]KISMIS 500GM", quantity=2 , price=19.80)
            ]
        )
   }

    gt_invoice = sample_ground_truths.get(invoice_filename)
    
    if gt_invoice:
        return gt_invoice
    
    print(f"Warning: No ground truth defined for file '{invoice_filename}'. Comparison will fail for this file.")
    # Returning an empty invoice ensures the code runs, but accuracy will be 0%
    return Invoice()