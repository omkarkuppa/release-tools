import os
import sys
import docx
import argparse
from subprocess import call
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from Common.PlatformConfig import *
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.text import WD_BREAK_TYPE
from docx.shared import Pt
from docx.shared import RGBColor
from docx.shared import Inches
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.dml import MSO_THEME_COLOR
from docx.oxml.shared import OxmlElement, qn
import docx.oxml
from docx.oxml import ns
import subprocess
import datetime
import os.path
import textwrap
import win32com.client
import requests
from requests_kerberos import HTTPKerberosAuth,DISABLED
import urllib3
import re

# Project constants
PROJECT_NAME = ['ReleaseNotes_generator.py']

SkipLineList = [
	'--------------------------------------------------------------------------------',
    '================================================================================',
    'IP Tags',
    'Original commit date:',
    'Original commit hash:',
    'Change-Id'
    ]

KitContents = 'FSP Wrapper DebugBuild\n'+'FSP Wrapper ReleaseBuild\n'+'Debug FSP Binary\n'+'Release FSP Binary\n'+'Debug FSP Binary with symbols\n'+'Release FSP Binary  with symbols'

#
# Defines the formatting used in document
#
class Formatting():
    def __init__(self, bold, size, color, underline, italics, fnt, alignment):
        self.bold = bold
        self.size = size
        self.color = color
        self.underline = underline
        self.italics = italics
        self.fnt = fnt
        self.alignment = alignment

#
# Globals
#
tool_version = '0.9'
verbose = 0

#print("Print",os.environ["base"])
# base = os.environ["base"].split('/')[1]
#
# Pre-Defined Text Colors
#
Intel_Blue = RGBColor(7, 95, 168)
red = RGBColor(0xff, 0, 0)
black = RGBColor(0, 0, 0)
gray = RGBColor(0xD7, 0xD7, 0xD7)

#
# Pre-Defined Text Types
#
header1 = Formatting(True, Pt(48), Intel_Blue, True, False, 'Cambria (Body)', WD_ALIGN_PARAGRAPH.CENTER)
title = Formatting(True, Pt(24), Intel_Blue, False, False, 'Verdana', WD_ALIGN_PARAGRAPH.LEFT)
title2 = Formatting(True, Pt(12), black, False, False, 'Verdana', WD_ALIGN_PARAGRAPH.LEFT)
title3 = Formatting(True, Pt(12), Intel_Blue, False, False, 'Verdana', WD_ALIGN_PARAGRAPH.LEFT)
repo_title_page = Formatting(True, Pt(18), Intel_Blue, True, False, 'Cambria (Head', WD_ALIGN_PARAGRAPH.CENTER)
header = Formatting(True, Pt(24), Intel_Blue, True, False, 'Cambria (Head)', WD_ALIGN_PARAGRAPH.CENTER)
commitformat = Formatting(True, Pt(12), black, False, False, 'Cambria (Body)', WD_ALIGN_PARAGRAPH.LEFT)
generalformat = Formatting(False, Pt(12), black, False, False, 'Cambria (Body)', WD_ALIGN_PARAGRAPH.LEFT)
generalformat1 = Formatting(False, Pt(12), black, True, False, 'Cambria (Body)', WD_ALIGN_PARAGRAPH.LEFT)
licensingformat = Formatting(False, Pt(10), black, False, False, 'Cambria (Body)', WD_ALIGN_PARAGRAPH.LEFT)
Verdana8BoldBlueText = Formatting(True, Pt(8), Intel_Blue, False, False, 'Verdana', WD_ALIGN_PARAGRAPH.LEFT)
Verdana8BlueItalicText = Formatting(False, Pt(8), Intel_Blue, False, True, 'Verdana', WD_ALIGN_PARAGRAPH.LEFT)
Verdana8BoldBlackText = Formatting(True, Pt(8), black, False, False, 'Verdana', WD_ALIGN_PARAGRAPH.LEFT)
Verdana8BlackText = Formatting(False, Pt(8), black, False, True, 'Verdana', WD_ALIGN_PARAGRAPH.LEFT)
Cambria11BlackBoldText = Formatting(True, Pt(11), black, False, False, 'Cambria (Body)', WD_ALIGN_PARAGRAPH.LEFT)
licensingformat = Formatting(False, Pt(7), black, False, False, 'Verdana', WD_ALIGN_PARAGRAPH.LEFT)


#find the files in current working directory
def find_file(name, path):
    for root, dirs, files in os.walk(path):
        if name in files:
            return os.path.join(root, name)

