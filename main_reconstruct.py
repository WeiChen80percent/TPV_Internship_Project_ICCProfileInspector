import struct
import hashlib
import matplotlib
matplotlib.use('TkAgg')
import tkinter as tk
import matplotlib.pyplot as plt
import numpy as np
import os

filepath = "C:\\Users\\User\\Desktop\\ICCProfileInspector\\example"
filename = input("Enter the profile: ").strip()

data = None

def main():
    profile_data = {
        'header_raw': None, # header code
        'header_parsed': {}, # header information
        'tag_count_var': None, # tag count
        'tag_entries_raw': [], # tag entries
        'tags_table_raw': None, # tag table
        'tags_raw': None, # tag content
        'tags_parsed': {}, # tag information
    }

    initialize_header(profile_data)
    print_header_code(profile_data)
    decode_header(profile_data)

    modify_header(profile_data)
    repack_header_raw(profile_data)
    print_header_code(profile_data)
    decode_header(profile_data)  # Re-decode the header after modification
    
    initialize_tag_table(profile_data)
    decode_tag_table(profile_data)

    initialize_tag_content(profile_data)
    decode_tag_content(profile_data)
    modify_tag_content(profile_data)

    repack_tags_table(profile_data)
    repack_tags_raw(profile_data)
    
    decode_tag_table(profile_data)  # Re-decode the tag table after modification
    decode_tag_content(profile_data)  # Re-decode the tag content after modification
    recalculate_profile_size(profile_data)  # Recalculate the profile size after modification

    raw_data = bytearray()
    raw_data.extend(profile_data['header_raw'])
    raw_data.extend(profile_data['tags_table_raw'])
    raw_data.extend(profile_data['tags_raw'])
    
    
    basename, extension = os.path.splitext(filename)

    with open(filepath + "\\" + basename + "_reconstructed" + extension, 'wb') as file:
        file.write(raw_data)
    print("\nProfile has been successfully reconstructed and saved.")

def initialize_header(profile_data_dict):
    global data
    with open(filepath+"\\"+filename, 'rb') as file: # Open the file in binary mode (bytes)
        data = file.read()
    data = bytearray(data) # Convert the data to a mutable bytearray
    profile_data_dict['header_raw'] = data[:128]  # Assuming the header is the first 128 bytes
    
def print_header_code(profile_data_dict):
    print("\n---------------------------Header code---------------------------\n")
    for i in range(0, len(profile_data_dict['header_raw']), 16):
        print(" ".join(f"{b:02X}" for b in profile_data_dict['header_raw'][i:i+16])) # Print the header in hex format
    print("\n---------------------------Header code---------------------------\n")

