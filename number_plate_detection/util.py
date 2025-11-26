import string
import easyocr
from fontTools.misc.cython import returns
import os

#initialize the OCR reader
reader = easyocr.Reader(['en'], gpu=False, model_storage_directory=os.path.join(os.path.dirname(__file__), 'models'), verbose=False)

#Mapping dictionaries for character conversion
dict_char_to_int = {'O':'0' ,
                    'I':'1' ,
                    'J':'3' ,
                    'A':'4' ,
                    'G':'6' ,
                    'S':'5' }

dict_int_to_char = {'0':'O' ,
                    '1':'I' ,
                    '3':'J' ,
                    '4':'A' ,
                    '5':'S' ,
                    '6':'G' }
def write_csv(results, output_path):
    pass
def license_complies_format(text):
    """
    Check if the license plate text complies with Indian license plate formats.
    
    Supports multiple Indian formats:
    - New format (2019+): XX##XX#### (e.g., MH12AB1234)
    - Old format: XX###### (e.g., MH121234)
    - With spaces: XX ## XX #### or XX ## ####
    
    Args:
        text(str): The license plate text.
    
    Returns:
        bool: True if the license plate text complies with Indian format, False otherwise.
    """
    # Remove spaces and special characters
    clean_text = text.replace(' ', '').replace('-', '').upper()
    
    # Check minimum length
    if len(clean_text) < 8:
        return False
    
    # Indian license plate formats:
    # Format 1: XX##XX#### (New format - 2 letters, 2 digits, 2 letters, 4 digits)
    # Format 2: XX####### (Old format - 2 letters, 2 digits, 4 digits)
    
    # Check if starts with 2 letters (State code)
    if not (clean_text[0].isalpha() and clean_text[1].isalpha()):
        return False
    
    # Check if positions 2-3 are digits (District code)
    if not (clean_text[2].isdigit() and clean_text[3].isdigit()):
        return False
    
    # New format: XX##XX####
    if len(clean_text) >= 10:
        # Positions 4-5 should be letters (Series)
        if clean_text[4].isalpha() and clean_text[5].isalpha():
            # Rest should be digits (Registration number)
            if clean_text[6:].isdigit():
                return True
    
    # Old format: XX######
    if len(clean_text) >= 8:
        # Positions 4 onwards should be digits
        if clean_text[4:].isdigit():
            return True
    
    return False


def format_license(text):
    """
    Format the license plate text by converting confusing characters.
    Handles both old and new Indian formats.
    
    Args:
        text(str): The license plate text.
    
    Returns:
        str: Formatted license plate text.
    """
    # Common OCR confusions for Indian plates
    corrections = {
        'O': '0',  # Letter O -> Digit 0
        'I': '1',  # Letter I -> Digit 1  
        'Z': '2',  # Letter Z -> Digit 2
        'S': '5',  # Letter S -> Digit 5
        'B': '8',  # Letter B -> Digit 8
        'G': '6',  # Letter G -> Digit 6
        '0': 'O',  # Digit 0 -> Letter O
        '1': 'I',  # Digit 1 -> Letter I
        '8': 'B',  # Digit 8 -> Letter B
    }
    
    formatted = ''
    clean_text = text.replace(' ', '').replace('-', '').upper()
    
    for i, char in enumerate(clean_text):
        # Positions 0-1: Must be letters (State code)
        if i < 2:
            if char.isdigit() and char in corrections:
                formatted += corrections[char]
            else:
                formatted += char
        
        # Positions 2-3: Must be digits (District code)
        elif i < 4:
            if char.isalpha() and char in corrections:
                formatted += corrections[char]
            else:
                formatted += char
        
        # Positions 4-5: Could be letters (new format) or digits (old format)
        # Check what comes after to determine format
        elif i < 6:
            if len(clean_text) >= 10 and clean_text[4:6].isalpha():
                # New format - should be letters
                if char.isdigit() and char in corrections:
                    formatted += corrections[char]
                else:
                    formatted += char
            else:
                # Old format - should be digits
                if char.isalpha() and char in corrections:
                    formatted += corrections[char]
                else:
                    formatted += char
        
        # Rest: Should be digits (Registration number)
        else:
            if char.isalpha() and char in corrections:
                formatted += corrections[char]
            else:
                formatted += char
    
    return formatted



def read_license_plate(license_plate_crop):
    """
    Read the license plate text from the given cropped image.

    Args:
        license_plate_crop(PIL.Image.Image): Cropped image containing the license plate.

    returns:
    tuple : tuple containing the formatted license plate text and its confidence score.

    """
    detections = reader.readtext(license_plate_crop)

    for detection in detections:
        bbox, text, score = detection

        text = text.upper().replace(' ', '')

        if license_complies_format(text):
            return format_license(text), score

    return None, None


#functions details
def get_car(license_plate, vehicle_track_ids):
    """
    Retrieve the vehicle coordinates and ID based on the license plate coordinates

    Args:
        license_plate(tuple): tuple containing the license plate coordinates(x1,y1,x2,y2,score,class_id).
        vehicle_track_ids(list): list containing the vehicle track IDs and their coordinates.

        :returns:
           tuple : tuple containing the vehicle coordinates(x1,y1,x2,y2) and ID.

    """
    x1, y1, x2, y2, score, class_id = license_plate

    foundIt = False
    for j in range(len(vehicle_track_ids)):
        xcar1, ycar1, xcar2, ycar2, car_id = vehicle_track_ids[j]

        if x1 > xcar1 and y1 > ycar1 and x2 < xcar2 and y2 < ycar2:
            car_indx = j
            foundIt = True
            break

    if foundIt:
        return vehicle_track_ids[car_indx]

    return -1, -1, -1, -1, -1