#
# Detect which program the release notes are for
#
def capture_versions(cwd):
    path_SiPkgDec=find_file('SiPkg.dec',cwd)
    if path_SiPkgDec is None:
       print("\nError! SiPkg.dec not found!")
       exit()
    path_BIOS_env = find_file('BiosId.env',cwd)
    if path_BIOS_env is None:
       print("\nError! SiPkg.dec not found!")
       exit()
    print("\nSiPkg.dec file path : " + path_SiPkgDec)
    print("\nBIOS env file path : " + path_BIOS_env)
    SiDec = open(path_SiPkgDec, "r")
    BiosId = open(path_BIOS_env, "r")
    #
# Weekly Label Version
#
    bios_criteria = ["VERSION_MAJOR", "VERSION_MINOR"]
    bios_list = []
    for biosid in BiosId:
        if biosid.startswith(tuple(bios_criteria)):
            splitbios = biosid.split(' = ')[-1].replace('\n', '').replace('X', '')
            bios_list.append(splitbios)
    biosstring = ''
    for value, idx in zip(bios_list, range(len(bios_list))):
        biosstring += bios_list[idx] + '.'
    biosstring = biosstring[:-1]

#
# Silicon Init Version
#
    silicon_criteria = ["gSiPkgTokenSpaceGuid.PcdSiliconInitVersionMajor",
                        "gSiPkgTokenSpaceGuid.PcdSiliconInitVersionMinor",
                        "gSiPkgTokenSpaceGuid.PcdSiliconInitVersionRevision",
                        "gSiPkgTokenSpaceGuid.PcdSiliconInitVersionBuild"]
    siliconlist = []
    for silicon in SiDec:
        if silicon.startswith(tuple(silicon_criteria)):
            siliconsplit = silicon.split('|')[1].split('x')[1]
            siliconlist.append(siliconsplit)
    siliconstring = ''
    for value, idx in zip(siliconlist, range(len(siliconlist))):
        siliconstring += siliconlist[idx] + '.'
    siliconstring = siliconstring[:-1] + '\n'

    return biosstring, siliconstring.strip('\n')

#
# Adds header with Intel Logo
#
def create_header(document):
    section = document.sections[0]
    section.odd_and_even_pages_header_footer = True
    section.different_first_page_header_footer = True
    
    header = section.even_page_header
    paragraph = header.paragraphs[0]
    r = paragraph.add_run()
    LogoFile = os.path.join(os.path.dirname(__file__), '..\\ReleaseNotes_Generator\\RN_Intel_Logo.jpg')
    print("\n LogoFile is " + LogoFile)
    r.add_picture(LogoFile, width=Inches(1.0))
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    
    header_page1 = section.first_page_header
    paragraph = header_page1.paragraphs[0]
    r = paragraph.add_run()
    r.add_picture(LogoFile , width=Inches(1.8))
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT

#
# Write a section to the table
#
'''
def write_section_in_one_table(document, lines, program):
    root_url = gen_url_root(program)
    table = create_page_with_title(document,"Issues Fixed")
    row = table.rows[0].cells
    commit_line = []  
                    
    if len(lines) == 0:
        return

    for line in lines:
        if not line.strip():
            continue
        
        if any (s in line for s in SkipLineList):
            continue

        elif "Firstline:" in line:
            row = table.add_row().cells            
            write_stuff(row[1], "Title:", Cambria11BlackBoldText)
            p2 = row[1].add_paragraph(line.replace('Firstline:','').strip('/n').strip())
            p2.paragraph_format.left_indent = Inches(0.125)
            
        elif "Commit:" in line:
            commit_line = line.replace('Commit:','')            
        elif "Hsd-es-id" in line:
           row[0].text = line.split("Hsd-es-id:",1)[1]
                
        elif "Issue Description" in line:
            write_stuff(row[1], "Issue Description:", Cambria11BlackBoldText)

        elif "Resolution" in line:
            write_stuff(row[1], "Resolution:", Cambria11BlackBoldText)       
        
        elif "Feature Description" in line:
            write_stuff(row[1], "Feature Description:", Cambria11BlackBoldText)            
        
        elif "Package/Module" in line:
            write_stuff(row[1], "Package/Module:", Cambria11BlackBoldText)
            Module = line.replace('Package/Module:','').strip()
            if Module:
                p2 = row[1].add_paragraph(Module)
                p2.paragraph_format.left_indent = Inches(0.125)

        elif "Impacted Platform" in line:
            write_stuff(row[1], "Impacted Platform:", Cambria11BlackBoldText)

        elif "Changes" in line:
            write_stuff(row[1], "Changes:", Cambria11BlackBoldText)
                
        elif "Changed Files" in line:
            write_stuff(row[1], "Link:", Cambria11BlackBoldText)
            p2 = row[1].add_paragraph()
            indent = p2.paragraph_format.left_indent
            p2.paragraph_format.left_indent = Inches(0.125)
            add_hyperlink(p2, root_url + commit_line.strip(' '), root_url + commit_line.replace('Commit:','').strip(' ').strip())
            write_stuff(row[1], "Changed Files:", Cambria11BlackBoldText)
                 
        else:
            
            p2 = row[1].add_paragraph(line.replace('Description:','').replace('Firstline:','').strip('\n\r- ').strip())
            p2.paragraph_format.left_indent = Inches(0.125)            
'''
                        