#decodes the header of the ICC profile
def decode_header(profile_data_dict):
    profile_data_dict['header_parsed']['profile_size'] = struct.unpack('>I', profile_data_dict['header_raw'][0:4])[0]
    profile_data_dict['header_parsed']['cmm_type'] = profile_data_dict['header_raw'][4:8].decode('utf-8', errors='ignore')
    profile_data_dict['header_parsed']['profile_version'] = profile_data_dict['header_raw'][8:12].hex().upper()
    profile_data_dict['header_parsed']['device_class'] = profile_data_dict['header_raw'][12:16].decode('utf-8', errors='ignore')
    profile_data_dict['header_parsed']['color_space'] = profile_data_dict['header_raw'][16:20].decode('utf-8', errors='ignore')
    profile_data_dict['header_parsed']['profile_connection_space'] = profile_data_dict['header_raw'][20:24].decode('utf-8', errors='ignore')
    profile_data_dict['header_parsed']['date_time'] = {
        'year': int.from_bytes(profile_data_dict['header_raw'][24:26], 'big'),  # from bytes to integer, big-endian
        'month': int.from_bytes(profile_data_dict['header_raw'][26:28], 'big'),
        'day': int.from_bytes(profile_data_dict['header_raw'][28:30], 'big'),
        'hour': int.from_bytes(profile_data_dict['header_raw'][30:32], 'big'),
        'minute': int.from_bytes(profile_data_dict['header_raw'][32:34], 'big'),
        'second': int.from_bytes(profile_data_dict['header_raw'][34:36], 'big')
    }
    profile_data_dict['header_parsed']['profile_file_signature(magic)'] = profile_data_dict['header_raw'][36:40].decode('utf-8', errors='ignore')
    profile_data_dict['header_parsed']['primary_platform'] = profile_data_dict['header_raw'][40:44].decode('utf-8', errors='ignore')
    profile_data_dict['header_parsed']['flags'] = profile_data_dict['header_raw'][44:48]
    profile_data_dict['header_parsed']['device_manufacturer'] = profile_data_dict['header_raw'][48:52].decode('utf-8', errors='ignore')
    profile_data_dict['header_parsed']['device_model'] = profile_data_dict['header_raw'][52:56].decode('utf-8', errors='ignore')
    profile_data_dict['header_parsed']['device_attributes'] = profile_data_dict['header_raw'][56:64]
    profile_data_dict['header_parsed']['rendering_intent'] = struct.unpack('>I', profile_data_dict['header_raw'][64:68])[0]
    profile_data_dict['header_parsed']['illuminant'] = {
        'X': struct.unpack('>I', profile_data_dict['header_raw'][68:72])[0] / 65536.0,
        'Y': struct.unpack('>I', profile_data_dict['header_raw'][72:76])[0] / 65536.0,
        'Z': struct.unpack('>I', profile_data_dict['header_raw'][76:80])[0] / 65536.0
    }
    profile_data_dict['header_parsed']['profile_creator'] = profile_data_dict['header_raw'][80:84].decode('utf-8', errors='ignore')
    profile_data_dict['header_parsed']['profile_id'] = profile_data_dict['header_raw'][84:100].hex().upper()

    print("---------------------------Header Information---------------------------\n")
    print(f"Profile Size: {profile_data_dict['header_parsed']['profile_size']} bytes")
    print(f"CMM Type: {profile_data_dict['header_parsed']['cmm_type']}")
    print(f"Profile Version: {profile_data_dict['header_parsed']['profile_version']}")
    device_class_name_dict = {
        'scnr': 'input',
        'mntr': 'display',
        'prtr': 'output',
        'link': 'device link',
        'spac': 'colorspace convertion',
        'abst': 'abstract',
        'nmcl': 'named color',
    }
    print(f"Device Class: {device_class_name_dict.get(profile_data_dict['header_parsed']['device_class'], 'unknown')}")
    print(f"Color Space: {profile_data_dict['header_parsed']['color_space']}")
    print(f"Profile Connection Space (PCS): {profile_data_dict['header_parsed']['profile_connection_space']}")
    print(f"Date Time:\
{profile_data_dict['header_parsed']['date_time']['year'] : 04d} /\
{profile_data_dict['header_parsed']['date_time']['month'] : 02d} /\
{profile_data_dict['header_parsed']['date_time']['day'] : 02d}, \
{profile_data_dict['header_parsed']['date_time']['hour'] : 02d} :\
{profile_data_dict['header_parsed']['date_time']['minute'] : 02d} :\
{profile_data_dict['header_parsed']['date_time']['second'] : 02d}")
    print(f"Profile File Signature (magic): {profile_data_dict['header_parsed']['profile_file_signature(magic)']}")
    platform_name ={
        'APPL': 'Apple Computer',
        'MSFT': 'Microsoft',
        'SGI': 'Silicon Graphics',
        'SUNW': 'Sun Microsystems'
    }
    print(f"Primary Platform: {profile_data_dict['header_parsed']['primary_platform']} ({platform_name.get(profile_data_dict['header_parsed']['primary_platform'], 'unknown')})")
    print(f"Flags: {'embedded' if (profile_data_dict['header_parsed']['flags'][0] & 0x01) else 'not embedded'}, {'independent' if not (profile_data_dict['header_parsed']['flags'][0] & 0x02) else 'not independent'}")
    print(f"Device Manufacturer: {profile_data_dict['header_parsed']['device_manufacturer']}")
    print(f"Device Model: {profile_data_dict['header_parsed']['device_model']}")
    print(f"Device Attributes: \
{'transparent' if (profile_data_dict['header_parsed']['device_attributes'][0] & 0x01) else 'reflective'}, \
{'matte' if (profile_data_dict['header_parsed']['device_attributes'][0] & 0x02) else 'glossy'}, \
{'negative' if (profile_data_dict['header_parsed']['device_attributes'][0] & 0x04) else 'positive'}, \
{'black and white' if (profile_data_dict['header_parsed']['device_attributes'][0] & 0x08) else 'color'}")
    rendering_intent_dict = {
        0: 'Perceptual',
        1: 'Media-Relative Colorimetric',
        2: 'Saturation',
        3: 'ICC-Absolute Colorimetric'
    }
    print(f"Rendering Intent: {profile_data_dict['header_parsed']['rendering_intent']} ({rendering_intent_dict.get(profile_data_dict['header_parsed']['rendering_intent'], 'unknown')})")
    print(f"Illuminant: X={profile_data_dict['header_parsed']['illuminant']['X']:.5f}, Y={profile_data_dict['header_parsed']['illuminant']['Y']:.5f}, Z={profile_data_dict['header_parsed']['illuminant']['Z']:.5f}")
    print(f"Profile Creator: {profile_data_dict['header_parsed']['profile_creator']}")
    print(f"Profile ID: ",end='')
    for i in range(0, len(profile_data_dict['header_parsed']['profile_id']), 8):
        print(f"{profile_data_dict['header_parsed']['profile_id'][i:i+8]}", end='-' if i + 8 < len(profile_data_dict['header_parsed']['profile_id']) else '\n')
    print("\n---------------------------Header Information---------------------------")
#decodes the header of the ICC profile

#modify the header of the ICC profile
def modify_header(profile_data_dict):
    print("\nDo you want to modify the header? (y/n)")
    choice = input().strip().lower()
    if choice == 'y':
        while True:
            print("\nWhich field do you want to modify?")
            print("\n-------------------------Header Modification Menu-------------------------")
            print("1. Modify CMM Type")
            print("2. Modify Profile Version")
            print("3. Modify Platform")
            print("4. Modify Profile Flags")
            print("5. Modify Manufacturer")
            print("6. Modify Device Model")
            print("7. Modify Device Attribute")
            print("8. Modify Rendering Intent")
            print("9. Modify Profile Creator")
            print("0. Finish Header Modification")
            print("\n-------------------------Header Modification Menu-------------------------")

            field_choice = input("Enter your choice (0-9): ").strip()
            if field_choice == '0':
                break
            elif field_choice == '1':
                modify_cmm_type(profile_data_dict)
            elif field_choice == '2':
                modify_profile_version(profile_data_dict)
            elif field_choice == '3':
                modify_platform(profile_data_dict)
            elif field_choice == '4':
                modify_profile_flags(profile_data_dict)
            elif field_choice == '5':
                modify_manufacturer(profile_data_dict)
            elif field_choice == '6':
                modify_device_model(profile_data_dict)
            elif field_choice == '7':
                modify_device_attribute(profile_data_dict)
            elif field_choice == '8':
                modify_rendering_intent(profile_data_dict)
            elif field_choice == '9':
                modify_profile_creator(profile_data_dict)
            else:
                print("Invalid choice. Please try again.")
        automodify_time(profile_data_dict)
        automodify_profile_id(profile_data_dict)
        print("Header modification completed.")
    else:
        print("No modifications made to the header.")

