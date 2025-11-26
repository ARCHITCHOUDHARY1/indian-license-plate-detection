"""
Indian License Plate Format Reference and Validation

Indian license plates follow specific formats mandated by the Motor Vehicles Act.
"""

# Indian State/UT Codes (2-letter codes)
INDIAN_STATE_CODES = {
    'AN': 'Andaman and Nicobar Islands',
    'AP': 'Andhra Pradesh', 
    'AR': 'Arunachal Pradesh',
    'AS': 'Assam',
    'BR': 'Bihar',
    'CH': 'Chandigarh',
    'CG': 'Chhattisgarh',
    'DD': 'Daman and Diu',
    'DL': 'Delhi',
    'DN': 'Dadra and Nagar Haveli',
    'GA': 'Goa',
    'GJ': 'Gujarat',
    'HP': 'Himachal Pradesh',
    'HR': 'Haryana',
    'JH': 'Jharkhand',
    'JK': 'Jammu and Kashmir',
    'KA': 'Karnataka',
    'KL': 'Kerala',
    'LA': 'Ladakh',
    'LD': 'Lakshadweep',
    'MH': 'Maharashtra',
    'ML': 'Meghalaya',
    'MN': 'Manipur',
    'MP': 'Madhya Pradesh',
    'MZ': 'Mizoram',
    'NL': 'Nagaland',
    'OD': 'Odisha', 
    'OR': 'Odisha',  # Old code
    'PB': 'Punjab',
    'PY': 'Puducherry',
    'RJ': 'Rajasthan',
    'SK': 'Sikkim',
    'TN': 'Tamil Nadu',
    'TR': 'Tripura',
    'TS': 'Telangana',
    'UK': 'Uttarakhand',
    'UP': 'Uttar Pradesh',
    'WB': 'West Bengal',
}

# Format examples
PLATE_FORMAT_EXAMPLES = {
    'new_format': [
        'MH12AB1234',  # Maharashtra, Mumbai
        'DL01CA1234',  # Delhi
        'KA01MH1234',  # Karnataka, Bangalore
        'TN01BH1234',  # Tamil Nadu, Chennai
        'GJ01AB1234',  # Gujarat, Ahmedabad
    ],
    'old_format': [
        'MH011234',    # Old Maharashtra format
        'DL011234',    # Old Delhi format
    ],
    'with_spaces': [
        'MH 12 AB 1234',  # New format with spaces
        'DL 01 CA 1234',
        'MH 01 1234',     # Old format with spaces
    ],
}

def validate_indian_plate(text):
    """
    Comprehensive validation for Indian license plates.
    
    Args:
        text (str): License plate text
        
    Returns:
        dict: {
            'valid': bool,
            'format': str,  # 'new', 'old', or None
            'state_code': str,
            'state_name': str,
            'district_code': str,
            'series': str,  # For new format
            'number': str,
        }
    """
    result = {
        'valid': False,
        'format': None,
        'state_code': None,
        'state_name': None,
        'district_code': None,
        'series': None,
        'number': None,
    }
    
    # Clean text
    clean = text.replace(' ', '').replace('-', '').upper()
    
    if len(clean) < 8:
        return result
    
    # Extract state code
    state_code = clean[0:2]
    if state_code not in INDIAN_STATE_CODES:
        return result
    
    result['state_code'] = state_code
    result['state_name'] = INDIAN_STATE_CODES[state_code]
    
    # Extract district code
    if not (clean[2].isdigit() and clean[3].isdigit()):
        return result
    
    result['district_code'] = clean[2:4]
    
    # Check format
    # New format: XX##XX####
    if len(clean) >= 10 and clean[4].isalpha() and clean[5].isalpha():
        series = clean[4:6]
        number = clean[6:]
        
        if number.isdigit() and len(number) <= 4:
            result['valid'] = True
            result['format'] = 'new'
            result['series'] = series
            result['number'] = number
            return result
    
    # Old format: XX######
    if len(clean) >= 8:
        number = clean[4:]
        if number.isdigit() and len(number) <= 4:
            result['valid'] = True
            result['format'] = 'old'
            result['number'] = number
            return result
    
    return result


def format_indian_plate(validation_result):
    """
    Format validated Indian plate in standard format.
    
    Args:
        validation_result (dict): Result from validate_indian_plate()
        
    Returns:
        str: Formatted plate string (e.g., "MH 12 AB 1234")
    """
    if not validation_result['valid']:
        return None
    
    state = validation_result['state_code']
    district = validation_result['district_code']
    number = validation_result['number']
    
    if validation_result['format'] == 'new':
        series = validation_result['series']
        return f"{state} {district} {series} {number}"
    else:
        return f"{state} {district} {number}"


# Special vehicle categories
VEHICLE_CATEGORIES = {
    'BH': 'Bharat Series (Valid across India)',
    'CD': 'Corps Diplomatique (Diplomatic vehicles)',
    'CC': 'Consular Corps',
    'UN': 'United Nations',
}

def is_special_vehicle(plate_text):
    """Check if plate belongs to special vehicle category"""
    clean = plate_text.replace(' ', '').replace('-', '').upper()
    prefix = clean[0:2]
    return prefix in VEHICLE_CATEGORIES