def write_section_in_multiple_tables(document, lines, program):
    root_url = gen_url_root(program)    
    FeatDescptionInCommit = 0
    FeatAddedTable = ''
    FeatModTable = ''
    row = ''
    commit_line = []    

    if len(lines) == 0:
        return

    #check if any new features are available
    #Create "Features Added" page only if new features are available
    for line in lines:
        if "Feature Description" in line:
            FeatDescptionInCommit = 1
            break
    if FeatDescptionInCommit:
        FeatAddedTable = create_page_with_title(document,"Features Added")
    
    for i in range(len(lines)):
        line = lines[i]        
        if not line.strip():
            continue
        
        if any (s in line for s in SkipLineList):
            continue

        elif "Firstline:" in line:
            FeatDescptionInCommit = 0 
            # check if the current commit should go into feature added table or feature changed table
            for j in range(i+1,len(lines)):
                if "Feature Description" in lines[j]:
                    FeatDescptionInCommit = 1
                    break
                if "Firstline:" in lines[j]: 
                    break #"Feature Description" not found in current commit 
            if FeatDescptionInCommit:                
                row = FeatAddedTable.add_row().cells
            else:
                if not FeatModTable:
                    if FeatAddedTable: # Add page break only if FeatAddedTable is present
                        document.add_page_break()
                    FeatModTable = create_page_with_title(document,"Issues Fixed")    
                row = FeatModTable.add_row().cells

            write_stuff(row[1], "Title:", Cambria11BlackBoldText)
            p2 = row[1].add_paragraph(line.replace('Firstline:','').strip('/n').strip())
            p2.paragraph_format.left_indent = Inches(0.125)
            # Add version number in the last column
            row[2].text = end_tag
            
        elif "Commit:" in line:
            commit_line = line.replace('Commit:','')            
        elif "Hsd-es-id" in line:
           row[0].text = line.split("Hsd-es-id:",1)[1]
                
        elif "Issue Description" in line:
            write_stuff(row[1], "Issue Description:", Cambria11BlackBoldText)

        elif "Resolution" in line:
            write_stuff(row[1], "Resolution:", Cambria11BlackBoldText)       
        
        elif "Feature Description" in line:
            write_stuff(row[1], "Feature Description:", Cambria11BlackBoldText)            
        
        elif "Package/Module" in line:
            write_stuff(row[1], "Package/Module:", Cambria11BlackBoldText)
            Module = line.replace('Package/Module:','').strip()
            if Module:
                p2 = row[1].add_paragraph(Module)
                p2.paragraph_format.left_indent = Inches(0.125)

        elif "Impacted Platform" in line:
            write_stuff(row[1], "Impacted Platform:", Cambria11BlackBoldText)

        elif "Changes" in line:
            write_stuff(row[1], "Changes:", Cambria11BlackBoldText)
                
        elif "Changed Files" in line:
            write_stuff(row[1], "Link:", Cambria11BlackBoldText)
            p2 = row[1].add_paragraph()
            indent = p2.paragraph_format.left_indent
            p2.paragraph_format.left_indent = Inches(0.125)
            add_hyperlink(p2, root_url + commit_line.strip(' '), root_url + commit_line.replace('Commit:','').strip(' ').strip())
            write_stuff(row[1], "Changed Files:", Cambria11BlackBoldText)
                 
        else:
            
            p2 = row[1].add_paragraph(line.replace('Description:','').replace('Firstline:','').strip('\n\r- ').strip())
            p2.paragraph_format.left_indent = Inches(0.125)
    
