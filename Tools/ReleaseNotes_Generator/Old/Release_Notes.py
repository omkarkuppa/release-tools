import os
import sys
import docx
import os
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
from datetime import date
import argparse
import os.path
import textwrap
 
#
# Globals
#
tool_version = '0.9'
verbose = 0
print("Print",os.environ["base"])
base = os.environ["base"].split('/')[1]
#
# Pre-Defined Text Colors
#
Intel_Blue = RGBColor(7, 95, 168)
red = RGBColor(0xff, 0, 0)
black = RGBColor(0, 0, 0)
gray = RGBColor(0xD7, 0xD7, 0xD7)

#
# Print to console if verbose mode enabled
#
def kprint(print_string):
    if verbose == 1:
        print(print_string)

#
# Determine last two release tags for start and end of release notes based on WW_
#
def get_work_week_tags():
    cmd_response = os.system('git for-each-ref --sort=committerdate --format="%(refname) " refs/tags/WW* > temp_ww_version.txt')
    kprint('get_work_week_tags() Git return code: ' + str(cmd_response) + '\n')

    with open(r'temp_ww_version.txt', 'r') as infile:
        data = infile.readlines()
        infile.close()
        print(data)
        if len(data) < 2:
            print("This repository does not contain at least 2 WW tags")
            #sys.exit()
        start_tag = data[-2].replace("refs/tags/", "").replace("\n", '')
        kprint("Start tag: \n\t" + start_tag)
        end_tag = data[-1].replace("refs/tags/", "").replace("\n", '')
        kprint("End tag:\n\t" + end_tag)
        os.remove('temp_ww_version.txt')
        return start_tag, end_tag

#
# Generates url for link in word document
#
def gen_url_root(program):
    return "https://github.com/otcshare/CCG-" + program + "-Generic-Full/commit/"

#
# Detect which program the release notes are for
#
def get_program_version(root):
    if os.path.exists(root + '/RocketLakeBoardPkg'):
        program = 'RKL'
        program_expand = 'RocketLake'
    elif os.path.exists(root + '/TigerLakeBoardPkg'):
        program = 'TGL'
        program_expand = 'TigerLake'
    elif os.path.exists(root + '/CannonLakeSiliconPkg'):
        program = 'CNL'
        program_expand = 'CannonLake'
    elif os.path.exists(root + '/IceLakeSiliconPkg'):
        program = 'ICL'
        program_expand = 'IceLake'
    elif os.path.exists(root + '/CometLakeSiliconPkg'):
        program = 'CML'
        program_expand = 'CometLake'
    elif os.path.exists(root + '/AlderLakePlatSamplePkg'):
        program = 'ADL'
        program_expand = 'AlderLake'
    else:
        print('Program is not defined A')
        sys.exit()
    kprint(program)
    return program, program_expand