def modify_cmm_type(profile_data_dict):
    flag=0
    while flag==0:
        print("Enter the new CMM Type (4 characters):")
        new_CMM_type = input().strip()
        if len(new_CMM_type) == 4:
            profile_data_dict['header_parsed']['cmm_type'] = new_CMM_type
            print(f"CMM Type modified to: {profile_data_dict['header_parsed']['cmm_type']}")
            flag=1
        else:
            print("Invalid CMM Type. It must be 4 characters long.")

def modify_profile_version(profile_data_dict):
    flag=0
    while flag==0:
        print("Enter the new Profile Version (4 bytes in hex, e.g., 02400000 = 2.4):")
        new_profile_version = input().strip()
        if len(new_profile_version) == 8 and all(c in '0123456789abcdefABCDEF' for c in new_profile_version):
            profile_data_dict['header_parsed']['profile_version'] = new_profile_version
            print(f"Profile Version modified to: {profile_data_dict['header_parsed']['profile_version']}")
            flag=1
        else:
            print("Invalid Profile Version. It must be 8 hex characters long.")

def modify_platform(profile_data_dict):
    flag=0
    while flag==0:
        print("Enter the new Platform (4 characters):")
        new_platform = input().strip()
        if len(new_platform) == 4:
            profile_data_dict['header_parsed']['primary_platform'] = new_platform
            print(f"Platform modified to: {profile_data_dict['header_parsed']['primary_platform']}")
            flag=1
        else:
            print("Invalid Platform. It must be 4 characters long.")

def modify_profile_flags(profile_data_dict):
    print("\nWhich flag do you want to modify?")
    print("\n-------------------------Profile Flags Modification Menu-------------------------")
    print("0. Finish Profile Flags Modification")
    print("1. Embedded (0x01)")
    print("2. Independent (0x02)")
    while True:
        flag_choice = input("Enter your choice (0-2): ").strip()
        if flag_choice == '1':
            embedded_flag = 0
            while embedded_flag == 0:
                print("embedded (1) or not embedded (0)?")
                embedded_choice = input().strip()
                if embedded_choice == '1':
                    profile_data_dict['header_parsed']['flags'][0] |= 0x01
                    embedded_flag = 1
                elif embedded_choice == '0':
                    profile_data_dict['header_parsed']['flags'][0] &= ~0x01 # &= 0xFE
                    embedded_flag = 1
                else:
                    print("Invalid choice. Please try again.")
        elif flag_choice == '2':
            independent_flag = 0
            while independent_flag == 0:
                print("independent (0) or not independent (1)?")
                independent_choice = input().strip()
                if independent_choice == '0':
                    profile_data_dict['header_parsed']['flags'][0] &= ~0x02 # &= 0xFD
                    independent_flag = 1
                elif independent_choice == '1':
                    profile_data_dict['header_parsed']['flags'][0] |= 0x02
                    independent_flag = 1
                else:
                    print("Invalid choice. Please try again.")
        elif flag_choice == '0':
            print("Finished Profile Flags Modification.")
            break
        else:
            print("Invalid choice. Please try again.")
    print(f"Flags modified to: {'embedded' if (profile_data_dict['header_parsed']['flags'][0] & 0x01) else 'not embedded'}, {'independent' if not (profile_data_dict['header_parsed']['flags'][0] & 0x02) else 'not independent'}")


def modify_manufacturer(profile_data_dict):
    flag=0
    while flag==0:
        print("Enter the new Manufacturer (4 characters):")
        new_manufacturer = input().strip()
        if len(new_manufacturer) == 4:
            profile_data_dict['header_parsed']['device_manufacturer'] = new_manufacturer
            print(f"Manufacturer modified to: {profile_data_dict['header_parsed']['device_manufacturer']}")
            flag=1
        else:
            print("Invalid Manufacturer. It must be 4 characters long.")

        
def modify_device_model(profile_data_dict):
    flag=0
    while flag==0:
        print("Enter the new Model (4 characters):")
        new_model = input().strip()
        if len(new_model) == 4:
            profile_data_dict['header_parsed']['device_model'] = new_model
            print(f"Model modified to: {profile_data_dict['header_parsed']['device_model']}")
            flag=1
        else:
            print("Invalid Model. It must be 4 characters long.")

def modify_device_attribute(profile_data_dict):
    while True:
        print("\nWhich attribute do you want to modify?")
        print("\n-------------------------Attribute Modification Menu-------------------------")
        print("1. Transparent or Reflective")
        print("2. Matte or Glossy")
        print("3. Negative or Positive")
        print("4. Black and White or Color")
        print("0. Finish Attribute Modification")
        print("\n-------------------------Attribute Modification Menu-------------------------")
        attribute_choice = input("Enter your choice (0-4): ").strip()
        if attribute_choice == '0':
            break
        elif attribute_choice == '1':
            transparent_flag = 0
            while transparent_flag == 0:
                print("Transparent (1) or Reflective (0)?")
                transparent_choice = input().strip()
                if transparent_choice == '1':
                    profile_data_dict['header_parsed']['device_attributes'][0] |= 0x01
                    transparent_flag = 1
                elif transparent_choice == '0':
                    profile_data_dict['header_parsed']['device_attributes'][0] &= ~0x01
                    transparent_flag = 1
                else:
                    print("Invalid choice. Please try again.")
        elif attribute_choice == '2':
            matte_flag = 0
            while matte_flag == 0:
                print("Matte (1) or Glossy (0)?")
                matte_choice = input().strip()
                if matte_choice == '1':
                    profile_data_dict['header_parsed']['device_attributes'][0] |= 0x02
                    matte_flag = 1
                elif matte_choice == '0':
                    profile_data_dict['header_parsed']['device_attributes'][0] &= ~0x02
                    matte_flag = 1
                else:
                    print("Invalid choice. Please try again.")
        elif attribute_choice == '3':
            negative_flag = 0
            while negative_flag == 0:
                print("Negative (1) or Positive (0)?")
                negative_choice = input().strip()
                if negative_choice == '1':
                    profile_data_dict['header_parsed']['device_attributes'][0] |= 0x04
                    negative_flag = 1
                elif negative_choice == '0':
                    profile_data_dict['header_parsed']['device_attributes'][0] &= ~0x04
                    negative_flag = 1
                else:
                    print("Invalid choice. Please try again.")
        elif attribute_choice == '4':
            bw_flag = 0
            while bw_flag == 0:
                print("Black and White (1) or Color (0)?")
                bw_choice = input().strip()
                if bw_choice == '1':
                    profile_data_dict['header_parsed']['device_attributes'][0] |= 0x08
                    bw_flag = 1
                elif bw_choice == '0':
                    profile_data_dict['header_parsed']['device_attributes'][0] &= ~0x08
                    bw_flag = 1
                else:
                    print("Invalid choice. Please try again.")
        else:
            print("Invalid choice. Please try again.")
        print(f"Device Attributes modified to: \
{'transparent' if (profile_data_dict['header_parsed']['device_attributes'][0] & 0x01) else 'reflective'}, \
{'matte' if (profile_data_dict['header_parsed']['device_attributes'][0] & 0x02) else 'glossy'}, \
{'negative' if (profile_data_dict['header_parsed']['device_attributes'][0] & 0x04) else 'positive'}, \
{'black and white' if (profile_data_dict['header_parsed']['device_attributes'][0] & 0x08) else 'color'}")