#
# Converts url string to hyperlink
#
def add_hyperlink(paragraph, text, url):
    # This gets access to the document.xml.rels file and gets a new relation id value
    part = paragraph.part
    r_id = part.relate_to(url, docx.opc.constants.RELATIONSHIP_TYPE.HYPERLINK, is_external=True)

    # Create the w:hyperlink tag and add needed values
    hyperlink = docx.oxml.shared.OxmlElement('w:hyperlink')
    hyperlink.set(docx.oxml.shared.qn('r:id'), r_id, )

    # Create a w:r element and a new w:rPr element
    new_run = docx.oxml.shared.OxmlElement('w:r')
    rPr = docx.oxml.shared.OxmlElement('w:rPr')

    # Join all the xml elements together add add the required text to the w:r element
    new_run.append(rPr)
    new_run.text = text
    hyperlink.append(new_run)

    # Create a new Run object and add the hyperlink into it
    r = paragraph.add_run ()
    r._r.append (hyperlink)

    # A workaround for the lack of a hyperlink style (doesn't go purple after using the link)
    # Delete this if using a template that has the hyperlink style in it
    r.font.color.theme_color = MSO_THEME_COLOR.HYPERLINK
    r.font.underline = True

    return hyperlink

#
# Generates url for link in word document
#
def gen_url_root(program):
    if GenerateSICReleaseNotes:
        return "https://github.com/otcshare/CCG-" + program + "-Generic-Full/commit/"
    else:
        return "https://github.com/otcshare/CCG-" + program + "-Generic-Binaries/commit/"

#
# Adds commit content for each IP/Feature into log 
#
def add_IP_entry_to_log(ip_logtext, CommitContent):
    for line in CommitContent:
        if "IP Tags :" in line:
            continue

        if line != '':
            ip_logtext.append(line.strip('\n'))

#
# Adds new IP section and header to document
#
def add_IP_to_document(document, content, section_string,program):
    if len(content) == 0:
       return
    count = 0
    print('Adding '+ section_string + ' to document')
    #Add IP section to release notes
    if verbose == 1:
        for line in content:
            if "Firstline:" in line:
                count += 1
        #print('Number of ' + section_string + ' changes: ' + str(count) + '\n')

    style = document.styles["Heading 1"]
    style.paragraph_format.left_indent = Pt(0)
    style.paragraph_format.space_after = Pt(0)
    font = style.font
    font.size = Pt(20)
    font.underline = True
    font.color.rgb = Intel_Blue
    font.name = "Verdana"
    style.element.rPr.rFonts.set(qn("w:asciiTheme"), "Verdana")
    document.add_heading(section_string, level=1)

    #write_section_in_one_table(document, content, program)
    write_section_in_multiple_tables(document, content, program)
    document.add_page_break()
#
# Creates element used in document
#
def create_element(name):
    return OxmlElement(name)

#
# Creates attribute used in document
#
def create_attribute(element, name, value):
    element.set(ns.qn(name), value)

#
# Adds page number at bottom of word document
#
def add_page_number(run):
    fldChar1 = create_element('w:fldChar')
    create_attribute(fldChar1, 'w:fldCharType', 'begin')

    instrText = create_element('w:instrText')
    create_attribute(instrText, 'xml:space', 'preserve')
    instrText.text = "PAGE"

    fldChar2 = create_element('w:fldChar')
    create_attribute(fldChar2, 'w:fldCharType', 'end')

    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
#
# Creates footer for document
#
def create_footer(document):
    section = document.sections[0]
    footer = section.footer
    paragraph = footer.paragraphs[0]
    r = paragraph.add_run('Release Notes \t  \t ')
    add_page_number(r)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT

#
# Creates Title Page of word document
#
def create_title_page(document, program, end_tag):
    path = os.getcwd()
    current_date = datetime.date.today().strftime("%m/%d/%Y")
    
    write_stuff(document, "", title)
    write_stuff(document, program + " BIOS ", title)
    write_stuff(document, "" + current_date + "", title2)
    write_stuff(document, "Version " + end_tag + "                                                                           ", title2)
    write_stuff(document, "Release Notes ", title3)
    write_stuff(document, "                                                                   ", generalformat)
    document.add_page_break()

# Writes single line into document
#
def write_stuff(document, line, type):
    text = document.add_paragraph()
    t = text.add_run(line.strip())
    font = t.font
    font.size = type.size
    font.bold = type.bold
    font.name = type.fnt
    font.italic = type.italics
    font.color.rgb = type.color
    font.underline = type.underline
    text.alignment = type.alignment