#
# Capture Versions of the reference code
#
def capture_versions(root):
    if os.path.exists(root + '/RocketLakeBoardPkg'):
        SiDec = open(root + "\ClientOneSiliconPkg\SiPkg.dec", "r")
        BiosId = open(root + "\RocketLakeBoardPkg\BiosId.env", "r")

    elif os.path.exists(root + '/TigerLakeBoardPkg'):
        SiDec = open(root + "\ClientOneSiliconPkg\SiPkg.dec", "r")
        BiosId = open(root + "\TigerLakeBoardPkg\BiosId.env", "r")

    elif os.path.exists(root + '/CannonLakeSiliconPkg'):
        SiDec = open(root + "\CannonLakeSiliconPkg\SiPkg.dec", "r")
        BiosId = open(root + "\CannonLakePlatSamplePkg\Tools\GenBiosId\BiosId.env", "r")

    elif os.path.exists(root + '/IceLakeSiliconPkg'):
        SiDec = open(root + "\IceLakeSiliconPkg\SiPkg.dec", "r")
        BiosId = open(root + "\IceLakePlatSamplePkg\Tools\GenBiosId\BiosId.env", "r")

    elif os.path.exists(root + '/CometLakeSiliconPkg'):
        SiDec = open(root + "\CometLakeSiliconPkg\SiPkg.dec.template", "r")
        BiosId = open(root + "\CometLakePlatSamplePkg\Tools\GenBiosId\BiosId.env", "r")

    elif os.path.exists(root + '/LakeFieldSiliconPkg'):
        SiDec = open(root + '/LakeFieldSiliconPkg', "r")
        BiosId = open(root + "\LakeFieldPlatSamplePkg\Tools\GenBiosId\BiosId.env", "r")
    
    elif os.path.exists(root + '/ClientOneSiliconPkg'):
        SiDec = open(root + "\ClientOneSiliconPkg\SiPkg.dec", "r")
        BiosId = open(root + "\AlderLakePlatSamplePkg\Tools\GenBiosId\BiosId.env", "r")
    else:
        print('Program is not defined B')
        sys.exit()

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
# Separate commits based on IP/Features into buckets
#
def check_for_ip_tags(line, TagBuffer, ip_sections):
    for entry in ip_sections:
        for trigger in entry[2]:
            if trigger in line:
                if entry[1] not in TagBuffer:
                    TagBuffer.append(entry[1])

#
# Generates log based on n-1 and current git tags
#
def gen_change_log(start_tag, end_tag):
    cmd_response = os.system(
        'git log --pretty="%n================================================================================%n%nCommit: %H '
        '%n ------------------------------------------------------------------------------------------------------------%n'
        'Firstline:%B%n%nIP Tags : %n------------------------------------------------------------------------------------------------------------%n[Changed '
        'Files]" --name-only ' + start_tag.strip(' ') + '..' + end_tag.strip(' ') + ' > temp_RN.log')
    kprint('git log command return code: ' + str(cmd_response) + '\n')

    logfile = open('temp_RN.log', "r")
    loglines = logfile.readlines()
    logfile.close()
    os.remove('temp_RN.log')

    cmd_response = os.system(
        'git rev-list --count ' + start_tag.strip(' ') + '..' + end_tag.strip(' ') + ' > count')
    kprint('git rev-list command return code: ' + str(cmd_response) + '\n')
    countfile = open('count', "r")
    count = countfile.readlines()
    countfile.close()
    os.remove('count')
    kprint('Total Changes: ' + count[0].strip('\n'))
    return loglines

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
# Separate each commit message into it's feature/IP bucket based on changed files
#
def IP_separator(ip_sections,logdata):


    logtext = []
    CommitContent = []
    TagBuffer = []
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
                del TagBuffer[:]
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
            if verbose == 1:
                #create full log with every single commit
                add_IP_entry_to_log(logtext, CommitContent)
            total += 1
            for i, entry in enumerate(ip_sections,start=0):
                if entry[1] in TagBuffer:
                    add_IP_entry_to_log(logtexts[i], CommitContent)

            current_hash = ''
            current_change_id = ''
            del TagBuffer[:]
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

        CommitContent.append(line.strip('\n\r'))

        check_for_ip_tags(line, TagBuffer,ip_sections)

    kprint('Skipped Commits: ' + str(skipped_commits))
    kprint('# skipped becuase of duplicate: ' + str(duplicate))
    kprint('Included Commits: ' + str(len(hashlist)) +'\n' )

    return logtexts

#
# Defines theformatting used in document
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