def modify_rendering_intent(profile_data_dict):
    intent_flag = 0
    while intent_flag == 0:
        print("Perceptual (0), Media-Relative Colorimetric (1), Saturation (2), ICC-Absolute Colorimetric (3)")
        intent_choice = input().strip()
        if intent_choice in ['0', '1', '2', '3']:
            profile_data_dict["header_parsed"]["rendering_intent"] = int(intent_choice)
            intent_flag = 1
        else:
            print("Invalid choice. Please enter 0, 1, 2, or 3.")
    print(f"Rendering Intent modified to: {['Perceptual', 'Media-Relative Colorimetric', 'Saturation', 'ICC-Absolute Colorimetric'][profile_data_dict['header_parsed']['rendering_intent']]}")

def modify_profile_creator(profile_data_dict):
    creator_flag = 0
    while creator_flag == 0:
        print("Enter the new Profile Creator (4 characters):")
        new_profile_creator = input().strip()
        if len(new_profile_creator) == 4:
            profile_data_dict["header_parsed"]["profile_creator"] = new_profile_creator
            print(f"Profile Creator modified to: {profile_data_dict['header_parsed']['profile_creator']}")
            creator_flag = 1
        else:
            print("Invalid Profile Creator. It must be 4 characters long.")

def automodify_time(profile_data_dict):
    from datetime import datetime
    now = datetime.now()
    profile_data_dict['header_parsed']['date_time'] = {
        'year': now.year,
        'month': now.month,
        'day': now.day,
        'hour': now.hour,
        'minute': now.minute,
        'second': now.second
    }
    print(f"Date Time modified to: {profile_data_dict['header_parsed']['date_time']['year'] : 04d} / {profile_data_dict['header_parsed']['date_time']['month'] : 02d} / {profile_data_dict['header_parsed']['date_time']['day'] : 02d} {profile_data_dict['header_parsed']['date_time']['hour'] : 02d} :{profile_data_dict['header_parsed']['date_time']['minute'] : 02d} :{profile_data_dict['header_parsed']['date_time']['second'] : 02d}")

def automodify_profile_id(profile_data_dict):
    cal_data = bytearray(data)
    cal_data[44:48] = b'\x00\x00\x00\x00'
    cal_data[64:68] = b'\x00\x00\x00\x00'
    cal_data[84:100] = b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
    profile_data_dict['header_parsed']['profile_id'] = hashlib.md5(cal_data).hexdigest().upper()
    print("Profile_ID automatically modified to: ",end="")
    for i in range(0, len(profile_data_dict['header_parsed']['profile_id']), 8):
        print(f"{profile_data_dict['header_parsed']['profile_id'][i:i+8]}", end='-' if i + 8 < len(profile_data_dict['header_parsed']['profile_id']) else '\n')
    return profile_data_dict['header_parsed']['profile_id']
# modify the header of the ICC profile

# pack the header back to code
def repack_header_raw(profile_data_dict):
    new_header_raw = bytearray(profile_data_dict['header_raw'])
    parsed_header = profile_data_dict['header_parsed']
    
    new_header_raw[4:8] = parsed_header['cmm_type'].encode('utf-8', errors='ignore')
    new_header_raw[8:12] = bytes.fromhex(parsed_header['profile_version'])
    new_header_raw[24:36] = struct.pack('>HHHHHH',
        parsed_header['date_time']['year'],
        parsed_header['date_time']['month'],
        parsed_header['date_time']['day'],
        parsed_header['date_time']['hour'],
        parsed_header['date_time']['minute'],
        parsed_header['date_time']['second']
    )
    # print("Year:", int.from_bytes(new_header_raw[24:26], 'big'))
    # print("Month:", int.from_bytes(new_header_raw[26:28], 'big'))
    # print("Day:", int.from_bytes(new_header_raw[28:30], 'big'))
    # print("Hour:", int.from_bytes(new_header_raw[30:32], 'big'))
    # print("Minute:", int.from_bytes(new_header_raw[32:34], 'big'))
    # print("Second:", int.from_bytes(new_header_raw[34:36], 'big'))
    new_header_raw[40:44] = parsed_header['primary_platform'].encode('utf-8', errors='ignore')
    new_header_raw[44:48] = parsed_header['flags']
    new_header_raw[48:52] = parsed_header['device_manufacturer'].encode('utf-8', errors='ignore')
    new_header_raw[52:56] = parsed_header['device_model'].encode('utf-8', errors='ignore')
    new_header_raw[56:64] = parsed_header['device_attributes']
    new_header_raw[64:68] = struct.pack('>I', parsed_header['rendering_intent'])
    new_header_raw[80:84] = parsed_header['profile_creator'].encode('utf-8', errors='ignore')
    new_header_raw[84:100] = bytes.fromhex(parsed_header['profile_id'])
    new_header_raw[100:128] = b'\x00' * 28  # Padding to fill the rest of the header
    profile_data_dict['header_raw'] = new_header_raw
    return new_header_raw  # Return the new header raw data