#
# Creates licensing page in word document
#
def create_licensing_page(document):

    write_stuff(document,               
                'You may not use or facilitate the use of this document in connection with any infringement or other legal analysis. You may not '
                'use or facilitate the use of this document in connection with any infringement or other legal analysis concerning Intel products '
                'described herein. You agree to grant Intel a non-exclusive, royalty-free license to any patent claim thereafter drafted which '
                'includes subject matter disclosed herein. \n'
                'No license (express or implied, by estoppel or otherwise) to any intellectual property rights is granted by this document. \n'
                'All information provided here is subject to change without notice. Contact your Intel representative to obtain the latest Intel '
                'product specifications and roadmaps. \n'
                'All product plans and roadmaps are subject to change without notice. \n'
                'The products described may contain design defects or errors known as errata, which may cause the product to deviate from '
                'published specifications. Current characterized errata are available on request. \n'
                'Intel technologies’ features and benefits depend on system configuration and may require enabled hardware, software or service '
                'activation. Performance varies depending on system configuration. No computer system can be absolutely secure. Check with '
                'your system manufacturer or retailer or learn more at intel.com. \n'
                'Intel disclaims all express and implied warranties, including without limitation, the implied warranties of merchantability, fitness '
                'for a particular purpose, and non-infringement, as well as any warranty arising from course of performance, course of dealing, or '
                'usage in trade. \n'
                'Altering clock frequency, voltage, or memory interface speeds may void any product warranties and reduce stability, security, '
                'performance, and life of the processor and other components. Intel has not validated processor running memory above Plan-Of- '
                'Record (POR) speed. DRAM/DIMM devices should support desired speed, check with DRAM/DIMM vendors for details. System '
                'manufacturers are responsible for all validation and assume the risk of any stability, security, performance, or other functional '
                'issues resulting from such alterations. \n'
                '© Intel Corporation. Intel, <Intel launch names, if mentioned in the slides below> the Intel logo, and other Intel marks are '
                'trademarks of Intel Corporation or its subsidiaries. \n'
                '*Other names and brands may be claimed as the property of others.  \n'
                'Copyright© 2024, Intel Corporation. All rights reserved. \n', licensingformat)

    document.add_page_break()

def create_table_of_contents_page(document):
    write_stuff(document, "Contents", title)    
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.space_before = Inches(0)
    paragraph.paragraph_format.space_after = Inches(0)
    run = paragraph.add_run()

    fldChar = OxmlElement('w:fldChar')  # creates a new element
    fldChar.set(qn('w:fldCharType'), 'begin')  # sets attribute on element

    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')  # sets attribute on element
    instrText.text = 'TOC \\o "1-3" \\h \\z \\u'   # change 1-3 depending on heading levels you need    

    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')
    
    fldChar3 = OxmlElement('w:t')
    fldChar3.text = "Right-click to update field."
    fldChar3 = OxmlElement('w:updateFields') 
    fldChar3.set(qn('w:val'), 'true') 
    fldChar2.append(fldChar3)
    

    fldChar4 = OxmlElement('w:fldChar')
    fldChar4.set(qn('w:fldCharType'), 'end')

    r_element = run._r
    r_element.append(fldChar)
    r_element.append(instrText)
    r_element.append(fldChar2)
    r_element.append(fldChar4)
    p_element = paragraph._p
    document.add_page_break()       

#
# Generates log based on n-1 and current git tags
#
def gen_change_log(start_tag, end_tag):
    cmd_response = os.system(
        'git log --pretty="%n================================================================================%n%nCommit: %H '
        '%n ------------------------------------------------------------------------------------------------------------%n'
        'Firstline:%B%n%nIP Tags : %n------------------------------------------------------------------------------------------------------------%n[Changed '
        'Files]" --name-only ' + start_tag.strip(' ') + '..' + end_tag.strip(' ') + ' > temp_RN.log')
    #print('git log command return code: ' + str(cmd_response) + '\n')
    if cmd_response:
        os.remove('temp_RN.log')
        exit()

    logfile = open('temp_RN.log', "r")
    loglines = logfile.readlines()
    logfile.close()
    os.remove('temp_RN.log')

    cmd_response = os.system(
        'git rev-list --count ' + start_tag.strip(' ') + '..' + end_tag.strip(' ') + ' > count')
    #print('git rev-list command return code: ' + str(cmd_response) + '\n')
    if cmd_response:
        os.remove('temp_RN.log')
        exit()

    countfile = open('count', "r")
    count = countfile.readlines()
    countfile.close()
    os.remove('count')
    #print('Total Changes: ' + count[0].strip('\n'))
    return loglines

#
# This function retrieves full data of a hsd
#
def get_hsd_info(hsd_num):
    # Disable SSL warnings
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    print("querying hsd " + hsd_num + " for component information")
    # Define the HSD-ES API URL
    hsdes_url = "https://hsdes-api.intel.com/rest/article/{hsd_num}".format(hsd_num = hsd_num)
    
    # Define the headers
    headers = {
        "Content-type": "application/json"
    }

    # Make the API request
    response = requests.get(
        url=hsdes_url,
        verify=False,
        auth=HTTPKerberosAuth(mutual_authentication=DISABLED),
        headers=headers,
        timeout=240
    )

    # Print the response    
    #print(response.text)    
    return response