#
# Writes single line into document
#
def write_stuff(document, line, type):
    text = document.add_paragraph()
    t = text.add_run(line)
    font = t.font
    font.size = type.size
    font.bold = type.bold
    font.name = type.fnt
    font.italic = type.italics
    font.color.rgb = type.color
    font.underline = type.underline
    text.alignment = type.alignment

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
# Write a section to the document
#
def write_section(document, lines, header, program):
    root_url = gen_url_root(program)

    commit_line = []
    if len(lines) == 0:
        return

    for line in lines:
        if "------------------------------------------------------------------------------------------------------------" in line:
            continue
        if "Firstline:" in line:
            style = document.styles["List Bullet"]
            font = style.font
            font.bold = True
            pformat = document.styles['Heading 2'].paragraph_format
            pformat.left_indent = Pt(0)
            document.add_heading(line.replace('Firstline:','').strip(), level=2)
            h_style = document.styles["Heading 2"]
            font = h_style.font
            font.color.rgb = Intel_Blue
            font.name = 'Verdana'
            text = document.add_paragraph("Description:".strip('/n'), style='List Bullet').add_run()

        if "Commit:" in line:
            # write_stuff(document, '\n', commitformat)
            # style = document.styles["List Bullet"]
            # font = style.font
            # font.bold = True
            # document.add_heading(line.strip(), level=2)
            # h_style = document.styles["Heading 2"]
            # font = h_style.font
            # font.color.rgb = Intel_Blue
            # font.name = 'Verdana'
            # text = document.add_paragraph("Description:".strip('/n'), style='List Bullet').add_run()
            commit_line = line.replace('Commit:','')
            continue

        if "Changed Files" in line:
            pformat = document.styles['List Bullet'].paragraph_format
            pformat.space_before = Pt(5)
            pformat.space_after = Pt(0)
            p = document.add_paragraph("Link: ", style='List Bullet')
            t = p.add_run()
            t.font.size = Pt(10)

            p2 = document.add_paragraph()
            indent = p2.paragraph_format.left_indent
            p2.paragraph_format.left_indent = Pt(40)
            add_hyperlink(p2, root_url + commit_line.strip(' ') + "\n", root_url + commit_line.replace('Commit:','').strip(' '))
            text = document.add_paragraph("Changed Files:".strip('/n'), style='List Bullet').add_run()
            write_stuff(document, line.replace('[Changed Files]',''), generalformat)
            pformat = document.styles['Normal'].paragraph_format
            pformat.space_before = Pt(5)
            pformat.space_after = Pt(0)

        else:
            pformat = document.styles['Normal'].paragraph_format
            pformat.left_indent = Pt(40)
            document.styles['Normal'].paragraph_format.left_indent = Pt(40)
            p2 = document.add_paragraph(line.replace('Description:','').replace('Firstline:',''))

            p2.left_indent = Inches(3)

    return document

#
# Adds new IP section and header to document
#
def add_IP_to_document(document, content, section_string,program):
    if len(content) == 0:
        return
    count = 0
    #Add IP section to release notes
    if verbose == 1:
        for line in content:
            if "Firstline:" in line:
                count += 1
        kprint('Number of ' + section_string + ' changes: ' + str(count) + '\n')

    style = document.styles["Heading 1"]
    style.paragraph_format.left_indent = Pt(0)
    style.paragraph_format.space_after = Pt(0)
    font = style.font
    font.size = Pt(36)
    font.underline = True
    font.color.rgb = black

    document.add_heading(section_string, level=1)
    write_section(document, content, section_string,program)
    document.add_page_break()