# pack the header back to code

#decode the tag table of the ICC profile

def initialize_tag_table(profile_data_dict):
    profile_data_dict['tag_count_var'] = struct.unpack('>I', data[128:132])[0]
    print(f"Tag Count: {profile_data_dict['tag_count_var']}")
    profile_data_dict['tags_table_raw'] = data[128:132 + profile_data_dict['tag_count_var'] * 12]  # 12 bytes per tag entry

# decode tag table raw instead of data
def decode_tag_table(profile_data_dict):
    print("\n---------------------------Tag Table---------------------------\n")
    profile_data_dict['tag_entries_raw'] = []
    for i in range(profile_data_dict['tag_count_var']):
        start = 4 + i * 12
        tag_entry = profile_data_dict['tags_table_raw'][start:start+12]
        tag_signature = tag_entry[:4]
        tag_offset = struct.unpack('>I', tag_entry[4:8])[0]
        tag_size = struct.unpack('>I', tag_entry[8:12])[0]
        profile_data_dict['tag_entries_raw'].append({
            'signature': tag_signature, # bytes
            'offset': tag_offset,
            'size': tag_size
        })
        print(f"Tag {i+1}: Signature={tag_signature.decode('utf-8', errors='ignore')}, Offset={tag_offset}, Size={tag_size}")
    print("\n---------------------------Tag Table---------------------------\n")

#decode the tag table of the ICC profile

def initialize_tag_content(profile_data_dict):
    for tag in profile_data_dict['tag_entries_raw']:
        tag_signature_str = tag['signature'].decode('utf-8', errors='ignore')
        tag_size = tag['size']
        tag_offset = tag['offset']
        
        tag_content_raw = data[tag['offset']:tag['offset'] + tag['size']]       

        profile_data_dict['tags_parsed'][tag_signature_str] = {
            'raw_data': tag_content_raw,
            'parsed_data': None,
            'new_size': tag_size,
            'new_offset': tag_offset
        }