#
# Separate each commit message into it's feature/IP bucket based on changed files
#
def IP_separator(ip_sections,logdata):


    logtext = []
    CommitContent = []
    TagBuffer = ''
    refresh_commitcontent = 0
    logtexts = [[]]
    hashlist = []
    current_hash = ''
    current_change_id = ''
    change_id_list = []
    skipped_commits = 0
    duplicate = 0
    total = 0

    for i in range(len(ip_sections)):
        logtexts.append([])

    for line in logdata:
        if "================================================================================" in line:
            if refresh_commitcontent == 1:
                TagBuffer = ''
                del CommitContent[:]
                current_hash = ''
                current_change_id = ''
                refresh_commitcontent = 0
                skipped_commits+=1
                if len(change_id_list) != 0:
                    del change_id_list[-1]
                if len(hashlist) != 0:
                    del hashlist[-1]
                continue
                #create full log with every single commit
            add_IP_entry_to_log(logtext, CommitContent)
            total += 1
            for i, entry in enumerate(ip_sections,start=0):
                if TagBuffer in entry[1]:
                    add_IP_entry_to_log(logtexts[i], CommitContent)
                    break
                        
            current_hash = ''
            current_change_id = ''
            TagBuffer = ''
            del CommitContent[:]
            continue
        if "Commit: " in line:
            current_hash = line.replace('Commit: ', '')
            hashlist.append(current_hash)

        if "Change-Id: " in line:
            current_change_id = line.replace('Change-Id: ', '')
            if current_change_id != '':
                if current_change_id in change_id_list:
                    duplicate +=1
                    refresh_commitcontent = 1
            change_id_list.append(current_change_id)

        if "BiosId.env" in line:
            refresh_commitcontent = 1
        if "Commit BIOS ID update CI" in line:
            refresh_commitcontent = 1
        if "DailyUpdate_FSP" in line:
            refresh_commitcontent = 1
        if "Commit FSP Daily" in line:
            refresh_commitcontent = 1
        if "WeeklyUpdate_FSP" in line:
            refresh_commitcontent = 1
        if "RC version CI" in line:
            refresh_commitcontent = 1
        if "Update MRC Release Notes" in line:
            refresh_commitcontent = 1
        if "BIOS ID Major version" in line:
            refresh_commitcontent = 1
        if "Doxygen" in line:
            refresh_commitcontent = 1
        if "License file" in line:
            refresh_commitcontent = 1                        
        if "Updating Version/ID" in line:
            refresh_commitcontent = 1            
        if "Hsd-es-id" in line:
           #if multiple hsds are added in the commit msg, select hsd[0] 
           hsd_num = line.split("Hsd-es-id:",1)[1].split(',')[0].strip()
           if "N/A" not in hsd_num:
               hsd_data = get_hsd_info(hsd_num)
               TagBuffer = hsd_data.json()['data'][0]['component']
               found = False
               for entry in ip_sections:
                  if TagBuffer in entry[1]:
                      found = True
                      break
               if not found:
                   print(TagBuffer + " not found in the predefined list. Follow readme for the instructions")
                   exit()

        CommitContent.append(line.strip('\n\r'))
#    print('Skipped Commits: ' + str(skipped_commits))
#    print('# skipped becuase of duplicate: ' + str(duplicate))
#    print('Included Commits: ' + str(len(hashlist)) +'\n' )
    
#    print("In IP_separator %r " %(logtexts)) 

    return logtexts
    
def insert_line(paragraph):
    p = paragraph._element
    pPr = p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    pPr.insert_element_before(pBdr, 'w:spacing')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '2')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), 'auto')
    bottom.set(qn('w:bold'), 'bold')
    pBdr.append(bottom)
    
#
# Adds new IP section and header to document
#
def add_heading_to_document(document, section_string):
    style = document.styles["Heading 2"]
    style.paragraph_format.left_indent = Pt(0)
    style.paragraph_format.space_after = Pt(0)
    font = style.font
    font.size = Pt(22)
    font.color.rgb = Intel_Blue
    font.name = "Verdana"
    style.element.rPr.rFonts.set(qn("w:asciiTheme"), "Verdana")
    document.add_heading(section_string, level=2)
    # Add a paragraph
    paragraph = document.add_paragraph("")
    # Insert a line
    insert_line(paragraph)
    