#
# Creates Title Page of word document
#
def create_title_page(document):

    path = os.getcwd()
    write_stuff(document, "", title)

    if os.path.exists('TigerLakeBoardPkg') or os.path.exists('TigerLakeFspPkg'):
        write_stuff(document, "2021 Tiger Lake Silicon Initialization Code", title)
    elif os.path.exists('IceLakeFspPkg') or os.path.exists('IceLakeSiliconPkg'):
        write_stuff(document, "2021 IceLake Silicon Initialization Code", title)
    elif os.path.exists('CannonLakeFspPkg') or os.path.exists('CannonLakeSiliconPkg'):
        write_stuff(document, "2021 CannonLake Silicon Initialization Code", title)
    elif os.path.exists('CometLakeFspPkg') or os.path.exists('CometLakeSiliconPkg'):
        write_stuff(document, "2021 CometLake Silicon Initialization Code", title)
    elif os.path.exists('RocketLakeBoardPkg') or os.path.exists('RocketLakeFspPkg'):
        write_stuff(document, "2021 RocketLake Silicon Initialization Code", title)
    elif os.path.exists('AlderLakeBoardPkg') or os.path.exists('AlderLakeFspPkg'):
        write_stuff(document, "2021 AlderLake Silicon Initialization Code", title)
    else:
        print("Program Not implemented...")

    write_stuff(document, "Version " + silicon_ver + "                                                                           ", title2)
    write_stuff(document, "Release Notes ", title3)
    write_stuff(document, "                                                                   ", generalformat)
    document.add_page_break()

#
# Creates licensing page in word document
#
def create_licensing_page(document):

    write_stuff(document,
                'By using this document, in addition to any agreements you have with Intel, you accept the terms set '
                'forth below. '
                'You may not use or facilitate the use of this document in connection with any infringement or other '
                'legal analysis concerning Intel products described herein.  You agree to grant Intel a '
                'non-exclusive, royalty-free license to any patent claim thereafter drafted which includes subject '
                'matter disclosed herein. \n'
                'INFORMATION IN THIS DOCUMENT IS PROVIDED IN CONNECTION WITH INTEL PRODUCTS. NO LICENSE, EXPRESS OR '
                'IMPLIED, BY ESTOPPEL OR OTHERWISE, TO ANY INTELLECTUAL PROPERTY RIGHTS IS GRANTED BY THIS DOCUMENT. '
                'EXCEPT AS PROVIDED IN INTEL\'S TERMS AND CONDITIONS OF SALE FOR SUCH PRODUCTS, INTEL ASSUMES NO '
                'LIABILITY WHATSOEVER AND INTEL DISCLAIMS ANY EXPRESS OR IMPLIED WARRANTY, RELATING TO SALE AND/OR '
                'USE OF INTEL PRODUCTS INCLUDING LIABILITY OR WARRANTIES RELATING TO FITNESS FOR A PARTICULAR '
                'PURPOSE, MERCHANTABILITY, OR INFRINGEMENT OF ANY PATENT, COPYRIGHT OR OTHER INTELLECTUAL PROPERTY '
                'RIGHT. \n'

                'A Mission Critical Application is any application in which failure of the Intel Product could '
                'result, directly or indirectly, in personal injury or death. SHOULD YOU PURCHASE OR USE INTEL\'S '
                'PRODUCTS FOR ANY SUCH MISSION CRITICAL APPLICATION, YOU SHALL INDEMNIFY AND HOLD INTEL AND ITS '
                'SUBSIDIARIES, SUBCONTRACTORS AND AFFILIATES, AND THE DIRECTORS, OFFICERS, AND EMPLOYEES OF EACH, '
                'HARMLESS AGAINST ALL CLAIMS COSTS, DAMAGES, AND EXPENSES AND REASONABLE ATTORNEYS\' FEES ARISING OUT '
                'OF, DIRECTLY OR INDIRECTLY, ANY CLAIM OF PRODUCT LIABILITY, PERSONAL INJURY, OR DEATH ARISING IN ANY '
                'WAY OUT OF SUCH MISSION CRITICAL APPLICATION, WHETHER OR NOT INTEL OR ITS SUBCONTRACTOR WAS '
                'NEGLIGENT IN THE DESIGN, MANUFACTURE, OR WARNING OF THE INTEL PRODUCT OR ANY OF ITS PARTS. \n'

                'Intel may make changes to specifications and product descriptions at any time, without notice. '
                'Designers must not rely on the absence or characteristics of any features or instructions marked '
                'reserved or undefined. Intel reserves these for future definition and shall have no responsibility '
                'whatsoever for conflicts or incompatibilities arising from future changes to them. The information '
                'here is subject to change without notice. Do not finalize a design with this information. \n'

                'The products described in this document may contain design defects or errors known as errata which '
                'may cause the product to deviate from published specifications. Current characterized errata are '
                'available on request. \n'

                'Contact your local Intel sales office or your distributor to obtain the latest specifications and '
                'before placing your product order. \n'

                'Copies of documents which have an order number and are referenced in this document, or other Intel '
                'literature, may be obtained by calling 1-800-548-4725, or go to: '
                'http://www.intel.com/design/literature.htm '
                'Intel® Rapid Start Technology requires a select Intel® processor, Intel® software and BIOS update, '
                'and a Solid-State Drive (SSD) or hybrid drive. Depending on system configuration, your results may '
                'vary. Contact your system manufacturer for more information '
                'Intel and the Intel logo are trademarks or registered trademarks of Intel Corporation or its '
                'subsidiaries in the United States and other countries. '
                '*Other names and brands may be claimed as the property of others.'
                'Copyright © 2021, Intel Corporation. All rights reserved.', licensingformat)

    document.add_page_break()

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
    r.add_picture("C:\\" + base + "\client_sil_code-ccg-bios-release-tool\Tools\ReleaseNotes\Intel Logo.png", width=Inches(1.0))
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    
    header_page1 = section.first_page_header
    paragraph = header_page1.paragraphs[0]
    r = paragraph.add_run()
    r.add_picture("C:\\" + base + "\client_sil_code-ccg-bios-release-tool\Tools\ReleaseNotes\Intel Logo.png", width=Inches(1.8))
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT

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