#decode the content of the tags in the ICC profile
def decode_tag_content(profile_data_dict):
    
    print("\n---------------------------Tag Content---------------------------\n")
    
    for tag in profile_data_dict['tag_entries_raw']:
        tag_signature_str = tag['signature'].decode('utf-8', errors='ignore')

        if tag_signature_str in ['cprt']:
            profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data'] = profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][8:].decode('utf-8', errors='ignore')
            print(f"Tag {tag_signature_str} Content: {profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data']}")
        elif tag_signature_str in ['desc', 'dmnd', 'dmdd']:
            ascii_name_count = struct.unpack('>I', profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][8:12])[0]
            ascii_names = profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][12:12 + ascii_name_count].decode('ascii', errors='ignore')
            profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data'] = ascii_names
            print(f"Tag {tag_signature_str} Content: {profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data']}")  
            # print(f"Tag {tag_signature_str} Content: {ascii_names} correct")
        elif tag_signature_str in ['rXYZ', 'gXYZ', 'bXYZ', 'wtpt', 'bkpt']:
            val_x = struct.unpack('>i', profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][8:12])[0] / 65536.0
            val_y = struct.unpack('>i', profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][12:16])[0] / 65536.0
            val_z = struct.unpack('>i', profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][16:20])[0] / 65536.0
            val_x = round(val_x, 5)
            val_y = round(val_y, 5)
            val_z = round(val_z, 5)
            val_x_xyz = round(val_x / (val_x + val_y + val_z) if (val_x + val_y + val_z) != 0 else 0, 6)
            val_y_xyz = round(val_y / (val_x + val_y + val_z) if (val_x + val_y + val_z) != 0 else 0, 6)
            profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data'] = {
                'X': val_x,
                'Y': val_y,
                'Z': val_z,
                'x': val_x_xyz,
                'y': val_y_xyz,
            }
            print(f"Tag {tag_signature_str} Content: {profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data']}")
            if val_x_xyz < 0:
                plot_x = 0
            elif val_x_xyz > 1:
                plot_x = 1
            else:
                plot_x = val_x_xyz
            if val_y_xyz < 0:
                plot_y = 0
            elif val_y_xyz > 1:
                plot_y = 1
            else:
                plot_y = val_y_xyz
            plt.plot(plot_x, plot_y, 'o')
            plt.xticks(np.arange(0, 1.1, 0.1))
            plt.yticks(np.arange(0, 1.1, 0.1))
            plt.xlabel('x')
            plt.ylabel('y')
            plt.xlim(0, 1)
            plt.ylim(0, 1)
            plt.title(f'{tag_signature_str} Chromaticity Diagram')
            plt.grid(True)
            plt.show()
        elif tag_signature_str in ['lumi']:
            profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data'] = struct.unpack('>i', profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][12:16])[0] / 65536.0
            print(f"Tag {tag_signature_str} Content: {profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data']:.5f}")
        elif tag_signature_str in ['chad']:
            print(f"Tag {tag_signature_str} Content: ", end="")
            profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data'] = []
            for i in range(8, len(profile_data_dict['tags_parsed'][tag_signature_str]['raw_data']), 4):
                    if i + 4 <= len(profile_data_dict['tags_parsed'][tag_signature_str]['raw_data']):
                        val = struct.unpack('>i', profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][i:i + 4])[0] / 65536.0
                        val = round(val, 5)  # Round to 5 decimal places
                        profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data'].append(val)
                        print(f"{val} ", end="")
                        if i == 16 or i == 28 or i == 40:
                            print("", end="\n   "+5*'   ')
        elif tag_signature_str in ['meas']:
            val_x = struct.unpack('>i', profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][12:16])[0] / 65536.0
            val_y = struct.unpack('>i', profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][16:20])[0] / 65536.0
            val_z = struct.unpack('>i', profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][20:24])[0] / 65536.0
            val_flare = struct.unpack('>I', profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][28:32])[0] / 65536.0
            val_x = round(val_x, 5)
            val_y = round(val_y, 5)
            val_z = round(val_z, 5)
            val_flare = round(val_flare, 5)
            profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data'] = {
                'standard observer': struct.unpack('>I', profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][8:12])[0],
                'X': val_x,
                'Y': val_y,
                'Z': val_z,
                'measurement geometry': struct.unpack('>I', profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][24:28])[0],
                'measurement flare': val_flare,
                'standard illuminant': struct.unpack('>I', profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][32:36])[0],
            }
            observer_name_dict = {
                0: 'unknown',
                1: '1931 2 degree Observer',
                2: '1964 10 degree Observer',
            }
            geometry_name_dict = {
                0: 'unknown',
                1: '0/45 or 45/0',
                2: '0/d or d/0',
            }
            illuminant_name_dict = {
                0: 'unknown',
                1: 'D50',
                2: 'D65',
                3: 'D93',
                4: 'F2',    
                5: 'D55',
                6: 'A',
                7: 'Equi-Power (E)',
                8: 'F8',
            }
            print(f"Tag {tag_signature_str} Content:")
            print(f"   Standard Observer: {observer_name_dict.get(profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data']['standard observer'], 'unknown')}")
            print(f"   X: {profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data']['X']:.5f}")
            print(f"   Y: {profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data']['Y']:.5f}")
            print(f"   Z: {profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data']['Z']:.5f}")
            print(f"   Measurement Geometry: {geometry_name_dict.get(profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data']['measurement geometry'], 'unknown')}")
            print(f"   Measurement Flare: {profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data']['measurement flare']:.5f}")
            print(f"   Standard Illuminant: {illuminant_name_dict.get(profile_data_dict['tags_parsed'][tag_signature_str]['parsed_data']['standard illuminant'], 'unknown')}")
        elif tag_signature_str in ['rTRC', 'gTRC', 'bTRC']:
            fig = plt.figure()
            if profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][8:12] == b'\x00\x00\x00\x00':
                x = y = np.linspace(0, 65536, 1024)
                plt.plot(x, y, label='Linear ' + tag_signature_str[0] + ' TRC')
                plt.title('Linear ' + tag_signature_str[0] + 'TRC')
                plt.xticks(np.arange(0, 65537, 6553.7))
                plt.yticks(np.arange(0, 65537, 6553.7))
                plt.xlim(0, 65536)
                plt.ylim(0, 65536)
                plt.grid(ls = '--', lw = 0.5, color = 'gray')
                plt.show()
            elif profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][8:12] == b'\x00\x00\x00\x01':
                gamma = struct.unpack('>H', profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][12:14])[0] / 65536.0
                x = np.linspace(0, 65536, 1024)
                y = x ** gamma
                plt.plot(x, y, label=f'Gamma {tag_signature_str[0]} TRC (gamma={gamma:.5f})')
                plt.title(f'Gamma {tag_signature_str[0]}TRC (gamma={gamma:.5f})')
                plt.xticks(np.arange(0, 65537, 6553.7))
                plt.yticks(np.arange(0, 65537, 6553.7))
                plt.xlim(0, 65536)
                plt.ylim(0, 65536)
                plt.grid(ls = '--', lw = 0.5, color = 'gray')
            elif profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][8:12] >= b'\x00\x00\x00\x02':
                num_entries = struct.unpack('>I', profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][8:12])[0]
                table = struct.unpack('>' + 'H' * (num_entries), profile_data_dict['tags_parsed'][tag_signature_str]['raw_data'][12:12 + num_entries * 2])
                x = np.linspace(0, 65536, num_entries)
                y = np.array(table)
                plt.plot(x, y, label='Custom ' + tag_signature_str[0] + ' TRC')
                plt.title('Custom ' + tag_signature_str[0] + 'TRC')
                plt.xticks(np.arange(0, 65537, 6553.7))
                plt.yticks(np.arange(0, 65537, 6553.7))
                plt.xlim(0, 65536)
                plt.ylim(0, 65536)
                plt.grid(ls = '--', lw = 0.5, color = 'gray')
                plt.show()
            else:
                print(f"Unknown TRC type in tag {tag_signature_str}.")
                continue
    print("\n---------------------------Tag Content---------------------------\n")
#decode the content of the tags in the ICC profile

