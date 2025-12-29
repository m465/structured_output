

TEST_CASES = [
    # --- CASE 1: Business Card (Simple Contact Info) ---
    {
        "id": 1,
        "type": "Business Card",
        "query": "Extract the person's full name, job title, email address, phone number, and the company website URL.",
        "source_text": """
        AGRO SOLUTIONS INC.
        -------------------
        Sarah Jenkins
        Senior Agronomist
        
        "Cultivating the Future"
        
        Office: +1-555-0199 
        Cell: +1-555-9988
        Email: s.jenkins@agrosolutions.com
        Web: www.agrosolutions.com
        Address: 123 Farm Lane, Topeka, KS 66603
        """
    },

    # --- CASE 2: Recipe (Nested List Extraction) ---
    {
        "id": 2,
        "type": "Recipe",
        "query": "Extract the recipe name, preparation time in minutes, cooking time in minutes, servings count, and a list of ingredients.",
        "source_text": """
        GRANDMA'S FAMOUS CHOCOLATE CHIP COOKIES
        
        The best cookies you'll ever eat!
        Prep time: 15 mins  |  Cook time: 10 mins  |  Yields: 24 cookies
        
        You will need:
        - 2 1/4 cups all-purpose flour
        - 1 tsp baking soda
        - 1 cup (2 sticks) salted butter, softened
        - 3/4 cup granulated sugar
        - 3/4 cup packed brown sugar
        - 1 tsp vanilla extract
        - 2 large eggs
        - 2 cups semi-sweet chocolate chips
        """
    },

    # --- CASE 3: Event Poster (Date/Time & Currency) ---
    {
        "id": 3,
        "type": "Event Poster",
        "query": "Extract the event title, the date of the event, the start time, the ticket price amount, and the venue location.",
        "source_text": """
        COME ONE COME ALL!
        
        *** CITY JAZZ FESTIVAL 2025 ***
        
        Featuring live performances by The Smooth Cats.
        
        When: October 15th, 2025
        Doors Open: 6:00 PM
        Show Starts: 7:30 PM
        
        Where: Central Park Amphitheater, New York
        
        Tickets: $25.00 General Admission / $50.00 VIP
        Available at the door.
        """
    },

    # --- CASE 4: Technical Spec Sheet (Units & Dimensions) ---
    {
        "id": 4,
        "type": "Technical Spec",
        "query": "Extract the device model name, screen size in inches, battery capacity in mAh, storage size in GB, and water resistance rating.",
        "source_text": """
        Smartphone Model X-200 Pro
        
        Specifications:
        - Display: 6.7 inch Super AMOLED
        - Processor: Octa-core 3.0GHz
        - Memory: 12GB RAM
        - Storage: 256GB Internal
        - Battery: 5000 mAh Li-ion (Fast Charging)
        - Durability: IP68 Water and Dust Resistant
        - OS: Android 15
        """
    },

    # --- CASE 5: Traffic Ticket (Legal/Mixed Data) ---
    {
        "id": 5,
        "type": "Traffic Ticket",
        "query": "Extract the citation number, violation date, violation code, violation description, and the total fine amount.",
        "source_text": """
        STATE POLICE DEPARTMENT - TRAFFIC CITATION
        ------------------------------------------
        Citation #: T-99887766
        Date: 05/12/2024  Time: 14:30
        
        Vehicle: Toyota Camry, Silver
        Plate: ABC-1234
        
        VIOLATION DETAILS:
        Code: VC 22350
        Desc: Unsafe Speed / Speeding (85 mph in 65 mph zone)
        
        PENALTY ASSESSMENT:
        Base Fine: $230.00
        Court Fees: $120.00
        Total Due: $350.00
        
        Payment due by: 06/15/2024
        """
    }
]