def gen_release_notes_docx(ip_sections, logdata):

    logtexts = IP_separator(ip_sections,logdata)
    document1 = Document()
    create_header(document1)
    create_footer(document1)
    create_title_page(document1)
    create_licensing_page(document1)

    for i, entry in enumerate(ip_sections,start=0):
        kprint('Number of ' + entry[0] + ' section lines: ' + str(len(logtexts[i])))
        add_IP_to_document(document1, logtexts[i], entry[0], program)

    document1.save('Release_Notes.docx')
    os.system('start Release_Notes.docx')

def add_IP_entry_to_csv(logtext, CommitContent):
    count = 0
    has_change_id = 0
    description = []
    for line in CommitContent:
        if "IP Tags :" in line:
            continue
        if "Commit: " in line:
            logtext.append(line.strip('\n').replace('Commit: ','') + ',')
            continue
        if 'Original commit date: ' in line:
            continue
        if 'Original commit hash: ' in line:
            continue
        if 'Change-Id: ' in line:
            has_change_id = 1
            logtext.append(line.strip('\n').replace('Change-Id: ','') + ',"')
            continue
        if '------------------------------------------------------------------------------------------------------------' in line:
            count += 1
            if count == 2:
                if has_change_id == 0:
                    logtext.append(' ,')
                count = 0
                has_change_id = 0
            continue
        if '[Changed Files]' in line:
            for line1 in description:
                logtext.append(line1)
            logtext.append('" \n')
            return
        if line != '':
            description.append(line.strip('\n').replace('Firstline:',''))


def write_file_contents(filename, attributes, content_lines):

    with open(filename, attributes) as f:
        for item in content_lines:
            f.write("%s" % item)