def modify_tag_content(profile_data_dict):
    print("\nDo you want to modify the tags? (y/n)")
    choice = input().strip().lower()
    if choice == 'y':
        while True:
            print("What tag do you want to modify?")
            print("\n-------------------------Tag Modification Menu-------------------------\n")
            print("1. Modify text description type tag (desc or dmnd or dmdd)")
            print("2. Modify text type tag(cprt)")
            print("3. Modify XYZ type tags (rXYZ, gXYZ, bXYZ, wtpt, bkpt, lumi)")
            print("4. Modify chad tag")
            print("5. Modify measurement tag (meas)")
            print("6. Modify rTRC, gTRC, bTRC tags")
            print("0. Finish Tag Modification")
            print("\n-------------------------Tag Modification Menu-------------------------\n")
            tag_choice = input("Enter your choice (0-6): ").strip()
            if tag_choice == '0':
                break
            elif tag_choice == '1':
                input_tag_signature = input("Enter the tag signature (desc, dmnd, or dmdd): ").strip()
                if input_tag_signature in ['desc', 'dmnd', 'dmdd']:
                    modify_text_description_type_tag(profile_data_dict, input_tag_signature)
                else:
                    print(f"Unknown text description type tag: {input_tag_signature}")
            elif tag_choice == '2':
                modify_text_type_tag(profile_data_dict)
            elif tag_choice == '3':
                input_tag_signature = input("Enter the tag signature (rXYZ, gXYZ, bXYZ, wtpt, bkpt, or lumi): ").strip()
                if input_tag_signature in ['rXYZ', 'gXYZ', 'bXYZ', 'wtpt', 'bkpt', 'lumi']:
                    modify_XYZ_type_tags(profile_data_dict, input_tag_signature)
                else:
                    print(f"Unknown XYZ type tag: {input_tag_signature}")
            elif tag_choice == '4':
                modify_chad_tag(profile_data_dict)
            elif tag_choice == '5':
                modify_meas_tag(profile_data_dict)
            elif tag_choice == '6':
                input_tag_signature = input("Enter the tag signature (rTRC, gTRC, or bTRC): ").strip()
                if input_tag_signature in ['rTRC', 'gTRC', 'bTRC']:
                    modify_trc_tag(profile_data_dict, input_tag_signature)
                else:
                    print(f"Unknown TRC type tag: {input_tag_signature}")
            else:
                print("Invalid choice. Please try again.")
    else:   
        print("No modifications made to the tags.")
        return

def modify_text_description_type_tag(profile_data_dict, tag_signature):
    print(f"\n---------------------------{tag_signature} tag Modification---------------------------\n")
    if tag_signature in profile_data_dict['tags_parsed']:
        print(f"Current Description: {profile_data_dict['tags_parsed'][tag_signature]['parsed_data']}")
        new_description = input("Enter the new description: ").strip()
        profile_data_dict['tags_parsed'][tag_signature]['parsed_data'] = new_description
        new_description_with_null = new_description.encode('ascii', errors='ignore') + b'\x00'
        new_description_with_null_length = struct.pack('>I', len(new_description_with_null))
        profile_data_dict['tags_parsed'][tag_signature]['raw_data'] = tag_signature.encode('utf-8') + b'\x00\x00\x00\x00' + new_description_with_null_length + new_description_with_null + \
        b'\x00\x00\x00\x00' + struct.pack('>I', 0) + b'' + \
        struct.pack('>H', 0) + struct.pack('>B', 0) + b'\x00' * 67
        profile_data_dict['tags_parsed'][tag_signature]['new_size'] = len(profile_data_dict['tags_parsed'][tag_signature]['raw_data'])
        print(f"Description modified to: {profile_data_dict['tags_parsed'][tag_signature]['parsed_data']}")
    else:
        print(f"Tag {tag_signature} not found in the profile.")

def modify_text_type_tag(profile_data_dict):
    print("\n---------------------------Copyright tag Modification---------------------------\n")
    tag_signature = 'cprt'
    if tag_signature in profile_data_dict['tags_parsed']:
        print(f"Current Copyright: {profile_data_dict['tags_parsed'][tag_signature]['parsed_data']}")
        new_copyright = input("Enter the new copyright: ").strip()
        profile_data_dict['tags_parsed'][tag_signature]['parsed_data'] = new_copyright

        profile_data_dict['tags_parsed'][tag_signature]['raw_data'] = b'text' + b'\x00\x00\x00\x00' + new_copyright.encode('utf-8', errors='ignore') + b'\x00' 
        profile_data_dict['tags_parsed'][tag_signature]['new_size'] = len(profile_data_dict['tags_parsed'][tag_signature]['raw_data'])
    else:
        print(f"Tag {tag_signature} not found in the profile.")

def modify_XYZ_type_tags(profile_data_dict, tag_signature):
    
    print(f"\n---------------------------{tag_signature} tag Modification---------------------------\n")
    if tag_signature in profile_data_dict['tags_parsed']:
        current_values = profile_data_dict['tags_parsed'][tag_signature]['parsed_data']
        print(f"Current Values: X={current_values['X']:.5f}, Y={current_values['Y']:.5f}, Z={current_values['Z']:.5f}")
        new_x = float(input("Enter the new X value: "))
        new_y = float(input("Enter the new Y value: "))
        new_z = float(input("Enter the new Z value: "))
        profile_data_dict['tags_parsed'][tag_signature]['parsed_data'] = {
            'X': new_x,
            'Y': new_y,
            'Z': new_z
        }
        new_data = struct.pack('>i', round(new_x * 65536)) + struct.pack('>i', round(new_y * 65536)) + struct.pack('>i', round(new_z * 65536))
        profile_data_dict['tags_parsed'][tag_signature]['raw_data'] = b'XYZ ' + b'\x00\x00\x00\x00' + new_data

def modify_chad_tag(profile_data_dict):
    print("\n---------------------------chad tag Modification---------------------------\n")
    tag_signature = 'chad'
    if tag_signature in profile_data_dict['tags_parsed']:
        current_values = profile_data_dict['tags_parsed'][tag_signature]['parsed_data']
        print(f"Current Values: {current_values}")
        new_values = []
        for i in range(9):
            new_value = float(input(f"Enter the new value for index {i} (current: {current_values[i]:.5f}): "))
            new_values.append(new_value)
        profile_data_dict['tags_parsed'][tag_signature]['parsed_data'] = new_values
        new_data = struct.pack('>i', round(new_values[0] * 65536)) + \
        struct.pack('>i', round(new_values[1] * 65536)) + \
        struct.pack('>i', round(new_values[2] * 65536)) + \
        struct.pack('>i', round(new_values[3] * 65536)) + \
        struct.pack('>i', round(new_values[4] * 65536)) + \
        struct.pack('>i', round(new_values[5] * 65536)) + \
        struct.pack('>i', round(new_values[6] * 65536)) + \
        struct.pack('>i', round(new_values[7] * 65536)) + \
        struct.pack('>i', round(new_values[8] * 65536))
        profile_data_dict['tags_parsed'][tag_signature]['raw_data'] = b'sf32' + b'\x00\x00\x00\x00' + new_data

