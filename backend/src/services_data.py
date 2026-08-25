"""
Services Data - All 25 key services

This is the data we'll seed into DynamoDB
"""

SERVICES_DATA = [
    {
        "service_id": "DOT_NUMBER",
        "name": "US DOT Number",
        "category": "federal",
        "priority": 1,
        "deadline": "ASAP",
        "cost": 0,
        "description": "Federal identifier for all commercial motor vehicles",
        "required_when": "always"
    },
    {
        "service_id": "MC_AUTHORITY",
        "name": "MC Authority",
        "category": "federal",
        "priority": 2,
        "deadline": "Before interstate operation",
        "cost": 300,
        "description": "Motor Carrier operating authority for interstate for-hire carriers",
        "required_when": "operation_type == 'interstate'"
    },
    {
        "service_id": "IRP",
        "name": "IRP Registration",
        "category": "federal",
        "priority": 3,
        "deadline": "Before interstate operation",
        "cost": 400,
        "description": "International Registration Plan for multi-state vehicle apportionment",
        "required_when": "operation_type == 'interstate'"
    },
    {
        "service_id": "IFTA",
        "name": "IFTA Filing",
        "category": "federal",
        "priority": 4,
        "deadline": "Quarterly (Jan, Apr, Jul, Oct)",
        "cost": 0,
        "description": "International Fuel Tax Agreement quarterly reporting",
        "required_when": "operation_type == 'interstate'"
    },
    {
        "service_id": "UCR",
        "name": "UCR Registration",
        "category": "federal",
        "priority": 5,
        "deadline": "Oct 1 - Dec 31 (annually)",
        "cost": 300,
        "description": "Unified Carrier Registration for interstate commerce",
        "required_when": "operation_type == 'interstate'"
    },
    {
        "service_id": "FORM_2290",
        "name": "Form 2290 (Highway Use Tax)",
        "category": "federal",
        "priority": 6,
        "deadline": "July 1 - Aug 31 (annually)",
        "cost": 100,
        "description": "Federal tax for vehicles with GVW >= 55,000 lbs",
        "required_when": "gvwr >= 55000"
    },
    {
        "service_id": "CARB_ARB_CERTIFICATE",
        "name": "CARB ARB Certificate",
        "category": "california",
        "priority": 7,
        "deadline": "12/31 (annually)",
        "cost": 250,
        "description": "California Air Resources Board certificate for vehicles > 14k GVW",
        "required_when": "state == 'CA' and gvwr > 14000"
    },
    {
        "service_id": "CLEAN_TRUCK_CHECK",
        "name": "Clean Truck Check (SB210)",
        "category": "california",
        "priority": 8,
        "deadline": "Every 2 years",
        "cost": 150,
        "description": "California emissions testing for heavy trucks",
        "required_when": "state == 'CA' and gvwr > 14000"
    },
    {
        "service_id": "CA_NUMBER",
        "name": "California Number (CA#)",
        "category": "california",
        "priority": 9,
        "deadline": "Before CA operations",
        "cost": 0,
        "description": "California Highway Patrol identifier (7-10 business days to obtain)",
        "required_when": "state == 'CA'"
    },
    {
        "service_id": "HAZMAT_LICENSE",
        "name": "Hazmat License",
        "category": "federal",
        "priority": 10,
        "deadline": "Before hazmat operations",
        "cost": 200,
        "description": "License for transporting hazardous materials",
        "required_when": "cargo_type == 'hazmat'"
    },
    {
        "service_id": "PHMSA",
        "name": "PHMSA Registration",
        "category": "federal",
        "priority": 11,
        "deadline": "Before hazmat operations",
        "cost": 0,
        "description": "Pipeline and Hazardous Materials Safety Administration registration",
        "required_when": "cargo_type == 'hazmat'"
    },
    {
        "service_id": "DRUG_ALCOHOL_COMPLIANCE",
        "name": "Drug & Alcohol Compliance",
        "category": "federal",
        "priority": 12,
        "deadline": "Before driver operation",
        "cost": 195,
        "description": "DOT-required drug and alcohol testing program",
        "required_when": "always"
    },
    {
        "service_id": "EPN",
        "name": "EPN (Driver License Monitoring)",
        "category": "federal",
        "priority": 13,
        "deadline": "Before driver hiring",
        "cost": 0,
        "description": "Employer Pull Notice to monitor driver licenses",
        "required_when": "always"
    },
    {
        "service_id": "TEXAS_MOTOR_CARRIER",
        "name": "Texas Motor Carrier Registration",
        "category": "texas",
        "priority": 14,
        "deadline": "Before TX operations",
        "cost": 0,
        "description": "Texas Motor Carrier Credentialing System (TxMCCS)",
        "required_when": "state == 'TX'"
    },
    {
        "service_id": "MCS_150_UPDATE",
        "name": "MCS-150 Biennial Update",
        "category": "federal",
        "priority": 15,
        "deadline": "Every 2 years",
        "cost": 0,
        "description": "Biennial Motor Carrier Safety Report update",
        "required_when": "always"
    },
    {
        "service_id": "BOC_3",
        "name": "BOC-3 (Blanket of Coverage)",
        "category": "federal",
        "priority": 16,
        "deadline": "Only on ownership change",
        "cost": 0,
        "description": "Designates legal process agent for interstate carriers",
        "required_when": "operation_type == 'interstate'"
    },
    {
        "service_id": "CONNECTICUT_HUT_PERMIT",
        "name": "Connecticut HUT Permit",
        "category": "connecticut",
        "priority": 17,
        "deadline": "Before CT operations",
        "cost": 150,
        "description": "Connecticut weight distance permit",
        "required_when": "state == 'CT'"
    },
    {
        "service_id": "KENTUCKY_PERMIT",
        "name": "Kentucky Weight Distance Permit",
        "category": "kentucky",
        "priority": 18,
        "deadline": "Before KY operations",
        "cost": 200,
        "description": "Required if GVW > 26,000 lbs",
        "required_when": "state == 'KY' and gvwr > 26000"
    },
    {
        "service_id": "NEW_YORK_HUT_PERMIT",
        "name": "New York HUT Permit",
        "category": "new_york",
        "priority": 19,
        "deadline": "Before NY operations",
        "cost": 250,
        "description": "New York weight-distance permit (valid 3 years)",
        "required_when": "state == 'NY'"
    },
    {
        "service_id": "PREPASS",
        "name": "PrePass Account",
        "category": "optional",
        "priority": 20,
        "deadline": "Anytime",
        "cost": 0,
        "description": "Weigh station and toll bypass system (optional, saves time)",
        "required_when": "optional"
    },
    {
        "service_id": "SAFETY_AUDIT",
        "name": "Safety Audit",
        "category": "federal",
        "priority": 21,
        "deadline": "Before interstate operations",
        "cost": 0,
        "description": "FMCSA safety audit for new interstate entrants",
        "required_when": "operation_type == 'interstate' and is_new_carrier"
    },
    {
        "service_id": "DRIVER_QUALIFICATION_FILES",
        "name": "Driver Qualification Files (DQF)",
        "category": "federal",
        "priority": 22,
        "deadline": "Before driver operation",
        "cost": 0,
        "description": "Maintain driver documentation (license, medical, pre-employment)",
        "required_when": "always"
    },
    {
        "service_id": "VEHICLE_MAINTENANCE_RECORDS",
        "name": "Vehicle Maintenance Program",
        "category": "federal",
        "priority": 23,
        "deadline": "Ongoing",
        "cost": 0,
        "description": "FMCSA-required vehicle maintenance and inspection records",
        "required_when": "always"
    },
    {
        "service_id": "HOURS_OF_SERVICE_COMPLIANCE",
        "name": "Hours of Service Compliance",
        "category": "federal",
        "priority": 24,
        "deadline": "Ongoing",
        "cost": 0,
        "description": "Driver hours tracking and compliance with federal regulations",
        "required_when": "always"
    },
]