def gen_release_notes_csv(logdata):

    logtext = []
    CommitContent = []
    refresh_commitcontent = 0
    hashlist = []
    current_hash = ''
    current_change_id = ''
    change_id_list = []
    skipped_commits = 0
    duplicate = 0

    for line in logdata:
        if "================================================================================" in line:
            if refresh_commitcontent == 1:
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
            add_IP_entry_to_csv(logtext, CommitContent)

            current_hash = ''
            current_change_id = ''
            del CommitContent[:]
            continue
        if "Commit: " in line:
            current_hash = line.replace('Commit: ', '')
            hashlist.append(current_hash)

        if "Change-Id: " in line:
            CommitContent.append('\n')
            current_change_id = line.replace('Change-Id: ', '')
            if current_change_id in change_id_list:
                kprint(str(current_change_id))
                duplicate +=1
                refresh_commitcontent = 1
            change_id_list.append(current_change_id)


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

        CommitContent.append(line)

    kprint('Skipped Commits: ' + str(skipped_commits))
    kprint('# skipped becuase duplicate: ' + str(duplicate))
    kprint('Included Commits: ' + str(len(hashlist)))
    write_file_contents( "Release_Changes.csv", 'w', logtext)


#
# Setup Arg Parsing
#
parser = argparse.ArgumentParser(
    prog='ReleaseNotes gen',
    formatter_class=argparse.RawDescriptionHelpFormatter,
    description=textwrap.dedent('''\
        Welcome to the Release Note Tool
        -------------------------------- 
        This tool can be used to generate
        release notes from n-1 -> current
        release or from two tags.

        '''))

subparsers = parser.add_subparsers(help='sub-command help')

parser.add_argument('-v', '--version', 
                    help='Display version of release notes generator',
                    nargs="*")

parser.add_argument('-verbose', '--verbose', 
                    help='Enable verbose mode',
                    nargs="*")

parser.add_argument('-s', '--start', 
                    help='This option indicates the start hash/tag',
                    nargs="*"
                    )

parser.add_argument('-e', '--end', 
                    help='This option indicates the start hash/tag',
                    nargs="*"
                    )

parser.add_argument('-o', '--output', 
                    help='This indicates output format. Default is docx',
                    nargs="*"
                    )

#
# Main Flow
#
args = parser.parse_args()

if args.version is not None:
    print(tool_version)
    sys.exit()

if args.verbose is not None:
    verbose = 1

global_root = os.getcwd()
program, expanded_program = get_program_version(global_root)

#
# Entry format [['Section Header','Tag',['Path Trigger1', 'Path Trigger2']]
#
ip_sections = [['System Agent','[SA]',['SystemAgent']], \
               ['Pch','[PCH]',['Pch']], \
               ['MRC','[MRC]',['SystemAgent/MemoryInit','IpBlock/MemoryInit']], \
               ['CPU','[CPU]',['Cpu']], \
               ['AMT','[AMT]',['Amt']], \
               ['GPIO','[GPIO]',['Gpio']], \
               ['ThunderBolt','[TBT]',['Tbt']], \
               ['Type C SubSystem','[TCSS]',['Tcss']], \
               ['Management Engine','[ME]',['IpBlock/Me/']], \
               ['SiliconPkg','[SiliconPkg]',['ClientOneSiliconPkg']], \
               [expanded_program + 'BoardPkg','[BoardPkg]',[expanded_program + 'BoardPkg']], \
               ['Asl','[ASL]',['.asl', '.ASL']]]

if (not ((args.start is None or args.start == []) == (args.end is None or args.end == []))):
    print('When specifying a start point or end point, you must also specify the other')
    sys.exit()

if (args.start or args.end) == []:
    print('-s and -e parameters must contain a hash or tag')
    sys.exit()

if args.start is None or args.start == []:
    start_tag, end_tag =  get_work_week_tags()
else: 
    start_tag = args.start[0]
    end_tag = args.end[0]


bios_ver, silicon_ver = capture_versions(global_root)
kprint('BIOS Version:\n\t' + bios_ver)
kprint("RC Version:\n\t" + silicon_ver)
print('Generating Release Notes from ' + start_tag + ' -> ' + end_tag + '...')

logdata = gen_change_log(start_tag, end_tag)
if not ((args.output is None) or (args.output is [] )):
    gen_release_notes_csv(logdata)
else:
    gen_release_notes_docx(ip_sections, logdata)