def modify_meas_tag(profile_data_dict):
    print("\n---------------------------meas tag Modification---------------------------\n")
    tag_signature = 'meas'
    if tag_signature in profile_data_dict['tags_parsed']:
        current_values = profile_data_dict['tags_parsed'][tag_signature]['parsed_data']
        print(f"Current Values: {current_values}")
        new_standard_observer = -1
        while new_standard_observer not in [0, 1, 2]:
            new_standard_observer = int(input("Enter the new standard observer value: "))
        new_x = float(input("Enter the new X value: "))
        new_y = float(input("Enter the new Y value: "))
        new_z = float(input("Enter the new Z value: "))
        new_geometry = -1
        while new_geometry not in [0, 1, 2]:
            new_geometry = int(input("Enter the new measurement geometry value (0 for unknown, 1 for 0/45 or 45/0, 2 for 0/d or d/0): "))  
        new_flare = float(input("Enter the new measurement flare value: "))
        new_standard_illuminant = -1
        while new_standard_illuminant not in [0, 1, 2, 3, 4, 5, 6, 7, 8]:
            new_standard_illuminant = int(input("Enter the new standard illuminant value (0-8): "))
        profile_data_dict['tags_parsed'][tag_signature]['parsed_data'] = {
            'standard observer': new_standard_observer,
            'X': new_x,
            'Y': new_y,
            'Z': new_z,
            'measurement geometry': new_geometry,
            'measurement flare': new_flare,
            'standard illuminant': new_standard_illuminant,
        }
        new_data = struct.pack('>I', new_standard_observer)+ \
        struct.pack('>i', int(new_x * 65536)) + \
        struct.pack('>i', int(new_y * 65536)) + \
        struct.pack('>i', int(new_z * 65536)) + \
        struct.pack('>I', new_geometry) + \
        struct.pack('>I', int(new_flare * 65536)) + \
        struct.pack('>I', new_standard_illuminant)
        profile_data_dict['tags_parsed'][tag_signature]['raw_data'] = tag_signature.encode('utf-8') + b'\x00\x00\x00\x00' + new_data

def modify_trc_tag(profile_data_dict, tag_signature):
    print(f"\n---------------------------{tag_signature} tag Modification---------------------------\n")
    if tag_signature in profile_data_dict['tags_parsed']:
        tag_content_raw = profile_data_dict['tags_parsed'][tag_signature]['raw_data']
        if tag_content_raw[8:12] == b'\x00\x00\x00\x00':
            print("This is a linear TRC. No modification needed.")
        elif tag_content_raw[8:12] == b'\x00\x00\x00\x01':
            current_gamma = struct.unpack('>H', tag_content_raw[12:14])[0] / 65536.0
            print(f"Current Gamma: {current_gamma:.5f}")
            new_gamma = float(input("Enter the new gamma value: "))
            profile_data_dict['tags_parsed'][tag_signature]['parsed_data'] = new_gamma
            new_data = b'\x00\x00\x00\x01' + struct.pack('>H', int(new_gamma * 65536))
            profile_data_dict['tags_parsed'][tag_signature]['raw_data'] = tag_signature.encode('utf-8') + b'\x00\x00\x00\x00' + new_data
        else:
            print("This is a custom TRC. No modification needed.")
    else:
        print(f"Tag {tag_signature} not found in the profile.")

def repack_tags_table(profile_data_dict):
    tag_offset = 132 + profile_data_dict['tag_count_var'] * 12
    for tag in profile_data_dict['tag_entries_raw']:
        tag_signature_str = tag['signature'].decode('utf-8', errors='ignore')
        if tag_signature_str in profile_data_dict['tags_parsed']:
            new_size = profile_data_dict['tags_parsed'][tag_signature_str]['new_size']
            profile_data_dict['tags_parsed'][tag_signature_str]['new_offset'] = tag_offset
            tag['size'] = new_size
            if tag['size'] % 4 != 0:
                tag['offset'] = tag_offset  
                tag_offset += new_size + (4 - (new_size % 4))
            else:
                tag['offset'] = tag_offset
                tag_offset += new_size
            
    new_tags_table_code = bytearray()
    for tag in profile_data_dict['tag_entries_raw']:
        # print(f"tag {tag['signature'].decode('utf-8', errors='ignore')} - Offset: {tag['offset']}, Size: {tag['size']}")
        new_tags_table_code += struct.pack('>4sII', tag['signature'], tag['offset'], tag['size'])
    new_tags_table_code = struct.pack('>I', profile_data_dict['tag_count_var']) + new_tags_table_code
    profile_data_dict['tags_table_raw'] = new_tags_table_code
    return new_tags_table_code

    
def repack_tags_raw(profile_data_dict):
    new_tags_raw = bytearray()
    for tag in profile_data_dict['tag_entries_raw']:
        tag_signature_str = tag['signature'].decode('utf-8', errors='ignore')
        if tag_signature_str in profile_data_dict['tags_parsed']:
            tag_content = profile_data_dict['tags_parsed'][tag_signature_str]['raw_data']
            new_tags_raw += tag_content
            if len(tag_content) % 4 != 0:
                new_tags_raw += b'\x00' * (4 - (len(tag_content) % 4))
    profile_data_dict['tags_raw'] = new_tags_raw
    return new_tags_raw

def recalculate_profile_size(profile_data_dict):
    profile_data_dict['header_parsed']['profile_size'] = len(profile_data_dict['header_raw']) + len(profile_data_dict['tags_table_raw']) + len(profile_data_dict['tags_raw'])
    profile_data_dict['header_raw'][0:4] = struct.pack('>I', profile_data_dict['header_parsed']['profile_size'])
    print(f"Profile Size recalculated to: {profile_data_dict['header_parsed']['profile_size']} bytes")       

main()