def create_release_kit_summary_page(document, program, project, end_tag):
    add_heading_to_document(document,"Release Kit Summary")
    table = document.add_table(rows=3, cols=2, style='TableGrid') 
      
    write_stuff(table.rows[0].cells[0], 'Kit Release\n', Verdana8BoldBlueText)
    write_stuff(table.rows[0].cells[1], project+ ' and ' +end_tag+'\n', Verdana8BlueItalicText)
    write_stuff(table.rows[1].cells[0], 'Target Platform\n', Verdana8BoldBlueText)
    write_stuff(table.rows[1].cells[1], program+'\n', Verdana8BlueItalicText)
    write_stuff(table.rows[2].cells[0], 'Contents\n', Verdana8BoldBlueText)
    write_stuff(table.rows[2].cells[1], KitContents+'\n', Verdana8BlueItalicText)
    document.add_page_break()

def create_page_with_title(document,PageTitle):
    add_heading_to_document(document,PageTitle)       
    table = document.add_table(rows=1, cols=3, style='TableGrid')
    write_stuff(table.rows[0].cells[0], 'ID #\n', title3)
    write_stuff(table.rows[0].cells[1], 'Description \n', title3)
    write_stuff(table.rows[0].cells[2], 'As of version \n', title3)    
    return table

def create_known_issues_page(document):    
    style = document.styles["Heading 1"]
    style.paragraph_format.left_indent = Pt(0)
    style.paragraph_format.space_after = Pt(0)
    font = style.font
    font.size = Pt(20)
    font.underline = True
    font.color.rgb = Intel_Blue
    font.name = "Verdana"
    style.element.rPr.rFonts.set(qn("w:asciiTheme"), "Verdana")
    document.add_heading("Known Issues", level=1)
    

class ValidateUserInput(argparse.Action):
    def __init__(self, option_strings, valid_options, arg_name, dest, help=None, metavar=None, default=None):
        super().__init__(option_strings=option_strings, dest=dest, help=help, metavar=metavar, default=default)
        self.valid_options = valid_options
        self.arg_name = arg_name

    def __call__(self, parser, namespace, values, option_string=None):
        if values not in self.valid_options:
            clear_terminal()
            parser.print_help(sys.stderr)
            parser.error(f'\033[91mThe {self.arg_name} {values} is not a valid option, See above for valid options\033[0m')
        setattr(namespace, self.dest, values)


def define_arguments():
    error = 0
    description_str = f'''You can run the script with C:\\python38\\python.exe {PROJECT_NAME[0]}.
    If you have python installed at a different location you can just change the Python executable path: C:\\python38\\python.exe to your specific location.'''
    parser = argparse.ArgumentParser(description=description_str,
        epilog=textwrap.dedent('''\
            Supported products:
                ADL (AlderLake),
                RPL (RaptorLake),
                MTL (MeteorLake),
                ARL-H (ArrowLake -H/U),
                ARL-S (ArrowLake - S/Hx),
                LNL (LunarLake),
                PTL (PantherLake)'''))
    
    parser.add_argument('-start', help=r'''Start tag for release notes
                                                   Ex: ADL.xxxx.xx (AlderLake),
                                                       RPL.xxxx.xx (RaptorLake),
                                                       MTL.xxxx.xx (MeteorLake),
                                                       ARLH.xxxx.xx (ArrowLake - H/U),
                                                       ARLS.xxxx.xx (ArrowLake - S/Hx)
                                                       LNL.xxxx.xx (LunarLake),
                                                       PTL.xxxx.xx (PantherLake)''')

    parser.add_argument('-end', help=r'''End tag for release notes
                                                   Ex: ADL.xxxx.xx (AlderLake),
                                                       RPL.xxxx.xx (RaptorLake),
                                                       MTL.xxxx.xx (MeteorLake),
                                                       ARLH.xxxx.xx (ArrowLake - H/U),
                                                       ARLS.xxxx.xx (ArrowLake - S/Hx)
                                                       LNL.xxxx.xx (LunarLake),
                                                       PTL.xxxx.xx (PantherLake)''')

    # Add further arguments here
    args = parser.parse_args()
    PlatConfig = GetPlatformConfig(program)
    
    if any(arg is None for arg in (args.start,args.end)):        
        parser.print_help()
        exit()

    #Validate tags with the provided program
    valid_options_for_tags = PlatConfig['ProgramTag'] 
    if valid_options_for_tags not in args.start :
        clear_terminal()
        parser.print_help(sys.stderr)
        print(f'\033[91mThe start tag is not a valid option for the project, See above for valid options\033[0m')
        exit()
        
    if valid_options_for_tags not in args.end :
        clear_terminal()
        parser.print_help(sys.stderr)
        print(f'\033[91mThe end tag is not a valid option for the project, See above for valid options\033[0m')
        exit()
    
    return args

def clear_terminal():
    os.system('cls' if os.name=='nt' else 'clear')

def update_toc(docx_file):
    word = win32com.client.DispatchEx("Word.Application")
    doc = word.Documents.Open(docx_file)
    doc.TablesOfContents(1).Update()
    doc.Close(SaveChanges=True)
    word.Quit()

def gen_release_notes_docx(ip_sections, logdata):
    '''
    assumption 1: script will be ran from root of repo folder
    assumption 2: folder name will be 
                    CCG-<project name>-Generic-Binaries for binary 
                    CCG-<project name>-Generic-Full for SIC
    TBD: Need to change code if folder name changes
    '''
    pattern = "CCG-[A-Za-z]+(-[A-Za-z]+)?-[A-Za-z]+-Binaries"
    global GenerateSICReleaseNotes
    FolderName = os.path.split(cwd)[1]
    x = re.findall(pattern, FolderName)
    if x:
        GenerateSICReleaseNotes = False
    else:
        GenerateSICReleaseNotes = True
    
    document1 = Document()
    create_header(document1)
    create_footer(document1)
    create_title_page(document1, program_name, end_tag)
    create_licensing_page(document1)
    create_table_of_contents_page(document1)
    if GenerateSICReleaseNotes:
        DocName = "Silicon_Release_Notes.docx"
        logtexts = IP_separator(ip_sections,logdata)
        for i, entry in enumerate(ip_sections,start=0):
            #print('Number of ' + entry[0] + ' section lines: ' + str(len(logtexts[i])))
            add_IP_to_document(document1, logtexts[i], entry[0], program)
    else:
        DocName = "Binary_Release_Notes.docx"
        create_release_kit_summary_page(document1, program, program_name, end_tag)
        #write_section_in_one_table(document1, logdata, program)
        write_section_in_multiple_tables(document1, logdata, program)
        
    column_widths = [Inches(1.125), Inches(4.5), Inches(1.125)]  # Example widths    
    for table in document1.tables:        
        table.autofit = False
        # Set the desired width for each column
        for j, width in enumerate(column_widths):
            if j >= len(table.columns):
                break
            for cell in table.columns[j].cells:
                cell.width = width
        # Add NA if hsd is not available  
        for row in table.rows:
            if row.cells[0].text == "":
                row.cells[0].text = "NA"
    # place holder for known issues page. Updates TBD
    #create_known_issues_page(document1)

    document1.save(DocName)
    print('Updating table of contents')
    update_toc(os.path.join(cwd, DocName))
    os.system('start '+DocName)

#Main
args = ""
program = ""
start_tag = ""
end_tag = ""
program_name = ""
program_sku = ""
PlatConfig = ""
cwd = os.getcwd()

# Anyway, we should execute from binary/source git directory
# Hence get the program name from the current directory name
program = cwd[cwd.rfind("CCG-")+len("CCG-"):cwd.rfind("-Generic")]

#create PROGRAM DATA from Platform.yaml file (Ex: MTL.yaml, ARLS.yaml etc.)
# Get arguments
args = define_arguments()

# Define variables
start_tag = args.start
end_tag = args.end

PlatConfig = GetPlatformConfig(program)

# Get details from the program
program_name = PlatConfig['ProgramName']
program_sku = PlatConfig['ProgramSKU']


#print("\n Program %r " %program)
#print("\n Project %r " %project)
#print("\n Start tag %r " %start_tag)
#print("\n End Tag %r " %end_tag)

# Clean terminal
clear_terminal()

#
# Entry format [['Section Header','component name in hsd'
#
ip_sections = [['SA','bios.sa'], \
               ['PCH','bios.pch'], \
               ['MRC','bios.mrc_client'], \
               ['CPU','bios.cpu_pm'], \
               ['Platform',['bios.platform','fw.ifwi.silicon_fw.client']], \
               ['ME',['bios.me','bios.manageability']], \
               ['PCI/PCIE',['bios.iio','bios.uncore']], \
               ['TCSS',['bios.ipsd_tcss', 'bios.tcss']], \
               ['SECURITY', 'bios.security'], \
               ['FSP', 'bios.fsp']]

print('Generating Release Notes for Program ' + program_name + '(' + program + ')')
print('\nBIOS label details: Start and End respectively: ' + start_tag + ' to ' + end_tag, '\n')
#bios_ver, silicon_ver = capture_versions(cwd)
#print("\nthis is what i got  : " + bios_ver)
#print("\nthis is what sic got  : " + silicon_ver)

logdata = gen_change_log(start_tag, end_tag)
gen_release_notes_docx(ip_sections, logdata)
